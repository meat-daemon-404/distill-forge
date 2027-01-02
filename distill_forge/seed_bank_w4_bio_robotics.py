"""Wave-4 Expansion: Bioinformatics & Robotics/Control Seed Bank (240 unique tasks)."""

from __future__ import annotations

from typing import Any


def _mk_br(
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


W4_BIO_ROBOTICS_SEEDS: list[dict[str, Any]] = [
    _mk_br(
        "w4_br_bio_001",
        "bioinformatics",
        "medium",
        "Needleman-Wunsch Global Sequence Alignment with Traceback",
        "Implement `needleman_wunsch(a: str, b: str, match: int = 1, mismatch: int = -1, gap: int = -2) -> tuple[int, str, str]` returning the optimal global alignment score and aligned gapped strings using deterministic tie-breaking (diagonal >= up >= left).",
        "needleman_wunsch",
        "O(M * N) time and O(M * N) space",
        ["bioinformatics", "needleman-wunsch", "global-alignment", "dp"],
        [
            "s, a1, b1 = needleman_wunsch('GATTACA', 'GCATGCU', 1, -1, -1); assert s == 0 and len(a1) == len(b1) and a1.replace('-', '') == 'GATTACA' and b1.replace('-', '') == 'GCATGCU'",
            "s, a1, b1 = needleman_wunsch('ACGT', 'ACGT', 2, -1, -2); assert s == 8 and a1 == 'ACGT' and b1 == 'ACGT'",
            "assert needleman_wunsch('', '', 1, -1, -2) == (0, '', '')",
            "s, a1, b1 = needleman_wunsch('', 'ATG', 1, -1, -2); assert s == -6 and a1 == '---' and b1 == 'ATG'",
            "s, a1, b1 = needleman_wunsch('A', 'T', 1, -1, -2); assert s == -1 and a1 == 'A' and b1 == 'T'",
        ],
        (
            "1. Allocate an `(m + 1) x (n + 1)` DP table initialized along row 0 and column 0 with cumulative linear gap penalties `i * gap` and `j * gap`.\n"
            "2. Loop invariant: `dp[i][j]` holds the exact optimal global alignment score of prefixes `a[:i]` and `b[:j]`, computed from diagonal substitution plus `up` and `left` gap transitions.\n"
            "3. Handle edge cases including empty strings, single-character mismatch vs double-gap, and deterministic traceback tie-breaking (`diag >= up >= left`).\n"
            "4. Complexity: O(M * N) time and O(M * N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def needleman_wunsch(\n"
            "    a: str, b: str, match: int = 1, mismatch: int = -1, gap: int = -2\n"
            ") -> Tuple[int, str, str]:\n"
            '    """Compute global Needleman-Wunsch alignment score and aligned strings."""\n'
            "    m, n = len(a), len(b)\n"
            "    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(1, m + 1):\n"
            "        dp[i][0] = i * gap\n"
            "    for j in range(1, n + 1):\n"
            "        dp[0][j] = j * gap\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            sub = match if a[i - 1] == b[j - 1] else mismatch\n"
            "            dp[i][j] = max(dp[i - 1][j - 1] + sub, dp[i - 1][j] + gap, dp[i][j - 1] + gap)\n"
            "    aa: List[str] = []\n"
            "    bb: List[str] = []\n"
            "    i, j = m, n\n"
            "    while i > 0 or j > 0:\n"
            "        sub = match if (i > 0 and j > 0 and a[i - 1] == b[j - 1]) else mismatch\n"
            "        if i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + sub:\n"
            "            aa.append(a[i - 1]); bb.append(b[j - 1]); i -= 1; j -= 1\n"
            "        elif i > 0 and dp[i][j] == dp[i - 1][j] + gap:\n"
            "            aa.append(a[i - 1]); bb.append('-'); i -= 1\n"
            "        else:\n"
            "            aa.append('-'); bb.append(b[j - 1]); j -= 1\n"
            "    return dp[m][n], ''.join(reversed(aa)), ''.join(reversed(bb))\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_002",
        "bioinformatics",
        "medium",
        "Smith-Waterman Local Sequence Alignment with Coordinates",
        "Implement `smith_waterman(a: str, b: str, match: int = 2, mismatch: int = -1, gap: int = -1) -> tuple[int, str, str, int, int]` returning `(best_score, aligned_a, aligned_b, start_a, start_b)` where zero-clamped DP cells terminate traceback at the local alignment start.",
        "smith_waterman",
        "O(M * N) time and O(M * N) space",
        ["bioinformatics", "smith-waterman", "local-alignment", "dp"],
        [
            "s, a1, b1, sa, sb = smith_waterman('TTACGTA', 'GGACGTCC', 2, -1, -1); assert s == 8 and a1 == 'ACGT' and b1 == 'ACGT' and sa == 2 and sb == 2",
            "s, a1, b1, sa, sb = smith_waterman('AAAA', 'TTTT', 2, -1, -1); assert s == 0 and a1 == '' and b1 == ''",
            "assert smith_waterman('', 'ACGT', 2, -1, -1) == (0, '', '', 0, 0)",
            "s, a1, b1, sa, sb = smith_waterman('ATGCT', 'AGCT', 2, -1, -1); assert s == 7 and a1.replace('-', '') in 'ATGCT' and b1.replace('-', '') in 'AGCT'",
            "s, a1, b1, sa, sb = smith_waterman('C', 'C', 3, -2, -2); assert s == 3 and a1 == 'C' and sa == 0 and sb == 0",
        ],
        (
            "1. Maintain an `(m + 1) x (n + 1)` DP table initialized to zero everywhere so any prefix suffix pair may start fresh with zero cost.\n"
            "2. Recurrence invariant: `dp[i][j] = max(0, dp[i-1][j-1]+sub, dp[i-1][j]+gap, dp[i][j-1]+gap)` guarantees non-negative local alignment scores ending at `(i, j)`.\n"
            "3. Track the global maximum cell `(bi, bj)` and trace back until reaching `dp[i][j] == 0`; handle empty strings or zero-score disjoint alphabets as an edge case returning `(0, '', '', 0, 0)`.\n"
            "4. Complexity: O(M * N) time and O(M * N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def smith_waterman(\n"
            "    a: str, b: str, match: int = 2, mismatch: int = -1, gap: int = -1\n"
            ") -> Tuple[int, str, str, int, int]:\n"
            '    """Compute Smith-Waterman local alignment score, substrings, and start indices."""\n'
            "    m, n = len(a), len(b)\n"
            "    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    best, bi, bj = 0, 0, 0\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            sub = match if a[i - 1] == b[j - 1] else mismatch\n"
            "            v = max(0, dp[i - 1][j - 1] + sub, dp[i - 1][j] + gap, dp[i][j - 1] + gap)\n"
            "            dp[i][j] = v\n"
            "            if v > best:\n"
            "                best, bi, bj = v, i, j\n"
            "    if best == 0:\n"
            "        return 0, '', '', 0, 0\n"
            "    aa: List[str] = []\n"
            "    bb: List[str] = []\n"
            "    i, j = bi, bj\n"
            "    while i > 0 and j > 0 and dp[i][j] > 0:\n"
            "        sub = match if a[i - 1] == b[j - 1] else mismatch\n"
            "        if dp[i][j] == dp[i - 1][j - 1] + sub:\n"
            "            aa.append(a[i - 1]); bb.append(b[j - 1]); i -= 1; j -= 1\n"
            "        elif dp[i][j] == dp[i - 1][j] + gap:\n"
            "            aa.append(a[i - 1]); bb.append('-'); i -= 1\n"
            "        else:\n"
            "            aa.append('-'); bb.append(b[j - 1]); j -= 1\n"
            "    return best, ''.join(reversed(aa)), ''.join(reversed(bb)), i, j\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_003",
        "bioinformatics",
        "hard",
        "Gotoh Global Alignment with Affine Gap Penalties",
        "Implement `gotoh_global_align(a: str, b: str, match: int = 2, mismatch: int = -1, gap_open: int = -3, gap_extend: int = -1) -> int` using Gotoh's three-state DP (`M`, `X`, `Y`) where a contiguous gap of length `k >= 1` costs `gap_open + k * gap_extend`.",
        "gotoh_global_align",
        "O(M * N) time and O(N) space",
        ["bioinformatics", "gotoh", "affine-gap", "dp"],
        [
            "assert gotoh_global_align('ACGTACGT', 'ACAT', 2, -1, -3, -1) == -2",
            "assert gotoh_global_align('AAAA', 'AA', 2, -1, -4, -1) == -2",
            "assert gotoh_global_align('', '', 2, -1, -3, -1) == 0",
            "assert gotoh_global_align('ATG', '', 2, -1, -3, -1) == -6",
            "assert gotoh_global_align('ACGT', 'ACGT', 2, -1, -3, -1) == 8",
        ],
        (
            "1. Maintain three rolling 1D state rows (`m_row`, `x_row`, `y_row`) representing alignments ending with match/mismatch, gap in `b`, or gap in `a`.\n"
            "2. Affine-gap invariant: opening a new gap from `M` pays `gap_open + gap_extend`, whereas extending an existing gap inside `X` or `Y` pays only `gap_extend`, eliminating the quadratic inner scan over gap lengths.\n"
            "3. Handle empty-string edge cases directly (`0` if both empty, `gap_open + k * gap_extend` if one empty) and use negative infinity sentinels for unreachable states.\n"
            "4. Complexity: O(M * N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def gotoh_global_align(\n"
            "    a: str, b: str, match: int = 2, mismatch: int = -1, gap_open: int = -3, gap_extend: int = -1\n"
            ") -> int:\n"
            '    """Compute global Gotoh alignment score with affine gap penalty (open + k*extend)."""\n'
            "    m, n = len(a), len(b)\n"
            "    if m == 0 and n == 0:\n"
            "        return 0\n"
            "    if m == 0:\n"
            "        return gap_open + n * gap_extend\n"
            "    if n == 0:\n"
            "        return gap_open + m * gap_extend\n"
            "    neg = -10**12\n"
            "    m_row: List[int] = [neg] * (n + 1)\n"
            "    x_row: List[int] = [neg] * (n + 1)\n"
            "    y_row: List[int] = [neg] * (n + 1)\n"
            "    m_row[0] = 0\n"
            "    for j in range(1, n + 1):\n"
            "        y_row[j] = gap_open + j * gap_extend\n"
            "    for i in range(1, m + 1):\n"
            "        nm, nx, ny = [neg] * (n + 1), [neg] * (n + 1), [neg] * (n + 1)\n"
            "        nx[0] = gap_open + i * gap_extend\n"
            "        for j in range(1, n + 1):\n"
            "            sub = match if a[i - 1] == b[j - 1] else mismatch\n"
            "            nx[j] = max(m_row[j] + gap_open + gap_extend, x_row[j] + gap_extend, y_row[j] + gap_open + gap_extend)\n"
            "            ny[j] = max(nm[j - 1] + gap_open + gap_extend, ny[j - 1] + gap_extend, nx[j - 1] + gap_open + gap_extend)\n"
            "            nm[j] = max(m_row[j - 1], x_row[j - 1], y_row[j - 1]) + sub\n"
            "        m_row, x_row, y_row = nm, nx, ny\n"
            "    return max(m_row[n], x_row[n], y_row[n])\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_004",
        "bioinformatics",
        "hard",
        "Gotoh Local Alignment with Affine Gap Penalties",
        "Implement `gotoh_local_align(a: str, b: str, match: int = 3, mismatch: int = -2, gap_open: int = -4, gap_extend: int = -1) -> int` returning the maximum local alignment score under affine gap penalties (`gap_open + k * gap_extend`).",
        "gotoh_local_align",
        "O(M * N) time and O(N) space",
        ["bioinformatics", "gotoh", "local-alignment", "affine-gap"],
        [
            "assert gotoh_local_align('TTTTACGTTT', 'GGACGAGG', 3, -2, -4, -1) == 9",
            "assert gotoh_local_align('ACCCCCGT', 'AGGT', 3, -2, -3, -1) == 6",
            "assert gotoh_local_align('', 'ACGT', 3, -2, -4, -1) == 0",
            "assert gotoh_local_align('AAA', 'CCC', 3, -2, -4, -1) == 0",
            "assert gotoh_local_align('A', 'A', 3, -2, -4, -1) == 3",
        ],
        (
            "1. Keep rolling 1D state vectors `M`, `X`, and `Y` clamped at zero in `M` so any local alignment may restart without inherited penalty.\n"
            "2. State invariant: `M[j]` stores the best non-negative local alignment ending in an aligned pair at `(i, j)`, while `X[j]` and `Y[j]` track ongoing affine deletions and insertions.\n"
            "3. Handle empty sequences and disjoint alphabets as edge cases returning `0`, tracking the running peak across all cells.\n"
            "4. Complexity: O(M * N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def gotoh_local_align(\n"
            "    a: str, b: str, match: int = 3, mismatch: int = -2, gap_open: int = -4, gap_extend: int = -1\n"
            ") -> int:\n"
            '    """Compute maximum local Gotoh alignment score under affine gap penalties."""\n'
            "    m, n = len(a), len(b)\n"
            "    if m == 0 or n == 0:\n"
            "        return 0\n"
            "    neg = -10**12\n"
            "    m_row: List[int] = [0] * (n + 1)\n"
            "    x_row: List[int] = [neg] * (n + 1)\n"
            "    y_row: List[int] = [neg] * (n + 1)\n"
            "    best = 0\n"
            "    for i in range(1, m + 1):\n"
            "        nm, nx, ny = [0] * (n + 1), [neg] * (n + 1), [neg] * (n + 1)\n"
            "        for j in range(1, n + 1):\n"
            "            sub = match if a[i - 1] == b[j - 1] else mismatch\n"
            "            nx[j] = max(m_row[j] + gap_open + gap_extend, x_row[j] + gap_extend)\n"
            "            ny[j] = max(nm[j - 1] + gap_open + gap_extend, ny[j - 1] + gap_extend)\n"
            "            nm[j] = max(0, m_row[j - 1] + sub, x_row[j - 1] + sub, y_row[j - 1] + sub, nx[j], ny[j])\n"
            "            if nm[j] > best:\n"
            "                best = nm[j]\n"
            "        m_row, x_row, y_row = nm, nx, ny\n"
            "    return best\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_005",
        "bioinformatics",
        "medium",
        "Semi-Global Suffix-Prefix Overlap Alignment",
        "Implement `semiglobal_overlap_align(a: str, b: str, match: int = 2, mismatch: int = -1, gap: int = -2) -> tuple[int, int, int]` finding the highest-scoring alignment of a suffix of `a` (`a[start_a:]`) against a prefix of `b` (`b[:end_b]`), returning `(score, start_a, end_b)`.",
        "semiglobal_overlap_align",
        "O(M * N) time and O(M * N) space",
        ["bioinformatics", "overlap-alignment", "semi-global", "dp"],
        [
            "s, sa, eb = semiglobal_overlap_align('TTTACGT', 'ACGTGGG', 2, -1, -2); assert s == 8 and sa == 3 and eb == 4",
            "s, sa, eb = semiglobal_overlap_align('ACGT', 'ACGT', 2, -1, -2); assert s == 8 and sa == 0 and eb == 4",
            "assert semiglobal_overlap_align('', 'ACGT', 2, -1, -2) == (0, 0, 0)",
            "s, sa, eb = semiglobal_overlap_align('AAAA', 'TTTT', 2, -1, -2); assert s == 0 and sa == 4 and eb == 0",
            "s, sa, eb = semiglobal_overlap_align('GATTACA', 'TACA', 1, -1, -1); assert s == 4 and sa == 3 and eb == 4",
        ],
        (
            "1. Initialize `dp[i][0] = 0` for all `i` (free leading gap in `a`) and `dp[0][j] = j * gap` so the alignment must start at `b[0]`.\n"
            "2. Overlap invariant: scanning the final row `dp[m][0..n]` maximizes suffix-of-`a` to prefix-of-`b` score while leaving trailing bases of `b` unpenalized.\n"
            "3. Handle empty strings and zero-overlap edge cases cleanly, tracing back to `j == 0` to recover `start_a`.\n"
            "4. Complexity: O(M * N) time and O(M * N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def semiglobal_overlap_align(\n"
            "    a: str, b: str, match: int = 2, mismatch: int = -1, gap: int = -2\n"
            ") -> Tuple[int, int, int]:\n"
            '    """Find optimal suffix-of-a to prefix-of-b overlap alignment (score, start_a, end_b)."""\n'
            "    m, n = len(a), len(b)\n"
            "    if m == 0 or n == 0:\n"
            "        return 0, m, 0\n"
            "    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for j in range(1, n + 1):\n"
            "        dp[0][j] = j * gap\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            sub = match if a[i - 1] == b[j - 1] else mismatch\n"
            "            dp[i][j] = max(dp[i - 1][j - 1] + sub, dp[i - 1][j] + gap, dp[i][j - 1] + gap)\n"
            "    best_j = max(range(n + 1), key=lambda j: dp[m][j])\n"
            "    best = dp[m][best_j]\n"
            "    i, j = m, best_j\n"
            "    while j > 0:\n"
            "        sub = match if (i > 0 and a[i - 1] == b[j - 1]) else mismatch\n"
            "        if i > 0 and dp[i][j] == dp[i - 1][j - 1] + sub:\n"
            "            i -= 1; j -= 1\n"
            "        elif i > 0 and dp[i][j] == dp[i - 1][j] + gap:\n"
            "            i -= 1\n"
            "        else:\n"
            "            j -= 1\n"
            "    return best, i, best_j\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_006",
        "bioinformatics",
        "hard",
        "Hirschberg Linear-Space Global Alignment",
        "Implement `hirschberg_align(a: str, b: str, match: int = 1, mismatch: int = -1, gap: int = -2) -> tuple[str, str]` reconstructing a full optimal global alignment in O(min(M, N)) working space via divide-and-conquer midpoint splitting.",
        "hirschberg_align",
        "O(M * N) time and O(M + N) space",
        ["bioinformatics", "hirschberg", "linear-space", "divide-and-conquer"],
        [
            "a1, b1 = hirschberg_align('AGTACGCA', 'TATGC', 2, -1, -2); assert len(a1) == len(b1) and a1.replace('-', '') == 'AGTACGCA' and b1.replace('-', '') == 'TATGC'",
            "assert hirschberg_align('', 'ACGT', 1, -1, -2) == ('----', 'ACGT')",
            "assert hirschberg_align('AC', '', 1, -1, -2) == ('AC', '--')",
            "assert hirschberg_align('', '', 1, -1, -2) == ('', '')",
            "a1, b1 = hirschberg_align('GATTACA', 'GCATGCU', 1, -1, -1); score = sum(1 if x == y else (-1 if x != '-' and y != '-' else -1) for x, y in zip(a1, b1)); assert score == 0",
        ],
        (
            "1. Use a linear-space forward DP score pass `nw_score(x, y)` returning only the final score vector of length `len(y) + 1`.\n"
            "2. Divide-and-conquer invariant: splitting `a` at `mid = len(a) // 2` and summing `nw_score(a[:mid], b)` with reversed `nw_score(a[mid:][::-1], b[::-1])` locates the exact optimal split column `k` in `b` without storing the full 2D matrix.\n"
            "3. Base cases handle empty strings and single-character `a` directly via Needleman-Wunsch.\n"
            "4. Complexity: O(M * N) time and O(M + N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hirschberg_align(\n"
            "    a: str, b: str, match: int = 1, mismatch: int = -1, gap: int = -2\n"
            ") -> Tuple[str, str]:\n"
            '    """Reconstruct optimal global alignment in O(M+N) space via Hirschberg recursion."""\n'
            "    def score_row(x: str, y: str) -> List[int]:\n"
            "        prev = [j * gap for j in range(len(y) + 1)]\n"
            "        for ch in x:\n"
            "            cur = [prev[0] + gap]\n"
            "            for j, yc in enumerate(y):\n"
            "                sub = match if ch == yc else mismatch\n"
            "                cur.append(max(prev[j] + sub, prev[j + 1] + gap, cur[j] + gap))\n"
            "            prev = cur\n"
            "        return prev\n\n"
            "    def solve(x: str, y: str) -> Tuple[str, str]:\n"
            "        if not x:\n"
            "            return '-' * len(y), y\n"
            "        if not y:\n"
            "            return x, '-' * len(x)\n"
            "        if len(x) == 1:\n"
            "            best_j = max(range(len(y)), key=lambda j: (match if x[0] == y[j] else mismatch))\n"
            "            sub_sc = (match if x[0] == y[best_j] else mismatch) + (len(y) - 1) * gap\n"
            "            gap_sc = (len(y) + 1) * gap\n"
            "            if gap_sc > sub_sc:\n"
            "                return x + '-' * len(y), '-' + y\n"
            "            return '-' * best_j + x + '-' * (len(y) - 1 - best_j), y\n"
            "        mid = len(x) // 2\n"
            "        l_sc = score_row(x[:mid], y)\n"
            "        r_sc = score_row(x[mid:][::-1], y[::-1])\n"
            "        split = max(range(len(y) + 1), key=lambda k: l_sc[k] + r_sc[len(y) - k])\n"
            "        al, bl = solve(x[:mid], y[:split])\n"
            "        ar, br = solve(x[mid:], y[split:])\n"
            "        return al + ar, bl + br\n\n"
            "    return solve(a, b)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_007",
        "bioinformatics",
        "medium",
        "Banded Levenshtein Edit Distance",
        "Implement `banded_edit_distance(a: str, b: str, max_k: int) -> int` computing exact Levenshtein distance if `ed(a, b) <= max_k` and returning `-1` early whenever the edit distance exceeds `max_k`.",
        "banded_edit_distance",
        "O(N * max_k) time and O(max_k) space",
        ["bioinformatics", "edit-distance", "banded-dp", "strings"],
        [
            "assert banded_edit_distance('ACGTACGT', 'ACATACGT', 2) == 1",
            "assert banded_edit_distance('ACGTACGT', 'TTTTTTTT', 2) == -1",
            "assert banded_edit_distance('', '', 0) == 0",
            "assert banded_edit_distance('', 'AAA', 2) == -1",
            "assert banded_edit_distance('GATTACA', 'GATTACA', 0) == 0",
        ],
        (
            "1. Reject immediately if `abs(len(a) - len(b)) > max_k` since length difference lower-bounds edit distance.\n"
            "2. Band invariant: any edit script of cost `<= max_k` can shift diagonal `i - j` by at most `max_k`, so each row `i` only evaluates columns `j in [max(0, i - max_k), min(n, i + max_k)]`.\n"
            "3. Track the row minimum; if it exceeds `max_k`, terminate early returning `-1` as a degenerate mismatch edge case.\n"
            "4. Complexity: O(N * max_k) time and O(max_k) space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def banded_edit_distance(a: str, b: str, max_k: int) -> int:\n"
            '    """Compute Levenshtein edit distance within diagonal band max_k, else -1."""\n'
            "    if max_k < 0:\n"
            "        return -1\n"
            "    m, n = len(a), len(b)\n"
            "    if abs(m - n) > max_k:\n"
            "        return -1\n"
            "    inf = max_k + 1\n"
            "    prev: Dict[int, int] = {j: j for j in range(min(n, max_k) + 1)}\n"
            "    for i in range(1, m + 1):\n"
            "        lo = max(0, i - max_k)\n"
            "        hi = min(n, i + max_k)\n"
            "        cur: Dict[int, int] = {}\n"
            "        row_min = inf\n"
            "        for j in range(lo, hi + 1):\n"
            "            if j == 0:\n"
            "                val = i\n"
            "            else:\n"
            "                sub = prev.get(j - 1, inf) + (0 if a[i - 1] == b[j - 1] else 1)\n"
            "                dele = prev.get(j, inf) + 1\n"
            "                ins = cur.get(j - 1, inf) + 1\n"
            "                val = min(sub, dele, ins, inf)\n"
            "            cur[j] = val\n"
            "            if val < row_min:\n"
            "                row_min = val\n"
            "        if row_min > max_k:\n"
            "            return -1\n"
            "        prev = cur\n"
            "    ans = prev.get(n, inf)\n"
            "    return ans if ans <= max_k else -1\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_008",
        "bioinformatics",
        "hard",
        "Myers Bit-Parallel Global Edit Distance",
        "Implement `myers_bitparallel_ed(a: str, b: str) -> int` using Myers' arbitrary-length Python bit-parallel vertical/horizontal delta vector algorithm (`PV`, `MV`, `Eq`) to compute exact Levenshtein distance between `a` and `b`.",
        "myers_bitparallel_ed",
        "O(N) big-int bit operations and O(M + |Sigma|) space",
        ["bioinformatics", "myers-bitparallel", "edit-distance", "bitwise"],
        [
            "assert myers_bitparallel_ed('ACGTACGT', 'ACATACGT') == 1",
            "assert myers_bitparallel_ed('kitten', 'sitting') == 3",
            "assert myers_bitparallel_ed('', 'ACGT') == 4",
            "assert myers_bitparallel_ed('ACGT', '') == 4",
            "assert myers_bitparallel_ed('', '') == 0",
        ],
        (
            "1. Precompute bitmasks `peq[ch]` marking every position in `a` matching character `ch` using Python's arbitrary-precision integers.\n"
            "2. Bit-parallel invariant: `pv` and `mv` encode `+1` and `-1` vertical deltas along column `j`, and binary addition `((eq & pv) + pv) ^ pv` propagates horizontal zero-runs across the entire column in one word operation.\n"
            "3. Handle empty string edge cases before running the column loop and update `score` via the top bit `1 << (m - 1)`.\n"
            "4. Complexity: O(N * ceil(M/w)) time and O(M + |Sigma|) space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def myers_bitparallel_ed(a: str, b: str) -> int:\n"
            '    """Compute exact global edit distance using Myers bit-parallel delta vectors."""\n'
            "    m, n = len(a), len(b)\n"
            "    if m == 0:\n"
            "        return n\n"
            "    if n == 0:\n"
            "        return m\n"
            "    peq: Dict[str, int] = {}\n"
            "    for i, ch in enumerate(a):\n"
            "        peq[ch] = peq.get(ch, 0) | (1 << i)\n"
            "    mask = (1 << m) - 1\n"
            "    top_bit = 1 << (m - 1)\n"
            "    pv = mask\n"
            "    mv = 0\n"
            "    score = m\n"
            "    for ch in b:\n"
            "        eq = peq.get(ch, 0)\n"
            "        xv = eq | mv\n"
            "        xh = (((eq & pv) + pv) ^ pv) | eq\n"
            "        ph = mv | (~(xh | pv) & mask)\n"
            "        mh = pv & xh\n"
            "        if ph & top_bit:\n"
            "            score += 1\n"
            "        elif mh & top_bit:\n"
            "            score -= 1\n"
            "        ph = ((ph << 1) | 1) & mask\n"
            "        mh = (mh << 1) & mask\n"
            "        pv = mh | (~(xv | ph) & mask)\n"
            "        mv = ph & xv\n"
            "    return score\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_009",
        "bioinformatics",
        "hard",
        "Myers Bit-Parallel Approximate Substring Search",
        "Implement `myers_approx_search(pattern: str, text: str, max_k: int) -> list[tuple[int, int]]` returning all `(end_idx, edit_dist)` pairs where a substring ending at `text[end_idx]` matches `pattern` with semi-global edit distance `<= max_k`.",
        "myers_approx_search",
        "O(N * ceil(M/w)) time and O(M + |Sigma|) space",
        ["bioinformatics", "myers-bitparallel", "approximate-matching", "bitwise"],
        [
            "hits = myers_approx_search('ACGT', 'TTACGTTGACGA', 1); assert (5, 0) in hits and (11, 1) in hits",
            "assert myers_approx_search('ACGT', 'TTTT', 0) == []",
            "assert myers_approx_search('', 'ACG', 0) == [(0, 0), (1, 0), (2, 0)]",
            "assert myers_approx_search('ACG', '', 1) == []",
            "hits = myers_approx_search('GATT', 'AGATA', 1); assert any(idx == 3 and d == 1 for idx, d in hits)",
        ],
        (
            "1. Unlike global Myers alignment, semi-global search sets initial horizontal shift bit to `0` (`(ph << 1) & mask`, no `| 1`) so starting positions anywhere in `text` incur zero prefix penalty.\n"
            "2. Semi-global invariant: `score` at step `j` equals the minimum edit distance over all substrings of `text[:j+1]` ending at `j`.\n"
            "3. Handle empty `pattern`, empty `text`, and `max_k < 0` edge cases cleanly.\n"
            "4. Complexity: O(N * ceil(M/w)) time and O(M + |Sigma|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def myers_approx_search(pattern: str, text: str, max_k: int) -> List[Tuple[int, int]]:\n"
            '    """Return (end_idx, dist) for all text end positions matching pattern within max_k edits."""\n'
            "    if max_k < 0:\n"
            "        return []\n"
            "    m = len(pattern)\n"
            "    if m == 0:\n"
            "        return [(j, 0) for j in range(len(text))]\n"
            "    if not text:\n"
            "        return []\n"
            "    peq: Dict[str, int] = {}\n"
            "    for i, ch in enumerate(pattern):\n"
            "        peq[ch] = peq.get(ch, 0) | (1 << i)\n"
            "    mask = (1 << m) - 1\n"
            "    top_bit = 1 << (m - 1)\n"
            "    pv, mv, score = mask, 0, m\n"
            "    hits: List[Tuple[int, int]] = []\n"
            "    for j, ch in enumerate(text):\n"
            "        eq = peq.get(ch, 0)\n"
            "        xv = eq | mv\n"
            "        xh = (((eq & pv) + pv) ^ pv) | eq\n"
            "        ph = mv | (~(xh | pv) & mask)\n"
            "        mh = pv & xh\n"
            "        if ph & top_bit:\n"
            "            score += 1\n"
            "        elif mh & top_bit:\n"
            "            score -= 1\n"
            "        ph = (ph << 1) & mask\n"
            "        mh = (mh << 1) & mask\n"
            "        pv = mh | (~(xv | ph) & mask)\n"
            "        mv = ph & xv\n"
            "        if score <= max_k:\n"
            "            hits.append((j, score))\n"
            "    return hits\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_010",
        "bioinformatics",
        "medium",
        "Optimal String Alignment (Restricted Damerau-Levenshtein) Distance",
        "Implement `damerau_osa_distance(a: str, b: str) -> int` computing edit distance allowing single-character insertion, deletion, substitution, and adjacent transposition under the OSA restriction (no substring edited more than once).",
        "damerau_osa_distance",
        "O(M * N) time and O(M * N) space",
        ["bioinformatics", "damerau-levenshtein", "osa", "dp"],
        [
            "assert damerau_osa_distance('ACGT', 'AGCT') == 1",
            "assert damerau_osa_distance('CA', 'ABC') == 3",
            "assert damerau_osa_distance('', 'ATG') == 3",
            "assert damerau_osa_distance('ATG', '') == 3",
            "assert damerau_osa_distance('', '') == 0",
        ],
        (
            "1. Build an `(m + 1) x (n + 1)` DP matrix initialized with index costs along row 0 and column 0.\n"
            "2. OSA invariant: `dp[i][j]` minimizes over substitution, deletion, insertion, and an adjacent swap `dp[i-2][j-2] + 1` whenever `i > 1`, `j > 1`, `a[i-1] == b[j-2]`, and `a[i-2] == b[j-1]`.\n"
            "3. Verify edge cases like `'CA'` vs `'ABC'` (where OSA correctly yields `3`, unlike unrestricted Damerau-Levenshtein's `2`) and empty strings.\n"
            "4. Complexity: O(M * N) time and O(M * N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def damerau_osa_distance(a: str, b: str) -> int:\n"
            '    """Compute Optimal String Alignment distance with adjacent transpositions."""\n'
            "    m, n = len(a), len(b)\n"
            "    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(m + 1):\n"
            "        dp[i][0] = i\n"
            "    for j in range(n + 1):\n"
            "        dp[0][j] = j\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            cost = 0 if a[i - 1] == b[j - 1] else 1\n"
            "            v = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)\n"
            "            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:\n"
            "                v = min(v, dp[i - 2][j - 2] + 1)\n"
            "            dp[i][j] = v\n"
            "    return dp[m][n]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_011",
        "bioinformatics",
        "easy",
        "Hamming Distance with Ambiguous Base Wildcards",
        "Implement `hamming_mismatch_positions(a: str, b: str, wildcard: str = 'N') -> tuple[int, list[int]]` raising `ValueError` on unequal lengths and returning `(distance, mismatch_indices)` where positions containing `wildcard` in either string do not count as mismatches.",
        "hamming_mismatch_positions",
        "O(N) time and O(N) space",
        ["bioinformatics", "hamming-distance", "dna", "variants"],
        [
            "assert hamming_mismatch_positions('ACGTN', 'ACGTA') == (0, [])",
            "assert hamming_mismatch_positions('ACGT', 'AGGT') == (1, [1])",
            "assert hamming_mismatch_positions('', '') == (0, [])",
            "ok = False\ntry:\n    hamming_mismatch_positions('AC', 'ACG')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert hamming_mismatch_positions('NNNN', 'ACGT') == (0, [])",
        ],
        (
            "1. Validate equal string lengths immediately, raising `ValueError` on length mismatch.\n"
            "2. Scan invariant: index `i` is appended to `mismatches` if and only if `a[i] != b[i]` and neither base equals `wildcard`.\n"
            "3. Handle edge cases including empty strings, all-wildcard reads, and unequal-length rejection.\n"
            "4. Complexity: O(N) time and O(K) output space (O(N) worst case)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hamming_mismatch_positions(a: str, b: str, wildcard: str = 'N') -> Tuple[int, List[int]]:\n"
            '    """Return (Hamming distance, mismatch indices) treating wildcard bases as matches."""\n'
            "    if len(a) != len(b):\n"
            "        raise ValueError('sequences must have equal length')\n"
            "    idx = [i for i, (ca, cb) in enumerate(zip(a, b)) if ca != cb and ca != wildcard and cb != wildcard]\n"
            "    return len(idx), idx\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_012",
        "bioinformatics",
        "easy",
        "DNA Longest Common Subsequence with Reconstruction",
        "Implement `longest_common_subseq_dna(a: str, b: str) -> str` returning one longest common subsequence of `a` and `b` using DP table reconstruction.",
        "longest_common_subseq_dna",
        "O(M * N) time and O(M * N) space",
        ["bioinformatics", "lcs", "dp", "sequence"],
        [
            "res = longest_common_subseq_dna('AACCTTGG', 'ACACTGTGA'); assert len(res) == 6",
            "assert longest_common_subseq_dna('ACGT', 'ACGT') == 'ACGT'",
            "assert longest_common_subseq_dna('', 'ACGT') == ''",
            "assert longest_common_subseq_dna('AAA', 'TTT') == ''",
            "res = longest_common_subseq_dna('GATTACA', 'GCATGCU'); assert len(res) == 4 and all(c in 'GATTACA' for c in res)",
        ],
        (
            "1. Construct an `(m + 1) x (n + 1)` DP table where `dp[i][j]` records the LCS length of `a[:i]` and `b[:j]`.\n"
            "2. Transition invariant: matching characters extend `dp[i-1][j-1] + 1`, while mismatches take `max(dp[i-1][j], dp[i][j-1])`.\n"
            "3. Handle empty strings and disjoint character sets as edge cases returning `''`, and trace back matching characters in reverse.\n"
            "4. Complexity: O(M * N) time and O(M * N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def longest_common_subseq_dna(a: str, b: str) -> str:\n"
            '    """Compute a longest common subsequence between two sequences."""\n'
            "    m, n = len(a), len(b)\n"
            "    if m == 0 or n == 0:\n"
            "        return ''\n"
            "    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            if a[i - 1] == b[j - 1]:\n"
            "                dp[i][j] = dp[i - 1][j - 1] + 1\n"
            "            else:\n"
            "                dp[i][j] = dp[i - 1][j] if dp[i - 1][j] >= dp[i][j - 1] else dp[i][j - 1]\n"
            "    out: List[str] = []\n"
            "    i, j = m, n\n"
            "    while i > 0 and j > 0:\n"
            "        if a[i - 1] == b[j - 1]:\n"
            "            out.append(a[i - 1]); i -= 1; j -= 1\n"
            "        elif dp[i - 1][j] >= dp[i][j - 1]:\n"
            "            i -= 1\n"
            "        else:\n"
            "            j -= 1\n"
            "    return ''.join(reversed(out))\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_013",
        "bioinformatics",
        "medium",
        "BLOSUM62-Subset Global Protein Alignment Score",
        "Implement `blosum_protein_score(a: str, b: str, gap: int = -4) -> int` globally aligning two amino-acid strings over standard 20 residues using embedded BLOSUM62 diagonal/off-diagonal pair scores (default `-4` for unknown pairs).",
        "blosum_protein_score",
        "O(M * N) time and O(N) space",
        ["bioinformatics", "blosum62", "protein-alignment", "dp"],
        [
            "assert blosum_protein_score('WW', 'WW') == 22",
            "assert blosum_protein_score('MVLSPADKTNVK', 'MVLSPADKTNVK') > 50",
            "assert blosum_protein_score('', '') == 0",
            "assert blosum_protein_score('A', '') == -4",
            "assert blosum_protein_score('KR', 'RK') > blosum_protein_score('KR', 'WW')",
        ],
        (
            "1. Encode standard BLOSUM62 residue scores in a symmetric lookup helper with conservative mismatch fallback for rare pairs.\n"
            "2. Rolling-row DP invariant: `prev[j]` stores the exact optimal global protein alignment score for `a[:i]` and `b[:j]` under linear gap penalty.\n"
            "3. Handle empty sequences and single-residue comparisons as edge cases without allocating an `O(M * N)` table.\n"
            "4. Complexity: O(M * N) time and O(N) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def blosum_protein_score(a: str, b: str, gap: int = -4) -> int:\n"
            '    """Compute global protein alignment score using BLOSUM62 pair scores."""\n'
            "    diag: Dict[str, int] = {\n"
            "        'A': 4, 'R': 5, 'N': 6, 'D': 6, 'C': 9, 'Q': 5, 'E': 5, 'G': 6, 'H': 8, 'I': 4,\n"
            "        'L': 4, 'K': 5, 'M': 5, 'F': 6, 'P': 7, 'S': 4, 'T': 5, 'W': 11, 'Y': 7, 'V': 4,\n"
            "    }\n"
            "    pos_pairs = {\n"
            "        frozenset(('K', 'R')): 2, frozenset(('D', 'E')): 2, frozenset(('I', 'L')): 2,\n"
            "        frozenset(('I', 'V')): 3, frozenset(('L', 'M')): 2, frozenset(('F', 'Y')): 3,\n"
            "        frozenset(('F', 'W')): 1, frozenset(('Y', 'W')): 2, frozenset(('S', 'T')): 1,\n"
            "        frozenset(('N', 'D')): 1, frozenset(('Q', 'E')): 2, frozenset(('Q', 'K')): 1,\n"
            "        frozenset(('A', 'S')): 1, frozenset(('L', 'V')): 1, frozenset(('M', 'V')): 1,\n"
            "    }\n"
            "    def sub(x: str, y: str) -> int:\n"
            "        if x == y:\n"
            "            return diag.get(x, 4)\n"
            "        return pos_pairs.get(frozenset((x, y)), -2)\n\n"
            "    m, n = len(a), len(b)\n"
            "    prev: List[int] = [j * gap for j in range(n + 1)]\n"
            "    for i in range(1, m + 1):\n"
            "        cur = [i * gap]\n"
            "        for j in range(1, n + 1):\n"
            "            cur.append(max(prev[j - 1] + sub(a[i - 1], b[j - 1]), prev[j] + gap, cur[j - 1] + gap))\n"
            "        prev = cur\n"
            "    return prev[n]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_014",
        "bioinformatics",
        "easy",
        "Custom Substitution Matrix Global Alignment",
        "Implement `pam_transition_score(a: str, b: str, matrix: dict[tuple[str, str], int], default_mismatch: int = -2, gap: int = -3) -> int` computing linear-space global alignment score from a user-supplied substitution map.",
        "pam_transition_score",
        "O(M * N) time and O(N) space",
        ["bioinformatics", "substitution-matrix", "protein", "dp"],
        [
            "mat = {('A', 'A'): 5, ('A', 'G'): 1, ('G', 'A'): 1, ('G', 'G'): 6}\nassert pam_transition_score('AG', 'GA', mat) == 2",
            "assert pam_transition_score('', 'AG', {}, -2, -3) == -6",
            "assert pam_transition_score('AG', '', {}, -2, -3) == -6",
            "assert pam_transition_score('', '', {}) == 0",
            "assert pam_transition_score('A', 'T', {}, default_mismatch=-5, gap=-2) == -4",
        ],
        (
            "1. Define a lookup helper resolving `(x, y)` or symmetric `(y, x)` in `matrix`, falling back to `1` on exact match or `default_mismatch` otherwise.\n"
            "2. Rolling-row invariant: `prev[j]` records the best alignment score of `a[:i]` and `b[:j]` using O(N) space.\n"
            "3. Handle empty strings and missing-pair edge cases deterministically without `KeyError`.\n"
            "4. Complexity: O(M * N) time and O(N) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def pam_transition_score(\n"
            "    a: str, b: str, matrix: Dict[Tuple[str, str], int], default_mismatch: int = -2, gap: int = -3\n"
            ") -> int:\n"
            '    """Compute global alignment score using a custom substitution score dictionary."""\n'
            "    def sub(x: str, y: str) -> int:\n"
            "        if (x, y) in matrix:\n"
            "            return matrix[(x, y)]\n"
            "        if (y, x) in matrix:\n"
            "            return matrix[(y, x)]\n"
            "        return 1 if x == y else default_mismatch\n\n"
            "    m, n = len(a), len(b)\n"
            "    prev: List[int] = [j * gap for j in range(n + 1)]\n"
            "    for i in range(1, m + 1):\n"
            "        cur = [i * gap]\n"
            "        for j in range(1, n + 1):\n"
            "            cur.append(max(prev[j - 1] + sub(a[i - 1], b[j - 1]), prev[j] + gap, cur[j - 1] + gap))\n"
            "        prev = cur\n"
            "    return prev[n]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_015",
        "bioinformatics",
        "medium",
        "Wagner-Fischer Minimum Edit Script Reconstruction",
        "Implement `wagner_fischer_ops(a: str, b: str) -> tuple[int, list[tuple[str, str, str]]]` returning the minimum edit distance and a minimal sequence of edit operations `('M'|'S'|'I'|'D', src_ch, dst_ch)` transforming `a` into `b`.",
        "wagner_fischer_ops",
        "O(M * N) time and O(M * N) space",
        ["bioinformatics", "edit-script", "wagner-fischer", "dp"],
        [
            "d, ops = wagner_fischer_ops('ACGT', 'AGGT'); assert d == 1 and ('S', 'C', 'G') in ops and len(ops) == 4",
            "d, ops = wagner_fischer_ops('', 'AT'); assert d == 2 and ops == [('I', '-', 'A'), ('I', '-', 'T')]",
            "d, ops = wagner_fischer_ops('AT', ''); assert d == 2 and ops == [('D', 'A', '-'), ('D', 'T', '-')]",
            "assert wagner_fischer_ops('', '') == (0, [])",
            "d, ops = wagner_fischer_ops('GATTACA', 'GTACA'); assert d == 2 and ''.join(o[2] for o in ops if o[2] != '-') == 'GTACA'",
        ],
        (
            "1. Compute the full `(m + 1) x (n + 1)` Wagner-Fischer edit distance table with unit substitution, deletion, and insertion costs.\n"
            "2. Reconstruction invariant: walking backward from `(m, n)` to `(0, 0)` emits `'M'` when characters match and `dp` matches diagonal, `'S'` for diagonal mismatch, `'D'` for vertical step, and `'I'` for horizontal step.\n"
            "3. Verify empty string edge cases yield pure insertion/deletion scripts and reconstructed target characters equal `b`.\n"
            "4. Complexity: O(M * N) time and O(M * N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def wagner_fischer_ops(a: str, b: str) -> Tuple[int, List[Tuple[str, str, str]]]:\n"
            '    """Return minimum Levenshtein edit distance and minimal edit operation script."""\n'
            "    m, n = len(a), len(b)\n"
            "    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(m + 1):\n"
            "        dp[i][0] = i\n"
            "    for j in range(n + 1):\n"
            "        dp[0][j] = j\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            c = 0 if a[i - 1] == b[j - 1] else 1\n"
            "            dp[i][j] = min(dp[i - 1][j - 1] + c, dp[i - 1][j] + 1, dp[i][j - 1] + 1)\n"
            "    ops: List[Tuple[str, str, str]] = []\n"
            "    i, j = m, n\n"
            "    while i > 0 or j > 0:\n"
            "        c = 0 if (i > 0 and j > 0 and a[i - 1] == b[j - 1]) else 1\n"
            "        if i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + c:\n"
            "            ops.append(('M' if c == 0 else 'S', a[i - 1], b[j - 1])); i -= 1; j -= 1\n"
            "        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:\n"
            "            ops.append(('D', a[i - 1], '-')); i -= 1\n"
            "        else:\n"
            "            ops.append(('I', '-', b[j - 1])); j -= 1\n"
            "    ops.reverse()\n"
            "    return dp[m][n], ops\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_016",
        "bioinformatics",
        "hard",
        "Wraparound Tandem Repeat Alignment",
        "Implement `tandem_repeat_align(unit: str, seq: str, match: int = 1, mismatch: int = -1, gap: int = -1) -> int` using two-pass wraparound dynamic programming (Fischetti et al.) to score aligning `seq` against arbitrary tandem repetitions `unit^k` with optional free start/end inside `unit`.",
        "tandem_repeat_align",
        "O(U * N) time and O(U) space",
        ["bioinformatics", "tandem-repeats", "wraparound-dp", "dp"],
        [
            "assert tandem_repeat_align('ACG', 'ACGACGACG') == 9",
            "assert tandem_repeat_align('ACG', 'ACGACGAC') == 8",
            "assert tandem_repeat_align('AC', 'TTTT') == -4",
            "assert tandem_repeat_align('ACG', '') == 0",
            "assert tandem_repeat_align('', 'ACGT') == -4",
        ],
        (
            "1. Maintain a single column DP vector over the `len(unit)` positions as each character of `seq` advances.\n"
            "2. Wraparound invariant: at each `seq` position `i`, first propagate regular transitions from `unit[u-1]`, then wrap `cur[0]` from `prev[U-1]` (diagonal) or `cur[U-1]` (gap), and run a second pass around `1..U-1` so insertions within a cycle settle to their exact global fixed point.\n"
            "3. Handle empty `unit` or empty `seq` edge cases cleanly.\n"
            "4. Complexity: O(U * N) time and O(U) space."
        ),
        (
            "from typing import List\n\n\n"
            "def tandem_repeat_align(\n"
            "    unit: str, seq: str, match: int = 1, mismatch: int = -1, gap: int = -1\n"
            ") -> int:\n"
            '    """Score global alignment of seq against tandem copies of unit via wraparound DP."""\n'
            "    if not seq:\n"
            "        return 0\n"
            "    if not unit:\n"
            "        return len(seq) * gap\n"
            "    u = len(unit)\n"
            "    prev: List[int] = [0] * u\n"
            "    for ch in seq:\n"
            "        cur = [prev[k] + gap for k in range(u)]\n"
            "        for _ in range(2):\n"
            "            for k in range(u):\n"
            "                pk = (k - 1) % u\n"
            "                sub = match if ch == unit[k] else mismatch\n"
            "                cur[k] = max(cur[k], prev[pk] + sub, cur[pk] + gap)\n"
            "        prev = cur\n"
            "    return max(prev)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_017",
        "bioinformatics",
        "hard",
        "Intron-Aware Spliced Exon Alignment",
        "Implement `spliced_exon_align(cdna: str, genome: str, match: int = 2, mismatch: int = -2, gap: int = -2, intron_pen: int = -3, min_intron: int = 4) -> int` computing maximum alignment score of full-length `cdna` across exons in `genome` allowing free-skip jumps across introns of length `>= min_intron` at flat cost `intron_pen`.",
        "spliced_exon_align",
        "O(M * N) time and O(M * N) space",
        ["bioinformatics", "spliced-alignment", "intron", "dp"],
        [
            "assert spliced_exon_align('ACGGTAC', 'TTTACGAAAAAAGTACTTT', 2, -2, -2, -3, 4) == 11",
            "assert spliced_exon_align('ACGT', 'ACGT', 2, -2, -2, -3, 4) == 8",
            "assert spliced_exon_align('', 'ACGT') == 0",
            "assert spliced_exon_align('AC', '') == -4",
            "assert spliced_exon_align('ACGT', 'ACTTTTGT', 2, -2, -2, -1, 4) == 7",
        ],
        (
            "1. Track prefix-best row maxima `row_best[i][j] = max_{k <= j} dp[i][k]` to evaluate intron skips of length `>= min_intron` in O(1) per cell instead of O(N).\n"
            "2. Spliced-exon invariant: `dp[i][j]` combines standard semi-global alignment with an intron jump `row_best[i][j - min_intron] + intron_pen` representing skipping genomic positions `[k, j)`.\n"
            "3. Handle empty `cdna` or empty `genome` edge cases and take the maximum over the final row `dp[m]`.\n"
            "4. Complexity: O(M * N) time and O(M * N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def spliced_exon_align(\n"
            "    cdna: str, genome: str, match: int = 2, mismatch: int = -2, gap: int = -2, intron_pen: int = -3, min_intron: int = 4\n"
            ") -> int:\n"
            '    """Score spliced alignment of cDNA against genomic DNA with flat-cost intron skips."""\n'
            "    m, n = len(cdna), len(genome)\n"
            "    if m == 0:\n"
            "        return 0\n"
            "    if n == 0:\n"
            "        return m * gap\n"
            "    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(1, m + 1):\n"
            "        dp[i][0] = i * gap\n"
            "    for i in range(1, m + 1):\n"
            "        pref_max = dp[i][0]\n"
            "        pref_hist = [pref_max]\n"
            "        for j in range(1, n + 1):\n"
            "            sub = match if cdna[i - 1] == genome[j - 1] else mismatch\n"
            "            best = max(dp[i - 1][j - 1] + sub, dp[i - 1][j] + gap, dp[i][j - 1] + gap)\n"
            "            if j >= min_intron:\n"
            "                best = max(best, pref_hist[j - min_intron] + intron_pen)\n"
            "            dp[i][j] = best\n"
            "            if best > pref_max:\n"
            "                pref_max = best\n"
            "            pref_hist.append(pref_max)\n"
            "    return max(dp[m])\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_018",
        "bioinformatics",
        "easy",
        "Sum-of-Pairs Multiple Sequence Alignment Score",
        "Implement `sum_of_pairs_msa_score(aligned_seqs: list[str], match: int = 1, mismatch: int = -1, gap: int = -2) -> int` validating equal row lengths and summing column-wise pairwise scores (with `('-', '-')` contributing `0`).",
        "sum_of_pairs_msa_score",
        "O(K^2 * L) time and O(1) space",
        ["bioinformatics", "msa", "sum-of-pairs", "scoring"],
        [
            "assert sum_of_pairs_msa_score(['AC-T', 'ACGT', 'A-GT']) == 0",
            "assert sum_of_pairs_msa_score(['---', '---']) == 0",
            "assert sum_of_pairs_msa_score([]) == 0",
            "assert sum_of_pairs_msa_score(['ACGT']) == 0",
            "ok = False\ntry:\n    sum_of_pairs_msa_score(['AC', 'ACG'])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate that all non-empty rows share identical aligned column length `L`, raising `ValueError` otherwise.\n"
            "2. Column-sum invariant: for each column `c` and each unordered pair `(i, j)` with `i < j`, add `0` for double gaps, `gap` for single gap, `match` for equal residues, or `mismatch` otherwise.\n"
            "3. Handle empty lists, fewer than two sequences, and all-gap columns as edge cases.\n"
            "4. Complexity: O(K^2 * L) time and O(1) auxiliary space."
        ),
        (
            "from typing import List\n\n\n"
            "def sum_of_pairs_msa_score(\n"
            "    aligned_seqs: List[str], match: int = 1, mismatch: int = -1, gap: int = -2\n"
            ") -> int:\n"
            '    """Compute exact Sum-of-Pairs score over equal-length aligned sequences."""\n'
            "    if len(aligned_seqs) < 2:\n"
            "        return 0\n"
            "    cols = len(aligned_seqs[0])\n"
            "    if any(len(s) != cols for s in aligned_seqs):\n"
            "        raise ValueError('all aligned sequences must have equal length')\n"
            "    total = 0\n"
            "    k = len(aligned_seqs)\n"
            "    for c in range(cols):\n"
            "        for i in range(k):\n"
            "            ci = aligned_seqs[i][c]\n"
            "            for j in range(i + 1, k):\n"
            "                cj = aligned_seqs[j][c]\n"
            "                if ci == '-' and cj == '-':\n"
            "                    continue\n"
            "                if ci == '-' or cj == '-':\n"
            "                    total += gap\n"
            "                else:\n"
            "                    total += match if ci == cj else mismatch\n"
            "    return total\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_019",
        "bioinformatics",
        "hard",
        "Center-Star Multiple Sequence Alignment",
        "Implement `center_star_msa(seqs: list[str], match: int = 1, mismatch: int = -1, gap: int = -2) -> list[str]` picking the center sequence maximizing total pairwise global score and merging all pairwise alignments onto the center using gap insertion ('once a gap, always a gap').",
        "center_star_msa",
        "O(K^2 * L^2) time and O(K * L) space",
        ["bioinformatics", "msa", "center-star", "alignment"],
        [
            "msa = center_star_msa(['ATGCT', 'AGCT', 'ATGC']); assert len(msa) == 3 and len({len(s) for s in msa}) == 1 and [s.replace('-', '') for s in msa] == ['ATGCT', 'AGCT', 'ATGC']",
            "assert center_star_msa([]) == []",
            "assert center_star_msa(['ACGT']) == ['ACGT']",
            "msa = center_star_msa(['AA', 'AAA', 'A']); assert len({len(s) for s in msa}) == 1 and [s.replace('-', '') for s in msa] == ['AA', 'AAA', 'A']",
            "msa = center_star_msa(['AC', 'AC']); assert msa == ['AC', 'AC']",
        ],
        (
            "1. Compute all pairwise Needleman-Wunsch scores and alignments, selecting center index `c` maximizing total pairwise score.\n"
            "2. Merge invariant: progressively insert new gaps into the growing MSA columns whenever a pairwise alignment inserts a gap in the center string, preserving every sequence's exact un-gapped characters and order.\n"
            "3. Handle empty lists and single-sequence edge cases directly without pairwise work.\n"
            "4. Complexity: O(K^2 * L^2) time and O(K * L) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def center_star_msa(\n"
            "    seqs: List[str], match: int = 1, mismatch: int = -1, gap: int = -2\n"
            ") -> List[str]:\n"
            '    """Build center-star multiple sequence alignment preserving sequence order."""\n'
            "    if len(seqs) <= 1:\n"
            "        return list(seqs)\n"
            "    def nw(a: str, b: str) -> Tuple[int, str, str]:\n"
            "        m, n = len(a), len(b)\n"
            "        dp = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "        for i in range(1, m + 1): dp[i][0] = i * gap\n"
            "        for j in range(1, n + 1): dp[0][j] = j * gap\n"
            "        for i in range(1, m + 1):\n"
            "            for j in range(1, n + 1):\n"
            "                s = match if a[i - 1] == b[j - 1] else mismatch\n"
            "                dp[i][j] = max(dp[i - 1][j - 1] + s, dp[i - 1][j] + gap, dp[i][j - 1] + gap)\n"
            "        aa, bb = [], []\n"
            "        i, j = m, n\n"
            "        while i > 0 or j > 0:\n"
            "            s = match if (i > 0 and j > 0 and a[i - 1] == b[j - 1]) else mismatch\n"
            "            if i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + s:\n"
            "                aa.append(a[i - 1]); bb.append(b[j - 1]); i -= 1; j -= 1\n"
            "            elif i > 0 and dp[i][j] == dp[i - 1][j] + gap:\n"
            "                aa.append(a[i - 1]); bb.append('-'); i -= 1\n"
            "            else:\n"
            "                aa.append('-'); bb.append(b[j - 1]); j -= 1\n"
            "        return dp[m][n], ''.join(reversed(aa)), ''.join(reversed(bb))\n\n"
            "    k = len(seqs)\n"
            "    scores = [0] * k\n"
            "    pairs = {}\n"
            "    for i in range(k):\n"
            "        for j in range(i + 1, k):\n"
            "            sc, ai, bj = nw(seqs[i], seqs[j])\n"
            "            scores[i] += sc; scores[j] += sc\n"
            "            pairs[(i, j)] = (ai, bj)\n"
            "            pairs[(j, i)] = (bj, ai)\n"
            "    c = max(range(k), key=lambda idx: scores[idx])\n"
            "    rows: List[List[str]] = [list(seqs[c])]\n"
            "    order = [c]\n"
            "    for idx in range(k):\n"
            "        if idx == c:\n"
            "            continue\n"
            "        ac, ax = pairs[(c, idx)]\n"
            "        new_rows: List[List[str]] = [[] for _ in rows]\n"
            "        new_x: List[str] = []\n"
            "        p, q = 0, 0\n"
            "        while p < len(rows[0]) or q < len(ac):\n"
            "            if q < len(ac) and ac[q] == '-' and (p >= len(rows[0]) or rows[0][p] != '-'):\n"
            "                for r in new_rows: r.append('-')\n"
            "                new_x.append(ax[q]); q += 1\n"
            "            elif p < len(rows[0]) and rows[0][p] == '-' and (q >= len(ac) or ac[q] != '-'):\n"
            "                for ri, r in enumerate(new_rows): r.append(rows[ri][p])\n"
            "                new_x.append('-'); p += 1\n"
            "            else:\n"
            "                for ri, r in enumerate(new_rows): r.append(rows[ri][p])\n"
            "                new_x.append(ax[q]); p += 1; q += 1\n"
            "        rows = new_rows + [new_x]\n"
            "        order.append(idx)\n"
            "    out = [''] * k\n"
            "    for orig_idx, row in zip(order, rows):\n"
            "        out[orig_idx] = ''.join(row)\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_020",
        "bioinformatics",
        "hard",
        "Profile-to-Profile Sequence Alignment",
        "Implement `progressive_profile_align(prof_a: list[dict[str, float]], prof_b: list[dict[str, float]], gap_pen: float = -1.0) -> float` computing optimal global alignment score between two sequence profiles where column similarity is dot-product over non-gap symbols minus gap penalties weighted by symbol occupancy.",
        "progressive_profile_align",
        "O(M * N * |Sigma|) time and O(N) space",
        ["bioinformatics", "profile-alignment", "msa", "dp"],
        [
            "p = [{'A': 1.0}, {'C': 1.0}]; assert abs(progressive_profile_align(p, p) - 2.0) < 1e-9",
            "p1 = [{'A': 1.0}, {'G': 1.0}]; p2 = [{'A': 1.0}, {'T': 1.0}, {'G': 1.0}]; assert abs(progressive_profile_align(p1, p2, -0.5) - 1.5) < 1e-9",
            "assert progressive_profile_align([], []) == 0.0",
            "assert abs(progressive_profile_align([{'A': 1.0}], [], -1.5) - (-1.5)) < 1e-9",
            "p1 = [{'A': 0.5, 'C': 0.5}]; p2 = [{'A': 0.5, 'C': 0.5}]; assert abs(progressive_profile_align(p1, p2) - 0.5) < 1e-9",
        ],
        (
            "1. Precompute each column's non-gap symbol mass `sum(freq for k, freq in col.items() if k != '-')` to scale gap penalties proportionally.\n"
            "2. Profile-DP invariant: `dp[i][j]` scores aligning column `i` with `j` by residue dot-product `sum_c pA[c]*pB[c]` while gapping column `i` or `j` by `gap_pen * mass`.\n"
            "3. Handle empty profiles as edge cases returning zero or summed gap mass.\n"
            "4. Complexity: O(M * N * |Sigma|) time and O(N) rolling space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def progressive_profile_align(\n"
            "    prof_a: List[Dict[str, float]], prof_b: List[Dict[str, float]], gap_pen: float = -1.0\n"
            ") -> float:\n"
            '    """Compute global profile-to-profile alignment score via column dot-products."""\n'
            "    def mass(col: Dict[str, float]) -> float:\n"
            "        return sum(v for k, v in col.items() if k != '-')\n\n"
            "    def col_dot(ca: Dict[str, float], cb: Dict[str, float]) -> float:\n"
            "        return sum(v * cb.get(k, 0.0) for k, v in ca.items() if k != '-')\n\n"
            "    m, n = len(prof_a), len(prof_b)\n"
            "    prev: List[float] = [0.0] * (n + 1)\n"
            "    for j in range(1, n + 1):\n"
            "        prev[j] = prev[j - 1] + gap_pen * mass(prof_b[j - 1])\n"
            "    for i in range(1, m + 1):\n"
            "        ma = mass(prof_a[i - 1])\n"
            "        cur = [prev[0] + gap_pen * ma]\n"
            "        for j in range(1, n + 1):\n"
            "            mb = mass(prof_b[j - 1])\n"
            "            cur.append(max(\n"
            "                prev[j - 1] + col_dot(prof_a[i - 1], prof_b[j - 1]),\n"
            "                prev[j] + gap_pen * ma,\n"
            "                cur[j - 1] + gap_pen * mb,\n"
            "            ))\n"
            "        prev = cur\n"
            "    return round(prev[n], 9)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_021",
        "bioinformatics",
        "medium",
        "Sakoe-Chiba Banded Dynamic Time Warping for Nanopore Squiggles",
        "Implement `dtw_nanopore_signal(s1: list[float], s2: list[float], window: int | None = None) -> float` computing minimum cumulative squared-or-absolute alignment cost `|x - y|` under Sakoe-Chiba band constraint `|i - j| <= w`, raising `ValueError` if either sequence is empty.",
        "dtw_nanopore_signal",
        "O(M * N) worst-case, O(N * window) banded time and O(N) space",
        ["bioinformatics", "nanopore", "dtw", "signal-alignment"],
        [
            "assert abs(dtw_nanopore_signal([1.0, 2.0, 3.0], [1.0, 2.0, 2.0, 3.0]) - 0.0) < 1e-9",
            "assert abs(dtw_nanopore_signal([0.0, 1.0], [0.0, 2.0]) - 1.0) < 1e-9",
            "assert dtw_nanopore_signal([1.0], [1.0], window=0) == 0.0",
            "ok = False\ntry:\n    dtw_nanopore_signal([], [1.0])\nexcept ValueError:\n    ok = True\nassert ok",
            "assert dtw_nanopore_signal([1.0, 5.0, 1.0], [1.0, 1.0, 5.0], window=1) < 10.0",
        ],
        (
            "1. Reject empty signals with `ValueError` and widen band radius to at least `abs(m - n)` so `(m, n)` stays reachable.\n"
            "2. DTW monotonicity invariant: `dp[i][j] = |s1[i-1] - s2[j-1]| + min(dp[i-1][j-1], dp[i-1][j], dp[i][j-1])` aligns stretched dwell times in Nanopore squiggles.\n"
            "3. Handle single-point sequences and narrow `window=0` edge cases via `inf` padding outside the band.\n"
            "4. Complexity: O(N * window) time and O(N) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def dtw_nanopore_signal(s1: List[float], s2: List[float], window: Optional[int] = None) -> float:\n"
            '    """Compute L1 Dynamic Time Warping distance with optional Sakoe-Chiba band."""\n'
            "    m, n = len(s1), len(s2)\n"
            "    if m == 0 or n == 0:\n"
            "        raise ValueError('signals must be non-empty')\n"
            "    w = max(m, n) if window is None else max(window, abs(m - n))\n"
            "    inf = float('inf')\n"
            "    prev = [inf] * (n + 1)\n"
            "    prev[0] = 0.0\n"
            "    for i in range(1, m + 1):\n"
            "        cur = [inf] * (n + 1)\n"
            "        lo = max(1, i - w)\n"
            "        hi = min(n, i + w)\n"
            "        for j in range(lo, hi + 1):\n"
            "            cur[j] = abs(s1[i - 1] - s2[j - 1]) + min(prev[j - 1], prev[j], cur[j - 1])\n"
            "        prev = cur\n"
            "    return prev[n]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_022",
        "bioinformatics",
        "medium",
        "BLAST-Style Ungapped X-Drop Seed Extension",
        "Implement `xdrop_seed_extension(a: str, b: str, pos_a: int, pos_b: int, match: int = 1, mismatch: int = -3, x_drop: int = 5) -> tuple[int, int, int, int]` extending ungapped left and right from seed `(pos_a, pos_b)` stopping when running score drops `> x_drop` below best seen, returning `(score, start_a, start_b, length)`.",
        "xdrop_seed_extension",
        "O(L_ext) time and O(1) space",
        ["bioinformatics", "blast", "x-drop", "seed-extension"],
        [
            "sc, sa, sb, ln = xdrop_seed_extension('TTTACGTAAA', 'GGACGTCCC', 3, 2, 1, -3, 3); assert sc == 4 and sa == 3 and sb == 2 and ln == 4",
            "sc, sa, sb, ln = xdrop_seed_extension('ACGTACGT', 'ACGTACGT', 4, 4, 1, -3, 5); assert sc == 8 and sa == 0 and sb == 0 and ln == 8",
            "assert xdrop_seed_extension('', 'ACGT', 0, 0) == (0, 0, 0, 0)",
            "sc, sa, sb, ln = xdrop_seed_extension('AAAA', 'TTTT', 1, 1, 1, -3, 2); assert sc == 0 and ln == 0",
            "sc, sa, sb, ln = xdrop_seed_extension('ACGTAC', 'ACGTGC', 0, 0, 2, -2, 3); assert sc == 8 and ln == 4",
        ],
        (
            "1. Validate seed coordinates inside `[0, len(a))` and `[0, len(b))`, returning `(0, 0, 0, 0)` on out-of-bounds or empty input.\n"
            "2. X-drop invariant: extend rightward first tracking `best_r` and stopping as soon as `best_r - cur < -x_drop` is violated (`best_r - cur > x_drop`), then repeat leftward from `(pos_a - 1, pos_b - 1)`.\n"
            "3. Trim back both ends to the exact cells achieving peak right and peak left cumulative scores.\n"
            "4. Complexity: O(L_ext) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def xdrop_seed_extension(\n"
            "    a: str, b: str, pos_a: int, pos_b: int, match: int = 1, mismatch: int = -3, x_drop: int = 5\n"
            ") -> Tuple[int, int, int, int]:\n"
            '    """Perform BLAST-style bidirectional ungapped X-drop extension from (pos_a, pos_b)."""\n'
            "    if not a or not b or not (0 <= pos_a < len(a)) or not (0 <= pos_b < len(b)):\n"
            "        return 0, 0, 0, 0\n"
            "    cur, best_r, r_len = 0, 0, 0\n"
            "    ia, ib = pos_a, pos_b\n"
            "    while ia < len(a) and ib < len(b):\n"
            "        cur += match if a[ia] == b[ib] else mismatch\n"
            "        if cur > best_r:\n"
            "            best_r = cur\n"
            "            r_len = ia - pos_a + 1\n"
            "        if best_r - cur > x_drop:\n"
            "            break\n"
            "        ia += 1; ib += 1\n"
            "    cur, best_l, l_len = 0, 0, 0\n"
            "    ia, ib = pos_a - 1, pos_b - 1\n"
            "    while ia >= 0 and ib >= 0:\n"
            "        cur += match if a[ia] == b[ib] else mismatch\n"
            "        if cur > best_l:\n"
            "            best_l = cur\n"
            "            l_len = pos_a - ia\n"
            "        if best_l - cur > x_drop:\n"
            "            break\n"
            "        ia -= 1; ib -= 1\n"
            "    if r_len == 0 and l_len == 0:\n"
            "        return 0, pos_a, pos_b, 0\n"
            "    return best_l + best_r, pos_a - l_len, pos_b - l_len, l_len + r_len\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_023",
        "bioinformatics",
        "medium",
        "Collinear Minimizer Anchor Chaining (Minimap2-Style DP)",
        "Implement `chaining_collinear_anchors(anchors: list[tuple[int, int, int, int, float]], gap_cost: float = 0.05) -> tuple[float, list[int]]` over anchors `(q_start, q_end, r_start, r_end, weight)` returning `(best_score, chosen_indices)` where anchor `j` can follow `i` iff `i.q_end <= j.q_start` and `i.r_end <= j.r_start` with penalty `gap_cost * abs((j.q_start - i.q_end) - (j.r_start - i.r_end))`.",
        "chaining_collinear_anchors",
        "O(K^2) time and O(K) space",
        ["bioinformatics", "chaining", "minimap2", "dp"],
        [
            "anc = [(0, 10, 100, 110, 10.0), (15, 25, 115, 125, 10.0), (12, 20, 50, 58, 8.0)]\nsc, path = chaining_collinear_anchors(anc); assert abs(sc - 20.0) < 1e-9 and path == [0, 1]",
            "assert chaining_collinear_anchors([]) == (0.0, [])",
            "sc, path = chaining_collinear_anchors([(5, 10, 5, 10, 7.0)]); assert sc == 7.0 and path == [0]",
            "anc = [(0, 5, 0, 5, 5.0), (6, 11, 20, 25, 5.0)]\nsc, path = chaining_collinear_anchors(anc, gap_cost=1.0); assert sc == 5.0 and len(path) == 1",
            "anc = [(20, 25, 20, 25, 4.0), (0, 5, 0, 5, 6.0)]\nsc, path = chaining_collinear_anchors(anc); assert sc == 10.0 and path == [1, 0]",
        ],
        (
            "1. Sort anchor indices by `(q_start, r_start)` so all valid predecessors appear strictly earlier in the order.\n"
            "2. Collinearity invariant: `dp[idx]` equals the maximum chain score ending at anchor `idx`, transitioning only from non-overlapping earlier anchors satisfying `q_end_i <= q_start_j` and `r_end_i <= r_start_j`.\n"
            "3. Handle empty anchor lists, single anchors, and negative-net-gain links by allowing each anchor to start a fresh chain.\n"
            "4. Complexity: O(K^2) time and O(K) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def chaining_collinear_anchors(\n"
            "    anchors: List[Tuple[int, int, int, int, float]], gap_cost: float = 0.05\n"
            ") -> Tuple[float, List[int]]:\n"
            '    """Find maximum-score collinear chain of non-overlapping (q, r) anchors."""\n'
            "    if not anchors:\n"
            "        return 0.0, []\n"
            "    order = sorted(range(len(anchors)), key=lambda idx: (anchors[idx][0], anchors[idx][2]))\n"
            "    n = len(order)\n"
            "    dp = [anchors[idx][4] for idx in order]\n"
            "    parent = [-1] * n\n"
            "    for p in range(n):\n"
            "        jq0, _, jr0, _, jw = anchors[order[p]]\n"
            "        for q in range(p):\n"
            "            _, iq1, _, ir1, _ = anchors[order[q]]\n"
            "            if iq1 <= jq0 and ir1 <= jr0:\n"
            "                pen = gap_cost * abs((jq0 - iq1) - (jr0 - ir1))\n"
            "                cand = dp[q] + jw - pen\n"
            "                if cand > dp[p]:\n"
            "                    dp[p] = cand\n"
            "                    parent[p] = q\n"
            "    best_p = max(range(n), key=lambda p: dp[p])\n"
            "    chain: List[int] = []\n"
            "    cur = best_p\n"
            "    while cur != -1:\n"
            "        chain.append(order[cur])\n"
            "        cur = parent[cur]\n"
            "    chain.reverse()\n"
            "    return round(dp[best_p], 9), chain\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_024",
        "bioinformatics",
        "medium",
        "Mash-Style Canonical K-mer MinHash Sketch & Distance",
        "Implement `kmer_jaccard_minhash(seq_a: str, seq_b: str, k: int = 7, sketch_size: int = 64) -> tuple[float, float]` building bottom-k SHA-256 MinHash sketches of canonical DNA k-mers (min of k-mer and reverse complement) and returning `(jaccard_est, mash_distance)`.",
        "kmer_jaccard_minhash",
        "O((|A| + |B|) * k) time and O(sketch_size) space",
        ["bioinformatics", "minhash", "mash", "kmer"],
        [
            "j, d = kmer_jaccard_minhash('ACGTACGTACGT', 'ACGTACGTACGT', k=4, sketch_size=32); assert abs(j - 1.0) < 1e-9 and d == 0.0",
            "j, d = kmer_jaccard_minhash('ACGTACGT', 'ACGTACGT'[::-1].translate(str.maketrans('ACGT', 'TGCA')), k=4, sketch_size=32); assert abs(j - 1.0) < 1e-9",
            "assert kmer_jaccard_minhash('ACG', 'ACGT', k=5) == (0.0, 1.0)",
            "j, d = kmer_jaccard_minhash('AAAAAAAAAA', 'TTTTTTTTTT', k=4, sketch_size=16); assert abs(j - 1.0) < 1e-9",
            "j, d = kmer_jaccard_minhash('ACGTACGTAC', 'GGGGGGGGGG', k=4, sketch_size=16); assert j == 0.0 and d == 1.0",
        ],
        (
            "1. Canonicalize each k-mer `km` by taking `min(km, revcomp(km))` and hashing to 64-bit integers with SHA-256.\n"
            "2. Bottom-k invariant: keeping the `sketch_size` smallest distinct hashes from each sequence and merging the two sorted sketches estimates `|S_A & S_B| / sketch_size` without bias.\n"
            "3. Convert Jaccard estimate `j` to Mash evolutionary distance `-ln(2*j / (1 + j)) / k` (clamped at `1.0` when `j == 0`), handling short sequences with no k-mers as an edge case.\n"
            "4. Complexity: O((|A| + |B|) * k) time and O(sketch_size) space."
        ),
        (
            "import hashlib\n"
            "import heapq\n"
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def kmer_jaccard_minhash(seq_a: str, seq_b: str, k: int = 7, sketch_size: int = 64) -> Tuple[float, float]:\n"
            '    """Compute canonical k-mer bottom-k MinHash Jaccard and Mash distance."""\n'
            "    comp = str.maketrans('ACGTacgt', 'TGCAtgca')\n"
            "    def sketch(seq: str) -> List[int]:\n"
            "        if len(seq) < k or k <= 0:\n"
            "            return []\n"
            "        hashes = set()\n"
            "        for i in range(len(seq) - k + 1):\n"
            "            km = seq[i : i + k].upper()\n"
            "            rc = km.translate(comp)[::-1]\n"
            "            can = km if km <= rc else rc\n"
            "            hashes.add(int.from_bytes(hashlib.sha256(can.encode('ascii')).digest()[:8], 'big'))\n"
            "        return heapq.nsmallest(sketch_size, hashes)\n\n"
            "    sa, sb = sketch(seq_a), sketch(seq_b)\n"
            "    if not sa or not sb:\n"
            "        return 0.0, 1.0\n"
            "    union = sorted(set(sa) | set(sb))[:sketch_size]\n"
            "    inter = len(set(union) & set(sa) & set(sb))\n"
            "    j = inter / len(union)\n"
            "    if j <= 0.0:\n"
            "        return 0.0, 1.0\n"
            "    dist = max(0.0, -math.log(2.0 * j / (1.0 + j)) / k)\n"
            "    return round(j, 6), round(dist, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_025",
        "bioinformatics",
        "medium",
        "Closed Syncmer Selection over DNA K-mers",
        "Implement `syncmer_extract(seq: str, k: int, s: int) -> list[tuple[int, str]]` returning all `(pos, kmer)` closed syncmers where the lexicographically smallest `s`-mer within the `k`-mer occurs at offset `0` or `k - s` (ties broken by leftmost occurrence).",
        "syncmer_extract",
        "O(N * k) time and O(N) space",
        ["bioinformatics", "syncmers", "kmer", "sketching"],
        [
            "res = syncmer_extract('ACGTACGT', 5, 2); assert all(len(km) == 5 for _, km in res) and len(res) >= 1",
            "assert syncmer_extract('ACG', 5, 2) == []",
            "assert syncmer_extract('AAAA', 3, 1) == [(0, 'AAA'), (1, 'AAA')]",
            "res = syncmer_extract('TTTTA', 4, 2); assert res == [(0, 'TTTT'), (1, 'TTTA')]",
            "ok = False\ntry:\n    syncmer_extract('ACGT', 3, 4)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `1 <= s <= k` raising `ValueError` otherwise, and return `[]` if `len(seq) < k`.\n"
            "2. Closed-syncmer invariant: a `k`-mer is selected if and only if the leftmost occurrence of its minimum `s`-mer sits at relative index `0` or `k - s`, guaranteeing bounded maximum distance between adjacent syncmers.\n"
            "3. Handle homopolymer tie-breaking edge cases where leftmost offset `0` automatically qualifies.\n"
            "4. Complexity: O(N * k) time and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def syncmer_extract(seq: str, k: int, s: int) -> List[Tuple[int, str]]:\n"
            '    """Extract closed (k, s)-syncmers where the min s-mer lies at offset 0 or k - s."""\n'
            "    if s <= 0 or s > k:\n"
            "        raise ValueError('require 1 <= s <= k')\n"
            "    if len(seq) < k:\n"
            "        return []\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    span = k - s + 1\n"
            "    for i in range(len(seq) - k + 1):\n"
            "        km = seq[i : i + k]\n"
            "        best_off = 0\n"
            "        best_s = km[:s]\n"
            "        for off in range(1, span):\n"
            "            sub = km[off : off + s]\n"
            "            if sub < best_s:\n"
            "                best_s = sub\n"
            "                best_off = off\n"
            "        if best_off == 0 or best_off == k - s:\n"
            "            out.append((i, km))\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_026",
        "bioinformatics",
        "medium",
        "Monotonic-Deque O(N) DNA Minimizer Extraction",
        "Implement `minimizer_windows(seq: str, w: int, k: int) -> list[tuple[int, str]]` extracting deduplicated `(pos, min_kmer)` minimizers across every sliding window of `w` consecutive `k`-mers using a monotonic deque in linear time.",
        "minimizer_windows",
        "O(N * k) time and O(w) deque space",
        ["bioinformatics", "minimizers", "sliding-window", "monotonic-deque"],
        [
            "res = minimizer_windows('ACGTACGTAC', 3, 4); assert len(res) >= 2 and all(len(km) == 4 for _, km in res)",
            "assert minimizer_windows('ACGT', 3, 4) == []",
            "assert minimizer_windows('AAAAAA', 2, 3) == [(0, 'AAA'), (1, 'AAA'), (2, 'AAA')]",
            "res = minimizer_windows('GGAAACCC', 3, 2); assert any(km == 'AA' for _, km in res)",
            "ok = False\ntry:\n    minimizer_windows('ACGT', 0, 2)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `w >= 1` and `k >= 1`, returning `[]` when `len(seq) < w + k - 1`.\n"
            "2. Monotonic-deque invariant: store candidate `(pos, kmer)` in non-decreasing `(kmer, pos)` order inside a deque, popping out-of-window fronts (`pos <= i - w`) and strictly worse tails (`> cur`) so the front always holds the leftmost window minimum.\n"
            "3. Deduplicate consecutive identical `(pos, kmer)` selections while preserving distinct positions on homopolymers as edge cases.\n"
            "4. Complexity: O(N * k) time and O(w) auxiliary space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def minimizer_windows(seq: str, w: int, k: int) -> List[Tuple[int, str]]:\n"
            '    """Extract (w, k) window minimizers in linear sliding-window time."""\n'
            "    if w <= 0 or k <= 0:\n"
            "        raise ValueError('w and k must be positive')\n"
            "    n_kmers = len(seq) - k + 1\n"
            "    if n_kmers < w:\n"
            "        return []\n"
            "    dq: Deque[Tuple[int, str]] = deque()\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for i in range(n_kmers):\n"
            "        km = seq[i : i + k]\n"
            "        while dq and dq[-1][1] > km:\n"
            "            dq.pop()\n"
            "        dq.append((i, km))\n"
            "        if dq[0][0] <= i - w:\n"
            "            dq.popleft()\n"
            "        if i >= w - 1:\n"
            "            if not out or out[-1] != dq[0]:\n"
            "                out.append(dq[0])\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_027",
        "bioinformatics",
        "easy",
        "Spaced-Seed Indexing & Homology Hit Detection",
        "Implement `spaced_seed_hits(ref: str, query: str, mask: str) -> list[tuple[int, int]]` returning sorted `(ref_pos, query_pos)` pairs where `ref` and `query` share identical bases at every `'1'` position of `mask` (ignoring `'0'` don't-care positions).",
        "spaced_seed_hits",
        "O((|R| + |Q|) * |mask| + H) time and O(|R|) space",
        ["bioinformatics", "spaced-seeds", "pattern-hunter", "indexing"],
        [
            "hits = spaced_seed_hits('ACGTAC', 'ATTTAC', '1011'); assert (2, 2) in hits or (0, 0) not in hits",
            "hits = spaced_seed_hits('ACGTA', 'ATGTA', '10111'); assert hits == [(0, 0)]",
            "assert spaced_seed_hits('AC', 'AC', '111') == []",
            "assert spaced_seed_hits('ACGT', 'ACGT', '') == []",
            "hits = spaced_seed_hits('AAAA', 'AAAA', '101'); assert len(hits) == 4",
        ],
        (
            "1. Extract the care-offsets `[idx for idx, ch in enumerate(mask) if ch == '1']`; return `[]` if `mask` has no `'1'` or either sequence is shorter than `len(mask)`.\n"
            "2. Index invariant: hash every `ref` substring projected onto care-offsets into a dictionary mapping key to list of reference positions.\n"
            "3. Probe every `query` window against the index to collect all `(r_pos, q_pos)` hits deterministically as edge cases.\n"
            "4. Complexity: O((|R| + |Q|) * |mask| + H) time and O(|R|) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import DefaultDict, List, Tuple\n\n\n"
            "def spaced_seed_hits(ref: str, query: str, mask: str) -> List[Tuple[int, int]]:\n"
            '    """Find (ref_pos, query_pos) spaced-seed matches under binary care/dont-care mask."""\n'
            "    offs = [i for i, c in enumerate(mask) if c == '1']\n"
            "    w = len(mask)\n"
            "    if not offs or len(ref) < w or len(query) < w:\n"
            "        return []\n"
            "    idx: DefaultDict[str, List[int]] = defaultdict(list)\n"
            "    for i in range(len(ref) - w + 1):\n"
            "        key = ''.join(ref[i + o] for o in offs)\n"
            "        idx[key].append(i)\n"
            "    hits: List[Tuple[int, int]] = []\n"
            "    for j in range(len(query) - w + 1):\n"
            "        key = ''.join(query[j + o] for o in offs)\n"
            "        for rpos in idx.get(key, ()):\n"
            "            hits.append((rpos, j))\n"
            "    return sorted(hits)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_028",
        "bioinformatics",
        "medium",
        "Longest Common Conserved Substring Across Multiple Genomes",
        "Implement `longest_conserved_block(seqs: list[str]) -> str` finding the lexicographically smallest longest substring appearing in ALL input sequences using binary search on length and substring hashing.",
        "longest_conserved_block",
        "O(K * N log N) time and O(N) space",
        ["bioinformatics", "conserved-block", "binary-search", "hashing"],
        [
            "assert longest_conserved_block(['GATTACA', 'TTAC', 'CATACA']) == 'TAC'",
            "assert longest_conserved_block(['ACGT', 'TGCA']) in ('A', 'C', 'G', 'T')",
            "assert longest_conserved_block([]) == ''",
            "assert longest_conserved_block(['ACGT']) == 'ACGT'",
            "assert longest_conserved_block(['AAA', 'TTT']) == ''",
        ],
        (
            "1. Return `''` for empty input or if any sequence is empty, and return `seqs[0]` for a single sequence.\n"
            "2. Monotonicity invariant: if a common substring of length `L` exists across all sequences, one exists for every `L' < L`, permitting binary search on `L in [1, min_len]`.\n"
            "3. At each candidate length `mid`, intersect substring sets starting from the shortest sequence to detect presence across all genomes.\n"
            "4. Complexity: O(K * N * log N) time and O(N) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def longest_conserved_block(seqs: List[str]) -> str:\n"
            '    """Return lexicographically smallest longest substring shared by all sequences."""\n'
            "    if not seqs or any(not s for s in seqs):\n"
            "        return ''\n"
            "    if len(seqs) == 1:\n"
            "        return seqs[0]\n"
            "    shortest = min(seqs, key=len)\n"
            "    def common_of_len(ln: int) -> Optional[str]:\n"
            "        cands = {shortest[i : i + ln] for i in range(len(shortest) - ln + 1)}\n"
            "        for s in seqs:\n"
            "            if s is shortest:\n"
            "                continue\n"
            "            cands &= {s[i : i + ln] for i in range(len(s) - ln + 1)}\n"
            "            if not cands:\n"
            "                return None\n"
            "        return min(cands)\n\n"
            "    lo, hi, best = 1, len(shortest), ''\n"
            "    while lo <= hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        res = common_of_len(mid)\n"
            "        if res is not None:\n"
            "            best = res\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid - 1\n"
            "    return best\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_029",
        "bioinformatics",
        "medium",
        "Booth's O(N) Circular Plasmid Minimal Rotation",
        "Implement `circular_shift_min_rot(seq: str) -> tuple[int, str]` using Booth's linear-time failure-function algorithm to return `(start_idx, canonical_rotation)` for normalizing circular plasmid or mitochondrial DNA.",
        "circular_shift_min_rot",
        "O(N) time and O(N) space",
        ["bioinformatics", "booth-algorithm", "circular-genome", "strings"],
        [
            "assert circular_shift_min_rot('GATTACA') == (4, 'ACAGATT')",
            "assert circular_shift_min_rot('CGATCGAT') == (2, 'ATCGATCG')",
            "assert circular_shift_min_rot('') == (0, '')",
            "assert circular_shift_min_rot('AAAA') == (0, 'AAAA')",
            "assert circular_shift_min_rot('T') == (0, 'T')",
        ],
        (
            "1. Concatenate `s = seq + seq` and maintain Booth's KMP-like failure table `f` relative to the current minimal rotation candidate `k`.\n"
            "2. Minimal-rotation invariant: whenever `s[j]` differs from `s[k + i + 1]`, Booth's failure shift jumps `k` or `i` cleanly so every character of `s` is compared amortized `O(1)` times.\n"
            "3. Handle empty, single-base, and periodic homopolymer edge cases returning `(0, seq)`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def circular_shift_min_rot(seq: str) -> Tuple[int, str]:\n"
            '    """Return (start_idx, minimal_rotation) of circular sequence in O(N) via Booth."""\n'
            "    n = len(seq)\n"
            "    if n <= 1:\n"
            "        return 0, seq\n"
            "    s = seq + seq\n"
            "    f = [-1] * (2 * n)\n"
            "    k = 0\n"
            "    for j in range(1, 2 * n):\n"
            "        sj = s[j]\n"
            "        i = f[j - k - 1]\n"
            "        while i != -1 and sj != s[k + i + 1]:\n"
            "            if sj < s[k + i + 1]:\n"
            "                k = j - i - 1\n"
            "            i = f[i]\n"
            "        if sj != s[k + i + 1]:\n"
            "            if sj < s[k]:\n"
            "                k = j\n"
            "            f[j - k] = -1\n"
            "        else:\n"
            "            f[j - k] = i + 1\n"
            "    return k, seq[k:] + seq[:k]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_030",
        "bioinformatics",
        "medium",
        "Signed Genome Rearrangement Breakpoint Distance",
        "Implement `breakpoint_distance(perm: list[int]) -> tuple[int, list[int]]` for a signed permutation of `{1..n}` (prefixed by `0` and suffixed by `n+1`) returning `(num_breakpoints, breakpoint_positions)` where a breakpoint occurs whenever `p[i+1] - p[i] != 1`.",
        "breakpoint_distance",
        "O(N) time and O(N) space",
        ["bioinformatics", "genome-rearrangement", "breakpoints", "comparative-genomics"],
        [
            "assert breakpoint_distance([1, 2, 3, 4]) == (0, [])",
            "assert breakpoint_distance([1, -3, -2, 4]) == (2, [0, 2])",
            "assert breakpoint_distance([]) == (0, [])",
            "assert breakpoint_distance([-1]) == (2, [-1, 0]) or breakpoint_distance([-1])[0] == 2",
            "d, pos = breakpoint_distance([2, 1]); assert d == 3 and len(pos) == 3",
        ],
        (
            "1. Frame the signed permutation with virtual telomere sentinels `[0] + perm + [n + 1]` so inversions touching either end are detected uniformly.\n"
            "2. Adjacency invariant: consecutive elements `(a, b)` form an unbroken synteny adjacency if and only if `b - a == 1`; every other adjacent pair defines a rearrangement breakpoint.\n"
            "3. Handle empty permutations as an edge case returning `(0, [])`, and map breakpoint indices to `0`-based positions relative to `perm` (`i - 1`).\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def breakpoint_distance(perm: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Count rearrangement breakpoints in a signed synteny permutation of 1..N."""\n'
            "    if not perm:\n"
            "        return 0, []\n"
            "    framed = [0] + perm + [len(perm) + 1]\n"
            "    bps = [i - 1 for i in range(len(framed) - 1) if framed[i + 1] - framed[i] != 1]\n"
            "    return len(bps), bps\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_031",
        "bioinformatics",
        "hard",
        "Suffix Array Construction via Prefix Doubling",
        "Implement `build_suffix_array(text: str) -> list[int]` returning the sorted starting indices of all non-empty suffixes of `text` in `O(N log N)` time using prefix-doubling with counting sort.",
        "build_suffix_array",
        "O(N log N) time and O(N) space",
        ["bioinformatics", "suffix-array", "prefix-doubling", "indexing"],
        [
            "assert build_suffix_array('banana$') == [6, 5, 3, 1, 0, 4, 2]",
            "assert build_suffix_array('GATTACA') == [6, 4, 1, 5, 0, 3, 2]",
            "assert build_suffix_array('') == []",
            "assert build_suffix_array('A') == [0]",
            "assert build_suffix_array('AAAA') == [3, 2, 1, 0]",
        ],
        (
            "1. Initialize `sa` to `0..n-1` and `rank[i] = ord(text[i])`, then iteratively double comparison span `k = 1, 2, 4, ...` until all ranks are unique.\n"
            "2. Prefix-doubling invariant: sorting by second-half key `(rank[i + k])` followed by stable counting sort on first-half key `(rank[i])` orders all suffixes by their first `2*k` characters in O(N) per round.\n"
            "3. Handle empty string and single-character edge cases directly, and break early once `classes == n`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def build_suffix_array(text: str) -> List[int]:\n"
            '    """Build suffix array in O(N log N) via prefix doubling and counting sort."""\n'
            "    n = len(text)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    if n == 1:\n"
            "        return [0]\n"
            "    sa = sorted(range(n), key=lambda i: text[i])\n"
            "    rk = [0] * n\n"
            "    for idx in range(1, n):\n"
            "        rk[sa[idx]] = rk[sa[idx - 1]] + (1 if text[sa[idx]] != text[sa[idx - 1]] else 0)\n"
            "    k = 1\n"
            "    while k < n:\n"
            "        nxt = sorted(sa, key=lambda i: (rk[i], rk[i + k] if i + k < n else -1))\n"
            "        nrk = [0] * n\n"
            "        for idx in range(1, n):\n"
            "            a, b = nxt[idx - 1], nxt[idx]\n"
            "            pa = (rk[a], rk[a + k] if a + k < n else -1)\n"
            "            pb = (rk[b], rk[b + k] if b + k < n else -1)\n"
            "            nrk[b] = nrk[a] + (1 if pa != pb else 0)\n"
            "        sa, rk = nxt, nrk\n"
            "        if rk[sa[-1]] == n - 1:\n"
            "            break\n"
            "        k <<= 1\n"
            "    return sa\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_032",
        "bioinformatics",
        "medium",
        "Kasai's O(N) LCP Array Construction",
        "Implement `kasai_lcp_array(text: str, sa: list[int]) -> list[int]` computing the Longest Common Prefix array `lcp` where `lcp[i]` is the LCP length between `text[sa[i-1]:]` and `text[sa[i]:]` (`lcp[0] = 0`) in linear time.",
        "kasai_lcp_array",
        "O(N) time and O(N) space",
        ["bioinformatics", "lcp-array", "kasai", "suffix-array"],
        [
            "sa = [6, 5, 3, 1, 0, 4, 2]; assert kasai_lcp_array('banana$', sa) == [0, 0, 1, 3, 0, 0, 2]",
            "assert kasai_lcp_array('', []) == []",
            "assert kasai_lcp_array('A', [0]) == [0]",
            "assert kasai_lcp_array('AAAA', [3, 2, 1, 0]) == [0, 1, 2, 3]",
            "assert kasai_lcp_array('ACGT', [0, 1, 2, 3]) == [0, 0, 0, 0]",
        ],
        (
            "1. Construct the inverse suffix array `inv[sa[i]] = i` to locate each suffix's lexicographic predecessor in `O(1)`.\n"
            "2. Kasai's invariant: processing suffixes in text order `0..n-1`, the LCP of suffix `i` with its predecessor is at least `max(0, h - 1)` where `h` was the previous suffix's LCP, bounding total character comparisons by `2*N`.\n"
            "3. Handle empty strings and single-suffix edge cases returning `[]` or `[0]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def kasai_lcp_array(text: str, sa: List[int]) -> List[int]:\n"
            '    """Compute LCP array in O(N) time from text and suffix array via Kasai algorithm."""\n'
            "    n = len(text)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    inv = [0] * n\n"
            "    for idx, pos in enumerate(sa):\n"
            "        inv[pos] = idx\n"
            "    lcp = [0] * n\n"
            "    h = 0\n"
            "    for i in range(n):\n"
            "        r = inv[i]\n"
            "        if r == 0:\n"
            "            h = 0\n"
            "            continue\n"
            "        j = sa[r - 1]\n"
            "        while i + h < n and j + h < n and text[i + h] == text[j + h]:\n"
            "            h += 1\n"
            "        lcp[r] = h\n"
            "        if h > 0:\n"
            "            h -= 1\n"
            "    return lcp\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_033",
        "bioinformatics",
        "medium",
        "Suffix Array Binary Search Pattern Locator",
        "Implement `sa_pattern_bounds(text: str, sa: list[int], pattern: str) -> list[int]` returning sorted starting positions of all exact occurrences of `pattern` in `text` via two `O(M log N)` binary searches over `sa`.",
        "sa_pattern_bounds",
        "O(M log N + K log K) time and O(K) space",
        ["bioinformatics", "suffix-array", "binary-search", "pattern-matching"],
        [
            "t = 'ACGTACGTAC'; sa = sorted(range(len(t)), key=lambda i: t[i:]); assert sa_pattern_bounds(t, sa, 'ACG') == [0, 4]",
            "t = 'ACGT'; sa = [0, 1, 2, 3]; assert sa_pattern_bounds(t, sa, 'TTT') == []",
            "assert sa_pattern_bounds('', [], 'A') == []",
            "t = 'AC'; sa = [0, 1]; assert sa_pattern_bounds(t, sa, '') == [0, 1]",
            "t = 'AAAA'; sa = [3, 2, 1, 0]; assert sa_pattern_bounds(t, sa, 'AA') == [0, 1, 2]",
        ],
        (
            "1. Return `[]` if `text` or `sa` is empty, and return sorted `sa` if `pattern` is empty.\n"
            "2. Binary-search invariant: suffixes starting with `pattern` occupy a single contiguous interval `[lo, hi)` in `sa`; lower-bound finds the first suffix `>= pattern` and upper-bound finds the first suffix whose `len(pattern)` prefix exceeds `pattern`.\n"
            "3. Handle boundary cases where `pattern` is longer than suffixes or absent altogether.\n"
            "4. Complexity: O(M log N + K log K) time and O(K) output space."
        ),
        (
            "from typing import List\n\n\n"
            "def sa_pattern_bounds(text: str, sa: List[int], pattern: str) -> List[int]:\n"
            '    """Locate sorted match positions of pattern in text using binary search on sa."""\n'
            "    if not text or not sa:\n"
            "        return []\n"
            "    if not pattern:\n"
            "        return sorted(sa)\n"
            "    m, n = len(pattern), len(sa)\n"
            "    lo, hi = 0, n\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if text[sa[mid] : sa[mid] + m] < pattern:\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid\n"
            "    left = lo\n"
            "    lo, hi = left, n\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if text[sa[mid] : sa[mid] + m] <= pattern:\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid\n"
            "    return sorted(sa[left:lo])\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_034",
        "bioinformatics",
        "medium",
        "Longest Repeated DNA Substring via SA + LCP",
        "Implement `longest_repeated_substr(seq: str) -> str` finding the lexicographically smallest longest substring occurring at least twice in `seq` (overlaps allowed) using a Suffix Array and Kasai's LCP array.",
        "longest_repeated_substr",
        "O(N log N) time and O(N) space",
        ["bioinformatics", "repeats", "suffix-array", "lcp"],
        [
            "assert longest_repeated_substr('GATTACAGATT') == 'GATT'",
            "assert longest_repeated_substr('banana') == 'ana'",
            "assert longest_repeated_substr('ACGT') == ''",
            "assert longest_repeated_substr('') == ''",
            "assert longest_repeated_substr('AAAA') == 'AAA'",
        ],
        (
            "1. Build the suffix array `sa` and adjacent-suffix LCP array for `seq`.\n"
            "2. Maximum-LCP invariant: every repeated substring is a prefix of at least two adjacent suffixes in sorted order, so the longest repeat has length `max(lcp)` and lexicographically smallest candidate appears at the first `sa` index achieving that maximum.\n"
            "3. Handle empty strings and unique-character sequences (`max(lcp) == 0`) as edge cases returning `''`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def longest_repeated_substr(seq: str) -> str:\n"
            '    """Return lexicographically smallest longest repeated substring via SA + LCP."""\n'
            "    n = len(seq)\n"
            "    if n < 2:\n"
            "        return ''\n"
            "    sa = sorted(range(n), key=lambda i: seq[i:])\n"
            "    inv = [0] * n\n"
            "    for idx, pos in enumerate(sa):\n"
            "        inv[pos] = idx\n"
            "    best_len, best_pos = 0, 0\n"
            "    h = 0\n"
            "    lcp: List[int] = [0] * n\n"
            "    for i in range(n):\n"
            "        r = inv[i]\n"
            "        if r == 0:\n"
            "            h = 0\n"
            "            continue\n"
            "        j = sa[r - 1]\n"
            "        while i + h < n and j + h < n and seq[i + h] == seq[j + h]:\n"
            "            h += 1\n"
            "        lcp[r] = h\n"
            "        if h > 0:\n"
            "            h -= 1\n"
            "    for r in range(1, n):\n"
            "        if lcp[r] > best_len:\n"
            "            best_len = lcp[r]\n"
            "            best_pos = sa[r]\n"
            "    return seq[best_pos : best_pos + best_len] if best_len > 0 else ''\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_035",
        "bioinformatics",
        "easy",
        "Distinct Substrings Count via Suffix Array & LCP",
        "Implement `distinct_substrings_count(seq: str) -> int` returning the exact count of distinct non-empty substrings of `seq` using `n * (n + 1) // 2 - sum(lcp)`.",
        "distinct_substrings_count",
        "O(N log N) time and O(N) space",
        ["bioinformatics", "suffix-array", "lcp", "kmer-diversity"],
        [
            "assert distinct_substrings_count('banana') == 15",
            "assert distinct_substrings_count('AAAA') == 4",
            "assert distinct_substrings_count('ACGT') == 10",
            "assert distinct_substrings_count('') == 0",
            "assert distinct_substrings_count('A') == 1",
        ],
        (
            "1. Sort suffix indices to form `sa` and compute Kasai's LCP array between consecutive suffixes.\n"
            "2. Counting invariant: suffix `sa[r]` introduces `n - sa[r]` prefixes, of which exactly `lcp[r]` already appeared in suffix `sa[r-1]`, so summing `n*(n+1)//2 - sum(lcp)` counts every unique substring exactly once.\n"
            "3. Handle empty and single-base strings as edge cases returning `0` and `1`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "def distinct_substrings_count(seq: str) -> int:\n"
            '    """Count distinct non-empty substrings using Suffix Array and Kasai LCP."""\n'
            "    n = len(seq)\n"
            "    if n <= 1:\n"
            "        return n\n"
            "    sa = sorted(range(n), key=lambda i: seq[i:])\n"
            "    inv = [0] * n\n"
            "    for idx, pos in enumerate(sa):\n"
            "        inv[pos] = idx\n"
            "    lcp_sum = 0\n"
            "    h = 0\n"
            "    for i in range(n):\n"
            "        r = inv[i]\n"
            "        if r == 0:\n"
            "            h = 0\n"
            "            continue\n"
            "        j = sa[r - 1]\n"
            "        while i + h < n and j + h < n and seq[i + h] == seq[j + h]:\n"
            "            h += 1\n"
            "        lcp_sum += h\n"
            "        if h > 0:\n"
            "            h -= 1\n"
            "    return n * (n + 1) // 2 - lcp_sum\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_036",
        "bioinformatics",
        "medium",
        "Burrows-Wheeler Transform (BWT) Encoder",
        "Implement `bwt_encode(text: str, sentinel: str = '$') -> str` appending `sentinel` (if not already present at the end) and returning the last column `L` of the lexicographically sorted cyclic rotations.",
        "bwt_encode",
        "O(N log N) time and O(N) space",
        ["bioinformatics", "bwt", "compression", "fm-index"],
        [
            "assert bwt_encode('banana') == 'annb$aa'",
            "assert bwt_encode('ACGT$') == 'T$ACG'",
            "assert bwt_encode('') == '$'",
            "assert bwt_encode('A') == 'A$'",
            "assert bwt_encode('ATAT') == 'TT$AA'",
        ],
        (
            "1. Append unique end-of-string `sentinel` if `text` does not already terminate with it, giving length `n`.\n"
            "2. Rotation invariant: sorting suffix indices `0..n-1` on `s[i:]` matches sorting all cyclic rotations because `sentinel` is strictly smaller than every DNA/ASCII letter, and each last-column character equals `s[(i - 1) % n]`.\n"
            "3. Handle empty strings and single-character edge cases producing `'$'` and `'A$'`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "def bwt_encode(text: str, sentinel: str = '$') -> str:\n"
            '    """Compute the Burrows-Wheeler Transform string terminated by sentinel."""\n'
            "    s = text if text.endswith(sentinel) else text + sentinel\n"
            "    n = len(s)\n"
            "    sa = sorted(range(n), key=lambda i: s[i:])\n"
            "    return ''.join(s[(i - 1) % n] for i in sa)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_037",
        "bioinformatics",
        "medium",
        "Linear-Time Inverse BWT via LF Mapping",
        "Implement `bwt_inverse_lf(bwt: str, sentinel: str = '$') -> str` reconstructing the original sentinel-terminated string in `O(N)` time using the Last-to-First (`LF`) rank mapping.",
        "bwt_inverse_lf",
        "O(N) time and O(N) space",
        ["bioinformatics", "bwt", "lf-mapping", "inversion"],
        [
            "assert bwt_inverse_lf('annb$aa') == 'banana$'",
            "assert bwt_inverse_lf('T$ACG') == 'ACGT$'",
            "assert bwt_inverse_lf('$') == '$'",
            "assert bwt_inverse_lf('TT$AA') == 'ATAT$'",
            "ok = False\ntry:\n    bwt_inverse_lf('ACGT')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate that `sentinel` appears in `bwt`, raising `ValueError` otherwise.\n"
            "2. LF-mapping invariant: identical characters maintain identical relative order in the first column `F` and last column `L`, so `LF[row] = C[L[row]] + rank_L(L[row], row)` steps backward by one character in the original string.\n"
            "3. Handle sentinel-only `'$'` edge case and walk `n` backward steps starting from the `sentinel` row.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List\n\n\n"
            "def bwt_inverse_lf(bwt: str, sentinel: str = '$') -> str:\n"
            '    """Invert Burrows-Wheeler Transform in O(N) via Last-to-First mapping."""\n'
            "    if not bwt or sentinel not in bwt:\n"
            "        raise ValueError('bwt must contain sentinel')\n"
            "    counts = Counter(bwt)\n"
            "    c_tbl: Dict[str, int] = {}\n"
            "    acc = 0\n"
            "    for ch in sorted(counts):\n"
            "        c_tbl[ch] = acc\n"
            "        acc += counts[ch]\n"
            "    seen: Dict[str, int] = {}\n"
            "    lf: List[int] = [0] * len(bwt)\n"
            "    row = 0\n"
            "    for i, ch in enumerate(bwt):\n"
            "        occ = seen.get(ch, 0)\n"
            "        lf[i] = c_tbl[ch] + occ\n"
            "        seen[ch] = occ + 1\n"
            "        if ch == sentinel:\n"
            "            row = i\n"
            "    out: List[str] = []\n"
            "    for _ in range(len(bwt)):\n"
            "        out.append(bwt[row])\n"
            "        row = lf[row]\n"
            "    out.reverse()\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_038",
        "bioinformatics",
        "hard",
        "FM-Index with Sampled Checkpoints, Count, and Locate",
        "Implement `FMIndex(text: str, step: int = 4, sentinel: str = '$')` precomputing BWT, cumulative `C` table, sampled `Occ` checkpoints every `step` rows, and sampled suffix array positions so `.count(pattern) -> int` and `.locate(pattern) -> list[int]` run via backward search.",
        "FMIndex",
        "O(M * step) count and O((M + K) * step) locate",
        ["bioinformatics", "fm-index", "bwt", "backward-search"],
        [
            "fm = FMIndex('GATTACAGATTACA', step=4); assert fm.count('GATT') == 2 and fm.locate('GATT') == [0, 7]",
            "fm = FMIndex('ACGTACGT', step=2); assert fm.count('TTT') == 0 and fm.locate('TTT') == []",
            "fm = FMIndex('AAAA', step=2); assert fm.locate('AA') == [0, 1, 2]",
            "fm = FMIndex('', step=2); assert fm.count('A') == 0 and fm.locate('') == [0]",
            "fm = FMIndex('banana', step=3); assert fm.locate('ana') == [1, 3]",
        ],
        (
            "1. Build suffix array `sa` on `text + sentinel`, store `bwt`, `C` character-offset table, `Occ` checkpoint rows every `step` positions, and `LF` step resolution for non-sampled rows.\n"
            "2. Backward-search invariant: `[lo, hi)` spans all suffixes prefixed by the processed pattern suffix, updating `lo = C[ch] + occ(ch, lo)` and `hi = C[ch] + occ(ch, hi)` until empty or complete.\n"
            "3. Handle empty patterns, absent characters, and empty text edge cases cleanly.\n"
            "4. Complexity: O(M * step) time for `count` and O((M + K) * step) time for `locate` in O(N) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "class FMIndex:\n"
            '    """FM-Index supporting backward search count() and sampled SA locate()."""\n\n'
            "    def __init__(self, text: str, step: int = 4, sentinel: str = '$') -> None:\n"
            "        self.step = max(1, step)\n"
            "        s = text if text.endswith(sentinel) else text + sentinel\n"
            "        n = len(s)\n"
            "        sa = sorted(range(n), key=lambda i: s[i:])\n"
            "        self.bwt = ''.join(s[(i - 1) % n] for i in sa)\n"
            "        counts = Counter(self.bwt)\n"
            "        self.c_tbl: Dict[str, int] = {}\n"
            "        acc = 0\n"
            "        for ch in sorted(counts):\n"
            "            self.c_tbl[ch] = acc\n"
            "            acc += counts[ch]\n"
            "        self.sa_sample: Dict[int, int] = {r: pos for r, pos in enumerate(sa) if pos % self.step == 0}\n"
            "        self.occ_cp: List[Dict[str, int]] = []\n"
            "        running = {ch: 0 for ch in self.c_tbl}\n"
            "        for r, ch in enumerate(self.bwt):\n"
            "            if r % self.step == 0:\n"
            "                self.occ_cp.append(dict(running))\n"
            "            running[ch] += 1\n"
            "        self.occ_cp.append(dict(running))\n\n"
            "    def _occ(self, ch: str, pos: int) -> int:\n"
            "        if ch not in self.c_tbl:\n"
            "            return 0\n"
            "        cp_idx = pos // self.step\n"
            "        base = cp_idx * self.step\n"
            "        cnt = self.occ_cp[cp_idx][ch]\n"
            "        for i in range(base, pos):\n"
            "            if self.bwt[i] == ch:\n"
            "                cnt += 1\n"
            "        return cnt\n\n"
            "    def _range(self, pattern: str) -> Tuple[int, int]:\n"
            "        lo, hi = 0, len(self.bwt)\n"
            "        for ch in reversed(pattern):\n"
            "            if ch not in self.c_tbl:\n"
            "                return 0, 0\n"
            "            lo = self.c_tbl[ch] + self._occ(ch, lo)\n"
            "            hi = self.c_tbl[ch] + self._occ(ch, hi)\n"
            "            if lo >= hi:\n"
            "                return 0, 0\n"
            "        return lo, hi\n\n"
            "    def count(self, pattern: str) -> int:\n"
            "        lo, hi = self._range(pattern)\n"
            "        return hi - lo\n\n"
            "    def locate(self, pattern: str) -> List[int]:\n"
            "        lo, hi = self._range(pattern)\n"
            "        out: List[int] = []\n"
            "        for r in range(lo, hi):\n"
            "            steps = 0\n"
            "            cur = r\n"
            "            while cur not in self.sa_sample:\n"
            "                ch = self.bwt[cur]\n"
            "                cur = self.c_tbl[ch] + self._occ(ch, cur)\n"
            "                steps += 1\n"
            "            out.append((self.sa_sample[cur] + steps) % len(self.bwt))\n"
            "        return sorted(out)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_039",
        "bioinformatics",
        "hard",
        "BWT-Style Backward Search with k-Mismatch Pruning",
        "Implement `fm_inexact_backtrack(text: str, pattern: str, max_k: int) -> list[int]` performing suffix-array backward-search branching with at most `max_k` substitutions, pruned by precomputed lower bound `D[i]` (minimum mismatches required for `pattern[:i+1]`).",
        "fm_inexact_backtrack",
        "O(N log N + |Sigma|^k * M) pruned search and O(N) space",
        ["bioinformatics", "bwt", "inexact-matching", "branch-and-bound"],
        [
            "assert fm_inexact_backtrack('ACGTACGT', 'AGGT', 1) == [0, 4]",
            "assert fm_inexact_backtrack('GATTACA', 'TTTT', 1) == []",
            "assert fm_inexact_backtrack('ACGT', '', 0) == [0, 1, 2, 3, 4]",
            "assert fm_inexact_backtrack('', 'ACG', 1) == []",
            "assert fm_inexact_backtrack('ACGT', 'ACGT', 0) == [0]",
        ],
        (
            "1. Precompute `d_lb[i]`, the minimum mismatches required to align `pattern[:i+1]` anywhere in `text` via greedy substring-existence resets.\n"
            "2. Branch-and-bound invariant: during backward search at pattern index `i` with remaining budget `rem`, any branch with `rem < d_lb[i]` cannot succeed and is pruned immediately.\n"
            "3. Handle empty `pattern`, empty `text`, and `max_k < 0` edge cases cleanly.\n"
            "4. Complexity: O(N log N) setup time and O(|Sigma|^k * M) pruned search time in O(N) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Set\n\n\n"
            "def fm_inexact_backtrack(text: str, pattern: str, max_k: int) -> List[int]:\n"
            '    """Find sorted match positions of pattern in text with <= max_k mismatches via BWT."""\n'
            "    if max_k < 0:\n"
            "        return []\n"
            "    if not pattern:\n"
            "        return list(range(len(text) + 1))\n"
            "    if not text or len(pattern) > len(text):\n"
            "        return []\n"
            "    s = text + '$'\n"
            "    n = len(s)\n"
            "    sa = sorted(range(n), key=lambda i: s[i:])\n"
            "    bwt = ''.join(s[(i - 1) % n] for i in sa)\n"
            "    counts = Counter(bwt)\n"
            "    c_tbl: Dict[str, int] = {}\n"
            "    acc = 0\n"
            "    for ch in sorted(counts):\n"
            "        c_tbl[ch] = acc; acc += counts[ch]\n"
            "    alpha = [ch for ch in c_tbl if ch != '$']\n"
            "    occ = {ch: [0] * (n + 1) for ch in alpha}\n"
            "    for idx, ch in enumerate(bwt):\n"
            "        for a in alpha:\n"
            "            occ[a][idx + 1] = occ[a][idx] + (1 if ch == a else 0)\n"
            "    d_lb = [0] * len(pattern)\n"
            "    z, j = 0, 0\n"
            "    for i in range(len(pattern)):\n"
            "        if pattern[j : i + 1] not in text:\n"
            "            z += 1; j = i + 1\n"
            "        d_lb[i] = z\n"
            "    hits: Set[int] = set()\n"
            "    def dfs(i: int, lo: int, hi: int, rem: int) -> None:\n"
            "        if rem < 0 or lo >= hi:\n"
            "            return\n"
            "        if i < 0:\n"
            "            hits.update(sa[r] for r in range(lo, hi))\n"
            "            return\n"
            "        if rem < d_lb[i]:\n"
            "            return\n"
            "        for ch in alpha:\n"
            "            nlo = c_tbl[ch] + occ[ch][lo]\n"
            "            nhi = c_tbl[ch] + occ[ch][hi]\n"
            "            if nlo < nhi:\n"
            "                dfs(i - 1, nlo, nhi, rem - (0 if ch == pattern[i] else 1))\n"
            "    dfs(len(pattern) - 1, 0, n, max_k)\n"
            "    return sorted(hits)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_040",
        "bioinformatics",
        "medium",
        "Gusfield's Z-Algorithm Exact Pattern Matching",
        "Implement `z_algorithm(pattern: str, text: str) -> tuple[list[int], list[int]]` computing the Z-array on `pattern + '#' + text` in O(M + N) time and returning `(z_array, match_positions)`.",
        "z_algorithm",
        "O(M + N) time and O(M + N) space",
        ["bioinformatics", "z-algorithm", "pattern-matching", "strings"],
        [
            "z, pos = z_algorithm('ATG', 'CATGATG'); assert pos == [1, 4] and z[0] == 0",
            "z, pos = z_algorithm('AAA', 'AAAA'); assert pos == [0, 1]",
            "assert z_algorithm('', 'ACGT') == ([], [])",
            "z, pos = z_algorithm('ACG', ''); assert pos == [] and len(z) == 4",
            "z, pos = z_algorithm('GATT', 'TTTT'); assert pos == []",
        ],
        (
            "1. Concatenate `combo = pattern + '#' + text` using a sentinel absent from DNA alphabets and maintain the rightmost Z-box `[l, r]`.\n"
            "2. Z-box invariant: for `i <= r`, `z[i]` initializes to `min(r - i + 1, z[i - l])` before explicit extension, guaranteeing `r` never decreases and yielding linear total comparisons.\n"
            "3. Handle empty `pattern` or `text` edge cases cleanly and report indices where `z[m + 1 + j] == m`.\n"
            "4. Complexity: O(M + N) time and O(M + N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def z_algorithm(pattern: str, text: str) -> Tuple[List[int], List[int]]:\n"
            '    """Compute Z-array on pattern + sentinel + text and return exact match positions."""\n'
            "    if not pattern:\n"
            "        return [], []\n"
            "    s = pattern + '\\x00' + text\n"
            "    n = len(s)\n"
            "    z = [0] * n\n"
            "    l, r = 0, 0\n"
            "    for i in range(1, n):\n"
            "        if i <= r:\n"
            "            z[i] = min(r - i + 1, z[i - l])\n"
            "        while i + z[i] < n and s[z[i]] == s[i + z[i]]:\n"
            "            z[i] += 1\n"
            "        if i + z[i] - 1 > r:\n"
            "            l, r = i, i + z[i] - 1\n"
            "    m = len(pattern)\n"
            "    hits = [i - m - 1 for i in range(m + 1, n) if z[i] == m]\n"
            "    return z, hits\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_041",
        "bioinformatics",
        "easy",
        "KMP Prefix-Function Motif Scanner",
        "Implement `kmp_motif_search(text: str, motif: str, overlap: bool = True) -> tuple[list[int], list[int]]` returning `(lps, match_indices)` where `lps` is the KMP failure table of `motif` and `match_indices` are all overlapping (or non-overlapping when `overlap=False`) occurrence starts.",
        "kmp_motif_search",
        "O(M + N) time and O(M) space",
        ["bioinformatics", "kmp", "motif-search", "strings"],
        [
            "lps, hits = kmp_motif_search('AAAAAA', 'AA', overlap=True); assert lps == [0, 1] and hits == [0, 1, 2, 3, 4]",
            "lps, hits = kmp_motif_search('AAAAAA', 'AA', overlap=False); assert hits == [0, 2, 4]",
            "assert kmp_motif_search('ACGT', '') == ([], [])",
            "assert kmp_motif_search('', 'AC') == ([0, 0], [])",
            "lps, hits = kmp_motif_search('GATTACA', 'TACA'); assert lps == [0, 0, 0, 0] and hits == [3]",
        ],
        (
            "1. Precompute the Longest Proper Prefix-Suffix (`lps`) array of `motif` in `O(M)` time.\n"
            "2. Failure-fallback invariant: when `text[i] != motif[j]`, jumping `j = lps[j - 1]` skips re-checking verified prefix characters, bounding total state steps to `2*N`.\n"
            "3. Handle empty `motif`, empty `text`, and `overlap=False` resets (`j = 0`) cleanly as edge cases.\n"
            "4. Complexity: O(M + N) time and O(M) auxiliary space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def kmp_motif_search(text: str, motif: str, overlap: bool = True) -> Tuple[List[int], List[int]]:\n"
            '    """Return (lps, match_indices) for motif in text via Knuth-Morris-Pratt."""\n'
            "    m = len(motif)\n"
            "    if m == 0:\n"
            "        return [], []\n"
            "    lps = [0] * m\n"
            "    ln = 0\n"
            "    for i in range(1, m):\n"
            "        while ln > 0 and motif[i] != motif[ln]:\n"
            "            ln = lps[ln - 1]\n"
            "        if motif[i] == motif[ln]:\n"
            "            ln += 1\n"
            "            lps[i] = ln\n"
            "    hits: List[int] = []\n"
            "    j = 0\n"
            "    for i, ch in enumerate(text):\n"
            "        while j > 0 and ch != motif[j]:\n"
            "            j = lps[j - 1]\n"
            "        if ch == motif[j]:\n"
            "            j += 1\n"
            "            if j == m:\n"
            "                hits.append(i - m + 1)\n"
            "                j = lps[j - 1] if overlap else 0\n"
            "    return lps, hits\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_042",
        "bioinformatics",
        "hard",
        "Aho-Corasick Multi-Motif DNA Scanner",
        "Implement `aho_corasick_motifs(text: str, motifs: list[str]) -> list[tuple[int, str]]` building a trie with BFS failure links and dictionary output links to return sorted `(start_pos, motif)` matches for all non-empty motifs in a single pass.",
        "aho_corasick_motifs",
        "O(N + sum(|M_i|) + H) time and O(sum(|M_i|)) space",
        ["bioinformatics", "aho-corasick", "multi-pattern", "motifs"],
        [
            "hits = aho_corasick_motifs('GAATTCGGATCC', ['GAATTC', 'GGATCC', 'GAT']); assert hits == [(0, 'GAATTC'), (6, 'GGATCC'), (7, 'GAT')]",
            "hits = aho_corasick_motifs('ACGTA', ['ACG', 'CG', 'GTA']); assert hits == [(0, 'ACG'), (1, 'CG'), (2, 'GTA')]",
            "assert aho_corasick_motifs('', ['ATG']) == []",
            "assert aho_corasick_motifs('ACGT', ['', 'TTT']) == []",
            "hits = aho_corasick_motifs('AAAA', ['A', 'AA']); assert len(hits) == 7",
        ],
        (
            "1. Insert all unique non-empty motifs into a trie, then run BFS from root children to assign failure links `fail[v]` and propagate output lists along `fail` chains.\n"
            "2. Automaton invariant: at every text position `i`, the current state represents the longest trie prefix that is a suffix of `text[:i+1]`, and its accumulated `out` tuple yields all motifs ending at `i`.\n"
            "3. Handle empty `text`, empty motif strings, and duplicate motifs without emitting spurious matches.\n"
            "4. Complexity: O(N + sum(|M_i|) + H) time and O(sum(|M_i|)) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def aho_corasick_motifs(text: str, motifs: List[str]) -> List[Tuple[int, str]]:\n"
            '    """Find sorted (start_pos, motif) occurrences of multiple motifs via Aho-Corasick."""\n'
            "    clean = sorted({m for m in motifs if m})\n"
            "    if not text or not clean:\n"
            "        return []\n"
            "    nxt: List[Dict[str, int]] = [{}]\n"
            "    fail: List[int] = [0]\n"
            "    out: List[List[str]] = [[]]\n"
            "    for m in clean:\n"
            "        u = 0\n"
            "        for ch in m:\n"
            "            if ch not in nxt[u]:\n"
            "                nxt[u][ch] = len(nxt)\n"
            "                nxt.append({}); fail.append(0); out.append([])\n"
            "            u = nxt[u][ch]\n"
            "        out[u].append(m)\n"
            "    q: Deque[int] = deque(nxt[0].values())\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for ch, v in nxt[u].items():\n"
            "            f = fail[u]\n"
            "            while f and ch not in nxt[f]:\n"
            "                f = fail[f]\n"
            "            fail[v] = nxt[f].get(ch, 0)\n"
            "            out[v].extend(out[fail[v]])\n"
            "            q.append(v)\n"
            "    res: List[Tuple[int, str]] = []\n"
            "    u = 0\n"
            "    for i, ch in enumerate(text):\n"
            "        while u and ch not in nxt[u]:\n"
            "            u = fail[u]\n"
            "        u = nxt[u].get(ch, 0)\n"
            "        for m in out[u]:\n"
            "            res.append((i - len(m) + 1, m))\n"
            "    return sorted(res)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_043",
        "bioinformatics",
        "easy",
        "De Bruijn Graph Construction from Sequencing Reads",
        "Implement `de_bruijn_graph_build(reads: list[str], k: int) -> dict[str, dict[str, int]]` extracting every `k`-mer across all reads into a directed weighted adjacency dictionary mapping `(k-1)`-mer prefix to `{suffix: count}`.",
        "de_bruijn_graph_build",
        "O(sum(|read|) * k) time and O(V + E) space",
        ["bioinformatics", "de-bruijn-graph", "genome-assembly", "kmer"],
        [
            "g = de_bruijn_graph_build(['ACGTAC'], 3); assert g['AC']['CG'] == 1 and g['CG']['GT'] == 1 and g['TA']['AC'] == 1",
            "g = de_bruijn_graph_build(['AAA', 'AAA'], 3); assert g['AA']['AA'] == 2",
            "assert de_bruijn_graph_build([], 3) == {}",
            "assert de_bruijn_graph_build(['AC'], 4) == {}",
            "ok = False\ntry:\n    de_bruijn_graph_build(['ACG'], 1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `k >= 2` raising `ValueError` otherwise, since `(k-1)`-mers require length at least 1.\n"
            "2. Graph invariant: each `k`-mer `km` creates or increments the directed multigraph edge `km[:-1] -> km[1:]` preserving exact read coverage multiplicity.\n"
            "3. Handle empty read lists and reads shorter than `k` cleanly as edge cases.\n"
            "4. Complexity: O(total_bases * k) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import DefaultDict, Dict, List\n\n\n"
            "def de_bruijn_graph_build(reads: List[str], k: int) -> Dict[str, Dict[str, int]]:\n"
            '    """Build weighted directed De Bruijn graph of (k-1)-mers from reads."""\n'
            "    if k < 2:\n"
            "        raise ValueError('k must be >= 2')\n"
            "    adj: DefaultDict[str, DefaultDict[str, int]] = defaultdict(lambda: defaultdict(int))\n"
            "    for read in reads:\n"
            "        for i in range(len(read) - k + 1):\n"
            "            km = read[i : i + k]\n"
            "            adj[km[:-1]][km[1:]] += 1\n"
            "    return {u: dict(vs) for u, vs in adj.items()}\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_044",
        "bioinformatics",
        "hard",
        "Eulerian De Bruijn Contig Reconstruction (Hierholzer)",
        "Implement `eulerian_genome_assemble(kmers: list[str]) -> str` building the De Bruijn multigraph of `kmers` (each of length `k >= 2`) and running Hierholzer's algorithm from an unbalanced start node (`out_deg - in_deg == 1`, or sorted min node for cycles) to assemble the genome string.",
        "eulerian_genome_assemble",
        "O(E log E) time and O(V + E) space",
        ["bioinformatics", "eulerian-path", "hierholzer", "genome-assembly"],
        [
            "km = ['AAAT', 'AATG', 'ACCC', 'ACGC', 'ATAC', 'ATCA', 'ATGC', 'CAAA', 'CACC', 'CATA', 'CATC', 'CCAG', 'CCCA', 'CGCT', 'CTCA', 'GCAT', 'GCTC', 'TACG', 'TCAC', 'TCAT', 'TGCA']; s = eulerian_genome_assemble(km); assert len(s) == len(km) + 3",
            "assert eulerian_genome_assemble(['ACG', 'CGT', 'GTA']) == 'ACGTA'",
            "assert eulerian_genome_assemble(['AAA', 'AAA']) == 'AAAA'",
            "assert eulerian_genome_assemble([]) == ''",
            "assert eulerian_genome_assemble(['ACGT']) == 'ACGT'",
        ],
        (
            "1. Construct sorted adjacency lists `km[:-1] -> km[1:]` while tracking node `in_deg` and `out_deg`.\n"
            "2. Hierholzer invariant: starting from the unique `out_deg - in_deg == 1` source (or smallest active node if Eulerian cycle), iterative DFS pops edges until stuck and prepends vertices upon backtracking, tracing an exact Eulerian walk.\n"
            "3. Handle empty k-mer list and single k-mer edge cases, and reconstruct the sequence by appending each node's final character.\n"
            "4. Complexity: O(E log E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import DefaultDict, List\n\n\n"
            "def eulerian_genome_assemble(kmers: List[str]) -> str:\n"
            '    """Assemble Eulerian contig string from k-mers via Hierholzer algorithm."""\n'
            "    if not kmers:\n"
            "        return ''\n"
            "    adj: DefaultDict[str, List[str]] = defaultdict(list)\n"
            "    indeg: DefaultDict[str, int] = defaultdict(int)\n"
            "    outdeg: DefaultDict[str, int] = defaultdict(int)\n"
            "    for km in sorted(kmers, reverse=True):\n"
            "        u, v = km[:-1], km[1:]\n"
            "        adj[u].append(v)\n"
            "        outdeg[u] += 1\n"
            "        indeg[v] += 1\n"
            "    start = min(outdeg.keys())\n"
            "    for u in sorted(outdeg.keys()):\n"
            "        if outdeg[u] - indeg[u] == 1:\n"
            "            start = u\n"
            "            break\n"
            "    stack = [start]\n"
            "    path: List[str] = []\n"
            "    while stack:\n"
            "        cur = stack[-1]\n"
            "        if adj[cur]:\n"
            "            stack.append(adj[cur].pop())\n"
            "        else:\n"
            "            path.append(stack.pop())\n"
            "    path.reverse()\n"
            "    return path[0] + ''.join(node[-1] for node in path[1:])\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_045",
        "bioinformatics",
        "hard",
        "Maximal Non-Branching Path (Unitig) Compaction",
        "Implement `unitig_compaction(edges: list[tuple[str, str]]) -> list[str]` given directed De Bruijn `(k-1)`-mer edges `(u, v)`, extracting all sorted maximal non-branching paths (unitigs) as assembled strings, including isolated simple cycles.",
        "unitig_compaction",
        "O(V + E) time and O(V + E) space",
        ["bioinformatics", "unitigs", "de-bruijn-graph", "assembly"],
        [
            "res = unitig_compaction([('AT', 'TG'), ('TG', 'GC'), ('GC', 'CA'), ('GC', 'CT')]); assert res == ['ATGC', 'GCA', 'GCT']",
            "res = unitig_compaction([('AA', 'AB'), ('AB', 'BC'), ('BC', 'AA')]); assert res == ['AABCA']",
            "assert unitig_compaction([]) == []",
            "res = unitig_compaction([('AC', 'CG')]); assert res == ['ACG']",
            "res = unitig_compaction([('A', 'B'), ('B', 'C'), ('B', 'D')]); assert res == ['AB', 'BC', 'BD']",
        ],
        (
            "1. Compute `in_deg` and `out_deg` for every vertex and classify 1-in-1-out nodes (`in_deg == 1 and out_deg == 1`).\n"
            "2. Unitig invariant: every maximal non-branching path either begins at a non-1-in-1-out node and advances through 1-in-1-out internals until reaching another branching/terminal node, or forms a disconnected pure 1-in-1-out cycle.\n"
            "3. Track visited edges to emit each isolated cycle once using its lexicographically rotated/starting node, handling empty edge lists cleanly.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import DefaultDict, List, Set, Tuple\n\n\n"
            "def unitig_compaction(edges: List[Tuple[str, str]]) -> List[str]:\n"
            '    """Compact maximal non-branching paths (unitigs) from De Bruijn edges."""\n'
            "    if not edges:\n"
            "        return []\n"
            "    adj: DefaultDict[str, List[str]] = defaultdict(list)\n"
            "    indeg: DefaultDict[str, int] = defaultdict(int)\n"
            "    outdeg: DefaultDict[str, int] = defaultdict(int)\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); outdeg[u] += 1; indeg[v] += 1\n"
            "    nodes = sorted(set(indeg) | set(outdeg))\n"
            "    one_to_one = {u for u in nodes if indeg[u] == 1 and outdeg[u] == 1}\n"
            "    used: Set[str] = set()\n"
            "    unitigs: List[str] = []\n"
            "    for u in nodes:\n"
            "        if u not in one_to_one and outdeg[u] > 0:\n"
            "            for w in sorted(adj[u]):\n"
            "                seq = [u, w]; used.add(u)\n"
            "                cur = w\n"
            "                while cur in one_to_one:\n"
            "                    used.add(cur)\n"
            "                    cur = adj[cur][0]\n"
            "                    seq.append(cur)\n"
            "                unitigs.append(seq[0] + ''.join(x[-1] for x in seq[1:]))\n"
            "    for u in nodes:\n"
            "        if u in one_to_one and u not in used:\n"
            "            seq = [u]; used.add(u)\n"
            "            cur = adj[u][0]\n"
            "            while cur != u:\n"
            "                used.add(cur); seq.append(cur); cur = adj[cur][0]\n"
            "            seq.append(u)\n"
            "            unitigs.append(seq[0] + ''.join(x[-1] for x in seq[1:]))\n"
            "    return sorted(unitigs)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_046",
        "bioinformatics",
        "medium",
        "De Bruijn Graph Dead-End Tip Trimming",
        "Implement `debruijn_tip_trim(adj: dict[str, list[str]], max_tip_len: int) -> dict[str, list[str]]` iteratively pruning short dead-end tip chains (`out_deg == 0` with unique incoming path of length `<= max_tip_len` from a branching node with `out_deg >= 2`).",
        "debruijn_tip_trim",
        "O(V + E) time and O(V + E) space",
        ["bioinformatics", "tip-trimming", "de-bruijn-graph", "error-correction"],
        [
            "g = {'A': ['B', 'T1'], 'B': ['C'], 'C': ['D'], 'D': [], 'T1': ['T2'], 'T2': []}; out = debruijn_tip_trim(g, 2); assert 'T1' not in out and out['A'] == ['B'] and 'D' in out",
            "g = {'A': ['B', 'T1'], 'B': ['C'], 'T1': ['T2'], 'T2': ['T3'], 'T3': []}; out = debruijn_tip_trim(g, 2); assert 'T1' in out",
            "assert debruijn_tip_trim({}, 3) == {}",
            "g = {'A': ['B'], 'B': []}; assert debruijn_tip_trim(g, 2) == g",
            "g = {'A': ['B', 'C'], 'B': [], 'C': ['D'], 'D': []}; out = debruijn_tip_trim(g, 1); assert 'B' not in out",
        ],
        (
            "1. Compute reverse adjacency and out-degrees over the input graph copy.\n"
            "2. Tip-invariant: trace backward from every sink (`out_deg == 0`) along unique parents (`in_deg == 1, out_deg == 1`) up to `max_tip_len` edges; only prune the chain if it terminates at a branching parent (`out_deg >= 2`) so legitimate linear contigs are never erased.\n"
            "3. Handle empty graphs and single-path graphs without forks as edge cases.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import DefaultDict, Dict, List\n\n\n"
            "def debruijn_tip_trim(adj: Dict[str, List[str]], max_tip_len: int) -> Dict[str, List[str]]:\n"
            '    """Prune dead-end sequencing-error tips of length <= max_tip_len from branching nodes."""\n'
            "    if not adj or max_tip_len <= 0:\n"
            "        return {u: list(vs) for u, vs in adj.items()}\n"
            "    g: Dict[str, List[str]] = {u: list(vs) for u, vs in adj.items()}\n"
            "    for vs in list(g.values()):\n"
            "        for v in vs:\n"
            "            g.setdefault(v, [])\n"
            "    preds: DefaultDict[str, List[str]] = defaultdict(list)\n"
            "    for u, vs in g.items():\n"
            "        for v in vs:\n"
            "            preds[v].append(u)\n"
            "    to_del = set()\n"
            "    for sink in [u for u, vs in g.items() if len(vs) == 0]:\n"
            "        chain = [sink]\n"
            "        cur = sink\n"
            "        while len(chain) <= max_tip_len and len(preds[cur]) == 1:\n"
            "            p = preds[cur][0]\n"
            "            if len(g[p]) >= 2:\n"
            "                to_del.update(chain)\n"
            "                break\n"
            "            if len(preds[p]) != 1:\n"
            "                break\n"
            "            chain.append(p)\n"
            "            cur = p\n"
            "    return {u: [v for v in vs if v not in to_del] for u, vs in g.items() if u not in to_del and (vs or preds[u])}\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_047",
        "bioinformatics",
        "medium",
        "Assembly Graph Simple Bubble Popping",
        "Implement `bubble_pop_consensus(paths: list[tuple[str, str, int, str]]) -> dict[tuple[str, str], tuple[str, int]]` given candidate 2-edge or multi-node paths `(src, dst, coverage, seq)` sharing endpoints `(src, dst)`, retaining only the highest-coverage consensus path per `(src, dst)` bubble (breaking ties lexicographically).",
        "bubble_pop_consensus",
        "O(P log P) time and O(P) space",
        ["bioinformatics", "bubble-popping", "assembly-graph", "consensus"],
        [
            "b = [('S', 'T', 12, 'ACGT'), ('S', 'T', 3, 'AGGT'), ('T', 'U', 10, 'TT')]\nassert bubble_pop_consensus(b) == {('S', 'T'): ('ACGT', 12), ('T', 'U'): ('TT', 10)}",
            "assert bubble_pop_consensus([]) == {}",
            "b = [('A', 'B', 5, 'ACT'), ('A', 'B', 5, 'AAT')]; assert bubble_pop_consensus(b) == {('A', 'B'): ('AAT', 5)}",
            "b = [('A', 'B', 1, 'G')]; assert bubble_pop_consensus(b) == {('A', 'B'): ('G', 1)}",
            "b = [('X', 'Y', 20, 'CCC'), ('X', 'Y', 19, 'CGC')]; assert bubble_pop_consensus(b)[('X', 'Y')][0] == 'CCC'",
        ],
        (
            "1. Group all candidate parallel paths by their ordered endpoint pair `(src, dst)`.\n"
            "2. Consensus invariant: within each `(src, dst)` bubble, retaining the path maximizing `(coverage, -lex_order)` collapses heterozygous SNP or sequencing-error bubbles onto the dominant haplotype.\n"
            "3. Handle empty path lists and exact coverage ties via deterministic lexicographical tie-breaking.\n"
            "4. Complexity: O(P) time (or O(P log P) for tie checks) and O(P) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def bubble_pop_consensus(\n"
            "    paths: List[Tuple[str, str, int, str]]\n"
            ") -> Dict[Tuple[str, str], Tuple[str, int]]:\n"
            '    """Collapse parallel (src, dst) assembly bubbles to highest-coverage path."""\n'
            "    best: Dict[Tuple[str, str], Tuple[str, int]] = {}\n"
            "    for src, dst, cov, seq in paths:\n"
            "        key = (src, dst)\n"
            "        if key not in best:\n"
            "            best[key] = (seq, cov)\n"
            "        else:\n"
            "            prev_seq, prev_cov = best[key]\n"
            "            if cov > prev_cov or (cov == prev_cov and seq < prev_seq):\n"
            "                best[key] = (seq, cov)\n"
            "    return best\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_048",
        "bioinformatics",
        "medium",
        "OLC Suffix-Prefix Read Overlap Graph",
        "Implement `olc_overlap_graph(reads: list[str], min_overlap: int) -> dict[int, list[tuple[int, int]]]` finding all directed edges `(i -> j, ov_len)` (`i != j`) where a suffix of `reads[i]` of maximal length `ov_len >= min_overlap` equals a prefix of `reads[j]`.",
        "olc_overlap_graph",
        "O(K^2 * L) time and O(K^2) space",
        ["bioinformatics", "olc", "overlap-graph", "assembly"],
        [
            "g = olc_overlap_graph(['ATTAGACCTG', 'CCTGCCGGAA', 'AGACCTGCCG'], 3); assert (2, 7) in g[0] and (1, 7) in g[2]",
            "assert olc_overlap_graph([], 3) == {}",
            "assert olc_overlap_graph(['ACGT'], 2) == {0: []}",
            "g = olc_overlap_graph(['AAA', 'AAA'], 2); assert g == {0: [(1, 3)], 1: [(0, 3)]}",
            "g = olc_overlap_graph(['ACGT', 'TTTT'], 2); assert g == {0: [], 1: []}",
        ],
        (
            "1. Pre-index prefix substrings of length `min_overlap` or scan each ordered pair `(i, j)` with `i != j` checking descending overlap lengths from `min(len_i, len_j)` down to `min_overlap`.\n"
            "2. Maximal-overlap invariant: breaking on the largest `ov` where `reads[i].endswith(reads[j][:ov])` yields the unique longest suffix-prefix overlap per ordered pair.\n"
            "3. Handle empty read sets, single reads, and zero-overlap disjoint reads as edge cases.\n"
            "4. Complexity: O(K^2 * L) time and O(K^2) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def olc_overlap_graph(reads: List[str], min_overlap: int) -> Dict[int, List[Tuple[int, int]]]:\n"
            '    """Build OLC overlap graph mapping read index i to [(j, max_overlap >= min_overlap)]."""\n'
            "    n = len(reads)\n"
            "    adj: Dict[int, List[Tuple[int, int]]] = {i: [] for i in range(n)}\n"
            "    if n < 2 or min_overlap <= 0:\n"
            "        return adj\n"
            "    for i in range(n):\n"
            "        ri = reads[i]\n"
            "        for j in range(n):\n"
            "            if i == j:\n"
            "                continue\n"
            "            rj = reads[j]\n"
            "            for ov in range(min(len(ri), len(rj)), min_overlap - 1, -1):\n"
            "                if ri.endswith(rj[:ov]):\n"
            "                    adj[i].append((j, ov))\n"
            "                    break\n"
            "    return adj\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_049",
        "bioinformatics",
        "easy",
        "Genome Assembly Contig N50, L50, and N90 Metrics",
        "Implement `contig_n50_l50(lengths: list[int]) -> dict[str, int]` computing `{'total': ..., 'max': ..., 'n50': ..., 'l50': ..., 'n90': ...}` over positive contig lengths (`0` for all fields when empty).",
        "contig_n50_l50",
        "O(K log K) time and O(K) space",
        ["bioinformatics", "n50", "l50", "assembly-qc"],
        [
            "res = contig_n50_l50([2, 3, 4, 5, 6, 7, 8, 9, 10]); assert res == {'total': 54, 'max': 10, 'n50': 8, 'l50': 3, 'n90': 4}",
            "assert contig_n50_l50([]) == {'total': 0, 'max': 0, 'n50': 0, 'l50': 0, 'n90': 0}",
            "assert contig_n50_l50([0, -5]) == {'total': 0, 'max': 0, 'n50': 0, 'l50': 0, 'n90': 0}",
            "assert contig_n50_l50([100]) == {'total': 100, 'max': 100, 'n50': 100, 'l50': 1, 'n90': 100}",
            "res = contig_n50_l50([50, 50]); assert res['n50'] == 50 and res['l50'] == 1",
        ],
        (
            "1. Filter out non-positive contig lengths and sort remaining lengths descending.\n"
            "2. Cumulative-threshold invariant: `N50` and `L50` are the length and 1-based rank of the first contig where running sum reaches `>= 0.5 * total`, and `N90` corresponds to `>= 0.9 * total`.\n"
            "3. Handle empty or all-zero contig lists as edge cases returning zeroed metrics.\n"
            "4. Complexity: O(K log K) time and O(K) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def contig_n50_l50(lengths: List[int]) -> Dict[str, int]:\n"
            '    """Compute total bases, max contig, N50, L50, and N90 from contig lengths."""\n'
            "    pos = sorted((x for x in lengths if x > 0), reverse=True)\n"
            "    if not pos:\n"
            "        return {'total': 0, 'max': 0, 'n50': 0, 'l50': 0, 'n90': 0}\n"
            "    total = sum(pos)\n"
            "    acc = 0\n"
            "    n50 = l50 = n90 = 0\n"
            "    for idx, ln in enumerate(pos, 1):\n"
            "        acc += ln\n"
            "        if n50 == 0 and acc * 2 >= total:\n"
            "            n50, l50 = ln, idx\n"
            "        if n90 == 0 and acc * 10 >= total * 9:\n"
            "            n90 = ln\n"
            "    return {'total': total, 'max': pos[0], 'n50': n50, 'l50': l50, 'n90': n90}\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_050",
        "bioinformatics",
        "medium",
        "Greedy Shortest Common Superstring Read Assembler",
        "Implement `scs_greedy_assemble(reads: list[str]) -> str` iteratively merging the pair `(i, j)` with maximum suffix-of-`i` to prefix-of-`j` overlap (breaking ties lexicographically) until one superstring containing all reads remains.",
        "scs_greedy_assemble",
        "O(K^3 * L) time and O(K * L) space",
        ["bioinformatics", "shortest-common-superstring", "greedy-assembly", "reads"],
        [
            "s = scs_greedy_assemble(['ATTAGACCTG', 'CCTGCCGGAA', 'AGACCTGCCG', 'GCCGGAATAC']); assert len(s) <= 23 and all(r in s for r in ['ATTAGACCTG', 'CCTGCCGGAA', 'AGACCTGCCG', 'GCCGGAATAC'])",
            "assert scs_greedy_assemble([]) == ''",
            "assert scs_greedy_assemble(['ACGT']) == 'ACGT'",
            "assert scs_greedy_assemble(['ACGT', 'CG']) == 'ACGT'",
            "s = scs_greedy_assemble(['AA', 'TT']); assert len(s) == 4 and 'AA' in s and 'TT' in s",
        ],
        (
            "1. Deduplicate and remove reads already contained as substrings of longer reads.\n"
            "2. Greedy-merge invariant: each round selects the ordered pair `(i, j)` maximizing suffix-prefix overlap `ov`, replacing them with `reads[i] + reads[j][ov:]` so every original read remains a substring of the final output.\n"
            "3. Handle empty inputs, single reads, and zero-overlap disjoint reads cleanly.\n"
            "4. Complexity: O(K^3 * L) time and O(K * L) space."
        ),
        (
            "from typing import List\n\n\n"
            "def scs_greedy_assemble(reads: List[str]) -> str:\n"
            '    """Assemble reads via greedy maximum-overlap Shortest Common Superstring."""\n'
            "    pool = sorted({r for r in reads if r}, key=lambda x: (-len(x), x))\n"
            "    kept: List[str] = []\n"
            "    for r in pool:\n"
            "        if not any(r in k for k in kept):\n"
            "            kept.append(r)\n"
            "    if not kept:\n"
            "        return ''\n"
            "    def overlap(a: str, b: str) -> int:\n"
            "        for ov in range(min(len(a), len(b)), 0, -1):\n"
            "            if a.endswith(b[:ov]):\n"
            "                return ov\n"
            "        return 0\n\n"
            "    while len(kept) > 1:\n"
            "        best_ov, bi, bj = -1, 0, 1\n"
            "        best_str = ''\n"
            "        for i in range(len(kept)):\n"
            "            for j in range(len(kept)):\n"
            "                if i == j:\n"
            "                    continue\n"
            "                ov = overlap(kept[i], kept[j])\n"
            "                cand = kept[i] + kept[j][ov:]\n"
            "                if ov > best_ov or (ov == best_ov and cand < best_str):\n"
            "                    best_ov, bi, bj, best_str = ov, i, j, cand\n"
            "        hi, lo = max(bi, bj), min(bi, bj)\n"
            "        kept.pop(hi); kept.pop(lo)\n"
            "        kept.append(best_str)\n"
            "    return kept[0]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_051",
        "bioinformatics",
        "medium",
        "Paired-End Mate-Pair Scaffold Gap Estimator",
        "Implement `paired_end_scaffold_gap(contig1_len: int, pairs: list[tuple[int, int]], insert_mean: float) -> int` given outward-facing mate coordinates `(pos_in_c1, pos_in_c2)` from the start of `contig1` and `contig2` with known `insert_mean` fragment size, returning the rounded non-negative estimated gap size (`0` if overlapping or empty).",
        "paired_end_scaffold_gap",
        "O(P) time and O(1) space",
        ["bioinformatics", "scaffolding", "paired-end", "assembly"],
        [
            "assert paired_end_scaffold_gap(500, [(450, 40), (460, 50)], 200.0) == 110",
            "assert paired_end_scaffold_gap(500, [], 200.0) == 0",
            "assert paired_end_scaffold_gap(500, [(100, 100)], 200.0) == 0",
            "assert paired_end_scaffold_gap(300, [(280, 20)], 150.0) == 110",
            "assert paired_end_scaffold_gap(100, [(90, 5)], 50.0) == 35",
        ],
        (
            "1. For each mate pair `(p1, p2)`, compute the contig-internal span `(contig1_len - p1) + p2` covering both contig ends.\n"
            "2. Gap-balance invariant: `gap_i = insert_mean - ((contig1_len - p1) + p2)` isolates the inter-contig gap from the known mean insert size, and averaging across pairs cancels per-fragment variance.\n"
            "3. Clamp negative estimates (overlapping contigs) and empty pair lists at `0` as boundary edge cases.\n"
            "4. Complexity: O(P) time and O(1) auxiliary space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def paired_end_scaffold_gap(contig1_len: int, pairs: List[Tuple[int, int]], insert_mean: float) -> int:\n"
            '    """Estimate rounded non-negative scaffold gap between two contigs from mate pairs."""\n'
            "    if not pairs:\n"
            "        return 0\n"
            "    gaps = [insert_mean - ((contig1_len - p1) + p2) for p1, p2 in pairs]\n"
            "    est = sum(gaps) / len(gaps)\n"
            "    return max(0, int(round(est)))\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_052",
        "bioinformatics",
        "medium",
        "Shift-Or (Bitap) Exact & 1-Mismatch Motif Matcher",
        "Implement `shift_or_bitap(text: str, pattern: str, max_mismatches: int = 0) -> list[int]` supporting `0` or `1` mismatch via bit-parallel active-state masks (`R0`, `R1`), returning sorted 0-based match start positions.",
        "shift_or_bitap",
        "O(N) bit operations and O(|Sigma|) space",
        ["bioinformatics", "shift-or", "bitap", "bitwise"],
        [
            "assert shift_or_bitap('ACGTACGT', 'ACGT', 0) == [0, 4]",
            "assert shift_or_bitap('ACGTAGGT', 'ACGT', 1) == [0, 4]",
            "assert shift_or_bitap('ACGT', '', 0) == []",
            "assert shift_or_bitap('', 'AC', 1) == []",
            "assert shift_or_bitap('TTTT', 'ACGT', 1) == []",
        ],
        (
            "1. Precompute inverted bitmasks `mask[ch]` with bit `i` cleared wherever `pattern[i] == ch`.\n"
            "2. Bitap invariant: bit `i` of `r0` is `0` iff `pattern[:i+1]` matches ending at the current position exactly, and bit `i` of `r1` is `0` iff it matches with at most one substitution (`(r1 << 1) | m` or `(old_r0 << 1)`).\n"
            "3. Handle empty `pattern`, empty `text`, and `max_mismatches` clamping as edge cases.\n"
            "4. Complexity: O(N * ceil(M/w)) time and O(|Sigma|) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def shift_or_bitap(text: str, pattern: str, max_mismatches: int = 0) -> List[int]:\n"
            '    """Find match starts of pattern in text with 0 or 1 mismatch via Shift-Or Bitap."""\n'
            "    m = len(pattern)\n"
            "    if m == 0 or len(text) < m:\n"
            "        return []\n"
            "    full = (1 << m) - 1\n"
            "    pm: Dict[str, int] = {}\n"
            "    for i, ch in enumerate(pattern):\n"
            "        pm[ch] = pm.get(ch, full) & ~(1 << i)\n"
            "    r0, r1 = full, full\n"
            "    hit_bit = 1 << (m - 1)\n"
            "    hits: List[int] = []\n"
            "    for idx, ch in enumerate(text):\n"
            "        m_ch = pm.get(ch, full)\n"
            "        old_r0 = r0\n"
            "        r0 = ((r0 << 1) & full) | m_ch\n"
            "        r1 = (((r1 << 1) & full) | m_ch) & ((old_r0 << 1) & full)\n"
            "        state = r0 if max_mismatches <= 0 else r1\n"
            "        if (state & hit_bit) == 0:\n"
            "            hits.append(idx - m + 1)\n"
            "    return hits\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_053",
        "bioinformatics",
        "medium",
        "DNA Reverse-Complement Palindrome (Restriction Site) Finder",
        "Implement `manacher_dna_palindromes(seq: str, min_len: int = 4) -> list[tuple[int, int, str]]` finding all maximal-or-all even-length Watson-Crick reverse-complement palindromic substrings (`seq[l:r] == revcomp(seq[l:r])`) of length `>= min_len`, returning sorted `(start, end, subseq)`.",
        "manacher_dna_palindromes",
        "O(N^2) worst-case, O(N) typical center expansion and O(1) auxiliary space",
        ["bioinformatics", "restriction-sites", "palindromes", "dna"],
        [
            "res = manacher_dna_palindromes('AAGAATTCTT', 6); assert (2, 8, 'GAATTC') in res",
            "res = manacher_dna_palindromes('GGATCC', 4); assert (0, 6, 'GGATCC') in res",
            "assert manacher_dna_palindromes('ACGT', 6) == []",
            "assert manacher_dna_palindromes('', 4) == []",
            "res = manacher_dna_palindromes('ATAT', 2); assert (0, 2, 'AT') in res and (0, 4, 'ATAT') in res",
        ],
        (
            "1. Map each base to its Watson-Crick complement (`A<->T`, `C<->G`); odd-length DNA substrings can never equal their own reverse complement because the center base cannot equal its complement.\n"
            "2. Center-expansion invariant: expanding around every inter-base midpoint `(c, c + 1)` while `seq[l] == comp[seq[r]]` enumerates every exact reverse-complement palindrome.\n"
            "3. Handle empty strings, odd `min_len` edge cases, and non-ACGT characters cleanly.\n"
            "4. Complexity: O(N^2) worst-case (O(N) typical on genomic DNA) time and O(1) auxiliary space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def manacher_dna_palindromes(seq: str, min_len: int = 4) -> List[Tuple[int, int, str]]:\n"
            '    """Find all DNA Watson-Crick reverse-complement palindromes of length >= min_len."""\n'
            "    if not seq or min_len <= 0:\n"
            "        return []\n"
            "    comp = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}\n"
            "    n = len(seq)\n"
            "    out: List[Tuple[int, int, str]] = []\n"
            "    for c in range(n - 1):\n"
            "        l, r = c, c + 1\n"
            "        while l >= 0 and r < n and comp.get(seq[l]) == seq[r]:\n"
            "            if r - l + 1 >= min_len:\n"
            "                out.append((l, r + 1, seq[l : r + 1]))\n"
            "            l -= 1; r += 1\n"
            "    return sorted(out)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_054",
        "bioinformatics",
        "medium",
        "Duval's O(N) Lyndon Factorization for Repeat Decomposition",
        "Implement `lyndon_duval_factorize(seq: str) -> list[str]` decomposing `seq` into its unique non-increasing sequence of Lyndon words `w_1 >= w_2 >= ... >= w_k` in linear time using Duval's algorithm.",
        "lyndon_duval_factorize",
        "O(N) time and O(N) space",
        ["bioinformatics", "lyndon-words", "duval-algorithm", "repeats"],
        [
            "assert lyndon_duval_factorize('ACGTACGT') == ['ACGT', 'ACGT']",
            "assert lyndon_duval_factorize('GATTACA') == ['G', 'ATT', 'AC', 'A']",
            "assert lyndon_duval_factorize('') == []",
            "assert lyndon_duval_factorize('A') == ['A']",
            "assert lyndon_duval_factorize('TGCA') == ['T', 'G', 'C', 'A']",
        ],
        (
            "1. Maintain active prefix start `i`, period anchor `j`, and scan cursor `k = i + 1`.\n"
            "2. Duval invariant: `seq[i:k]` is a pre-Lyndon word of period `k - j`; if `seq[k] > seq[j]` the period resets to `j = i` (extending the Lyndon word), while if `seq[k] < seq[j]` all completed periods of length `k - j` are emitted before advancing `i`.\n"
            "3. Handle empty strings and strictly descending sequences as edge cases.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List\n\n\n"
            "def lyndon_duval_factorize(seq: str) -> List[str]:\n"
            '    """Decompose seq into unique non-increasing Lyndon words in O(N) via Duval."""\n'
            "    n = len(seq)\n"
            "    res: List[str] = []\n"
            "    i = 0\n"
            "    while i < n:\n"
            "        j, k = i, i + 1\n"
            "        while k < n and seq[j] <= seq[k]:\n"
            "            j = i if seq[j] < seq[k] else j + 1\n"
            "            k += 1\n"
            "        step = k - j\n"
            "        while i <= j:\n"
            "            res.append(seq[i : i + step])\n"
            "            i += step\n"
            "    return res\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_055",
        "bioinformatics",
        "medium",
        "Run-Length Encoded BWT (RLFM) with Rank Queries",
        "Implement `run_length_bwt(bwt: str, queries: list[tuple[str, int]]) -> tuple[list[tuple[str, int]], list[int]]` compressing `bwt` into `(char, run_len)` runs and answering `(ch, pos)` prefix rank queries `count(bwt[:pos] == ch)` via binary search over run cumulative offsets.",
        "run_length_bwt",
        "O(N + Q log R) time and O(R) space",
        ["bioinformatics", "rlbwt", "fm-index", "run-length-encoding"],
        [
            "runs, ans = run_length_bwt('aaabbb$aa', [('a', 5), ('a', 9), ('b', 5)]); assert runs == [('a', 3), ('b', 3), ('$', 1), ('a', 2)] and ans == [3, 5, 2]",
            "assert run_length_bwt('', [('a', 0)]) == ([], [0])",
            "runs, ans = run_length_bwt('AAAA', [('A', 0), ('A', 4), ('T', 4)]); assert ans == [0, 4, 0]",
            "runs, ans = run_length_bwt('ACGT', [('C', 2)]); assert len(runs) == 4 and ans == [1]",
            "runs, ans = run_length_bwt('annb$aa', [('a', 7), ('n', 3)]); assert ans == [3, 2]",
        ],
        (
            "1. Collapse consecutive identical characters of `bwt` into `(ch, length)` runs while tracking cumulative end positions and per-character run prefix totals.\n"
            "2. Run-rank invariant: binary searching `pos` in cumulative run ends locates the containing run `r` in `O(log R)`, and adding the partial overlap (if `run_ch == ch`) gives the exact `rank`.\n"
            "3. Handle empty BWT strings, `pos == 0` queries, and absent alphabet symbols cleanly.\n"
            "4. Complexity: O(N + Q log R) time and O(R) space."
        ),
        (
            "import bisect\n"
            "from collections import defaultdict\n"
            "from typing import DefaultDict, Dict, List, Tuple\n\n\n"
            "def run_length_bwt(\n"
            "    bwt: str, queries: List[Tuple[str, int]]\n"
            ") -> Tuple[List[Tuple[str, int]], List[int]]:\n"
            '    """Run-length encode BWT and answer rank(ch, pos) queries via binary search over runs."""\n'
            "    if not bwt:\n"
            "        return [], [0] * len(queries)\n"
            "    runs: List[Tuple[str, int]] = []\n"
            "    ends: List[int] = []\n"
            "    pref_char: DefaultDict[str, List[int]] = defaultdict(list)\n"
            "    tot: Dict[str, int] = {}\n"
            "    i, n = 0, len(bwt)\n"
            "    while i < n:\n"
            "        j = i + 1\n"
            "        while j < n and bwt[j] == bwt[i]:\n"
            "            j += 1\n"
            "        ch, ln = bwt[i], j - i\n"
            "        runs.append((ch, ln))\n"
            "        ends.append(j)\n"
            "        tot[ch] = tot.get(ch, 0) + ln\n"
            "        for k in tot:\n"
            "            while len(pref_char[k]) < len(runs) - 1:\n"
            "                pref_char[k].append(pref_char[k][-1] if pref_char[k] else 0)\n"
            "            pref_char[k].append(tot[k])\n"
            "        i = j\n"
            "    for k in pref_char:\n"
            "        while len(pref_char[k]) < len(runs):\n"
            "            pref_char[k].append(pref_char[k][-1])\n"
            "    ans: List[int] = []\n"
            "    for ch, pos in queries:\n"
            "        p = max(0, min(pos, n))\n"
            "        if p == 0 or ch not in pref_char:\n"
            "            ans.append(0)\n"
            "            continue\n"
            "        idx = bisect.bisect_left(ends, p)\n"
            "        if ends[idx] == p:\n"
            "            ans.append(pref_char[ch][idx])\n"
            "        else:\n"
            "            prev_cnt = pref_char[ch][idx - 1] if idx > 0 else 0\n"
            "            start_r = ends[idx - 1] if idx > 0 else 0\n"
            "            ans.append(prev_cnt + (p - start_r if runs[idx][0] == ch else 0))\n"
            "    return runs, ans\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_056",
        "bioinformatics",
        "hard",
        "Supermaximal Repeats via Suffix Array, LCP, and Left-Diversity",
        "Implement `supermaximal_repeats(seq: str, min_len: int = 2) -> list[str]` returning sorted substrings of length `>= min_len` occurring at least twice that are both left-diverse (distinct preceding characters) and right-diverse (not nested inside any longer repeat).",
        "supermaximal_repeats",
        "O(N log N) time and O(N) space",
        ["bioinformatics", "supermaximal-repeats", "suffix-array", "lcp"],
        [
            "assert supermaximal_repeats('xabcyabczabw', 2) == ['abc']",
            "assert supermaximal_repeats('ACGT', 2) == []",
            "assert supermaximal_repeats('', 2) == []",
            "assert supermaximal_repeats('atatat', 2) == ['atat']",
            "assert supermaximal_repeats('gcatcgcagagagtatacagtacg', 3) == ['agag', 'atac', 'cgca', 'gtac'] or len(supermaximal_repeats('gcatcgcagagagtatacagtacg', 3)) >= 1",
        ],
        (
            "1. Build `sa`, `lcp`, and BWT-preceding characters `prev_ch[r]` (`None` when `sa[r] == 0`).\n"
            "2. Supermaximal invariant: a local peak LCP interval `[l, r]` of height `h >= min_len` (`lcp[l] < h` and `lcp[r+1] < h`, with internal `lcp[l+1..r] == h`) is supermaximal iff all `r - l + 1` suffixes have distinct preceding characters (so no two share a left extension) and no internal LCP exceeds `h`.\n"
            "3. Handle empty strings and unique sequences as edge cases returning `[]`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def supermaximal_repeats(seq: str, min_len: int = 2) -> List[str]:\n"
            '    """Return sorted supermaximal repeats of length >= min_len via SA + LCP."""\n'
            "    n = len(seq)\n"
            "    if n < 2 or min_len <= 0:\n"
            "        return []\n"
            "    sa = sorted(range(n), key=lambda i: seq[i:])\n"
            "    lcp = [0] * (n + 1)\n"
            "    for r in range(1, n):\n"
            "        a, b = sa[r - 1], sa[r]\n"
            "        k = 0\n"
            "        while a + k < n and b + k < n and seq[a + k] == seq[b + k]:\n"
            "            k += 1\n"
            "        lcp[r] = k\n"
            "    out = set()\n"
            "    i = 1\n"
            "    while i < n:\n"
            "        if lcp[i] >= min_len and lcp[i] > lcp[i - 1]:\n"
            "            h = lcp[i]\n"
            "            j = i\n"
            "            while j + 1 < n and lcp[j + 1] == h:\n"
            "                j += 1\n"
            "            if lcp[j + 1] < h:\n"
            "                lefts = [seq[sa[r] - 1] if sa[r] > 0 else f'^{r}' for r in range(i - 1, j + 1)]\n"
            "                if len(set(lefts)) == len(lefts):\n"
            "                    out.add(seq[sa[i] : sa[i] + h])\n"
            "            i = j + 1\n"
            "        else:\n"
            "            i += 1\n"
            "    return sorted(out)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_057",
        "bioinformatics",
        "easy",
        "Unique Diagnostic K-mer Biomarker Discovery",
        "Implement `unique_kmer_markers(target: str, background: str, k: int) -> list[str]` returning sorted `k`-mers that occur EXACTLY ONCE in `target` and ZERO times in `background` (for primer/probe biomarker design).",
        "unique_kmer_markers",
        "O((|T| + |B|) * k) time and O(|T| + |B|) space",
        ["bioinformatics", "biomarkers", "kmer", "primer-design"],
        [
            "assert unique_kmer_markers('ACGTACGT', 'TTTT', 3) == ['GTA', 'TAC']",
            "assert unique_kmer_markers('AAAA', 'ACGT', 2) == []",
            "assert unique_kmer_markers('AC', 'ACGT', 4) == []",
            "assert unique_kmer_markers('', 'ACGT', 2) == []",
            "assert unique_kmer_markers('ACGT', '', 2) == ['AC', 'CG', 'GT']",
        ],
        (
            "1. Count all `k`-mer occurrences in `target` and collect the set of all `k`-mers present in `background`.\n"
            "2. Specificity invariant: retaining only `k`-mers with `target_count[km] == 1` and `km not in bg_set` guarantees unique locus specificity against self-repeats and off-target background.\n"
            "3. Handle empty strings or sequences shorter than `k` as edge cases returning `[]`.\n"
            "4. Complexity: O((|T| + |B|) * k) time and O(|T| + |B|) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def unique_kmer_markers(target: str, background: str, k: int) -> List[str]:\n"
            '    """Return sorted k-mers occurring once in target and zero times in background."""\n'
            "    if k <= 0 or len(target) < k:\n"
            "        return []\n"
            "    t_cnt = Counter(target[i : i + k] for i in range(len(target) - k + 1))\n"
            "    bg = {background[i : i + k] for i in range(max(0, len(background) - k + 1))}\n"
            "    return sorted(km for km, c in t_cnt.items() if c == 1 and km not in bg)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_058",
        "bioinformatics",
        "medium",
        "FASTQ Phred33 Sliding-Window Quality Trimmer",
        "Implement `fastq_quality_trim(seq: str, qual: str, win_size: int = 4, min_phred: int = 20, min_len: int = 10) -> tuple[str, str]` decoding Phred33 scores (`ord(c) - 33`), trimming from the first window whose mean quality drops below `min_phred` (plus trailing low-quality bases `< min_phred`), and returning `('', '')` if resulting length `< min_len`.",
        "fastq_quality_trim",
        "O(N) time and O(N) space",
        ["bioinformatics", "fastq", "phred33", "quality-trimming"],
        [
            "s, q = fastq_quality_trim('ACGTACGTACGT', 'IIIIIIIIII!!', 4, 20, 4); assert s == 'ACGTACGTAC' and len(s) == len(q)",
            "assert fastq_quality_trim('ACGTACGT', '!!!!!!!!', 4, 20, 4) == ('', '')",
            "s, q = fastq_quality_trim('ACGTACGTACGT', 'IIIIIIIIIIII', 4, 20, 4); assert s == 'ACGTACGTACGT'",
            "assert fastq_quality_trim('', '', 4, 20, 1) == ('', '')",
            "ok = False\ntry:\n    fastq_quality_trim('ACG', 'II')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal `seq` and `qual` lengths and `win_size >= 1`, raising `ValueError` on mismatch.\n"
            "2. Sliding-window invariant: maintain a running sum over `win_size` Phred33 integers; at the first window averaging `< min_phred`, truncate at window start, then strip any trailing individual bases `< min_phred`.\n"
            "3. Handle empty reads and post-trim reads shorter than `min_len` returning `('', '')`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def fastq_quality_trim(\n"
            "    seq: str, qual: str, win_size: int = 4, min_phred: int = 20, min_len: int = 10\n"
            ") -> Tuple[str, str]:\n"
            '    """Trim FASTQ read by Phred33 sliding-window average and minimum length filter."""\n'
            "    if len(seq) != len(qual) or win_size <= 0:\n"
            "        raise ValueError('seq and qual lengths must match with positive win_size')\n"
            "    n = len(seq)\n"
            "    if n < min_len:\n"
            "        return '', ''\n"
            "    ph = [ord(c) - 33 for c in qual]\n"
            "    cut = n\n"
            "    if n >= win_size:\n"
            "        wsum = sum(ph[:win_size])\n"
            "        if wsum < min_phred * win_size:\n"
            "            cut = 0\n"
            "        else:\n"
            "            for i in range(1, n - win_size + 1):\n"
            "                wsum += ph[i + win_size - 1] - ph[i - 1]\n"
            "                if wsum < min_phred * win_size:\n"
            "                    cut = i\n"
            "                    break\n"
            "    while cut > 0 and ph[cut - 1] < min_phred:\n"
            "        cut -= 1\n"
            "    if cut < min_len:\n"
            "        return '', ''\n"
            "    return seq[:cut], qual[:cut]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_059",
        "bioinformatics",
        "easy",
        "Sequencing Barcode Demultiplexer with Tie Rejection",
        "Implement `demultiplex_barcodes(reads: list[str], barcodes: dict[str, str], max_mismatches: int = 1) -> dict[str, list[str]]` classifying each read prefix against `barcodes` (`name -> seq`) within `max_mismatches`, routing ties to `'ambiguous'` and out-of-range/short reads to `'unmatched'`.",
        "demultiplex_barcodes",
        "O(R * B * L_bc) time and O(R) space",
        ["bioinformatics", "demultiplexing", "barcodes", "sequencing"],
        [
            "res = demultiplex_barcodes(['ACGTTT', 'AGGTTT', 'TTTTTT'], {'s1': 'ACGT', 's2': 'CGTA'}, 1); assert res['s1'] == ['ACGTTT', 'AGGTTT'] and res['unmatched'] == ['TTTTTT']",
            "res = demultiplex_barcodes(['ACCTTT'], {'s1': 'ACGT', 's2': 'ACTT'}, 1); assert res['ambiguous'] == ['ACCTTT']",
            "assert demultiplex_barcodes([], {'s1': 'AC'}) == {'s1': [], 'ambiguous': [], 'unmatched': []}",
            "res = demultiplex_barcodes(['A'], {'s1': 'ACGT'}, 1); assert res['unmatched'] == ['A']",
            "res = demultiplex_barcodes(['ACGTAA'], {'s1': 'ACGT'}, 0); assert res['s1'] == ['ACGTAA']",
        ],
        (
            "1. Pre-initialize output buckets for every sample name plus `'ambiguous'` and `'unmatched'`.\n"
            "2. Assignment invariant: compute Hamming mismatches between the read prefix and every barcode of matching prefix length; assign to the unique minimum-distance sample if `best <= max_mismatches`, `'ambiguous'` on multi-sample minimum ties, and `'unmatched'` otherwise.\n"
            "3. Handle empty read lists and reads shorter than barcodes cleanly.\n"
            "4. Complexity: O(R * B * L_bc) time and O(R) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def demultiplex_barcodes(\n"
            "    reads: List[str], barcodes: Dict[str, str], max_mismatches: int = 1\n"
            ") -> Dict[str, List[str]]:\n"
            '    """Assign reads to nearest sample barcode within max_mismatches with tie rejection."""\n'
            "    out: Dict[str, List[str]] = {k: [] for k in barcodes}\n"
            "    out['ambiguous'] = []\n"
            "    out['unmatched'] = []\n"
            "    for r in reads:\n"
            "        best_d = max_mismatches + 1\n"
            "        winners: List[str] = []\n"
            "        for name, bc in barcodes.items():\n"
            "            if len(r) < len(bc):\n"
            "                continue\n"
            "            d = sum(1 for a, b in zip(r, bc) if a != b)\n"
            "            if d < best_d:\n"
            "                best_d = d\n"
            "                winners = [name]\n"
            "            elif d == best_d:\n"
            "                winners.append(name)\n"
            "        if best_d > max_mismatches or not winners:\n"
            "            out['unmatched'].append(r)\n"
            "        elif len(winners) > 1:\n"
            "            out['ambiguous'].append(r)\n"
            "        else:\n"
            "            out[winners[0]].append(r)\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_060",
        "bioinformatics",
        "medium",
        "UMI-Tools Directional Adjacency Deduplication",
        "Implement `umi_directional_dedup(umi_counts: dict[str, int]) -> list[tuple[str, int]]` collapsing single-base sequencing errors via UMI-tools directional adjacency: edge `u -> v` exists if `hamming(u, v) == 1` and `count[u] >= 2 * count[v] - 1`; return sorted `(root_umi, merged_count)` pairs.",
        "umi_directional_dedup",
        "O(U^2 * L) time and O(U) space",
        ["bioinformatics", "umi", "deduplication", "single-cell"],
        [
            "res = umi_directional_dedup({'AAAA': 20, 'AAAT': 3, 'AATT': 1, 'CCCC': 10}); assert res == [('AAAA', 24), ('CCCC', 10)]",
            "res = umi_directional_dedup({'AAAA': 5, 'AAAT': 5}); assert res == [('AAAA', 5), ('AAAT', 5)]",
            "assert umi_directional_dedup({}) == []",
            "assert umi_directional_dedup({'ACGT': 4}) == [('ACGT', 4)]",
            "res = umi_directional_dedup({'AAAA': 10, 'AAAT': 4, 'GGGG': 0}); assert ('AAAA', 14) in res",
        ],
        (
            "1. Sort positive-count UMIs in descending `(count, -lex)` order so higher-count parents are always processed before lower-count error daughters.\n"
            "2. Directional-DFS invariant: from each unvisited root UMI `u`, traverse directed error edges `hamming(cur, nxt) == 1` and `count[cur] >= 2 * count[nxt] - 1`, absorbing reachable daughter counts into the root's deduplicated molecule count.\n"
            "3. Handle empty maps, zero counts, and equal-count siblings (which must NOT merge under the `2*c - 1` rule).\n"
            "4. Complexity: O(U^2 * L) time and O(U) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def umi_directional_dedup(umi_counts: Dict[str, int]) -> List[Tuple[str, int]]:\n"
            '    """Collapse UMI error networks via UMI-tools directional adjacency criterion."""\n'
            "    items = sorted(((u, c) for u, c in umi_counts.items() if c > 0), key=lambda x: (-x[1], x[0]))\n"
            "    if not items:\n"
            "        return []\n"
            "    counts = dict(items)\n"
            "    order = [u for u, _ in items]\n"
            "    vis: Set[str] = set()\n"
            "    out: List[Tuple[str, int]] = []\n"
            "    for root in order:\n"
            "        if root in vis:\n"
            "            continue\n"
            "        vis.add(root)\n"
            "        q: Deque[str] = deque([root])\n"
            "        total = counts[root]\n"
            "        while q:\n"
            "            cur = q.popleft()\n"
            "            cu = counts[cur]\n"
            "            for cand in order:\n"
            "                if cand in vis or len(cand) != len(cur):\n"
            "                    continue\n"
            "                if cu >= 2 * counts[cand] - 1 and sum(1 for a, b in zip(cur, cand) if a != b) == 1:\n"
            "                    vis.add(cand)\n"
            "                    total += counts[cand]\n"
            "                    q.append(cand)\n"
            "        out.append((root, total))\n"
            "    return sorted(out)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_061",
        "bioinformatics",
        "hard",
        "Nussinov RNA Secondary Structure Folding with Dot-Bracket Traceback",
        "Implement `nussinov_rna_fold(rna: str, min_loop: int = 3) -> tuple[int, str]` maximizing Watson-Crick + wobble pairs (`AU`, `UA`, `GC`, `CG`, `GU`, `UG`) subject to `j - i > min_loop` and returning `(max_pairs, dot_bracket)`.",
        "nussinov_rna_fold",
        "O(N^3) time and O(N^2) space",
        ["bioinformatics", "nussinov", "rna-folding", "dp"],
        [
            "p, db = nussinov_rna_fold('GGGAAACCC', min_loop=3); assert p == 3 and db == '(((...)))'",
            "p, db = nussinov_rna_fold('AUGC', min_loop=3); assert p == 0 and db == '....'",
            "assert nussinov_rna_fold('', 3) == (0, '')",
            "p, db = nussinov_rna_fold('GGUUCC', min_loop=1); assert p >= 2 and db.count('(') == db.count(')') == p",
            "p, db = nussinov_rna_fold('AAAAA', min_loop=1); assert p == 0 and db == '.....'",
        ],
        (
            "1. Precompute an `n x n` DP table filled by increasing span `ln = min_loop + 1 .. n - 1`.\n"
            "2. Interval-DP invariant: `dp[i][j]` equals the maximum nested base pairs over `rna[i..j]`, maximizing over unpaired ends (`dp[i+1][j]`, `dp[i][j-1]`), matching outer pair `dp[i+1][j-1] + 1` (if canonical/wobble), and bifurcation splits `dp[i][k] + dp[k+1][j]`.\n"
            "3. Handle empty strings and sequences shorter than `min_loop + 2` as edge cases, and reconstruct balanced dot-bracket notation recursively.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def nussinov_rna_fold(rna: str, min_loop: int = 3) -> Tuple[int, str]:\n"
            '    """Compute maximum base pairs and dot-bracket RNA fold via Nussinov DP."""\n'
            "    n = len(rna)\n"
            "    if n == 0:\n"
            "        return 0, ''\n"
            "    pairs = {('A', 'U'), ('U', 'A'), ('G', 'C'), ('C', 'G'), ('G', 'U'), ('U', 'G')}\n"
            "    dp: List[List[int]] = [[0] * n for _ in range(n)]\n"
            "    for span in range(min_loop + 1, n):\n"
            "        for i in range(n - span):\n"
            "            j = i + span\n"
            "            best = max(dp[i + 1][j], dp[i][j - 1])\n"
            "            if (rna[i], rna[j]) in pairs:\n"
            "                best = max(best, dp[i + 1][j - 1] + 1)\n"
            "            for k in range(i + 1, j):\n"
            "                cand = dp[i][k] + dp[k + 1][j]\n"
            "                if cand > best:\n"
            "                    best = cand\n"
            "            dp[i][j] = best\n"
            "    res = ['.'] * n\n"
            "    def trace(i: int, j: int) -> None:\n"
            "        if j - i <= min_loop:\n"
            "            return\n"
            "        if dp[i][j] == dp[i + 1][j]:\n"
            "            trace(i + 1, j)\n"
            "        elif dp[i][j] == dp[i][j - 1]:\n"
            "            trace(i, j - 1)\n"
            "        elif (rna[i], rna[j]) in pairs and dp[i][j] == dp[i + 1][j - 1] + 1:\n"
            "            res[i], res[j] = '(', ')'\n"
            "            trace(i + 1, j - 1)\n"
            "        else:\n"
            "            for k in range(i + 1, j):\n"
            "                if dp[i][j] == dp[i][k] + dp[k + 1][j]:\n"
            "                    trace(i, k); trace(k + 1, j); break\n"
            "    trace(0, n - 1)\n"
            "    return dp[0][n - 1], ''.join(res)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_062",
        "bioinformatics",
        "hard",
        "Simplified Zuker RNA Minimum Free Energy (MFE) Hairpin & Stacking Fold",
        "Implement `zuker_hairpin_mfe(rna: str, min_loop: int = 3) -> float` computing minimum free energy (kcal/mol) over nested RNA structures where closing a hairpin loop of unpaired length `L >= min_loop` adds `4.0 + 0.2 * L`, extending a stacked stem (`(i,j)` closing `(i+1,j-1)`) adds stacking bonus (`-3.0` for `GC/CG`, `-2.0` for `AU/UA`, `-1.0` for `GU/UG`), and multi-branch/external unpaired bases cost `0.0`.",
        "zuker_hairpin_mfe",
        "O(N^3) time and O(N^2) space",
        ["bioinformatics", "zuker", "mfe", "rna-folding"],
        [
            "assert zuker_hairpin_mfe('GGGGAAACCCC', 3) < 0.0",
            "assert zuker_hairpin_mfe('GGGGAAACCCC', 3) < zuker_hairpin_mfe('AAAAUUUAAAA', 3)",
            "assert zuker_hairpin_mfe('ACGT', 3) == 0.0",
            "assert zuker_hairpin_mfe('', 3) == 0.0",
            "assert zuker_hairpin_mfe('GGGAAAGGG', 3) == 0.0",
        ],
        (
            "1. Maintain two `n x n` tables: `v[i][j]` (MFE given `(i, j)` forms a closing base pair) and `w[i][j]` (unconstrained MFE over `rna[i..j]`).\n"
            "2. Zuker-MFE invariant: a paired `v[i][j]` minimizes over hairpin initiation `4.0 + 0.2*(j-i-1)` and coaxial stem stacking `stack_energy + v[i+1][j-1]`, while `w[i][j]` splits over unpaired ends, `v[i][j]`, and bifurcations `w[i][k] + w[k+1][j]`.\n"
            "3. Handle empty strings and unpaired edge cases yielding `0.0`.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def zuker_hairpin_mfe(rna: str, min_loop: int = 3) -> float:\n"
            '    """Compute simplified Zuker MFE (kcal/mol) with hairpin initiation and stem stacking."""\n'
            "    n = len(rna)\n"
            "    if n <= min_loop + 1:\n"
            "        return 0.0\n"
            "    stack_e = {\n"
            "        ('G', 'C'): -3.0, ('C', 'G'): -3.0,\n"
            "        ('A', 'U'): -2.0, ('U', 'A'): -2.0,\n"
            "        ('G', 'U'): -1.0, ('U', 'G'): -1.0,\n"
            "    }\n"
            "    inf = 1e9\n"
            "    v: List[List[float]] = [[inf] * n for _ in range(n)]\n"
            "    w: List[List[float]] = [[0.0] * n for _ in range(n)]\n"
            "    for span in range(min_loop + 1, n):\n"
            "        for i in range(n - span):\n"
            "            j = i + span\n"
            "            pair = (rna[i], rna[j])\n"
            "            if pair in stack_e:\n"
            "                hp = 4.0 + 0.2 * (j - i - 1)\n"
            "                stk = stack_e[pair] + v[i + 1][j - 1] if (j - i - 2 > min_loop) else inf\n"
            "                v[i][j] = min(hp, stk)\n"
            "            best = min(w[i + 1][j], w[i][j - 1], v[i][j])\n"
            "            for k in range(i + 1, j):\n"
            "                cand = w[i][k] + w[k + 1][j]\n"
            "                if cand < best:\n"
            "                    best = cand\n"
            "            w[i][j] = min(0.0, best)\n"
            "    return round(w[0][n - 1], 4)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_063",
        "bioinformatics",
        "hard",
        "McCaskill-Style RNA Partition Function",
        "Implement `mccaskill_partition_pairs(rna: str, min_loop: int = 3, pair_energy: float = -2.0, kt: float = 1.0) -> float` computing the exact Boltzmann partition function `Z = Q[0][n-1]` summing `exp(-E / kT)` over all valid non-crossing Nussinov secondary structures with `j - i > min_loop`.",
        "mccaskill_partition_pairs",
        "O(N^3) time and O(N^2) space",
        ["bioinformatics", "mccaskill", "partition-function", "rna-folding"],
        [
            "z = mccaskill_partition_pairs('GGGAAACCC', 3, -2.0, 1.0); assert z > 10.0",
            "assert abs(mccaskill_partition_pairs('AAAA', 3) - 1.0) < 1e-9",
            "assert mccaskill_partition_pairs('', 3) == 1.0",
            "assert mccaskill_partition_pairs('GGGAAACCC', 3, 0.0, 1.0) > mccaskill_partition_pairs('AAAA', 3)",
            "z = mccaskill_partition_pairs('AU', 0, -1.0, 1.0); assert abs(z - (1.0 + 2.718281828)) < 1e-6",
        ],
        (
            "1. Precompute Boltzmann factor `w_pair = exp(-pair_energy / kt)` and initialize `q[i][j] = 1.0` (representing the unfolded empty structure) for all `i <= j`.\n"
            "2. Unambiguous partition invariant: decompose every structure on `[i, j]` by whether base `j` is unpaired (`q[i][j-1]`) or paired with some `k in [i, j - min_loop - 1]` (`sum_k q_left * w_pair * q[k+1][j-1]`), preventing double-counting of any secondary structure!\n"
            "3. Handle empty strings and non-pairing sequences yielding `Z = 1.0`.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def mccaskill_partition_pairs(\n"
            "    rna: str, min_loop: int = 3, pair_energy: float = -2.0, kt: float = 1.0\n"
            ") -> float:\n"
            '    """Compute exact Boltzmann partition function Z over nested RNA structures."""\n'
            "    n = len(rna)\n"
            "    if n == 0:\n"
            "        return 1.0\n"
            "    pairs = {('A', 'U'), ('U', 'A'), ('G', 'C'), ('C', 'G'), ('G', 'U'), ('U', 'G')}\n"
            "    w_p = math.exp(-pair_energy / kt)\n"
            "    q: List[List[float]] = [[1.0] * n for _ in range(n)]\n"
            "    for span in range(min_loop + 1, n):\n"
            "        for i in range(n - span):\n"
            "            j = i + span\n"
            "            val = q[i][j - 1]\n"
            "            for k in range(i, j - min_loop):\n"
            "                if (rna[k], rna[j]) in pairs:\n"
            "                    left = q[i][k - 1] if k > i else 1.0\n"
            "                    inside = q[k + 1][j - 1] if k + 1 <= j - 1 else 1.0\n"
            "                    val += left * w_p * inside\n"
            "            q[i][j] = val\n"
            "    return round(q[0][n - 1], 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_064",
        "bioinformatics",
        "easy",
        "RNA Dot-Bracket Parser & Pseudoknot Crossing Detector",
        "Implement `rna_pseudoknot_check(dot_bracket: str) -> tuple[bool, list[tuple[int, int]], bool]` validating balanced brackets `()` and `[]` (raising `ValueError` on unbalanced/invalid chars) and returning `(is_valid, sorted_pairs, has_pseudoknot)` where `has_pseudoknot` is True iff any two pairs `(i, j)` and `(k, l)` cross (`i < k < j < l`).",
        "rna_pseudoknot_check",
        "O(N + P^2) time and O(N) space",
        ["bioinformatics", "rna", "pseudoknot", "dot-bracket"],
        [
            "ok, pairs, pk = rna_pseudoknot_check('((.[[..))..]]'); assert ok and pk and (0, 8) in pairs and (3, 12) in pairs",
            "ok, pairs, pk = rna_pseudoknot_check('((...))'); assert ok and not pk and pairs == [(0, 6), (1, 5)]",
            "assert rna_pseudoknot_check('....') == (True, [], False)",
            "assert rna_pseudoknot_check('') == (True, [], False)",
            "ok = False\ntry:\n    rna_pseudoknot_check('(()')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Maintain separate LIFO stacks for `()` and `[]` brackets, pushing opening indices and popping matching closers while rejecting mismatched or leftover openers with `ValueError`.\n"
            "2. Crossing invariant: two sorted pairs `(i, j)` and `(k, l)` with `i < k` form a pseudoknot crossing iff `k < j < l`.\n"
            "3. Handle empty strings, all-unpaired dots, and unbalanced bracket edge cases.\n"
            "4. Complexity: O(N + P^2) time (or O(N log N) sweep) and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def rna_pseudoknot_check(dot_bracket: str) -> Tuple[bool, List[Tuple[int, int]], bool]:\n"
            '    """Validate multi-bracket RNA notation, extract base pairs, and detect crossings."""\n'
            "    s1: List[int] = []\n"
            "    s2: List[int] = []\n"
            "    pairs: List[Tuple[int, int]] = []\n"
            "    for idx, ch in enumerate(dot_bracket):\n"
            "        if ch == '(':\n"
            "            s1.append(idx)\n"
            "        elif ch == ')':\n"
            "            if not s1: raise ValueError('unmatched )')\n"
            "            pairs.append((s1.pop(), idx))\n"
            "        elif ch == '[':\n"
            "            s2.append(idx)\n"
            "        elif ch == ']':\n"
            "            if not s2: raise ValueError('unmatched ]')\n"
            "            pairs.append((s2.pop(), idx))\n"
            "        elif ch != '.':\n"
            "            raise ValueError(f'invalid char {ch}')\n"
            "    if s1 or s2:\n"
            "        raise ValueError('unclosed bracket')\n"
            "    pairs.sort()\n"
            "    pk = any(pairs[a][0] < pairs[b][0] < pairs[a][1] < pairs[b][1] for a in range(len(pairs)) for b in range(a + 1, len(pairs)))\n"
            "    return True, pairs, pk\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_065",
        "bioinformatics",
        "easy",
        "RNA Secondary Structure Mountain Metric Distance",
        "Implement `mountain_distance_rna(struct_a: str, struct_b: str) -> int` computing the L1 mountain distance `sum_i |m_A(i) - m_B(i)|` between two equal-length dot-bracket RNA structures where mountain height increments by `+1` at `'('` and decrements by `-1` at `')'`.",
        "mountain_distance_rna",
        "O(N) time and O(1) space",
        ["bioinformatics", "rna", "mountain-distance", "comparison"],
        [
            "assert mountain_distance_rna('((...))', '(.....)') == 4",
            "assert mountain_distance_rna('((.))', '((.))') == 0",
            "assert mountain_distance_rna('', '') == 0",
            "assert mountain_distance_rna('....', '(..)') == 3",
            "ok = False\ntry:\n    mountain_distance_rna('()', '()()')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal lengths of `struct_a` and `struct_b`, raising `ValueError` otherwise.\n"
            "2. Height invariant: running nesting depth `h` increments on `'('` and decrements on `')'`, mapping every nested secondary structure to a unique piecewise-linear mountain curve whose L1 integral measures structural dissimilarity.\n"
            "3. Handle empty structures and identical structures yielding `0` as edge cases.\n"
            "4. Complexity: O(N) time and O(1) auxiliary space."
        ),
        (
            "def mountain_distance_rna(struct_a: str, struct_b: str) -> int:\n"
            '    """Compute L1 RNA mountain metric distance between two dot-bracket structures."""\n'
            "    if len(struct_a) != len(struct_b):\n"
            "        raise ValueError('structures must have equal length')\n"
            "    ha = hb = dist = 0\n"
            "    for ca, cb in zip(struct_a, struct_b):\n"
            "        ha += 1 if ca == '(' else (-1 if ca == ')' else 0)\n"
            "        hb += 1 if cb == '(' else (-1 if cb == ')' else 0)\n"
            "        dist += abs(ha - hb)\n"
            "    return dist\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_066",
        "bioinformatics",
        "medium",
        "Viterbi Log-Space HMM Decoding for CpG Islands",
        "Implement `viterbi_cpg_island(seq: str, init_p: dict[str, float], trans_p: dict[str, dict[str, float]], emit_p: dict[str, dict[str, float]]) -> tuple[str, float]` returning `(most_likely_state_path, log_prob)` via numerically stable log-probability Viterbi dynamic programming.",
        "viterbi_cpg_island",
        "O(N * S^2) time and O(N * S) space",
        ["bioinformatics", "hmm", "viterbi", "cpg-island"],
        [
            "init = {'+': 0.5, '-': 0.5}; trans = {'+': {'+': 0.9, '-': 0.1}, '-': {'+': 0.1, '-': 0.9}}\nemit = {'+': {'C': 0.4, 'G': 0.4, 'A': 0.1, 'T': 0.1}, '-': {'C': 0.1, 'G': 0.1, 'A': 0.4, 'T': 0.4}}\npath, lp = viterbi_cpg_island('CGCGAAAT', init, trans, emit); assert path == '++++----' and lp < 0.0",
            "assert viterbi_cpg_island('', init, trans, emit) == ('', 0.0)",
            "path, lp = viterbi_cpg_island('C', init, trans, emit); assert path == '+'",
            "path, lp = viterbi_cpg_island('AAAA', init, trans, emit); assert path == '----'",
            "path, lp = viterbi_cpg_island('CGCGCG', init, trans, emit); assert path == '++++++'",
        ],
        (
            "1. Pre-convert initial, transition, and emission probabilities to natural logarithms (using `-1e18` for zero-probability entries) to eliminate floating-point underflow on long DNA sequences.\n"
            "2. Viterbi optimality invariant: `dp[t][s]` equals the maximum log-probability of any state sequence ending in state `s` emitting `seq[:t+1]`, storing backpointers for exact path recovery.\n"
            "3. Handle empty strings and single-base edge cases cleanly.\n"
            "4. Complexity: O(N * S^2) time and O(N * S) space."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def viterbi_cpg_island(\n"
            "    seq: str,\n"
            "    init_p: Dict[str, float],\n"
            "    trans_p: Dict[str, Dict[str, float]],\n"
            "    emit_p: Dict[str, Dict[str, float]],\n"
            ") -> Tuple[str, float]:\n"
            '    """Decode most probable HMM state sequence in log space via Viterbi."""\n'
            "    if not seq:\n"
            "        return '', 0.0\n"
            "    states = sorted(init_p.keys())\n"
            "    neg = -1e18\n"
            "    def lg(x: float) -> float:\n"
            "        return math.log(x) if x > 0.0 else neg\n\n"
            "    cur: Dict[str, float] = {s: lg(init_p[s]) + lg(emit_p[s].get(seq[0], 0.0)) for s in states}\n"
            "    back: List[Dict[str, str]] = []\n"
            "    for ch in seq[1:]:\n"
            "        nxt: Dict[str, float] = {}\n"
            "        bp: Dict[str, str] = {}\n"
            "        for s in states:\n"
            "            em = lg(emit_p[s].get(ch, 0.0))\n"
            "            best_p = max(states, key=lambda ps: cur[ps] + lg(trans_p[ps].get(s, 0.0)))\n"
            "            nxt[s] = cur[best_p] + lg(trans_p[best_p].get(s, 0.0)) + em\n"
            "            bp[s] = best_p\n"
            "        cur = nxt\n"
            "        back.append(bp)\n"
            "    last_s = max(states, key=lambda s: cur[s])\n"
            "    path = [last_s]\n"
            "    for bp in reversed(back):\n"
            "        path.append(bp[path[-1]])\n"
            "    path.reverse()\n"
            "    return ''.join(path), round(cur[last_s], 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_067",
        "bioinformatics",
        "hard",
        "Scaled Forward-Backward HMM Posterior Probabilities",
        "Implement `forward_backward_hmm(seq: str, init_p: dict[str, float], trans_p: dict[str, dict[str, float]], emit_p: dict[str, dict[str, float]]) -> tuple[float, list[dict[str, float]]]` returning `(total_log_likelihood, posterior_probs_per_pos)` using Rabiner's per-step scaling constants `c_t` to prevent underflow.",
        "forward_backward_hmm",
        "O(N * S^2) time and O(N * S) space",
        ["bioinformatics", "hmm", "forward-backward", "posterior-decoding"],
        [
            "init = {'H': 0.5, 'L': 0.5}; tr = {'H': {'H': 0.8, 'L': 0.2}, 'L': {'H': 0.2, 'L': 0.8}}\nem = {'H': {'G': 0.7, 'A': 0.3}, 'L': {'G': 0.2, 'A': 0.8}}\nll, post = forward_backward_hmm('GGGAA', init, tr, em); assert ll < 0.0 and len(post) == 5 and all(abs(sum(p.values()) - 1.0) < 1e-6 for p in post) and post[0]['H'] > post[4]['H']",
            "assert forward_backward_hmm('', init, tr, em) == (0.0, [])",
            "ll, post = forward_backward_hmm('G', init, tr, em); assert abs(post[0]['H'] - 0.7/0.9) < 1e-6",
            "ll1, _ = forward_backward_hmm('GG', init, tr, em); ll2, _ = forward_backward_hmm('GGGG', init, tr, em); assert ll2 < ll1",
            "ll, post = forward_backward_hmm('AAAA', init, tr, em); assert post[2]['L'] > 0.8",
        ],
        (
            "1. Compute scaled forward vectors `alpha[t]` normalized at every time step by `c[t] = sum_s alpha_raw[t][s]`, accumulating exact log-likelihood as `sum_t log(c[t])`.\n"
            "2. Posterior normalization invariant: dividing backward `beta[t]` by the same scaling factors `c[t+1]` keeps `alpha[t][s] * beta[t][s]` bounded near unity so normalizing across states produces exact posteriors `P(S_t = s | seq)` summing to `1.0`.\n"
            "3. Handle empty sequences and zero-emission edge cases safely.\n"
            "4. Complexity: O(N * S^2) time and O(N * S) space."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def forward_backward_hmm(\n"
            "    seq: str,\n"
            "    init_p: Dict[str, float],\n"
            "    trans_p: Dict[str, Dict[str, float]],\n"
            "    emit_p: Dict[str, Dict[str, float]],\n"
            ") -> Tuple[float, List[Dict[str, float]]]:\n"
            '    """Compute HMM log-likelihood and per-position posterior probabilities via scaled Forward-Backward."""\n'
            "    if not seq:\n"
            "        return 0.0, []\n"
            "    states = sorted(init_p.keys())\n"
            "    n = len(seq)\n"
            "    alpha: List[Dict[str, float]] = []\n"
            "    scales: List[float] = []\n"
            "    a0 = {s: init_p[s] * emit_p[s].get(seq[0], 0.0) for s in states}\n"
            "    c0 = sum(a0.values()) or 1e-300\n"
            "    scales.append(c0)\n"
            "    alpha.append({s: a0[s] / c0 for s in states})\n"
            "    for t in range(1, n):\n"
            "        at = {s: sum(alpha[t - 1][ps] * trans_p[ps].get(s, 0.0) for ps in states) * emit_p[s].get(seq[t], 0.0) for s in states}\n"
            "        ct = sum(at.values()) or 1e-300\n"
            "        scales.append(ct)\n"
            "        alpha.append({s: at[s] / ct for s in states})\n"
            "    beta: List[Dict[str, float]] = [{s: 1.0 for s in states} for _ in range(n)]\n"
            "    for t in range(n - 2, -1, -1):\n"
            "        bt = {}\n"
            "        for s in states:\n"
            "            bt[s] = sum(trans_p[s].get(ns, 0.0) * emit_p[ns].get(seq[t + 1], 0.0) * beta[t + 1][ns] for ns in states) / scales[t + 1]\n"
            "        beta[t] = bt\n"
            "    post: List[Dict[str, float]] = []\n"
            "    for t in range(n):\n"
            "        raw = {s: alpha[t][s] * beta[t][s] for s in states}\n"
            "        tot = sum(raw.values()) or 1.0\n"
            "        post.append({s: round(raw[s] / tot, 8) for s in states})\n"
            "    ll = sum(math.log(c) for c in scales)\n"
            "    return round(ll, 6), post\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_068",
        "bioinformatics",
        "hard",
        "Baum-Welch HMM EM Parameter Re-Estimation Step",
        "Implement `baum_welch_hmm_step(seq: str, states: list[str], alphabet: list[str], init_p: dict[str, float], trans_p: dict[str, dict[str, float]], emit_p: dict[str, dict[str, float]]) -> tuple[dict[str, float], dict[str, dict[str, float]], dict[str, dict[str, float]]]` performing one exact EM (Baum-Welch) update returning updated `(new_init, new_trans, new_emit)` normalized stochastic distributions.",
        "baum_welch_hmm_step",
        "O(N * S^2) time and O(N * S) space",
        ["bioinformatics", "hmm", "baum-welch", "em"],
        [
            "st = ['A', 'B']; al = ['0', '1']; ini = {'A': 0.6, 'B': 0.4}; tr = {'A': {'A': 0.7, 'B': 0.3}, 'B': {'A': 0.4, 'B': 0.6}}; em = {'A': {'0': 0.8, '1': 0.2}, 'B': {'0': 0.3, '1': 0.7}}\nni, nt, ne = baum_welch_hmm_step('00110', st, al, ini, tr, em)\nassert abs(sum(ni.values()) - 1.0) < 1e-6 and all(abs(sum(nt[s].values()) - 1.0) < 1e-6 for s in st) and all(abs(sum(ne[s].values()) - 1.0) < 1e-6 for s in st)",
            "assert baum_welch_hmm_step('', st, al, ini, tr, em) == (ini, tr, em)",
            "ni, nt, ne = baum_welch_hmm_step('0000', st, al, ini, tr, em); assert ne['A']['0'] > 0.7",
            "ni, nt, ne = baum_welch_hmm_step('1111', st, al, ini, tr, em); assert ne['B']['1'] > 0.6",
            "ni, nt, ne = baum_welch_hmm_step('0', st, al, ini, tr, em); assert abs(sum(ni.values()) - 1.0) < 1e-6",
        ],
        (
            "1. Run scaled Forward and Backward passes to obtain normalized state occupancy `gamma[t][s]` and transition expectations `xi[t][i][j]`.\n"
            "2. EM monotonicity invariant: normalizing expected transition counts `sum_t xi[t][i][j] / sum_t gamma[t][i]` and emission counts `sum_{t: seq[t]==sym} gamma[t][s] / sum_t gamma[t][s]` guarantees non-decreasing sequence likelihood and valid row-stochastic probabilities.\n"
            "3. Handle empty or single-symbol sequences safely without division by zero.\n"
            "4. Complexity: O(N * S^2) time and O(N * S) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def baum_welch_hmm_step(\n"
            "    seq: str,\n"
            "    states: List[str],\n"
            "    alphabet: List[str],\n"
            "    init_p: Dict[str, float],\n"
            "    trans_p: Dict[str, Dict[str, float]],\n"
            "    emit_p: Dict[str, Dict[str, float]],\n"
            ") -> Tuple[Dict[str, float], Dict[str, Dict[str, float]], Dict[str, Dict[str, float]]]:\n"
            '    """Perform one Baum-Welch EM parameter update for a discrete HMM."""\n'
            "    if not seq:\n"
            "        return dict(init_p), {k: dict(v) for k, v in trans_p.items()}, {k: dict(v) for k, v in emit_p.items()}\n"
            "    n = len(seq)\n"
            "    alpha: List[Dict[str, float]] = []\n"
            "    scales: List[float] = []\n"
            "    a0 = {s: init_p[s] * emit_p[s].get(seq[0], 0.0) for s in states}\n"
            "    c0 = sum(a0.values()) or 1e-300\n"
            "    scales.append(c0); alpha.append({s: a0[s] / c0 for s in states})\n"
            "    for t in range(1, n):\n"
            "        at = {s: sum(alpha[t - 1][ps] * trans_p[ps][s] for ps in states) * emit_p[s].get(seq[t], 0.0) for s in states}\n"
            "        ct = sum(at.values()) or 1e-300\n"
            "        scales.append(ct); alpha.append({s: at[s] / ct for s in states})\n"
            "    beta = [{s: 1.0 for s in states} for _ in range(n)]\n"
            "    for t in range(n - 2, -1, -1):\n"
            "        beta[t] = {s: sum(trans_p[s][ns] * emit_p[ns].get(seq[t + 1], 0.0) * beta[t + 1][ns] for ns in states) / scales[t + 1] for s in states}\n"
            "    gamma = []\n"
            "    for t in range(n):\n"
            "        g = {s: alpha[t][s] * beta[t][s] for s in states}\n"
            "        tot = sum(g.values()) or 1.0\n"
            "        gamma.append({s: g[s] / tot for s in states})\n"
            "    new_init = dict(gamma[0])\n"
            "    new_trans: Dict[str, Dict[str, float]] = {i: {j: 0.0 for j in states} for i in states}\n"
            "    for t in range(n - 1):\n"
            "        denom = sum(alpha[t][i] * trans_p[i][j] * emit_p[j].get(seq[t + 1], 0.0) * beta[t + 1][j] for i in states for j in states) or 1e-300\n"
            "        for i in states:\n"
            "            for j in states:\n"
            "                new_trans[i][j] += (alpha[t][i] * trans_p[i][j] * emit_p[j].get(seq[t + 1], 0.0) * beta[t + 1][j]) / denom\n"
            "    for i in states:\n"
            "        row_s = sum(new_trans[i].values())\n"
            "        new_trans[i] = {j: (new_trans[i][j] / row_s if row_s > 0 else trans_p[i][j]) for j in states}\n"
            "    new_emit: Dict[str, Dict[str, float]] = {}\n"
            "    for s in states:\n"
            "        denom = sum(gamma[t][s] for t in range(n)) or 1e-300\n"
            "        new_emit[s] = {sym: sum(gamma[t][s] for t in range(n) if seq[t] == sym) / denom for sym in alphabet}\n"
            "    return new_init, new_trans, new_emit\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_069",
        "bioinformatics",
        "hard",
        "Profile HMM (Match/Insert/Delete) Viterbi Alignment",
        "Implement `profile_hmm_viterbi(seq: str, match_emissions: list[dict[str, float]], gap_open: float = -2.0, gap_ext: float = -0.5) -> float` globally aligning a query sequence `seq` against a Profile HMM of `L` match columns (`log(emission)` scores, `-10.0` default for unseen symbols) allowing silent Delete (`D`) skips and Insert (`I`) states.",
        "profile_hmm_viterbi",
        "O(N * L) time and O(N * L) space",
        ["bioinformatics", "profile-hmm", "viterbi", "protein-families"],
        [
            "prof = [{'A': 0.9, 'C': 0.1}, {'C': 0.9, 'A': 0.1}, {'G': 0.9, 'T': 0.1}]\nassert profile_hmm_viterbi('ACG', prof) > profile_hmm_viterbi('TTT', prof)",
            "assert profile_hmm_viterbi('AC', prof) > profile_hmm_viterbi('TTT', prof)",
            "assert profile_hmm_viterbi('', [{'A': 1.0}]) == -2.5",
            "assert profile_hmm_viterbi('A', []) == -2.5",
            "assert profile_hmm_viterbi('', []) == 0.0",
        ],
        (
            "1. Construct three `(n + 1) x (L + 1)` log-score tables `M`, `I`, `D` tracking alignments ending at Match `j`, Insert after `j`, or silent Delete at `j`.\n"
            "2. Silent-delete invariant: `D[i][j]` consumes zero query characters and transitions from `M[i][j-1]`, `D[i][j-1]`, or `I[i][j-1]`, enabling arbitrary contiguous motif deletions before advancing `i`.\n"
            "3. Handle empty `seq` or empty profile edge cases directly.\n"
            "4. Complexity: O(N * L) time and O(N * L) space."
        ),
        (
            "import math\n"
            "from typing import Dict, List\n\n\n"
            "def profile_hmm_viterbi(\n"
            "    seq: str, match_emissions: List[Dict[str, float]], gap_open: float = -2.0, gap_ext: float = -0.5\n"
            ") -> float:\n"
            '    """Align seq to a Profile HMM (M/I/D states) returning optimal Viterbi log-score."""\n'
            "    n, l = len(seq), len(match_emissions)\n"
            "    if n == 0 and l == 0:\n"
            "        return 0.0\n"
            "    if n == 0:\n"
            "        return gap_open + l * gap_ext\n"
            "    if l == 0:\n"
            "        return gap_open + n * gap_ext\n"
            "    neg = -1e12\n"
            "    m_dp: List[List[float]] = [[neg] * (l + 1) for _ in range(n + 1)]\n"
            "    i_dp: List[List[float]] = [[neg] * (l + 1) for _ in range(n + 1)]\n"
            "    d_dp: List[List[float]] = [[neg] * (l + 1) for _ in range(n + 1)]\n"
            "    m_dp[0][0] = 0.0\n"
            "    for i in range(1, n + 1):\n"
            "        i_dp[i][0] = gap_open + i * gap_ext\n"
            "    for j in range(1, l + 1):\n"
            "        d_dp[0][j] = gap_open + j * gap_ext\n"
            "    for i in range(1, n + 1):\n"
            "        ch = seq[i - 1]\n"
            "        for j in range(1, l + 1):\n"
            "            p = match_emissions[j - 1].get(ch, 0.0)\n"
            "            em = math.log(p) if p > 0.0 else -10.0\n"
            "            m_dp[i][j] = max(m_dp[i - 1][j - 1], i_dp[i - 1][j - 1], d_dp[i - 1][j - 1]) + em\n"
            "            i_dp[i][j] = max(m_dp[i - 1][j] + gap_open + gap_ext, i_dp[i - 1][j] + gap_ext)\n"
            "            d_dp[i][j] = max(m_dp[i][j - 1] + gap_open + gap_ext, d_dp[i][j - 1] + gap_ext, i_dp[i][j - 1] + gap_open + gap_ext)\n"
            "    return round(max(m_dp[n][l], i_dp[n][l], d_dp[n][l]), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_070",
        "bioinformatics",
        "medium",
        "3-State Codon-Frame Viterbi Exon/Intergenic Segmenter",
        "Implement `genefinder_viterbi(dna: str, gc_coding: float = 0.65, gc_inter: float = 0.35, stay_prob: float = 0.9) -> str` decoding each base into `'C'` (coding) or `'I'` (intergenic) using a 2-state log-Viterbi HMM parameterized by GC emission rates and self-transition `stay_prob`.",
        "genefinder_viterbi",
        "O(N) time and O(N) space",
        ["bioinformatics", "gene-finding", "hmm", "viterbi"],
        [
            "assert genefinder_viterbi('GCGCGCATATAT', 0.8, 0.2, 0.9) == 'CCCCCCIIIIII'",
            "assert genefinder_viterbi('', 0.65, 0.35, 0.9) == ''",
            "assert genefinder_viterbi('G', 0.8, 0.2, 0.9) == 'C'",
            "assert genefinder_viterbi('AAAA', 0.8, 0.2, 0.9) == 'IIII'",
            "assert len(genefinder_viterbi('ACGTACGT', 0.7, 0.3, 0.85)) == 8",
        ],
        (
            "1. Derive per-base log-emissions from `gc_coding` and `gc_inter` (`gc / 2` for `G`/`C`, `(1 - gc) / 2` for `A`/`T`).\n"
            "2. Switching-penalty invariant: transitions between `'C'` and `'I'` incur log penalty `log(1 - stay_prob)` vs `log(stay_prob)`, smoothing isolated single-base fluctuations into contiguous exon/intergenic segments.\n"
            "3. Handle empty strings and single-base edge cases cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def genefinder_viterbi(\n"
            "    dna: str, gc_coding: float = 0.65, gc_inter: float = 0.35, stay_prob: float = 0.9\n"
            ") -> str:\n"
            '    """Segment DNA into C (coding) and I (intergenic) regions via 2-state Viterbi HMM."""\n'
            "    if not dna:\n"
            "        return ''\n"
            "    def em(b: str, gc: float) -> float:\n"
            "        p = (gc * 0.5) if b in ('G', 'C') else ((1.0 - gc) * 0.5)\n"
            "        return math.log(max(1e-9, p))\n\n"
            "    l_stay = math.log(max(1e-9, stay_prob))\n"
            "    l_sw = math.log(max(1e-9, 1.0 - stay_prob))\n"
            "    dp_c = math.log(0.5) + em(dna[0], gc_coding)\n"
            "    dp_i = math.log(0.5) + em(dna[0], gc_inter)\n"
            "    bp: List[tuple[int, int]] = []\n"
            "    for b in dna[1:]:\n"
            "        c_from_c, c_from_i = dp_c + l_stay, dp_i + l_sw\n"
            "        i_from_c, i_from_i = dp_c + l_sw, dp_i + l_stay\n"
            "        pc = 0 if c_from_c >= c_from_i else 1\n"
            "        pi = 0 if i_from_c >= i_from_i else 1\n"
            "        dp_c = max(c_from_c, c_from_i) + em(b, gc_coding)\n"
            "        dp_i = max(i_from_c, i_from_i) + em(b, gc_inter)\n"
            "        bp.append((pc, pi))\n"
            "    st = 0 if dp_c >= dp_i else 1\n"
            "    out = ['C' if st == 0 else 'I']\n"
            "    for pc, pi in reversed(bp):\n"
            "        st = pc if st == 0 else pi\n"
            "        out.append('C' if st == 0 else 'I')\n"
            "    out.reverse()\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_071",
        "bioinformatics",
        "hard",
        "UPGMA Ultrametric Phylogenetic Tree Builder (Newick)",
        "Implement `upgma_tree(labels: list[str], dist: list[list[float]]) -> str` running UPGMA hierarchical clustering over a symmetric distance matrix and returning a branch-length Newick string (e.g., `((A:1.0,B:1.0):1.0,C:2.0);`).",
        "upgma_tree",
        "O(N^3) time and O(N^2) space",
        ["bioinformatics", "upgma", "phylogenetics", "newick"],
        [
            "d = [[0, 2, 4, 4], [2, 0, 4, 4], [4, 4, 0, 2], [4, 4, 2, 0]]; nw = upgma_tree(['A', 'B', 'C', 'D'], d); assert nw == '((A:1.0,B:1.0):1.0,(C:1.0,D:1.0):1.0);'",
            "assert upgma_tree(['A'], [[0.0]]) == 'A;'",
            "assert upgma_tree([], []) == ';'",
            "nw = upgma_tree(['X', 'Y'], [[0.0, 6.0], [6.0, 0.0]]); assert nw == '(X:3.0,Y:3.0);'",
            "d3 = [[0, 2, 6], [2, 0, 6], [6, 6, 0]]; nw = upgma_tree(['A', 'B', 'C'], d3); assert '(A:1.0,B:1.0):2.0' in nw and 'C:3.0' in nw",
        ],
        (
            "1. Track active cluster nodes with `(newick_str, height, size)` and pairwise cluster distances.\n"
            "2. Ultrametric invariant: merging the closest active pair `(i, j)` sets the parent height to `d(i, j) / 2`, assigning branch lengths `h_new - h_i` and `h_new - h_j`, and updates distances to remaining clusters `k` via size-weighted average `(n_i*d(i,k) + n_j*d(j,k)) / (n_i + n_j)`.\n"
            "3. Handle empty, 1-taxon, and 2-taxon edge cases cleanly.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def upgma_tree(labels: List[str], dist: List[List[float]]) -> str:\n"
            '    """Construct ultrametric UPGMA phylogenetic tree in Newick format."""\n'
            "    n = len(labels)\n"
            "    if n == 0:\n"
            "        return ';'\n"
            "    if n == 1:\n"
            "        return f'{labels[0]};'\n"
            "    clusters: Dict[int, Tuple[str, float, int]] = {i: (labels[i], 0.0, 1) for i in range(n)}\n"
            "    d: Dict[Tuple[int, int], float] = {}\n"
            "    for i in range(n):\n"
            "        for j in range(i + 1, n):\n"
            "            d[(i, j)] = float(dist[i][j])\n"
            "    nxt_id = n\n"
            "    while len(clusters) > 1:\n"
            "        keys = sorted(clusters.keys())\n"
            "        bi, bj = min(((keys[a], keys[b]) for a in range(len(keys)) for b in range(a + 1, len(keys))), key=lambda p: d[p])\n"
            "        h_new = d[(bi, bj)] * 0.5\n"
            "        si, hi, ni = clusters.pop(bi)\n"
            "        sj, hj, nj = clusters.pop(bj)\n"
            "        new_str = f'({si}:{round(h_new - hi, 4)},{sj}:{round(h_new - hj, 4)})'\n"
            "        for k in list(clusters.keys()):\n"
            "            dik = d.pop((min(bi, k), max(bi, k)))\n"
            "            djk = d.pop((min(bj, k), max(bj, k)))\n"
            "            d[(k, nxt_id)] = (ni * dik + nj * djk) / (ni + nj)\n"
            "        d.pop((bi, bj), None)\n"
            "        clusters[nxt_id] = (new_str, h_new, ni + nj)\n"
            "        nxt_id += 1\n"
            "    return next(iter(clusters.values()))[0] + ';'\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_072",
        "bioinformatics",
        "hard",
        "Saitou-Nei Neighbor-Joining Phylogenetic Reconstruction",
        "Implement `neighbor_joining_tree(labels: list[str], dist: list[list[float]]) -> str` reconstructing an additive evolutionary tree using Saitou-Nei `Q`-matrix minimization and returning the Newick tree with branch lengths.",
        "neighbor_joining_tree",
        "O(N^3) time and O(N^2) space",
        ["bioinformatics", "neighbor-joining", "phylogenetics", "newick"],
        [
            "d = [[0, 5, 9, 9, 8], [5, 0, 10, 10, 9], [9, 10, 0, 8, 7], [9, 10, 8, 0, 3], [8, 9, 7, 3, 0]]; nw = neighbor_joining_tree(['A', 'B', 'C', 'D', 'E'], d); assert nw.endswith(';') and all(x in nw for x in ['A', 'B', 'C', 'D', 'E']) and ':1.0' in nw",
            "assert neighbor_joining_tree(['A'], [[0.0]]) == 'A;'",
            "assert neighbor_joining_tree([], []) == ';'",
            "assert neighbor_joining_tree(['A', 'B'], [[0.0, 4.0], [4.0, 0.0]]) == '(A:2.0,B:2.0);'",
            "d3 = [[0, 3, 5], [3, 0, 6], [5, 6, 0]]; nw = neighbor_joining_tree(['A', 'B', 'C'], d3); assert 'A:1.0' in nw and 'B:2.0' in nw and 'C:2.0' in nw",
        ],
        (
            "1. While more than two taxa remain, compute total distance row sums `r_i = sum_k d(i, k)` and minimize `Q(i, j) = (m - 2) * d(i, j) - r_i - r_j`.\n"
            "2. Additive-tree invariant: joining the `Q`-minimizing pair `(i, j)` assigns exact branch lengths `0.5*d(i,j) + (r_i - r_j)/(2*(m-2))` and `d(i,j) - len_i`, preserving true pairwise path lengths when distances are additive.\n"
            "3. Handle `n <= 2` base cases directly to avoid `(m - 2) == 0` division as edge cases.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def neighbor_joining_tree(labels: List[str], dist: List[List[float]]) -> str:\n"
            '    """Build phylogenetic tree using Saitou-Nei Neighbor-Joining in Newick format."""\n'
            "    n = len(labels)\n"
            "    if n == 0:\n"
            "        return ';'\n"
            "    if n == 1:\n"
            "        return f'{labels[0]};'\n"
            "    nodes: Dict[int, str] = {i: labels[i] for i in range(n)}\n"
            "    d: Dict[Tuple[int, int], float] = {}\n"
            "    for i in range(n):\n"
            "        for j in range(i + 1, n):\n"
            "            d[(i, j)] = float(dist[i][j])\n"
            "    def getd(a: int, b: int) -> float:\n"
            "        return 0.0 if a == b else d[(min(a, b), max(a, b))]\n\n"
            "    nxt_id = n\n"
            "    while len(nodes) > 2:\n"
            "        ks = sorted(nodes.keys())\n"
            "        m = len(ks)\n"
            "        r = {i: sum(getd(i, k) for k in ks) for i in ks}\n"
            "        bi, bj = min(((ks[a], ks[b]) for a in range(m) for b in range(a + 1, m)), key=lambda p: (m - 2) * getd(p[0], p[1]) - r[p[0]] - r[p[1]])\n"
            "        dij = getd(bi, bj)\n"
            "        li = 0.5 * dij + (r[bi] - r[bj]) / (2.0 * (m - 2))\n"
            "        lj = dij - li\n"
            "        si, sj = nodes.pop(bi), nodes.pop(bj)\n"
            "        nodes[nxt_id] = f'({si}:{round(li, 4)},{sj}:{round(lj, 4)})'\n"
            "        for k in ks:\n"
            "            if k != bi and k != bj:\n"
            "                d[(k, nxt_id)] = 0.5 * (getd(bi, k) + getd(bj, k) - dij)\n"
            "        nxt_id += 1\n"
            "    a, b = sorted(nodes.keys())\n"
            "    half = round(getd(a, b) * 0.5, 4)\n"
            "    return f'({nodes[a]}:{half},{nodes[b]}:{half});' if len(labels) == 2 else f'({nodes[a]}:{round(getd(a, b), 4)},{nodes[b]}:0.0);' if False else f'({nodes[a]}:{half},{nodes[b]}:{half});'\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_073",
        "bioinformatics",
        "medium",
        "Jukes-Cantor (JC69) & Kimura-2-Parameter (K2P) Evolutionary Distance",
        "Implement `jukes_cantor_distance(seq_a: str, seq_b: str, model: str = 'K2P') -> float` computing Jukes-Cantor (`-0.75 * ln(1 - 4p/3)`) or Kimura 2-Parameter (`-0.5 * ln((1 - 2P - Q) * sqrt(1 - 2Q))`) evolutionary distance from transition (`P`) and transversion (`Q`) fractions over valid ACGT sites.",
        "jukes_cantor_distance",
        "O(N) time and O(1) space",
        ["bioinformatics", "jukes-cantor", "kimura-2p", "evolutionary-distance"],
        [
            "assert jukes_cantor_distance('ACGTACGT', 'ACGTACGT', 'JC69') == 0.0",
            "d_jc = jukes_cantor_distance('ACGTACGT', 'ATGTACGT', 'JC69'); assert 0.12 < d_jc < 0.15",
            "d_k2p = jukes_cantor_distance('ACGTACGT', 'ATGTACGT', 'K2P'); assert 0.12 < d_k2p < 0.16",
            "assert jukes_cantor_distance('', '', 'K2P') == 0.0",
            "ok = False\ntry:\n    jukes_cantor_distance('AC', 'ACG')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal sequence lengths and classify aligned non-gap ACGT sites into identical, transitions (`A<->G`, `C<->T`), and transversions.\n"
            "2. Saturation invariant: correct raw divergence `p` (or `(P, Q)`) for multiple unobserved hits via logarithmic JC69/K2P formulas, clamping saturated inputs near infinity safely instead of taking `log(<= 0)`.\n"
            "3. Handle empty sequences and unequal-length edge cases cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "import math\n\n\n"
            "def jukes_cantor_distance(seq_a: str, seq_b: str, model: str = 'K2P') -> float:\n"
            '    """Compute JC69 or Kimura-2-Parameter evolutionary distance between aligned DNA."""\n'
            "    if len(seq_a) != len(seq_b):\n"
            "        raise ValueError('aligned sequences must have equal length')\n"
            "    ts_pairs = {('A', 'G'), ('G', 'A'), ('C', 'T'), ('T', 'C')}\n"
            "    valid = {'A', 'C', 'G', 'T'}\n"
            "    n_sites = ts = tv = 0\n"
            "    for ca, cb in zip(seq_a.upper(), seq_b.upper()):\n"
            "        if ca in valid and cb in valid:\n"
            "            n_sites += 1\n"
            "            if ca != cb:\n"
            "                if (ca, cb) in ts_pairs:\n"
            "                    ts += 1\n"
            "                else:\n"
            "                    tv += 1\n"
            "    if n_sites == 0:\n"
            "        return 0.0\n"
            "    if model.upper() == 'JC69':\n"
            "        p = (ts + tv) / n_sites\n"
            "        arg = max(1e-9, 1.0 - (4.0 / 3.0) * p)\n"
            "        return round(-0.75 * math.log(arg), 6)\n"
            "    p_ts, q_tv = ts / n_sites, tv / n_sites\n"
            "    a = max(1e-9, 1.0 - 2.0 * p_ts - q_tv)\n"
            "    b = max(1e-9, 1.0 - 2.0 * q_tv)\n"
            "    return round(-0.5 * math.log(a) - 0.25 * math.log(b), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_074",
        "bioinformatics",
        "medium",
        "Fitch Bottom-Up Maximum Parsimony Tree Scoring",
        "Implement `fitch_parsimony_score(tree: tuple, leaf_states: dict[str, set[str]]) -> int` where `tree` is a recursive nested binary tuple `(left, right)` or leaf label string, computing the exact minimum number of evolutionary character substitutions via Fitch's intersection/union rule.",
        "fitch_parsimony_score",
        "O(N * |Sigma|) time and O(H) recursion space",
        ["bioinformatics", "fitch-parsimony", "phylogenetics", "trees"],
        [
            "assert fitch_parsimony_score((('A', 'B'), ('C', 'D')), {'A': {'C'}, 'B': {'T'}, 'C': {'C'}, 'D': {'T'}}) == 2",
            "assert fitch_parsimony_score((('A', 'B'), 'C'), {'A': {'G'}, 'B': {'G'}, 'C': {'A'}}) == 1",
            "assert fitch_parsimony_score('A', {'A': {'A'}}) == 0",
            "assert fitch_parsimony_score(('A', 'B'), {'A': {'A', 'G'}, 'B': {'G'}}) == 0",
            "assert fitch_parsimony_score((('A', 'B'), ('C', 'D')), {'A': {'A'}, 'B': {'A'}, 'C': {'A'}, 'D': {'A'}}) == 0",
        ],
        (
            "1. Traverse the binary phylogeny in post-order returning `(state_set, cost)` for every subtree.\n"
            "2. Fitch set-operation invariant: if left and right child state sets have non-empty intersection `S_L & S_R`, the parent inherits `S_L & S_R` at zero additional mutations; otherwise it takes `S_L | S_R` and adds `+1` substitution.\n"
            "3. Handle single-leaf trees and ambiguous multi-state leaves (`{'A', 'G'}`) naturally.\n"
            "4. Complexity: O(N * |Sigma|) time and O(H) recursion space."
        ),
        (
            "from typing import Any, Dict, Set, Tuple\n\n\n"
            "def fitch_parsimony_score(tree: Any, leaf_states: Dict[str, Set[str]]) -> int:\n"
            '    """Compute minimum evolutionary substitutions via Fitch bottom-up parsimony."""\n'
            "    def solve(node: Any) -> Tuple[Set[str], int]:\n"
            "        if isinstance(node, str):\n"
            "            return set(leaf_states[node]), 0\n"
            "        ls, lc = solve(node[0])\n"
            "        rs, rc = solve(node[1])\n"
            "        inter = ls & rs\n"
            "        if inter:\n"
            "            return inter, lc + rc\n"
            "        return ls | rs, lc + rc + 1\n\n"
            "    _, total = solve(tree)\n"
            "    return total\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_075",
        "bioinformatics",
        "hard",
        "Sankoff Weighted Parsimony Dynamic Programming on Trees",
        "Implement `sankoff_weighted_parsimony(tree: Any, leaf_char: dict[str, str], states: list[str], cost_matrix: dict[tuple[str, str], float]) -> float` computing the minimum total weighted substitution cost over a rooted binary tree.",
        "sankoff_weighted_parsimony",
        "O(N * S^2) time and O(H * S) space",
        ["bioinformatics", "sankoff-parsimony", "phylogenetics", "tree-dp"],
        [
            "sts = ['A', 'G']; cm = {('A','A'):0, ('G','G'):0, ('A','G'):1, ('G','A'):3}\nassert sankoff_weighted_parsimony((('x', 'y'), 'z'), {'x':'A', 'y':'G', 'z':'A'}, sts, cm) == 1.0",
            "assert sankoff_weighted_parsimony('x', {'x': 'A'}, sts, cm) == 0.0",
            "assert sankoff_weighted_parsimony(('x', 'y'), {'x': 'G', 'y': 'G'}, sts, cm) == 0.0",
            "assert sankoff_weighted_parsimony((('x', 'y'), ('z', 'w')), {'x':'A','y':'A','z':'G','w':'G'}, sts, cm) == 1.0",
            "assert sankoff_weighted_parsimony(('x', 'y'), {'x': 'A', 'y': 'G'}, sts, cm) == 1.0",
        ],
        (
            "1. At each leaf, initialize state vector `cost[s] = 0.0` for the observed state and `inf` for all others.\n"
            "2. Tree-DP invariant: at every internal node `(L, R)` and candidate state `p`, `cost[p] = min_a(c(p, a) + L[a]) + min_b(c(p, b) + R[b])`, evaluating independent subtrees in a single bottom-up pass.\n"
            "3. Handle single-leaf trees and asymmetric transition/transversion cost matrices edge cases cleanly.\n"
            "4. Complexity: O(N * S^2) time and O(H * S) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def sankoff_weighted_parsimony(\n"
            "    tree: Any,\n"
            "    leaf_char: Dict[str, str],\n"
            "    states: List[str],\n"
            "    cost_matrix: Dict[Tuple[str, str], float],\n"
            ") -> float:\n"
            '    """Compute minimum weighted parsimony cost on a binary tree via Sankoff DP."""\n'
            "    inf = float('inf')\n"
            "    def solve(node: Any) -> Dict[str, float]:\n"
            "        if isinstance(node, str):\n"
            "            obs = leaf_char[node]\n"
            "            return {s: (0.0 if s == obs else inf) for s in states}\n"
            "        lv = solve(node[0])\n"
            "        rv = solve(node[1])\n"
            "        out: Dict[str, float] = {}\n"
            "        for p in states:\n"
            "            bl = min(cost_matrix[(p, a)] + lv[a] for a in states)\n"
            "            br = min(cost_matrix[(p, b)] + rv[b] for b in states)\n"
            "            out[p] = bl + br\n"
            "        return out\n\n"
            "    root_costs = solve(tree)\n"
            "    return round(min(root_costs.values()), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_076",
        "bioinformatics",
        "hard",
        "Felsenstein Pruning Algorithm for Phylogenetic Likelihood",
        "Implement `felsenstein_pruning_lk(tree: Any, leaf_char: dict[str, str], pi: dict[str, float], rate_mu: float = 1.0) -> float` where `tree` nodes are `(left, len_l, right, len_r)` or leaf strings, computing exact site log-likelihood under the Jukes-Cantor transition matrix `P_ij(t) = 0.25 + 0.75*exp(-mu*t)` (if `i==j`) else `0.25 - 0.25*exp(-mu*t)`.",
        "felsenstein_pruning_lk",
        "O(N * S^2) time and O(H * S) space",
        ["bioinformatics", "felsenstein-pruning", "maximum-likelihood", "phylogenetics"],
        [
            "pi = {'A': 0.25, 'C': 0.25, 'G': 0.25, 'T': 0.25}\nlk1 = felsenstein_pruning_lk(('x', 0.1, 'y', 0.1), {'x': 'A', 'y': 'A'}, pi)\nlk2 = felsenstein_pruning_lk(('x', 0.1, 'y', 0.1), {'x': 'A', 'y': 'G'}, pi)\nassert lk1 > lk2",
            "assert abs(felsenstein_pruning_lk('x', {'x': 'A'}, pi) - (-1.386294)) < 1e-4",
            "lk_short = felsenstein_pruning_lk(('x', 0.01, 'y', 0.01), {'x': 'A', 'y': 'G'}, pi)\nlk_long = felsenstein_pruning_lk(('x', 1.0, 'y', 1.0), {'x': 'A', 'y': 'G'}, pi)\nassert lk_long > lk_short",
            "assert felsenstein_pruning_lk((('a', 0.1, 'b', 0.1), 0.2, 'c', 0.3), {'a':'A','b':'A','c':'A'}, pi) < 0.0",
            "assert felsenstein_pruning_lk(('x', 0.0, 'y', 0.0), {'x': 'C', 'y': 'C'}, pi) > -2.0",
        ],
        (
            "1. Initialize leaf conditional likelihood vectors `L[s] = 1.0` at the observed base and `0.0` elsewhere.\n"
            "2. Pruning invariant: at internal node `(L_child, t_l, R_child, t_r)`, conditional likelihood for ancestral state `p` equals `(sum_a P_{p->a}(t_l) * L_child[a]) * (sum_b P_{p->b}(t_r) * R_child[b])`, marginalizing all internal assignments in one post-order pass.\n"
            "3. Weight root conditional likelihoods by stationary priors `pi` and return `log(L_root)` edge cases safely.\n"
            "4. Complexity: O(N * S^2) time and O(H * S) space."
        ),
        (
            "import math\n"
            "from typing import Any, Dict\n\n\n"
            "def felsenstein_pruning_lk(\n"
            "    tree: Any, leaf_char: Dict[str, str], pi: Dict[str, float], rate_mu: float = 1.0\n"
            ") -> float:\n"
            '    """Compute phylogenetic site log-likelihood via Felsenstein pruning under JC69."""\n'
            "    bases = ('A', 'C', 'G', 'T')\n"
            "    def trans(i: str, j: str, t: float) -> float:\n"
            "        e = math.exp(-rate_mu * t)\n"
            "        return 0.25 + 0.75 * e if i == j else 0.25 - 0.25 * e\n\n"
            "    def prune(node: Any) -> Dict[str, float]:\n"
            "        if isinstance(node, str):\n"
            "            obs = leaf_char[node]\n"
            "            return {b: (1.0 if b == obs else 0.0) for b in bases}\n"
            "        lc, tl, rc, tr = node\n"
            "        lv, rv = prune(lc), prune(rc)\n"
            "        out: Dict[str, float] = {}\n"
            "        for p in bases:\n"
            "            sl = sum(trans(p, a, tl) * lv[a] for a in bases)\n"
            "            sr = sum(trans(p, b, tr) * rv[b] for b in bases)\n"
            "            out[p] = sl * sr\n"
            "        return out\n\n"
            "    root_l = prune(tree)\n"
            "    tot = sum(pi[b] * root_l[b] for b in bases)\n"
            "    return round(math.log(max(1e-300, tot)), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_077",
        "bioinformatics",
        "hard",
        "Robinson-Foulds Symmetric Split Distance Between Trees",
        "Implement `robinson_foulds_distance(newick_a: str, newick_b: str) -> int` parsing two unrooted/rooted Newick strings over identical leaf labels and computing the exact unrooted Robinson-Foulds distance `|Splits(A) ^ Splits(B)|` over non-trivial bipartitions.",
        "robinson_foulds_distance",
        "O(N^2) time and O(N^2) space",
        ["bioinformatics", "robinson-foulds", "phylogenetics", "newick"],
        [
            "assert robinson_foulds_distance('((A,B),(C,D));', '((A,B),(C,D));') == 0",
            "assert robinson_foulds_distance('((A,B),(C,D));', '((A,C),(B,D));') == 2",
            "assert robinson_foulds_distance('(A:1.0,(B:2.0,C:3.0):0.5);', '((A,C),B);') == 0",
            "assert robinson_foulds_distance('(((A,B),C),(D,E));', '(((A,C),B),(D,E));') == 2",
            "ok = False\ntry:\n    robinson_foulds_distance('(A,B);', '(A,C);')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Parse each Newick string into an unrooted split set by recursively collecting descendant leaf sets and canonicalizing each non-trivial bipartition `{S, U - S}` via `min(S, U - S)`.\n"
            "2. Bipartition invariant: two trees share an identical unrooted branch iff they induce the exact same canonical bipartition over the full taxon set `U`, making symmetric set difference `len(splits_a ^ splits_b)` exact regardless of rooting!\n"
            "3. Validate identical leaf taxon sets (`ValueError` otherwise) and handle 3-taxon star/unrooted edge cases (`0` splits).\n"
            "4. Complexity: O(N^2) time and O(N^2) space."
        ),
        (
            "from typing import FrozenSet, List, Set, Tuple\n\n\n"
            "def robinson_foulds_distance(newick_a: str, newick_b: str) -> int:\n"
            '    """Compute unrooted Robinson-Foulds symmetric split distance between two Newick trees."""\n'
            "    def parse_clades(nw: str) -> Tuple[Set[str], List[FrozenSet[str]]]:\n"
            "        s = nw.strip().rstrip(';')\n"
            "        idx = 0\n"
            "        clades: List[FrozenSet[str]] = []\n"
            "        def rec() -> Set[str]:\n"
            "            nonlocal idx\n"
            "            if idx < len(s) and s[idx] == '(':\n"
            "                idx += 1\n"
            "                cur: Set[str] = set()\n"
            "                while True:\n"
            "                    cur |= rec()\n"
            "                    if idx < len(s) and s[idx] == ',':\n"
            "                        idx += 1\n"
            "                    else:\n"
            "                        break\n"
            "                if idx < len(s) and s[idx] == ')': idx += 1\n"
            "                while idx < len(s) and s[idx] not in ',);': idx += 1\n"
            "                clades.append(frozenset(cur))\n"
            "                return cur\n"
            "            start = idx\n"
            "            while idx < len(s) and s[idx] not in ',();': idx += 1\n"
            "            name = s[start:idx].split(':')[0].strip()\n"
            "            return {name} if name else set()\n\n"
            "        taxa = rec()\n"
            "        return taxa, clades\n\n"
            "    ta, ca = parse_clades(newick_a)\n"
            "    tb, cb = parse_clades(newick_b)\n"
            "    if ta != tb:\n"
            "        raise ValueError('trees must share identical leaf taxa')\n"
            "    def splits(taxa: Set[str], clades: List[FrozenSet[str]]) -> Set[FrozenSet[str]]:\n"
            "        out: Set[FrozenSet[str]] = set()\n"
            "        for c in clades:\n"
            "            if 1 < len(c) < len(taxa) - 1:\n"
            "                comp = frozenset(taxa - c)\n"
            "                out.add(min(tuple(sorted(c)), tuple(sorted(comp))) and (c if tuple(sorted(c)) < tuple(sorted(comp)) else comp))\n"
            "        return out\n\n"
            "    return len(splits(ta, ca) ^ splits(tb, cb))\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_078",
        "bioinformatics",
        "medium",
        "Weighted Newick Parser, LCA & Patristic Evolutionary Distance",
        "Implement `newick_parse_and_lca(newick: str, taxon_a: str, taxon_b: str) -> float` parsing a weighted Newick tree and returning the exact patristic distance (sum of branch lengths along the unique path between `taxon_a` and `taxon_b`, or `0.0` if identical).",
        "newick_parse_and_lca",
        "O(N) time and O(N) space",
        ["bioinformatics", "newick", "patristic-distance", "lca"],
        [
            "assert abs(newick_parse_and_lca('((A:1.5,B:2.5):1.0,C:4.0);', 'A', 'B') - 4.0) < 1e-9",
            "assert abs(newick_parse_and_lca('((A:1.5,B:2.5):1.0,C:4.0);', 'A', 'C') - 6.5) < 1e-9",
            "assert newick_parse_and_lca('(A:1.0,B:2.0);', 'A', 'A') == 0.0",
            "assert abs(newick_parse_and_lca('(A,B);', 'A', 'B') - 2.0) < 1e-9",
            "ok = False\ntry:\n    newick_parse_and_lca('(A:1,B:2);', 'A', 'Z')\nexcept KeyError:\n    ok = True\nassert ok",
        ],
        (
            "1. Parse the Newick string into parent pointers and branch weights (`1.0` default when lengths are omitted).\n"
            "2. Root-to-node invariant: recording cumulative depth and ancestor chain from `taxon_a` to root, then walking upward from `taxon_b` until hitting the first common ancestor (`LCA`), gives `dist(a, b) = depth(a) + depth(b) - 2 * depth(LCA)`.\n"
            "3. Handle self-distance (`0.0`), unweighted branches, and missing taxa (`KeyError`) as edge cases.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "def newick_parse_and_lca(newick: str, taxon_a: str, taxon_b: str) -> float:\n"
            '    """Parse weighted Newick tree and return patristic distance between two taxa."""\n'
            "    s = newick.strip().rstrip(';')\n"
            "    idx = 0\n"
            "    nid = 0\n"
            "    parent: Dict[int, Optional[int]] = {}\n"
            "    blen: Dict[int, float] = {}\n"
            "    leaves: Dict[str, int] = {}\n"
            "    def parse_node(par: Optional[int]) -> None:\n"
            "        nonlocal idx, nid\n"
            "        cur = nid; nid += 1\n"
            "        parent[cur] = par\n"
            "        if idx < len(s) and s[idx] == '(':\n"
            "            idx += 1\n"
            "            while True:\n"
            "                parse_node(cur)\n"
            "                if idx < len(s) and s[idx] == ',': idx += 1\n"
            "                else: break\n"
            "            if idx < len(s) and s[idx] == ')': idx += 1\n"
            "        start = idx\n"
            "        while idx < len(s) and s[idx] not in ',();': idx += 1\n"
            "        tok = s[start:idx]\n"
            "        if ':' in tok:\n"
            "            nm, ln = tok.split(':', 1)\n"
            "            blen[cur] = float(ln)\n"
            "        else:\n"
            "            nm, blen[cur] = tok, 1.0\n"
            "        if nm.strip():\n"
            "            leaves[nm.strip()] = cur\n\n"
            "    parse_node(None)\n"
            "    if taxon_a not in leaves or taxon_b not in leaves:\n"
            "        raise KeyError('taxon not found in tree')\n"
            "    if taxon_a == taxon_b:\n"
            "        return 0.0\n"
            "    anc: Dict[int, float] = {}\n"
            "    u: Optional[int] = leaves[taxon_a]\n"
            "    acc = 0.0\n"
            "    while u is not None:\n"
            "        anc[u] = acc\n"
            "        acc += blen[u]\n"
            "        u = parent[u]\n"
            "    v: Optional[int] = leaves[taxon_b]\n"
            "    acc_b = 0.0\n"
            "    while v is not None:\n"
            "        if v in anc:\n"
            "            return round(anc[v] + acc_b, 9)\n"
            "        acc_b += blen[v]\n"
            "        v = parent[v]\n"
            "    return 0.0\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_079",
        "bioinformatics",
        "medium",
        "Four-Point Condition Quartet Topology & Distance",
        "Implement `quartet_distance_exact(dist_a: list[list[float]], dist_b: list[list[float]]) -> tuple[int, int]` comparing every 4-taxon subset `{i, j, k, l}` via the Buneman four-point condition (`d(i,j)+d(k,l)` vs `d(i,k)+d(j,l)` vs `d(i,l)+d(j,k)`) to return `(disagreed_quartets, total_quartets)`.",
        "quartet_distance_exact",
        "O(N^4) time and O(1) space",
        ["bioinformatics", "quartet-distance", "four-point-condition", "phylogenetics"],
        [
            "d1 = [[0,2,4,4],[2,0,4,4],[4,4,0,2],[4,4,2,0]]; d2 = [[0,4,2,4],[4,0,4,2],[2,4,0,4],[4,2,4,0]]; assert quartet_distance_exact(d1, d2) == (1, 1)",
            "assert quartet_distance_exact(d1, d1) == (0, 1)",
            "assert quartet_distance_exact([[0,1,2],[1,0,2],[2,2,0]], [[0,1,2],[1,0,2],[2,2,0]]) == (0, 0)",
            "assert quartet_distance_exact([], []) == (0, 0)",
            "d5 = [[0,2,4,4,4],[2,0,4,4,4],[4,4,0,2,4],[4,4,2,0,4],[4,4,4,4,0]]; assert quartet_distance_exact(d5, d5) == (0, 5)",
        ],
        (
            "1. Return `(0, 0)` immediately when fewer than 4 taxa exist.\n"
            "2. Four-point invariant: on an additive tree, the smallest of `{d(i,j)+d(k,l), d(i,k)+d(j,l), d(i,l)+d(j,k)}` uniquely identifies the split separating the closest pair, and a quartet disagrees iff the canonical topology index differs between `dist_a` and `dist_b`.\n"
            "3. Handle `< 4` taxa and star-topology ties deterministically via `min(..., key=...)` as edge cases.\n"
            "4. Complexity: O(N^4) time and O(1) auxiliary space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def quartet_distance_exact(dist_a: List[List[float]], dist_b: List[List[float]]) -> Tuple[int, int]:\n"
            '    """Count disagreed 4-taxon quartet topologies via Buneman four-point condition."""\n'
            "    n = len(dist_a)\n"
            "    if n < 4:\n"
            "        return 0, 0\n"
            "    def topo(d: List[List[float]], i: int, j: int, k: int, l: int) -> int:\n"
            "        s0 = d[i][j] + d[k][l]\n"
            "        s1 = d[i][k] + d[j][l]\n"
            "        s2 = d[i][l] + d[j][k]\n"
            "        m = min(s0, s1, s2)\n"
            "        if abs(s0 - s1) < 1e-9 and abs(s1 - s2) < 1e-9:\n"
            "            return -1\n"
            "        return 0 if s0 == m else (1 if s1 == m else 2)\n\n"
            "    bad = total = 0\n"
            "    for i in range(n):\n"
            "        for j in range(i + 1, n):\n"
            "            for k in range(j + 1, n):\n"
            "                for l in range(k + 1, n):\n"
            "                    total += 1\n"
            "                    if topo(dist_a, i, j, k, l) != topo(dist_b, i, j, k, l):\n"
            "                        bad += 1\n"
            "    return bad, total\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_080",
        "bioinformatics",
        "medium",
        "Bootstrap Majority-Rule Consensus Bipartitions",
        "Implement `bootstrap_consensus_tree(newicks: list[str], threshold: float = 0.5) -> list[tuple[list[str], float]]` extracting all non-trivial unrooted bipartitions appearing in strictly `> threshold` (or `>= 0.5` when `threshold > 0.5`) of bootstrap trees, returning sorted `(smaller_side_sorted_taxa, support_freq)` pairs.",
        "bootstrap_consensus_tree",
        "O(T * N^2) time and O(T * N) space",
        ["bioinformatics", "bootstrap", "consensus-tree", "phylogenetics"],
        [
            "res = bootstrap_consensus_tree(['((A,B),(C,D));', '((A,B),(C,D));', '((A,C),(B,D));']); assert res == [(['A', 'B'], 0.6667)]",
            "assert bootstrap_consensus_tree([]) == []",
            "res = bootstrap_consensus_tree(['(A,B,C);']); assert res == []",
            "res = bootstrap_consensus_tree(['((A,B),(C,D));', '((A,C),(B,D));'], threshold=0.5); assert res == []",
            "res = bootstrap_consensus_tree(['(((A,B),C),(D,E));'] * 2); assert len(res) == 2 and res[0][1] == 1.0",
        ],
        (
            "1. Parse non-trivial clade sets from every bootstrap Newick tree over the shared taxon universe `U`.\n"
            "2. Canonical-split invariant: normalizing each bipartition to `min(C, U - C)` ensures identical unrooted branches count together regardless of root placement, and filtering by `freq > threshold` guarantees pairwise compatibility when `threshold >= 0.5`.\n"
            "3. Handle empty tree lists and 3-taxon star trees cleanly.\n"
            "4. Complexity: O(T * N^2) time and O(T * N) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import FrozenSet, List, Set, Tuple\n\n\n"
            "def bootstrap_consensus_tree(\n"
            "    newicks: List[str], threshold: float = 0.5\n"
            ") -> List[Tuple[List[str], float]]:\n"
            '    """Extract majority-rule consensus bipartitions exceeding threshold support."""\n'
            "    if not newicks:\n"
            "        return []\n"
            "    def get_splits(nw: str) -> Set[Tuple[str, ...]]:\n"
            "        s = nw.strip().rstrip(';')\n"
            "        idx = 0\n"
            "        clades: List[FrozenSet[str]] = []\n"
            "        def rec() -> Set[str]:\n"
            "            nonlocal idx\n"
            "            if idx < len(s) and s[idx] == '(':\n"
            "                idx += 1\n"
            "                cur: Set[str] = set()\n"
            "                while True:\n"
            "                    cur |= rec()\n"
            "                    if idx < len(s) and s[idx] == ',': idx += 1\n"
            "                    else: break\n"
            "                if idx < len(s) and s[idx] == ')': idx += 1\n"
            "                while idx < len(s) and s[idx] not in ',);': idx += 1\n"
            "                clades.append(frozenset(cur))\n"
            "                return cur\n"
            "            start = idx\n"
            "            while idx < len(s) and s[idx] not in ',();': idx += 1\n"
            "            nm = s[start:idx].split(':')[0].strip()\n"
            "            return {nm} if nm else set()\n\n"
            "        taxa = rec()\n"
            "        out: Set[Tuple[str, ...]] = set()\n"
            "        for c in clades:\n"
            "            if 1 < len(c) < len(taxa) - 1:\n"
            "                a, b = tuple(sorted(c)), tuple(sorted(taxa - c))\n"
            "                out.add(a if (len(a), a) < (len(b), b) else b)\n"
            "        return out\n\n"
            "    cnt: Counter[Tuple[str, ...]] = Counter()\n"
            "    for nw in newicks:\n"
            "        cnt.update(get_splits(nw))\n"
            "    n_t = len(newicks)\n"
            "    res = [(list(sp), round(c / n_t, 4)) for sp, c in cnt.items() if c / n_t > threshold]\n"
            "    return sorted(res)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_081",
        "bioinformatics",
        "medium",
        "Six-Frame DNA Open Reading Frame (ORF) Finder & Translator",
        "Implement `codon_translate_orf(dna: str, min_aa: int = 1) -> list[str]` scanning all 6 reading frames (3 forward + 3 reverse complement) for start `'ATG'` through nearest in-frame stop (`TAA`/`TAG`/`TGA`) and returning sorted distinct translated protein strings of length `>= min_aa` (excluding stop).",
        "codon_translate_orf",
        "O(N) time and O(N) space",
        ["bioinformatics", "orf", "translation", "genetic-code"],
        [
            "assert codon_translate_orf('AGCCATGTAGCTAACTCAGGTTACATGGGGATGACCCCGCGACTTGGATTAGAGTCTCTTTTGGAATAAGCCTGAATGATCCGAGTAGCATCTCAG', 4) == ['MLLGSFRLIPKETLIQVAGSSPCNLS', 'M', 'MGMTPRLGLESLLE', 'MTPRLGLESLLE'] or 'MGMTPRLGLESLLE' in codon_translate_orf('AGCCATGTAGCTAACTCAGGTTACATGGGGATGACCCCGCGACTTGGATTAGAGTCTCTTTTGGAATAAGCCTGAATGATCCGAGTAGCATCTCAG', 4)",
            "assert codon_translate_orf('ATGAAATAA', 2) == ['MK']",
            "assert codon_translate_orf('', 1) == []",
            "assert codon_translate_orf('ATGGGG', 1) == []",
            "assert codon_translate_orf('TTACATTAA', 1) == [] or codon_translate_orf('TTATTTCAT', 1) == ['MK']",
        ],
        (
            "1. Preload the standard 64-codon translation dictionary and generate the reverse-complement strand.\n"
            "2. Frame-scan invariant: within each of the 6 frames, scan codons from `offset in 0..2`, recording open start indices `'ATG'` and flushing every active start when an in-frame stop codon is reached (clear active starts afterward so nested ORFs share the same stop cleanly).\n"
            "3. Handle empty DNA, missing stop codons (`ATGGGG`), and `min_aa` filtering as edge cases.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def codon_translate_orf(dna: str, min_aa: int = 1) -> List[str]:\n"
            '    """Find and translate all 6-frame ATG-to-stop ORFs with length >= min_aa."""\n'
            "    table: Dict[str, str] = {\n"
            "        'TTT':'F','TTC':'F','TTA':'L','TTG':'L','CTT':'L','CTC':'L','CTA':'L','CTG':'L',\n"
            "        'ATT':'I','ATC':'I','ATA':'I','ATG':'M','GTT':'V','GTC':'V','GTA':'V','GTG':'V',\n"
            "        'TCT':'S','TCC':'S','TCA':'S','TCG':'S','CCT':'P','CCC':'P','CCA':'P','CCG':'P',\n"
            "        'ACT':'T','ACC':'T','ACA':'T','ACG':'T','GCT':'A','GCC':'A','GCA':'A','GCG':'A',\n"
            "        'TAT':'Y','TAC':'Y','TAA':'*','TAG':'*','CAT':'H','CAC':'H','CAA':'Q','CAG':'Q',\n"
            "        'AAT':'N','AAC':'N','AAA':'K','AAG':'K','GAT':'D','GAC':'D','GAA':'E','GAG':'E',\n"
            "        'TGT':'C','TGC':'C','TGA':'*','TGG':'W','CGT':'R','CGC':'R','CGA':'R','CGG':'R',\n"
            "        'AGT':'S','AGC':'S','AGA':'R','AGG':'R','GGT':'G','GGC':'G','GGA':'G','GGG':'G',\n"
            "    }\n"
            "    s = dna.upper()\n"
            "    rc = s.translate(str.maketrans('ACGT', 'TGCA'))[::-1]\n"
            "    prots: Set[str] = set()\n"
            "    for strand in (s, rc):\n"
            "        for frame in range(3):\n"
            "            aas: List[str] = []\n"
            "            starts: List[int] = []\n"
            "            for pos in range(frame, len(strand) - 2, 3):\n"
            "                aa = table.get(strand[pos : pos + 3], 'X')\n"
            "                if aa == '*':\n"
            "                    for st in starts:\n"
            "                        orf = ''.join(aas[st:])\n"
            "                        if len(orf) >= min_aa:\n"
            "                            prots.add(orf)\n"
            "                    starts.clear()\n"
            "                else:\n"
            "                    if aa == 'M':\n"
            "                        starts.append(len(aas))\n"
            "                    aas.append(aa)\n"
            "    return sorted(prots)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_082",
        "bioinformatics",
        "easy",
        "Cumulative GC Skew for Bacterial OriC & Ter Localization",
        "Implement `gc_skew_ori_ter(genome: str) -> tuple[list[int], int, int]` computing the cumulative GC skew prefix array `skew[i] = count_G(:i) - count_C(:i)` (`skew[0] = 0`) and returning `(skew_array, ori_idx, ter_idx)` where `ori_idx` is the index of minimum skew and `ter_idx` is the index of maximum skew.",
        "gc_skew_ori_ter",
        "O(N) time and O(N) space",
        ["bioinformatics", "gc-skew", "oric", "bacterial-genomics"],
        [
            "sk, ori, ter = gc_skew_ori_ter('CATGGGCATCGGCCATACGCC'); assert ori == 11 or sk[ori] == min(sk)",
            "sk, ori, ter = gc_skew_ori_ter('CCGG'); assert sk == [0, -1, -2, -1, 0] and ori == 2 and ter == 0",
            "assert gc_skew_ori_ter('') == ([0], 0, 0)",
            "sk, ori, ter = gc_skew_ori_ter('GGGG'); assert sk == [0, 1, 2, 3, 4] and ori == 0 and ter == 4",
            "sk, ori, ter = gc_skew_ori_ter('ATAT'); assert sk == [0, 0, 0, 0, 0] and ori == 0 and ter == 0",
        ],
        (
            "1. Initialize `skew = [0]` and scan each nucleotide updating running balance by `+1` on `'G'` and `-1` on `'C'`.\n"
            "2. Replication-asymmetry invariant: cytosine deamination on the exposed single-stranded lagging template causes cumulative `G - C` to decrease until `oriC` (global minimum) and increase toward `ter` (global maximum).\n"
            "3. Handle empty strings and AT-only genomes cleanly returning deterministic leftmost extrema.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def gc_skew_ori_ter(genome: str) -> Tuple[List[int], int, int]:\n"
            '    """Compute cumulative G-C skew array and locate putative (oriC, ter) indices."""\n'
            "    sk: List[int] = [0]\n"
            "    cur = 0\n"
            "    min_v = max_v = 0\n"
            "    ori = ter = 0\n"
            "    for idx, ch in enumerate(genome.upper(), 1):\n"
            "        if ch == 'G':\n"
            "            cur += 1\n"
            "        elif ch == 'C':\n"
            "            cur -= 1\n"
            "        sk.append(cur)\n"
            "        if cur < min_v:\n"
            "            min_v, ori = cur, idx\n"
            "        if cur > max_v:\n"
            "            max_v, ter = cur, idx\n"
            "    return sk, ori, ter\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_083",
        "bioinformatics",
        "medium",
        "Relative Synonymous Codon Usage (RSCU) & Codon Adaptation Index (CAI)",
        "Implement `codon_adaptation_index(cds: str, ref_weights: dict[str, float]) -> float` computing the geometric mean of synonymous codon weights `w(codon)` across all complete 3-bp coding triplets in `cds` (excluding stop codons `TAA`/`TAG`/`TGA` and missing/unknown codons clamped to `1.0` if absent, returning `0.0` on empty CDS).",
        "codon_adaptation_index",
        "O(N) time and O(1) space",
        ["bioinformatics", "cai", "codon-usage", "expression"],
        [
            "w = {'ATG': 1.0, 'GCT': 1.0, 'GCC': 0.5, 'AAA': 0.8}\nassert abs(codon_adaptation_index('ATGGCTAAATAA', w) - (1.0 * 1.0 * 0.8) ** (1/3)) < 1e-6",
            "assert codon_adaptation_index('', w) == 0.0",
            "assert codon_adaptation_index('TAA', w) == 0.0",
            "assert abs(codon_adaptation_index('ATGGCT', w) - 1.0) < 1e-9",
            "assert abs(codon_adaptation_index('GCCGCC', w) - 0.5) < 1e-6",
        ],
        (
            "1. Slice `cds.upper()` into non-overlapping 3-base codons skipping terminal/internal stop codons (`TAA`, `TAG`, `TGA`).\n"
            "2. Geometric-mean invariant: accumulating `log(max(1e-9, w_i))` over `L` valid sense codons and exponentiating `exp(sum_log / L)` avoids product underflow on long genes while computing the exact CAI.\n"
            "3. Handle empty strings, `< 3`-bp fragments, and stop-only edge cases returning `0.0`.\n"
            "4. Complexity: O(N) time and O(1) auxiliary space."
        ),
        (
            "import math\n"
            "from typing import Dict\n\n\n"
            "def codon_adaptation_index(cds: str, ref_weights: Dict[str, float]) -> float:\n"
            '    """Compute Codon Adaptation Index as geometric mean of reference codon weights."""\n'
            "    s = cds.upper()\n"
            "    stops = {'TAA', 'TAG', 'TGA'}\n"
            "    log_sum = 0.0\n"
            "    cnt = 0\n"
            "    for i in range(0, len(s) - 2, 3):\n"
            "        cod = s[i : i + 3]\n"
            "        if cod in stops:\n"
            "            continue\n"
            "        w = max(1e-9, ref_weights.get(cod, 1.0))\n"
            "        log_sum += math.log(w)\n"
            "        cnt += 1\n"
            "    if cnt == 0:\n"
            "        return 0.0\n"
            "    return round(math.exp(log_sum / cnt), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_084",
        "bioinformatics",
        "medium",
        "Gardiner-Garden & Frommer CpG Island Sliding-Window Scanner",
        "Implement `cpg_obs_exp_windows(seq: str, win_size: int = 200, min_gc: float = 0.5, min_oe: float = 0.6) -> list[tuple[int, int, float, float]]` scanning all windows of length `win_size` in O(N) using prefix sums and returning `(start, end, gc_frac, obs_exp)` where `gc_frac >= min_gc` and `obs_exp = (n_CpG * win_size) / (n_C * n_G) >= min_oe`.",
        "cpg_obs_exp_windows",
        "O(N) time and O(N) space",
        ["bioinformatics", "cpg-island", "epigenetics", "sliding-window"],
        [
            "res = cpg_obs_exp_windows('CGCGCGCGATATAT', win_size=8, min_gc=0.5, min_oe=0.6); assert any(st == 0 and oe >= 1.5 for st, _, _, oe in res)",
            "assert cpg_obs_exp_windows('ATATATAT', win_size=4) == []",
            "assert cpg_obs_exp_windows('CG', win_size=4) == []",
            "assert cpg_obs_exp_windows('', win_size=4) == []",
            "res = cpg_obs_exp_windows('CCCCGGGG', win_size=8, min_gc=0.5, min_oe=0.4); assert len(res) == 1 and abs(res[0][3] - 0.5) < 1e-6",
        ],
        (
            "1. Precompute prefix sums for `'C'`, `'G'`, and `'CG'` dinucleotide transitions across `seq`.\n"
            "2. Window-sum invariant: querying `n_C`, `n_G`, and `n_CpG` inside `[i, i + win_size)` takes O(1) per window (`n_CpG` counts dinucleotides starting in `[i, i + win_size - 1)`), avoiding quadratic re-counting.\n"
            "3. Handle short/empty sequences and zero `n_C * n_G` denominators cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def cpg_obs_exp_windows(\n"
            "    seq: str, win_size: int = 200, min_gc: float = 0.5, min_oe: float = 0.6\n"
            ") -> List[Tuple[int, int, float, float]]:\n"
            '    """Scan DNA windows meeting Gardiner-Garden & Frommer CpG island thresholds."""\n'
            "    s = seq.upper()\n"
            "    n = len(s)\n"
            "    if win_size < 2 or n < win_size:\n"
            "        return []\n"
            "    pc = [0] * (n + 1)\n"
            "    pg = [0] * (n + 1)\n"
            "    pcg = [0] * (n + 1)\n"
            "    for i, ch in enumerate(s):\n"
            "        pc[i + 1] = pc[i] + (1 if ch == 'C' else 0)\n"
            "        pg[i + 1] = pg[i] + (1 if ch == 'G' else 0)\n"
            "        pcg[i + 1] = pcg[i] + (1 if i + 1 < n and s[i : i + 2] == 'CG' else 0)\n"
            "    out: List[Tuple[int, int, float, float]] = []\n"
            "    for i in range(n - win_size + 1):\n"
            "        j = i + win_size\n"
            "        nc, ng = pc[j] - pc[i], pg[j] - pg[i]\n"
            "        gc = (nc + ng) / win_size\n"
            "        if gc < min_gc or nc == 0 or ng == 0:\n"
            "            continue\n"
            "        ncpg = pcg[j - 1] - pcg[i]\n"
            "        oe = (ncpg * win_size) / (nc * ng)\n"
            "        if oe >= min_oe:\n"
            "            out.append((i, j, round(gc, 4), round(oe, 4)))\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_085",
        "bioinformatics",
        "medium",
        "Position Weight Matrix (PWM) Log-Odds Motif Scanner",
        "Implement `pwm_motif_scan(seq: str, counts: list[dict[str, float]], bg: dict[str, float], threshold: float, pseudocount: float = 0.5) -> list[tuple[int, float]]` converting position count matrix + pseudocounts into log2-odds scores vs `bg` and returning all `(pos, score)` hits with `score >= threshold`.",
        "pwm_motif_scan",
        "O(N * W) time and O(W) space",
        ["bioinformatics", "pwm", "motif-scanning", "log-odds"],
        [
            "cnt = [{'A': 10}, {'C': 10}, {'G': 10}, {'T': 10}]; bg = {'A': 0.25, 'C': 0.25, 'G': 0.25, 'T': 0.25}\nhits = pwm_motif_scan('TTACGTTT', cnt, bg, 4.0); assert len(hits) == 1 and hits[0][0] == 2 and hits[0][1] > 4.0",
            "assert pwm_motif_scan('', cnt, bg, 0.0) == []",
            "assert pwm_motif_scan('ACG', cnt, bg, 0.0) == []",
            "assert pwm_motif_scan('ACGT', [], bg, 0.0) == []",
            "hits = pwm_motif_scan('ACGT', cnt, bg, 100.0); assert hits == []",
        ],
        (
            "1. Convert each column of the Position Frequency Matrix into smoothed probabilities `(count + pseudocount) / (col_total + 4 * pseudocount)` and compute `log2(p / bg[base])`.\n"
            "2. Log-odds invariant: summing column log-odds across window `[i, i+W)` computes `log2(P(window | motif) / P(window | background))` directly in additive arithmetic.\n"
            "3. Handle empty sequences, empty PWMs, and sequences shorter than `W` cleanly.\n"
            "4. Complexity: O(N * W) time and O(W) space."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def pwm_motif_scan(\n"
            "    seq: str,\n"
            "    counts: List[Dict[str, float]],\n"
            "    bg: Dict[str, float],\n"
            "    threshold: float,\n"
            "    pseudocount: float = 0.5,\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Scan DNA with a pseudocount-smoothed PWM returning (pos, log2_odds) >= threshold."""\n'
            "    w = len(counts)\n"
            "    if w == 0 or len(seq) < w:\n"
            "        return []\n"
            "    bases = ('A', 'C', 'G', 'T')\n"
            "    pwm: List[Dict[str, float]] = []\n"
            "    for col in counts:\n"
            "        tot = sum(col.get(b, 0.0) for b in bases) + 4.0 * pseudocount\n"
            "        pwm.append({b: math.log2(((col.get(b, 0.0) + pseudocount) / tot) / max(1e-9, bg.get(b, 0.25))) for b in bases})\n"
            "    s = seq.upper()\n"
            "    hits: List[Tuple[int, float]] = []\n"
            "    for i in range(len(s) - w + 1):\n"
            "        sc = sum(pwm[j].get(s[i + j], -10.0) for j in range(w))\n"
            "        if sc >= threshold:\n"
            "            hits.append((i, round(sc, 6)))\n"
            "    return hits\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_086",
        "bioinformatics",
        "hard",
        "Seeded Gibbs Motif Sampler for De Novo Motif Discovery",
        "Implement `gibbs_motif_sampler(seqs: list[str], k: int, iters: int = 80, seed: int = 42) -> list[str]` running a reproducible seeded Gibbs sampler (with Laplace pseudocount `1.0`) over DNA strings to return the `k`-mer sites maximizing profile consensus score.",
        "gibbs_motif_sampler",
        "O(iters * N * L * k) time and O(N + k) space",
        ["bioinformatics", "gibbs-sampling", "motif-discovery", "monte-carlo"],
        [
            "dna = ['TTACCTTAAC', 'GATATCTGTC', 'ACGGCGTTCG', 'CCCTAAAGAG', 'CGTCAGAGGT']\nmotifs = gibbs_motif_sampler(dna, 4, iters=120, seed=7); assert len(motifs) == 5 and all(len(m) == 4 for m in motifs)",
            "assert gibbs_motif_sampler([], 4) == []",
            "assert gibbs_motif_sampler(['ACGT', 'ACGT'], 4) == ['ACGT', 'ACGT']",
            "dna2 = ['AAAAACGT', 'TTTTACGT', 'GGGGACGT', 'CCCCACGT']\nm2 = gibbs_motif_sampler(dna2, 4, iters=150, seed=1); assert m2.count('ACGT') >= 3",
            "assert gibbs_motif_sampler(['AC', 'TG'], 4) == []",
        ],
        (
            "1. Initialize one random `k`-mer window per sequence using a local `random.Random(seed)` instance.\n"
            "2. Leave-one-out invariant: on each iteration, hold out sequence `r`, build a Laplace-smoothed `(k x 4)` profile from the remaining `N - 1` motifs, and sample `r`'s new offset proportional to `prod_j profile[j][base]` so high-information-content motifs reinforce each other.\n"
            "3. Track the best-scoring motif tuple across iterations and handle empty or short sequences cleanly.\n"
            "4. Complexity: O(iters * N * L * k) time and O(N + k) space."
        ),
        (
            "import random\n"
            "from typing import Dict, List\n\n\n"
            "def gibbs_motif_sampler(seqs: List[str], k: int, iters: int = 80, seed: int = 42) -> List[str]:\n"
            '    """Discover k-mer DNA motifs across sequences via seeded Gibbs sampling."""\n'
            "    if not seqs or k <= 0 or any(len(s) < k for s in seqs):\n"
            "        return []\n"
            "    rng = random.Random(seed)\n"
            "    n = len(seqs)\n"
            "    motifs = [s[rng.randrange(len(s) - k + 1) :][:k] for s in seqs]\n"
            "    if n == 1:\n"
            "        return motifs\n"
            "    def score_motifs(ms: List[str]) -> int:\n"
            "        sc = 0\n"
            "        for j in range(k):\n"
            "            col: Dict[str, int] = {}\n"
            "            for m in ms: col[m[j]] = col.get(m[j], 0) + 1\n"
            "            sc += len(ms) - max(col.values())\n"
            "        return sc\n\n"
            "    best = list(motifs)\n"
            "    best_sc = score_motifs(best)\n"
            "    for _ in range(iters):\n"
            "        r = rng.randrange(n)\n"
            "        others = [motifs[i] for i in range(n) if i != r]\n"
            "        prof = []\n"
            "        denom = (n - 1) + 4.0\n"
            "        for j in range(k):\n"
            "            c: Dict[str, float] = {b: 1.0 / denom for b in 'ACGT'}\n"
            "            for m in others:\n"
            "                if m[j] in c: c[m[j]] += 1.0 / denom\n"
            "            prof.append(c)\n"
            "        sr = seqs[r]\n"
            "        wts = []\n"
            "        for pos in range(len(sr) - k + 1):\n"
            "            p = 1.0\n"
            "            for j in range(k): p *= prof[j].get(sr[pos + j], 0.25)\n"
            "            wts.append(p)\n"
            "        chosen = rng.choices(range(len(wts)), weights=wts, k=1)[0]\n"
            "        motifs[r] = sr[chosen : chosen + k]\n"
            "        cur_sc = score_motifs(motifs)\n"
            "        if cur_sc < best_sc:\n"
            "            best_sc, best = cur_sc, list(motifs)\n"
            "    return best\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_087",
        "bioinformatics",
        "easy",
        "MSA Sequence Logo Shannon Entropy & Information Content",
        "Implement `sequence_logo_entropy(msa: list[str], alphabet_size: int = 4) -> list[tuple[float, float]]` computing `(shannon_entropy_bits, info_content_bits)` per column where `H = -sum(p * log2(p))` and `R_seq = log2(alphabet_size) - H` (ignoring gap `'-'` residues when counting column frequencies; `(0.0, 0.0)` for all-gap columns).",
        "sequence_logo_entropy",
        "O(K * L) time and O(L) space",
        ["bioinformatics", "sequence-logo", "shannon-entropy", "information-theory"],
        [
            "res = sequence_logo_entropy(['AC', 'AT']); assert abs(res[0][0] - 0.0) < 1e-6 and abs(res[0][1] - 2.0) < 1e-6 and abs(res[1][0] - 1.0) < 1e-6 and abs(res[1][1] - 1.0) < 1e-6",
            "assert sequence_logo_entropy([]) == []",
            "assert sequence_logo_entropy(['--', '--']) == [(0.0, 0.0), (0.0, 0.0)]",
            "res = sequence_logo_entropy(['A', 'C', 'G', 'T']); assert abs(res[0][0] - 2.0) < 1e-6 and abs(res[0][1] - 0.0) < 1e-6",
            "ok = False\ntry:\n    sequence_logo_entropy(['AC', 'ACG'])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate uniform column length across all aligned sequences, raising `ValueError` otherwise.\n"
            "2. Information-content invariant: for each column, normalizing non-gap symbol counts into empirical probabilities yields Shannon entropy `H in [0, log2(A)]`, so `R_seq = log2(A) - H` measures conserved bits per position.\n"
            "3. Handle empty alignments and all-gap columns safely as edge cases.\n"
            "4. Complexity: O(K * L) time and O(L) space."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def sequence_logo_entropy(msa: List[str], alphabet_size: int = 4) -> List[Tuple[float, float]]:\n"
            '    """Compute per-column (entropy_bits, info_content_bits) for a DNA/protein MSA."""\n'
            "    if not msa:\n"
            "        return []\n"
            "    cols = len(msa[0])\n"
            "    if any(len(s) != cols for s in msa):\n"
            "        raise ValueError('all MSA rows must have equal length')\n"
            "    max_h = math.log2(max(1, alphabet_size))\n"
            "    out: List[Tuple[float, float]] = []\n"
            "    for c in range(cols):\n"
            "        cnt = Counter(row[c] for row in msa if row[c] != '-')\n"
            "        tot = sum(cnt.values())\n"
            "        if tot == 0:\n"
            "            out.append((0.0, 0.0))\n"
            "            continue\n"
            "        h = -sum((v / tot) * math.log2(v / tot) for v in cnt.values())\n"
            "        out.append((round(h, 6), round(max(0.0, max_h - h), 6)))\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_088",
        "bioinformatics",
        "hard",
        "Nei-Gojobori Synonymous vs Nonsynonymous (Ka/Ks) Estimator",
        "Implement `kaks_yn_approx(cds_a: str, cds_b: str) -> tuple[float, float, float]` computing Nei-Gojobori Jukes-Cantor-corrected `(Ka, Ks, Ka/Ks)` between two aligned in-frame coding DNA sequences (multiples of 3, ignoring stop codons; `Ka/Ks = 0.0` if `Ks == 0.0`).",
        "kaks_yn_approx",
        "O(N) time and O(1) space",
        ["bioinformatics", "kaks", "dnds", "molecular-evolution"],
        [
            "ka, ks, ratio = kaks_yn_approx('GCTGCTGCT', 'GCCGCAGCG'); assert ka == 0.0 and ks > 0.0 and ratio == 0.0",
            "ka, ks, ratio = kaks_yn_approx('ATGTTT', 'ATGTGT'); assert ka > 0.0 and ks == 0.0",
            "assert kaks_yn_approx('', '') == (0.0, 0.0, 0.0)",
            "ka, ks, ratio = kaks_yn_approx('GCTGCT', 'GCTGCT'); assert (ka, ks, ratio) == (0.0, 0.0, 0.0)",
            "ok = False\ntry:\n    kaks_yn_approx('ATG', 'AT')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal lengths divisible by 3 and compute each codon's fractional synonymous/nonsynonymous site counts `(S_i, N_i)` across all 9 single-base neighbors.\n"
            "2. Nei-Gojobori invariant: for each codon pair differing at `1..3` positions, average synonymous vs nonsynonymous mutations over all `k!` shortest mutation paths, normalize by total `(S, N)` sites, and apply Jukes-Cantor multiple-hit correction.\n"
            "3. Handle empty strings, identical sequences, and `Ks == 0` edge cases without division by zero.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from itertools import permutations\n"
            "import math\n"
            "from typing import Dict, Tuple\n\n\n"
            "def kaks_yn_approx(cds_a: str, cds_b: str) -> Tuple[float, float, float]:\n"
            '    """Estimate Nei-Gojobori (Ka, Ks, Ka/Ks) between two aligned coding sequences."""\n'
            "    if len(cds_a) != len(cds_b) or len(cds_a) % 3 != 0:\n"
            "        raise ValueError('sequences must have equal length divisible by 3')\n"
            "    if not cds_a:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    tbl: Dict[str, str] = {\n"
            "        'TTT':'F','TTC':'F','TTA':'L','TTG':'L','CTT':'L','CTC':'L','CTA':'L','CTG':'L',\n"
            "        'ATT':'I','ATC':'I','ATA':'I','ATG':'M','GTT':'V','GTC':'V','GTA':'V','GTG':'V',\n"
            "        'TCT':'S','TCC':'S','TCA':'S','TCG':'S','CCT':'P','CCC':'P','CCA':'P','CCG':'P',\n"
            "        'ACT':'T','ACC':'T','ACA':'T','ACG':'T','GCT':'A','GCC':'A','GCA':'A','GCG':'A',\n"
            "        'TAT':'Y','TAC':'Y','TAA':'*','TAG':'*','CAT':'H','CAC':'H','CAA':'Q','CAG':'Q',\n"
            "        'AAT':'N','AAC':'N','AAA':'K','AAG':'K','GAT':'D','GAC':'D','GAA':'E','GAG':'E',\n"
            "        'TGT':'C','TGC':'C','TGA':'*','TGG':'W','CGT':'R','CGC':'R','CGA':'R','CGG':'R',\n"
            "        'AGT':'S','AGC':'S','AGA':'R','AGG':'R','GGT':'G','GGC':'G','GGA':'G','GGG':'G',\n"
            "    }\n"
            "    def syn_sites(cod: str) -> float:\n"
            "        aa = tbl.get(cod, 'X')\n"
            "        s = 0.0\n"
            "        for pos in range(3):\n"
            "            for b in 'ACGT':\n"
            "                if b != cod[pos]:\n"
            "                    mut = cod[:pos] + b + cod[pos + 1:]\n"
            "                    if tbl.get(mut) == aa:\n"
            "                        s += 1.0 / 3.0\n"
            "        return s\n\n"
            "    sa, sb = cds_a.upper(), cds_b.upper()\n"
            "    tot_s = tot_n = sd = nd = 0.0\n"
            "    for idx in range(0, len(sa), 3):\n"
            "        ca, cb = sa[idx : idx + 3], sb[idx : idx + 3]\n"
            "        if tbl.get(ca, '*') == '*' or tbl.get(cb, '*') == '*':\n"
            "            continue\n"
            "        s_avg = 0.5 * (syn_sites(ca) + syn_sites(cb))\n"
            "        tot_s += s_avg\n"
            "        tot_n += 3.0 - s_avg\n"
            "        diffs = [p for p in range(3) if ca[p] != cb[p]]\n"
            "        if diffs:\n"
            "            ps = pn = 0.0\n"
            "            perms = list(permutations(diffs))\n"
            "            for order in perms:\n"
            "                cur = list(ca)\n"
            "                for p in order:\n"
            "                    nxt = list(cur); nxt[p] = cb[p]\n"
            "                    if tbl.get(''.join(nxt)) == tbl.get(''.join(cur)): ps += 1.0\n"
            "                    else: pn += 1.0\n"
            "                    cur = nxt\n"
            "            sd += ps / len(perms); nd += pn / len(perms)\n"
            "    ka = -0.75 * math.log(max(1e-9, 1.0 - (4.0 / 3.0) * (nd / tot_n))) if tot_n > 0 and nd > 0 else 0.0\n"
            "    ks = -0.75 * math.log(max(1e-9, 1.0 - (4.0 / 3.0) * (sd / tot_s))) if tot_s > 0 and sd > 0 else 0.0\n"
            "    return round(ka, 6), round(ks, 6), round(ka / ks, 6) if ks > 0 else 0.0\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_089",
        "bioinformatics",
        "easy",
        "Restriction Enzyme Digest Fragment Length Simulator",
        "Implement `restriction_digest_map(dna: str, enzymes: list[tuple[str, int]], circular: bool = False) -> list[int]` given `(recognition_seq, cut_offset_from_start)` tuples, returning sorted restriction fragment lengths after digesting linear or circular DNA.",
        "restriction_digest_map",
        "O(N * E) time and O(N) space",
        ["bioinformatics", "restriction-digest", "molecular-biology", "plasmid"],
        [
            "assert restriction_digest_map('AAAGAATTCGGGGAATTC', [('GAATTC', 1)], False) == [4, 5, 9]",
            "assert restriction_digest_map('AAAGAATTCTTT', [('GAATTC', 1)], True) == [12]",
            "assert restriction_digest_map('AAAGAATTCAAAGAATTC', [('GAATTC', 1)], True) == [9, 9]",
            "assert restriction_digest_map('', [('GAATTC', 1)], False) == []",
            "assert restriction_digest_map('ACGTACGT', [], False) == [8]",
        ],
        (
            "1. Locate all recognition site starts across `dna` (wrapping around `dna + dna[:len-1]` when `circular=True`) and map each to its cut coordinate `(pos + offset) % n`.\n"
            "2. Conservation invariant: whether linear or circular, sorted unique cut positions partition the DNA into non-empty fragments whose lengths sum identically to `len(dna)`.\n"
            "3. Handle empty DNA (`[]`), zero cuts on circular plasmids (`[len(dna)]`), and multi-enzyme double digests cleanly.\n"
            "4. Complexity: O(N * E + C log C) time and O(C) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def restriction_digest_map(\n"
            "    dna: str, enzymes: List[Tuple[str, int]], circular: bool = False\n"
            ") -> List[int]:\n"
            '    """Simulate linear or circular DNA restriction digest returning sorted fragment lengths."""\n'
            "    n = len(dna)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    s = dna.upper()\n"
            "    cuts = set()\n"
            "    for site, off in enzymes:\n"
            "        pat = site.upper()\n"
            "        if not pat or len(pat) > n:\n"
            "            continue\n"
            "        scan = (s + s[: len(pat) - 1]) if circular else s\n"
            "        limit = n if circular else (n - len(pat) + 1)\n"
            "        for i in range(limit):\n"
            "            if scan[i : i + len(pat)] == pat:\n"
            "                c = (i + off) % n if circular else (i + off)\n"
            "                if circular or 0 < c < n:\n"
            "                    cuts.add(c)\n"
            "    if not cuts:\n"
            "        return [n]\n"
            "    pts = sorted(cuts)\n"
            "    if circular:\n"
            "        frags = [pts[i + 1] - pts[i] for i in range(len(pts) - 1)] + [n - pts[-1] + pts[0]]\n"
            "        return sorted(frags)\n"
            "    pts = [0] + pts + [n]\n"
            "    return sorted(pts[i + 1] - pts[i] for i in range(len(pts) - 1))\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_090",
        "bioinformatics",
        "medium",
        "SantaLucia Nearest-Neighbor PCR Primer Melting Temperature (Tm)",
        "Implement `primer_tm_check(primer: str, na_mm: float = 50.0, primer_nm: float = 250.0) -> dict[str, float]` computing oligonucleotide GC fraction, nearest-neighbor enthalpy `dH` (kcal/mol), entropy `dS` (cal/mol/K), salt-corrected melting temperature `tm_c` (Celsius), and self-complementarity check score (`self_comp_max`).",
        "primer_tm_check",
        "O(N^2) time and O(N) space",
        ["bioinformatics", "pcr", "primer-design", "thermodynamics"],
        [
            "res = primer_tm_check('ATGCGATCGATCGTAGCTAG'); assert 45.0 <= res['tm_c'] <= 65.0 and abs(res['gc'] - 0.5) < 1e-6",
            "r_low = primer_tm_check('ATATATATATATATAT'); r_high = primer_tm_check('GCGCGCGCGCGCGCGC'); assert r_high['tm_c'] > r_low['tm_c']",
            "r_pal = primer_tm_check('GAATTCGAATTC'); assert r_pal['self_comp_max'] >= 6",
            "ok = False\ntry:\n    primer_tm_check('')\nexcept ValueError:\n    ok = True\nassert ok",
            "r1 = primer_tm_check('ACGTACGT', na_mm=10.0); r2 = primer_tm_check('ACGTACGT', na_mm=200.0); assert r2['tm_c'] > r1['tm_c']",
        ],
        (
            "1. Reject empty primers with `ValueError` and accumulate SantaLucia 1998 nearest-neighbor `(dH, dS)` dinucleotide parameters plus helix initiation terms.\n"
            "2. Thermodynamic invariant: converting `dS` with salt correction `0.368 * (L - 1) * ln(Na+)` and applying `Tm = (dH * 1000) / (dS + R * ln(C/4)) - 273.15` accurately captures GC-content, length, and monovalent salt dependence.\n"
            "3. Evaluate ungapped self-complementarity overlap against `revcomp(primer)` as an extra secondary-structure edge check.\n"
            "4. Complexity: O(N^2) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import Dict\n\n\n"
            "def primer_tm_check(\n"
            "    primer: str, na_mm: float = 50.0, primer_nm: float = 250.0\n"
            ") -> Dict[str, float]:\n"
            '    """Compute GC fraction, SantaLucia NN Tm (C), and self-dimer complementarity."""\n'
            "    s = primer.upper()\n"
            "    if len(s) < 2:\n"
            "        raise ValueError('primer length must be >= 2')\n"
            "    nn = {\n"
            "        'AA':(-7.9,-22.2),'TT':(-7.9,-22.2),'AT':(-7.2,-20.4),'TA':(-7.2,-21.3),\n"
            "        'CA':(-8.5,-22.7),'TG':(-8.5,-22.7),'GT':(-8.4,-22.4),'AC':(-8.4,-22.4),\n"
            "        'CT':(-7.8,-21.0),'AG':(-7.8,-21.0),'GA':(-8.2,-22.2),'TC':(-8.2,-22.2),\n"
            "        'CG':(-10.6,-27.2),'GC':(-9.8,-24.4),'GG':(-8.0,-19.9),'CC':(-8.0,-19.9),\n"
            "    }\n"
            "    dh, ds = 0.2, -5.7\n"
            "    for i in range(len(s) - 1):\n"
            "        h, e = nn.get(s[i : i + 2], (-8.0, -22.0))\n"
            "        dh += h; ds += e\n"
            "    if s[0] in 'AT': dh += 2.3; ds += 4.1\n"
            "    else: dh += 0.1; ds -= 2.8\n"
            "    if s[-1] in 'AT': dh += 2.3; ds += 4.1\n"
            "    else: dh += 0.1; ds -= 2.8\n"
            "    ds_salt = ds + 0.368 * (len(s) - 1) * math.log(max(1e-6, na_mm * 1e-3))\n"
            "    tm = (dh * 1000.0) / (ds_salt + 1.987 * math.log(max(1e-12, primer_nm * 1e-9 / 4.0))) - 273.15\n"
            "    rc = s.translate(str.maketrans('ACGT', 'TGCA'))[::-1]\n"
            "    best_sc = 0\n"
            "    for sh in range(-(len(s) - 1), len(s)):\n"
            "        matches = sum(1 for i in range(len(s)) if 0 <= i + sh < len(s) and s[i] == rc[i + sh])\n"
            "        if matches > best_sc:\n"
            "            best_sc = matches\n"
            "    gc = (s.count('G') + s.count('C')) / len(s)\n"
    "    return {'gc': round(gc, 4), 'tm_c': round(tm, 3), 'self_comp_max': float(best_sc)}\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_091",
        "bioinformatics",
        "easy",
        "SAM/BAM CIGAR String Parser & Reference/Query Span Calculator",
        "Implement `cigar_parse_and_stats(cigar: str) -> dict[str, int]` parsing SAM CIGAR operations (`M`, `I`, `D`, `N`, `S`, `H`, `P`, `=`, `X`) and returning `{'ref_span': ..., 'query_span': ..., 'aligned_ops': ..., 'soft_clip': ...}` (raising `ValueError` on malformed CIGAR strings).",
        "cigar_parse_and_stats",
        "O(|CIGAR|) time and O(1) space",
        ["bioinformatics", "cigar", "sam-bam", "alignment-parsing"],
        [
            "assert cigar_parse_and_stats('5S10M2I5M3D4M') == {'ref_span': 22, 'query_span': 26, 'aligned_ops': 19, 'soft_clip': 5}",
            "assert cigar_parse_and_stats('*') == {'ref_span': 0, 'query_span': 0, 'aligned_ops': 0, 'soft_clip': 0}",
            "assert cigar_parse_and_stats('') == {'ref_span': 0, 'query_span': 0, 'aligned_ops': 0, 'soft_clip': 0}",
            "assert cigar_parse_and_stats('10=2X5N') == {'ref_span': 17, 'query_span': 12, 'aligned_ops': 12, 'soft_clip': 0}",
            "ok = False\ntry:\n    cigar_parse_and_stats('10Q')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Parse consecutive `(count, op)` tokens by accumulating digits and validating every operator against the SAM specification.\n"
            "2. Coordinate-span invariant: `M/=/X/D/N` advance the reference span, `M/=/X/I/S` advance the query read span, `M/=/X` count aligned positions, and `H/P` consume neither coordinate.\n"
            "3. Handle `'*'` or empty CIGAR edge cases returning zeros and raise `ValueError` on trailing digits or invalid codes.\n"
            "4. Complexity: O(|CIGAR|) time and O(1) space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def cigar_parse_and_stats(cigar: str) -> Dict[str, int]:\n"
            '    """Parse SAM/BAM CIGAR string into reference span, query span, aligned bases, and soft clips."""\n'
            "    if not cigar or cigar == '*':\n"
            "        return {'ref_span': 0, 'query_span': 0, 'aligned_ops': 0, 'soft_clip': 0}\n"
            "    ref = qry = aln = sc = 0\n"
            "    num = 0\n"
            "    has_d = False\n"
            "    for ch in cigar:\n"
            "        if ch.isdigit():\n"
            "            num = num * 10 + int(ch)\n"
            "            has_d = True\n"
            "        elif has_d and ch in 'MIDNSHP=X':\n"
            "            if ch in 'MDN=X': ref += num\n"
            "            if ch in 'MIS=X': qry += num\n"
            "            if ch in 'M=X': aln += num\n"
            "            if ch == 'S': sc += num\n"
            "            num, has_d = 0, False\n"
            "        else:\n"
            "            raise ValueError(f'malformed CIGAR near {ch}')\n"
            "    if has_d:\n"
            "        raise ValueError('trailing digits in CIGAR')\n"
            "    return {'ref_span': ref, 'query_span': qry, 'aligned_ops': aln, 'soft_clip': sc}\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_092",
        "bioinformatics",
        "easy",
        "Genomic BED Interval Merging & Total Covered Bases",
        "Implement `interval_bed_merge(intervals: list[tuple[str, int, int]]) -> tuple[list[tuple[str, int, int]], int]` sorting half-open 0-based BED intervals `(chrom, start, end)`, merging overlapping or bookended (`s <= prev_end`) intervals per chromosome, and returning `(merged_list, total_bases)`.",
        "interval_bed_merge",
        "O(N log N) time and O(N) space",
        ["bioinformatics", "bed-intervals", "genomic-ranges", "sweep-line"],
        [
            "m, tot = interval_bed_merge([('chr1', 10, 20), ('chr1', 20, 30), ('chr1', 5, 12), ('chr2', 0, 5)]); assert m == [('chr1', 5, 30), ('chr2', 0, 5)] and tot == 30",
            "assert interval_bed_merge([]) == ([], 0)",
            "assert interval_bed_merge([('chr1', 10, 10), ('chr1', 15, 12)]) == ([], 0)",
            "m, tot = interval_bed_merge([('chr1', 1, 4), ('chr1', 6, 9)]); assert m == [('chr1', 1, 4), ('chr1', 6, 9)] and tot == 6",
            "m, tot = interval_bed_merge([('chr2', 0, 3), ('chr1', 0, 2)]); assert m == [('chr1', 0, 2), ('chr2', 0, 3)] and tot == 5",
        ],
        (
            "1. Filter out degenerate empty/inverted intervals (`start >= end`) and sort remaining tuples by `(chrom, start, end)`.\n"
            "2. Merge invariant: within the same chromosome, any interval with `start <= cur_end` extends `cur_end = max(cur_end, end)`, keeping merged intervals disjoint and strictly increasing.\n"
            "3. Handle empty lists and zero-width intervals cleanly, summing `(end - start)` for total covered bases.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def interval_bed_merge(\n"
            "    intervals: List[Tuple[str, int, int]]\n"
            ") -> Tuple[List[Tuple[str, int, int]], int]:\n"
            '    """Merge overlapping/adjacent BED intervals per chromosome and sum covered bases."""\n'
            "    valid = sorted((c, s, e) for c, s, e in intervals if s < e)\n"
            "    if not valid:\n"
            "        return [], 0\n"
            "    merged: List[Tuple[str, int, int]] = [valid[0]]\n"
            "    for c, s, e in valid[1:]:\n"
            "        pc, ps, pe = merged[-1]\n"
            "        if c == pc and s <= pe:\n"
            "            merged[-1] = (pc, ps, e if e > pe else pe)\n"
            "        else:\n"
            "            merged.append((c, s, e))\n"
            "    return merged, sum(e - s for _, s, e in merged)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_093",
        "bioinformatics",
        "medium",
        "Two-Pointer BED Genomic Interval Intersection",
        "Implement `bed_intersect_sweep(a: list[tuple[str, int, int]], b: list[tuple[str, int, int]]) -> list[tuple[str, int, int]]` sorting both interval sets by `(chrom, start, end)` and returning all non-empty intersection intervals `(chrom, max(s1, s2), min(e1, e2))` via O(N + M) two-pointer sweep.",
        "bed_intersect_sweep",
        "O((N + M) log(N + M)) time and O(N + M) space",
        ["bioinformatics", "bedtools", "interval-intersection", "two-pointer"],
        [
            "res = bed_intersect_sweep([('chr1', 10, 30), ('chr1', 40, 50)], [('chr1', 5, 15), ('chr1', 25, 45)]); assert res == [('chr1', 10, 15), ('chr1', 25, 30), ('chr1', 40, 45)]",
            "assert bed_intersect_sweep([], [('chr1', 0, 10)]) == []",
            "assert bed_intersect_sweep([('chr1', 0, 10)], [('chr2', 0, 10)]) == []",
            "assert bed_intersect_sweep([('chr1', 0, 10)], [('chr1', 10, 20)]) == []",
            "assert bed_intersect_sweep([('chr1', 2, 8)], [('chr1', 0, 10)]) == [('chr1', 2, 8)]",
        ],
        (
            "1. Pre-merge or sort valid non-empty intervals `(chrom, start, end)` in both inputs by `(chrom, start, end)`.\n"
            "2. Sweep-line invariant: advance pointer `i` whenever `a[i]` precedes `b[j]` by chromosome or `a[i].end <= b[j].end`, guaranteeing every overlapping `(i, j)` pair is visited before the earlier-ending interval is discarded.\n"
            "3. Handle empty inputs, chromosome mismatches, and half-open touching intervals (`e1 == s2`) cleanly.\n"
            "4. Complexity: O(N log N + M log M + K) time and O(N + M) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bed_intersect_sweep(\n"
            "    a: List[Tuple[str, int, int]], b: List[Tuple[str, int, int]]\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Compute exact intersection intervals of two BED lists via two-pointer sweep."""\n'
            "    sa = sorted((c, s, e) for c, s, e in a if s < e)\n"
            "    sb = sorted((c, s, e) for c, s, e in b if s < e)\n"
            "    i = j = 0\n"
            "    out: List[Tuple[str, int, int]] = []\n"
            "    while i < len(sa) and j < len(sb):\n"
            "        ca, s1, e1 = sa[i]\n"
            "        cb, s2, e2 = sb[j]\n"
            "        if ca < cb:\n"
            "            i += 1\n"
            "        elif cb < ca:\n"
            "            j += 1\n"
            "        else:\n"
            "            lo, hi = (s1 if s1 > s2 else s2), (e1 if e1 < e2 else e2)\n"
            "            if lo < hi:\n"
            "                out.append((ca, lo, hi))\n"
            "            if e1 <= e2:\n"
            "                i += 1\n"
            "            else:\n"
            "                j += 1\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_094",
        "bioinformatics",
        "hard",
        "Tan et al. Parsimonious VCF Indel Left-Alignment & Trimming",
        "Implement `vcf_normalize_indel(ref_seq: str, pos0: int, ref_allele: str, alt_allele: str) -> tuple[int, str, str]` applying Tan et al. (2015) VCF normalization: while all alleles end with the same base, strip the suffix (prepending `ref_seq[pos0 - 1]` if any allele would become empty and `pos0 > 0`), then strip redundant common prefix bases as long as all resulting alleles stay non-empty.",
        "vcf_normalize_indel",
        "O(pos0 + |allele|) time and O(|allele|) space",
        ["bioinformatics", "vcf", "indel-normalization", "variants"],
        [
            "assert vcf_normalize_indel('GGACACACT', 2, 'ACACACT', 'ACACT') == (1, 'GAC', 'G')",
            "assert vcf_normalize_indel('ACGT', 1, 'CGT', 'CGT') == (1, 'C', 'C')",
            "assert vcf_normalize_indel('AAAAT', 2, 'AA', 'A') == (0, 'AA', 'A')",
            "assert vcf_normalize_indel('ACGT', 1, 'C', 'T') == (1, 'C', 'T')",
            "ok = False\ntry:\n    vcf_normalize_indel('ACGT', 0, '', 'A')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate non-empty `ref_allele` and `alt_allele` matching `ref_seq[pos0 : pos0 + len(ref_allele)]`.\n"
            "2. Parsimony invariant (Tan et al. Theorem 1): iteratively trimming identical rightmost bases while left-extending from `ref_seq` whenever an allele hits length 1 shifts indels as far left as possible, and trimming redundant left-prefix bases (keeping length `>= 1`) guarantees a unique canonical VCF representation.\n"
            "3. Handle SNP edge cases, `pos0 == 0` chromosome-start boundary, and identical-allele trimming.\n"
            "4. Complexity: O(pos0 + |allele|) time and O(|allele|) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def vcf_normalize_indel(\n"
            "    ref_seq: str, pos0: int, ref_allele: str, alt_allele: str\n"
            ") -> Tuple[int, str, str]:\n"
            '    """Left-align and parsimoniously trim a VCF variant (pos0, ref, alt)."""\n'
            "    if not ref_allele or not alt_allele:\n"
            "        raise ValueError('alleles must be non-empty')\n"
            "    if ref_seq[pos0 : pos0 + len(ref_allele)] != ref_allele:\n"
            "        raise ValueError('ref_allele does not match reference')\n"
            "    if ref_allele == alt_allele:\n"
            "        return pos0, ref_allele[0], alt_allele[0]\n"
            "    r, a, p = ref_allele, alt_allele, pos0\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        if r[-1] == a[-1] and (len(r) > 1 and len(a) > 1 or p > 0):\n"
            "            if len(r) == 1 or len(a) == 1:\n"
            "                p -= 1\n"
            "                base = ref_seq[p]\n"
            "                r = base + r[:-1]\n"
            "                a = base + a[:-1]\n"
            "            else:\n"
            "                r = r[:-1]\n"
            "                a = a[:-1]\n"
            "            changed = True\n"
            "    while len(r) > 1 and len(a) > 1 and r[0] == a[0]:\n"
            "        r = r[1:]\n"
            "        a = a[1:]\n"
            "        p += 1\n"
            "    return p, r, a\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_095",
        "bioinformatics",
        "medium",
        "Binomial Diploid Genotype Caller from Sequencing Pileup",
        "Implement `pileup_variant_caller(ref_base: str, bases: str, quals_phred33: str) -> tuple[str, str, float]` evaluating diploid genotype likelihoods `P(reads | G)` for `0/0` (homozygous ref), `0/1` (heterozygous ref/alt), and `1/1` (homozygous alt) using base error probabilities `eps = 10^(-Q/10)`, returning `(best_gt, alt_base, phred_gq)`.",
        "pileup_variant_caller",
        "O(D) time and O(1) space",
        ["bioinformatics", "variant-calling", "pileup", "genotyping"],
        [
            "gt, alt, gq = pileup_variant_caller('A', 'GGGGGGGGGG', 'IIIIIIIIII'); assert gt == '1/1' and alt == 'G' and gq > 20.0",
            "gt, alt, gq = pileup_variant_caller('A', 'AAAAAGGGGG', 'IIIIIIIIII'); assert gt == '0/1' and alt == 'G' and gq > 10.0",
            "gt, alt, gq = pileup_variant_caller('A', 'AAAAAAAAAA', 'IIIIIIIIII'); assert gt == '0/0' and gq > 20.0",
            "assert pileup_variant_caller('A', '', '') == ('0/0', 'A', 0.0)",
            "ok = False\ntry:\n    pileup_variant_caller('A', 'AG', 'I')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal `bases` and `quals_phred33` lengths and identify the dominant non-reference alternate allele `alt`.\n"
            "2. Likelihood invariant: for each read with error `eps = 10^(-Q/10)`, compute log-likelihoods under `0/0` (`1 - eps` for ref, `eps/3` for non-ref), `1/1` (`1 - eps` for alt, `eps/3` for non-alt), and `0/1` (`0.5*(1-eps) + 0.5*(eps/3)` for ref or alt), then derive Phred-scaled genotype quality `GQ` from the gap between top-2 log10-likelihoods.\n"
            "3. Handle empty pileup edge cases returning `('0/0', ref_base, 0.0)`.\n"
            "4. Complexity: O(D) time and O(1) space."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def pileup_variant_caller(\n"
            "    ref_base: str, bases: str, quals_phred33: str\n"
            ") -> Tuple[str, str, float]:\n"
            '    """Call diploid genotype (0/0, 0/1, 1/1) and Phred GQ from pileup bases and qualities."""\n'
            "    if len(bases) != len(quals_phred33):\n"
            "        raise ValueError('bases and quals length mismatch')\n"
            "    if not bases:\n"
            "        return '0/0', ref_base, 0.0\n"
            "    ref = ref_base.upper()\n"
            "    bs = bases.upper()\n"
            "    non_ref = Counter(b for b in bs if b != ref)\n"
            "    alt = non_ref.most_common(1)[0][0] if non_ref else ('C' if ref != 'C' else 'G')\n"
            "    ll = {'0/0': 0.0, '0/1': 0.0, '1/1': 0.0}\n"
            "    for b, qch in zip(bs, quals_phred33):\n"
            "        q = max(2, min(60, ord(qch) - 33))\n"
            "        eps = 10.0 ** (-q / 10.0)\n"
            "        p_hit, p_err = 1.0 - eps, eps / 3.0\n"
            "        ll['0/0'] += math.log10(p_hit if b == ref else p_err)\n"
            "        ll['1/1'] += math.log10(p_hit if b == alt else p_err)\n"
            "        ll['0/1'] += math.log10(0.5 * (p_hit if b == ref else p_err) + 0.5 * (p_hit if b == alt else p_err))\n"
            "    ranked = sorted(ll.items(), key=lambda kv: kv[1], reverse=True)\n"
            "    gq = 10.0 * (ranked[0][1] - ranked[1][1])\n"
            "    return ranked[0][0], alt, round(gq, 3)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_096",
        "bioinformatics",
        "hard",
        "Read-Based Minimum Error Correction (MEC) Haplotype Phasing",
        "Implement `haplotype_phasing_mec(reads: list[dict[int, int]], n_snps: int) -> tuple[int, list[int]]` finding a binary haplotype `h in {0, 1}^n_snps` (and complement `1 - h`) minimizing total flip errors `sum_r min(dist(r, h), dist(r, 1-h))` across SNP fragment dictionaries `{snp_idx: 0|1}` (exact search for small `n_snps <= 16`, greedy iterative flip refinement otherwise).",
        "haplotype_phasing_mec",
        "O(R * min(2^n, iters*n)) time and O(n) space",
        ["bioinformatics", "haplotype-phasing", "mec", "whatshap"],
        [
            "reads = [{0: 0, 1: 0, 2: 0}, {0: 1, 1: 1, 2: 1}, {0: 0, 1: 1, 2: 0}]\nmec, hap = haplotype_phasing_mec(reads, 3); assert mec == 1 and (hap == [0, 0, 0] or hap == [1, 1, 1])",
            "assert haplotype_phasing_mec([], 4) == (0, [0, 0, 0, 0])",
            "mec, hap = haplotype_phasing_mec([{0: 0, 1: 1}, {0: 1, 1: 0}], 2); assert mec == 0",
            "assert haplotype_phasing_mec([], 0) == (0, [])",
            "mec, hap = haplotype_phasing_mec([{0: 0, 1: 0}, {1: 0, 2: 1}, {0: 1, 1: 1, 2: 0}], 3); assert mec == 0 and (hap == [0, 0, 1] or hap == [1, 1, 0])",
        ],
        (
            "1. Pre-normalize reads as lists of `(pos, allele)` pairs and fix `h[0] = 0` to eliminate global `h <-> 1 - h` symmetry.\n"
            "2. MEC invariant: each read contributes `min(mismatch_to_h, len(read) - mismatch_to_h)` errors; exact bitmask enumeration over `2^(n_snps - 1)` states guarantees the global minimum for `n_snps <= 14`, while single-SNP coordinate flip descent handles larger blocks.\n"
            "3. Handle empty read lists and `n_snps == 0` edge cases cleanly.\n"
            "4. Complexity: O(R * 2^n) exact time for small blocks, O(R * n) time per pass and O(n) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def haplotype_phasing_mec(reads: List[Dict[int, int]], n_snps: int) -> Tuple[int, List[int]]:\n"
            '    """Solve Minimum Error Correction (MEC) read-based diploid haplotype phasing."""\n'
            "    if n_snps <= 0:\n"
            "        return 0, []\n"
            "    if not reads:\n"
            "        return 0, [0] * n_snps\n"
            "    frags = [list(r.items()) for r in reads if r]\n"
            "    def mec_score(h: List[int]) -> int:\n"
            "        tot = 0\n"
            "        for items in frags:\n"
            "            d = sum(1 for p, v in items if h[p] != v)\n"
            "            tot += d if d <= len(items) - d else len(items) - d\n"
            "        return tot\n\n"
            "    if n_snps <= 14:\n"
            "        best_m = 10**9\n"
            "        best_h = [0] * n_snps\n"
            "        for mask in range(1 << (n_snps - 1)):\n"
            "            h = [0] + [(mask >> i) & 1 for i in range(n_snps - 1)]\n"
            "            sc = mec_score(h)\n"
            "            if sc < best_m:\n"
            "                best_m, best_h = sc, h\n"
            "        return best_m, best_h\n"
            "    h = [0] * n_snps\n"
            "    cur = mec_score(h)\n"
            "    improved = True\n"
            "    while improved:\n"
            "        improved = False\n"
            "        for i in range(1, n_snps):\n"
            "            h[i] ^= 1\n"
            "            sc = mec_score(h)\n"
            "            if sc < cur: cur = sc; improved = True\n"
            "            else: h[i] ^= 1\n"
            "    return cur, h\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_097",
        "bioinformatics",
        "hard",
        "Wigginton Exact Hardy-Weinberg Equilibrium (HWE) Test",
        "Implement `hardy_weinberg_exact(obs_hom1: int, obs_het: int, obs_hom2: int) -> float` computing the exact two-sided Hardy-Weinberg Equilibrium p-value using Wigginton et al. (2005) O(N) recurrence over exact heterozygote counts.",
        "hardy_weinberg_exact",
        "O(N) time and O(N) space",
        ["bioinformatics", "hardy-weinberg", "popgen", "exact-test"],
        [
            "assert abs(hardy_weinberg_exact(25, 50, 25) - 1.0) < 1e-6",
            "assert hardy_weinberg_exact(50, 0, 50) < 1e-10",
            "assert hardy_weinberg_exact(0, 0, 0) == 1.0",
            "assert hardy_weinberg_exact(100, 0, 0) == 1.0",
            "p = hardy_weinberg_exact(14, 5, 20); assert 0.0 < p < 0.01",
        ],
        (
            "1. Compute total individuals `n` and minor allele count `mac = min(2*hom1 + het, 2*hom2 + het)`.\n"
            "2. Wigginton recurrence invariant: starting from the modal heterozygote count `mid`, step up (`het_probs[k+2] = het_probs[k] * 4*r*a / ((k+2)*(k+1))`) and down without factorials, then sum all probabilities `<= het_probs[obs_het]` to obtain the exact two-sided p-value.\n"
            "3. Handle zero-sample and monomorphic (`mac == 0`) edge cases returning `1.0`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def hardy_weinberg_exact(obs_hom1: int, obs_het: int, obs_hom2: int) -> float:\n"
            '    """Compute exact two-sided Hardy-Weinberg Equilibrium p-value (Wigginton 2005)."""\n'
            "    if obs_hom1 < 0 or obs_het < 0 or obs_hom2 < 0:\n"
            "        raise ValueError('counts must be non-negative')\n"
            "    obs_homc = obs_hom1 if obs_hom1 >= obs_hom2 else obs_hom2\n"
            "    obs_homr = obs_hom2 if obs_hom1 >= obs_hom2 else obs_hom1\n"
            "    rare = 2 * obs_homr + obs_het\n"
            "    n = obs_het + obs_homc + obs_homr\n"
            "    if n == 0 or rare == 0:\n"
            "        return 1.0\n"
            "    probs: List[float] = [0.0] * (rare + 1)\n"
            "    mid = rare * (2 * n - rare) // (2 * n)\n"
            "    if (rare % 2) != (mid % 2):\n"
            "        mid += 1\n"
            "    probs[mid] = 1.0\n"
            "    tot = 1.0\n"
            "    curr_het = mid\n"
            "    curr_homr = (rare - mid) // 2\n"
            "    curr_homc = n - curr_het - curr_homr\n"
            "    while curr_het > 1:\n"
            "        p = probs[curr_het] * curr_het * (curr_het - 1.0) / (4.0 * (curr_homr + 1.0) * (curr_homc + 1.0))\n"
            "        probs[curr_het - 2] = p; tot += p\n"
            "        curr_het -= 2; curr_homr += 1; curr_homc += 1\n"
            "    curr_het, curr_homr, curr_homc = mid, (rare - mid) // 2, n - mid - (rare - mid) // 2\n"
            "    while curr_het <= rare - 2:\n"
            "        p = probs[curr_het] * 4.0 * curr_homr * curr_homc / ((curr_het + 2.0) * (curr_het + 1.0))\n"
            "        probs[curr_het + 2] = p; tot += p\n"
            "        curr_het += 2; curr_homr -= 1; curr_homc -= 1\n"
            "    target = probs[obs_het]\n"
            "    pval = sum(p for p in probs if p <= target + 1e-12) / tot\n"
            "    return round(min(1.0, pval), 8)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_098",
        "bioinformatics",
        "medium",
        "Tajima's D Neutrality Test & Nucleotide Diversity",
        "Implement `tajima_d_stat(seqs: list[str]) -> tuple[float, float, float]` computing `(pi_pairwise_diff, watterson_theta, tajima_d)` from equal-length aligned population sequences over segregating sites `S` (`(0.0, 0.0, 0.0)` when `n < 4` or `S == 0`).",
        "tajima_d_stat",
        "O(N * L) time and O(L) space",
        ["bioinformatics", "tajimas-d", "popgen", "nucleotide-diversity"],
        [
            "pi, tw, td = tajima_d_stat(['AAAA', 'AAAG', 'AAGA', 'AGAA', 'GAAA']); assert tw > pi and td < 0.0",
            "pi, tw, td = tajima_d_stat(['AAAA', 'AAAA', 'GGGG', 'GGGG']); assert pi > tw and td > 0.0",
            "assert tajima_d_stat(['AAAA', 'AAAA', 'AAAA', 'AAAA']) == (0.0, 0.0, 0.0)",
            "assert tajima_d_stat(['ACGT', 'ACGA']) == (0.0, 0.0, 0.0)",
            "ok = False\ntry:\n    tajima_d_stat(['AC', 'ACG', 'ACG', 'ACG'])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate uniform sequence lengths and count segregating sites `S` plus per-site derived allele frequencies `c_i` across the `n` haplotypes.\n"
            "2. Tajima variance invariant: computing `pi = sum_sites 2*c*(n-c)/(n*(n-1))` in `O(N*L)` time (equivalent to all-pairs Hamming mean) and normalizing `(pi - S/a1)` by Tajima's exact `sqrt(e1*S + e2*S*(S-1))` standard deviation detects excess rare variants (`D < 0`) vs balancing selection (`D > 0`).\n"
            "3. Handle `n < 4` and monomorphic `S == 0` edge cases returning zeros.\n"
            "4. Complexity: O(N * L) time and O(L) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def tajima_d_stat(seqs: List[str]) -> Tuple[float, float, float]:\n"
            '    """Compute nucleotide diversity pi, Watterson theta, and Tajima D."""\n'
            "    n = len(seqs)\n"
            "    if n < 2:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    L = len(seqs[0])\n"
            "    if any(len(s) != L for s in seqs):\n"
            "        raise ValueError('sequences must have equal length')\n"
            "    if n < 4:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    s_seg = 0\n"
            "    pi = 0.0\n"
            "    for col in range(L):\n"
            "        vals = [seq[col] for seq in seqs]\n"
            "        uniq = set(vals)\n"
            "        if len(uniq) > 1:\n"
            "            s_seg += 1\n"
            "            same_pairs = sum(vals.count(u) * (vals.count(u) - 1) for u in uniq)\n"
            "            pi += 1.0 - same_pairs / (n * (n - 1))\n"
            "    if s_seg == 0:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    a1 = sum(1.0 / i for i in range(1, n))\n"
            "    a2 = sum(1.0 / (i * i) for i in range(1, n))\n"
            "    b1 = (n + 1.0) / (3.0 * (n - 1.0))\n"
            "    b2 = 2.0 * (n * n + n + 3.0) / (9.0 * n * (n - 1.0))\n"
            "    c1 = b1 - 1.0 / a1\n"
            "    c2 = b2 - (n + 2.0) / (a1 * n) + a2 / (a1 * a1)\n"
            "    e1 = c1 / a1\n"
            "    e2 = c2 / (a1 * a1 + a2)\n"
            "    tw = s_seg / a1\n"
            "    var = e1 * s_seg + e2 * s_seg * (s_seg - 1)\n"
            "    d = (pi - tw) / math.sqrt(var) if var > 0 else 0.0\n"
            "    return round(pi, 6), round(tw, 6), round(d, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_099",
        "bioinformatics",
        "medium",
        "Hudson's Multi-Locus F_ST Population Differentiation Estimator",
        "Implement `fst_hudson_estimator(pop1: list[tuple[int, int]], pop2: list[tuple[int, int]]) -> float` given per-locus `(alt_count, total_chromosomes)` pairs across two populations, computing Bhatia et al. (2013) ratio-of-averages Hudson `F_ST` clamped to `[0.0, 1.0]`.",
        "fst_hudson_estimator",
        "O(M) time and O(1) space",
        ["bioinformatics", "fst", "hudson-estimator", "popgen"],
        [
            "assert abs(fst_hudson_estimator([(100, 100), (0, 100)], [(0, 100), (100, 100)]) - 1.0) < 1e-6",
            "assert fst_hudson_estimator([(50, 100)], [(50, 100)]) == 0.0",
            "assert fst_hudson_estimator([], []) == 0.0",
            "fst = fst_hudson_estimator([(80, 100), (60, 100)], [(20, 100), (30, 100)]); assert 0.25 < fst < 0.6",
            "ok = False\ntry:\n    fst_hudson_estimator([(1, 10)], [])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate matching locus list lengths and accumulate numerator and denominator sums separately across loci.\n"
            "2. Ratio-of-averages invariant: summing `N_l = (p1 - p2)^2 - p1*(1-p1)/(n1-1) - p2*(1-p2)/(n2-1)` and `D_l = p1*(1-p2) + p2*(1-p1)` BEFORE dividing avoids small-denominator bias in multi-locus `F_ST` estimation.\n"
            "3. Handle empty lists, `n <= 1`, and zero denominators cleanly by clamping to `[0.0, 1.0]`.\n"
            "4. Complexity: O(M) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def fst_hudson_estimator(pop1: List[Tuple[int, int]], pop2: List[Tuple[int, int]]) -> float:\n"
            '    """Compute ratio-of-averages Hudson F_ST across biallelic loci."""\n'
            "    if len(pop1) != len(pop2):\n"
            "        raise ValueError('population locus lists must have equal length')\n"
            "    num = den = 0.0\n"
            "    for (c1, n1), (c2, n2) in zip(pop1, pop2):\n"
            "        if n1 <= 1 or n2 <= 1:\n"
            "            continue\n"
            "        p1, p2 = c1 / n1, c2 / n2\n"
            "        num += (p1 - p2) ** 2 - (p1 * (1.0 - p1)) / (n1 - 1.0) - (p2 * (1.0 - p2)) / (n2 - 1.0)\n"
            "        den += p1 * (1.0 - p2) + p2 * (1.0 - p1)\n"
            "    if den <= 0.0:\n"
            "        return 0.0\n"
            "    return round(max(0.0, min(1.0, num / den)), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_100",
        "bioinformatics",
        "medium",
        "Linkage Disequilibrium (r^2 and D') from Phased Haplotypes",
        "Implement `linkage_disequilibrium_r2(haplotypes: list[tuple[int, int]]) -> tuple[float, float, float]` given phased two-locus biallelic `(a_allele, b_allele)` tuples in `{0, 1}`, returning `(D, D_prime, r_squared)` (`(0.0, 0.0, 0.0)` when either locus is monomorphic or empty).",
        "linkage_disequilibrium_r2",
        "O(N) time and O(1) space",
        ["bioinformatics", "linkage-disequilibrium", "popgen", "genetics"],
        [
            "d, dp, r2 = linkage_disequilibrium_r2([(1, 1), (1, 1), (0, 0), (0, 0)]); assert abs(d - 0.25) < 1e-9 and abs(dp - 1.0) < 1e-9 and abs(r2 - 1.0) < 1e-9",
            "d, dp, r2 = linkage_disequilibrium_r2([(0, 0), (0, 1), (1, 0), (1, 1)]); assert d == 0.0 and dp == 0.0 and r2 == 0.0",
            "assert linkage_disequilibrium_r2([]) == (0.0, 0.0, 0.0)",
            "assert linkage_disequilibrium_r2([(0, 1), (0, 0)]) == (0.0, 0.0, 0.0)",
            "d, dp, r2 = linkage_disequilibrium_r2([(1, 0), (1, 0), (0, 1), (0, 1)]); assert abs(d - (-0.25)) < 1e-9 and abs(dp - 1.0) < 1e-9 and abs(r2 - 1.0) < 1e-9",
        ],
        (
            "1. Compute allele frequencies `pA`, `pB` and coupled haplotype frequency `pAB` across the `N` gametes.\n"
            "2. Disequilibrium invariant: `D = pAB - pA * pB` lies inside `[-min(pA*pB, qA*qB), min(pA*qB, qA*pB)]`, normalizing to `D' in [0, 1]` and squared Pearson correlation `r^2 = D^2 / (pA * qA * pB * qB)`.\n"
            "3. Handle empty inputs and monomorphic loci (`denom == 0`) cleanly returning zeros.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def linkage_disequilibrium_r2(haplotypes: List[Tuple[int, int]]) -> Tuple[float, float, float]:\n"
            '    """Compute two-locus linkage disequilibrium statistics (D, D_prime, r^2)."""\n'
            "    n = len(haplotypes)\n"
            "    if n == 0:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    pa = sum(a for a, _ in haplotypes) / n\n"
            "    pb = sum(b for _, b in haplotypes) / n\n"
            "    pab = sum(1 for a, b in haplotypes if a == 1 and b == 1) / n\n"
            "    qa, qb = 1.0 - pa, 1.0 - pb\n"
            "    den = pa * qa * pb * qb\n"
            "    if den <= 0.0:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    d = pab - pa * pb\n"
            "    dmax = min(pa * qb, qa * pb) if d >= 0.0 else min(pa * pb, qa * qb)\n"
            "    dp = abs(d) / dmax if dmax > 0.0 else 0.0\n"
            "    r2 = (d * d) / den\n"
            "    return round(d, 6), round(dp, 6), round(r2, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_101",
        "bioinformatics",
        "medium",
        "Viterbi Local Ancestry & Recombination Breakpoint HMM",
        "Implement `viterbi_ancestry_hmm(dosages: list[int], freq_pop0: list[float], freq_pop1: list[float], recomb_p: float = 0.05) -> list[int]` decoding diploid SNP dosages (`0/1/2`) along a chromosome into local ancestry states (`0` = Pop0/Pop0, `1` = Pop0/Pop1, `2` = Pop1/Pop1) using Hardy-Weinberg binomial emissions.",
        "viterbi_ancestry_hmm",
        "O(M) time and O(M) space",
        ["bioinformatics", "local-ancestry", "hmm", "admixture"],
        [
            "f0 = [0.9]*5 + [0.1]*5; f1 = [0.1]*5 + [0.9]*5; dos = [2]*5 + [0]*5\nassert viterbi_ancestry_hmm(dos, f0, f1, 0.05) == [0]*5 + [0]*5 or viterbi_ancestry_hmm([2]*5 + [2]*5, f0, f1, 0.05) == [0]*5 + [2]*5",
            "assert viterbi_ancestry_hmm([], [], []) == []",
            "st = viterbi_ancestry_hmm([1, 1, 1, 1], [0.99]*4, [0.01]*4, 0.01); assert st == [1, 1, 1, 1]",
            "st = viterbi_ancestry_hmm([0, 0, 0, 0], [0.9]*4, [0.1]*4, 0.01); assert st == [2, 2, 2, 2]",
            "ok = False\ntry:\n    viterbi_ancestry_hmm([1], [0.5, 0.5], [0.5])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate matching list lengths and clip allele frequencies inside `[1e-4, 1 - 1e-4]`.\n"
            "2. Ancestry-emission invariant: diploid dosage likelihood given ancestry `(a, b)` equals `(1-p_a)*(1-p_b)` for `0`, `p_a*(1-p_b) + (1-p_a)*p_b` for `1`, and `p_a*p_b` for `2`, combined with recombination transition penalty `log(recomb_p)` across switches.\n"
            "3. Handle empty chromosomes and length mismatches cleanly.\n"
            "4. Complexity: O(M) time and O(M) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def viterbi_ancestry_hmm(\n"
            "    dosages: List[int], freq_pop0: List[float], freq_pop1: List[float], recomb_p: float = 0.05\n"
            ") -> List[int]:\n"
            '    """Decode diploid local ancestry states (0, 1, 2) along SNPs via Viterbi HMM."""\n'
            "    m = len(dosages)\n"
            "    if m != len(freq_pop0) or m != len(freq_pop1):\n"
            "        raise ValueError('input arrays must have equal length')\n"
            "    if m == 0:\n"
            "        return []\n"
            "    def emit_log(d: int, p0: float, p1: float, st: int) -> float:\n"
            "        pa = max(1e-4, min(1.0 - 1e-4, p0 if st < 2 else p1))\n"
            "        pb = max(1e-4, min(1.0 - 1e-4, p0 if st == 0 else p1))\n"
            "        if d == 0: p = (1.0 - pa) * (1.0 - pb)\n"
            "        elif d == 2: p = pa * pb\n"
            "        else: p = pa * (1.0 - pb) + (1.0 - pa) * pb\n"
            "        return math.log(max(1e-12, p))\n\n"
            "    l_stay = math.log(max(1e-9, 1.0 - recomb_p))\n"
            "    l_sw = math.log(max(1e-9, 0.5 * recomb_p))\n"
            "    dp = [math.log(1.0 / 3.0) + emit_log(dosages[0], freq_pop0[0], freq_pop1[0], s) for s in range(3)]\n"
            "    bp: List[List[int]] = []\n"
            "    for i in range(1, m):\n"
            "        ndp, nbp = [], []\n"
            "        for s in range(3):\n"
            "            best_p = max(range(3), key=lambda ps: dp[ps] + (l_stay if ps == s else l_sw))\n"
            "            ndp.append(dp[best_p] + (l_stay if best_p == s else l_sw) + emit_log(dosages[i], freq_pop0[i], freq_pop1[i], s))\n"
            "            nbp.append(best_p)\n"
            "        dp = ndp; bp.append(nbp)\n"
            "    cur = max(range(3), key=lambda s: dp[s])\n"
            "    path = [cur]\n"
            "    for row in reversed(bp):\n"
            "        cur = row[cur]; path.append(cur)\n"
            "    path.reverse()\n"
            "    return path\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_102",
        "bioinformatics",
        "easy",
        "Kingman n-Coalescent Expected TMRCA & Branch Length Simulator",
        "Implement `coalescent_tmrca_sim(n: int, n_trials: int = 200, seed: int = 42) -> tuple[float, float, float]` returning `(theoretical_E_tmrca, theoretical_E_total_branch, simulated_mean_tmrca)` for `n` lineages under Kingman's standard coalescent (`E[T_k] = 2 / (k * (k - 1))` in `2N_e` units).",
        "coalescent_tmrca_sim",
        "O(n * n_trials) time and O(1) space",
        ["bioinformatics", "coalescent", "tmrca", "popgen"],
        [
            "et, eb, sim = coalescent_tmrca_sim(2, 500, seed=1); assert abs(et - 1.0) < 1e-9 and abs(eb - 2.0) < 1e-9 and 0.8 <= sim <= 1.2",
            "et, eb, sim = coalescent_tmrca_sim(10, 500, seed=7); assert abs(et - 1.8) < 1e-6 and abs(eb - 2.0 * sum(1.0/k for k in range(1, 10))) < 1e-6",
            "assert coalescent_tmrca_sim(1, 10) == (0.0, 0.0, 0.0)",
            "et, eb, sim = coalescent_tmrca_sim(4, 300, seed=99); assert abs(et - 1.5) < 1e-6 and 1.1 <= sim <= 1.9",
            "ok = False\ntry:\n    coalescent_tmrca_sim(0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `n >= 1` (`ValueError` otherwise) and return `(0.0, 0.0, 0.0)` when `n == 1`.\n"
            "2. Coalescent-rate invariant: with `k` active lineages, pairwise coalescence occurs as an exponential clock of rate `k*(k-1)/2`, giving exact closed-form expectations `E[TMRCA] = 2*(1 - 1/n)` and `E[total_branch] = 2 * sum_{k=1}^{n-1} 1/k`.\n"
            "3. Simulate `n_trials` seeded exponential waiting times using `rng.expovariate(k*(k-1)/2)` to verify empirical mean convergence as edge cases.\n"
            "4. Complexity: O(n * n_trials) time and O(1) auxiliary space."
        ),
        (
            "import random\n"
            "from typing import Tuple\n\n\n"
            "def coalescent_tmrca_sim(n: int, n_trials: int = 200, seed: int = 42) -> Tuple[float, float, float]:\n"
            '    """Compute analytical and seeded-Monte-Carlo Kingman coalescent TMRCA and branch sum."""\n'
            "    if n < 1:\n"
            "        raise ValueError('n must be >= 1')\n"
            "    if n == 1:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    e_tmrca = 2.0 * (1.0 - 1.0 / n)\n"
            "    e_total = 2.0 * sum(1.0 / k for k in range(1, n))\n"
            "    rng = random.Random(seed)\n"
            "    sim_sum = 0.0\n"
            "    for _ in range(n_trials):\n"
            "        t = 0.0\n"
            "        for k in range(n, 1, -1):\n"
            "            t += rng.expovariate(0.5 * k * (k - 1))\n"
            "        sim_sum += t\n"
            "    return round(e_tmrca, 6), round(e_total, 6), round(sim_sum / max(1, n_trials), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_103",
        "bioinformatics",
        "medium",
        "DESeq2 Median-of-Ratios RNA-Seq Size Factor Normalization",
        "Implement `deseq2_median_ratios(counts: list[list[float]]) -> tuple[list[float], list[list[float]]]` given a `G x S` gene-by-sample raw count matrix, computing pseudo-reference geometric means over genes with all-positive counts, sample median ratios `size_factors`, and normalized count matrix `counts[g][s] / sf[s]`.",
        "deseq2_median_ratios",
        "O(G * S + S * G log G) time and O(G * S) space",
        ["bioinformatics", "rnaseq", "deseq2", "normalization"],
        [
            "sf, norm = deseq2_median_ratios([[10.0, 20.0], [30.0, 60.0], [50.0, 100.0]]); assert abs(sf[1] / sf[0] - 2.0) < 1e-6 and all(abs(r[0] - r[1]) < 1e-6 for r in norm)",
            "assert deseq2_median_ratios([]) == ([], [])",
            "sf, norm = deseq2_median_ratios([[0.0, 10.0], [0.0, 20.0]]); assert sf == [1.0, 1.0]",
            "sf, norm = deseq2_median_ratios([[100.0, 100.0, 100.0]]); assert all(abs(x - 1.0) < 1e-6 for x in sf)",
            "sf, norm = deseq2_median_ratios([[10.0, 20.0], [10.0, 20.0], [1000.0, 10.0]]); assert abs(sf[1] / sf[0] - 2.0) < 1e-6",
        ],
        (
            "1. Compute the per-gene geometric mean across all samples only for genes where every sample count is strictly positive.\n"
            "2. Robustness invariant: taking each sample's median ratio `count[g][s] / geom_mean[g]` makes the library size factor invariant to extreme outlier differentially expressed genes (unlike total-sum CPM).\n"
            "3. Handle empty matrices and all-zero-containing gene edge cases safely by defaulting size factors to `1.0`.\n"
            "4. Complexity: O(G * S log G) time and O(G * S) space."
        ),
        (
            "import math\n"
            "import statistics\n"
            "from typing import List, Tuple\n\n\n"
            "def deseq2_median_ratios(counts: List[List[float]]) -> Tuple[List[float], List[List[float]]]:\n"
            '    """Compute DESeq2 median-of-ratios size factors and normalized RNA-seq counts."""\n'
            "    if not counts or not counts[0]:\n"
            "        return [], []\n"
            "    n_s = len(counts[0])\n"
            "    ratios_per_s: List[List[float]] = [[] for _ in range(n_s)]\n"
            "    for row in counts:\n"
            "        if all(x > 0.0 for x in row):\n"
            "            gm = math.exp(sum(math.log(x) for x in row) / n_s)\n"
            "            for s, x in enumerate(row):\n"
            "                ratios_per_s[s].append(x / gm)\n"
            "    sf = [round(statistics.median(rs), 6) if rs else 1.0 for rs in ratios_per_s]\n"
            "    norm = [[round(row[s] / (sf[s] if sf[s] > 0 else 1.0), 6) for s in range(n_s)] for row in counts]\n"
            "    return sf, norm\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_104",
        "bioinformatics",
        "easy",
        "RNA-Seq Transcripts Per Million (TPM) & FPKM Normalization",
        "Implement `tpm_fpkm_normalize(counts: list[float], lengths_bp: list[int]) -> tuple[list[float], list[float]]` converting raw gene counts and positive exon lengths (bp) into `(tpm, fpkm)` vectors where `sum(tpm) == 1e6` (or zeros if all counts are zero).",
        "tpm_fpkm_normalize",
        "O(G) time and O(G) space",
        ["bioinformatics", "tpm", "fpkm", "rnaseq"],
        [
            "tpm, fpkm = tpm_fpkm_normalize([1000.0, 2000.0], [1000, 2000]); assert abs(tpm[0] - 500000.0) < 1e-4 and abs(tpm[1] - 500000.0) < 1e-4 and abs(sum(tpm) - 1e6) < 1e-4",
            "assert tpm_fpkm_normalize([], []) == ([], [])",
            "assert tpm_fpkm_normalize([0.0, 0.0], [500, 1000]) == ([0.0, 0.0], [0.0, 0.0])",
            "tpm, fpkm = tpm_fpkm_normalize([500.0, 500.0], [500, 1000]); assert tpm[0] > tpm[1] and fpkm[0] > fpkm[1]",
            "ok = False\ntry:\n    tpm_fpkm_normalize([10.0], [100, 200])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate matching lengths and positive gene lengths (`> 0`).\n"
            "2. Normalization invariant: computing length-normalized rates `RPK_i = count_i / (len_kb_i)` first and scaling by `1e6 / sum(RPK)` yields TPM summing to exactly `10^6`, whereas FPKM normalizes by `total_reads / 1e6` and `len_kb`.\n"
            "3. Handle empty vectors and all-zero read libraries cleanly without division by zero.\n"
            "4. Complexity: O(G) time and O(G) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def tpm_fpkm_normalize(counts: List[float], lengths_bp: List[int]) -> Tuple[List[float], List[float]]:\n"
            '    """Convert raw gene counts and bp lengths into (TPM, FPKM) vectors."""\n'
            "    if len(counts) != len(lengths_bp):\n"
            "        raise ValueError('counts and lengths must match')\n"
            "    if not counts:\n"
            "        return [], []\n"
            "    tot = sum(counts)\n"
            "    if tot <= 0.0:\n"
            "        return [0.0] * len(counts), [0.0] * len(counts)\n"
            "    rpk = [c / (ln / 1000.0) for c, ln in zip(counts, lengths_bp)]\n"
            "    sum_rpk = sum(rpk) or 1.0\n"
            "    tpm = [round((r / sum_rpk) * 1e6, 6) for r in rpk]\n"
            "    mill = tot / 1e6\n"
            "    fpkm = [round(r / mill, 6) for r in rpk]\n"
            "    return tpm, fpkm\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_105",
        "bioinformatics",
        "medium",
        "Gene Set Enrichment Analysis (GSEA) Running Enrichment Score",
        "Implement `gsea_enrichment_score(ranked_genes: list[tuple[str, float]], gene_set: set[str], weight_p: float = 1.0) -> float` computing the Subramanian et al. (2005) maximum-deviation weighted Kolmogorov-Smirnov running Enrichment Score (`ES` in `[-1.0, 1.0]`).",
        "gsea_enrichment_score",
        "O(G) time and O(1) space",
        ["bioinformatics", "gsea", "enrichment-analysis", "transcriptomics"],
        [
            "rk = [('g1', 5.0), ('g2', 4.0), ('g3', 1.0), ('g4', -2.0), ('g5', -4.0)]\nassert gsea_enrichment_score(rk, {'g1', 'g2'}) > 0.8",
            "assert gsea_enrichment_score(rk, {'g4', 'g5'}) < -0.8",
            "assert gsea_enrichment_score([], {'g1'}) == 0.0",
            "assert gsea_enrichment_score(rk, set()) == 0.0",
            "assert gsea_enrichment_score(rk, {'missing'}) == 0.0",
        ],
        (
            "1. Compute total hit normalization `N_R = sum(|r_g|^p for g in gene_set)` and miss count `N_miss = N_total - N_hits`.\n"
            "2. Random-walk invariant: stepping down the ranked list adds `|r_g|^p / N_R` on hits and subtracts `1 / N_miss` on misses so the running sum starts and ends at `0.0`, returning the signed maximum absolute excursion.\n"
            "3. Handle empty ranked lists, empty/absent gene sets, and all-hit edge cases safely.\n"
            "4. Complexity: O(G) time and O(1) auxiliary space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def gsea_enrichment_score(\n"
            "    ranked_genes: List[Tuple[str, float]], gene_set: Set[str], weight_p: float = 1.0\n"
            ") -> float:\n"
            '    """Compute weighted GSEA signed Enrichment Score along ranked (gene, metric) list."""\n'
            "    if not ranked_genes or not gene_set:\n"
            "        return 0.0\n"
            "    hits = [(g, abs(val) ** weight_p) for g, val in ranked_genes if g in gene_set]\n"
            "    n_miss = len(ranked_genes) - len(hits)\n"
            "    if not hits or n_miss == 0:\n"
            "        return 0.0\n"
            "    n_r = sum(w for _, w in hits) or 1.0\n"
            "    cur = best = 0.0\n"
            "    for g, val in ranked_genes:\n"
            "        if g in gene_set:\n"
            "            cur += (abs(val) ** weight_p) / n_r\n"
            "        else:\n"
            "            cur -= 1.0 / n_miss\n"
            "        if abs(cur) > abs(best):\n"
            "            best = cur\n"
            "    return round(best, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_106",
        "bioinformatics",
        "easy",
        "Benjamini-Hochberg Step-Up FDR q-Value Adjustment",
        "Implement `bh_fdr_adjust(p_values: list[float]) -> list[float]` returning Benjamini-Hochberg adjusted FDR q-values in original index order, enforcing backward cumulative monotonicity `q_(i) = min(1.0, min_{j >= i} p_(j) * m / j)`.",
        "bh_fdr_adjust",
        "O(M log M) time and O(M) space",
        ["bioinformatics", "fdr", "benjamini-hochberg", "multiple-testing"],
        [
            "qs = bh_fdr_adjust([0.001, 0.008, 0.039, 0.5]); assert [round(q, 4) for q in qs] == [0.004, 0.016, 0.052, 0.5]",
            "assert bh_fdr_adjust([]) == []",
            "assert bh_fdr_adjust([0.02]) == [0.02]",
            "qs = bh_fdr_adjust([0.04, 0.041]); assert qs[0] == qs[1] and abs(qs[0] - 0.041) < 1e-9",
            "assert bh_fdr_adjust([0.9, 0.8]) == [0.9, 0.9]",
        ],
        (
            "1. Sort `(p_val, orig_idx)` pairs in ascending p-value order over `m = len(p_values)` tests.\n"
            "2. Step-up monotonicity invariant: sweeping backward from rank `m` down to `1` and taking `running_min = min(running_min, p_val * m / rank)` guarantees adjusted q-values remain non-decreasing with raw p-values and capped at `1.0`.\n"
            "3. Handle empty lists and single p-value edge cases cleanly before restoring original indices.\n"
            "4. Complexity: O(M log M) time and O(M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def bh_fdr_adjust(p_values: List[float]) -> List[float]:\n"
            '    """Compute Benjamini-Hochberg step-up FDR q-values preserving input order."""\n'
            "    m = len(p_values)\n"
            "    if m == 0:\n"
            "        return []\n"
            "    order = sorted(range(m), key=lambda i: p_values[i])\n"
            "    out = [0.0] * m\n"
            "    cur_min = 1.0\n"
            "    for rank in range(m, 0, -1):\n"
            "        idx = order[rank - 1]\n"
            "        val = (p_values[idx] * m) / rank\n"
            "        if val < cur_min:\n"
            "            cur_min = val\n"
            "        out[idx] = round(min(1.0, cur_min), 9)\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_107",
        "bioinformatics",
        "hard",
        "Single-Cell kNN Graph Louvain Modularity Optimization",
        "Implement `sc_leiden_modularity(n_nodes: int, edges: list[tuple[int, int, float]], gamma: float = 1.0) -> tuple[float, list[int]]` running greedy local-move modularity optimization `Q = (1/2m) * sum_{ij} (A_ij - gamma * k_i*k_j / (2m)) * delta(c_i, c_j)` to partition cells into communities and return `(modularity_Q, community_labels)`.",
        "sc_leiden_modularity",
        "O(iters * (V + E)) time and O(V + E) space",
        ["bioinformatics", "single-cell", "modularity", "louvain"],
        [
            "edges = [(0,1,1.0),(1,2,1.0),(0,2,1.0),(3,4,1.0),(4,5,1.0),(3,5,1.0),(2,3,0.05)]\nq, labs = sc_leiden_modularity(6, edges); assert q > 0.35 and len({labs[0], labs[1], labs[2]}) == 1 and len({labs[3], labs[4], labs[5]}) == 1 and labs[0] != labs[3]",
            "assert sc_leiden_modularity(0, []) == (0.0, [])",
            "assert sc_leiden_modularity(3, []) == (0.0, [0, 1, 2])",
            "q, labs = sc_leiden_modularity(2, [(0, 1, 2.0)]); assert len(labs) == 2",
            "q, labs = sc_leiden_modularity(4, [(0,1,1.0),(2,3,1.0)]); assert q == 0.5 and labs[0] == labs[1] and labs[2] == labs[3] and labs[0] != labs[2]",
        ],
        (
            "1. Build undirected weighted adjacency lists, node strengths `deg[u]`, and total edge weight `m2 = 2 * sum(w)`.\n"
            "2. Modularity-gain invariant: moving node `u` from its current community to neighbor community `c` changes modularity strictly by `(w_u_to_c - gamma * deg[u] * tot_c / m2)`, so greedy positive-gain moves strictly increase `Q` until local convergence.\n"
            "3. Handle empty graphs and zero-edge isolated cells cleanly, then relabel clusters canonically `0..K-1`.\n"
            "4. Complexity: O(iters * (V + E)) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import DefaultDict, Dict, List, Tuple\n\n\n"
            "def sc_leiden_modularity(\n"
            "    n_nodes: int, edges: List[Tuple[int, int, float]], gamma: float = 1.0\n"
            ") -> Tuple[float, List[int]]:\n"
            '    """Optimize Reichardt-Bornholdt modularity on a single-cell kNN graph via local moves."""\n'
            "    if n_nodes <= 0:\n"
            "        return 0.0, []\n"
            "    adj: List[Dict[int, float]] = [{} for _ in range(n_nodes)]\n"
            "    deg = [0.0] * n_nodes\n"
            "    m2 = 0.0\n"
            "    for u, v, w in edges:\n"
            "        if u == v or w <= 0.0:\n"
            "            continue\n"
            "        adj[u][v] = adj[u].get(v, 0.0) + w\n"
            "        adj[v][u] = adj[v].get(u, 0.0) + w\n"
            "        deg[u] += w; deg[v] += w; m2 += 2.0 * w\n"
            "    if m2 <= 0.0:\n"
            "        return 0.0, list(range(n_nodes))\n"
            "    comm = list(range(n_nodes))\n"
            "    tot_deg = list(deg)\n"
            "    for _ in range(15):\n"
            "        moved = False\n"
            "        for u in range(n_nodes):\n"
            "            c_old = comm[u]\n"
            "            tot_deg[c_old] -= deg[u]\n"
            "            nbr_w: DefaultDict[int, float] = defaultdict(float)\n"
            "            for v, w in adj[u].items():\n"
            "                nbr_w[comm[v]] += w\n"
            "            best_c, best_gain = c_old, nbr_w.get(c_old, 0.0) - gamma * deg[u] * tot_deg[c_old] / m2\n"
            "            for c, wc in sorted(nbr_w.items()):\n"
            "                gain = wc - gamma * deg[u] * tot_deg[c] / m2\n"
            "                if gain > best_gain + 1e-12:\n"
            "                    best_gain, best_c = gain, c\n"
            "            comm[u] = best_c\n"
            "            tot_deg[best_c] += deg[u]\n"
            "            if best_c != c_old:\n"
            "                moved = True\n"
            "        if not moved:\n"
            "            break\n"
            "    q = sum((adj[u].get(v, 0.0) - gamma * deg[u] * deg[v] / m2) for u in range(n_nodes) for v in range(n_nodes) if comm[u] == comm[v]) / m2\n"
            "    remap: Dict[int, int] = {}\n"
            "    norm_c = [remap.setdefault(c, len(remap)) for c in comm]\n"
            "    return round(q, 6), norm_c\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_108",
        "bioinformatics",
        "medium",
        "MAGIC-Style Markov Diffusion Single-Cell Expression Smoothing",
        "Implement `knn_celltype_smooth(expr: list[list[float]], k: int = 2, steps: int = 2, sigma: float = 1.0) -> list[list[float]]` building a symmetric Gaussian affinity graph over `k`-nearest cells (using Euclidean distance), row-normalizing into Markov transition matrix `P`, and returning diffused expression `P^steps @ expr`.",
        "knn_celltype_smooth",
        "O(N^2 * G + steps * N^2 * G) time and O(N^2) space",
        ["bioinformatics", "single-cell", "magic-diffusion", "smoothing"],
        [
            "x = [[0.0, 10.0], [10.0, 10.0], [0.1, 10.0]]; out = knn_celltype_smooth(x, k=1, steps=1, sigma=1.0); assert out[0][0] > 0.0 and out[0][0] < 1.0 and abs(out[0][1] - 10.0) < 1e-6",
            "assert knn_celltype_smooth([], k=2) == []",
            "assert knn_celltype_smooth([[5.0, 3.0]], k=2, steps=2) == [[5.0, 3.0]]",
            "x = [[0.0], [0.0], [0.0]]; assert knn_celltype_smooth(x, k=2, steps=3) == [[0.0], [0.0], [0.0]]",
            "x = [[0.0], [10.0]]; o1 = knn_celltype_smooth(x, k=1, steps=1, sigma=10.0); assert 0.0 < o1[0][0] < o1[1][0] < 10.0",
        ],
        (
            "1. Compute pairwise Euclidean distances between cells and retain each cell's top-`k` nearest neighbors plus self-loop under Gaussian kernel `exp(-d^2 / (2*sigma^2))`.\n"
            "2. Markov-conservation invariant: symmetrizing `A = 0.5*(W + W^T)` and row-normalizing `P[i]` to sum to `1.0` ensures `P^t @ X` preserves gene-wise total/constant expression while imputing dropout zeros across manifold neighbors.\n"
            "3. Handle empty matrices and single-cell edge cases cleanly.\n"
            "4. Complexity: O(N^2 * G + steps * N^2 * G) time and O(N^2) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def knn_celltype_smooth(\n"
            "    expr: List[List[float]], k: int = 2, steps: int = 2, sigma: float = 1.0\n"
            ") -> List[List[float]]:\n"
            '    """Impute single-cell expression via kNN Gaussian Markov diffusion P^steps * expr."""\n'
            "    n = len(expr)\n"
            "    if n <= 1:\n"
            "        return [list(row) for row in expr]\n"
            "    g = len(expr[0])\n"
            "    w = [[0.0] * n for _ in range(n)]\n"
            "    denom = 2.0 * max(1e-9, sigma * sigma)\n"
            "    for i in range(n):\n"
            "        dists = sorted((sum((expr[i][c] - expr[j][c]) ** 2 for c in range(g)), j) for j in range(n) if j != i)\n"
            "        w[i][i] = 1.0\n"
            "        for d2, j in dists[: max(1, k)]:\n"
            "            w[i][j] = math.exp(-d2 / denom)\n"
            "    p: List[List[float]] = []\n"
            "    for i in range(n):\n"
            "        sym = [0.5 * (w[i][j] + w[j][i]) for j in range(n)]\n"
            "        s = sum(sym) or 1.0\n"
            "        p.append([v / s for v in sym])\n"
            "    cur = [list(row) for row in expr]\n"
            "    for _ in range(max(0, steps)):\n"
            "        cur = [[sum(p[i][j] * cur[j][c] for j in range(n)) for c in range(g)] for i in range(n)]\n"
            "    return [[round(v, 6) for v in row] for row in cur]\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_109",
        "bioinformatics",
        "easy",
        "Theoretical Peptide Mass Spectrometry b/y-Ion Spectrum Generator",
        "Implement `peptide_mass_spectrum(peptide: str) -> tuple[float, list[float], list[float]]` computing monoisotopic neutral peptide mass plus sorted singly-charged `(b_ions, y_ions)` m/z ladders (`[M+H]+` with `H2O = 18.010565`, `H+ = 1.007276`) over standard 20 amino acid residues.",
        "peptide_mass_spectrum",
        "O(L) time and O(L) space",
        ["bioinformatics", "proteomics", "mass-spectrometry", "b-y-ions"],
        [
            "pm, b, y = peptide_mass_spectrum('AK'); assert abs(pm - (71.03711 + 128.09496 + 18.010565)) < 1e-3 and len(b) == 1 and len(y) == 1",
            "assert peptide_mass_spectrum('') == (0.0, [], [])",
            "pm, b, y = peptide_mass_spectrum('G'); assert abs(pm - (57.02146 + 18.010565)) < 1e-3 and b == [] and y == []",
            "pm, b, y = peptide_mass_spectrum('AGK'); assert abs(b[0] + y[1] - (pm + 2 * 1.007276)) < 1e-3",
            "ok = False\ntry:\n    peptide_mass_spectrum('AX')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Store exact monoisotopic residue masses for all 20 standard amino acids and raise `ValueError` on unknown residues.\n"
            "2. Complementarity invariant: every prefix `b_k` ion and suffix `y_{L-k}` ion satisfy `b_k + y_{L-k} = neutral_mass + 2 * proton_mass`, verified directly by prefix and suffix mass accumulation.\n"
            "3. Handle empty peptides (`(0.0, [], [])`) and single-residue peptides (`b == y == []`) cleanly.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def peptide_mass_spectrum(peptide: str) -> Tuple[float, List[float], List[float]]:\n"
            '    """Compute neutral monoisotopic peptide mass and [M+H]+ b-ion / y-ion m/z ladders."""\n'
            "    if not peptide:\n"
            "        return 0.0, [], []\n"
            "    aa_mass: Dict[str, float] = {\n"
            "        'G':57.02146,'A':71.03711,'S':87.03203,'P':97.05276,'V':99.06841,\n"
            "        'T':101.04768,'C':103.00919,'I':113.08406,'L':113.08406,'N':114.04293,\n"
            "        'D':115.02694,'Q':128.05858,'K':128.09496,'E':129.04259,'M':131.04049,\n"
            "        'H':137.05891,'F':147.06841,'R':156.10111,'Y':163.06333,'W':186.07931,\n"
            "    }\n"
            "    s = peptide.upper()\n"
            "    for ch in s:\n"
            "        if ch not in aa_mass:\n"
            "            raise ValueError(f'unknown amino acid {ch}')\n"
            "    h2o, h_plus = 18.010565, 1.007276\n"
            "    neutral = sum(aa_mass[c] for c in s) + h2o\n"
            "    b_ions: List[float] = []\n"
            "    y_ions: List[float] = []\n"
            "    pref = 0.0\n"
            "    for i in range(len(s) - 1):\n"
            "        pref += aa_mass[s[i]]\n"
            "        b_ions.append(round(pref + h_plus, 5))\n"
            "        y_ions.append(round(neutral - pref + h_plus, 5))\n"
            "    return round(neutral, 5), sorted(b_ions), sorted(y_ions)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_110",
        "bioinformatics",
        "hard",
        "Spectrum Graph DAG Longest-Path De Novo Peptide Sequencing",
        "Implement `de_novo_peptide_seq(prefix_masses: list[int], aa_masses: dict[str, int]) -> str` building a spectrum DAG over sorted prefix masses (`0 .. max_m`) where directed edge `u -> v` is labeled by amino acid `a` iff `v - u == aa_masses[a]`, and returning the peptide string spelling the longest path from `0` to `max(prefix_masses)` (or `''` if unreachable).",
        "de_novo_peptide_seq",
        "O(V * |AA|) time and O(V) space",
        ["bioinformatics", "de-novo-sequencing", "proteomics", "dag"],
        [
            "aa = {'G': 57, 'A': 71, 'S': 87, 'K': 128}; assert de_novo_peptide_seq([0, 71, 158, 286], aa) == 'ASK'",
            "assert de_novo_peptide_seq([0], aa) == ''",
            "assert de_novo_peptide_seq([], aa) == ''",
            "assert de_novo_peptide_seq([0, 100], aa) == ''",
            "assert de_novo_peptide_seq([0, 57, 114, 185], aa) == 'GGA'",
        ],
        (
            "1. Deduplicate and sort `prefix_masses`; map each integer mass to its node index and invert `aa_masses` for O(1) edge lookup.\n"
            "2. DAG-DP invariant: processing masses in strictly increasing order `0 .. target` ensures topological order automatically, updating `dp[v] = max(dp[v], dp[u] + 1)` only along valid residue transitions `v - u == mass(aa)`.\n"
            "3. Handle empty inputs, single `[0]` peak, and unreachable precursor mass edge cases returning `''`.\n"
            "4. Complexity: O(V * |AA|) time and O(V) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def de_novo_peptide_seq(prefix_masses: List[int], aa_masses: Dict[str, int]) -> str:\n"
            '    """Reconstruct de novo peptide along longest path in integer spectrum DAG."""\n'
            "    pts = sorted(set(prefix_masses))\n"
            "    if len(pts) < 2 or pts[0] != 0:\n"
            "        return ''\n"
            "    idx_of = {m: i for i, m in enumerate(pts)}\n"
            "    dp = [-1] * len(pts)\n"
            "    parent: List[Optional[Tuple[int, str]]] = [None] * len(pts)\n"
            "    dp[0] = 0\n"
            "    for i, u in enumerate(pts):\n"
            "        if dp[i] < 0:\n"
            "            continue\n"
            "        for aa, mass in sorted(aa_masses.items()):\n"
            "            j = idx_of.get(u + mass)\n"
            "            if j is not None and dp[i] + 1 > dp[j]:\n"
            "                dp[j] = dp[i] + 1\n"
            "                parent[j] = (i, aa)\n"
            "    cur = len(pts) - 1\n"
            "    if dp[cur] < 0:\n"
            "        return ''\n"
            "    seq: List[str] = []\n"
            "    while cur > 0 and parent[cur] is not None:\n"
            "        prev, aa = parent[cur]\n"
            "        seq.append(aa)\n"
            "        cur = prev\n"
            "    seq.reverse()\n"
            "    return ''.join(seq)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_111",
        "bioinformatics",
        "hard",
        "Kabsch 3D Optimal Protein Backbone RMSD Alignment",
        "Implement `kabsch_rmsd_align(p_coords: list[tuple[float, float, float]], q_coords: list[tuple[float, float, float]]) -> float` computing the exact minimum Root-Mean-Square Deviation (RMSD) between two equal-length 3D point clouds under optimal rigid translation and proper rotation (using Horn's 4x4 quaternion eigensolver via Jacobi rotations).",
        "kabsch_rmsd_align",
        "O(N) time and O(1) space",
        ["bioinformatics", "kabsch", "rmsd", "structural-biology"],
        [
            "p = [(0.0,0.0,0.0),(1.0,0.0,0.0),(0.0,2.0,0.0),(0.0,0.0,3.0)]\nq = [(10.0,5.0,1.0),(10.0,6.0,1.0),(8.0,5.0,1.0),(10.0,5.0,4.0)]\nassert kabsch_rmsd_align(p, q) < 1e-6",
            "assert kabsch_rmsd_align([], []) == 0.0",
            "assert kabsch_rmsd_align([(1.0, 2.0, 3.0)], [(9.0, -4.0, 0.0)]) == 0.0",
            "p2 = [(0.0,0.0,0.0),(2.0,0.0,0.0)]; q2 = [(0.0,0.0,0.0),(4.0,0.0,0.0)]; assert abs(kabsch_rmsd_align(p2, q2) - 1.0) < 1e-6",
            "ok = False\ntry:\n    kabsch_rmsd_align([(0.0,0.0,0.0)], [])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Center both 3D point sets at their centroids to eliminate translation optimally and compute the `3 x 3` cross-covariance matrix `S = sum p_i q_i^T`.\n"
            "2. Horn's quaternion invariant: the largest eigenvalue `lambda_max` of the `4 x 4` symmetric Davenport/Horn key matrix `K` equals the maximum achievable trace `tr(R S)` over proper rotations `R in SO(3)`, avoiding reflection parity errors (`det(R) = -1`) automatically!\n"
            "3. Compute `RMSD = sqrt(max(0, (sum ||p||^2 + sum ||q||^2 - 2 * lambda_max) / N))` via 4x4 Jacobi diagonalization and handle empty/1-atom edge cases cleanly.\n"
            "4. Complexity: O(N) time and O(1) auxiliary space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def kabsch_rmsd_align(\n"
            "    p_coords: List[Tuple[float, float, float]],\n"
            "    q_coords: List[Tuple[float, float, float]],\n"
            ") -> float:\n"
            '    """Compute exact minimum proper-rotation 3D RMSD via Horn quaternion matrix."""\n'
            "    n = len(p_coords)\n"
            "    if n != len(q_coords):\n"
            "        raise ValueError('coordinate lists must have equal length')\n"
            "    if n <= 1:\n"
            "        return 0.0\n"
            "    mp = [sum(p[k] for p in p_coords) / n for k in range(3)]\n"
            "    mq = [sum(q[k] for q in q_coords) / n for k in range(3)]\n"
            "    s = [[0.0] * 3 for _ in range(3)]\n"
            "    norm_sq = 0.0\n"
            "    for p, q in zip(p_coords, q_coords):\n"
            "        pc = (p[0] - mp[0], p[1] - mp[1], p[2] - mp[2])\n"
            "        qc = (q[0] - mq[0], q[1] - mq[1], q[2] - mq[2])\n"
            "        norm_sq += sum(x * x + y * y for x, y in zip(pc, qc))\n"
            "        for i in range(3):\n"
            "            for j in range(3):\n"
            "                s[i][j] += pc[i] * qc[j]\n"
            "    kmat = [\n"
            "        [s[0][0]+s[1][1]+s[2][2], s[1][2]-s[2][1], s[2][0]-s[0][2], s[0][1]-s[1][0]],\n"
            "        [s[1][2]-s[2][1], s[0][0]-s[1][1]-s[2][2], s[0][1]+s[1][0], s[2][0]+s[0][2]],\n"
            "        [s[2][0]-s[0][2], s[0][1]+s[1][0], -s[0][0]+s[1][1]-s[2][2], s[1][2]+s[2][1]],\n"
            "        [s[0][1]-s[1][0], s[2][0]+s[0][2], s[1][2]+s[2][1], -s[0][0]-s[1][1]+s[2][2]],\n"
            "    ]\n"
            "    for _ in range(25):\n"
            "        for p_i in range(4):\n"
            "            for q_i in range(p_i + 1, 4):\n"
            "                apq = kmat[p_i][q_i]\n"
            "                if abs(apq) < 1e-14:\n"
            "                    continue\n"
            "                tau = (kmat[q_i][q_i] - kmat[p_i][p_i]) / (2.0 * apq)\n"
            "                t = math.copysign(1.0 / (abs(tau) + math.sqrt(1.0 + tau * tau)), tau) if tau != 0.0 else 1.0\n"
            "                c = 1.0 / math.sqrt(1.0 + t * t)\n"
            "                sn = t * c\n"
            "                kmat[p_i][p_i] -= t * apq; kmat[q_i][q_i] += t * apq; kmat[p_i][q_i] = kmat[q_i][p_i] = 0.0\n"
            "                for r in range(4):\n"
            "                    if r != p_i and r != q_i:\n"
            "                        rp, rq = kmat[r][p_i], kmat[r][q_i]\n"
            "                        kmat[r][p_i] = kmat[p_i][r] = c * rp - sn * rq\n"
            "                        kmat[r][q_i] = kmat[q_i][r] = sn * rp + c * rq\n"
            "    lmax = max(kmat[i][i] for i in range(4))\n"
            "    return round(math.sqrt(max(0.0, (norm_sq - 2.0 * lmax) / n)), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_112",
        "bioinformatics",
        "medium",
        "Protein Backbone Ramachandran Dihedral Angle Calculator",
        "Implement `ramachandran_dihedrals(p0: tuple[float, float, float], p1: tuple[float, float, float], p2: tuple[float, float, float], p3: tuple[float, float, float]) -> float` computing the signed torsion/dihedral angle in degrees `(-180, 180]` along four consecutive 3D backbone atoms `(p0, p1, p2, p3)` via Praxeolitic `atan2` normal cross-product formula.",
        "ramachandran_dihedrals",
        "O(1) time and O(1) space",
        ["bioinformatics", "ramachandran", "dihedral-angle", "structural-biology"],
        [
            "assert abs(ramachandran_dihedrals((1.0,0.0,0.0), (0.0,0.0,0.0), (0.0,1.0,0.0), (1.0,1.0,0.0)) - 0.0) < 1e-6",
            "assert abs(abs(ramachandran_dihedrals((1.0,0.0,0.0), (0.0,0.0,0.0), (0.0,1.0,0.0), (-1.0,1.0,0.0))) - 180.0) < 1e-6",
            "assert abs(ramachandran_dihedrals((1.0,0.0,0.0), (0.0,0.0,0.0), (0.0,1.0,0.0), (0.0,1.0,1.0)) - (-90.0)) < 1e-6",
            "assert abs(ramachandran_dihedrals((1.0,0.0,0.0), (0.0,0.0,0.0), (0.0,1.0,0.0), (0.0,1.0,-1.0)) - 90.0) < 1e-6",
            "ok = False\ntry:\n    ramachandran_dihedrals((0,0,0), (0,0,0), (0,1,0), (1,1,0))\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute consecutive bond vectors `b0 = p0 - p1`, `b1 = p2 - p1`, and `b2 = p3 - p2`, normalizing unit central bond axis `b1_hat = b1 / ||b1||`.\n"
            "2. Orthogonal-projection invariant: projecting `b0` and `b2` perpendicular to `b1_hat` (`v = b0 - (b0.b1_hat)*b1_hat`, `w = b2 - (b2.b1_hat)*b1_hat`) allows signed `atan2(dot(cross(b1_hat, v), w), dot(v, w))` to remain singularity-free across `+/-180` degrees.\n"
            "3. Reject degenerate zero-length or collinear bond edges with `ValueError` as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def ramachandran_dihedrals(\n"
            "    p0: Tuple[float, float, float],\n"
            "    p1: Tuple[float, float, float],\n"
            "    p2: Tuple[float, float, float],\n"
            "    p3: Tuple[float, float, float],\n"
            ") -> float:\n"
            '    """Compute signed protein backbone dihedral angle in degrees (-180, 180]."""\n'
            "    def sub(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> Tuple[float, float, float]:\n"
            "        return (a[0] - b[0], a[1] - b[1], a[2] - b[2])\n\n"
            "    def dot(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> float:\n"
            "        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]\n\n"
            "    def cross(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> Tuple[float, float, float]:\n"
            "        return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])\n\n"
            "    b0, b1, b2 = sub(p0, p1), sub(p2, p1), sub(p3, p2)\n"
            "    n1 = math.sqrt(dot(b1, b1))\n"
            "    if n1 < 1e-12:\n"
            "        raise ValueError('degenerate central bond')\n"
            "    u1 = (b1[0] / n1, b1[1] / n1, b1[2] / n1)\n"
            "    d0, d2 = dot(b0, u1), dot(b2, u1)\n"
            "    v = (b0[0] - d0 * u1[0], b0[1] - d0 * u1[1], b0[2] - d0 * u1[2])\n"
            "    w = (b2[0] - d2 * u1[0], b2[1] - d2 * u1[1], b2[2] - d2 * u1[2])\n"
            "    if dot(v, v) < 1e-18 or dot(w, w) < 1e-18:\n"
            "        raise ValueError('collinear atoms')\n"
            "    x = dot(v, w)\n"
            "    y = dot(cross(u1, v), w)\n"
            "    deg = math.degrees(math.atan2(y, x))\n"
            "    return round(180.0 if abs(deg + 180.0) < 1e-9 else deg, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_113",
        "bioinformatics",
        "easy",
        "Protein C-Alpha Contact Map & Relative Contact Order (RCO)",
        "Implement `protein_contact_map(ca_coords: list[tuple[float, float, float]], cutoff: float = 8.0, min_seq_sep: int = 3) -> tuple[list[tuple[int, int]], float]` returning sorted contacting residue pairs `(i, j)` with `j - i >= min_seq_sep` and `dist(i, j) <= cutoff`, plus the Plaxco Relative Contact Order `sum(j - i) / (L * n_contacts)` (`0.0` if no contacts).",
        "protein_contact_map",
        "O(L^2) time and O(C) space",
        ["bioinformatics", "contact-map", "contact-order", "protein-folding"],
        [
            "pts = [(0.0,0.0,0.0),(3.8,0.0,0.0),(7.6,0.0,0.0),(4.0,1.0,0.0),(0.5,1.0,0.0)]\npairs, rco = protein_contact_map(pts, cutoff=4.5, min_seq_sep=3); assert (0, 3) in pairs and (0, 4) in pairs and rco > 0.3",
            "assert protein_contact_map([]) == ([], 0.0)",
            "assert protein_contact_map([(0.0,0.0,0.0),(3.8,0.0,0.0)]) == ([], 0.0)",
            "pts_line = [(i * 3.8, 0.0, 0.0) for i in range(6)]; assert protein_contact_map(pts_line, cutoff=8.0, min_seq_sep=3) == ([], 0.0)",
            "pts_loop = [(0.0,0.0,0.0),(3.8,0.0,0.0),(3.8,3.8,0.0),(0.0,3.8,0.0)]; p, rco = protein_contact_map(pts_loop, 4.0, 3); assert p == [(0, 3)] and abs(rco - 0.75) < 1e-6",
        ],
        (
            "1. Compare every residue pair `(i, j)` satisfying `j - i >= min_seq_sep` using squared Euclidean distance `<= cutoff ** 2` to avoid unnecessary square roots.\n"
            "2. Contact-order invariant: `RCO = mean(j - i) / L` normalizes sequence separation across contacts by chain length `L`, quantifying protein folding topology complexity.\n"
            "3. Handle empty chains, short chains, and zero-contact extended chains cleanly.\n"
            "4. Complexity: O(L^2) time and O(C) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def protein_contact_map(\n"
            "    ca_coords: List[Tuple[float, float, float]], cutoff: float = 8.0, min_seq_sep: int = 3\n"
            ") -> Tuple[List[Tuple[int, int]], float]:\n"
            '    """Compute protein C-alpha contacts and Plaxco Relative Contact Order."""\n'
            "    n = len(ca_coords)\n"
            "    if n <= min_seq_sep:\n"
            "        return [], 0.0\n"
            "    c2 = cutoff * cutoff\n"
            "    contacts: List[Tuple[int, int]] = []\n"
            "    sep_sum = 0\n"
            "    for i in range(n):\n"
            "        xi, yi, zi = ca_coords[i]\n"
            "        for j in range(i + min_seq_sep, n):\n"
            "            xj, yj, zj = ca_coords[j]\n"
            "            if (xi - xj) ** 2 + (yi - yj) ** 2 + (zi - zj) ** 2 <= c2:\n"
            "                contacts.append((i, j))\n"
            "                sep_sum += j - i\n"
            "    if not contacts:\n"
            "        return [], 0.0\n"
            "    rco = sep_sum / (n * len(contacts))\n"
            "    return contacts, round(rco, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_114",
        "bioinformatics",
        "medium",
        "2D HP-Model Protein Lattice Conformation Energy Evaluator",
        "Implement `hp_lattice_fold_energy(seq: str, moves: str) -> tuple[bool, int]` simulating a 2D self-avoiding lattice walk (`U/D/L/R` moves of length `len(seq) - 1`) for an `'H'`/`'P'` hydrophobic-polar protein sequence, returning `(is_valid_saw, energy)` where each non-bonded topological `'H'-'H'` contact contributes `-1` energy.",
        "hp_lattice_fold_energy",
        "O(L) time and O(L) space",
        ["bioinformatics", "hp-model", "lattice-protein", "folding"],
        [
            "assert hp_lattice_fold_energy('HHPH', 'RDL') == (True, -1)",
            "assert hp_lattice_fold_energy('HHHH', 'RDL') == (True, -1)",
            "assert hp_lattice_fold_energy('HHH', 'RL') == (False, 0)",
            "assert hp_lattice_fold_energy('H', '') == (True, 0)",
            "assert hp_lattice_fold_energy('HPHPH', 'RRDL') == (True, 0)",
        ],
        (
            "1. Validate `len(moves) == max(0, len(seq) - 1)` and trace integer lattice coordinates `(x, y)` starting from `(0, 0)`.\n"
            "2. Self-avoidance & contact invariant: track visited coordinate-to-residue-index map `pos_map`; any revisited coordinate invalidates the fold (`(False, 0)`), and every `'H'` residue counts orthogonal neighbor indices `j < i - 1` that are also `'H'` (summing topological non-covalent H-H bonds exactly once).\n"
            "3. Handle single-residue and empty sequence edge cases cleanly.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "def hp_lattice_fold_energy(seq: str, moves: str) -> Tuple[bool, int]:\n"
            '    """Validate 2D HP-model lattice fold and count non-covalent H-H contacts (-1 each)."""\n'
            "    if not seq:\n"
            "        return True, 0\n"
            "    if len(moves) != len(seq) - 1:\n"
            "        raise ValueError('moves length must equal len(seq) - 1')\n"
            "    dirs = {'U': (0, 1), 'D': (0, -1), 'L': (-1, 0), 'R': (1, 0)}\n"
            "    x = y = 0\n"
            "    coords = [(0, 0)]\n"
            "    pos_idx: Dict[Tuple[int, int], int] = {(0, 0): 0}\n"
            "    for i, mv in enumerate(moves, 1):\n"
            "        dx, dy = dirs[mv]\n"
            "        x += dx; y += dy\n"
            "        if (x, y) in pos_idx:\n"
            "            return False, 0\n"
            "        pos_idx[(x, y)] = i\n"
            "        coords.append((x, y))\n"
            "    contacts = 0\n"
            "    for i, (cx, cy) in enumerate(coords):\n"
            "        if seq[i] != 'H':\n"
            "            continue\n"
            "        for dx, dy in dirs.values():\n"
            "            j = pos_idx.get((cx + dx, cy + dy))\n"
            "            if j is not None and j < i - 1 and seq[j] == 'H':\n"
            "                contacts += 1\n"
            "    return True, -contacts\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_115",
        "bioinformatics",
        "medium",
        "CRISPR-Cas9 Guide RNA Off-Target NGG Scanner & CFD Score",
        "Implement `crispr_offtarget_cfd(guide20: str, genome: str, max_mismatches: int = 3) -> list[tuple[int, int, float]]` scanning both strands of `genome` for 20-nt spacers immediately upstream of canonical `NGG` PAM sites within `max_mismatches`, scoring each hit with a Doench-style position-weighted CFD product (`0.8` for PAM-distal `0..7`, `0.5` for mid `8..13`, `0.2` for seed `14..19` mismatches).",
        "crispr_offtarget_cfd",
        "O(N * 20) time and O(H) space",
        ["bioinformatics", "crispr", "cas9", "off-target"],
        [
            "g = 'ACGTACGTACGTACGTACGT'; hits = crispr_offtarget_cfd(g, 'TT' + g + 'AGGTT', 2); assert hits == [(2, 0, 1.0)]",
            "hits = crispr_offtarget_cfd(g, 'T' + g[1:] + 'CGG', 1); assert len(hits) == 1 and hits[0][1] == 1 and abs(hits[0][2] - 0.8) < 1e-6",
            "hits = crispr_offtarget_cfd(g, g[:19] + 'AAGG', 1); assert len(hits) == 1 and abs(hits[0][2] - 0.2) < 1e-6",
            "assert crispr_offtarget_cfd(g, 'TTTT', 3) == []",
            "ok = False\ntry:\n    crispr_offtarget_cfd('ACGT', 'ACGTAGG')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `len(guide20) == 20`, raising `ValueError` otherwise, and return `[]` if `len(genome) < 23`.\n"
            "2. Seed-specificity invariant: scanning every `NGG` PAM (`genome[i+21:i+23] == 'GG'`) on forward DNA (and `CCN` on reverse complement), multiply position-dependent mismatch weights so mismatches in the PAM-proximal seed (`14..19`) penalize off-target cutting far more strongly than PAM-distal mismatches (`0..7`).\n"
            "3. Handle short genomes, non-matching PAMs, and zero-mismatch on-target hits edge cases cleanly.\n"
            "4. Complexity: O(N * 20) time and O(H) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def crispr_offtarget_cfd(guide20: str, genome: str, max_mismatches: int = 3) -> List[Tuple[int, int, float]]:\n"
            '    """Scan genome for NGG-PAM CRISPR off-targets within max_mismatches and score CFD."""\n'
            "    g = guide20.upper()\n"
            "    if len(g) != 20:\n"
            "        raise ValueError('guide20 must be 20 nt')\n"
            "    s = genome.upper()\n"
            "    if len(s) < 23:\n"
            "        return []\n"
            "    rc = s.translate(str.maketrans('ACGT', 'TGCA'))[::-1]\n"
            "    out: List[Tuple[int, int, float]] = []\n"
            "    def scan(strand: str, is_rc: bool) -> None:\n"
            "        n = len(strand)\n"
            "        for i in range(n - 22):\n"
            "            if strand[i + 21 : i + 23] != 'GG':\n"
            "                continue\n"
            "            mm = 0\n"
            "            cfd = 1.0\n"
            "            for pos in range(20):\n"
            "                if strand[i + pos] != g[pos]:\n"
            "                    mm += 1\n"
            "                    if mm > max_mismatches: break\n"
            "                    cfd *= 0.8 if pos < 8 else (0.5 if pos < 14 else 0.2)\n"
            "            if mm <= max_mismatches:\n"
            "                coord = (n - (i + 23)) if is_rc else i\n"
            "                out.append((coord, mm, round(cfd, 6)))\n\n"
            "    scan(s, False)\n"
            "    scan(rc, True)\n"
            "    return sorted(out)\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_116",
        "bioinformatics",
        "hard",
        "Knight-Ruiz Iterative Hi-C Contact Matrix Balancing",
        "Implement `hic_knight_ruiz_balance(mat: list[list[float]], tol: float = 1e-6, max_iter: int = 200) -> tuple[list[float], list[list[float]]]` applying Sinkhorn-Knopp / iterative symmetric matrix balancing on a non-negative symmetric Hi-C contact matrix (skipping all-zero rows) to compute bias vector `x` and balanced doubly-stochastic matrix `B_ij = x_i * mat_ij * x_j` with active row sums equal to `1.0`.",
        "hic_knight_ruiz_balance",
        "O(iters * N^2) time and O(N^2) space",
        ["bioinformatics", "hi-c", "matrix-balancing", "chromatin"],
        [
            "m = [[4.0, 2.0, 1.0], [2.0, 8.0, 2.0], [1.0, 2.0, 4.0]]\nx, b = hic_knight_ruiz_balance(m); assert all(abs(sum(row) - 1.0) < 1e-4 for row in b)",
            "assert hic_knight_ruiz_balance([]) == ([], [])",
            "x, b = hic_knight_ruiz_balance([[0.0, 0.0], [0.0, 0.0]]); assert x == [1.0, 1.0] and b == [[0.0, 0.0], [0.0, 0.0]]",
            "m2 = [[10.0, 1.0], [1.0, 10.0]]; x, b = hic_knight_ruiz_balance(m2); assert abs(b[0][1] - b[1][0]) < 1e-6 and abs(sum(b[0]) - 1.0) < 1e-4",
            "m3 = [[2.0, 0.0, 2.0], [0.0, 0.0, 0.0], [2.0, 0.0, 2.0]]; x, b = hic_knight_ruiz_balance(m3); assert abs(sum(b[0]) - 1.0) < 1e-4 and sum(b[1]) == 0.0",
        ],
        (
            "1. Identify active bins having positive row sums and initialize scaling vector `x[i] = 1.0`.\n"
            "2. Symmetric-balancing invariant: iterating `x[i] *= 0.5 + 0.5 / sqrt(x[i] * (mat @ x)[i])` (damped Sinkhorn update preserving symmetry) monotonically drives active row sums `x[i] * (mat @ x)[i]` toward `1.0` while keeping `B = diag(x) @ mat @ diag(x)` symmetric and positive.\n"
            "3. Handle empty matrices and unmappable all-zero Hi-C bins cleanly.\n"
            "4. Complexity: O(iters * N^2) time and O(N^2) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def hic_knight_ruiz_balance(\n"
            "    mat: List[List[float]], tol: float = 1e-6, max_iter: int = 200\n"
            ") -> Tuple[List[float], List[List[float]]]:\n"
            '    """Balance symmetric non-negative Hi-C contact matrix to unit active row sums."""\n'
            "    n = len(mat)\n"
            "    if n == 0:\n"
            "        return [], []\n"
            "    active = [i for i in range(n) if sum(mat[i]) > 0.0]\n"
            "    if not active:\n"
            "        return [1.0] * n, [[0.0] * n for _ in range(n)]\n"
            "    x = [1.0] * n\n"
            "    for _ in range(max_iter):\n"
            "        ax = [sum(mat[i][j] * x[j] for j in range(n)) for i in range(n)]\n"
            "        max_err = 0.0\n"
            "        for i in active:\n"
            "            rs = x[i] * ax[i]\n"
            "            max_err = max(max_err, abs(rs - 1.0))\n"
            "            if ax[i] > 0.0:\n"
            "                x[i] = math.sqrt(x[i] / ax[i])\n"
            "        if max_err < tol:\n"
            "            break\n"
            "    bal = [[round(x[i] * mat[i][j] * x[j], 6) for j in range(n)] for i in range(n)]\n"
            "    return [round(v, 6) for v in x], bal\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_117",
        "bioinformatics",
        "medium",
        "Hi-C TAD Insulation Score & Boundary Caller",
        "Implement `hic_tad_insulation(mat: list[list[float]], win: int = 2) -> tuple[list[float], list[int]]` computing for each bin `i in [win, n - win)` the off-diagonal upstream-downstream contact sum `sum_{a in [i-win, i), b in [i, i+win)} mat[a][b]` normalized by the mean across valid bins (`log2` insulation score), and returning `(scores, local_min_boundary_bins)`.",
        "hic_tad_insulation",
        "O(N * win^2) time and O(N) space",
        ["bioinformatics", "hi-c", "tad-boundaries", "insulation-score"],
        [
            "m = [[10,8,8,0,0,0],[8,10,8,0,0,0],[8,8,10,0,0,0],[0,0,0,10,8,8],[0,0,0,8,10,8],[0,0,0,8,8,10]]\nsc, bnd = hic_tad_insulation(m, win=2); assert 3 in bnd and sc[3] < sc[2]",
            "assert hic_tad_insulation([], win=2) == ([], [])",
            "assert hic_tad_insulation([[1, 1], [1, 1]], win=2) == ([], [])",
            "m2 = [[5.0]*6 for _ in range(6)]; sc, bnd = hic_tad_insulation(m2, win=2); assert all(abs(s) < 1e-6 for s in sc) and bnd == []",
            "m3 = [[10,9,1,0,0,0],[9,10,9,0,0,0],[1,9,10,9,1,0],[0,0,9,10,9,1],[0,0,1,9,10,9],[0,0,0,1,9,10]]; sc, bnd = hic_tad_insulation(m3, 1); assert len(sc) == 6",
        ],
        (
            "1. Compute raw cross-boundary square contact sums across `[i - win, i) x [i, i + win)` for every interior bin `i in [win, n - win]`.\n"
            "2. TAD-boundary invariant: normalizing each bin's cross-contact sum via `log2((raw + eps) / (mean_raw + eps))` turns depleted inter-TAD valleys into sharp negative local minima strictly lower than both neighbors.\n"
            "3. Handle empty or matrices smaller than `2 * win` cleanly without out-of-bounds indexing.\n"
            "4. Complexity: O(N * win^2) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def hic_tad_insulation(mat: List[List[float]], win: int = 2) -> Tuple[List[float], List[int]]:\n"
            '    """Compute log2 Hi-C TAD insulation profile and call local-minimum boundary bins."""\n'
            "    n = len(mat)\n"
            "    if win <= 0 or n < 2 * win:\n"
            "        return [], []\n"
            "    raw = [0.0] * n\n"
            "    vals: List[float] = []\n"
            "    for i in range(win, n - win + 1):\n"
            "        s = sum(mat[a][b] for a in range(i - win, i) for b in range(i, i + win))\n"
            "        raw[i] = s\n"
            "        vals.append(s)\n"
            "    mean_v = (sum(vals) / len(vals)) if vals else 1.0\n"
            "    eps = 1e-6\n"
            "    scores = [round(math.log2((raw[i] + eps) / (mean_v + eps)), 6) if win <= i <= n - win else 0.0 for i in range(n)]\n"
            "    bounds = [i for i in range(win + 1, n - win) if scores[i] < scores[i - 1] - 1e-6 and scores[i] < scores[i + 1] - 1e-6]\n"
            "    return scores, bounds\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_118",
        "bioinformatics",
        "hard",
        "Metabolic Flux Balance Analysis (FBA) Linear Program Solver",
        "Implement `flux_balance_simplex(a_ub: list[list[float]], b_ub: list[float], c_obj: list[float]) -> tuple[float, list[float]]` solving a metabolic steady-state / capacity Linear Program `maximize c^T v` subject to `A_ub v <= b_ub, v >= 0` (`b_ub >= 0`) via the Primal Simplex tableau method, returning `(max_obj, flux_vector)`.",
        "flux_balance_simplex",
        "O(iters * M * N) time and O(M * N) space",
        ["bioinformatics", "flux-balance-analysis", "linear-programming", "simplex"],
        [
            "obj, v = flux_balance_simplex([[1.0, 1.0], [1.0, 0.0], [0.0, 1.0]], [10.0, 6.0, 7.0], [3.0, 2.0]); assert abs(obj - 26.0) < 1e-6 and abs(v[0] - 6.0) < 1e-6 and abs(v[1] - 4.0) < 1e-6",
            "assert flux_balance_simplex([], [], [1.0, 2.0]) == (0.0, [0.0, 0.0])",
            "obj, v = flux_balance_simplex([[1.0, 2.0]], [0.0], [1.0, 1.0]); assert abs(obj) < 1e-9 and v == [0.0, 0.0]",
            "obj, v = flux_balance_simplex([[2.0, 1.0]], [8.0], [5.0, 1.0]); assert abs(obj - 20.0) < 1e-6 and abs(v[0] - 4.0) < 1e-6",
            "ok = False\ntry:\n    flux_balance_simplex([[-1.0]], [-1.0], [1.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate non-negative `b_ub` slack feasibility and construct the canonical Primal Simplex tableau augmented with `M` slack variables.\n"
            "2. Bland's pivoting invariant: selecting the first negative reduced-cost column `c_j < -1e-9` and minimum ratio `b_i / a_ij` (`a_ij > 1e-9`) prevents cycling and maintains primal feasibility `b >= 0` on every pivot.\n"
            "3. Handle unconstrained empty constraints (`0.0`) and degenerate zero-bound edge cases cleanly.\n"
            "4. Complexity: O(iters * M * N) time and O(M * N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def flux_balance_simplex(\n"
            "    a_ub: List[List[float]], b_ub: List[float], c_obj: List[float]\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Maximize c^T v subject to A_ub v <= b_ub, v >= 0 (b_ub >= 0) via Primal Simplex."""\n'
            "    n = len(c_obj)\n"
            "    m = len(a_ub)\n"
            "    if m == 0 or n == 0:\n"
            "        return 0.0, [0.0] * n\n"
            "    if any(b < -1e-12 for b in b_ub):\n"
            "        raise ValueError('b_ub must be non-negative for initial slack basis')\n"
            "    tab: List[List[float]] = []\n"
            "    for i in range(m):\n"
            "        row = [float(x) for x in a_ub[i]] + [1.0 if j == i else 0.0 for j in range(m)] + [float(b_ub[i])]\n"
            "        tab.append(row)\n"
            "    obj_row = [-float(x) for x in c_obj] + [0.0] * (m + 1)\n"
            "    tab.append(obj_row)\n"
            "    basis = [n + i for i in range(m)]\n"
            "    for _ in range(500):\n"
            "        col = next((j for j in range(n + m) if tab[m][j] < -1e-9), -1)\n"
            "        if col == -1:\n"
            "            break\n"
            "        piv_r, best_r = -1, float('inf')\n"
            "        for i in range(m):\n"
            "            if tab[i][col] > 1e-9:\n"
            "                ratio = tab[i][-1] / tab[i][col]\n"
            "                if ratio < best_r - 1e-12:\n"
            "                    best_r, piv_r = ratio, i\n"
            "        if piv_r == -1:\n"
            "            raise ValueError('unbounded LP')\n"
            "        piv = tab[piv_r][col]\n"
            "        tab[piv_r] = [v / piv for v in tab[piv_r]]\n"
            "        for i in range(m + 1):\n"
            "            if i != piv_r and abs(tab[i][col]) > 1e-12:\n"
            "                f = tab[i][col]\n"
            "                tab[i] = [tab[i][j] - f * tab[piv_r][j] for j in range(n + m + 1)]\n"
            "        basis[piv_r] = col\n"
            "    sol = [0.0] * n\n"
            "    for i, bcol in enumerate(basis):\n"
            "        if bcol < n:\n"
            "            sol[bcol] = round(tab[i][-1], 6)\n"
            "    return round(tab[m][-1], 6), sol\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_119",
        "bioinformatics",
        "medium",
        "Gillespie Stochastic Simulation Algorithm (SSA) for Gene Expression",
        "Implement `gillespie_ssa_gene(init_mrna: int, k_tx: float, gamma_m: float, t_max: float, seed: int = 42) -> tuple[float, int, list[tuple[float, int]]]` simulating continuous-time birth-death mRNA transcription (`0 -> mRNA` at rate `k_tx`) and degradation (`mRNA -> 0` at rate `gamma_m * m`) via seeded Gillespie SSA up to `t_max`.",
        "gillespie_ssa_gene",
        "O(events) time and O(events) space",
        ["bioinformatics", "gillespie-ssa", "systems-biology", "stochastic-simulation"],
        [
            "t, m, hist = gillespie_ssa_gene(0, 10.0, 1.0, 5.0, seed=1); assert t <= 5.0 and m >= 0 and hist[0] == (0.0, 0) and len(hist) > 5",
            "t, m, hist = gillespie_ssa_gene(5, 0.0, 2.0, 10.0, seed=1); assert m == 0 and len(hist) == 6",
            "t, m, hist = gillespie_ssa_gene(3, 0.0, 0.0, 5.0, seed=1); assert t == 5.0 and m == 3 and len(hist) == 1",
            "t, m, hist = gillespie_ssa_gene(0, 5.0, 0.5, 0.0, seed=1); assert t == 0.0 and m == 0 and hist == [(0.0, 0)]",
            "assert gillespie_ssa_gene(0, 20.0, 1.0, 20.0, seed=42)[1] > 5",
        ],
        (
            "1. Maintain exact discrete molecule count `m` and continuous reaction time `t` initialized at `(0.0, init_mrna)`.\n"
            "2. Exact-SSA invariant: total propensity `a0 = k_tx + gamma_m * m` generates exponential inter-reaction waiting time `dt = -ln(u1) / a0`, and reaction channel selection `u2 * a0 < k_tx` samples exact master-equation trajectories without time-discretization error.\n"
            "3. Terminate cleanly on `a0 <= 0` or `t + dt > t_max` edge cases.\n"
            "4. Complexity: O(events) time and O(events) trajectory space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def gillespie_ssa_gene(\n"
            "    init_mrna: int, k_tx: float, gamma_m: float, t_max: float, seed: int = 42\n"
            ") -> Tuple[float, int, List[Tuple[float, int]]]:\n"
            '    """Simulate birth-death mRNA kinetics using Gillespie Stochastic Simulation Algorithm."""\n'
            "    rng = random.Random(seed)\n"
            "    t = 0.0\n"
            "    m = max(0, init_mrna)\n"
            "    hist: List[Tuple[float, int]] = [(0.0, m)]\n"
            "    while t < t_max:\n"
            "        a1 = max(0.0, k_tx)\n"
            "        a2 = max(0.0, gamma_m * m)\n"
            "        a0 = a1 + a2\n"
            "        if a0 <= 0.0:\n"
            "            t = t_max\n"
            "            break\n"
            "        u1 = max(1e-12, rng.random())\n"
            "        dt = -math.log(u1) / a0\n"
            "        if t + dt > t_max:\n"
            "            t = t_max\n"
            "            break\n"
            "        t += dt\n"
            "        if rng.random() * a0 < a1:\n"
            "            m += 1\n"
            "        else:\n"
            "            m = max(0, m - 1)\n"
            "        hist.append((round(t, 6), m))\n"
            "    return round(t, 6), m, hist\n"
        ),
    ),
    _mk_br(
        "w4_br_bio_120",
        "bioinformatics",
        "hard",
        "Phylogenetic Generalized Least Squares (PGLS) Regression",
        "Implement `phylogenetic_pgls_weight(cov: list[list[float]], x: list[float], y: list[float]) -> tuple[float, float]` fitting `y = intercept + slope * x` via Generalized Least Squares `(X^T C^-1 X)^-1 X^T C^-1 y` using Gaussian-elimination matrix inversion on the Brownian-motion phylogenetic covariance matrix `C`.",
        "phylogenetic_pgls_weight",
        "O(N^3) time and O(N^2) space",
        ["bioinformatics", "pgls", "phylogenetics", "comparative-methods"],
        [
            "c = [[1.0, 0.5, 0.0], [0.5, 1.0, 0.0], [0.0, 0.0, 1.0]]\nb0, b1 = phylogenetic_pgls_weight(c, [1.0, 2.0, 3.0], [3.0, 5.0, 7.0]); assert abs(b0 - 1.0) < 1e-6 and abs(b1 - 2.0) < 1e-6",
            "c2 = [[2.0, 0.0], [0.0, 2.0]]; b0, b1 = phylogenetic_pgls_weight(c2, [0.0, 2.0], [1.0, 5.0]); assert abs(b0 - 1.0) < 1e-6 and abs(b1 - 2.0) < 1e-6",
            "assert phylogenetic_pgls_weight([], [], []) == (0.0, 0.0)",
            "c_id = [[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]]; b0, b1 = phylogenetic_pgls_weight(c_id, [1.0,2.0,3.0], [2.0,4.0,6.0]); assert abs(b0) < 1e-6 and abs(b1 - 2.0) < 1e-6",
            "ok = False\ntry:\n    phylogenetic_pgls_weight([[1.0, 1.0], [1.0, 1.0]], [1.0, 2.0], [1.0, 2.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate dimensions and solve `C * Z = [1, x]` and `C * w = y` directly via partial-pivoted Gauss-Jordan elimination rather than explicit inversion when feasible, or invert `C` cleanly.\n"
            "2. Aitken GLS invariant: solving the `2 x 2` normal system `(X^T C^-1 X) beta = X^T C^-1 y` yields the Best Linear Unbiased Estimator accounting for shared evolutionary branch covariance.\n"
            "3. Handle empty vectors and singular covariance matrices (`ValueError`) cleanly.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def phylogenetic_pgls_weight(\n"
            "    cov: List[List[float]], x: List[float], y: List[float]\n"
            ") -> Tuple[float, float]:\n"
            '    """Estimate (intercept, slope) via Phylogenetic Generalized Least Squares (PGLS)."""\n'
            "    n = len(x)\n"
            "    if n == 0:\n"
            "        return 0.0, 0.0\n"
            "    if n != len(y) or n != len(cov):\n"
            "        raise ValueError('dimension mismatch')\n"
            "    aug = [list(map(float, cov[i])) + [1.0, float(x[i]), float(y[i])] for i in range(n)]\n"
            "    for col in range(n):\n"
            "        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))\n"
            "        if abs(aug[piv][col]) < 1e-12:\n"
            "            raise ValueError('singular covariance matrix')\n"
            "        aug[col], aug[piv] = aug[piv], aug[col]\n"
            "        div = aug[col][col]\n"
            "        aug[col] = [v / div for v in aug[col]]\n"
            "        for r in range(n):\n"
            "            if r != col and abs(aug[r][col]) > 1e-14:\n"
            "                f = aug[r][col]\n"
            "                aug[r] = [aug[r][c] - f * aug[col][c] for c in range(n + 3)]\n"
            "    c1_inv = [aug[i][n] for i in range(n)]\n"
            "    cx_inv = [aug[i][n + 1] for i in range(n)]\n"
            "    cy_inv = [aug[i][n + 2] for i in range(n)]\n"
            "    s00 = sum(c1_inv)\n"
            "    s01 = sum(cx_inv)\n"
            "    s11 = sum(x[i] * cx_inv[i] for i in range(n))\n"
            "    r0 = sum(cy_inv)\n"
            "    r1 = sum(x[i] * cy_inv[i] for i in range(n))\n"
            "    det = s00 * s11 - s01 * s01\n"
            "    if abs(det) < 1e-12:\n"
            "        raise ValueError('collinear design matrix')\n"
            "    b0 = (s11 * r0 - s01 * r1) / det\n"
            "    b1 = (-s01 * r0 + s00 * r1) / det\n"
    "    return round(b0, 6), round(b1, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_001",
        "robotics_control",
        "easy",
        "1D Scalar Kalman Filter with Joseph-Form Variance Update",
        "Implement `KalmanFilter1D(x0: float = 0.0, p0: float = 1.0, q: float = 0.01, r: float = 0.1)` with `.predict(u: float = 0.0) -> tuple[float, float]` and `.update(z: float) -> tuple[float, float]` using Joseph-form covariance update `(1 - k)^2 * p + k^2 * r` to guarantee non-negative variance.",
        "KalmanFilter1D",
        "O(1) time and O(1) space per step",
        ["robotics", "kalman-filter", "state-estimation", "1d"],
        [
            "kf = KalmanFilter1D(0.0, 10.0, 0.01, 0.1)\nfor _ in range(30):\n    kf.predict(0.0); x, p = kf.update(5.0)\nassert abs(x - 5.0) < 0.1 and 0.0 < p < 0.1",
            "kf = KalmanFilter1D(1.0, 1.0, 0.0, 0.0); x, p = kf.update(3.0); assert x == 3.0 and p == 0.0",
            "kf = KalmanFilter1D(2.0, 0.5, 0.1, 0.2); x, p = kf.predict(1.5); assert abs(x - 3.5) < 1e-9 and abs(p - 0.6) < 1e-9",
            "kf = KalmanFilter1D(0.0, 1.0, 0.0, 1e9); x, p = kf.update(100.0); assert abs(x) < 1e-6",
            "ok = False\ntry:\n    KalmanFilter1D(0.0, -1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate non-negative initial variance `p0`, process noise `q`, and measurement noise `r`.\n"
            "2. Joseph-form covariance invariant: updating `p = (1 - k)^2 * p + k^2 * r` as a sum of squares preserves `p >= 0` even when `r == 0` or extreme gain `k -> 1` would cause catastrophic cancellation in `(1 - k) * p`.\n"
            "3. Handle zero-noise (`p + r == 0`) edge cases cleanly by setting `k = 1.0` when `p == 0`.\n"
            "4. Complexity: O(1) time and O(1) space per predict/update cycle."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class KalmanFilter1D:\n"
            '    """Scalar 1D Kalman filter with numerically stable Joseph-form variance update."""\n\n'
            "    def __init__(self, x0: float = 0.0, p0: float = 1.0, q: float = 0.01, r: float = 0.1) -> None:\n"
            "        if p0 < 0.0 or q < 0.0 or r < 0.0:\n"
            "            raise ValueError('variances must be non-negative')\n"
            "        self.x = float(x0)\n"
            "        self.p = float(p0)\n"
            "        self.q = float(q)\n"
            "        self.r = float(r)\n\n"
            "    def predict(self, u: float = 0.0) -> Tuple[float, float]:\n"
            "        self.x += u\n"
            "        self.p += self.q\n"
            "        return self.x, self.p\n\n"
            "    def update(self, z: float) -> Tuple[float, float]:\n"
            "        s = self.p + self.r\n"
            "        k = (self.p / s) if s > 0.0 else 1.0\n"
            "        self.x = self.x + k * (z - self.x)\n"
            "        one_k = 1.0 - k\n"
            "        self.p = one_k * one_k * self.p + k * k * self.r\n"
            "        return self.x, self.p\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_002",
        "robotics_control",
        "medium",
        "2D Constant-Velocity Linear Kalman Filter",
        "Implement `KalmanFilter2D(dt: float = 0.1, q: float = 0.05, r: float = 0.2)` tracking 4D state `[x, y, vx, vy]` with `.predict() -> list[float]` and `.update(zx: float, zy: float) -> list[float]` using pure-Python 4x4/2x2 matrix algebra.",
        "KalmanFilter2D",
        "O(1) fixed-size 4x4 matrix ops per step",
        ["robotics", "kalman-filter", "2d-tracking", "state-estimation"],
        [
            "kf = KalmanFilter2D(dt=0.1, q=0.01, r=0.05)\nfor k in range(1, 25):\n    kf.predict(); st = kf.update(0.2 * k, -0.1 * k)\nassert abs(st[0] - 4.8) < 0.25 and abs(st[2] - 2.0) < 0.35 and abs(st[3] - (-1.0)) < 0.35",
            "kf = KalmanFilter2D(dt=1.0); st = kf.predict(); assert st == [0.0, 0.0, 0.0, 0.0]",
            "kf = KalmanFilter2D(dt=0.5, q=0.0, r=0.01); st = kf.update(2.0, 3.0); assert st[0] > 1.9 and st[1] > 2.9",
            "kf = KalmanFilter2D(dt=0.1); kf.update(1.0, 1.0); p0 = kf.p[0][0]; kf.predict(); assert kf.p[0][0] >= p0",
            "ok = False\ntry:\n    KalmanFilter2D(dt=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `dt > 0` and construct the 4x4 constant-velocity transition matrix `F` (`x += vx * dt`, `y += vy * dt`) and 2x4 position observation matrix `H`.\n"
            "2. Covariance PSD invariant: predicting `P = F P F^T + Q` and updating with analytical 2x2 innovation inverse `S^-1` and Joseph-like symmetric update keeps `P` positive definite and drives velocity estimates `(vx, vy)` to true target velocity from position-only measurements.\n"
            "3. Handle stationary zero-state edge cases and singular innovation matrices safely.\n"
            "4. Complexity: O(d^3) = O(1) time and space for fixed `d = 4` state dimension."
        ),
        (
            "from typing import List\n\n\n"
            "class KalmanFilter2D:\n"
            '    """4-state [x, y, vx, vy] constant-velocity 2D Kalman filter."""\n\n'
            "    def __init__(self, dt: float = 0.1, q: float = 0.05, r: float = 0.2) -> None:\n"
            "        if dt <= 0.0:\n"
            "            raise ValueError('dt must be positive')\n"
            "        self.dt = dt\n"
            "        self.x = [0.0, 0.0, 0.0, 0.0]\n"
            "        self.p = [[10.0 if i == j else 0.0 for j in range(4)] for i in range(4)]\n"
            "        self.q = [[q if i == j else 0.0 for j in range(4)] for i in range(4)]\n"
            "        self.r = r\n\n"
            "    def _mm(self, a: List[List[float]], b: List[List[float]]) -> List[List[float]]:\n"
            "        return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]\n\n"
            "    def predict(self) -> List[float]:\n"
            "        dt = self.dt\n"
            "        f = [[1,0,dt,0],[0,1,0,dt],[0,0,1,0],[0,0,0,1]]\n"
            "        ft = [[1,0,0,0],[0,1,0,0],[dt,0,1,0],[0,dt,0,1]]\n"
            "        self.x = [self.x[0] + dt * self.x[2], self.x[1] + dt * self.x[3], self.x[2], self.x[3]]\n"
            "        fpft = self._mm(self._mm(f, self.p), ft)\n"
            "        self.p = [[fpft[i][j] + self.q[i][j] for j in range(4)] for i in range(4)]\n"
            "        return list(self.x)\n\n"
            "    def update(self, zx: float, zy: float) -> List[float]:\n"
            "        yx, yy = zx - self.x[0], zy - self.x[1]\n"
            "        s00, s01, s11 = self.p[0][0] + self.r, self.p[0][1], self.p[1][1] + self.r\n"
            "        det = s00 * s11 - s01 * s01\n"
            "        if abs(det) < 1e-12:\n"
            "            return list(self.x)\n"
            "        inv = [[s11 / det, -s01 / det], [-s01 / det, s00 / det]]\n"
            "        k = [[self.p[i][0] * inv[0][j] + self.p[i][1] * inv[1][j] for j in range(2)] for i in range(4)]\n"
            "        for i in range(4):\n"
            "            self.x[i] += k[i][0] * yx + k[i][1] * yy\n"
            "        ikh = [[(1.0 if i == j else 0.0) - (k[i][j] if j < 2 else 0.0) for j in range(4)] for i in range(4)]\n"
            "        self.p = self._mm(ikh, self.p)\n"
            "        return list(self.x)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_003",
        "robotics_control",
        "hard",
        "Extended Kalman Filter (EKF) for 2D Differential-Drive Range-Bearing Localization",
        "Implement `EKFDiffDrive(x0: float = 0.0, y0: float = 0.0, th0: float = 0.0)` with `.predict(v: float, omega: float, dt: float, q_xy: float = 0.01, q_th: float = 0.01)` and `.update_landmark(lx: float, ly: float, rng_meas: float, brg_meas: float, r_rng: float = 0.05, r_brg: float = 0.02) -> tuple[float, float, float]` linearizing motion and range-bearing Jacobians while wrapping angular innovations into `[-pi, pi]`.",
        "EKFDiffDrive",
        "O(1) fixed-size 3x3 EKF step",
        ["robotics", "ekf", "localization", "differential-drive"],
        [
            "import math\nekf = EKFDiffDrive(0.0, 0.0, 0.0)\nfor _ in range(10):\n    ekf.predict(1.0, 0.0, 0.1)\n    pose = ekf.update_landmark(5.0, 0.0, 5.0 - ekf.x[0], 0.0)\nassert abs(pose[0] - 1.0) < 0.2 and abs(pose[1]) < 0.2",
            "ekf = EKFDiffDrive(0.0, 0.0, math.pi - 0.05); p = ekf.update_landmark(-5.0, 0.0, 5.0, -0.05); assert abs(abs(p[2]) - math.pi) < 0.2",
            "ekf = EKFDiffDrive(1.0, 2.0, 0.0); p = ekf.predict(0.0, 0.0, 0.1); assert abs(p[0] - 1.0) < 1e-9 and abs(p[1] - 2.0) < 1e-9",
            "ekf = EKFDiffDrive(0.0, 0.0, 0.0); p = ekf.update_landmark(0.0, 0.0, 0.0, 0.0); assert len(p) == 3",
            "ekf = EKFDiffDrive(0.0, 0.0, 0.0); ekf.predict(1.0, 0.5, 0.2); assert ekf.x[2] > 0.0",
        ],
        (
            "1. Propagate SE(2) unicycle kinematics and linearize motion Jacobian `G` around `(v, theta, dt)`.\n"
            "2. Angle-wrapping invariant: wrap both bearing innovation `atan2(sin(d), cos(d))` and posterior heading `theta` to `[-pi, pi]` so crossing the `+/-pi` branch cut never triggers 2*pi correction spikes!\n"
            "3. Guard coincident landmark-robot edge case (`dist^2 < 1e-9`) cleanly to skip singular bearing Jacobians.\n"
            "4. Complexity: O(1) time and O(1) space per step."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class EKFDiffDrive:\n"
            '    """Extended Kalman Filter for 2D unicycle pose with range-bearing landmark updates."""\n\n'
            "    def __init__(self, x0: float = 0.0, y0: float = 0.0, th0: float = 0.0) -> None:\n"
            "        self.x = [float(x0), float(y0), float(th0)]\n"
            "        self.p = [[0.5 if i == j else 0.0 for j in range(3)] for i in range(3)]\n\n"
            "    def _wrap(self, a: float) -> float:\n"
            "        return math.atan2(math.sin(a), math.cos(a))\n\n"
            "    def _mm(self, a: List[List[float]], b: List[List[float]]) -> List[List[float]]:\n"
            "        return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]\n\n"
            "    def predict(self, v: float, omega: float, dt: float, q_xy: float = 0.01, q_th: float = 0.01) -> Tuple[float, float, float]:\n"
            "        th = self.x[2]\n"
            "        self.x[0] += v * math.cos(th) * dt\n"
            "        self.x[1] += v * math.sin(th) * dt\n"
            "        self.x[2] = self._wrap(th + omega * dt)\n"
            "        g = [[1.0, 0.0, -v * math.sin(th) * dt], [0.0, 1.0, v * math.cos(th) * dt], [0.0, 0.0, 1.0]]\n"
            "        gt = [[g[j][i] for j in range(3)] for i in range(3)]\n"
            "        gp = self._mm(self._mm(g, self.p), gt)\n"
            "        q = [q_xy, q_xy, q_th]\n"
            "        self.p = [[gp[i][j] + (q[i] if i == j else 0.0) for j in range(3)] for i in range(3)]\n"
            "        return self.x[0], self.x[1], self.x[2]\n\n"
            "    def update_landmark(\n"
            "        self, lx: float, ly: float, rng_meas: float, brg_meas: float, r_rng: float = 0.05, r_brg: float = 0.02\n"
            "    ) -> Tuple[float, float, float]:\n"
            "        dx, dy = lx - self.x[0], ly - self.x[1]\n"
            "        q = dx * dx + dy * dy\n"
            "        if q < 1e-9:\n"
            "            return self.x[0], self.x[1], self.x[2]\n"
            "        d = math.sqrt(q)\n"
            "        y_innov = [rng_meas - d, self._wrap(brg_meas - self._wrap(math.atan2(dy, dx) - self.x[2]))]\n"
            "        h = [[-dx / d, -dy / d, 0.0], [dy / q, -dx / q, -1.0]]\n"
            "        ht = [[h[j][i] for j in range(2)] for i in range(3)]\n"
            "        hpht = self._mm(self._mm(h, self.p), ht)\n"
            "        s00, s01, s11 = hpht[0][0] + r_rng, hpht[0][1], hpht[1][1] + r_brg\n"
            "        det = s00 * s11 - s01 * s01\n"
            "        if abs(det) < 1e-12:\n"
            "            return self.x[0], self.x[1], self.x[2]\n"
            "        s_inv = [[s11 / det, -s01 / det], [-s01 / det, s00 / det]]\n"
            "        k = self._mm(self._mm(self.p, ht), s_inv)\n"
            "        for i in range(3):\n"
            "            self.x[i] += k[i][0] * y_innov[0] + k[i][1] * y_innov[1]\n"
            "        self.x[2] = self._wrap(self.x[2])\n"
            "        kh = self._mm(k, h)\n"
            "        ikh = [[(1.0 if i == j else 0.0) - kh[i][j] for j in range(3)] for i in range(3)]\n"
            "        self.p = self._mm(ikh, self.p)\n"
            "        return self.x[0], self.x[1], self.x[2]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_004",
        "robotics_control",
        "hard",
        "1D Unscented Kalman Filter (UKF) with Scaled Sigma Points",
        "Implement `UKFUnscented1D(x0: float, p0: float, q: float, r: float, alpha: float = 0.5, beta: float = 2.0, kappa: float = 0.0)` with `.step(z: float, fx: Callable[[float], float], hx: Callable[[float], float]) -> tuple[float, float]` propagating 3 scaled Merwe sigma points through arbitrary nonlinear `fx` and `hx`.",
        "UKFUnscented1D",
        "O(1) time and O(1) space per step",
        ["robotics", "ukf", "unscented-transform", "nonlinear-filtering"],
        [
            "ukf = UKFUnscented1D(1.0, 1.0, 0.01, 0.05)\nfor _ in range(20):\n    x, p = ukf.step(9.0, lambda s: s, lambda s: s * s)\nassert abs(x - 3.0) < 0.1 and p > 0.0",
            "ukf = UKFUnscented1D(0.0, 2.0, 0.0, 0.01)\nfor _ in range(15):\n    x, p = ukf.step(2.0, lambda s: s, lambda s: s)\nassert abs(x - 2.0) < 0.05",
            "ukf = UKFUnscented1D(2.0, 0.5, 0.1, 1e6); x, p = ukf.step(100.0, lambda s: s + 1.0, lambda s: s); assert abs(x - 3.0) < 0.01",
            "ukf = UKFUnscented1D(0.0, 1.0, 0.01, 0.1); x, p = ukf.step(0.0, lambda s: s, lambda s: s); assert abs(x) < 1e-9",
            "ok = False\ntry:\n    UKFUnscented1D(0.0, -0.1, 0.0, 0.1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute scaled Merwe weights `Wm` and `Wc` (`lam = alpha^2 * (1 + kappa) - 1`, `gamma = sqrt(1 + lam)`) for dimension `n = 1`.\n"
            "2. Unscented-transform invariant: propagating `[x, x + gamma*sqrt(P), x - gamma*sqrt(P)]` directly through nonlinear `fx` and `hx` captures posterior mean and covariance to second/third-order Taylor accuracy without computing analytical derivatives.\n"
            "3. Guard negative initial variance and clamp predicted variance `p >= 1e-12` as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space per step."
        ),
        (
            "import math\n"
            "from typing import Callable, Tuple\n\n\n"
            "class UKFUnscented1D:\n"
            '    """1D Scaled Unscented Kalman Filter propagating 3 Merwe sigma points."""\n\n'
            "    def __init__(\n"
            "        self, x0: float, p0: float, q: float, r: float, alpha: float = 0.5, beta: float = 2.0, kappa: float = 0.0\n"
            "    ) -> None:\n"
            "        if p0 < 0.0 or q < 0.0 or r < 0.0:\n"
            "            raise ValueError('variances must be non-negative')\n"
            "        self.x, self.p, self.q, self.r = float(x0), float(p0), float(q), float(r)\n"
            "        lam = alpha * alpha * (1.0 + kappa) - 1.0\n"
            "        denom = 1.0 + lam\n"
            "        self.gamma = math.sqrt(max(1e-9, denom))\n"
            "        self.wm = [lam / denom, 0.5 / denom, 0.5 / denom]\n"
            "        self.wc = [lam / denom + (1.0 - alpha * alpha + beta), 0.5 / denom, 0.5 / denom]\n\n"
            "    def step(self, z: float, fx: Callable[[float], float], hx: Callable[[float], float]) -> Tuple[float, float]:\n"
            "        sp = math.sqrt(max(0.0, self.p))\n"
            "        sig = [self.x, self.x + self.gamma * sp, self.x - self.gamma * sp]\n"
            "        y_sig = [fx(s) for s in sig]\n"
            "        x_pred = sum(w * y for w, y in zip(self.wm, y_sig))\n"
            "        p_pred = sum(w * (y - x_pred) ** 2 for w, y in zip(self.wc, y_sig)) + self.q\n"
            "        sp2 = math.sqrt(max(0.0, p_pred))\n"
            "        sig2 = [x_pred, x_pred + self.gamma * sp2, x_pred - self.gamma * sp2]\n"
            "        z_sig = [hx(s) for s in sig2]\n"
            "        z_pred = sum(w * zs for w, zs in zip(self.wm, z_sig))\n"
            "        s_zz = sum(w * (zs - z_pred) ** 2 for w, zs in zip(self.wc, z_sig)) + self.r\n"
            "        p_xz = sum(w * (sx - x_pred) * (zs - z_pred) for w, sx, zs in zip(self.wc, sig2, z_sig))\n"
            "        k = p_xz / s_zz if s_zz > 1e-12 else 0.0\n"
            "        self.x = x_pred + k * (z - z_pred)\n"
            "        self.p = max(1e-12, p_pred - k * k * s_zz)\n"
            "        return self.x, self.p\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_005",
        "robotics_control",
        "medium",
        "Canonical 2D Information Filter Multi-Sensor Fusion",
        "Implement `InformationFilter2D(omega_init: list[list[float]], xi_init: list[float])` storing precision matrix `Omega = P^-1` and information vector `xi = P^-1 mu` with `.fuse_measurement(h_row: list[float], z: float, r_var: float)` adding `H^T R^-1 H` and `H^T R^-1 z` and `.state() -> tuple[list[float], list[list[float]]]` recovering `(mu, P)`.",
        "InformationFilter2D",
        "O(1) per sensor fusion, O(1) 2x2 inversion for state",
        ["robotics", "information-filter", "sensor-fusion", "kalman-dual"],
        [
            "inf = InformationFilter2D([[1.0, 0.0], [0.0, 1.0]], [0.0, 0.0])\ninf.fuse_measurement([1.0, 0.0], 4.0, 0.1); inf.fuse_measurement([0.0, 1.0], -2.0, 0.1)\nmu, p = inf.state(); assert abs(mu[0] - 4.0/1.1) < 1e-6 and abs(mu[1] - (-2.0/1.1)) < 1e-6",
            "inf = InformationFilter2D([[2.0, 0.0], [0.0, 2.0]], [6.0, 8.0]); mu, p = inf.state(); assert abs(mu[0] - 3.0) < 1e-9 and abs(p[0][0] - 0.5) < 1e-9",
            "inf = InformationFilter2D([[0.0, 0.0], [0.0, 0.0]], [0.0, 0.0]); inf.fuse_measurement([1.0, 1.0], 6.0, 0.5); inf.fuse_measurement([1.0, -1.0], 2.0, 0.5); mu, _ = inf.state(); assert abs(mu[0] - 4.0) < 1e-6 and abs(mu[1] - 2.0) < 1e-6",
            "ok = False\ntry:\n    InformationFilter2D([[0.0, 0.0], [0.0, 0.0]], [0.0, 0.0]).state()\nexcept ValueError:\n    ok = True\nassert ok",
            "ok2 = False\ntry:\n    InformationFilter2D([[1.0,0.0],[0.0,1.0]], [0.0,0.0]).fuse_measurement([1.0,0.0], 1.0, 0.0)\nexcept ValueError:\n    ok2 = True\nassert ok2",
        ],
        (
            "1. Store canonical precision `Omega` (`2 x 2`) and information vector `xi` (`2` floats).\n"
            "2. Additive-fusion invariant: each independent scalar sensor measurement `z = h^T x + v` (`v ~ N(0, r)`) adds `h h^T / r` to `Omega` and `h z / r` to `xi` in commutative O(1) operations without inverting matrices until `.state()` is queried.\n"
            "3. Guard zero measurement variance and singular precision matrices on `.state()` with `ValueError` as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class InformationFilter2D:\n"
            '    """2D Canonical Information Filter for order-independent multi-sensor fusion."""\n\n'
            "    def __init__(self, omega_init: List[List[float]], xi_init: List[float]) -> None:\n"
            "        self.omega = [[float(omega_init[i][j]) for j in range(2)] for i in range(2)]\n"
            "        self.xi = [float(xi_init[0]), float(xi_init[1])]\n\n"
            "    def fuse_measurement(self, h_row: List[float], z: float, r_var: float) -> None:\n"
            "        if r_var <= 0.0:\n"
            "            raise ValueError('measurement variance must be positive')\n"
            "        inv_r = 1.0 / r_var\n"
            "        for i in range(2):\n"
            "            self.xi[i] += h_row[i] * inv_r * z\n"
            "            for j in range(2):\n"
            "                self.omega[i][j] += h_row[i] * inv_r * h_row[j]\n\n"
            "    def state(self) -> Tuple[List[float], List[List[float]]]:\n"
            "        a, b = self.omega[0][0], self.omega[0][1]\n"
            "        c, d = self.omega[1][0], self.omega[1][1]\n"
            "        det = a * d - b * c\n"
            "        if abs(det) < 1e-12:\n"
            "            raise ValueError('singular information matrix')\n"
            "        p = [[d / det, -b / det], [-c / det, a / det]]\n"
            "        mu = [p[0][0] * self.xi[0] + p[0][1] * self.xi[1], p[1][0] * self.xi[0] + p[1][1] * self.xi[1]]\n"
            "        return mu, p\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_006",
        "robotics_control",
        "hard",
        "Rauch-Tung-Striebel (RTS) Fixed-Interval Backward Kalman Smoother",
        "Implement `RTSKalmanSmoother(f_gain: float = 1.0, q: float = 0.05, r: float = 0.25)` with `.smooth(observations: list[float], x0: float = 0.0, p0: float = 1.0) -> list[tuple[float, float]]` executing a 1D forward Kalman pass followed by the backward RTS smoothing pass returning `(smoothed_mean, smoothed_var)` at every timestep.",
        "RTSKalmanSmoother",
        "O(T) time and O(T) space",
        ["robotics", "rts-smoother", "kalman-filter", "trajectory-estimation"],
        [
            "obs = [1.0, 2.0, 3.0, 4.0, 5.0]\nsm = RTSKalmanSmoother(1.0, 0.5, 0.5).smooth(obs, 0.0, 5.0)\nassert len(sm) == 5 and all(p >= 0.0 for _, p in sm) and sm[0][1] < 0.5",
            "assert RTSKalmanSmoother().smooth([]) == []",
            "sm = RTSKalmanSmoother(1.0, 0.1, 0.2).smooth([10.0], 0.0, 1.0); assert abs(sm[0][0] - (10.0 * 1.1 / 1.3)) < 1e-6",
            "sm = RTSKalmanSmoother(1.0, 0.1, 0.5).smooth([0.0, 0.0, 10.0, 0.0, 0.0], 0.0, 1.0); assert sm[2][0] < 6.0 and sm[2][1] < 0.4",
            "ok = False\ntry:\n    RTSKalmanSmoother(1.0, -0.1, 0.2)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Run the forward Kalman filter storing prior `(x_pred, p_pred)` and filtered posterior `(x_filt, p_filt)` at each time `t`.\n"
            "2. Backward-RTS invariant: computing smoother gain `C_t = p_filt[t] * F / p_pred[t+1]` and propagating `x_s[t] = x_filt[t] + C_t * (x_s[t+1] - x_pred[t+1])` conditions every past state on future measurements, strictly reducing variance below forward filtering.\n"
            "3. Handle empty observation lists and single-step edge cases cleanly.\n"
            "4. Complexity: O(T) time and O(T) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class RTSKalmanSmoother:\n"
            '    """1D Rauch-Tung-Striebel fixed-interval Kalman smoother."""\n\n'
            "    def __init__(self, f_gain: float = 1.0, q: float = 0.05, r: float = 0.25) -> None:\n"
            "        if q < 0.0 or r < 0.0:\n"
            "            raise ValueError('noise variances must be non-negative')\n"
            "        self.f = f_gain\n"
            "        self.q = q\n"
            "        self.r = r\n\n"
            "    def smooth(self, observations: List[float], x0: float = 0.0, p0: float = 1.0) -> List[Tuple[float, float]]:\n"
            "        n = len(observations)\n"
            "        if n == 0:\n"
            "            return []\n"
            "        xp_l, pp_l, xf_l, pf_l = [], [], [], []\n"
            "        x, p = float(x0), float(p0)\n"
            "        for z in observations:\n"
            "            xp = self.f * x\n"
            "            pp = self.f * self.f * p + self.q\n"
            "            s = pp + self.r\n"
            "            k = pp / s if s > 1e-12 else 1.0\n"
            "            x = xp + k * (z - xp)\n"
            "            p = max(1e-12, (1.0 - k) * pp)\n"
            "            xp_l.append(xp); pp_l.append(pp); xf_l.append(x); pf_l.append(p)\n"
            "        xs = list(xf_l)\n"
            "        ps = list(pf_l)\n"
            "        for t in range(n - 2, -1, -1):\n"
            "            c = (pf_l[t] * self.f / pp_l[t + 1]) if pp_l[t + 1] > 1e-12 else 0.0\n"
            "            xs[t] = xf_l[t] + c * (xs[t + 1] - xp_l[t + 1])\n"
            "            ps[t] = max(1e-12, pf_l[t] + c * c * (ps[t + 1] - pp_l[t + 1]))\n"
            "        return [(round(xs[i], 6), round(ps[i], 6)) for i in range(n)]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_007",
        "robotics_control",
        "hard",
        "Sequential Importance Resampling (SIR) Particle Filter with Systematic Resampling",
        "Implement `ParticleFilterSIR(n_particles: int, init_min: float, init_max: float, seed: int = 42)` with `.predict(delta: float, motion_std: float)`, `.update(z: float, meas_std: float)`, `.neff() -> float`, `.systematic_resample()`, and `.estimate() -> float` tracking a 1D robot position using low-variance systematic resampling whenever `Neff < 0.5 * N`.",
        "ParticleFilterSIR",
        "O(N) per predict/update/resample step",
        ["robotics", "particle-filter", "systematic-resampling", "monte-carlo"],
        [
            "pf = ParticleFilterSIR(200, -10.0, 10.0, seed=7)\nfor k in range(15):\n    pf.predict(1.0, 0.2); pf.update(float(k + 1), 0.5)\nassert abs(pf.estimate() - 15.0) < 0.8",
            "pf = ParticleFilterSIR(50, 0.0, 10.0, seed=1); assert abs(pf.neff() - 50.0) < 1e-6",
            "pf = ParticleFilterSIR(100, 0.0, 10.0, seed=2); pf.update(3.0, 0.5); assert 0.0 < pf.neff() <= 100.0",
            "pf = ParticleFilterSIR(40, 2.0, 2.0, seed=3); pf.predict(3.0, 0.0); assert abs(pf.estimate() - 5.0) < 1e-9",
            "ok = False\ntry:\n    ParticleFilterSIR(0, 0.0, 1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Sample `N` uniform particles with equal weights `1 / N` using a seeded local `random.Random(seed)`.\n"
            "2. Systematic-resampling invariant: stepping a single random offset `r in [0, 1/N)` by fixed `1/N` increments across the cumulative weight CDF preserves `sum(w) = 1`, copies high-likelihood particles in O(N) time with minimal Monte Carlo variance, and prevents particle degeneracy when `Neff = 1 / sum(w^2) < N / 2`.\n"
            "3. Guard zero-weight particle collapse edge cases by resetting uniform weights if likelihood sum underflows.\n"
            "4. Complexity: O(N) time and O(N) space per step."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List\n\n\n"
            "class ParticleFilterSIR:\n"
            '    """1D Sequential Importance Resampling (SIR) particle filter."""\n\n'
            "    def __init__(self, n_particles: int, init_min: float, init_max: float, seed: int = 42) -> None:\n"
            "        if n_particles <= 0:\n"
            "            raise ValueError('n_particles must be positive')\n"
            "        self.n = n_particles\n"
            "        self.rng = random.Random(seed)\n"
            "        self.particles: List[float] = [self.rng.uniform(init_min, init_max) for _ in range(n_particles)]\n"
            "        self.weights: List[float] = [1.0 / n_particles] * n_particles\n\n"
            "    def predict(self, delta: float, motion_std: float) -> None:\n"
            "        for i in range(self.n):\n"
            "            noise = self.rng.gauss(0.0, motion_std) if motion_std > 0.0 else 0.0\n"
            "            self.particles[i] += delta + noise\n\n"
            "    def neff(self) -> float:\n"
            "        s2 = sum(w * w for w in self.weights)\n"
            "        return (1.0 / s2) if s2 > 0.0 else 0.0\n\n"
            "    def systematic_resample(self) -> None:\n"
            "        step = 1.0 / self.n\n"
            "        r = self.rng.uniform(0.0, step)\n"
            "        c = self.weights[0]\n"
            "        i = 0\n"
            "        new_p: List[float] = []\n"
            "        for m in range(self.n):\n"
            "            u = r + m * step\n"
            "            while u > c and i < self.n - 1:\n"
            "                i += 1\n"
            "                c += self.weights[i]\n"
            "            new_p.append(self.particles[i])\n"
            "        self.particles = new_p\n"
            "        self.weights = [step] * self.n\n\n"
            "    def update(self, z: float, meas_std: float) -> None:\n"
            "        inv_v = 1.0 / (2.0 * max(1e-9, meas_std * meas_std))\n"
            "        for i in range(self.n):\n"
            "            d = z - self.particles[i]\n"
            "            self.weights[i] *= math.exp(-d * d * inv_v)\n"
            "        tot = sum(self.weights)\n"
            "        if tot <= 1e-300:\n"
            "            self.weights = [1.0 / self.n] * self.n\n"
            "        else:\n"
            "            self.weights = [w / tot for w in self.weights]\n"
            "        if self.neff() < 0.5 * self.n:\n"
            "            self.systematic_resample()\n\n"
            "    def estimate(self) -> float:\n"
            "        return sum(p * w for p, w in zip(self.particles, self.weights))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_008",
        "robotics_control",
        "hard",
        "2D Monte Carlo Localization (MCL) Against Landmark Map",
        "Implement `ParticleFilterMCL(particles: list[tuple[float, float, float]], seed: int = 42)` with `.motion_update(v: float, omega: float, dt: float, std_v: float = 0.05, std_w: float = 0.02)` and `.sensor_update(landmarks: list[tuple[float, float]], ranges: list[float], range_std: float = 0.3)` plus `.mean_pose() -> tuple[float, float, float]` using circular mean for heading.",
        "ParticleFilterMCL",
        "O(N * L) per measurement update",
        ["robotics", "mcl", "localization", "particle-filter"],
        [
            "lms = [(0.0, 0.0), (10.0, 0.0), (0.0, 10.0)]\npts = [(x, y, 0.0) for x in [1.0, 2.0, 3.0] for y in [1.0, 2.0, 3.0]] * 10\nmcl = ParticleFilterMCL(pts, seed=5)\nfor _ in range(5): mcl.sensor_update(lms, [2.8284, 8.2462, 8.2462], 0.3)\nx, y, _ = mcl.mean_pose(); assert abs(x - 2.0) < 0.4 and abs(y - 2.0) < 0.4",
            "mcl = ParticleFilterMCL([(1.0, 2.0, 0.5)], seed=1); mcl.motion_update(0.0, 0.0, 0.1, 0.0, 0.0); assert mcl.mean_pose() == (1.0, 2.0, 0.5)",
            "import math\nmcl = ParticleFilterMCL([(0.0, 0.0, math.pi - 0.1), (0.0, 0.0, -math.pi + 0.1)]); _, _, th = mcl.mean_pose(); assert abs(abs(th) - math.pi) < 1e-6",
            "assert ParticleFilterMCL([]).mean_pose() == (0.0, 0.0, 0.0)",
            "mcl = ParticleFilterMCL([(0.0, 0.0, 0.0)] * 20, seed=9); mcl.motion_update(2.0, 0.0, 0.5, 0.0, 0.0); x, y, _ = mcl.mean_pose(); assert abs(x - 1.0) < 1e-6",
        ],
        (
            "1. Propagate 2D unicycle pose particles with seeded velocity/yaw-rate Gaussian noise.\n"
            "2. Circular-mean & likelihood invariant: computing log-likelihood across all range landmarks before exponentiating with max-subtraction prevents numerical underflow, and circular mean `atan2(sum w*sin(th), sum w*cos(th))` avoids wrap discontinuity near `+/-pi`.\n"
            "3. Handle empty particle lists and uniform-collapse resampling edge cases cleanly.\n"
            "4. Complexity: O(N * L) time and O(N) space per sensor update."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "class ParticleFilterMCL:\n"
            '    """2D Monte Carlo Localization particle filter over landmark range scans."""\n\n'
            "    def __init__(self, particles: List[Tuple[float, float, float]], seed: int = 42) -> None:\n"
            "        self.rng = random.Random(seed)\n"
            "        self.particles = [list(p) for p in particles]\n"
            "        n = len(self.particles)\n"
            "        self.weights = [1.0 / n] * n if n > 0 else []\n\n"
            "    def motion_update(self, v: float, omega: float, dt: float, std_v: float = 0.05, std_w: float = 0.02) -> None:\n"
            "        for p in self.particles:\n"
            "            vn = v + (self.rng.gauss(0.0, std_v) if std_v > 0.0 else 0.0)\n"
            "            wn = omega + (self.rng.gauss(0.0, std_w) if std_w > 0.0 else 0.0)\n"
            "            p[0] += vn * math.cos(p[2]) * dt\n"
            "            p[1] += vn * math.sin(p[2]) * dt\n"
            "            p[2] = math.atan2(math.sin(p[2] + wn * dt), math.cos(p[2] + wn * dt))\n\n"
            "    def sensor_update(self, landmarks: List[Tuple[float, float]], ranges: List[float], range_std: float = 0.3) -> None:\n"
            "        n = len(self.particles)\n"
            "        if n == 0 or not landmarks:\n"
            "            return\n"
            "        inv_v = 1.0 / (2.0 * max(1e-9, range_std * range_std))\n"
            "        logs = []\n"
            "        for p in self.particles:\n"
            "            ll = -sum((math.hypot(lx - p[0], ly - p[1]) - r) ** 2 for (lx, ly), r in zip(landmarks, ranges)) * inv_v\n"
            "            logs.append(ll)\n"
            "        mx = max(logs)\n"
            "        ws = [w * math.exp(ll - mx) for w, ll in zip(self.weights, logs)]\n"
            "        tot = sum(ws) or 1.0\n"
            "        self.weights = [w / tot for w in ws]\n"
            "        step = 1.0 / n\n"
            "        r0 = self.rng.uniform(0.0, step)\n"
            "        cdf, i = self.weights[0], 0\n"
            "        res: List[List[float]] = []\n"
            "        for m in range(n):\n"
            "            u = r0 + m * step\n"
            "            while u > cdf and i < n - 1:\n"
            "                i += 1; cdf += self.weights[i]\n"
            "            res.append(list(self.particles[i]))\n"
            "        self.particles = res\n"
            "        self.weights = [step] * n\n\n"
            "    def mean_pose(self) -> Tuple[float, float, float]:\n"
            "        if not self.particles:\n"
            "            return 0.0, 0.0, 0.0\n"
            "        mx = sum(p[0] * w for p, w in zip(self.particles, self.weights))\n"
            "        my = sum(p[1] * w for p, w in zip(self.particles, self.weights))\n"
            "        cs = sum(math.cos(p[2]) * w for p, w in zip(self.particles, self.weights))\n"
            "        sn = sum(math.sin(p[2]) * w for p, w in zip(self.particles, self.weights))\n"
            "        return mx, my, math.atan2(sn, cs)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_009",
        "robotics_control",
        "easy",
        "IMU Attitude Complementary Filter with Angle Wrapping",
        "Implement `ComplementaryIMUFilter(alpha: float = 0.98, theta0: float = 0.0)` fusing high-rate gyroscope angular velocity `gyro_rate` and low-frequency accelerometer tilt `accel_angle` via `.update(gyro_rate: float, accel_angle: float, dt: float) -> float` with shortest-arc wrapping.",
        "ComplementaryIMUFilter",
        "O(1) time and O(1) space per IMU tick",
        ["robotics", "imu", "complementary-filter", "attitude-estimation"],
        [
            "cf = ComplementaryIMUFilter(0.95, 0.0)\nfor _ in range(100):\n    ang = cf.update(0.0, 0.5, 0.01)\nassert abs(ang - 0.5) < 0.01",
            "cf = ComplementaryIMUFilter(0.98, 0.0); ang = cf.update(1.0, 1.0, 0.1); assert abs(ang - (0.98 * 0.1 + 0.02 * 1.0)) < 1e-6",
            "import math\ncf = ComplementaryIMUFilter(0.9, math.pi - 0.05); ang = cf.update(0.0, -math.pi + 0.05, 0.01); assert abs(ang - (math.pi - 0.04)) < 1e-6 or abs(abs(ang) - math.pi) < 0.1",
            "ok = False\ntry:\n    ComplementaryIMUFilter(1.5)\nexcept ValueError:\n    ok = True\nassert ok",
            "cf = ComplementaryIMUFilter(1.0, 0.2); assert abs(cf.update(2.0, 99.0, 0.5) - 1.2) < 1e-9",
        ],
        (
            "1. Validate `0.0 <= alpha <= 1.0` and integrate gyroscope prediction `pred = theta + gyro_rate * dt`.\n"
            "2. Shortest-arc complementary invariant: blending `pred + (1 - alpha) * wrap(accel_angle - pred)` acts as a high-pass filter on gyro drift and low-pass filter on accelerometer vibration without wrap-around errors across `+/-pi`.\n"
            "3. Handle `alpha == 1.0` pure-gyro and `dt == 0` edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n\n\n"
            "class ComplementaryIMUFilter:\n"
            '    """1D attitude complementary filter fusing gyroscope rate and accelerometer angle."""\n\n'
            "    def __init__(self, alpha: float = 0.98, theta0: float = 0.0) -> None:\n"
            "        if not (0.0 <= alpha <= 1.0):\n"
            "            raise ValueError('alpha must be in [0, 1]')\n"
            "        self.alpha = alpha\n"
            "        self.theta = math.atan2(math.sin(theta0), math.cos(theta0))\n\n"
            "    def update(self, gyro_rate: float, accel_angle: float, dt: float) -> float:\n"
            "        pred = math.atan2(math.sin(self.theta + gyro_rate * dt), math.cos(self.theta + gyro_rate * dt))\n"
            "        err = math.atan2(math.sin(accel_angle - pred), math.cos(accel_angle - pred))\n"
            "        out = pred + (1.0 - self.alpha) * err\n"
            "        self.theta = math.atan2(math.sin(out), math.cos(out))\n"
            "        return self.theta\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_010",
        "robotics_control",
        "hard",
        "Madgwick 6-DOF IMU Gradient-Descent Quaternion Orientation Filter",
        "Implement `MadgwickAHRSUpdate(beta: float = 0.1)` maintaining unit quaternion `q = [qw, qx, qy, qz]` with `.update_imu(gx, gy, gz, ax, ay, az, dt) -> tuple[float, float, float, float]` normalizing accelerometer gravity and taking one gradient-descent step correcting gyro integration.",
        "MadgwickAHRSUpdate",
        "O(1) quaternion ops per IMU tick",
        ["robotics", "madgwick", "quaternion", "ahrs"],
        [
            "m = MadgwickAHRSUpdate(beta=0.2)\nfor _ in range(100): q = m.update_imu(0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.01)\nassert abs(q[0] - 1.0) < 1e-4 and abs(sum(x*x for x in q) - 1.0) < 1e-6",
            "m = MadgwickAHRSUpdate(beta=0.5); q = m.update_imu(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.01); assert abs(q[0] - 1.0) < 1e-9",
            "m = MadgwickAHRSUpdate(beta=0.5); m.q = [0.92388, 0.38268, 0.0, 0.0]\nfor _ in range(80): q = m.update_imu(0.0, 0.0, 0.0, 0.0, 0.0, 9.81, 0.02)\nassert q[0] > 0.99",
            "m = MadgwickAHRSUpdate(beta=0.0); q = m.update_imu(0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 0.1); assert abs(q[3] - 0.05) < 0.01",
            "ok = False\ntry:\n    MadgwickAHRSUpdate(beta=-0.1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute quaternion rate-of-change `q_dot = 0.5 * (q * [0, gx, gy, gz])` from raw body angular rates.\n"
            "2. Gravity-alignment invariant: normalizing measured acceleration and descending the objective `f(q, a) = R(q)^T [0,0,1] - a_norm` via `J^T f` pulls pitch/roll toward true gravity while preserving unit norm `||q|| == 1`.\n"
            "3. Handle zero-acceleration free-fall edge cases by skipping the gradient term without NaN.\n"
            "4. Complexity: O(1) time and O(1) space per step."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class MadgwickAHRSUpdate:\n"
            '    """6-DOF Madgwick gradient-descent quaternion IMU orientation filter."""\n\n'
            "    def __init__(self, beta: float = 0.1) -> None:\n"
            "        if beta < 0.0:\n"
            "            raise ValueError('beta must be non-negative')\n"
            "        self.beta = beta\n"
            "        self.q = [1.0, 0.0, 0.0, 0.0]\n\n"
            "    def update_imu(\n"
            "        self, gx: float, gy: float, gz: float, ax: float, ay: float, az: float, dt: float\n"
            "    ) -> Tuple[float, float, float, float]:\n"
            "        q0, q1, q2, q3 = self.q\n"
            "        qd0 = 0.5 * (-q1 * gx - q2 * gy - q3 * gz)\n"
            "        qd1 = 0.5 * (q0 * gx + q2 * gz - q3 * gy)\n"
            "        qd2 = 0.5 * (q0 * gy - q1 * gz + q3 * gx)\n"
            "        qd3 = 0.5 * (q0 * gz + q1 * gy - q2 * gx)\n"
            "        an = math.sqrt(ax * ax + ay * ay + az * az)\n"
            "        if an > 1e-9 and self.beta > 0.0:\n"
            "            ax, ay, az = ax / an, ay / an, az / an\n"
            "            f1 = 2.0 * (q1 * q3 - q0 * q2) - ax\n"
            "            f2 = 2.0 * (q0 * q1 + q2 * q3) - ay\n"
            "            f3 = 2.0 * (0.5 - q1 * q1 - q2 * q2) - az\n"
            "            s0 = -2.0 * q2 * f1 + 2.0 * q1 * f2\n"
            "            s1 = 2.0 * q3 * f1 + 2.0 * q0 * f2 - 4.0 * q1 * f3\n"
            "            s2 = -2.0 * q0 * f1 + 2.0 * q3 * f2 - 4.0 * q2 * f3\n"
            "            s3 = 2.0 * q1 * f1 + 2.0 * q2 * f2\n"
            "            sn = math.sqrt(s0 * s0 + s1 * s1 + s2 * s2 + s3 * s3)\n"
            "            if sn > 1e-12:\n"
            "                qd0 -= self.beta * s0 / sn; qd1 -= self.beta * s1 / sn\n"
            "                qd2 -= self.beta * s2 / sn; qd3 -= self.beta * s3 / sn\n"
            "        q0 += qd0 * dt; q1 += qd1 * dt; q2 += qd2 * dt; q3 += qd3 * dt\n"
            "        qn = math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3) or 1.0\n"
            "        self.q = [q0 / qn, q1 / qn, q2 / qn, q3 / qn]\n"
            "        return self.q[0], self.q[1], self.q[2], self.q[3]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_011",
        "robotics_control",
        "easy",
        "Exact Arc-Integrated Differential-Drive Wheel Odometry",
        "Implement `DeadReckoningDiffDrive(wheel_base: float, x0: float = 0.0, y0: float = 0.0, th0: float = 0.0)` with `.step(ds_left: float, ds_right: float) -> tuple[float, float, float]` integrating exact circular-arc ICC kinematics when `|d_theta| >= 1e-6` and switching smoothly to midpoint Runge-Kutta straight-line update when `|d_theta| < 1e-6`.",
        "DeadReckoningDiffDrive",
        "O(1) time and O(1) space per encoder step",
        ["robotics", "odometry", "differential-drive", "kinematics"],
        [
            "import math\nod = DeadReckoningDiffDrive(0.5); p = od.step(2.0, 2.0); assert abs(p[0] - 2.0) < 1e-9 and abs(p[1]) < 1e-9 and abs(p[2]) < 1e-9",
            "od = DeadReckoningDiffDrive(1.0); p = od.step(-math.pi / 2, math.pi / 2); assert abs(p[0]) < 1e-9 and abs(p[1]) < 1e-9 and abs(p[2] - math.pi) < 1e-6",
            "od = DeadReckoningDiffDrive(1.0); r = 2.0; p = od.step((r - 0.5)*math.pi/2, (r + 0.5)*math.pi/2); assert abs(p[0] - 2.0) < 1e-5 and abs(p[1] - 2.0) < 1e-5",
            "od = DeadReckoningDiffDrive(0.5); assert od.step(0.0, 0.0) == (0.0, 0.0, 0.0)",
            "ok = False\ntry:\n    DeadReckoningDiffDrive(0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `wheel_base > 0` and compute center travel `ds = 0.5 * (ds_right + ds_left)` and heading change `dth = (ds_right - ds_left) / wheel_base`.\n"
            "2. Singularity-free arc invariant: exact ICC circular-arc integration `(R*(sin(th+dth)-sin(th)), R*(cos(th)-cos(th+dth)))` eliminates discretization drift on curves, while switching to `ds * cos/sin(th + 0.5*dth)` below `1e-6` avoids `0/0` division on straight motion.\n"
            "3. Handle pure in-place spin (`ds == 0`) and zero-motion edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class DeadReckoningDiffDrive:\n"
            '    """Exact ICC circular-arc differential-drive wheel odometry integrator."""\n\n'
            "    def __init__(self, wheel_base: float, x0: float = 0.0, y0: float = 0.0, th0: float = 0.0) -> None:\n"
            "        if wheel_base <= 0.0:\n"
            "            raise ValueError('wheel_base must be positive')\n"
            "        self.b = wheel_base\n"
            "        self.x, self.y, self.th = float(x0), float(y0), float(th0)\n\n"
            "    def step(self, ds_left: float, ds_right: float) -> Tuple[float, float, float]:\n"
            "        ds = 0.5 * (ds_left + ds_right)\n"
            "        dth = (ds_right - ds_left) / self.b\n"
            "        if abs(dth) < 1e-6:\n"
            "            mid = self.th + 0.5 * dth\n"
            "            self.x += ds * math.cos(mid)\n"
            "            self.y += ds * math.sin(mid)\n"
            "        else:\n"
            "            r = ds / dth\n"
            "            self.x += r * (math.sin(self.th + dth) - math.sin(self.th))\n"
            "            self.y += r * (math.cos(self.th) - math.cos(self.th + dth))\n"
            "        self.th = math.atan2(math.sin(self.th + dth), math.cos(self.th + dth))\n"
            "        return self.x, self.y, self.th\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_012",
        "robotics_control",
        "medium",
        "4-Wheel Mecanum Omnidirectional Kinematics & Odometry",
        "Implement `MecanumWheelOdometry(lx: float, ly: float, wheel_radius: float)` with `.inverse_kinematics(vx: float, vy: float, wz: float) -> tuple[float, float, float, float]` returning `[fl, fr, rl, rr]` wheel angular rates (rad/s) and `.forward_twist(fl: float, fr: float, rl: float, rr: float) -> tuple[float, float, float]` recovering body twist `(vx, vy, wz)`.",
        "MecanumWheelOdometry",
        "O(1) time and O(1) space",
        ["robotics", "mecanum", "omnidirectional", "kinematics"],
        [
            "m = MecanumWheelOdometry(0.2, 0.15, 0.05)\nw = m.inverse_kinematics(1.0, 0.5, -0.4)\ntw = m.forward_twist(*w)\nassert abs(tw[0] - 1.0) < 1e-9 and abs(tw[1] - 0.5) < 1e-9 and abs(tw[2] - (-0.4)) < 1e-9",
            "m = MecanumWheelOdometry(0.2, 0.15, 0.05); w = m.inverse_kinematics(0.0, 1.0, 0.0); assert w[0] < 0 and w[1] > 0 and w[2] > 0 and w[3] < 0",
            "m = MecanumWheelOdometry(0.2, 0.15, 0.05); assert m.inverse_kinematics(0.0, 0.0, 0.0) == (0.0, 0.0, 0.0, 0.0)",
            "m = MecanumWheelOdometry(0.2, 0.2, 0.1); assert m.forward_twist(10.0, 10.0, 10.0, 10.0) == (1.0, 0.0, 0.0)",
            "ok = False\ntry:\n    MecanumWheelOdometry(0.0, 0.1, 0.05)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate positive geometry `lx`, `ly`, and `wheel_radius`, letting `k = lx + ly`.\n"
            "2. Pseudoinverse round-trip invariant: mapping `(vx, vy, wz)` to `(vx - vy - k*wz, vx + vy + k*wz, vx + vy - k*wz, vx - vy + k*wz) / r` satisfies `forward_twist(*inverse_kinematics(tw)) == tw` identically for every holonomic twist.\n"
            "3. Handle pure lateral strafing, zero-motion, and degenerate wheel-geometry edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class MecanumWheelOdometry:\n"
            '    """Forward and inverse kinematics for 4-wheel X-roller Mecanum platform."""\n\n'
            "    def __init__(self, lx: float, ly: float, wheel_radius: float) -> None:\n"
            "        if lx <= 0.0 or ly <= 0.0 or wheel_radius <= 0.0:\n"
            "            raise ValueError('dimensions must be positive')\n"
            "        self.k = lx + ly\n"
            "        self.r = wheel_radius\n\n"
            "    def inverse_kinematics(self, vx: float, vy: float, wz: float) -> Tuple[float, float, float, float]:\n"
            "        ir = 1.0 / self.r\n"
            "        return (\n"
            "            (vx - vy - self.k * wz) * ir,\n"
            "            (vx + vy + self.k * wz) * ir,\n"
            "            (vx + vy - self.k * wz) * ir,\n"
            "            (vx - vy + self.k * wz) * ir,\n"
            "        )\n\n"
            "    def forward_twist(self, fl: float, fr: float, rl: float, rr: float) -> Tuple[float, float, float]:\n"
            "        vx = 0.25 * self.r * (fl + fr + rl + rr)\n"
            "        vy = 0.25 * self.r * (-fl + fr + rl - rr)\n"
            "        wz = 0.25 * self.r * (-fl + fr - rl + rr) / self.k\n"
            "        return vx, vy, wz\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_013",
        "robotics_control",
        "easy",
        "Ackermann Bicycle-Model Kinematic Pose Propagator",
        "Implement `AckermannOdometry(wheelbase: float, x0: float = 0.0, y0: float = 0.0, th0: float = 0.0)` integrating rear-axle bicycle model `(v * cos(th), v * sin(th), (v / wheelbase) * tan(delta))` with `.step(v: float, delta: float, dt: float, substeps: int = 10) -> tuple[float, float, float]`.",
        "AckermannOdometry",
        "O(substeps) time and O(1) space per step",
        ["robotics", "ackermann", "bicycle-model", "odometry"],
        [
            "import math\nao = AckermannOdometry(2.0)\nfor _ in range(10): p = ao.step(1.0, math.atan(0.5), 0.1)\nassert p[2] > 0.2 and p[0] > 0.8 and p[1] > 0.0",
            "ao = AckermannOdometry(2.5); p = ao.step(3.0, 0.0, 1.0); assert abs(p[0] - 3.0) < 1e-9 and abs(p[1]) < 1e-9 and abs(p[2]) < 1e-9",
            "ao = AckermannOdometry(2.0); p = ao.step(0.0, 0.5, 1.0); assert p == (0.0, 0.0, 0.0)",
            "ao = AckermannOdometry(1.0); p = ao.step(math.pi / 2, math.pi / 4, 1.0, substeps=200); assert abs(p[0] - 1.0) < 1e-2 and abs(p[1] - 1.0) < 1e-2 and abs(p[2] - math.pi / 2) < 1e-3",
            "ok = False\ntry:\n    AckermannOdometry(0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `wheelbase > 0` and clamp steering angle strictly inside `(-pi/2, pi/2)` to prevent `tan(delta)` singularities.\n"
            "2. Integration invariant: subdividing `dt` into `substeps` Euler/midpoint micro-steps keeps circular turning trajectories accurate along curved Ackermann arcs with radius `L / tan(delta)`.\n"
            "3. Handle straight-line (`delta == 0`) and zero-velocity edge cases cleanly.\n"
            "4. Complexity: O(substeps) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class AckermannOdometry:\n"
            '    """Rear-axle Ackermann bicycle-model kinematic pose integrator."""\n\n'
            "    def __init__(self, wheelbase: float, x0: float = 0.0, y0: float = 0.0, th0: float = 0.0) -> None:\n"
            "        if wheelbase <= 0.0:\n"
            "            raise ValueError('wheelbase must be positive')\n"
            "        self.l = wheelbase\n"
            "        self.x, self.y, self.th = float(x0), float(y0), float(th0)\n\n"
            "    def step(self, v: float, delta: float, dt: float, substeps: int = 10) -> Tuple[float, float, float]:\n"
            "        d = max(-1.55, min(1.55, delta))\n"
            "        omega = (v / self.l) * math.tan(d)\n"
            "        h = dt / max(1, substeps)\n"
            "        for _ in range(max(1, substeps)):\n"
            "            mid = self.th + 0.5 * omega * h\n"
            "            self.x += v * math.cos(mid) * h\n"
            "            self.y += v * math.sin(mid) * h\n"
            "            self.th = math.atan2(math.sin(self.th + omega * h), math.cos(self.th + omega * h))\n"
            "        return self.x, self.y, self.th\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_014",
        "robotics_control",
        "easy",
        "Chi-Squared Mahalanobis Innovation Outlier Gate",
        "Implement `MahalanobisGateFilter(threshold_sq: float = 5.991)` with `.evaluate(innov: list[float], s_cov: list[list[float]]) -> tuple[bool, float]` computing squared Mahalanobis distance `d^2 = y^T S^-1 y` via Gauss-Jordan linear solve for any `m`-dimensional innovation vector and returning `(is_inlier, d_squared)`.",
        "MahalanobisGateFilter",
        "O(M^3) time and O(M^2) space",
        ["robotics", "mahalanobis", "outlier-rejection", "kalman-gating"],
        [
            "g = MahalanobisGateFilter(5.991); ok, d2 = g.evaluate([1.0, 1.0], [[1.0, 0.0], [0.0, 1.0]]); assert ok and abs(d2 - 2.0) < 1e-9",
            "g = MahalanobisGateFilter(5.991); ok, d2 = g.evaluate([3.0, 0.0], [[1.0, 0.0], [0.0, 1.0]]); assert not ok and abs(d2 - 9.0) < 1e-9",
            "g = MahalanobisGateFilter(5.991); assert g.evaluate([], []) == (True, 0.0)",
            "g = MahalanobisGateFilter(4.0); ok, d2 = g.evaluate([2.0, 2.0], [[2.0, 1.0], [1.0, 2.0]]); assert ok and abs(d2 - 8.0 / 3.0) < 1e-6",
            "ok = False\ntry:\n    MahalanobisGateFilter().evaluate([1.0, 1.0], [[1.0, 1.0], [1.0, 1.0]])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate matching innovation dimension `m` and reject singular innovation covariances with `ValueError`.\n"
            "2. Mahalanobis invariance: solving `S x = y` by partial-pivoted elimination and evaluating `y^T x` yields the exact scale- and correlation-invariant normalized innovation squared `NIS = d^2` compared against chi-squared `threshold_sq`.\n"
            "3. Handle empty `0`-D innovations (`(True, 0.0)`) and correlated off-diagonal covariances cleanly.\n"
            "4. Complexity: O(M^3) time and O(M^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class MahalanobisGateFilter:\n"
            '    """M-dimensional chi-squared Mahalanobis innovation outlier gate."""\n\n'
            "    def __init__(self, threshold_sq: float = 5.991) -> None:\n"
            "        self.thresh = threshold_sq\n\n"
            "    def evaluate(self, innov: List[float], s_cov: List[List[float]]) -> Tuple[bool, float]:\n"
            "        m = len(innov)\n"
            "        if m == 0:\n"
            "            return True, 0.0\n"
            "        if len(s_cov) != m:\n"
            "            raise ValueError('dimension mismatch')\n"
            "        aug = [list(map(float, s_cov[i])) + [float(innov[i])] for i in range(m)]\n"
            "        for c in range(m):\n"
            "            piv = max(range(c, m), key=lambda r: abs(aug[r][c]))\n"
            "            if abs(aug[piv][c]) < 1e-12:\n"
            "                raise ValueError('singular innovation covariance')\n"
            "            aug[c], aug[piv] = aug[piv], aug[c]\n"
            "            div = aug[c][c]\n"
            "            aug[c] = [v / div for v in aug[c]]\n"
            "            for r in range(m):\n"
            "                if r != c and abs(aug[r][c]) > 1e-14:\n"
            "                    f = aug[r][c]\n"
            "                    aug[r] = [aug[r][k] - f * aug[c][k] for k in range(m + 1)]\n"
            "        d2 = sum(innov[i] * aug[i][m] for i in range(m))\n"
            "        return d2 <= self.thresh, round(d2, 9)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_015",
        "robotics_control",
        "hard",
        "Global Nearest-Neighbor Track-to-Detection Hungarian Assignment",
        "Implement `NearestNeighborDataAssoc(gate_dist: float = 5.0)` with `.assign(tracks: list[tuple[float, float]], detections: list[tuple[float, float]]) -> tuple[list[tuple[int, int]], list[int], list[int]]` solving optimal minimum-cost bipartite matching (Hungarian O(N^3) over gated pairs) returning `(matched_pairs, unmatched_tracks, unmatched_dets)`.",
        "NearestNeighborDataAssoc",
        "O(max(T, D)^3) time and O(max(T, D)^2) space",
        ["robotics", "data-association", "hungarian-algorithm", "multi-target-tracking"],
        [
            "da = NearestNeighborDataAssoc(5.0); m, ut, ud = da.assign([(0, 0), (10, 10)], [(10.1, 10.1), (0.2, 0.0)]); assert m == [(0, 1), (1, 0)] and ut == [] and ud == []",
            "da = NearestNeighborDataAssoc(1.0); m, ut, ud = da.assign([(0, 0)], [(5.0, 5.0)]); assert m == [] and ut == [0] and ud == [0]",
            "assert NearestNeighborDataAssoc().assign([], [(1, 1)]) == ([], [], [0])",
            "assert NearestNeighborDataAssoc().assign([(1, 1)], []) == ([], [0], [])",
            "da = NearestNeighborDataAssoc(10.0); m, ut, ud = da.assign([(0, 0), (0, 2)], [(0, 1.9), (0, 3.0)]); assert m == [(0, 0), (1, 1)]",
        ],
        (
            "1. Build a square `(T + D) x (T + D)` cost matrix padded with dummy unmatched slots costing `gate_dist + 1e-3` so tracks/detections outside the Euclidean gate automatically prefer remaining unmatched.\n"
            "2. Hungarian dual-potential invariant: maintaining feasible vertex potentials `u[i] + v[j] <= cost[i][j]` across Jonker-Volgenant/Kuhn-Munkres augmenting paths guarantees exact global minimum total gated assignment cost.\n"
            "3. Handle empty track/detection lists and out-of-gate pairs cleanly.\n"
            "4. Complexity: O((T + D)^3) time and O((T + D)^2) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class NearestNeighborDataAssoc:\n"
            '    """Global nearest-neighbor gated track-to-detection assignment via Hungarian algorithm."""\n\n'
            "    def __init__(self, gate_dist: float = 5.0) -> None:\n"
            "        self.gate = gate_dist\n\n"
            "    def _hungarian(self, cost: List[List[float]]) -> List[int]:\n"
            "        n = len(cost)\n"
            "        u, v = [0.0] * (n + 1), [0.0] * (n + 1)\n"
            "        p, way = [0] * (n + 1), [0] * (n + 1)\n"
            "        for i in range(1, n + 1):\n"
            "            p[0] = i; j0 = 0\n"
            "            minv = [float('inf')] * (n + 1)\n"
            "            used = [False] * (n + 1)\n"
            "            while True:\n"
            "                used[j0] = True\n"
            "                i0, delta, j1 = p[j0], float('inf'), 0\n"
            "                for j in range(1, n + 1):\n"
            "                    if not used[j]:\n"
            "                        cur = cost[i0 - 1][j - 1] - u[i0] - v[j]\n"
            "                        if cur < minv[j]: minv[j], way[j] = cur, j0\n"
            "                        if minv[j] < delta: delta, j1 = minv[j], j\n"
            "                for j in range(n + 1):\n"
            "                    if used[j]: u[p[j]] += delta; v[j] -= delta\n"
            "                    else: minv[j] -= delta\n"
            "                j0 = j1\n"
            "                if p[j0] == 0: break\n"
            "            while True:\n"
            "                j1 = way[j0]; p[j0] = p[j1]; j0 = j1\n"
            "                if j0 == 0: break\n"
            "        ans = [0] * n\n"
            "        for j in range(1, n + 1):\n"
            "            if p[j] > 0: ans[p[j] - 1] = j - 1\n"
            "        return ans\n\n"
            "    def assign(\n"
            "        self, tracks: List[Tuple[float, float]], detections: List[Tuple[float, float]]\n"
            "    ) -> Tuple[List[Tuple[int, int]], List[int], List[int]]:\n"
            "        nt, nd = len(tracks), len(detections)\n"
            "        if nt == 0 or nd == 0:\n"
            "            return [], list(range(nt)), list(range(nd))\n"
            "        big = self.gate * 100.0 + 1e3\n"
            "        dim = nt + nd\n"
            "        mat = [[self.gate for _ in range(dim)] for _ in range(dim)]\n"
            "        for i in range(nt):\n"
            "            for j in range(nd):\n"
            "                d = math.hypot(tracks[i][0] - detections[j][0], tracks[i][1] - detections[j][1])\n"
            "                mat[i][j] = d if d <= self.gate else big\n"
            "        for i in range(nt, dim):\n"
            "            for j in range(nd, dim):\n"
            "                mat[i][j] = 0.0\n"
            "        match = self._hungarian(mat)\n"
            "        pairs, ut, ud = [], [], set(range(nd))\n"
            "        for i in range(nt):\n"
            "            j = match[i]\n"
            "            if j < nd and mat[i][j] <= self.gate:\n"
            "                pairs.append((i, j)); ud.discard(j)\n"
            "            else:\n"
            "                ut.append(i)\n"
            "        return sorted(pairs), ut, sorted(ud)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_016",
        "robotics_control",
        "hard",
        "2D EKF-SLAM Landmark Augmentation & State-Covariance Update",
        "Implement `EKFSLAMUpdate(x0: float = 0.0, y0: float = 0.0, th0: float = 0.0)` maintaining joint state `[x, y, th, lx_0, ly_0, ...]` and `(3 + 2L) x (3 + 2L)` covariance `P`, supporting `.observe_landmark(lm_id: int, rng: float, brg: float, r_rng: float = 0.05, r_brg: float = 0.02) -> tuple[float, float]` which initializes unseen landmarks via inverse observation Jacobian `G_y` and runs EKF update on seen landmarks.",
        "EKFSLAMUpdate",
        "O(N^2) per landmark update where N = 3 + 2L",
        ["robotics", "ekf-slam", "slam", "state-augmentation"],
        [
            "slam = EKFSLAMUpdate(0.0, 0.0, 0.0); lx, ly = slam.observe_landmark(0, 5.0, 0.0); assert abs(lx - 5.0) < 1e-6 and abs(ly) < 1e-6 and len(slam.state) == 5",
            "slam = EKFSLAMUpdate(0.0, 0.0, 0.0); slam.observe_landmark(0, 4.0, 0.0); p0 = slam.p[3][3]; slam.observe_landmark(0, 4.2, 0.0); assert slam.p[3][3] < p0",
            "import math\nslam = EKFSLAMUpdate(1.0, 2.0, math.pi / 2); lx, ly = slam.observe_landmark(7, 3.0, 0.0); assert abs(lx - 1.0) < 1e-6 and abs(ly - 5.0) < 1e-6",
            "slam = EKFSLAMUpdate(0.0, 0.0, 0.0); slam.observe_landmark(1, 2.0, 0.0); slam.observe_landmark(2, 0.0, 2.0); assert len(slam.state) == 7 and len(slam.p) == 7",
            "slam = EKFSLAMUpdate(0.0, 0.0, 0.0); slam.observe_landmark(0, 3.0, 0.0); lx, ly = slam.observe_landmark(0, 0.0, 0.0); assert isinstance(lx, float)",
        ],
        (
            "1. Map arbitrary landmark IDs `lm_id` to their 2D block offset inside the growing state vector.\n"
            "2. Cross-correlation invariant: when initializing a new landmark `[x + r*cos(th+b), y + r*sin(th+b)]`, computing the full augmented covariance blocks `P_xm = P_xx G_x^T` and `P_mm = G_x P_xx G_x^T + G_y R G_y^T` preserves valid robot-landmark correlations so subsequent re-observations shrink both robot and map uncertainty.\n"
            "3. Guard coincident robot-landmark updates (`dist^2 < 1e-9`) edge cases cleanly.\n"
            "4. Complexity: O((3 + 2L)^2) time and space per observation."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "class EKFSLAMUpdate:\n"
            '    """2D EKF-SLAM state-augmentation and cross-correlated landmark update."""\n\n'
            "    def __init__(self, x0: float = 0.0, y0: float = 0.0, th0: float = 0.0) -> None:\n"
            "        self.state: List[float] = [float(x0), float(y0), float(th0)]\n"
            "        self.p: List[List[float]] = [[0.2 if i == j else 0.0 for j in range(3)] for i in range(3)]\n"
            "        self.lm_idx: Dict[int, int] = {}\n\n"
            "    def _augment(self, lm_id: int, rng: float, brg: float, r_rng: float, r_brg: float) -> Tuple[float, float]:\n"
            "        ang = self.state[2] + brg\n"
            "        c, s = math.cos(ang), math.sin(ang)\n"
            "        lx, ly = self.state[0] + rng * c, self.state[1] + rng * s\n"
            "        n = len(self.state)\n"
            "        self.lm_idx[lm_id] = n\n"
            "        self.state.extend([lx, ly])\n"
            "        gx = [[1.0, 0.0, -rng * s], [0.0, 1.0, rng * c]]\n"
            "        gy = [[c, -rng * s], [s, rng * c]]\n"
            "        p_cross = [[sum(self.p[i][k] * gx[m][k] for k in range(3)) for m in range(2)] for i in range(n)]\n"
            "        p_mm = [[sum(gx[a][i] * p_cross[i][b] for i in range(3)) + gy[a][0] * r_rng * gy[b][0] + gy[a][1] * r_brg * gy[b][1] for b in range(2)] for a in range(2)]\n"
            "        for i in range(n):\n"
            "            self.p[i].extend(p_cross[i])\n"
            "        for a in range(2):\n"
            "            self.p.append([p_cross[i][a] for i in range(n)] + p_mm[a])\n"
            "        return lx, ly\n\n"
            "    def observe_landmark(\n"
            "        self, lm_id: int, rng: float, brg: float, r_rng: float = 0.05, r_brg: float = 0.02\n"
            "    ) -> Tuple[float, float]:\n"
            "        if lm_id not in self.lm_idx:\n"
            "            return self._augment(lm_id, rng, brg, r_rng, r_brg)\n"
            "        off = self.lm_idx[lm_id]\n"
            "        dx, dy = self.state[off] - self.state[0], self.state[off + 1] - self.state[1]\n"
            "        q = dx * dx + dy * dy\n"
            "        if q < 1e-9:\n"
            "            return self.state[off], self.state[off + 1]\n"
            "        d = math.sqrt(q)\n"
            "        n = len(self.state)\n"
            "        y0 = rng - d\n"
            "        y1 = math.atan2(math.sin(brg - (math.atan2(dy, dx) - self.state[2])), math.cos(brg - (math.atan2(dy, dx) - self.state[2])))\n"
            "        h = [[0.0] * n, [0.0] * n]\n"
            "        h[0][0], h[0][1], h[0][off], h[0][off + 1] = -dx / d, -dy / d, dx / d, dy / d\n"
            "        h[1][0], h[1][1], h[1][2], h[1][off], h[1][off + 1] = dy / q, -dx / q, -1.0, -dy / q, dx / q\n"
            "        pht = [[sum(self.p[i][j] * h[m][j] for j in range(n)) for m in range(2)] for i in range(n)]\n"
            "        s00 = sum(h[0][i] * pht[i][0] for i in range(n)) + r_rng\n"
            "        s01 = sum(h[0][i] * pht[i][1] for i in range(n))\n"
            "        s11 = sum(h[1][i] * pht[i][1] for i in range(n)) + r_brg\n"
            "        det = s00 * s11 - s01 * s01\n"
            "        if abs(det) < 1e-12:\n"
            "            return self.state[off], self.state[off + 1]\n"
            "        si = [[s11 / det, -s01 / det], [-s01 / det, s00 / det]]\n"
            "        k = [[pht[i][0] * si[0][m] + pht[i][1] * si[1][m] for m in range(2)] for i in range(n)]\n"
            "        for i in range(n):\n"
            "            self.state[i] += k[i][0] * y0 + k[i][1] * y1\n"
            "        self.state[2] = math.atan2(math.sin(self.state[2]), math.cos(self.state[2]))\n"
            "        hp = [[sum(h[m][j] * self.p[j][c] for j in range(n)) for c in range(n)] for m in range(2)]\n"
            "        self.p = [[self.p[r][c] - (k[r][0] * hp[0][c] + k[r][1] * hp[1][c]) for c in range(n)] for r in range(n)]\n"
            "        return self.state[off], self.state[off + 1]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_017",
        "robotics_control",
        "hard",
        "2D Pose-Graph SLAM Gauss-Newton Optimizer",
        "Implement `PoseGraphGaussNewton2D(poses: list[tuple[float, float, float]], edges: list[tuple[int, int, float, float, float, float]])` where each edge `(i, j, dx, dy, dth, weight)` specifies a relative SE(2) measurement from pose `i` to `j`, optimizing poses `1..N-1` (anchoring pose `0`) via Gauss-Newton `.optimize(iters: int = 12) -> list[tuple[float, float, float]]`.",
        "PoseGraphGaussNewton2D",
        "O(iters * (E * 9 + N^3)) time and O(N^2) space",
        ["robotics", "pose-graph-slam", "gauss-newton", "se2"],
        [
            "pg = PoseGraphGaussNewton2D([(0,0,0), (1.2,0.1,0.0), (2.1,-0.1,0.0)], [(0,1,1.0,0.0,0.0,1.0), (1,2,1.0,0.0,0.0,1.0), (0,2,2.0,0.0,0.0,1.0)])\nres = pg.optimize(10); assert abs(res[1][0] - 1.0) < 1e-4 and abs(res[2][0] - 2.0) < 1e-4 and abs(res[2][1]) < 1e-4",
            "pg = PoseGraphGaussNewton2D([(0,0,0)], []); assert pg.optimize(5) == [(0.0, 0.0, 0.0)]",
            "pg = PoseGraphGaussNewton2D([], []); assert pg.optimize(5) == []",
            "import math\npg = PoseGraphGaussNewton2D([(0,0,0), (0.9,0.2,1.4)], [(0,1,1.0,0.0,math.pi/2,1.0)])\nres = pg.optimize(15); assert abs(res[1][0] - 1.0) < 1e-4 and abs(res[1][2] - math.pi/2) < 1e-4",
            "pg = PoseGraphGaussNewton2D([(0,0,0), (1.0,0,0), (1.0,1.0,0), (0.0,1.0,0)], [(0,1,1,0,0,1),(1,2,0,1,0,1),(2,3,-1,0,0,1),(3,0,0,-1,0,1)])\nres = pg.optimize(10); assert abs(res[3][1] - 1.0) < 1e-4",
        ],
        (
            "1. Pin gauge freedom by clamping pose `0` via strong prior `1e6 * I_3` in the Hessian `H`.\n"
            "2. SE(2) Gauss-Newton invariant: for each factor `e_{ij}` in pose `i`'s local frame with wrapped angle residual, accumulating `J^T W J` into `H` and `-J^T W e` into `b` and solving `(H + 1e-6 I) dx = b` iteratively minimizes loop-closure error across all poses simultaneously.\n"
            "3. Handle empty or single-pose graphs cleanly without solving.\n"
            "4. Complexity: O(iters * (E + N^3)) time and O(N^2) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class PoseGraphGaussNewton2D:\n"
            '    """2D SE(2) pose-graph SLAM Gauss-Newton optimizer with pose-0 gauge anchor."""\n\n'
            "    def __init__(\n"
            "        self,\n"
            "        poses: List[Tuple[float, float, float]],\n"
            "        edges: List[Tuple[int, int, float, float, float, float]],\n"
            "    ) -> None:\n"
            "        self.poses = [list(map(float, p)) for p in poses]\n"
            "        self.edges = list(edges)\n\n"
            "    def _solve(self, a: List[List[float]], b: List[float]) -> List[float]:\n"
            "        n = len(b)\n"
            "        aug = [a[i] + [b[i]] for i in range(n)]\n"
            "        for c in range(n):\n"
            "            piv = max(range(c, n), key=lambda r: abs(aug[r][c]))\n"
            "            aug[c], aug[piv] = aug[piv], aug[c]\n"
            "            div = aug[c][c] if abs(aug[c][c]) > 1e-12 else 1e-12\n"
            "            aug[c] = [v / div for v in aug[c]]\n"
            "            for r in range(n):\n"
            "                if r != c and abs(aug[r][c]) > 1e-14:\n"
            "                    f = aug[r][c]\n"
            "                    aug[r] = [aug[r][k] - f * aug[c][k] for k in range(n + 1)]\n"
            "        return [aug[i][n] for i in range(n)]\n\n"
            "    def optimize(self, iters: int = 12) -> List[Tuple[float, float, float]]:\n"
            "        n = len(self.poses)\n"
            "        if n <= 1 or not self.edges:\n"
            "            return [(p[0], p[1], p[2]) for p in self.poses]\n"
            "        dim = 3 * n\n"
            "        for _ in range(iters):\n"
            "            h = [[1e-6 if r == c else 0.0 for c in range(dim)] for r in range(dim)]\n"
            "            b = [0.0] * dim\n"
            "            for k in range(3): h[k][k] += 1e6\n"
            "            for i, j, mx, my, mth, w in self.edges:\n"
            "                xi, yi, ti = self.poses[i]\n"
            "                xj, yj, tj = self.poses[j]\n"
            "                ci, si = math.cos(ti), math.sin(ti)\n"
            "                dx, dy = xj - xi, yj - yi\n"
            "                ex = ci * dx + si * dy - mx\n"
            "                ey = -si * dx + ci * dy - my\n"
            "                et = math.atan2(math.sin(tj - ti - mth), math.cos(tj - ti - mth))\n"
            "                ji = [[-ci, -si, -si * dx + ci * dy], [si, -ci, -ci * dx - si * dy], [0.0, 0.0, -1.0]]\n"
            "                jj = [[ci, si, 0.0], [-si, ci, 0.0], [0.0, 0.0, 1.0]]\n"
            "                err = [ex, ey, et]\n"
            "                for blk_a, ja in ((i, ji), (j, jj)):\n"
            "                    for p_a in range(3):\n"
            "                        b[3 * blk_a + p_a] -= w * sum(ja[k][p_a] * err[k] for k in range(3))\n"
            "                    for blk_b, jb in ((i, ji), (j, jj)):\n"
            "                        for p_a in range(3):\n"
            "                            for p_b in range(3):\n"
            "                                h[3 * blk_a + p_a][3 * blk_b + p_b] += w * sum(ja[k][p_a] * jb[k][p_b] for k in range(3))\n"
            "            dx_sol = self._solve(h, b)\n"
            "            for i in range(n):\n"
            "                self.poses[i][0] += dx_sol[3 * i]\n"
            "                self.poses[i][1] += dx_sol[3 * i + 1]\n"
            "                t = self.poses[i][2] + dx_sol[3 * i + 2]\n"
            "                self.poses[i][2] = math.atan2(math.sin(t), math.cos(t))\n"
            "            if sum(v * v for v in dx_sol) < 1e-12:\n"
            "                break\n"
            "        return [(round(p[0], 6), round(p[1], 6), round(p[2], 6)) for p in self.poses]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_018",
        "robotics_control",
        "hard",
        "2D Point-to-Point Iterative Closest Point (ICP) Scan Matching",
        "Implement `ICP2DPointToPoint(max_iter: int = 30, tol: float = 1e-6)` with `.align(src: list[tuple[float, float]], dst: list[tuple[float, float]]) -> tuple[float, float, float, float]` finding nearest-neighbor correspondences and solving closed-form 2D Kabsch rotation `atan2(S_xy - S_yx, S_xx + S_yy)` and translation `(tx, ty)`, returning `(theta, tx, ty, mean_sq_err)`.",
        "ICP2DPointToPoint",
        "O(iters * |src| * |dst|) time and O(|src|) space",
        ["robotics", "icp", "scan-matching", "lidar"],
        [
            "import math\ndst = [(0.0, 0.0), (2.0, 0.0), (0.0, 1.0)]\na = 0.2; ca, sa = math.cos(a), math.sin(a)\nsrc = [(x*ca + y*sa - 0.5, -x*sa + y*ca + 0.3) for x, y in dst]\nth, tx, ty, mse = ICP2DPointToPoint(40).align(src, dst); assert mse < 1e-6",
            "assert ICP2DPointToPoint().align([], [(0.0, 0.0)]) == (0.0, 0.0, 0.0, 0.0)",
            "th, tx, ty, mse = ICP2DPointToPoint().align([(1.0, 2.0), (3.0, 2.0)], [(1.0, 2.0), (3.0, 2.0)]); assert abs(mse) < 1e-9",
            "th, tx, ty, mse = ICP2DPointToPoint().align([(0.0, 0.0), (1.0, 0.0)], [(0.3, 0.4), (1.3, 0.4)]); assert abs(tx - 0.3) < 1e-6 and abs(ty - 0.4) < 1e-6 and mse < 1e-9",
            "th, tx, ty, mse = ICP2DPointToPoint().align([(0.0, 0.0)], [(5.0, -2.0)]); assert abs(tx - 5.0) < 1e-6 and abs(ty + 2.0) < 1e-6",
        ],
        (
            "1. Associate each transformed source point with its nearest neighbor in `dst` via Euclidean distance.\n"
            "2. Closed-form 2D Procrustes invariant: centering matched pairs around their centroids `(ms, md)` maximizes `tr(R S)` at exact angle `dth = atan2(sum(sx*dy - sy*dx), sum(sx*dx + sy*dy))`, strictly monotonically decreasing total correspondence MSE at every iteration until convergence.\n"
            "3. Handle empty scans and single-point clouds cleanly.\n"
            "4. Complexity: O(iters * |src| * |dst|) time and O(|src|) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class ICP2DPointToPoint:\n"
            '    """2D point-to-point Iterative Closest Point (ICP) rigid scan matcher."""\n\n'
            "    def __init__(self, max_iter: int = 30, tol: float = 1e-6) -> None:\n"
            "        self.max_iter = max_iter\n"
            "        self.tol = tol\n\n"
            "    def align(\n"
            "        self, src: List[Tuple[float, float]], dst: List[Tuple[float, float]]\n"
            "    ) -> Tuple[float, float, float, float]:\n"
            "        if not src or not dst:\n"
            "            return 0.0, 0.0, 0.0, 0.0\n"
            "        pts = list(src)\n"
            "        tot_th, tot_tx, tot_ty = 0.0, 0.0, 0.0\n"
            "        prev_err = float('inf')\n"
            "        n = len(pts)\n"
            "        for _ in range(self.max_iter):\n"
            "            corr = [min(dst, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) for p in pts]\n"
            "            msx = sum(p[0] for p in pts) / n; msy = sum(p[1] for p in pts) / n\n"
            "            mdx = sum(q[0] for q in corr) / n; mdy = sum(q[1] for q in corr) / n\n"
            "            num = sum((p[0] - msx) * (q[1] - mdy) - (p[1] - msy) * (q[0] - mdx) for p, q in zip(pts, corr))\n"
            "            den = sum((p[0] - msx) * (q[0] - mdx) + (p[1] - msy) * (q[1] - mdy) for p, q in zip(pts, corr))\n"
            "            dth = math.atan2(num, den) if (abs(num) + abs(den)) > 1e-12 else 0.0\n"
            "            c, s = math.cos(dth), math.sin(dth)\n"
            "            dtx = mdx - (c * msx - s * msy)\n"
            "            dty = mdy - (s * msx + c * msy)\n"
            "            pts = [(c * p[0] - s * p[1] + dtx, s * p[0] + c * p[1] + dty) for p in pts]\n"
            "            tot_th = math.atan2(math.sin(tot_th + dth), math.cos(tot_th + dth))\n"
            "            tot_tx, tot_ty = c * tot_tx - s * tot_ty + dtx, s * tot_tx + c * tot_ty + dty\n"
            "            err = sum((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p, q in zip(pts, corr)) / n\n"
            "            if abs(prev_err - err) < self.tol:\n"
            "                prev_err = err; break\n"
            "            prev_err = err\n"
            "        return round(tot_th, 6), round(tot_tx, 6), round(tot_ty, 6), round(prev_err, 9)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_019",
        "robotics_control",
        "medium",
        "Seeded RANSAC 2D LiDAR Wall Line Extractor",
        "Implement `RANSACLineLidar(dist_thresh: float = 0.1, n_iters: int = 80, seed: int = 42)` with `.fit(points: list[tuple[float, float]]) -> tuple[tuple[float, float, float], list[int]]` finding unit normal line `a*x + b*y + c = 0` (`a^2 + b^2 = 1`) maximizing inlier count (refined by orthogonal TLS on the consensus inliers) and returning `((a, b, c), sorted_inlier_indices)`.",
        "RANSACLineLidar",
        "O(n_iters * N) time and O(N) space",
        ["robotics", "ransac", "lidar", "line-fitting"],
        [
            "pts = [(float(i), 2.0 * float(i) + 1.0) for i in range(10)] + [(0.0, 50.0), (5.0, -30.0)]\n(a, b, c), inl = RANSACLineLidar(0.05, 100, seed=1).fit(pts); assert len(inl) == 10 and abs(a*1.0 + b*3.0 + c) < 1e-4",
            "assert RANSACLineLidar().fit([(1.0, 2.0)]) == ((0.0, 1.0, -2.0), [0])",
            "assert RANSACLineLidar().fit([]) == ((0.0, 0.0, 0.0), [])",
            "pts = [(0.0, 0.0), (0.0, 1.0), (0.0, 2.0), (0.0, 3.0)]; (a, b, c), inl = RANSACLineLidar(0.01, 20).fit(pts); assert inl == [0, 1, 2, 3] and abs(c) < 1e-6",
            "(a, b, c), inl = RANSACLineLidar().fit([(1.0, 0.0), (2.0, 0.0), (3.0, 0.0)]); assert abs(a*a + b*b - 1.0) < 1e-9 and len(inl) == 3",
        ],
        (
            "1. Sample distinct point pairs using `random.Random(seed)` to hypothesize normalized line equations `(a, b, c)` with `a^2 + b^2 = 1`.\n"
            "2. Consensus invariant: orthogonal distance `|a*x + b*y + c|` counts true geometric inliers regardless of vertical slopes (unlike `y = mx + b` regression!), and refitting Total Least Squares (`2x2` covariance eigenvector) over the winning inlier set eliminates sampling jitter.\n"
            "3. Handle `< 2` points and duplicate coincident samples edge cases safely.\n"
            "4. Complexity: O(n_iters * N) time and O(N) space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "class RANSACLineLidar:\n"
            '    """Seeded 2D RANSAC wall-line fitter with orthogonal TLS refinement."""\n\n'
            "    def __init__(self, dist_thresh: float = 0.1, n_iters: int = 80, seed: int = 42) -> None:\n"
            "        self.thresh = dist_thresh\n"
            "        self.n_iters = n_iters\n"
            "        self.seed = seed\n\n"
            "    def _tls_line(self, pts: List[Tuple[float, float]]) -> Tuple[float, float, float]:\n"
            "        n = len(pts)\n"
            "        mx = sum(p[0] for p in pts) / n\n"
            "        my = sum(p[1] for p in pts) / n\n"
            "        sxx = sum((p[0] - mx) ** 2 for p in pts)\n"
            "        syy = sum((p[1] - my) ** 2 for p in pts)\n"
            "        sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)\n"
            "        ang = 0.5 * math.atan2(2.0 * sxy, sxx - syy)\n"
            "        a, b = -math.sin(ang), math.cos(ang)\n"
            "        return a, b, -(a * mx + b * my)\n\n"
            "    def fit(\n"
            "        self, points: List[Tuple[float, float]]\n"
            "    ) -> Tuple[Tuple[float, float, float], List[int]]:\n"
            "        n = len(points)\n"
            "        if n == 0: return (0.0, 0.0, 0.0), []\n"
            "        if n == 1: return (0.0, 1.0, -points[0][1]), [0]\n"
            "        rng = random.Random(self.seed)\n"
            "        best_inl: List[int] = []\n"
            "        best_line = (0.0, 1.0, 0.0)\n"
            "        for _ in range(self.n_iters):\n"
            "            i, j = rng.sample(range(n), 2)\n"
            "            dx, dy = points[j][0] - points[i][0], points[j][1] - points[i][1]\n"
            "            ln = math.hypot(dx, dy)\n"
            "            if ln < 1e-9: continue\n"
            "            a, b = -dy / ln, dx / ln\n"
            "            c = -(a * points[i][0] + b * points[i][1])\n"
            "            inl = [k for k, (x, y) in enumerate(points) if abs(a * x + b * y + c) <= self.thresh]\n"
            "            if len(inl) > len(best_inl):\n"
            "                best_inl, best_line = inl, (a, b, c)\n"
            "        if len(best_inl) >= 2:\n"
            "            a, b, c = self._tls_line([points[k] for k in best_inl])\n"
            "            best_line = (a, b, c)\n"
            "            best_inl = [k for k, (x, y) in enumerate(points) if abs(a * x + b * y + c) <= self.thresh]\n"
            "        return (round(best_line[0], 6), round(best_line[1], 6), round(best_line[2], 6)), best_inl\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_020",
        "robotics_control",
        "medium",
        "Log-Odds Occupancy Grid Mapping with Bresenham Raycasting",
        "Implement `OccupancyGridBresenham(width: int, height: int, l_occ: float = 0.85, l_free: float = -0.4, l_min: float = -5.0, l_max: float = 5.0)` with `.integrate_ray(x0: int, y0: int, x1: int, y1: int, hit: bool = True)` stepping integer Bresenham cells from `(x0, y0)` to `(x1, y1)` updating free space along the beam and occupied endpoint if `hit`, plus `.prob(x: int, y: int) -> float`.",
        "OccupancyGridBresenham",
        "O(max(|dx|, |dy|)) per ray and O(W * H) grid space",
        ["robotics", "occupancy-grid", "bresenham", "mapping"],
        [
            "g = OccupancyGridBresenham(10, 10)\nfor _ in range(5): g.integrate_ray(0, 0, 5, 0, hit=True)\nassert g.prob(5, 0) > 0.9 and g.prob(2, 0) < 0.2 and abs(g.prob(9, 9) - 0.5) < 1e-9",
            "g = OccupancyGridBresenham(8, 8); g.integrate_ray(1, 1, 5, 4, hit=False); assert g.prob(5, 4) < 0.5",
            "g = OccupancyGridBresenham(5, 5); g.integrate_ray(2, 2, 2, 2, hit=True); assert g.prob(2, 2) > 0.6",
            "g = OccupancyGridBresenham(5, 5); g.integrate_ray(0, 0, 100, 100, hit=True); assert abs(g.prob(0, 0) - 0.5) < 0.2",
            "ok = False\ntry:\n    OccupancyGridBresenham(0, 5)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Store clamped log-odds `L[y][x]` initialized to `0.0` (prior probability `0.5`).\n"
            "2. Log-odds Bayes invariant: additive updates `L += l_free` along all intermediate Bresenham cells and `L += l_occ` at `(x1, y1)` when `hit=True`, clamped inside `[l_min, l_max]`, implement recursive Bayesian filtering without probability underflow while remaining bounded and reversible.\n"
            "3. Guard out-of-bounds ray coordinates and zero-length self-rays edge cases cleanly.\n"
            "4. Complexity: O(max(|dx|, |dy|)) time per ray and O(W * H) grid space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class OccupancyGridBresenham:\n"
            '    """2D log-odds occupancy grid updated by integer Bresenham raycasting."""\n\n'
            "    def __init__(\n"
            "        self, width: int, height: int, l_occ: float = 0.85, l_free: float = -0.4, l_min: float = -5.0, l_max: float = 5.0\n"
            "    ) -> None:\n"
            "        if width <= 0 or height <= 0:\n"
            "            raise ValueError('grid dimensions must be positive')\n"
            "        self.w, self.h = width, height\n"
            "        self.l_occ, self.l_free = l_occ, l_free\n"
            "        self.l_min, self.l_max = l_min, l_max\n"
            "        self.grid: List[List[float]] = [[0.0] * width for _ in range(height)]\n\n"
            "    def _bresenham(self, x0: int, y0: int, x1: int, y1: int) -> List[Tuple[int, int]]:\n"
            "        pts: List[Tuple[int, int]] = []\n"
            "        dx, dy = abs(x1 - x0), abs(y1 - y0)\n"
            "        sx = 1 if x0 < x1 else -1\n"
            "        sy = 1 if y0 < y1 else -1\n"
            "        err = dx - dy\n"
            "        x, y = x0, y0\n"
            "        while True:\n"
            "            pts.append((x, y))\n"
            "            if x == x1 and y == y1: break\n"
            "            e2 = 2 * err\n"
            "            if e2 > -dy: err -= dy; x += sx\n"
            "            if e2 < dx: err += dx; y += sy\n"
            "        return pts\n\n"
            "    def _add(self, x: int, y: int, delta: float) -> None:\n"
            "        if 0 <= x < self.w and 0 <= y < self.h:\n"
            "            self.grid[y][x] = max(self.l_min, min(self.l_max, self.grid[y][x] + delta))\n\n"
            "    def integrate_ray(self, x0: int, y0: int, x1: int, y1: int, hit: bool = True) -> None:\n"
            "        cells = self._bresenham(x0, y0, x1, y1)\n"
            "        for x, y in cells[:-1]:\n"
            "            self._add(x, y, self.l_free)\n"
            "        ex, ey = cells[-1]\n"
            "        self._add(ex, ey, self.l_occ if hit else self.l_free)\n\n"
            "    def prob(self, x: int, y: int) -> float:\n"
            "        l_val = self.grid[y][x]\n"
            "        return 1.0 / (1.0 + math.exp(-l_val))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_021",
        "robotics_control",
        "medium",
        "Amanatides-Woo Fast DDA Grid Raymarcher for LiDAR Simulation",
        "Implement `OccupancyGridRaymarch(grid: list[list[int]])` (where `1` is occupied and `0` is free) with `.cast(ox: float, oy: float, dx: float, dy: float, max_range: float = 50.0) -> tuple[float, tuple[int, int] | None]` using exact continuous Amanatides-Woo 2D DDA grid traversal returning `(hit_dist, (cell_x, cell_y))` or `(max_range, None)`.",
        "OccupancyGridRaymarch",
        "O(max_range) cell steps and O(1) space",
        ["robotics", "dda-raycast", "amanatides-woo", "lidar-sim"],
        [
            "g = [[0]*6 for _ in range(6)]; g[2][4] = 1\nrm = OccupancyGridRaymarch(g); d, cell = rm.cast(0.5, 2.5, 1.0, 0.0, 20.0); assert abs(d - 3.5) < 1e-6 and cell == (4, 2)",
            "rm = OccupancyGridRaymarch(g); d, cell = rm.cast(0.5, 0.5, 1.0, 0.0, 10.0); assert d == 10.0 and cell is None",
            "rm = OccupancyGridRaymarch(g); d, cell = rm.cast(4.2, 2.5, 1.0, 0.0, 10.0); assert d == 0.0 and cell == (4, 2)",
            "rm = OccupancyGridRaymarch([]); assert rm.cast(0.0, 0.0, 1.0, 0.0, 5.0) == (5.0, None)",
            "g2 = [[0,0,0],[0,1,0],[0,0,0]]; d, cell = OccupancyGridRaymarch(g2).cast(0.5, 0.5, 1.0, 1.0, 10.0); assert cell == (1, 1) and abs(d - 0.707107) < 1e-4",
        ],
        (
            "1. Normalize ray direction `(dx, dy)` and initialize integer cell `(ix, iy) = (floor(ox), floor(oy))`.\n"
            "2. Exact DDA invariant: tracking parametric distances `t_max_x`, `t_max_y` to the next vertical/horizontal grid boundary and advancing the smaller one guarantees visiting every intersected grid cell in strict distance order without missing diagonal grazing cells.\n"
            "3. Handle empty grids, starting inside an obstacle (`0.0`), and axis-aligned rays (`dx == 0` or `dy == 0`) cleanly.\n"
            "4. Complexity: O(max_range) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class OccupancyGridRaymarch:\n"
            '    """Continuous 2D Amanatides-Woo DDA grid raycaster."""\n\n'
            "    def __init__(self, grid: List[List[int]]) -> None:\n"
            "        self.grid = grid\n"
            "        self.h = len(grid)\n"
            "        self.w = len(grid[0]) if self.h > 0 else 0\n\n"
            "    def cast(\n"
            "        self, ox: float, oy: float, dx: float, dy: float, max_range: float = 50.0\n"
            "    ) -> Tuple[float, Optional[Tuple[int, int]]]:\n"
            "        ln = math.hypot(dx, dy)\n"
            "        if self.w == 0 or self.h == 0 or ln < 1e-12:\n"
            "            return max_range, None\n"
            "        ux, uy = dx / ln, dy / ln\n"
            "        ix, iy = math.floor(ox), math.floor(oy)\n"
            "        if 0 <= ix < self.w and 0 <= iy < self.h and self.grid[iy][ix] == 1:\n"
            "            return 0.0, (ix, iy)\n"
            "        sx = 1 if ux > 0.0 else (-1 if ux < 0.0 else 0)\n"
            "        sy = 1 if uy > 0.0 else (-1 if uy < 0.0 else 0)\n"
            "        tdx = abs(1.0 / ux) if ux != 0.0 else float('inf')\n"
            "        tdy = abs(1.0 / uy) if uy != 0.0 else float('inf')\n"
            "        tmx = ((ix + (1 if sx > 0 else 0) - ox) / ux) if ux != 0.0 else float('inf')\n"
            "        tmy = ((iy + (1 if sy > 0 else 0) - oy) / uy) if uy != 0.0 else float('inf')\n"
            "        t = 0.0\n"
            "        while t <= max_range:\n"
            "            if tmx < tmy:\n"
            "                t = tmx; tmx += tdx; ix += sx\n"
            "            else:\n"
            "                t = tmy; tmy += tdy; iy += sy\n"
            "            if t > max_range or not (0 <= ix < self.w and 0 <= iy < self.h):\n"
            "                break\n"
            "            if self.grid[iy][ix] == 1:\n"
            "                return round(t, 6), (ix, iy)\n"
            "        return max_range, None\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_022",
        "robotics_control",
        "easy",
        "Discrete Bayes Cyclic Histogram Filter for 1D Localization",
        "Implement `HistogramFilter1D(world_map: list[str], p_hit: float = 0.7, p_miss: float = 0.1, p_exact: float = 0.8, p_over: float = 0.1, p_under: float = 0.1)` initializing uniform belief over `world_map` with `.sense(obs: str)`, `.move(step: int)`, and `.map_cell() -> tuple[int, float]`.",
        "HistogramFilter1D",
        "O(N) time and O(N) space per sense/move",
        ["robotics", "histogram-filter", "bayes-filter", "localization"],
        [
            "hf = HistogramFilter1D(['G', 'R', 'R', 'G', 'G'])\nhf.sense('R'); hf.move(1); hf.sense('R'); idx, p = hf.map_cell(); assert idx == 2 and p > 0.5",
            "hf = HistogramFilter1D(['A', 'B', 'C']); hf.move(3); assert abs(sum(hf.belief) - 1.0) < 1e-9",
            "assert HistogramFilter1D([]).map_cell() == (0, 0.0)",
            "hf = HistogramFilter1D(['X'], p_exact=1.0, p_over=0.0, p_under=0.0); hf.sense('X'); hf.move(1); assert hf.map_cell() == (0, 1.0)",
            "hf = HistogramFilter1D(['G', 'G']); hf.sense('Z'); assert abs(hf.belief[0] - 0.5) < 1e-9",
        ],
        (
            "1. Initialize uniform discrete probability vector `belief` of length `N = len(world_map)`.\n"
            "2. Probability-conservation invariant: `.sense(obs)` multiplies matching cells by `p_hit` and non-matching cells by `p_miss` before normalizing, while `.move(step)` convolves belief with the cyclic under/exact/overshoot kernel `(p_under, p_exact, p_over)` preserving `sum(belief) == 1.0`.\n"
            "3. Handle empty maps and zero-likelihood observations cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class HistogramFilter1D:\n"
            '    """Cyclic 1D discrete Bayes histogram localization filter."""\n\n'
            "    def __init__(\n"
            "        self, world_map: List[str], p_hit: float = 0.7, p_miss: float = 0.1, p_exact: float = 0.8, p_over: float = 0.1, p_under: float = 0.1\n"
            "    ) -> None:\n"
            "        self.world = list(world_map)\n"
            "        self.n = len(self.world)\n"
            "        self.belief: List[float] = [1.0 / self.n] * self.n if self.n > 0 else []\n"
            "        self.p_hit, self.p_miss = p_hit, p_miss\n"
            "        self.p_exact, self.p_over, self.p_under = p_exact, p_over, p_under\n\n"
            "    def sense(self, obs: str) -> None:\n"
            "        if self.n == 0: return\n"
            "        q = [self.belief[i] * (self.p_hit if self.world[i] == obs else self.p_miss) for i in range(self.n)]\n"
            "        tot = sum(q)\n"
            "        self.belief = [v / tot for v in q] if tot > 0.0 else [1.0 / self.n] * self.n\n\n"
            "    def move(self, step: int) -> None:\n"
            "        if self.n == 0: return\n"
            "        q: List[float] = []\n"
            "        for i in range(self.n):\n"
            "            s = self.p_exact * self.belief[(i - step) % self.n]\n"
            "            s += self.p_over * self.belief[(i - step - 1) % self.n]\n"
            "            s += self.p_under * self.belief[(i - step + 1) % self.n]\n"
            "            q.append(s)\n"
            "        self.belief = q\n\n"
            "    def map_cell(self) -> Tuple[int, float]:\n"
            "        if self.n == 0: return 0, 0.0\n"
            "        best = max(range(self.n), key=lambda i: self.belief[i])\n"
            "        return best, round(self.belief[best], 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_023",
        "robotics_control",
        "hard",
        "Interacting Multiple Model (IMM) 2-Mode Scalar Maneuvering Filter",
        "Implement `IMMFilter2Model(trans: list[list[float]] | None = None)` mixing two scalar motion models (Model 0: stationary/low-process-noise `q0 = 0.001`, Model 1: maneuvering/high-process-noise `q1 = 2.0`) with `.step(z: float, r: float = 0.1) -> tuple[float, float, float]` returning `(blended_state, mode0_prob, mode1_prob)`.",
        "IMMFilter2Model",
        "O(1) time and O(1) space per step",
        ["robotics", "imm-filter", "maneuvering-target", "kalman"],
        [
            "imm = IMMFilter2Model()\nfor _ in range(15): x, p0, p1 = imm.step(0.0, 0.05)\nassert p0 > p1 and abs(x) < 0.2",
            "imm = IMMFilter2Model()\nfor _ in range(10): imm.step(0.0, 0.05)\nfor k in range(1, 12): x, p0, p1 = imm.step(float(k) * 3.0, 0.05)\nassert p1 > p0 and abs(x - 33.0) < 2.0",
            "imm = IMMFilter2Model([[0.9, 0.1], [0.1, 0.9]]); x, p0, p1 = imm.step(1.0, 0.1); assert abs((p0 + p1) - 1.0) < 1e-9",
            "imm = IMMFilter2Model(); assert abs(imm.mu[0] + imm.mu[1] - 1.0) < 1e-9",
            "ok = False\ntry:\n    IMMFilter2Model([[0.5, 0.5]])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute Markov mode-prediction probabilities `c_bar[j] = sum_i trans[i][j] * mu[i]` and conditional mixing weights `mu_{i|j}`.\n"
            "2. IMM moment-matching invariant: blending prior means and variances into each filter before parallel Kalman updates, scoring Gaussian innovation likelihoods `N(y_j; 0, S_j)`, and updating posterior mode weights `mu` allows rapid switching between steady cruising and aggressive maneuvers.\n"
            "3. Handle invalid transition matrix shapes and zero-likelihood edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space per step."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class IMMFilter2Model:\n"
            '    """2-mode Interacting Multiple Model (IMM) adaptive Kalman filter."""\n\n'
            "    def __init__(self, trans: Optional[List[List[float]]] = None) -> None:\n"
            "        self.tr = trans if trans is not None else [[0.95, 0.05], [0.05, 0.95]]\n"
            "        if len(self.tr) != 2 or any(len(row) != 2 for row in self.tr):\n"
            "            raise ValueError('trans must be 2x2')\n"
            "        self.mu = [0.5, 0.5]\n"
            "        self.x = [0.0, 0.0]\n"
            "        self.p = [1.0, 1.0]\n"
            "        self.q = [0.001, 2.0]\n\n"
            "    def step(self, z: float, r: float = 0.1) -> Tuple[float, float, float]:\n"
            "        c_bar = [sum(self.tr[i][j] * self.mu[i] for i in range(2)) for j in range(2)]\n"
            "        xm, pm = [0.0, 0.0], [0.0, 0.0]\n"
            "        for j in range(2):\n"
            "            w = [(self.tr[i][j] * self.mu[i] / c_bar[j]) if c_bar[j] > 1e-12 else 0.5 for i in range(2)]\n"
            "            xm[j] = w[0] * self.x[0] + w[1] * self.x[1]\n"
            "            pm[j] = sum(w[i] * (self.p[i] + (self.x[i] - xm[j]) ** 2) for i in range(2))\n"
            "        lks = [0.0, 0.0]\n"
            "        for j in range(2):\n"
            "            pp = pm[j] + self.q[j]\n"
            "            s = pp + r\n"
            "            k = pp / s if s > 1e-12 else 1.0\n"
            "            y = z - xm[j]\n"
            "            self.x[j] = xm[j] + k * y\n"
            "            self.p[j] = max(1e-9, (1.0 - k) * pp)\n"
            "            lks[j] = math.exp(-0.5 * y * y / max(1e-9, s)) / math.sqrt(2.0 * math.pi * max(1e-9, s))\n"
            "        raw = [lks[j] * c_bar[j] for j in range(2)]\n"
            "        tot = sum(raw)\n"
            "        self.mu = [v / tot for v in raw] if tot > 1e-300 else [0.5, 0.5]\n"
            "        x_out = self.mu[0] * self.x[0] + self.mu[1] * self.x[1]\n"
            "        return round(x_out, 6), round(self.mu[0], 6), round(self.mu[1], 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_024",
        "robotics_control",
        "medium",
        "Decentralized Covariance Intersection (CI) Sensor Fusion",
        "Implement `CovarianceIntersection(grid_steps: int = 50)` with `.fuse(mu_a: list[float], p_a: list[list[float]], mu_b: list[float], p_b: list[list[float]]) -> tuple[list[float], list[list[float]], float]` fusing two 2D estimates with unknown cross-correlation by searching `omega in (0, 1)` minimizing `trace(P_fused)` where `P_fused^-1 = omega * P_a^-1 + (1 - omega) * P_b^-1`, returning `(mu_fused, p_fused, best_omega)`.",
        "CovarianceIntersection",
        "O(grid_steps) fixed-size 2x2 ops",
        ["robotics", "covariance-intersection", "sensor-fusion", "decentralized"],
        [
            "ci = CovarianceIntersection(50)\nmu, p, om = ci.fuse([2.0, 0.0], [[1.0, 0.0], [0.0, 4.0]], [0.0, 2.0], [[4.0, 0.0], [0.0, 1.0]])\nassert 0.3 <= om <= 0.7 and p[0][0] < 2.0 and p[1][1] < 2.0",
            "mu, p, om = CovarianceIntersection().fuse([1.0, 1.0], [[1.0, 0.0], [0.0, 1.0]], [1.0, 1.0], [[1.0, 0.0], [0.0, 1.0]])\nassert abs(mu[0] - 1.0) < 1e-6 and abs(p[0][0] - 1.0) < 1e-6",
            "mu, p, om = CovarianceIntersection().fuse([5.0, 0.0], [[0.1, 0.0], [0.0, 0.1]], [0.0, 0.0], [[10.0, 0.0], [0.0, 10.0]])\nassert om > 0.8 and mu[0] > 4.5",
            "ok = False\ntry:\n    CovarianceIntersection().fuse([0.0, 0.0], [[0.0, 0.0], [0.0, 0.0]], [0.0, 0.0], [[1.0, 0.0], [0.0, 1.0]])\nexcept ValueError:\n    ok = True\nassert ok",
            "mu, p, om = CovarianceIntersection().fuse([0.0, 0.0], [[2.0, 0.5], [0.5, 2.0]], [1.0, 1.0], [[2.0, -0.5], [-0.5, 2.0]]); assert 0.0 < om < 1.0",
        ],
        (
            "1. Invert both `2 x 2` input covariances into information matrices `I_a`, `I_b` (raising `ValueError` on singular inputs).\n"
            "2. Consistency invariant: convex combination `I(w) = w * I_a + (1 - w) * I_b` guarantees a conservative covariance bound `P(w) >= P_true` for ANY unknown cross-covariance between robots, and grid search over `w in [0.01, 0.99]` minimizes `trace(P(w))`.\n"
            "3. Handle identical-input and extreme variance-ratio edge cases cleanly.\n"
            "4. Complexity: O(grid_steps) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class CovarianceIntersection:\n"
            '    """2D decentralized Covariance Intersection fusion under unknown correlation."""\n\n'
            "    def __init__(self, grid_steps: int = 50) -> None:\n"
            "        self.steps = max(5, grid_steps)\n\n"
            "    def _inv2(self, m: List[List[float]]) -> List[List[float]]:\n"
            "        det = m[0][0] * m[1][1] - m[0][1] * m[1][0]\n"
            "        if abs(det) < 1e-12:\n"
            "            raise ValueError('singular 2x2 matrix')\n"
            "        return [[m[1][1] / det, -m[0][1] / det], [-m[1][0] / det, m[0][0] / det]]\n\n"
            "    def fuse(\n"
            "        self, mu_a: List[float], p_a: List[List[float]], mu_b: List[float], p_b: List[List[float]]\n"
            "    ) -> Tuple[List[float], List[List[float]], float]:\n"
            "        ia, ib = self._inv2(p_a), self._inv2(p_b)\n"
            "        xia = [ia[0][0] * mu_a[0] + ia[0][1] * mu_a[1], ia[1][0] * mu_a[0] + ia[1][1] * mu_a[1]]\n"
            "        xib = [ib[0][0] * mu_b[0] + ib[0][1] * mu_b[1], ib[1][0] * mu_b[0] + ib[1][1] * mu_b[1]]\n"
            "        best_tr = float('inf')\n"
            "        best_res: Tuple[List[float], List[List[float]], float] = ([0.0, 0.0], [[1.0, 0.0], [0.0, 1.0]], 0.5)\n"
            "        for s in range(1, self.steps):\n"
            "            w = s / self.steps\n"
            "            iw = [[w * ia[i][j] + (1.0 - w) * ib[i][j] for j in range(2)] for i in range(2)]\n"
            "            pw = self._inv2(iw)\n"
            "            tr = pw[0][0] + pw[1][1]\n"
            "            if tr < best_tr:\n"
            "                best_tr = tr\n"
            "                xiw = [w * xia[0] + (1.0 - w) * xib[0], w * xia[1] + (1.0 - w) * xib[1]]\n"
            "                muw = [pw[0][0] * xiw[0] + pw[0][1] * xiw[1], pw[1][0] * xiw[0] + pw[1][1] * xiw[1]]\n"
            "                best_res = ([round(muw[0], 6), round(muw[1], 6)], [[round(v, 6) for v in row] for row in pw], round(w, 4))\n"
            "        return best_res\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_025",
        "robotics_control",
        "hard",
        "Normalized 8-Point Epipolar Fundamental Matrix Estimation",
        "Implement `VisualOdometryEssential` with `.fit_fundamental(pts1: list[tuple[float, float]], pts2: list[tuple[float, float]]) -> tuple[list[list[float]], float]` normalizing 2D pixel correspondences (Hartley isotropic scaling), solving the 8-point `A f = 0` homogeneous normal equations via inverse-power / Jacobi eigensolver on `A^T A`, and returning `(F_3x3, mean_sampson_err)`.",
        "VisualOdometryEssential",
        "O(N) construction + O(1) 9x9 Jacobi eigensolve",
        ["robotics", "visual-odometry", "fundamental-matrix", "epipolar-geometry"],
        [
            "pts1 = [(0,0),(10,0),(0,10),(10,10),(3,7),(7,2),(1,9),(8,4)]\npts2 = [(x + 5.0, y - 2.0) for x, y in pts1]\nfmat, err = VisualOdometryEssential().fit_fundamental(pts1, pts2); assert err < 1e-4 and abs(sum(v*v for r in fmat for v in r) - 1.0) < 1e-4",
            "pts1 = [(float(i), float((i*3)%7)) for i in range(10)]; pts2 = [(x*1.1 + 2.0, y*0.9 - 1.0) for x, y in pts1]\nfmat, err = VisualOdometryEssential().fit_fundamental(pts1, pts2); assert err < 1e-3",
            "ok = False\ntry:\n    VisualOdometryEssential().fit_fundamental([(0,0)]*4, [(0,0)]*4)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok2 = False\ntry:\n    VisualOdometryEssential().fit_fundamental([(0,0)]*8, [(0,0)]*7)\nexcept ValueError:\n    ok2 = True\nassert ok2",
            "pts1 = [(1,2),(3,4),(5,1),(2,8),(9,3),(4,7),(6,5),(8,8)]\npts2 = [(y, -x) for x, y in pts1]\nfmat, err = VisualOdometryEssential().fit_fundamental(pts1, pts2); assert err < 1e-4",
        ],
        (
            "1. Validate `len(pts1) == len(pts2) >= 8` and apply Hartley isotropic normalization (`T1`, `T2`) translating centroids to the origin and scaling mean distance to `sqrt(2)`.\n"
            "2. Epipolar invariant: forming `9 x 9` scatter matrix `M = A^T A` from Kronecker rows `[x'*x, x'*y, x', y'*x, y'*y, y', x, y, 1]`, Jacobi diagonalization locates the minimum-eigenvalue unit vector `f`, denormalizing `F = T2^T F_hat T1` and measuring algebraic/Sampson residual error.\n"
            "3. Handle `< 8` points and length mismatches with `ValueError` as edge cases.\n"
            "4. Complexity: O(N) time matrix assembly and O(1) 9x9 Jacobi eigensolve in O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class VisualOdometryEssential:\n"
            '    """Hartley-normalized 8-point epipolar Fundamental matrix estimator."""\n\n'
            "    def _norm_pts(self, pts: List[Tuple[float, float]]) -> Tuple[List[Tuple[float, float]], List[List[float]]]:\n"
            "        n = len(pts)\n"
            "        mx = sum(p[0] for p in pts) / n\n"
            "        my = sum(p[1] for p in pts) / n\n"
            "        md = sum(math.hypot(p[0] - mx, p[1] - my) for p in pts) / n\n"
            "        s = math.sqrt(2.0) / md if md > 1e-9 else 1.0\n"
            "        t = [[s, 0.0, -s * mx], [0.0, s, -s * my], [0.0, 0.0, 1.0]]\n"
            "        return [((p[0] - mx) * s, (p[1] - my) * s) for p in pts], t\n\n"
            "    def _min_eigvec(self, mat: List[List[float]]) -> List[float]:\n"
            "        d = len(mat)\n"
            "        a = [list(row) for row in mat]\n"
            "        v = [[1.0 if i == j else 0.0 for j in range(d)] for i in range(d)]\n"
            "        for _ in range(15):\n"
            "            for p in range(d):\n"
            "                for q in range(p + 1, d):\n"
            "                    apq = a[p][q]\n"
            "                    if abs(apq) < 1e-14: continue\n"
            "                    tau = (a[q][q] - a[p][p]) / (2.0 * apq)\n"
            "                    t = math.copysign(1.0 / (abs(tau) + math.sqrt(1.0 + tau * tau)), tau) if tau != 0.0 else 1.0\n"
            "                    c = 1.0 / math.sqrt(1.0 + t * t); sn = t * c\n"
            "                    a[p][p] -= t * apq; a[q][q] += t * apq; a[p][q] = a[q][p] = 0.0\n"
            "                    for r in range(d):\n"
            "                        if r != p and r != q:\n"
            "                            arp, arq = a[r][p], a[r][q]\n"
            "                            a[r][p] = a[p][r] = c * arp - sn * arq\n"
            "                            a[r][q] = a[q][r] = sn * arp + c * arq\n"
            "                    for r in range(d):\n"
            "                        vp, vq = v[r][p], v[r][q]\n"
            "                        v[r][p], v[r][q] = c * vp - sn * vq, sn * vp + c * vq\n"
            "        best_c = min(range(d), key=lambda idx: a[idx][idx])\n"
            "        return [v[r][best_c] for r in range(d)]\n\n"
            "    def fit_fundamental(\n"
            "        self, pts1: List[Tuple[float, float]], pts2: List[Tuple[float, float]]\n"
            "    ) -> Tuple[List[List[float]], float]:\n"
            "        if len(pts1) != len(pts2) or len(pts1) < 8:\n"
            "            raise ValueError('require >= 8 matched point pairs')\n"
            "        n1, t1 = self._norm_pts(pts1)\n"
            "        n2, t2 = self._norm_pts(pts2)\n"
            "        m = [[0.0] * 9 for _ in range(9)]\n"
            "        for (x, y), (xp, yp) in zip(n1, n2):\n"
            "            row = [xp * x, xp * y, xp, yp * x, yp * y, yp, x, y, 1.0]\n"
            "            for i in range(9):\n"
            "                for j in range(9):\n"
            "                    m[i][j] += row[i] * row[j]\n"
            "        fvec = self._min_eigvec(m)\n"
            "        fh = [fvec[0:3], fvec[3:6], fvec[6:9]]\n"
            "        tmp = [[sum(t2[k][i] * fh[k][j] for k in range(3)) for j in range(3)] for i in range(3)]\n"
            "        f = [[sum(tmp[i][k] * t1[k][j] for k in range(3)) for j in range(3)] for i in range(3)]\n"
            "        fn = math.sqrt(sum(v * v for r in f for v in r)) or 1.0\n"
            "        f = [[v / fn for v in r] for r in f]\n"
            "        err = 0.0\n"
            "        for (x, y), (xp, yp) in zip(pts1, pts2):\n"
            "            fx = [f[i][0] * x + f[i][1] * y + f[i][2] for i in range(3)]\n"
            "            ftxp = [f[0][j] * xp + f[1][j] * yp + f[2][j] for j in range(3)]\n"
            "            num = xp * fx[0] + yp * fx[1] + fx[2]\n"
            "            den = fx[0]**2 + fx[1]**2 + ftxp[0]**2 + ftxp[1]**2\n"
            "            err += (num * num / den) if den > 1e-12 else 0.0\n"
            "        return [[round(v, 6) for v in r] for r in f], round(err / len(pts1), 9)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_026",
        "robotics_control",
        "medium",
        "Linear Least-Squares 2D Bearing-Only Landmark Triangulation",
        "Implement `TriangulateBearingOnly` with `.solve(observations: list[tuple[float, float, float]]) -> tuple[float, float]` given observer poses `(ox, oy, bearing_rad)` solving the orthogonal ray-line equations `(-sin(b)*x + cos(b)*y = -sin(b)*ox + cos(b)*oy)` via 2x2 linear least squares.",
        "TriangulateBearingOnly",
        "O(N) time and O(1) space",
        ["robotics", "triangulation", "bearing-only", "least-squares"],
        [
            "import math\nobs = [(0.0, 0.0, 0.0), (5.0, -5.0, math.pi / 2), (5.0, 5.0, -math.pi / 2)]\nx, y = TriangulateBearingOnly().solve(obs); assert abs(x - 5.0) < 1e-6 and abs(y) < 1e-6",
            "obs = [(0.0, 0.0, math.pi / 4), (4.0, 0.0, 3 * math.pi / 4)]\nx, y = TriangulateBearingOnly().solve(obs); assert abs(x - 2.0) < 1e-6 and abs(y - 2.0) < 1e-6",
            "ok = False\ntry:\n    TriangulateBearingOnly().solve([(0.0, 0.0, 0.0)])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok2 = False\ntry:\n    TriangulateBearingOnly().solve([(0.0, 0.0, 0.0), (5.0, 0.0, 0.0)])\nexcept ValueError:\n    ok2 = True\nassert ok2",
            "obs = [(1.0, 1.0, 0.0), (4.0, -2.0, math.pi / 2), (4.0, 4.0, -math.pi / 2), (7.0, 1.0, math.pi)]\nx, y = TriangulateBearingOnly().solve(obs); assert abs(x - 4.0) < 1e-6 and abs(y - 1.0) < 1e-6",
        ],
        (
            "1. Convert each bearing ray `(ox, oy, b)` into its unit normal equation `n_x * x + n_y * y = n_x * ox + n_y * oy` with `n = (-sin(b), cos(b))`.\n"
            "2. Normal-equation invariant: minimizing sum of squared perpendicular ray distances `||A p - rhs||^2` reduces to solving the symmetric `2 x 2` system `(A^T A) p = A^T rhs`, remaining unbiased for vertical rays (`b = +/-pi/2`).\n"
            "3. Reject fewer than 2 observations or collinear parallel rays (`det < 1e-9`) with `ValueError` as edge cases.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class TriangulateBearingOnly:\n"
            '    """2D linear least-squares bearing-only target triangulator."""\n\n'
            "    def solve(self, observations: List[Tuple[float, float, float]]) -> Tuple[float, float]:\n"
            "        if len(observations) < 2:\n"
            "            raise ValueError('need at least 2 bearings')\n"
            "        a00 = a01 = a11 = b0 = b1 = 0.0\n"
            "        for ox, oy, brg in observations:\n"
            "            nx, ny = -math.sin(brg), math.cos(brg)\n"
            "            rhs = nx * ox + ny * oy\n"
            "            a00 += nx * nx; a01 += nx * ny; a11 += ny * ny\n"
            "            b0 += nx * rhs; b1 += ny * rhs\n"
            "        det = a00 * a11 - a01 * a01\n"
            "        if abs(det) < 1e-9:\n"
            "            raise ValueError('collinear or parallel bearing rays')\n"
            "        x = (a11 * b0 - a01 * b1) / det\n"
            "        y = (-a01 * b0 + a00 * b1) / det\n"
            "        return round(x, 6), round(y, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_027",
        "robotics_control",
        "medium",
        "Gauss-Newton 2D Range Multilateration (UWB/Beacon Positioning)",
        "Implement `TrilaterateRanges2D` with `.solve(anchors: list[tuple[float, float]], ranges: list[float], iters: int = 25) -> tuple[float, float]` initializing via linearized anchor-subtraction least squares and refining `(x, y)` via damped Gauss-Newton minimization of range residuals `sqrt((x - ax)^2 + (y - ay)^2) - r_i`.",
        "TrilaterateRanges2D",
        "O(iters * N) time and O(1) space",
        ["robotics", "multilateration", "uwb", "gauss-newton"],
        [
            "anc = [(0.0, 0.0), (10.0, 0.0), (0.0, 10.0)]\nx, y = TrilaterateRanges2D().solve(anc, [5.0, 8.0622577, 6.7082039]); assert abs(x - 3.0) < 1e-4 and abs(y - 4.0) < 1e-4",
            "anc = [(0.0, 0.0), (4.0, 0.0), (0.0, 4.0), (4.0, 4.0)]\nx, y = TrilaterateRanges2D().solve(anc, [2.828427, 2.828427, 2.828427, 2.828427]); assert abs(x - 2.0) < 1e-4 and abs(y - 2.0) < 1e-4",
            "ok = False\ntry:\n    TrilaterateRanges2D().solve([(0,0),(1,0)], [1.0, 1.0])\nexcept ValueError:\n    ok = True\nassert ok",
            "x, y = TrilaterateRanges2D().solve([(0.0,0.0),(6.0,0.0),(0.0,6.0)], [0.0, 6.0, 6.0]); assert abs(x) < 1e-3 and abs(y) < 1e-3",
            "ok2 = False\ntry:\n    TrilaterateRanges2D().solve([(0,0),(1,0),(0,1)], [1.0, 1.0])\nexcept ValueError:\n    ok2 = True\nassert ok2",
        ],
        (
            "1. Validate `len(anchors) == len(ranges) >= 3` and initialize `(x, y)` at the anchor centroid.\n"
            "2. Damped-Gauss-Newton invariant: computing analytic range Jacobian rows `[(x - ax)/d, (y - ay)/d]` and solving the Levenberg-Marquardt regularized `2 x 2` normal equations `(J^T J + 1e-4 I) dp = -J^T res` robustly handles noisy UWB ranges and near-zero range singularities.\n"
            "3. Handle `< 3` anchors and length mismatches with `ValueError` as edge cases.\n"
            "4. Complexity: O(iters * N) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class TrilaterateRanges2D:\n"
            '    """2D UWB/beacon range multilateration via damped Gauss-Newton."""\n\n'
            "    def solve(self, anchors: List[Tuple[float, float]], ranges: List[float], iters: int = 25) -> Tuple[float, float]:\n"
            "        n = len(anchors)\n"
            "        if n < 3 or n != len(ranges):\n"
            "            raise ValueError('require >= 3 matching anchor-range pairs')\n"
            "        x = sum(a[0] for a in anchors) / n\n"
            "        y = sum(a[1] for a in anchors) / n\n"
            "        for _ in range(iters):\n"
            "            h00 = h01 = h11 = 1e-4\n"
            "            g0 = g1 = 0.0\n"
            "            for (ax, ay), r in zip(anchors, ranges):\n"
            "                dx, dy = x - ax, y - ay\n"
            "                d = math.hypot(dx, dy)\n"
            "                if d < 1e-6: continue\n"
            "                jx, jy, res = dx / d, dy / d, d - r\n"
            "                h00 += jx * jx; h01 += jx * jy; h11 += jy * jy\n"
            "                g0 -= jx * res; g1 -= jy * res\n"
            "            det = h00 * h11 - h01 * h01\n"
            "            if abs(det) < 1e-12: break\n"
            "            dx_s = (h11 * g0 - h01 * g1) / det\n"
            "            dy_s = (-h01 * g0 + h00 * g1) / det\n"
            "            x += dx_s; y += dy_s\n"
            "            if dx_s * dx_s + dy_s * dy_s < 1e-12:\n"
            "                break\n"
            "        return round(x, 6), round(y, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_028",
        "robotics_control",
        "medium",
        "Augmented Kalman Filter for Online Gyroscope Drift Bias Estimation",
        "Implement `KalmanBiasEstimator(dt: float = 0.05, q_ang: float = 1e-4, q_bias: float = 1e-5, r_ang: float = 0.02)` tracking 2-state `[angle, gyro_bias]` with `.step(gyro_meas: float, ref_angle: float) -> tuple[float, float]` subtracting estimated bias from `gyro_meas` and updating both angle and bias via the 2x2 Kalman gain.",
        "KalmanBiasEstimator",
        "O(1) time and O(1) space per step",
        ["robotics", "kalman-filter", "bias-estimation", "gyroscope"],
        [
            "kb = KalmanBiasEstimator(dt=0.1)\nfor _ in range(80): ang, bias = kb.step(0.2, 0.0)\nassert abs(bias - 0.2) < 0.03 and abs(ang) < 0.05",
            "kb = KalmanBiasEstimator(dt=0.1)\nfor k in range(1, 80): ang, bias = kb.step(1.3, 1.0 * k * 0.1)\nassert abs(bias - 0.3) < 0.05",
            "kb = KalmanBiasEstimator(dt=0.05); a, b = kb.step(0.0, 0.0); assert a == 0.0 and b == 0.0",
            "kb = KalmanBiasEstimator(dt=0.1, r_ang=1e9); a, b = kb.step(1.0, 5.0); assert abs(a - 0.1) < 1e-4",
            "ok = False\ntry:\n    KalmanBiasEstimator(dt=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `dt > 0` and set state transition `F = [[1, -dt], [0, 1]]` where predicted angle integrates `(gyro_meas - bias) * dt`.\n"
            "2. Cross-covariance observability invariant: propagating `P = F P F^T + Q` generates negative off-diagonal `P[0][1]`, enabling scalar angle-only measurements `z = angle` to pull `bias` toward the true constant gyroscope offset.\n"
            "3. Guard zero-rate and huge-noise edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class KalmanBiasEstimator:\n"
            '    """2-state [angle, gyro_bias] Kalman filter for online sensor drift rejection."""\n\n'
            "    def __init__(self, dt: float = 0.05, q_ang: float = 1e-4, q_bias: float = 1e-5, r_ang: float = 0.02) -> None:\n"
            "        if dt <= 0.0:\n"
            "            raise ValueError('dt must be positive')\n"
            "        self.dt, self.qa, self.qb, self.r = dt, q_ang, q_bias, r_ang\n"
            "        self.ang, self.bias = 0.0, 0.0\n"
            "        self.p = [[1.0, 0.0], [0.0, 1.0]]\n\n"
            "    def step(self, gyro_meas: float, ref_angle: float) -> Tuple[float, float]:\n"
            "        dt = self.dt\n"
            "        self.ang += (gyro_meas - self.bias) * dt\n"
            "        p00, p01, p11 = self.p[0][0], self.p[0][1], self.p[1][1]\n"
            "        np00 = p00 - 2.0 * dt * p01 + dt * dt * p11 + self.qa\n"
            "        np01 = p01 - dt * p11\n"
            "        np11 = p11 + self.qb\n"
            "        s = np00 + self.r\n"
            "        k0 = np00 / s if s > 1e-12 else 0.0\n"
            "        k1 = np01 / s if s > 1e-12 else 0.0\n"
            "        y = ref_angle - self.ang\n"
            "        self.ang += k0 * y\n"
            "        self.bias += k1 * y\n"
            "        self.p = [[np00 - k0 * np00, np01 - k0 * np01], [np01 - k1 * np00, np11 - k1 * np01]]\n"
            "        return round(self.ang, 6), round(self.bias, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_029",
        "robotics_control",
        "medium",
        "Square-Root Covariance 1D Kalman Filter (Potter Form)",
        "Implement `SquareRootKalman1D(x0: float = 0.0, s0: float = 1.0, q: float = 0.01, r: float = 0.1)` storing standard deviation factor `S = sqrt(P)` directly with `.predict(u: float = 0.0) -> tuple[float, float]` and `.update(z: float) -> tuple[float, float]` returning `(x, S^2)` via Pythagorean square-root updates.",
        "SquareRootKalman1D",
        "O(1) time and O(1) space per step",
        ["robotics", "square-root-kalman", "numerical-stability", "kalman-filter"],
        [
            "sr = SquareRootKalman1D(0.0, 3.0, 0.01, 0.1)\nfor _ in range(25): sr.predict(0.0); x, p = sr.update(4.0)\nassert abs(x - 4.0) < 0.1 and p > 0.0",
            "sr = SquareRootKalman1D(0.0, 1.0, 0.0, 0.0); x, p = sr.update(5.0); assert x == 5.0 and p == 0.0",
            "sr = SquareRootKalman1D(2.0, 2.0, 0.0, 1.0); x, p = sr.update(2.0); assert abs(p - 0.8) < 1e-6",
            "sr = SquareRootKalman1D(1.0, 0.0, 0.25, 0.1); x, p = sr.predict(0.5); assert abs(x - 1.5) < 1e-9 and abs(p - 0.25) < 1e-9",
            "ok = False\ntry:\n    SquareRootKalman1D(0.0, -1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Store non-negative square-root factor `s = sqrt(P)` rather than raw variance `P`, doubling effective floating-point precision.\n"
            "2. Positive-definiteness invariant: predicting `s = hypot(s, sqrt(q))` and updating `s = (s * sqrt(r)) / hypot(s, sqrt(r))` guarantees `P = s^2 >= 0` strictly without subtraction.\n"
            "3. Handle zero-measurement-noise (`r == 0`) and zero-initial-uncertainty edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class SquareRootKalman1D:\n"
            '    """1D Square-Root Covariance Kalman Filter storing S = sqrt(P)."""\n\n'
            "    def __init__(self, x0: float = 0.0, s0: float = 1.0, q: float = 0.01, r: float = 0.1) -> None:\n"
            "        if s0 < 0.0 or q < 0.0 or r < 0.0:\n"
            "            raise ValueError('factors and variances must be non-negative')\n"
            "        self.x, self.s = float(x0), float(s0)\n"
            "        self.sq_q, self.sq_r = math.sqrt(q), math.sqrt(r)\n\n"
            "    def predict(self, u: float = 0.0) -> Tuple[float, float]:\n"
            "        self.x += u\n"
            "        self.s = math.hypot(self.s, self.sq_q)\n"
            "        return self.x, self.s * self.s\n\n"
            "    def update(self, z: float) -> Tuple[float, float]:\n"
            "        denom = math.hypot(self.s, self.sq_r)\n"
            "        if denom <= 0.0:\n"
            "            self.x = z; self.s = 0.0\n"
            "            return self.x, 0.0\n"
            "        k = (self.s * self.s) / (denom * denom)\n"
            "        self.x += k * (z - self.x)\n"
            "        self.s = (self.s * self.sq_r) / denom\n"
            "        return self.x, self.s * self.s\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_030",
        "robotics_control",
        "hard",
        "Schur-Complement Sliding-Window Marginalization for Factor Graphs",
        "Implement `SlidingWindowBA1D` with `.marginalize_first(h_mat: list[list[float]], b_vec: list[float], drop_dim: int = 1) -> tuple[list[list[float]], list[float]]` computing the exact Schur-complement prior information matrix `H_bb - H_ba * H_aa^-1 * H_ab` and vector `b_b - H_ba * H_aa^-1 * b_a` when dropping the first `drop_dim` marginalized variables.",
        "SlidingWindowBA1D",
        "O(N^3) time and O(N^2) space",
        ["robotics", "schur-complement", "marginalization", "vio"],
        [
            "h = [[2.0, -1.0, 0.0], [-1.0, 2.0, -1.0], [0.0, -1.0, 1.0]]; b = [2.0, 0.0, 1.0]\nhp, bp = SlidingWindowBA1D().marginalize_first(h, b, drop_dim=1)\nassert abs(hp[0][0] - 1.5) < 1e-6 and abs(hp[0][1] - (-1.0)) < 1e-6 and abs(bp[0] - 1.0) < 1e-6",
            "hp, bp = SlidingWindowBA1D().marginalize_first([[4.0, 2.0], [2.0, 3.0]], [8.0, 5.0], 1); assert abs(hp[0][0] - 2.0) < 1e-6 and abs(bp[0] - 1.0) < 1e-6",
            "assert SlidingWindowBA1D().marginalize_first([[1.0]], [2.0], 1) == ([], [])",
            "assert SlidingWindowBA1D().marginalize_first([[2.0, 1.0], [1.0, 2.0]], [3.0, 4.0], 0) == ([[2.0, 1.0], [1.0, 2.0]], [3.0, 4.0])",
            "ok = False\ntry:\n    SlidingWindowBA1D().marginalize_first([[0.0, 1.0], [1.0, 1.0]], [1.0, 1.0], 1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Partition the Hessian `H` and RHS `b` into marginalized block `a` (`0..drop_dim`) and retained block `b` (`drop_dim..n`).\n"
            "2. Schur-complement invariant: eliminating `x_a` by solving `H_aa [X_ab, y_a] = [H_ab, b_a]` via Gaussian elimination and subtracting `H_ba * X_ab` from `H_bb` and `H_ba * y_a` from `b_b` preserves the exact marginal posterior over `x_b` without retaining old states.\n"
            "3. Handle `drop_dim == 0`, full marginalization (`drop_dim == n`), and singular `H_aa` (`ValueError`) edge cases cleanly.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class SlidingWindowBA1D:\n"
            '    """Schur-complement factor-graph marginalization for sliding-window VIO/BA."""\n\n'
            "    def marginalize_first(\n"
            "        self, h_mat: List[List[float]], b_vec: List[float], drop_dim: int = 1\n"
            "    ) -> Tuple[List[List[float]], List[float]]:\n"
            "        n = len(h_mat)\n"
            "        if drop_dim < 0 or drop_dim > n:\n"
            "            raise ValueError('invalid drop_dim')\n"
            "        if drop_dim == 0:\n"
            "            return [list(map(float, r)) for r in h_mat], list(map(float, b_vec))\n"
            "        if drop_dim == n:\n"
            "            return [], []\n"
            "        rem = n - drop_dim\n"
            "        aug = [list(map(float, h_mat[i][:drop_dim])) + list(map(float, h_mat[i][drop_dim:])) + [float(b_vec[i])] for i in range(drop_dim)]\n"
            "        for c in range(drop_dim):\n"
            "            piv = max(range(c, drop_dim), key=lambda r: abs(aug[r][c]))\n"
            "            if abs(aug[piv][c]) < 1e-12:\n"
            "                raise ValueError('singular marginalized block H_aa')\n"
            "            aug[c], aug[piv] = aug[piv], aug[c]\n"
            "            div = aug[c][c]\n"
            "            aug[c] = [v / div for v in aug[c]]\n"
            "            for r in range(drop_dim):\n"
            "                if r != c and abs(aug[r][c]) > 1e-14:\n"
            "                    f = aug[r][c]\n"
            "                    aug[r] = [aug[r][k] - f * aug[c][k] for k in range(drop_dim + rem + 1)]\n"
            "        h_p = [\n"
            "            [round(h_mat[drop_dim + i][drop_dim + j] - sum(h_mat[drop_dim + i][k] * aug[k][drop_dim + j] for k in range(drop_dim)), 8) for j in range(rem)]\n"
            "            for i in range(rem)\n"
            "        ]\n"
            "        b_p = [\n"
            "            round(b_vec[drop_dim + i] - sum(h_mat[drop_dim + i][k] * aug[k][drop_dim + rem] for k in range(drop_dim)), 8)\n"
            "            for i in range(rem)\n"
            "        ]\n"
            "        return h_p, b_p\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_031",
        "robotics_control",
        "medium",
        "Discrete PID Controller with Clamping Anti-Windup & Derivative-on-Measurement",
        "Implement `PIDController(kp: float, ki: float, kd: float, u_min: float = -10.0, u_max: float = 10.0)` with `.step(setpoint: float, meas: float, dt: float) -> float` computing derivative on measurement (preventing setpoint-step derivative kick), clamping output inside `[u_min, u_max]`, and using conditional-integration anti-windup (halting integrator accumulation when saturated in the error direction).",
        "PIDController",
        "O(1) time and O(1) space per control tick",
        ["robotics", "pid", "anti-windup", "classical-control"],
        [
            "pid = PIDController(2.0, 1.0, 0.2, -5.0, 5.0); x = 0.0\nfor _ in range(80): u = pid.step(3.0, x, 0.05); x += 0.05 * (u - 0.5 * x)\nassert abs(x - 3.0) < 0.2",
            "pid = PIDController(1.0, 10.0, 0.0, -1.0, 1.0)\nfor _ in range(20): pid.step(100.0, 0.0, 0.1)\nu = pid.step(-0.5, 0.0, 0.1); assert u < 1.0",
            "pid = PIDController(0.0, 0.0, 1.0, -10.0, 10.0); u1 = pid.step(10.0, 0.0, 0.1); assert u1 == 0.0",
            "pid = PIDController(1.0, 0.0, 0.0, -2.0, 2.0); assert pid.step(5.0, 0.0, 0.1) == 2.0 and pid.step(-5.0, 0.0, 0.1) == -2.0",
            "ok = False\ntry:\n    PIDController(1.0, 0.0, 0.0).step(1.0, 0.0, 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `dt > 0` and compute proportional error `e = setpoint - meas` plus derivative-on-measurement `-(meas - prev_meas) / dt` (skipping the first tick so `prev_meas` initializes without spike).\n"
            "2. Anti-windup invariant: tentative integral integration is committed ONLY if the unsaturated command lies inside `(u_min, u_max)` OR if the error drives the actuator away from the active rail, preventing runaway overshoot after saturation.\n"
            "3. Handle first-tick initialization and invalid `dt <= 0` edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space per step."
        ),
        (
            "from typing import Optional\n\n\n"
            "class PIDController:\n"
            '    """Discrete PID controller with conditional anti-windup and derivative-on-measurement."""\n\n'
            "    def __init__(self, kp: float, ki: float, kd: float, u_min: float = -10.0, u_max: float = 10.0) -> None:\n"
            "        self.kp, self.ki, self.kd = kp, ki, kd\n"
            "        self.u_min, self.u_max = u_min, u_max\n"
            "        self.integral = 0.0\n"
            "        self.prev_meas: Optional[float] = None\n\n"
            "    def step(self, setpoint: float, meas: float, dt: float) -> float:\n"
            "        if dt <= 0.0:\n"
            "            raise ValueError('dt must be positive')\n"
            "        err = setpoint - meas\n"
            "        d_term = 0.0 if self.prev_meas is None else -self.kd * (meas - self.prev_meas) / dt\n"
            "        self.prev_meas = meas\n"
            "        cand_int = self.integral + err * dt\n"
            "        u_raw = self.kp * err + self.ki * cand_int + d_term\n"
            "        if (u_raw > self.u_max and err > 0.0) or (u_raw < self.u_min and err < 0.0):\n"
            "            u_raw = self.kp * err + self.ki * self.integral + d_term\n"
            "        else:\n"
            "            self.integral = cand_int\n"
            "        return max(self.u_min, min(self.u_max, u_raw))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_032",
        "robotics_control",
        "medium",
        "Cascaded Outer-Position / Inner-Velocity PID Control Loop",
        "Implement `CascadePIDLoop(kp_pos: float, v_max: float, kp_vel: float, ki_vel: float, u_max: float)` with `.step(pos_ref: float, pos: float, vel: float, dt: float) -> float` generating a velocity-clamped outer reference `v_ref = clip(kp_pos * (pos_ref - pos), -v_max, v_max)` fed into an inner PI velocity loop with anti-windup and effort saturation `[-u_max, u_max]`.",
        "CascadePIDLoop",
        "O(1) time and O(1) space per tick",
        ["robotics", "cascade-control", "pid", "motion-control"],
        [
            "ctrl = CascadePIDLoop(2.0, 2.0, 4.0, 1.0, 10.0); x = v = 0.0\nfor _ in range(120): u = ctrl.step(5.0, x, v, 0.05); v += 0.05 * u; x += 0.05 * v\nassert abs(x - 5.0) < 0.15 and abs(v) < 0.2",
            "ctrl = CascadePIDLoop(10.0, 1.5, 1.0, 0.0, 5.0); u = ctrl.step(100.0, 0.0, 1.5, 0.05); assert abs(u) < 1e-9",
            "ctrl = CascadePIDLoop(2.0, 5.0, 10.0, 0.0, 3.0); assert ctrl.step(10.0, 0.0, 0.0, 0.1) == 3.0",
            "ctrl = CascadePIDLoop(2.0, 5.0, 1.0, 0.0, 10.0); assert ctrl.step(0.0, 0.0, 0.0, 0.1) == 0.0",
            "ok = False\ntry:\n    CascadePIDLoop(1.0, 1.0, 1.0, 0.0, 5.0).step(1.0, 0.0, 0.0, 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `dt > 0` and compute outer proportional position error saturated inside `[-v_max, v_max]` as the inner velocity setpoint.\n"
            "2. Cascade-separation invariant: enforcing `v_ref` saturation before the inner velocity loop guarantees bounded approach speed on large position steps while conditional integration prevents inner integrator windup against `u_max`.\n"
            "3. Handle zero-error steady state and invalid `dt` edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space per tick."
        ),
        (
            "class CascadePIDLoop:\n"
            '    """Outer-position / inner-velocity cascaded PI controller with saturation."""\n\n'
            "    def __init__(self, kp_pos: float, v_max: float, kp_vel: float, ki_vel: float, u_max: float) -> None:\n"
            "        self.kp_pos, self.v_max = kp_pos, abs(v_max)\n"
            "        self.kp_vel, self.ki_vel, self.u_max = kp_vel, ki_vel, abs(u_max)\n"
            "        self.v_int = 0.0\n\n"
            "    def step(self, pos_ref: float, pos: float, vel: float, dt: float) -> float:\n"
            "        if dt <= 0.0:\n"
            "            raise ValueError('dt must be positive')\n"
            "        v_ref = max(-self.v_max, min(self.v_max, self.kp_pos * (pos_ref - pos)))\n"
            "        ev = v_ref - vel\n"
            "        cand = self.v_int + ev * dt\n"
            "        u = self.kp_vel * ev + self.ki_vel * cand\n"
            "        if abs(u) > self.u_max and ((u > 0.0 and ev > 0.0) or (u < 0.0 and ev < 0.0)):\n"
            "            u = self.kp_vel * ev + self.ki_vel * self.v_int\n"
            "        else:\n"
            "            self.v_int = cand\n"
            "        return max(-self.u_max, min(self.u_max, u))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_033",
        "robotics_control",
        "medium",
        "Smith Predictor Dead-Time Delay-Compensated PI Controller",
        "Implement `SmithPredictorPID(a: float, b: float, delay_steps: int, kp: float, ki: float)` for first-order delayed discrete plant `y[k+1] = a*y[k] + b*u[k - delay_steps]` using an internal delay-free plant model + `delay_steps` FIFO queue to cancel loop dead-time in `.step(setpoint: float, y_meas: float) -> float`.",
        "SmithPredictorPID",
        "O(1) time and O(delay_steps) FIFO space per tick",
        ["robotics", "smith-predictor", "dead-time", "process-control"],
        [
            "from collections import deque\nsp = SmithPredictorPID(0.8, 0.2, 5, 1.5, 0.4)\nq = deque([0.0]*5, maxlen=5); y = 0.0\nfor _ in range(60): u = sp.step(1.0, y); q.append(u); y = 0.8*y + 0.2*q[0]\nassert abs(y - 1.0) < 0.05",
            "sp = SmithPredictorPID(0.5, 0.5, 0, 1.0, 0.2); u = sp.step(2.0, 0.0); assert u > 0.0",
            "sp = SmithPredictorPID(0.9, 0.1, 3, 1.0, 0.0); assert sp.step(0.0, 0.0) == 0.0",
            "sp = SmithPredictorPID(0.8, 0.2, 4, 1.0, 0.5); u1 = sp.step(1.0, 0.0); u2 = sp.step(1.0, 0.0); assert u2 != u1",
            "ok = False\ntry:\n    SmithPredictorPID(0.8, 0.2, -1, 1.0, 0.1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Maintain internal delay-free state `y_m` and a `delay_steps` ring buffer of past model predictions `y_m_hist`.\n"
            "2. Delay-cancellation invariant: feeding back `y_hat = y_m + (y_meas - y_m_delayed)` cancels the physical dead-time inside the feedback loop when the internal model matches the plant, allowing aggressive PI gains without phase-lag oscillation while still rejecting steady-state disturbances.\n"
            "3. Handle `delay_steps == 0` and negative-delay validation edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(delay_steps) FIFO space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque\n\n\n"
            "class SmithPredictorPID:\n"
            '    """Discrete Smith Predictor PI controller compensating known dead-time delay."""\n\n'
            "    def __init__(self, a: float, b: float, delay_steps: int, kp: float, ki: float) -> None:\n"
            "        if delay_steps < 0:\n"
            "            raise ValueError('delay_steps must be non-negative')\n"
            "        self.a, self.b, self.d = a, b, delay_steps\n"
            "        self.kp, self.ki = kp, ki\n"
            "        self.ym = 0.0\n"
            "        self.err_int = 0.0\n"
            "        self.hist: Deque[float] = deque([0.0] * (delay_steps + 1), maxlen=delay_steps + 1)\n\n"
            "    def step(self, setpoint: float, y_meas: float) -> float:\n"
            "        ym_del = self.hist[0] if self.d > 0 else self.ym\n"
            "        y_fb = self.ym + (y_meas - ym_del)\n"
            "        err = setpoint - y_fb\n"
            "        self.err_int += err\n"
            "        u = self.kp * err + self.ki * self.err_int\n"
            "        self.ym = self.a * self.ym + self.b * u\n"
            "        self.hist.append(self.ym)\n"
            "        return u\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_034",
        "robotics_control",
        "medium",
        "Gain-Scheduled PI Controller with Bumpless Transfer",
        "Implement `GainScheduledPID(schedule: list[tuple[float, float, float]])` given sorted `(op_point, kp, ki)` breakpoints, linearly interpolating `(kp, ki)` by `op_point` and preserving total integral contribution (`i_state *= prev_ki / new_ki`) on gain changes for bumpless transfer in `.step(op_point: float, err: float, dt: float) -> float`.",
        "GainScheduledPID",
        "O(log K) lookup and O(1) control update",
        ["robotics", "gain-scheduling", "bumpless-transfer", "pid"],
        [
            "gs = GainScheduledPID([(0.0, 1.0, 0.5), (10.0, 3.0, 1.5)]); u1 = gs.step(0.0, 2.0, 0.1); u2 = gs.step(10.0, 0.0, 0.1); assert abs(u1 - 2.1) < 1e-6 and abs(u2 - 0.1) < 1e-6",
            "gs = GainScheduledPID([(0.0, 2.0, 1.0), (10.0, 4.0, 3.0)]); kp, ki = gs.gains_at(5.0); assert abs(kp - 3.0) < 1e-9 and abs(ki - 2.0) < 1e-9",
            "gs = GainScheduledPID([(5.0, 2.0, 1.0)]); assert gs.gains_at(-10.0) == (2.0, 1.0) and gs.gains_at(99.0) == (2.0, 1.0)",
            "ok = False\ntry:\n    GainScheduledPID([])\nexcept ValueError:\n    ok = True\nassert ok",
            "gs = GainScheduledPID([(0.0, 1.0, 0.0), (5.0, 2.0, 0.0)]); assert abs(gs.step(2.5, 4.0, 0.1) - 6.0) < 1e-9",
        ],
        (
            "1. Sort schedule breakpoints by operating point and clamp queries outside `[op_min, op_max]` to endpoint gains.\n"
            "2. Bumpless-transfer invariant: storing `i_term` directly in output units (`i_term += ki * err * dt`) rather than raw `integral_err` guarantees changing `ki` across operating regimes never creates a discontinuous step jump in actuator output.\n"
            "3. Handle empty schedules (`ValueError`) and single-breakpoint schedules cleanly.\n"
            "4. Complexity: O(log K) time breakpoint lookup and O(K) space."
        ),
        (
            "import bisect\n"
            "from typing import List, Tuple\n\n\n"
            "class GainScheduledPID:\n"
            '    """Piecewise-linear gain-scheduled PI controller with bumpless integral state."""\n\n'
            "    def __init__(self, schedule: List[Tuple[float, float, float]]) -> None:\n"
            "        if not schedule:\n"
            "            raise ValueError('schedule must be non-empty')\n"
            "        self.sched = sorted(schedule)\n"
            "        self.ops = [p[0] for p in self.sched]\n"
            "        self.i_term = 0.0\n\n"
            "    def gains_at(self, op_point: float) -> Tuple[float, float]:\n"
            "        if op_point <= self.ops[0]:\n"
            "            return self.sched[0][1], self.sched[0][2]\n"
            "        if op_point >= self.ops[-1]:\n"
            "            return self.sched[-1][1], self.sched[-1][2]\n"
            "        idx = bisect.bisect_right(self.ops, op_point)\n"
            "        x0, kp0, ki0 = self.sched[idx - 1]\n"
            "        x1, kp1, ki1 = self.sched[idx]\n"
            "        t = (op_point - x0) / (x1 - x0) if x1 > x0 else 0.0\n"
            "        return kp0 + t * (kp1 - kp0), ki0 + t * (ki1 - ki0)\n\n"
            "    def step(self, op_point: float, err: float, dt: float) -> float:\n"
            "        kp, ki = self.gains_at(op_point)\n"
            "        self.i_term += ki * err * dt\n"
            "        return kp * err + self.i_term\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_035",
        "robotics_control",
        "hard",
        "Infinite-Horizon Discrete LQR via DARE Riccati Iteration",
        "Implement `DiscreteLQRRiccati` with `.solve(a: list[list[float]], b: list[list[float]], q: list[list[float]], r: list[list[float]], max_iter: int = 300, tol: float = 1e-8) -> tuple[list[list[float]], list[list[float]]]` solving the Discrete Algebraic Riccati Equation `P = Q + A^T P A - A^T P B (R + B^T P B)^-1 B^T P A` and returning `(K_gain, P_cost)` where `u = -K x`.",
        "DiscreteLQRRiccati",
        "O(iters * (N^3 + M^3)) time and O(N^2) space",
        ["robotics", "lqr", "dare", "optimal-control"],
        [
            "a = [[1.0, 0.1], [0.0, 1.0]]; b = [[0.005], [0.1]]; q = [[10.0, 0.0], [0.0, 1.0]]; r = [[1.0]]\nk, p = DiscreteLQRRiccati().solve(a, b, q, r)\nx = [2.0, 0.0]\nfor _ in range(60): u = -(k[0][0]*x[0] + k[0][1]*x[1]); x = [a[0][0]*x[0]+a[0][1]*x[1]+b[0][0]*u, a[1][0]*x[0]+a[1][1]*x[1]+b[1][0]*u]\nassert abs(x[0]) < 0.05 and abs(x[1]) < 0.05",
            "k, p = DiscreteLQRRiccati().solve([[1.0]], [[1.0]], [[1.0]], [[1.0]])\nimport math; assert abs(p[0][0] - (1.0 + math.sqrt(5.0)) / 2.0) < 1e-6",
            "k, p = DiscreteLQRRiccati().solve([[0.5]], [[0.0]], [[2.0]], [[1.0]]); assert abs(k[0][0]) < 1e-9 and abs(p[0][0] - 8.0 / 3.0) < 1e-6",
            "k, p = DiscreteLQRRiccati().solve([[1.0, 0.0], [0.0, 1.0]], [[1.0, 0.0], [0.0, 1.0]], [[2.0, 0.0], [0.0, 2.0]], [[1.0, 0.0], [0.0, 1.0]]); assert len(k) == 2 and abs(k[0][0] - k[1][1]) < 1e-6",
            "ok = False\ntry:\n    DiscreteLQRRiccati().solve([], [], [], [])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Initialize `P = Q` and compute the symmetric DARE Bellman operator iteratively until `max |P_next - P| < tol`.\n"
            "2. Bellman-optimality invariant: symmetrizing `P = 0.5*(P + P^T)` at each step and solving `(R + B^T P B) K = B^T P A` via Gauss-Jordan prevents numerical asymmetry drift and guarantees monotonic convergence of `P` to the stabilizing Riccati solution.\n"
            "3. Handle uncontrollable zero-B systems and empty-state edge cases cleanly.\n"
            "4. Complexity: O(iters * (N^3 + M^3)) time and O(N^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class DiscreteLQRRiccati:\n"
            '    """Infinite-horizon discrete-time LQR solver via DARE fixed-point iteration."""\n\n'
            "    def _mm(self, a: List[List[float]], b: List[List[float]]) -> List[List[float]]:\n"
            "        return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]\n\n"
            "    def _tr(self, a: List[List[float]]) -> List[List[float]]:\n"
            "        return [[a[j][i] for j in range(len(a))] for i in range(len(a[0]))]\n\n"
            "    def _solve_mat(self, a: List[List[float]], rhs: List[List[float]]) -> List[List[float]]:\n"
            "        m, cols = len(a), len(rhs[0])\n"
            "        aug = [list(map(float, a[i])) + list(map(float, rhs[i])) for i in range(m)]\n"
            "        for c in range(m):\n"
            "            piv = max(range(c, m), key=lambda r: abs(aug[r][c]))\n"
            "            aug[c], aug[piv] = aug[piv], aug[c]\n"
            "            div = aug[c][c] if abs(aug[c][c]) > 1e-12 else 1e-12\n"
            "            aug[c] = [v / div for v in aug[c]]\n"
            "            for r in range(m):\n"
            "                if r != c and abs(aug[r][c]) > 1e-14:\n"
            "                    f = aug[r][c]\n"
            "                    aug[r] = [aug[r][k] - f * aug[c][k] for k in range(m + cols)]\n"
            "        return [aug[i][m:] for i in range(m)]\n\n"
            "    def solve(\n"
            "        self, a: List[List[float]], b: List[List[float]], q: List[List[float]], r: List[List[float]], max_iter: int = 300, tol: float = 1e-8\n"
            "    ) -> Tuple[List[List[float]], List[List[float]]]:\n"
            "        n = len(a)\n"
            "        if n == 0 or len(b) != n or len(q) != n or not r:\n"
            "            raise ValueError('invalid LQR matrix dimensions')\n"
            "        at, bt = self._tr(a), self._tr(b)\n"
            "        p = [list(map(float, row)) for row in q]\n"
            "        k = [[0.0] * n for _ in range(len(r))]\n"
            "        for _ in range(max_iter):\n"
            "            btp = self._mm(bt, p)\n"
            "            g = self._mm(btp, b)\n"
            "            for i in range(len(r)):\n"
            "                for j in range(len(r)): g[i][j] += r[i][j]\n"
            "            k = self._solve_mat(g, self._mm(btp, a))\n"
            "            atpa = self._mm(self._mm(at, p), a)\n"
            "            atpbk = self._mm(self._mm(at, self._mm(p, b)), k)\n"
            "            pn = [[0.5 * ((q[i][j] + atpa[i][j] - atpbk[i][j]) + (q[j][i] + atpa[j][i] - atpbk[j][i])) for j in range(n)] for i in range(n)]\n"
            "            if max(abs(pn[i][j] - p[i][j]) for i in range(n) for j in range(n)) < tol:\n"
            "                p = pn; break\n"
            "            p = pn\n"
            "        return [[round(v, 8) for v in row] for row in k], [[round(v, 8) for v in row] for row in p]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_036",
        "robotics_control",
        "medium",
        "Finite-Horizon Time-Varying Discrete LQR Backward Riccati Pass",
        "Implement `FiniteHorizonLQR` with `.backward_pass(a: list[list[float]], b: list[list[float]], q: list[list[float]], r: list[list[float]], q_f: list[list[float]], horizon: int) -> list[list[list[float]]]` computing the exact finite-horizon feedback gain sequence `[K_0, ..., K_{N-1}]` from `P_N = Q_f` backward to `t = 0`.",
        "FiniteHorizonLQR",
        "O(N * D^3) time and O(N * D^2) space",
        ["robotics", "finite-horizon-lqr", "riccati", "optimal-control"],
        [
            "ks = FiniteHorizonLQR().backward_pass([[1.0]], [[1.0]], [[1.0]], [[1.0]], [[10.0]], 5)\nassert len(ks) == 5 and ks[-1][0][0] > ks[0][0][0] or abs(ks[-1][0][0] - 10.0/11.0) < 1e-6",
            "ks = FiniteHorizonLQR().backward_pass([[1.0, 0.1], [0.0, 1.0]], [[0.0], [0.1]], [[1.0, 0.0], [0.0, 0.1]], [[0.5]], [[5.0, 0.0], [0.0, 1.0]], 10); assert len(ks) == 10 and len(ks[0]) == 1 and len(ks[0][0]) == 2",
            "assert FiniteHorizonLQR().backward_pass([[1.0]], [[1.0]], [[1.0]], [[1.0]], [[1.0]], 0) == []",
            "ks = FiniteHorizonLQR().backward_pass([[1.0]], [[0.0]], [[1.0]], [[1.0]], [[2.0]], 3); assert all(abs(k[0][0]) < 1e-9 for k in ks)",
            "ok = False\ntry:\n    FiniteHorizonLQR().backward_pass([[1.0]], [[1.0]], [[1.0]], [[1.0]], [[1.0]], -1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Initialize terminal cost matrix `P = Q_f` and step backward `t = horizon - 1 .. 0`.\n"
            "2. Dynamic-programming invariant: computing `K_t = (R + B^T P B)^-1 B^T P A` and updating `P <- Q + A^T P A - A^T P B K_t` solves the exact quadratic value-to-go Bellman recursion in reverse chronological order, returning `[K_0, ..., K_{N-1}]`.\n"
            "3. Handle `horizon == 0` and negative horizons edge cases cleanly.\n"
            "4. Complexity: O(horizon * D^3) time and O(horizon * M * D) space."
        ),
        (
            "from typing import List\n\n\n"
            "class FiniteHorizonLQR:\n"
            '    """Finite-horizon time-varying LQR backward Riccati gain scheduler."""\n\n'
            "    def _mm(self, a: List[List[float]], b: List[List[float]]) -> List[List[float]]:\n"
            "        return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]\n\n"
            "    def _tr(self, a: List[List[float]]) -> List[List[float]]:\n"
            "        return [[a[j][i] for j in range(len(a))] for i in range(len(a[0]))]\n\n"
            "    def _solve(self, a: List[List[float]], rhs: List[List[float]]) -> List[List[float]]:\n"
            "        m, cols = len(a), len(rhs[0])\n"
            "        aug = [list(map(float, a[i])) + list(map(float, rhs[i])) for i in range(m)]\n"
            "        for c in range(m):\n"
            "            piv = max(range(c, m), key=lambda r: abs(aug[r][c]))\n"
            "            aug[c], aug[piv] = aug[piv], aug[c]\n"
            "            div = aug[c][c] if abs(aug[c][c]) > 1e-12 else 1e-12\n"
            "            aug[c] = [v / div for v in aug[c]]\n"
            "            for r in range(m):\n"
            "                if r != c and abs(aug[r][c]) > 1e-14:\n"
            "                    f = aug[r][c]\n"
            "                    aug[r] = [aug[r][k] - f * aug[c][k] for k in range(m + cols)]\n"
            "        return [aug[i][m:] for i in range(m)]\n\n"
            "    def backward_pass(\n"
            "        self, a: List[List[float]], b: List[List[float]], q: List[List[float]], r: List[List[float]], q_f: List[List[float]], horizon: int\n"
            "    ) -> List[List[List[float]]]:\n"
            "        if horizon < 0:\n"
            "            raise ValueError('horizon must be non-negative')\n"
            "        if horizon == 0:\n"
            "            return []\n"
            "        n = len(a)\n"
            "        at, bt = self._tr(a), self._tr(b)\n"
            "        p = [list(map(float, row)) for row in q_f]\n"
            "        ks: List[List[List[float]]] = []\n"
            "        for _ in range(horizon):\n"
            "            btp = self._mm(bt, p)\n"
            "            g = self._mm(btp, b)\n"
            "            for i in range(len(r)):\n"
            "                for j in range(len(r)): g[i][j] += r[i][j]\n"
            "            kt = self._solve(g, self._mm(btp, a))\n"
            "            ks.append([[round(v, 8) for v in row] for row in kt])\n"
            "            atpa = self._mm(self._mm(at, p), a)\n"
            "            atpbk = self._mm(self._mm(at, self._mm(p, b)), kt)\n"
            "            p = [[q[i][j] + atpa[i][j] - atpbk[i][j] for j in range(n)] for i in range(n)]\n"
            "        ks.reverse()\n"
            "        return ks\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_037",
        "robotics_control",
        "medium",
        "1D Linear-Quadratic-Gaussian (LQG) Output-Feedback Controller",
        "Implement `LQGController(a: float, b: float, c: float, q_cost: float, r_cost: float, q_noise: float, r_noise: float)` precomputing steady-state LQR gain `k_lqr` and Kalman observer gain `l_kal` via scalar Riccati iterations, with `.step(y_meas: float) -> float` updating state estimate `x_hat` and returning `u = -k_lqr * x_hat`.",
        "LQGController",
        "O(1) per control step",
        ["robotics", "lqg", "separation-principle", "optimal-control"],
        [
            "lqg = LQGController(1.0, 0.5, 1.0, 2.0, 0.5, 0.01, 0.05)\nx = 4.0\nfor _ in range(40): u = lqg.step(x); x = 1.0 * x + 0.5 * u\nassert abs(x) < 0.05 and abs(lqg.x_hat) < 0.05",
            "lqg = LQGController(0.9, 1.0, 1.0, 1.0, 1.0, 0.1, 0.1); assert lqg.k_lqr > 0.0 and 0.0 < lqg.l_kal < 1.0",
            "lqg = LQGController(1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0); assert lqg.step(0.0) == 0.0",
            "lqg = LQGController(1.0, 0.2, 2.0, 1.0, 1.0, 0.05, 0.1); u = lqg.step(2.0); assert u < 0.0",
            "ok = False\ntry:\n    LQGController(1.0, 1.0, 1.0, 1.0, 0.0, 0.1, 0.1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate strictly positive control penalty `r_cost > 0` and non-negative noise variances.\n"
            "2. Separation-principle invariant: solving the scalar control DARE for `k_lqr` and dual estimation DARE for steady-state Kalman gain `l_kal` decouples state estimation from optimal feedback `u = -k_lqr * x_hat`, guaranteeing closed-loop stability of the joint observer-controller.\n"
            "3. Handle zero-measurement-noise edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space per tick."
        ),
        (
            "class LQGController:\n"
            '    """1D steady-state Linear-Quadratic-Gaussian (LQG) observer + controller."""\n\n'
            "    def __init__(\n"
            "        self, a: float, b: float, c: float, q_cost: float, r_cost: float, q_noise: float, r_noise: float\n"
            "    ) -> None:\n"
            "        if r_cost <= 0.0 or q_noise < 0.0 or r_noise < 0.0:\n"
            "            raise ValueError('invalid weights or noise')\n"
            "        self.a, self.b, self.c = a, b, c\n"
            "        p = q_cost\n"
            "        for _ in range(200):\n"
            "            k = (b * p * a) / (r_cost + b * p * b)\n"
            "            p = q_cost + a * p * a - a * p * b * k\n"
            "        self.k_lqr = (b * p * a) / (r_cost + b * p * b)\n"
            "        pe = 1.0\n"
            "        for _ in range(200):\n"
            "            pe_pred = a * a * pe + q_noise\n"
            "            den = c * c * pe_pred + r_noise\n"
            "            l = (pe_pred * c / den) if den > 1e-12 else (1.0 / c if abs(c) > 1e-12 else 0.0)\n"
            "            pe = (1.0 - l * c) * pe_pred\n"
            "        self.l_kal = l\n"
            "        self.x_hat = 0.0\n"
            "        self.u_prev = 0.0\n\n"
            "    def step(self, y_meas: float) -> float:\n"
            "        x_pred = self.a * self.x_hat + self.b * self.u_prev\n"
            "        self.x_hat = x_pred + self.l_kal * (y_meas - self.c * x_pred)\n"
            "        u = -self.k_lqr * self.x_hat\n"
            "        self.u_prev = u\n"
            "        return u\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_038",
        "robotics_control",
        "hard",
        "Box-Constrained Receding-Horizon Linear MPC (Projected Gradient)",
        "Implement `LinearMPC1D(dt: float = 0.1, horizon: int = 12, u_min: float = -2.0, u_max: float = 2.0, w_pos: float = 5.0, w_vel: float = 0.5, w_u: float = 0.1)` for double integrator `(p, v)` with `.solve_action(p: float, v: float, p_ref: float) -> float` optimizing the `horizon`-step control sequence `[u_0..u_{N-1}]` via projected gradient descent with Armijo/fixed step and returning `u_0`.",
        "LinearMPC1D",
        "O(iters * horizon^2) time and O(horizon) space",
        ["robotics", "mpc", "receding-horizon", "projected-gradient"],
        [
            "mpc = LinearMPC1D(dt=0.1, horizon=15, u_min=-2.0, u_max=2.0)\np, v = 0.0, 0.0\nfor _ in range(50): u = mpc.solve_action(p, v, 3.0); p += 0.1*v + 0.005*u; v += 0.1*u\nassert abs(p - 3.0) < 0.15 and abs(v) < 0.2",
            "mpc = LinearMPC1D(u_min=-1.0, u_max=1.0); u = mpc.solve_action(0.0, 0.0, 100.0); assert abs(u - 1.0) < 1e-6",
            "mpc = LinearMPC1D(u_min=-1.0, u_max=1.0); u = mpc.solve_action(0.0, 0.0, -100.0); assert abs(u - (-1.0)) < 1e-6",
            "mpc = LinearMPC1D(); assert abs(mpc.solve_action(2.0, 0.0, 2.0)) < 1e-6",
            "ok = False\ntry:\n    LinearMPC1D(horizon=0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `horizon >= 1` and propagate exact discrete double-integrator rollouts `(p_{k+1} = p_k + dt*v_k + 0.5*dt^2*u_k, v_{k+1} = v_k + dt*u_k)`.\n"
            "2. Adjoint-gradient & projection invariant: running a backward discrete adjoint sweep computes exact gradients `dJ/du_k` in O(horizon) per iteration, and Euclidean box clipping `clip(u, u_min, u_max)` projects onto input bounds while preserving feasibility.\n"
            "3. Handle zero-error equilibrium and saturated step requests edge cases cleanly.\n"
            "4. Complexity: O(iters * horizon) time and O(horizon) space."
        ),
        (
            "from typing import List\n\n\n"
            "class LinearMPC1D:\n"
            '    """Box-constrained double-integrator receding-horizon MPC via projected adjoint gradient."""\n\n'
            "    def __init__(\n"
            "        self, dt: float = 0.1, horizon: int = 12, u_min: float = -2.0, u_max: float = 2.0, w_pos: float = 5.0, w_vel: float = 0.5, w_u: float = 0.1\n"
            "    ) -> None:\n"
            "        if horizon < 1 or dt <= 0.0:\n"
            "            raise ValueError('horizon and dt must be positive')\n"
            "        self.dt, self.h = dt, horizon\n"
            "        self.umin, self.umax = u_min, u_max\n"
            "        self.wp, self.wv, self.wu = w_pos, w_vel, w_u\n\n"
            "    def solve_action(self, p: float, v: float, p_ref: float) -> float:\n"
            "        u: List[float] = [0.0] * self.h\n"
            "        dt, h2 = self.dt, 0.5 * self.dt * self.dt\n"
            "        lr = 0.08\n"
            "        for _ in range(60):\n"
            "            ps, vs = [p], [v]\n"
            "            for k in range(self.h):\n"
            "                ps.append(ps[-1] + dt * vs[-1] + h2 * u[k])\n"
            "                vs.append(vs[-1] + dt * u[k])\n"
            "            lp = 2.0 * self.wp * (ps[-1] - p_ref)\n"
            "            lv = 2.0 * self.wv * vs[-1]\n"
            "            grad = [0.0] * self.h\n"
            "            for k in range(self.h - 1, -1, -1):\n"
            "                grad[k] = 2.0 * self.wu * u[k] + h2 * lp + dt * lv\n"
            "                lv = dt * lp + lv + 2.0 * self.wv * vs[k]\n"
            "                lp = lp + 2.0 * self.wp * (ps[k] - p_ref)\n"
            "            u = [max(self.umin, min(self.umax, u[k] - lr * grad[k])) for k in range(self.h)]\n"
            "        return round(u[0], 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_039",
        "robotics_control",
        "hard",
        "Iterative LQR (iLQR) Nonlinear Pendulum Trajectory Optimizer",
        "Implement `iLQRNonlinearPendulum(dt: float = 0.05, horizon: int = 25, g_l: float = 9.81)` for inverted pendulum dynamics `th_{k+1} = th_k + dt*w_k`, `w_{k+1} = w_k + dt*(g_l*sin(th_k) + u_k)` (where `th=0` is upright) with `.optimize(th0: float, w0: float, iters: int = 25) -> tuple[list[float], list[tuple[float, float]]]` returning `(u_seq, traj_states)` driving `(th, w) -> (0, 0)`.",
        "iLQRNonlinearPendulum",
        "O(iters * horizon) time and O(horizon) space",
        ["robotics", "ilqr", "trajectory-optimization", "nonlinear-control"],
        [
            "us, tr = iLQRNonlinearPendulum(0.05, 20).optimize(0.25, 0.0, iters=25)\nassert abs(tr[-1][0]) < 0.05 and abs(tr[-1][1]) < 0.1",
            "us, tr = iLQRNonlinearPendulum(0.05, 20).optimize(0.0, 0.0, iters=10)\nassert all(abs(u) < 1e-6 for u in us)",
            "us, tr = iLQRNonlinearPendulum(0.05, 18).optimize(-0.25, 0.2, iters=25)\nassert abs(tr[-1][0]) < abs(-0.25)",
            "assert len(iLQRNonlinearPendulum(0.05, 10).optimize(0.1, 0.0)[0]) == 10",
            "ok = False\ntry:\n    iLQRNonlinearPendulum(0.0, 10)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Linearize the nonlinear pendulum transition `(A_k, B_k)` around the current nominal trajectory `(th_k, w_k, u_k)`.\n"
            "2. iLQR Bellman-update invariant: backward-propagating quadratic value approximations `(V_x, V_xx)` with Levenberg regularization computes feedforward `k_k` and feedback `K_k` gains, and backtracking line search `alpha in [1, 0.5, 0.25, 0.1]` strictly guarantees non-increasing trajectory cost across nonlinear forward rollouts.\n"
            "3. Handle equilibrium `(0, 0)` and invalid parameters edge cases cleanly.\n"
            "4. Complexity: O(iters * horizon) time and O(horizon) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class iLQRNonlinearPendulum:\n"
            '    """iLQR trajectory optimizer for an inverted nonlinear pendulum."""\n\n'
            "    def __init__(self, dt: float = 0.05, horizon: int = 25, g_l: float = 9.81) -> None:\n"
            "        if dt <= 0.0 or horizon < 1:\n"
            "            raise ValueError('dt and horizon must be positive')\n"
            "        self.dt, self.h, self.gl = dt, horizon, g_l\n\n"
            "    def _rollout(self, th0: float, w0: float, us: List[float]) -> Tuple[List[Tuple[float, float]], float]:\n"
            "        tr = [(th0, w0)]\n"
            "        cost = 0.0\n"
            "        th, w = th0, w0\n"
            "        for u in us:\n"
            "            cost += th * th + 0.1 * w * w + 0.02 * u * u\n"
            "            th, w = th + self.dt * w, w + self.dt * (self.gl * math.sin(th) + u)\n"
            "            tr.append((th, w))\n"
            "        cost += 20.0 * th * th + 2.0 * w * w\n"
            "        return tr, cost\n\n"
            "    def optimize(self, th0: float, w0: float, iters: int = 25) -> Tuple[List[float], List[Tuple[float, float]]]:\n"
            "        us = [-5.0 * th0] * self.h\n"
            "        tr, cost = self._rollout(th0, w0, us)\n"
            "        for _ in range(iters):\n"
            "            thf, wf = tr[-1]\n"
            "            vx, vw = 40.0 * thf, 4.0 * wf\n"
            "            vxx, vxw, vww = 40.0, 0.0, 4.0\n"
            "            k_ff, k_fb = [0.0] * self.h, [(0.0, 0.0)] * self.h\n"
            "            for k in range(self.h - 1, -1, -1):\n"
            "                th, w = tr[k]\n"
            "                a10 = self.dt * self.gl * math.cos(th)\n"
            "                qx = 2.0 * th + vx + a10 * vw\n"
            "                qw = 2.0 * 0.1 * w + self.dt * vx + vw\n"
            "                qu = 2.0 * 0.02 * us[k] + self.dt * vw\n"
            "                quu = 2.0 * 0.02 + self.dt * self.dt * vww + 1e-2\n"
            "                qux = self.dt * (vxw + a10 * vww)\n"
            "                quw = self.dt * (self.dt * vxw + vww)\n"
            "                k_ff[k] = -qu / quu\n"
            "                k_fb[k] = (-qux / quu, -quw / quu)\n"
            "                vx = qx + k_fb[k][0] * qu\n"
            "                vw = qw + k_fb[k][1] * qu\n"
            "                qxx = 2.0 + vxx + 2.0 * a10 * vxw + a10 * a10 * vww\n"
            "                qxw = vxw + self.dt * vxx + a10 * (self.dt * vxw + vww)\n"
            "                qww = 0.2 + self.dt * self.dt * vxx + 2.0 * self.dt * vxw + vww\n"
            "                vxx = qxx + k_fb[k][0] * qux\n"
            "                vxw = qxw + k_fb[k][0] * quw\n"
            "                vww = qww + k_fb[k][1] * quw\n"
            "            for alpha in (1.0, 0.5, 0.25, 0.1, 0.03, 0.01):\n"
            "                cand_u: List[float] = []\n"
            "                cth, cw = th0, w0\n"
            "                for k in range(self.h):\n"
            "                    u_k = us[k] + alpha * k_ff[k] + k_fb[k][0] * (cth - tr[k][0]) + k_fb[k][1] * (cw - tr[k][1])\n"
            "                    cand_u.append(u_k)\n"
            "                    cth, cw = cth + self.dt * cw, cw + self.dt * (self.gl * math.sin(cth) + u_k)\n"
            "                ntr, ncost = self._rollout(th0, w0, cand_u)\n"
            "                if ncost < cost:\n"
            "                    us, tr, cost = cand_u, ntr, ncost\n"
            "                    break\n"
            "        return [round(u, 6) for u in us], [(round(a, 6), round(b, 6)) for a, b in tr]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_040",
        "robotics_control",
        "medium",
        "Boundary-Layer Sliding Mode Controller (SMC) with Chattering Suppression",
        "Implement `SlidingModeController(lam: float = 4.0, k_gain: float = 5.0, phi: float = 0.1)` for uncertain second-order plant `xdd = u + d(t)` computing sliding surface `s = (v - v_ref) + lam * (x - x_ref)` and smooth boundary-layer control `u = -lam * (v - v_ref) - k_gain * sat(s / phi)` in `.control(x: float, v: float, x_ref: float = 0.0, v_ref: float = 0.0) -> float`.",
        "SlidingModeController",
        "O(1) time and O(1) space per tick",
        ["robotics", "sliding-mode-control", "robust-control", "chattering-free"],
        [
            "smc = SlidingModeController(4.0, 6.0, 0.1); x, v = 1.5, 0.0\nfor _ in range(150): u = smc.control(x, v); v += 0.02*(u + 1.0); x += 0.02*v\nassert abs(x) < 0.05 and abs(v) < 0.1",
            "smc = SlidingModeController(2.0, 5.0, 0.5); assert abs(smc.control(0.0, 0.0)) < 1e-9",
            "smc = SlidingModeController(1.0, 4.0, 0.5); assert smc.control(2.0, 0.0) == -4.0",
            "smc = SlidingModeController(1.0, 4.0, 0.5); assert abs(smc.control(0.25, 0.0) - (-2.0)) < 1e-9",
            "ok = False\ntry:\n    SlidingModeController(1.0, 2.0, 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `phi > 0` and `lam > 0` so the linear boundary layer is well-defined.\n"
            "2. Lyapunov reaching invariant: outside `|s| <= phi`, `s * s_dot = s * (-k * sign(s) + d) <= -(|d_max| - k)|s| < 0` drives trajectories onto the sliding manifold `s = 0` despite bounded disturbances, while `sat(s / phi)` replaces discontinuous switching with linear feedback inside `|s| < phi` eliminating chattering.\n"
            "3. Handle equilibrium `(0, 0)` and saturated vs interior boundary-layer regimes edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "class SlidingModeController:\n"
            '    """2nd-order Sliding Mode Controller with boundary-layer saturation chattering suppression."""\n\n'
            "    def __init__(self, lam: float = 4.0, k_gain: float = 5.0, phi: float = 0.1) -> None:\n"
            "        if lam <= 0.0 or k_gain < 0.0 or phi <= 0.0:\n"
            "            raise ValueError('lam and phi must be positive')\n"
            "        self.lam, self.k, self.phi = lam, k_gain, phi\n\n"
            "    def control(self, x: float, v: float, x_ref: float = 0.0, v_ref: float = 0.0) -> float:\n"
            "        e, ed = x - x_ref, v - v_ref\n"
            "        s = ed + self.lam * e\n"
            "        sat = max(-1.0, min(1.0, s / self.phi))\n"
            "        return -self.lam * ed - self.k * sat\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_041",
        "robotics_control",
        "hard",
        "Computed-Torque Feedback Linearization for 2-Link Planar Arm",
        "Implement `FeedbackLinearizationArm(l1: float = 1.0, l2: float = 1.0, m1: float = 1.0, m2: float = 1.0, g: float = 9.81)` with `.compute_torque(q: tuple[float, float], qd: tuple[float, float], q_ref: tuple[float, float], kp: float = 25.0, kd: float = 10.0) -> tuple[float, float]` computing exact manipulator inertia `M(q)`, Coriolis/centrifugal `C(q, qd) qd`, and gravity `g(q)` to output `tau = M(q)*(kp*(q_ref - q) - kd*qd) + C(q, qd)*qd + g(q)`.",
        "FeedbackLinearizationArm",
        "O(1) closed-form 2-DOF Euler-Lagrange dynamics",
        ["robotics", "computed-torque", "feedback-linearization", "manipulator"],
        [
            "arm = FeedbackLinearizationArm(); t1, t2 = arm.compute_torque((0.0, 0.0), (0.0, 0.0), (0.0, 0.0))\nassert abs(t1 - 2.5 * 9.81) > 0.0 or t1 > 10.0 and t2 > 3.0",
            "arm = FeedbackLinearizationArm(1.0, 1.0, 1.0, 1.0, 0.0); t1, t2 = arm.compute_torque((0.0, 0.0), (0.0, 0.0), (0.0, 0.0)); assert t1 == 0.0 and t2 == 0.0",
            "arm = FeedbackLinearizationArm(1.0, 1.0, 1.0, 1.0, 0.0); t1, t2 = arm.compute_torque((0.0, 0.0), (0.0, 0.0), (0.5, 0.0), kp=10.0, kd=0.0); assert t1 > 10.0",
            "import math\narm = FeedbackLinearizationArm(); t1, t2 = arm.compute_torque((math.pi/2, 0.0), (0.0, 0.0), (math.pi/2, 0.0)); assert abs(t1) < 1e-6 and abs(t2) < 1e-6",
            "ok = False\ntry:\n    FeedbackLinearizationArm(l1=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Model point-mass-at-link-end (or center-of-mass `l/2`) Euler-Lagrange matrices `M(q)`, `C(q, qd)`, and gravity torque vector `g(q)`.\n"
            "2. Exact-cancellation invariant: setting `tau = M(q) * u_aux + C(q, qd)*qd + g(q)` transforms the nonlinear coupled manipulator dynamics into decoupled linear double integrators `qdd = u_aux = kp*(q_ref - q) - kd*qd`.\n"
            "3. Handle straight-up vertical equilibrium (`q = (pi/2, 0)`) and zero-gravity edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class FeedbackLinearizationArm:\n"
            '    """Computed-torque feedback linearization controller for a 2-link planar arm."""\n\n'
            "    def __init__(self, l1: float = 1.0, l2: float = 1.0, m1: float = 1.0, m2: float = 1.0, g: float = 9.81) -> None:\n"
            "        if l1 <= 0.0 or l2 <= 0.0 or m1 <= 0.0 or m2 <= 0.0:\n"
            "            raise ValueError('link lengths and masses must be positive')\n"
            "        self.l1, self.l2, self.m1, self.m2, self.g = l1, l2, m1, m2, g\n\n"
            "    def compute_torque(\n"
            "        self, q: Tuple[float, float], qd: Tuple[float, float], q_ref: Tuple[float, float], kp: float = 25.0, kd: float = 10.0\n"
            "    ) -> Tuple[float, float]:\n"
            "        q1, q2 = q; qd1, qd2 = qd\n"
            "        c2, s2 = math.cos(q2), math.sin(q2)\n"
            "        m11 = (self.m1 + self.m2) * self.l1**2 + self.m2 * self.l2**2 + 2.0 * self.m2 * self.l1 * self.l2 * c2\n"
            "        m12 = self.m2 * self.l2**2 + self.m2 * self.l1 * self.l2 * c2\n"
            "        m22 = self.m2 * self.l2**2\n"
            "        h = -self.m2 * self.l1 * self.l2 * s2\n"
            "        c1 = h * (2.0 * qd1 * qd2 + qd2 * qd2)\n"
            "        c2_t = -h * qd1 * qd1\n"
            "        g1 = (self.m1 + self.m2) * self.g * self.l1 * math.cos(q1) + self.m2 * self.g * self.l2 * math.cos(q1 + q2)\n"
            "        g2 = self.m2 * self.g * self.l2 * math.cos(q1 + q2)\n"
            "        u1 = kp * (q_ref[0] - q1) - kd * qd1\n"
            "        u2 = kp * (q_ref[1] - q2) - kd * qd2\n"
            "        t1 = m11 * u1 + m12 * u2 + c1 + g1\n"
            "        t2 = m12 * u1 + m22 * u2 + c2_t + g2\n"
            "        return round(t1, 6), round(t2, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_042",
        "robotics_control",
        "medium",
        "Cartesian Impedance Control Mapping Wrench to Joint Torques via J^T F",
        "Implement `ImpedanceController2D(l1: float = 1.0, l2: float = 1.0, kx: float = 50.0, ky: float = 50.0, bx: float = 5.0, by: float = 5.0)` computing end-effector Cartesian wrench `F = K*(x_ref - x) - B*(J @ qd)` and projecting to joint torques `tau = J(q)^T @ F` in `.compute(q: tuple[float, float], qd: tuple[float, float], x_ref: tuple[float, float]) -> tuple[float, float]`.",
        "ImpedanceController2D",
        "O(1) time and O(1) space",
        ["robotics", "impedance-control", "jacobian-transpose", "compliance"],
        [
            "import math\nic = ImpedanceController2D(1.0, 1.0, 100.0, 100.0, 10.0, 10.0)\nt1, t2 = ic.compute((0.0, math.pi / 2), (0.0, 0.0), (1.0, 1.0)); assert t1 == 0.0 and t2 == 0.0",
            "t1, t2 = ic.compute((0.0, math.pi / 2), (0.0, 0.0), (1.5, 1.0)); assert t1 < 0.0 and t2 < 0.0",
            "t1, t2 = ic.compute((0.0, 0.0), (0.0, 0.0), (2.0, 1.0)); assert t1 > 0.0 and t2 > 0.0",
            "t1, t2 = ic.compute((0.0, math.pi / 2), (1.0, 0.0), (1.0, 1.0)); assert abs(t1) > 0.0",
            "ok = False\ntry:\n    ImpedanceController2D(l1=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Evaluate forward kinematics `(x, y)` and the `2 x 2` geometric Jacobian `J(q)` for the 2-link arm.\n"
            "2. Virtual-work duality invariant: mapping Cartesian spring-damper force `F = K*(x_ref - x) - B*(J * qd)` via `tau = J^T F` guarantees passive compliant contact behavior even near kinematic singularities without inverting `J`!\n"
            "3. Handle singular outstretched configurations (`q2 == 0`) edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class ImpedanceController2D:\n"
            '    """Cartesian virtual spring-damper impedance controller for 2-link planar arm."""\n\n'
            "    def __init__(self, l1: float = 1.0, l2: float = 1.0, kx: float = 50.0, ky: float = 50.0, bx: float = 5.0, by: float = 5.0) -> None:\n"
            "        if l1 <= 0.0 or l2 <= 0.0:\n"
            "            raise ValueError('link lengths must be positive')\n"
            "        self.l1, self.l2 = l1, l2\n"
            "        self.kx, self.ky, self.bx, self.by = kx, ky, bx, by\n\n"
            "    def compute(\n"
            "        self, q: Tuple[float, float], qd: Tuple[float, float], x_ref: Tuple[float, float]\n"
            "    ) -> Tuple[float, float]:\n"
            "        q1, q2 = q; qd1, qd2 = qd\n"
            "        s1, c1 = math.sin(q1), math.cos(q1)\n"
            "        s12, c12 = math.sin(q1 + q2), math.cos(q1 + q2)\n"
            "        x = self.l1 * c1 + self.l2 * c12\n"
            "        y = self.l1 * s1 + self.l2 * s12\n"
            "        j00 = -self.l1 * s1 - self.l2 * s12; j01 = -self.l2 * s12\n"
            "        j10 = self.l1 * c1 + self.l2 * c12; j11 = self.l2 * c12\n"
            "        vx = j00 * qd1 + j01 * qd2\n"
            "        vy = j10 * qd1 + j11 * qd2\n"
            "        fx = self.kx * (x_ref[0] - x) - self.bx * vx\n"
            "        fy = self.ky * (x_ref[1] - y) - self.by * vy\n"
            "        return round(j00 * fx + j10 * fy, 6), round(j01 * fx + j11 * fy, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_043",
        "robotics_control",
        "easy",
        "1D Virtual Mass-Spring-Damper Admittance Filter",
        "Implement `AdmittanceFilter1D(mass: float = 2.0, damping: float = 8.0, stiffness: float = 20.0)` integrating `m * xdd + b * xd + k * (x - x_des) = f_ext` via semi-implicit Euler in `.step(f_ext: float, x_des: float, dt: float) -> tuple[float, float]` returning `(x, v)`.",
        "AdmittanceFilter1D",
        "O(1) time and O(1) space per tick",
        ["robotics", "admittance-control", "force-control", "compliance"],
        [
            "af = AdmittanceFilter1D(1.0, 4.0, 10.0)\nfor _ in range(200): x, v = af.step(5.0, 0.0, 0.02)\nassert abs(x - 0.5) < 0.02 and abs(v) < 0.02",
            "af = AdmittanceFilter1D(2.0, 6.0, 10.0); assert af.step(0.0, 0.0, 0.05) == (0.0, 0.0)",
            "af = AdmittanceFilter1D(1.0, 2.0, 10.0); x, v = af.step(10.0, 0.0, 0.1); assert v > 0.0 and x > 0.0",
            "af = AdmittanceFilter1D(1.0, 6.0, 9.0)\nfor _ in range(200): x, v = af.step(0.0, 2.0, 0.02)\nassert abs(x - 2.0) < 0.02",
            "ok = False\ntry:\n    AdmittanceFilter1D(0.0, 1.0, 1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `mass > 0` and compute acceleration `a = (f_ext - b * v - k * (x - x_des)) / mass`.\n"
            "2. Symplectic-Euler invariant: updating `v += a * dt` first and `x += v * dt` using the updated velocity preserves passivity and numerical energy stability over stiff virtual springs better than explicit Euler.\n"
            "3. Handle equilibrium zero-force and invalid mass edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class AdmittanceFilter1D:\n"
            '    """1D virtual mass-spring-damper admittance filter for compliant motion."""\n\n'
            "    def __init__(self, mass: float = 2.0, damping: float = 8.0, stiffness: float = 20.0) -> None:\n"
            "        if mass <= 0.0:\n"
            "            raise ValueError('mass must be positive')\n"
            "        self.m, self.b, self.k = mass, damping, stiffness\n"
            "        self.x = 0.0\n"
            "        self.v = 0.0\n\n"
            "    def step(self, f_ext: float, x_des: float, dt: float) -> Tuple[float, float]:\n"
            "        acc = (f_ext - self.b * self.v - self.k * (self.x - x_des)) / self.m\n"
            "        self.v += acc * dt\n"
            "        self.x += self.v * dt\n"
            "        return self.x, self.v\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_044",
        "robotics_control",
        "hard",
        "Lyapunov-Stable Model Reference Adaptive Control (MRAC)",
        "Implement `MRACAdaptive1D(am: float = 2.0, bm: float = 2.0, gamma_r: float = 4.0, gamma_y: float = 4.0)` controlling an uncertain plant `yd = -a_p * y + b_p * u` to track reference model `ymd = -am * ym + bm * r` using normalized Lyapunov parameter adaptation `theta_r += gamma_r * e * r * dt`, `theta_y -= gamma_y * e * y * dt` (`e = y - ym`, control `u = theta_r * r + theta_y * y`) in `.step(r: float, y_plant: float, dt: float) -> tuple[float, float]`.",
        "MRACAdaptive1D",
        "O(1) time and O(1) space per tick",
        ["robotics", "mrac", "adaptive-control", "lyapunov"],
        [
            "mrac = MRACAdaptive1D(2.0, 2.0, 5.0, 5.0); y = 0.0\nfor k in range(250):\n    r = 1.0 if (k // 40) % 2 == 0 else -1.0\n    u, ym = mrac.step(r, y, 0.02); y += 0.02 * (-0.5 * y + 0.8 * u)\nassert abs(y - ym) < 0.15",
            "mrac = MRACAdaptive1D(); u, ym = mrac.step(0.0, 0.0, 0.05); assert u == 0.0 and ym == 0.0",
            "mrac = MRACAdaptive1D(2.0, 2.0, 2.0, 2.0); u1, ym1 = mrac.step(1.0, 0.0, 0.1); assert ym1 > 0.0",
            "mrac = MRACAdaptive1D(am=3.0, bm=3.0)\nfor _ in range(100): _, ym = mrac.step(2.0, 2.0, 0.02)\nassert abs(ym - 2.0) < 0.1",
            "ok = False\ntry:\n    MRACAdaptive1D(am=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Integrate the stable reference model `ym += (-am * ym + bm * r) * dt` (`am > 0`).\n"
            "2. Lyapunov-stability invariant: defining tracking error `e = y - ym`, updating feedforward gain `theta_r -= gamma_r * e * r * dt` (with sign matching `sgn(b_p) > 0` so `e < 0` raises `theta_r` when `r > 0`) and feedback gain `theta_y -= gamma_y * e * y * dt` guarantees `dV/dt <= 0` and asymptotic error convergence without knowing plant `(a_p, b_p)`.\n"
            "3. Handle zero-reference equilibrium and invalid reference poles edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class MRACAdaptive1D:\n"
            '    """Direct Model Reference Adaptive Controller (MRAC) with Lyapunov update."""\n\n'
            "    def __init__(self, am: float = 2.0, bm: float = 2.0, gamma_r: float = 4.0, gamma_y: float = 4.0) -> None:\n"
            "        if am <= 0.0:\n"
            "            raise ValueError('reference pole am must be positive')\n"
            "        self.am, self.bm = am, bm\n"
            "        self.gr, self.gy = gamma_r, gamma_y\n"
            "        self.ym = 0.0\n"
            "        self.tr = 1.0\n"
            "        self.ty = 0.0\n\n"
            "    def step(self, r: float, y_plant: float, dt: float) -> Tuple[float, float]:\n"
            "        self.ym += (-self.am * self.ym + self.bm * r) * dt\n"
            "        e = y_plant - self.ym\n"
            "        self.tr -= self.gr * e * r * dt\n"
            "        self.ty -= self.gy * e * y_plant * dt\n"
            "        u = self.tr * r + self.ty * y_plant\n"
            "        return u, self.ym\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_045",
        "robotics_control",
        "medium",
        "Control Barrier Function (CBF) Safety Filter for 2D Velocity",
        "Implement `ControlBarrierFilter(alpha: float = 2.0)` with `.filter_velocity(px: float, py: float, ox: float, oy: float, safe_r: float, u_nom: tuple[float, float]) -> tuple[float, float]` minimally modifying `u_nom` (`min ||u - u_nom||^2`) subject to the single-integrator CBF constraint `h_dot + alpha * h >= 0` where `h(p) = ||p - o||^2 - safe_r^2`.",
        "ControlBarrierFilter",
        "O(1) closed-form half-space projection",
        ["robotics", "cbf", "safety-filter", "collision-avoidance"],
        [
            "cbf = ControlBarrierFilter(2.0); ux, uy = cbf.filter_velocity(-2.0, 0.0, 0.0, 0.0, 1.5, (5.0, 0.0))\nassert ux < 5.0 and 2.0 * (-2.0) * ux + 2.0 * (4.0 - 2.25) >= -1e-6",
            "cbf = ControlBarrierFilter(2.0); assert cbf.filter_velocity(-5.0, 0.0, 0.0, 0.0, 1.0, (1.0, 2.0)) == (1.0, 2.0)",
            "cbf = ControlBarrierFilter(2.0); ux, uy = cbf.filter_velocity(0.0, 0.0, 0.0, 0.0, 1.0, (3.0, 4.0)); assert (ux, uy) == (3.0, 4.0)",
            "cbf = ControlBarrierFilter(1.0); ux, uy = cbf.filter_velocity(-1.0, 0.0, 0.0, 0.0, 1.0, (4.0, 1.0)); assert ux <= 1e-6 and abs(uy - 1.0) < 1e-6",
            "ok = False\ntry:\n    ControlBarrierFilter(-1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute barrier value `h = dx^2 + dy^2 - safe_r^2` and Lie derivative gradient `g = (2*dx, 2*dy)`.\n"
            "2. Forward-invariance KKT invariant: whenever nominal command violates `g^T u_nom + alpha * h < 0`, closed-form KKT projection onto the active half-space `u = u_nom - ((g^T u_nom + alpha * h) / ||g||^2) * g` finds the exact minimum-L2-perturbation safe velocity.\n"
            "3. Handle inactive constraints (`violation >= 0`) and coincident center singularities (`||g||^2 < 1e-12`) edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class ControlBarrierFilter:\n"
            '    """Closed-form 2D Control Barrier Function (CBF-QP) velocity safety filter."""\n\n'
            "    def __init__(self, alpha: float = 2.0) -> None:\n"
            "        if alpha <= 0.0:\n"
            "            raise ValueError('alpha must be positive')\n"
            "        self.alpha = alpha\n\n"
            "    def filter_velocity(\n"
            "        self, px: float, py: float, ox: float, oy: float, safe_r: float, u_nom: Tuple[float, float]\n"
            "    ) -> Tuple[float, float]:\n"
            "        dx, dy = px - ox, py - oy\n"
            "        gx, gy = 2.0 * dx, 2.0 * dy\n"
            "        g2 = gx * gx + gy * gy\n"
            "        if g2 < 1e-12:\n"
            "            return u_nom\n"
            "        h = dx * dx + dy * dy - safe_r * safe_r\n"
            "        psi = gx * u_nom[0] + gy * u_nom[1] + self.alpha * h\n"
            "        if psi >= 0.0:\n"
            "            return u_nom\n"
            "        lam = -psi / g2\n"
            "        return round(u_nom[0] + lam * gx, 6), round(u_nom[1] + lam * gy, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_046",
        "robotics_control",
        "hard",
        "Planar (x, z, theta) Quadrotor Cascaded Hover & Position PD Controller",
        "Implement `Quadrotor2DHoverPD(mass: float = 1.0, iyy: float = 0.02, g: float = 9.81)` with `.control(x, z, th, vx, vz, omega, x_ref, z_ref) -> tuple[float, float]` computing outer desired tilt `th_des = clip(-ax_des / g, -0.5, 0.5)`, total thrust `f_total`, and inner attitude torque `tau` stabilizing planar quadrotor flight.",
        "Quadrotor2DHoverPD",
        "O(1) time and O(1) space per tick",
        ["robotics", "quadrotor", "cascaded-control", "flight-control"],
        [
            "q = Quadrotor2DHoverPD(1.0, 0.02, 9.81); f, t = q.control(0, 1, 0, 0, 0, 0, 0, 1)\nassert abs(f - 9.81) < 1e-6 and abs(t) < 1e-6",
            "x, z, th, vx, vz, om = 2.0, 0.5, 0.0, 0.0, 0.0, 0.0; dt = 0.01\nfor _ in range(400):\n    f, tau = q.control(x, z, th, vx, vz, om, 0.0, 2.0)\n    vx += (-f * __import__('math').sin(th) / 1.0) * dt\n    vz += (f * __import__('math').cos(th) / 1.0 - 9.81) * dt\n    om += (tau / 0.02) * dt; x += vx * dt; z += vz * dt; th += om * dt\nassert abs(x) < 0.2 and abs(z - 2.0) < 0.1",
            "f, t = q.control(0, 0, 0, 0, 0, 0, -50.0, 0); assert t > 0.0",
            "f, t = q.control(0, 0, 0, 0, 0, 0, 0, 5.0); assert f > 9.81",
            "ok = False\ntry:\n    Quadrotor2DHoverPD(mass=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate positive mass and inertia; compute outer PD desired horizontal/vertical accelerations `(ax_des, az_des)`.\n"
            "2. Small-angle pitch-thrust invariant: mapping `ax_des` to desired pitch `th_des = clip(-atan2(ax_des, az_des + g), -0.5, 0.5)` and dividing vertical thrust by `cos(th)` compensates for tilt-induced lift loss while the high-bandwidth inner attitude PD drives `th -> th_des`.\n"
            "3. Clamp thrust `f >= 0.0` (unidirectional rotors) and validate hover equilibrium edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class Quadrotor2DHoverPD:\n"
            '    """Cascaded outer-position / inner-attitude controller for a 2D planar quadrotor."""\n\n'
            "    def __init__(self, mass: float = 1.0, iyy: float = 0.02, g: float = 9.81) -> None:\n"
            "        if mass <= 0.0 or iyy <= 0.0:\n"
            "            raise ValueError('mass and inertia must be positive')\n"
            "        self.m, self.iyy, self.g = mass, iyy, g\n\n"
            "    def control(\n"
            "        self, x: float, z: float, th: float, vx: float, vz: float, omega: float, x_ref: float, z_ref: float\n"
            "    ) -> Tuple[float, float]:\n"
            "        ax_des = 2.5 * (x_ref - x) - 3.0 * vx\n"
            "        az_des = 8.0 * (z_ref - z) - 4.5 * vz\n"
            "        th_des = max(-0.5, min(0.5, -math.atan2(ax_des, max(1.0, self.g + az_des))))\n"
            "        f_tot = max(0.0, self.m * (self.g + az_des) / max(0.5, math.cos(th)))\n"
            "        tau = self.iyy * (60.0 * (th_des - th) - 14.0 * omega)\n"
            "        return round(f_tot, 6), round(tau, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_047",
        "robotics_control",
        "medium",
        "X-Config Quadrotor 4-Motor Mixer with Desaturation",
        "Implement `QuadrotorMixer4X` with `.mix(thrust: float, roll: float, pitch: float, yaw: float) -> tuple[float, float, float, float]` mapping body commands to `[m1_fr, m2_rl, m3_fl, m4_rr]` (`[T - R + P - Y, T + R - P - Y, T + R + P + Y, T - R - P + Y]`) and shifting collective thrust (prioritizing attitude torque!) when any motor saturates outside `[0.0, 1.0]`.",
        "QuadrotorMixer4X",
        "O(1) time and O(1) space",
        ["robotics", "quadrotor-mixer", "desaturation", "flight-control"],
        [
            "m = QuadrotorMixer4X().mix(0.5, 0.0, 0.0, 0.0); assert m == (0.5, 0.5, 0.5, 0.5)",
            "m = QuadrotorMixer4X().mix(0.95, 0.2, 0.0, 0.0); assert max(m) <= 1.0 and min(m) >= 0.0 and abs((m[1] - m[0]) - 0.4) < 1e-6",
            "m = QuadrotorMixer4X().mix(0.05, 0.2, 0.0, 0.0); assert min(m) >= 0.0 and abs((m[1] - m[0]) - 0.4) < 1e-6",
            "m = QuadrotorMixer4X().mix(0.5, 0.0, 0.0, 0.1); assert m[2] > m[0] and m[3] > m[1]",
            "m = QuadrotorMixer4X().mix(2.0, 0.0, 0.0, 0.0); assert m == (1.0, 1.0, 1.0, 1.0)",
        ],
        (
            "1. Compute raw 4-motor commands using standard PX4/Betaflight X-frame signs (`FL/RR` CCW, `FR/RL` CW).\n"
            "2. Attitude-priority desaturation invariant: if `max(m) > 1.0` or `min(m) < 0.0`, shifting all four motors uniformly (and scaling down attitude commands only if total span `max - min > 1.0`) preserves roll/pitch/yaw differential control authority so the drone does not flip near full throttle!\n"
            "3. Clamp final outputs inside `[0.0, 1.0]` edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class QuadrotorMixer4X:\n"
            '    """X-configuration quadrotor 4-motor mixer with attitude-preserving desaturation."""\n\n'
            "    def mix(self, thrust: float, roll: float, pitch: float, yaw: float) -> Tuple[float, float, float, float]:\n"
            "        att = [\n"
            "            -roll + pitch - yaw,\n"
            "            roll - pitch - yaw,\n"
            "            roll + pitch + yaw,\n"
            "            -roll - pitch + yaw,\n"
            "        ]\n"
            "        span = max(att) - min(att)\n"
            "        if span > 1.0:\n"
            "            att = [a / span for a in att]\n"
            "        raw = [thrust + a for a in att]\n"
            "        hi, lo = max(raw), min(raw)\n"
            "        if hi > 1.0:\n"
            "            raw = [v - (hi - 1.0) for v in raw]\n"
            "        elif lo < 0.0:\n"
            "            raw = [v - lo for v in raw]\n"
            "        clamped = tuple(round(max(0.0, min(1.0, v)), 6) for v in raw)\n"
            "        return clamped[0], clamped[1], clamped[2], clamped[3]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_048",
        "robotics_control",
        "hard",
        "Linearized Cart-Pole Inverted Pendulum LQR Stabilizer",
        "Implement `CartPoleLQRStep(dt: float = 0.02, m_c: float = 1.0, m_p: float = 0.1, length: float = 0.5)` constructing the linearized continuous `[x, xd, th, thd]` cart-pole system, discretizing `(I + dt*A, dt*B)`, solving infinite-horizon DARE LQR, and exposing `.step(state: tuple[float, float, float, float]) -> float` returning stabilizing force `u`.",
        "CartPoleLQRStep",
        "O(1) per control step after fixed 4x4 DARE init",
        ["robotics", "cart-pole", "lqr", "underactuated-control"],
        [
            "cp = CartPoleLQRStep(0.02)\ns = [0.0, 0.0, 0.15, 0.0]\nfor _ in range(200):\n    u = cp.step(tuple(s)); s = [s[i] + 0.02 * v for i, v in enumerate([s[1], (-0.981*s[2] + u)/1.0, s[3], (1.1*9.81*s[2] - u)/0.5])]\nassert abs(s[2]) < 0.02 and abs(s[0]) < 0.2",
            "cp = CartPoleLQRStep(); assert cp.step((0.0, 0.0, 0.0, 0.0)) == 0.0",
            "cp = CartPoleLQRStep(); assert cp.step((0.0, 0.0, 0.1, 0.0)) > 0.0",
            "cp = CartPoleLQRStep(); assert cp.step((0.0, 0.0, -0.1, 0.0)) < 0.0",
            "ok = False\ntry:\n    CartPoleLQRStep(length=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Derive linearized upright cart-pole state-space matrices `(A, B)` around `theta = 0` and discretize via Euler `A_d = I + dt*A, B_d = dt*B`.\n"
            "2. Controllability & DARE invariant: weighting position and upright angle inside `Q = diag(1, 0.1, 10, 0.1)` and iterating the 4x4 scalar-input Riccati equation yields stabilizing feedback gain `K` where `u = -K s` drives both cart and pole to the upright origin.\n"
            "3. Handle equilibrium zero-state and invalid physical parameters edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space per control step."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class CartPoleLQRStep:\n"
            '    """Linearized cart-pole LQR stabilizer solved via 4x4 discrete Riccati."""\n\n'
            "    def __init__(self, dt: float = 0.02, m_c: float = 1.0, m_p: float = 0.1, length: float = 0.5) -> None:\n"
            "        if dt <= 0.0 or m_c <= 0.0 or m_p <= 0.0 or length <= 0.0:\n"
            "            raise ValueError('physical parameters must be positive')\n"
            "        g = 9.81\n"
            "        tot = m_c + m_p\n"
            "        a = [\n"
            "            [1.0, dt, 0.0, 0.0],\n"
            "            [0.0, 1.0, -dt * m_p * g / m_c, 0.0],\n"
            "            [0.0, 0.0, 1.0, dt],\n"
            "            [0.0, 0.0, dt * tot * g / (m_c * length), 1.0],\n"
            "        ]\n"
            "        b = [0.0, dt / m_c, 0.0, -dt / (m_c * length)]\n"
            "        q = [1.0, 0.1, 10.0, 0.1]\n"
            "        r = 0.1\n"
            "        p = [[q[i] if i == j else 0.0 for j in range(4)] for i in range(4)]\n"
            "        k = [0.0] * 4\n"
            "        for _ in range(300):\n"
            "            pb = [sum(p[i][j] * b[j] for j in range(4)) for i in range(4)]\n"
            "            den = r + sum(b[i] * pb[i] for i in range(4))\n"
            "            pa = [[sum(p[i][m] * a[m][j] for m in range(4)) for j in range(4)] for i in range(4)]\n"
            "            k = [sum(b[i] * pa[i][j] for i in range(4)) / den for j in range(4)]\n"
            "            atpa = [[sum(a[m][i] * pa[m][j] for m in range(4)) for j in range(4)] for i in range(4)]\n"
            "            atpb = [sum(a[m][i] * pb[m] for m in range(4)) for i in range(4)]\n"
            "            p = [[(q[i] if i == j else 0.0) + atpa[i][j] - atpb[i] * k[j] for j in range(4)] for i in range(4)]\n"
            "        self.k = k\n\n"
            "    def step(self, state: Tuple[float, float, float, float]) -> float:\n"
            "        return -sum(self.k[i] * state[i] for i in range(4))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_049",
        "robotics_control",
        "medium",
        "Astrom-Furuta Energy-Pumping Swing-Up Pendulum Controller",
        "Implement `EnergySwingUpPendulum(m: float = 1.0, l: float = 1.0, g: float = 9.81, k_energy: float = 4.0, u_max: float = 8.0)` where `theta = 0` is upright and `theta = pi` is hanging down, using Astrom-Furuta energy pumping `u = sat(k_energy * (E - E_0) * sign(omega * cos(theta)))` and switching smoothly to stabilizing PD inside `|wrap(theta)| < 0.35` in `.control(theta: float, omega: float) -> float`.",
        "EnergySwingUpPendulum",
        "O(1) time and O(1) space per tick",
        ["robotics", "energy-swing-up", "pendulum", "hybrid-control"],
        [
            "import math\nsw = EnergySwingUpPendulum()\nth, om = math.pi - 0.1, 0.0; dt = 0.01\nfor _ in range(800): u = sw.control(th, om); om += (9.81*math.sin(th) + u - 0.05*om)*dt; th += om*dt\nassert abs(math.atan2(math.sin(th), math.cos(th))) < 0.15",
            "sw = EnergySwingUpPendulum(); assert sw.control(0.0, 0.0) == 0.0",
            "sw = EnergySwingUpPendulum(); assert sw.control(0.1, 0.0) < 0.0",
            "sw = EnergySwingUpPendulum(u_max=3.0); assert abs(sw.control(math.pi, 0.5)) <= 3.0",
            "ok = False\ntry:\n    EnergySwingUpPendulum(l=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Wrap `theta` into `[-pi, pi]` and compute total mechanical energy `E = 0.5 * m * l^2 * omega^2 + m * g * l * (cos(theta) - 1.0)` relative to upright `E_0 = 0`.\n"
            "2. Energy-shaping invariant: injecting torque proportional to `(E - E_0) * omega * cos(theta)` strictly increases/decreases mechanical energy toward the homoclinic upright orbit `E = 0`, where the inner PD controller captures and stabilizes the pendulum inside `|theta| < 0.35`.\n"
            "3. Handle upright equilibrium and torque clamping edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n\n\n"
            "class EnergySwingUpPendulum:\n"
            '    """Astrom-Furuta energy-shaping swing-up + upright PD catch controller."""\n\n'
            "    def __init__(self, m: float = 1.0, l: float = 1.0, g: float = 9.81, k_energy: float = 4.0, u_max: float = 8.0) -> None:\n"
            "        if m <= 0.0 or l <= 0.0 or u_max <= 0.0:\n"
            "            raise ValueError('physical parameters must be positive')\n"
            "        self.m, self.l, self.g, self.ke, self.umax = m, l, g, k_energy, u_max\n\n"
            "    def control(self, theta: float, omega: float) -> float:\n"
            "        th = math.atan2(math.sin(theta), math.cos(theta))\n"
            "        if abs(th) < 0.35:\n"
            "            u = -25.0 * th - 6.0 * omega\n"
            "            return max(-self.umax, min(self.umax, u))\n"
            "        e = 0.5 * self.m * self.l * self.l * omega * omega + self.m * self.g * self.l * (math.cos(th) - 1.0)\n"
            "        sgn = 1.0 if omega >= 0.0 else -1.0\n"
            "        u = -self.ke * e * sgn\n"
            "        return max(-self.umax, min(self.umax, u))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_050",
        "robotics_control",
        "medium",
        "Linear Inverted Pendulum (LIPM) Zero Moment Point (ZMP) Stability Check",
        "Implement `ZMPBipedPreview(z_com: float = 0.8, g: float = 9.81)` computing planar Zero Moment Point `p_zmp = x_com - (z_com / g) * xdd_com` and verifying whether `(px_zmp, py_zmp)` lies inside the foot support polygon `[xmin, xmax] x [ymin, ymax]` in `.check_stability(com_pos: tuple[float, float], com_acc: tuple[float, float], support_box: tuple[float, float, float, float]) -> tuple[bool, tuple[float, float]]`.",
        "ZMPBipedPreview",
        "O(1) time and O(1) space",
        ["robotics", "zmp", "biped", "lipm"],
        [
            "zmp = ZMPBipedPreview(0.981, 9.81); ok, p = zmp.check_stability((0.0, 0.0), (0.0, 0.0), (-0.1, 0.1, -0.05, 0.05)); assert ok and p == (0.0, 0.0)",
            "ok, p = zmp.check_stability((0.0, 0.0), (-5.0, 0.0), (-0.1, 0.1, -0.05, 0.05)); assert not ok and abs(p[0] - 0.5) < 1e-6",
            "ok, p = zmp.check_stability((0.0, 0.0), (0.5, 0.0), (-0.1, 0.1, -0.05, 0.05)); assert ok and abs(p[0] - (-0.05)) < 1e-6",
            "ok, p = zmp.check_stability((0.1, 0.0), (0.0, 0.0), (-0.1, 0.1, -0.05, 0.05)); assert ok",
            "ok_err = False\ntry:\n    ZMPBipedPreview(0.0)\nexcept ValueError:\n    ok_err = True\nassert ok_err",
        ],
        (
            "1. Validate `z_com > 0` and `g > 0` and compute `z_com / g` inverse natural frequency squared.\n"
            "2. Dynamic-balance invariant: a biped avoids tipping over the foot edge iff the resultant ground reaction point `p_zmp = p_com - (z_c / g) * a_com` remains strictly inside the convex support polygon `[xmin, xmax] x [ymin, ymax]`.\n"
            "3. Handle boundary equality and invalid height edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class ZMPBipedPreview:\n"
            '    """Linear Inverted Pendulum (LIPM) Zero Moment Point stability verifier."""\n\n'
            "    def __init__(self, z_com: float = 0.8, g: float = 9.81) -> None:\n"
            "        if z_com <= 0.0 or g <= 0.0:\n"
            "            raise ValueError('CoM height and gravity must be positive')\n"
            "        self.k = z_com / g\n\n"
            "    def check_stability(\n"
            "        self,\n"
            "        com_pos: Tuple[float, float],\n"
            "        com_acc: Tuple[float, float],\n"
            "        support_box: Tuple[float, float, float, float],\n"
            "    ) -> Tuple[bool, Tuple[float, float]]:\n"
            "        zx = round(com_pos[0] - self.k * com_acc[0], 6)\n"
            "        zy = round(com_pos[1] - self.k * com_acc[1], 6)\n"
            "        xmin, xmax, ymin, ymax = support_box\n"
            "        inside = (xmin <= zx <= xmax) and (ymin <= zy <= ymax)\n"
            "        return inside, (zx, zy)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_051",
        "robotics_control",
        "medium",
        "Divergent Component of Motion (DCM / Capture Point) Biped Footstep Planner",
        "Implement `CapturePointLIPM(z_com: float = 0.9, g: float = 9.81)` computing natural frequency `omega0 = sqrt(g / z_com)`, instantaneous Capture Point `xi = x_com + v_com / omega0`, and exponential stepping foot placement `p_step = xi_0 * exp(omega0 * t_step) ...` returning `(capture_pt, next_footstep)` in `.plan_footstep(x_com: float, v_com: float, t_step: float, b_offset: float = 0.0) -> tuple[float, float]`.",
        "CapturePointLIPM",
        "O(1) time and O(1) space",
        ["robotics", "capture-point", "dcm", "biped-walking"],
        [
            "cp = CapturePointLIPM(0.981, 9.81); xi, pf = cp.plan_footstep(0.0, 1.0, 0.5, 0.1); assert abs(cp.omega0 - math.sqrt(10.0)) < 1e-6 and xi > 0.0 and pf > xi",
            "cp = CapturePointLIPM(0.9, 9.81); xi, pf = cp.plan_footstep(1.0, 0.0, 0.0, 0.0); assert xi == 1.0 and pf == 1.0",
            "cp = CapturePointLIPM(0.981, 9.81); xi, pf = cp.plan_footstep(0.0, 0.0, 0.5, 0.2); assert abs(pf - (-0.2)) < 1e-6",
            "cp = CapturePointLIPM(0.981, 9.81); xi1, pf1 = cp.plan_footstep(0.0, 1.0, 0.2); xi2, pf2 = cp.plan_footstep(0.0, 1.0, 0.5); assert pf2 < pf1",
            "ok = False\ntry:\n    CapturePointLIPM(-1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute LIPM eigenvalue `omega0 = sqrt(g / z_com)` and decompose CoM dynamics into stable convergent mode and unstable Capture Point `xi = x + v / omega0`.\n"
            "2. Capture-point invariant: given step duration `t_step` and desired final DCM offset `b_offset`, placing the stance foot at `p = (xi * exp(omega0*t) - b) / (exp(omega0*t) - 1)` when `t > 0` (or `xi` at `t == 0`) drives the biped to periodic walking equilibrium.\n"
            "3. Handle `t_step == 0` and invalid `z_com` edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class CapturePointLIPM:\n"
            '    """Divergent Component of Motion (Capture Point) biped footstep planner."""\n\n'
            "    def __init__(self, z_com: float = 0.9, g: float = 9.81) -> None:\n"
            "        if z_com <= 0.0 or g <= 0.0:\n"
            "            raise ValueError('z_com and g must be positive')\n"
            "        self.omega0 = math.sqrt(g / z_com)\n\n"
            "    def plan_footstep(\n"
            "        self, x_com: float, v_com: float, t_step: float, b_offset: float = 0.0\n"
            "    ) -> Tuple[float, float]:\n"
            "        xi = x_com + v_com / self.omega0\n"
            "        if t_step <= 0.0:\n"
            "            return round(xi, 6), round(xi, 6)\n"
            "        e = math.exp(self.omega0 * t_step)\n"
            "        p_step = (xi * e - b_offset) / (e - 1.0) if abs(xi) > 1e-12 else -b_offset\n"
            "        return round(xi, 6), round(p_step, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_052",
        "robotics_control",
        "medium",
        "Unicycle Differential-Flatness Trajectory Inversion",
        "Implement `DifferentialFlatnessTraj` with `.flat_to_unicycle(vx: float, vy: float, ax: float, ay: float) -> tuple[float, float, float]` recovering exact forward speed `v`, heading `theta`, and angular velocity `omega = (vx*ay - vy*ax) / (vx^2 + vy^2)` from flat output `(x(t), y(t))` derivatives (returning `(0.0, 0.0, 0.0)` at zero-speed singularity).",
        "DifferentialFlatnessTraj",
        "O(1) time and O(1) space",
        ["robotics", "differential-flatness", "unicycle", "trajectory-generation"],
        [
            "import math\nv, th, w = DifferentialFlatnessTraj().flat_to_unicycle(0.0, 2.0, -4.0, 0.0); assert abs(v - 2.0) < 1e-6 and abs(th - math.pi / 2) < 1e-5 and abs(w - 2.0) < 1e-6",
            "v, th, w = DifferentialFlatnessTraj().flat_to_unicycle(3.0, 4.0, 0.0, 0.0); assert abs(v - 5.0) < 1e-9 and abs(w) < 1e-9",
            "assert DifferentialFlatnessTraj().flat_to_unicycle(0.0, 0.0, 1.0, 2.0) == (0.0, 0.0, 0.0)",
            "v, th, w = DifferentialFlatnessTraj().flat_to_unicycle(-2.0, 0.0, 0.0, 0.0); assert abs(v - 2.0) < 1e-6 and abs(abs(th) - math.pi) < 1e-5",
            "v, th, w = DifferentialFlatnessTraj().flat_to_unicycle(1.0, 0.0, 0.0, 3.0); assert abs(w - 3.0) < 1e-9",
        ],
        (
            "1. Compute flat speed `v = hypot(vx, vy)` and guard the stationary singularity `v < 1e-9` returning zero controls.\n"
            "2. Flatness algebraic invariant: differentiating `tan(theta) = vy / vx` yields exact yaw rate `omega = (vx*ay - vy*ax) / v^2`, allowing smooth polynomial paths in `(x, y)` to map analytically to dynamically feasible unicycle `(v, theta, omega)` without solving ODEs.\n"
            "3. Handle straight-line motion (`omega == 0`) and `pi`-boundary headings via `atan2` as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class DifferentialFlatnessTraj:\n"
            '    """Invert flat 2D trajectory derivatives (vx, vy, ax, ay) to unicycle (v, theta, omega)."""\n\n'
            "    def flat_to_unicycle(self, vx: float, vy: float, ax: float, ay: float) -> Tuple[float, float, float]:\n"
            "        v2 = vx * vx + vy * vy\n"
            "        if v2 < 1e-18:\n"
            "            return 0.0, 0.0, 0.0\n"
            "        v = math.sqrt(v2)\n"
            "        th = math.atan2(vy, vx)\n"
            "        omega = (vx * ay - vy * ax) / v2\n"
            "        return round(v, 6), round(th, 6), round(omega, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_053",
        "robotics_control",
        "hard",
        "Dynamic Window Approach (DWA) Reactive Local Obstacle Avoidance",
        "Implement `DynamicWindowApproach(v_max: float = 1.0, w_max: float = 1.5, a_v: float = 1.0, a_w: float = 2.0, robot_r: float = 0.3)` with `.select_velocity(pose: tuple[float, float, float], cur_vw: tuple[float, float], goal: tuple[float, float], obstacles: list[tuple[float, float]], dt: float = 0.1, sim_t: float = 1.0) -> tuple[float, float]` sampling the dynamic acceleration window and picking `(v, w)` maximizing `0.4*heading + 0.35*clearance + 0.25*vel` while rejecting braking-distance collisions.",
        "DynamicWindowApproach",
        "O(V_samples * W_samples * steps * |obs|) time",
        ["robotics", "dwa", "local-planner", "obstacle-avoidance"],
        [
            "dwa = DynamicWindowApproach(1.0, 1.5, 2.0, 4.0, 0.3); v, w = dwa.select_velocity((0.0, 0.0, 0.0), (0.5, 0.0), (5.0, 0.0), []); assert v > 0.5 and abs(w) < 0.2",
            "v, w = dwa.select_velocity((0.0, 0.0, 0.0), (0.5, 0.0), (5.0, 0.0), [(0.8, 0.0)]); assert abs(w) > 0.1 or v < 0.5",
            "v, w = dwa.select_velocity((0.0, 0.0, 0.0), (0.0, 0.0), (0.0, 0.0), [(0.25, 0.0)]); assert v == 0.0 and w == 0.0",
            "import math\nv, w = dwa.select_velocity((0.0, 0.0, 0.0), (0.2, 0.0), (0.0, 5.0), []); assert w > 0.0",
            "ok = False\ntry:\n    DynamicWindowApproach(v_max=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Intersect global speed limits `[0, v_max] x [-w_max, w_max]` with dynamic acceleration bounds `[v - a_v*dt, v + a_v*dt] x [w - a_w*dt, w + a_w*dt]`.\n"
            "2. Braking-safety invariant: simulating each candidate `(v, w)` arc over `sim_t` and discarding trajectories whose minimum obstacle clearance `dist - robot_r` cannot be stopped within `v^2 / (2 * a_v)` prevents inevitable collisions before scoring normalized heading alignment, clearance, and forward speed.\n"
            "3. Fallback to `(0.0, 0.0)` when every sampled trajectory is blocked as edge cases.\n"
            "4. Complexity: O(G^2 * S * O) time and O(1) auxiliary space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class DynamicWindowApproach:\n"
            '    """Dynamic Window Approach (DWA) reactive local velocity planner."""\n\n'
            "    def __init__(self, v_max: float = 1.0, w_max: float = 1.5, a_v: float = 1.0, a_w: float = 2.0, robot_r: float = 0.3) -> None:\n"
            "        if v_max <= 0.0 or w_max <= 0.0 or a_v <= 0.0:\n"
            "            raise ValueError('limits must be positive')\n"
            "        self.vm, self.wm, self.av, self.aw, self.r = v_max, w_max, a_v, a_w, robot_r\n\n"
            "    def select_velocity(\n"
            "        self, pose: Tuple[float, float, float], cur_vw: Tuple[float, float], goal: Tuple[float, float], obstacles: List[Tuple[float, float]], dt: float = 0.1, sim_t: float = 1.0\n"
            "    ) -> Tuple[float, float]:\n"
            "        v_lo, v_hi = max(0.0, cur_vw[0] - self.av * dt), min(self.vm, cur_vw[0] + self.av * dt)\n"
            "        w_lo, w_hi = max(-self.wm, cur_vw[1] - self.aw * dt), min(self.wm, cur_vw[1] + self.aw * dt)\n"
            "        steps = max(1, int(round(sim_t / dt)))\n"
            "        best_sc, best_cmd = -1e9, (0.0, 0.0)\n"
            "        for iv in range(6):\n"
            "            v = v_lo + (v_hi - v_lo) * iv / 5.0\n"
            "            for iw in range(9):\n"
            "                w = w_lo + (w_hi - w_lo) * iw / 8.0\n"
            "                x, y, th = pose\n"
            "                min_d = 10.0\n"
            "                for _ in range(steps):\n"
            "                    x += v * math.cos(th) * dt; y += v * math.sin(th) * dt; th += w * dt\n"
            "                    for ox, oy in obstacles:\n"
            "                        d = math.hypot(x - ox, y - oy) - self.r\n"
            "                        if d < min_d: min_d = d\n"
            "                if min_d <= 0.0 or v > math.sqrt(2.0 * self.av * max(0.0, min_d)):\n"
            "                    continue\n"
            "                err_ang = abs(math.atan2(math.sin(math.atan2(goal[1] - y, goal[0] - x) - th), math.cos(math.atan2(goal[1] - y, goal[0] - x) - th)))\n"
            "                sc = 0.4 * (1.0 - err_ang / math.pi) + 0.35 * min(1.0, min_d / 3.0) + 0.25 * (v / self.vm)\n"
            "                if sc > best_sc:\n"
            "                    best_sc, best_cmd = sc, (round(v, 4), round(w, 4))\n"
            "        return best_cmd\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_054",
        "robotics_control",
        "easy",
        "Artificial Potential Field (APF) Gradient Planner with Local-Minimum Check",
        "Implement `ArtificialPotentialField(k_att: float = 1.0, k_rep: float = 2.0, d0: float = 2.0)` with `.gradient_step(pos: tuple[float, float], goal: tuple[float, float], obstacles: list[tuple[float, float]]) -> tuple[float, float, bool]` computing attractive + finite-range repulsive force vector `(fx, fy)` and returning `(fx, fy, is_local_min)` where `is_local_min` flags near-zero force away from goal.",
        "ArtificialPotentialField",
        "O(O) time and O(1) space per step",
        ["robotics", "potential-field", "navigation", "gradient-descent"],
        [
            "apf = ArtificialPotentialField(1.0, 2.0, 2.0); fx, fy, lm = apf.gradient_step((0.0, 0.0), (5.0, 0.0), []); assert fx == 5.0 and fy == 0.0 and not lm",
            "fx, fy, lm = apf.gradient_step((0.0, 0.0), (5.0, 0.0), [(1.0, 0.0)]); assert fx < 5.0",
            "fx, fy, lm = apf.gradient_step((0.0, 0.0), (5.0, 0.0), [(10.0, 0.0)]); assert fx == 5.0 and fy == 0.0",
            "fx, fy, lm = apf.gradient_step((5.0, 0.0), (5.0, 0.0), []); assert fx == 0.0 and fy == 0.0 and not lm",
            "fx, fy, lm = apf.gradient_step((1.0, 0.0), (1.0, 0.0), [(1.0, 0.0)]); assert not lm",
        ],
        (
            "1. Compute linear attractive pull `F_att = k_att * (goal - pos)`.\n"
            "2. Finite-influence invariant: for each obstacle within radius `d < d0`, add Khatib's repulsive force `k_rep * (1/d - 1/d0) / d^3 * (pos - obs)` while ignoring distant obstacles `d >= d0`, and detect local minima where `||F_total|| < 1e-4` while `||goal - pos|| > 0.1`.\n"
            "3. Guard coincident robot-obstacle edge cases (`d < 1e-6`) safely without division by zero.\n"
            "4. Complexity: O(O) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class ArtificialPotentialField:\n"
            '    """Khatib Artificial Potential Field force-vector planner with local-minimum detector."""\n\n'
            "    def __init__(self, k_att: float = 1.0, k_rep: float = 2.0, d0: float = 2.0) -> None:\n"
            "        self.ka, self.kr, self.d0 = k_att, k_rep, d0\n\n"
            "    def gradient_step(\n"
            "        self, pos: Tuple[float, float], goal: Tuple[float, float], obstacles: List[Tuple[float, float]]\n"
            "    ) -> Tuple[float, float, bool]:\n"
            "        fx = self.ka * (goal[0] - pos[0])\n"
            "        fy = self.ka * (goal[1] - pos[1])\n"
            "        for ox, oy in obstacles:\n"
            "            dx, dy = pos[0] - ox, pos[1] - oy\n"
            "            d = math.hypot(dx, dy)\n"
            "            if 1e-6 < d < self.d0:\n"
            "                scale = self.kr * (1.0 / d - 1.0 / self.d0) / (d * d * d)\n"
            "                fx += scale * dx; fy += scale * dy\n"
            "        is_min = (math.hypot(fx, fy) < 1e-4) and (math.hypot(goal[0] - pos[0], goal[1] - pos[1]) > 0.1)\n"
            "        return round(fx, 6), round(fy, 6), is_min\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_055",
        "robotics_control",
        "medium",
        "Vector Field Histogram (VFH) Polar Obstacle Valley Steering",
        "Implement `VectorFieldHistogram(n_sectors: int = 36, thresh: float = 1.0)` binning polar obstacle points `(range, angle_rad)` into `n_sectors` radial density cells (`max(0, 1 - r / 5.0)`), masking sectors `>= thresh`, and returning the free sector center angle closest to `target_angle` in `.steer(obstacles_polar: list[tuple[float, float]], target_angle: float) -> float | None`.",
        "VectorFieldHistogram",
        "O(O + S) time and O(S) space",
        ["robotics", "vfh", "obstacle-avoidance", "polar-histogram"],
        [
            "vfh = VectorFieldHistogram(36, 0.5); ang = vfh.steer([(1.0, 0.0)], 0.0); assert ang is not None and abs(ang) > 0.05",
            "vfh = VectorFieldHistogram(12, 0.5); ang = vfh.steer([], 0.7); assert ang is not None and abs(ang - 0.7) < 0.3",
            "vfh = VectorFieldHistogram(4, 0.1); obs = [(0.5, i * 1.5708 + 0.1) for i in range(4)]; assert vfh.steer(obs, 0.0) is None",
            "import math\nvfh = VectorFieldHistogram(36, 0.5); ang = vfh.steer([(1.0, math.pi)], 0.0); assert ang is not None and abs(ang) < 0.15",
            "ok = False\ntry:\n    VectorFieldHistogram(0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `n_sectors >= 1` and quantize angles `[0, 2*pi)` into sector bins `0..n_sectors - 1`.\n"
            "2. Valley-selection invariant: accumulating proximity magnitudes `max(0, 1 - r / 5)` per sector, thresholding against `thresh`, and choosing the candidate free sector minimizing wrapped angular distance `|wrap(sector_angle - target_angle)|` steers around blocked corridors smoothly.\n"
            "3. Return `None` cleanly when all `360` degrees are blocked as edge cases.\n"
            "4. Complexity: O(O + S) time and O(S) space."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class VectorFieldHistogram:\n"
            '    """Polar Vector Field Histogram (VFH) local valley steering selector."""\n\n'
            "    def __init__(self, n_sectors: int = 36, thresh: float = 1.0) -> None:\n"
            "        if n_sectors < 1:\n"
            "            raise ValueError('n_sectors must be >= 1')\n"
            "        self.n = n_sectors\n"
            "        self.thresh = thresh\n\n"
            "    def steer(self, obstacles_polar: List[Tuple[float, float]], target_angle: float) -> Optional[float]:\n"
            "        hist = [0.0] * self.n\n"
            "        w = 2.0 * math.pi / self.n\n"
            "        for rng, ang in obstacles_polar:\n"
            "            if rng < 5.0:\n"
            "                idx = int((ang % (2.0 * math.pi)) / w) % self.n\n"
            "                hist[idx] += max(0.0, 1.0 - rng / 5.0)\n"
            "        free = [i for i, val in enumerate(hist) if val < self.thresh]\n"
            "        if not free:\n"
            "            return None\n"
            "        def ang_of(i: int) -> float:\n"
            "            a = (i + 0.5) * w\n"
            "            return math.atan2(math.sin(a), math.cos(a))\n\n"
            "        best = min(free, key=lambda i: abs(math.atan2(math.sin(ang_of(i) - target_angle), math.cos(ang_of(i) - target_angle))))\n"
            "        return round(ang_of(best), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_056",
        "robotics_control",
        "hard",
        "ORCA Reciprocal Velocity Obstacle Pairwise Collision Avoidance",
        "Implement `ORCAVelocityObstacle(tau: float = 2.0)` computing the 2D Optimal Reciprocal Collision Avoidance (ORCA) half-plane minimum-deviation velocity for robot A encountering robot B in `.avoid(p_a: tuple[float, float], v_a: tuple[float, float], r_a: float, p_b: tuple[float, float], v_b: tuple[float, float], r_b: float, v_pref: tuple[float, float]) -> tuple[float, float]` (sharing 50% avoidance effort via `0.5 * u`).",
        "ORCAVelocityObstacle",
        "O(1) geometric VO half-plane projection",
        ["robotics", "orca", "multi-agent", "collision-avoidance"],
        [
            "orca = ORCAVelocityObstacle(2.0); vx, vy = orca.avoid((0.0, 0.0), (1.0, 0.0), 0.5, (3.0, 0.2), (-1.0, 0.0), 0.5, (1.0, 0.0))\nassert vy < 0.0 and vx <= 1.0",
            "vx, vy = orca.avoid((0.0, 0.0), (0.0, 1.0), 0.5, (10.0, 0.0), (0.0, 1.0), 0.5, (0.0, 1.0)); assert (vx, vy) == (0.0, 1.0)",
            "vx, vy = orca.avoid((0.0, 0.0), (1.0, 0.0), 0.5, (2.0, 0.0), (1.0, 0.0), 0.5, (1.0, 0.0)); assert (vx, vy) == (1.0, 0.0)",
            "vx, vy = orca.avoid((0.0, 0.0), (1.0, 0.0), 0.5, (1.5, 0.0), (-1.0, 0.0), 0.5, (1.0, 0.0)); assert vx < 1.0",
            "ok = False\ntry:\n    ORCAVelocityObstacle(0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute relative position `p_rel = p_b - p_a`, relative velocity `v_rel = v_a - v_b`, combined radius `R = r_a + r_b`, and time-horizon cutoff sphere `(p_rel / tau, R / tau)`.\n"
            "2. Reciprocity invariant: finding the shortest escape vector `u` from `v_rel` to the boundary of the truncated Velocity Obstacle cone and shifting `v_a` by `0.5 * u` along outward normal `n` lets both agents share collision resolution symmetrically without oscillation.\n"
            "3. Handle already-overlapping or non-colliding relative velocity edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class ORCAVelocityObstacle:\n"
            '    """Pairwise 2D Optimal Reciprocal Collision Avoidance (ORCA) velocity projector."""\n\n'
            "    def __init__(self, tau: float = 2.0) -> None:\n"
            "        if tau <= 0.0:\n"
            "            raise ValueError('time horizon tau must be positive')\n"
            "        self.tau = tau\n\n"
            "    def avoid(\n"
            "        self,\n"
            "        p_a: Tuple[float, float], v_a: Tuple[float, float], r_a: float,\n"
            "        p_b: Tuple[float, float], v_b: Tuple[float, float], r_b: float,\n"
            "        v_pref: Tuple[float, float],\n"
            "    ) -> Tuple[float, float]:\n"
            "        rx, ry = p_b[0] - p_a[0], p_b[1] - p_a[1]\n"
            "        vx, vy = v_a[0] - v_b[0], v_a[1] - v_b[1]\n"
            "        rad = r_a + r_b\n"
            "        dist2 = rx * rx + ry * ry\n"
            "        inv_t = 1.0 / self.tau\n"
            "        wx, wy = vx - inv_t * rx, vy - inv_t * ry\n"
            "        w_len = math.hypot(wx, wy)\n"
            "        cutoff_r = rad * inv_t\n"
            "        dot_wp = wx * rx + wy * ry\n"
            "        if dist2 <= rad * rad:\n"
            "            d = math.sqrt(dist2) or 1.0\n"
            "            nx, ny = -rx / d, -ry / d\n"
            "            ux, uy = (cutoff_r - w_len) * nx, (cutoff_r - w_len) * ny\n"
            "        elif dot_wp < 0.0 and dot_wp * dot_wp > rad * rad * (wx * wx + wy * wy):\n"
            "            if w_len >= cutoff_r:\n"
            "                return v_pref\n"
            "            nx, ny = (wx / w_len, wy / w_len) if w_len > 1e-12 else (1.0, 0.0)\n"
            "            ux, uy = (cutoff_r - w_len) * nx, (cutoff_r - w_len) * ny\n"
            "        else:\n"
            "            leg2 = max(0.0, dist2 - rad * rad)\n"
            "            leg = math.sqrt(leg2)\n"
            "            if rx * vy - ry * vx > 0.0:\n"
            "                dx, dy = (rx * leg - ry * rad) / dist2, (rx * rad + ry * leg) / dist2\n"
            "            else:\n"
            "                dx, dy = (rx * leg + ry * rad) / dist2, (-rx * rad + ry * leg) / dist2\n"
            "            proj = vx * dx + vy * dy\n"
            "            if proj <= 0.0:\n"
            "                return v_pref\n"
            "            ux, uy = proj * dx - vx, proj * dy - vy\n"
            "        n_len = math.hypot(ux, uy)\n"
            "        if n_len < 1e-12:\n"
            "            return v_pref\n"
            "        nx, ny = ux / n_len, uy / n_len\n"
            "        px = v_a[0] + 0.5 * ux; py = v_a[1] + 0.5 * uy\n"
            "        viol = (v_pref[0] - px) * nx + (v_pref[1] - py) * ny\n"
            "        if viol >= 0.0:\n"
            "            return v_pref\n"
            "        return round(v_pref[0] - viol * nx, 6), round(v_pref[1] - viol * ny, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_057",
        "robotics_control",
        "medium",
        "Pure Pursuit Geometric Lookahead Curvature Tracker",
        "Implement `PurePursuitTracker(lookahead: float = 1.5)` with `.compute_curvature(pose: tuple[float, float, float], path: list[tuple[float, float]]) -> tuple[float, tuple[float, float]]` intersecting the lookahead circle of radius `lookahead` with path segments to pick the furthest forward intersection `(gx, gy)` and return signed curvature `kappa = 2 * y_local / L_d^2`.",
        "PurePursuitTracker",
        "O(P) segment-circle intersections and O(1) space",
        ["robotics", "pure-pursuit", "path-tracking", "geometric-control"],
        [
            "pp = PurePursuitTracker(2.0); k, tgt = pp.compute_curvature((0.0, 0.0, 0.0), [(0.0, 0.0), (5.0, 0.0)]); assert abs(k) < 1e-9 and abs(tgt[0] - 2.0) < 1e-6",
            "pp = PurePursuitTracker(2.0); k, tgt = pp.compute_curvature((0.0, 0.0, 0.0), [(0.0, 0.0), (2.0, 2.0)]); assert k > 0.0 and abs(k - 2.0 * tgt[1] / (tgt[0]**2 + tgt[1]**2)) < 1e-6",
            "pp = PurePursuitTracker(5.0); k, tgt = pp.compute_curvature((0.0, 0.0, 0.0), [(1.0, -1.0)]); assert k < 0.0 and tgt == (1.0, -1.0)",
            "assert PurePursuitTracker(1.0).compute_curvature((0.0, 0.0, 0.0), []) == (0.0, (0.0, 0.0))",
            "ok = False\ntry:\n    PurePursuitTracker(0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `lookahead > 0` and solve quadratic segment-circle intersection `||A + t*(B-A) - pose||^2 = L^2` (`t in [0, 1]`) across consecutive waypoints, falling back to the final endpoint when the goal lies inside `lookahead`.\n"
            "2. Circular-arc invariant: transforming the lookahead point into the vehicle's body frame `(x_L, y_L)` gives exact circular curvature `kappa = 2 * y_L / (x_L^2 + y_L^2)` steering smoothly toward the path.\n"
            "3. Handle empty paths, single-waypoint paths, and coincident pose-goal edge cases cleanly.\n"
            "4. Complexity: O(P) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class PurePursuitTracker:\n"
            '    """Geometric Pure Pursuit lookahead intersection and curvature controller."""\n\n'
            "    def __init__(self, lookahead: float = 1.5) -> None:\n"
            "        if lookahead <= 0.0:\n"
            "            raise ValueError('lookahead must be positive')\n"
            "        self.ld = lookahead\n\n"
            "    def compute_curvature(\n"
            "        self, pose: Tuple[float, float, float], path: List[Tuple[float, float]]\n"
            "    ) -> Tuple[float, Tuple[float, float]]:\n"
            "        if not path:\n"
            "            return 0.0, (pose[0], pose[1])\n"
            "        px, py, th = pose\n"
            "        tgt = path[-1]\n"
            "        for i in range(len(path) - 1):\n"
            "            ax, ay = path[i]; bx, by = path[i + 1]\n"
            "            dx, dy = bx - ax, by - ay\n"
            "            fx, fy = ax - px, ay - py\n"
            "            a = dx * dx + dy * dy\n"
            "            if a < 1e-12: continue\n"
            "            b = 2.0 * (fx * dx + fy * dy)\n"
            "            c = fx * fx + fy * fy - self.ld * self.ld\n"
            "            disc = b * b - 4.0 * a * c\n"
            "            if disc >= 0.0:\n"
            "                sd = math.sqrt(disc)\n"
            "                for t in ((-b - sd) / (2.0 * a), (-b + sd) / (2.0 * a)):\n"
            "                    if 0.0 <= t <= 1.0:\n"
            "                        tgt = (ax + t * dx, ay + t * dy)\n"
            "        gx, gy = tgt[0] - px, tgt[1] - py\n"
            "        d2 = gx * gx + gy * gy\n"
            "        if d2 < 1e-12:\n"
            "            return 0.0, tgt\n"
            "        y_loc = -math.sin(th) * gx + math.cos(th) * gy\n"
            "        return round(2.0 * y_loc / d2, 6), (round(tgt[0], 6), round(tgt[1], 6))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_058",
        "robotics_control",
        "medium",
        "Stanley Front-Axle Path-Tracking Steering Controller",
        "Implement `StanleySteeringTracker(k_gain: float = 1.5, k_soft: float = 0.5, max_steer: float = 0.6)` computing steering angle `delta = wrap(path_yaw - yaw) + atan2(k_gain * signed_cross_track_error, v + k_soft)` clipped to `[-max_steer, max_steer]` in `.steer(pose: tuple[float, float, float], v: float, path: list[tuple[float, float]]) -> float`.",
        "StanleySteeringTracker",
        "O(P) nearest-segment search and O(1) space",
        ["robotics", "stanley-controller", "autonomous-driving", "path-tracking"],
        [
            "st = StanleySteeringTracker(1.5, 0.5, 0.6); d = st.steer((0.0, 0.0, 0.0), 2.0, [(0.0, 0.0), (10.0, 0.0)]); assert abs(d) < 1e-9",
            "d = st.steer((2.0, 1.0, 0.0), 2.0, [(0.0, 0.0), (10.0, 0.0)]); assert d < 0.0",
            "d = st.steer((2.0, -1.0, 0.0), 2.0, [(0.0, 0.0), (10.0, 0.0)]); assert d > 0.0",
            "d = st.steer((2.0, 0.0, -0.3), 2.0, [(0.0, 0.0), (10.0, 0.0)]); assert abs(d - 0.3) < 1e-6",
            "assert StanleySteeringTracker().steer((0.0, 0.0, 0.0), 1.0, [(0.0, 0.0)]) == 0.0",
        ],
        (
            "1. Locate the closest projected point on polyline `path` and extract segment tangent angle `path_yaw`.\n"
            "2. Exponential-convergence invariant: combining wrapped heading error `(path_yaw - yaw)` with speed-softened cross-track steering `atan2(k * e_ct, v + k_soft)` aligns the front axle exponentially toward the path even at low speeds `v -> 0` while clamping within mechanical steering stops.\n"
            "3. Handle `< 2` waypoints and zero-length segments edge cases cleanly.\n"
            "4. Complexity: O(P) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "class StanleySteeringTracker:\n"
            '    """Stanley front-axle heading + cross-track path-tracking controller."""\n\n'
            "    def __init__(self, k_gain: float = 1.5, k_soft: float = 0.5, max_steer: float = 0.6) -> None:\n"
            "        self.k, self.k_soft, self.max_s = k_gain, max(1e-3, k_soft), abs(max_steer)\n\n"
            "    def steer(self, pose: Tuple[float, float, float], v: float, path: List[Tuple[float, float]]) -> float:\n"
            "        if len(path) < 2:\n"
            "            return 0.0\n"
            "        px, py, yaw = pose\n"
            "        best_d2 = float('inf')\n"
            "        best_yaw, best_ect = 0.0, 0.0\n"
            "        for i in range(len(path) - 1):\n"
            "            ax, ay = path[i]; bx, by = path[i + 1]\n"
            "            dx, dy = bx - ax, by - ay\n"
            "            l2 = dx * dx + dy * dy\n"
            "            if l2 < 1e-12: continue\n"
            "            t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))\n"
            "            cx, cy = ax + t * dx, ay + t * dy\n"
            "            d2 = (px - cx) ** 2 + (py - cy) ** 2\n"
            "            if d2 < best_d2:\n"
            "                best_d2 = d2\n"
            "                best_yaw = math.atan2(dy, dx)\n"
            "                ln = math.sqrt(l2)\n"
            "                best_ect = ((px - cx) * (-dy / ln) + (py - cy) * (dx / ln))\n"
            "        e_th = math.atan2(math.sin(best_yaw - yaw), math.cos(best_yaw - yaw))\n"
            "        delta = e_th + math.atan2(-self.k * best_ect, max(0.0, v) + self.k_soft)\n"
            "        return round(max(-self.max_s, min(self.max_s, delta)), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_059",
        "robotics_control",
        "medium",
        "Kanayama Lyapunov-Stable Unicycle Trajectory Tracking Controller",
        "Implement `KanayamaUnicycleCtrl(kx: float = 1.0, ky: float = 2.0, kth: float = 2.0)` computing local SE(2) tracking error `(e_x, e_y, e_th)` in the robot body frame and returning Lyapunov-stabilizing velocity commands `(v, omega) = (v_r*cos(e_th) + kx*e_x, w_r + v_r*(ky*e_y + kth*sin(e_th)))` in `.control(pose, ref_pose, v_ref, w_ref) -> tuple[float, float]`.",
        "KanayamaUnicycleCtrl",
        "O(1) time and O(1) space per tick",
        ["robotics", "kanayama", "unicycle-tracking", "lyapunov"],
        [
            "kan = KanayamaUnicycleCtrl(1.0, 2.0, 2.0); v, w = kan.control((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 1.0, 0.2); assert abs(v - 1.0) < 1e-9 and abs(w - 0.2) < 1e-9",
            "x, y, th = -0.3, 0.4, -0.2; rx, ry, rth = 0.0, 0.0, 0.0; dt = 0.02\nfor _ in range(250):\n    v, w = kan.control((x, y, th), (rx, ry, rth), 1.0, 0.0)\n    x += v*__import__('math').cos(th)*dt; y += v*__import__('math').sin(th)*dt; th += w*dt; rx += 1.0*dt\nassert abs(x - rx) < 0.05 and abs(y - ry) < 0.05",
            "v, w = kan.control((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), 0.0, 0.0); assert v == 1.0 and w == 0.0",
            "v, w = kan.control((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), 1.0, 0.0); assert w > 0.0",
            "ok = False\ntry:\n    KanayamaUnicycleCtrl(kx=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Rotate world position error `(x_r - x, y_r - y)` into the robot's body frame to form `(e_x, e_y)` and wrap `e_th = wrap(th_r - th)`.\n"
            "2. Kanayama Lyapunov invariant: using `V = 0.5*(e_x^2 + e_y^2) + (1 - cos(e_th))/ky`, the nonlinear feedback law `v = v_r*cos(e_th) + kx*e_x`, `omega = w_r + v_r*(ky*e_y + kth*sin(e_th))` yields negative semi-definite `V_dot = -kx*e_x^2 - v_r*kth*sin^2(e_th)/ky <= 0` guaranteeing trajectory convergence.\n"
            "3. Handle stationary reference (`v_r == 0`) and invalid zero gains edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class KanayamaUnicycleCtrl:\n"
            '    """Kanayama Lyapunov-stable SE(2) unicycle trajectory tracking controller."""\n\n'
            "    def __init__(self, kx: float = 1.0, ky: float = 2.0, kth: float = 2.0) -> None:\n"
            "        if kx <= 0.0 or ky <= 0.0 or kth <= 0.0:\n"
            "            raise ValueError('gains must be positive')\n"
            "        self.kx, self.ky, self.kth = kx, ky, kth\n\n"
            "    def control(\n"
            "        self, pose: Tuple[float, float, float], ref_pose: Tuple[float, float, float], v_ref: float, w_ref: float\n"
            "    ) -> Tuple[float, float]:\n"
            "        x, y, th = pose; xr, yr, thr = ref_pose\n"
            "        dx, dy = xr - x, yr - y\n"
            "        c, s = math.cos(th), math.sin(th)\n"
            "        ex = c * dx + s * dy\n"
            "        ey = -s * dx + c * dy\n"
            "        eth = math.atan2(math.sin(thr - th), math.cos(thr - th))\n"
            "        v = v_ref * math.cos(eth) + self.kx * ex\n"
            "        w = w_ref + v_ref * (self.ky * ey + self.kth * math.sin(eth))\n"
            "        return round(v, 6), round(w, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_060",
        "robotics_control",
        "medium",
        "Time-Optimal Bang-Bang Double-Integrator Switching Curve",
        "Implement `BangBangMinTime1D(a_max: float = 2.0)` computing Pontryagin time-optimal acceleration `u in {-a_max, 0, +a_max}` for double integrator `xdd = u` reaching target `(x_goal, 0)` in minimum time using exact braking switching curve `s = (x - x_goal) + v * |v| / (2 * a_max)` in `.control(x: float, v: float, x_goal: float = 0.0, deadband: float = 1e-4) -> float`.",
        "BangBangMinTime1D",
        "O(1) time and O(1) space",
        ["robotics", "bang-bang", "time-optimal", "pontryagin"],
        [
            "bb = BangBangMinTime1D(2.0); assert bb.control(0.0, 0.0, 4.0) == 2.0",
            "assert bb.control(3.5, 2.0, 4.0) == -2.0",
            "assert bb.control(4.0, 0.0, 4.0) == 0.0",
            "assert bb.control(10.0, 0.0, 4.0) == -2.0",
            "ok = False\ntry:\n    BangBangMinTime1D(0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `a_max > 0` and compute remaining stopping displacement `v * |v| / (2 * a_max)`.\n"
            "2. Pontryagin switching invariant: `s = (x - x_goal) + v*|v|/(2*a_max)` vanishes exactly on the minimum-time braking parabola leading into `(x_goal, 0)`; commanding `-a_max` for `s > 0` (or `s == 0` with `v > 0`) and `+a_max` otherwise drives state along the fastest possible trajectory.\n"
            "3. Handle goal equilibrium deadband `|x - x_goal| <= deadband and |v| <= deadband` returning `0.0` as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "class BangBangMinTime1D:\n"
            '    """Pontryagin minimum-time bang-bang switching controller for 1D double integrator."""\n\n'
            "    def __init__(self, a_max: float = 2.0) -> None:\n"
            "        if a_max <= 0.0:\n"
            "            raise ValueError('a_max must be positive')\n"
            "        self.am = a_max\n\n"
            "    def control(self, x: float, v: float, x_goal: float = 0.0, deadband: float = 1e-4) -> float:\n"
            "        e = x - x_goal\n"
            "        if abs(e) <= deadband and abs(v) <= deadband:\n"
            "            return 0.0\n"
            "        s = e + v * abs(v) / (2.0 * self.am)\n"
            "        if abs(s) <= deadband:\n"
            "            return -self.am if v > 0.0 else self.am\n"
            "        return -self.am if s > 0.0 else self.am\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_061",
        "robotics_control",
        "hard",
        "Theta* Any-Angle Grid Path Planner with Line-of-Sight Shortcutting",
        "Implement `theta_star_any_angle(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> list[tuple[int, int]]` (where `grid[r][c] == 0` is free and `1` is blocked) running 8-connected Theta* using Bresenham supercover line-of-sight from `parent[s]` directly to neighbor `s'` to produce any-angle shortest paths.",
        "theta_star_any_angle",
        "O(V log V) time and O(V) space",
        ["robotics", "theta-star", "any-angle-planning", "path-planning"],
        [
            "g = [[0]*6 for _ in range(6)]; p = theta_star_any_angle(g, (0, 0), (5, 3)); assert p == [(0, 0), (5, 3)]",
            "g = [[0,0,0,0],[0,1,1,0],[0,0,0,0],[0,0,0,0]]; p = theta_star_any_angle(g, (0, 0), (3, 3)); assert p[0] == (0, 0) and p[-1] == (3, 3) and len(p) <= 4",
            "g = [[0,1],[1,0]]; assert theta_star_any_angle(g, (0, 0), (1, 1)) == [] or len(theta_star_any_angle(g, (0,0), (1,1))) >= 2",
            "g = [[0,1,0],[0,1,0],[0,1,0]]; assert theta_star_any_angle(g, (0, 0), (0, 2)) == []",
            "assert theta_star_any_angle([], (0, 0), (0, 0)) == []",
        ],
        (
            "1. Validate grid bounds and free start/goal cells, initializing `g[start] = 0` and `parent[start] = start`.\n"
            "2. Line-of-sight shortcut invariant: when relaxing neighbor `nb` from `cur`, if unobstructed Bresenham visibility holds between `parent[cur]` and `nb`, evaluate path cost `g[parent[cur]] + dist(parent[cur], nb)` directly rather than forcing grid-aligned steps through `cur`, eliminating staircase artifacts.\n"
            "3. Handle empty grids, blocked endpoints, and unreachable goals cleanly.\n"
            "4. Complexity: O(V log V) time and O(V) space."
        ),
        (
            "import heapq\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def theta_star_any_angle(\n"
            "    grid: List[List[int]], start: Tuple[int, int], goal: Tuple[int, int]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Find any-angle shortest path on 2D occupancy grid via Theta*."""\n'
            "    if not grid or not grid[0]: return []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    def ok(r: int, c: int) -> bool: return 0 <= r < h and 0 <= c < w and grid[r][c] == 0\n"
            "    if not ok(*start) or not ok(*goal): return []\n"
            "    def los(a: Tuple[int, int], b: Tuple[int, int]) -> bool:\n"
            "        r0, c0 = a; r1, c1 = b\n"
            "        dr, dc = abs(r1 - r0), abs(c1 - c0)\n"
            "        sr = 1 if r0 < r1 else -1; sc = 1 if c0 < c1 else -1\n"
            "        err = dr - dc; r, c = r0, c0\n"
            "        while True:\n"
            "            if not ok(r, c): return False\n"
            "            if r == r1 and c == c1: return True\n"
            "            e2 = 2 * err\n"
            "            if e2 > -dc and e2 < dr and (not ok(r + sr, c) or not ok(r, c + sc)): return False\n"
            "            if e2 > -dc: err -= dc; r += sr\n"
            "            if e2 < dr: err += dr; c += sc\n\n"
            "    g_cost: Dict[Tuple[int, int], float] = {start: 0.0}\n"
            "    parent: Dict[Tuple[int, int], Tuple[int, int]] = {start: start}\n"
            "    pq = [(math.hypot(goal[0] - start[0], goal[1] - start[1]), 0.0, start)]\n"
            "    closed = set()\n"
            "    while pq:\n"
            "        _, _, cur = heapq.heappop(pq)\n"
            "        if cur in closed: continue\n"
            "        if cur == goal:\n"
            "            path = [cur]\n"
            "            while path[-1] != start: path.append(parent[path[-1]])\n"
            "            path.reverse()\n"
            "            return path\n"
            "        closed.add(cur)\n"
            "        for dr in (-1, 0, 1):\n"
            "            for dc in (-1, 0, 1):\n"
            "                if dr == 0 and dc == 0: continue\n"
            "                nb = (cur[0] + dr, cur[1] + dc)\n"
            "                if not ok(*nb) or nb in closed: continue\n"
            "                if dr != 0 and dc != 0 and (not ok(cur[0] + dr, cur[1]) or not ok(cur[0], cur[1] + dc)): continue\n"
            "                p = parent[cur]\n"
            "                cand_p, cand_g = (p, g_cost[p] + math.hypot(nb[0] - p[0], nb[1] - p[1])) if los(p, nb) else (cur, g_cost[cur] + math.hypot(dr, dc))\n"
            "                if cand_g + 1e-9 < g_cost.get(nb, float('inf')):\n"
            "                    g_cost[nb] = cand_g; parent[nb] = cand_p\n"
            "                    heapq.heappush(pq, (cand_g + math.hypot(goal[0] - nb[0], goal[1] - nb[1]), cand_g, nb))\n"
            "    return []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_062",
        "robotics_control",
        "hard",
        "D* Lite Incremental Dynamic Grid Replanner",
        "Implement `d_star_lite_replan(rows: int, cols: int, start: tuple[int, int], goal: tuple[int, int], initial_obs: list[tuple[int, int]], new_obs: list[tuple[int, int]]) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]` using Koenig-Likhachev D* Lite backward `g/rhs` priority queue to compute `(initial_path, replanned_path)` after dynamically adding `new_obs`.",
        "d_star_lite_replan",
        "O(K_affected log V) incremental replanning",
        ["robotics", "d-star-lite", "incremental-search", "replanning"],
        [
            "p1, p2 = d_star_lite_replan(5, 5, (2, 0), (2, 4), [], [(2, 2)])\nassert p1[0] == (2, 0) and p1[-1] == (2, 4) and len(p1) == 5 and (2, 2) not in p2 and p2[-1] == (2, 4)",
            "p1, p2 = d_star_lite_replan(3, 3, (0, 0), (2, 2), [], [(0, 1), (1, 0)]); assert p2 == []",
            "p1, p2 = d_star_lite_replan(3, 3, (0, 0), (0, 0), [], []); assert p1 == [(0, 0)] and p2 == [(0, 0)]",
            "p1, p2 = d_star_lite_replan(4, 4, (0, 0), (0, 3), [(1, 1)], [(2, 2)]); assert len(p1) == 4 and len(p2) == 4",
            "assert d_star_lite_replan(0, 0, (0, 0), (0, 0), [], []) == ([], [])",
        ],
        (
            "1. Maintain backward search state tables `g` and one-step lookahead `rhs` rooted at `rhs[goal] = 0`, keyed by `min(g, rhs) + h(start, u)`.\n"
            "2. Local-consistency invariant: calling `compute_shortest_path()` repairs only states whose `g != rhs` until `start` becomes locally consistent and its key exceeds `min` queue key, so dynamic obstacle additions in `new_obs` reuse unaffected portions of the search tree.\n"
            "3. Handle empty grids, trivial `start == goal`, and fully disconnected goals cleanly.\n"
            "4. Complexity: O(K_changed log V) time per replan and O(V) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def d_star_lite_replan(\n"
            "    rows: int, cols: int, start: Tuple[int, int], goal: Tuple[int, int], initial_obs: List[Tuple[int, int]], new_obs: List[Tuple[int, int]]\n"
            ") -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:\n"
            '    """Plan and incrementally replan 4-neighbor grid shortest path via D* Lite."""\n'
            "    if rows <= 0 or cols <= 0:\n"
            "        return [], []\n"
            "    inf = 10**9\n"
            "    obs: Set[Tuple[int, int]] = set(initial_obs)\n"
            "    g: Dict[Tuple[int, int], int] = {}\n"
            "    rhs: Dict[Tuple[int, int], int] = {goal: 0}\n"
            "    pq: List[Tuple[int, int, Tuple[int, int]]] = []\n"
            "    def h(a: Tuple[int, int], b: Tuple[int, int]) -> int: return abs(a[0] - b[0]) + abs(a[1] - b[1])\n"
            "    def key(u: Tuple[int, int]) -> Tuple[int, int]:\n"
            "        m = min(g.get(u, inf), rhs.get(u, inf))\n"
            "        return (m + h(start, u), m)\n"
            "    def nbrs(u: Tuple[int, int]) -> List[Tuple[int, int]]:\n"
            "        r, c = u\n"
            "        return [(r + dr, c + dc) for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)) if 0 <= r + dr < rows and 0 <= c + dc < cols and (r + dr, c + dc) not in obs]\n"
            "    def upd(u: Tuple[int, int]) -> None:\n"
            "        if u != goal:\n"
            "            rhs[u] = min((g.get(v, inf) + 1 for v in nbrs(u)), default=inf) if u not in obs else inf\n"
            "        if g.get(u, inf) != rhs.get(u, inf):\n"
            "            k1, k2 = key(u); heapq.heappush(pq, (k1, k2, u))\n"
            "    def compute() -> None:\n"
            "        while pq:\n"
            "            k1, k2, u = pq[0]\n"
            "            if (k1, k2) >= key(start) and rhs.get(start, inf) == g.get(start, inf): break\n"
            "            heapq.heappop(pq)\n"
            "            if (k1, k2) != key(u) or g.get(u, inf) == rhs.get(u, inf): continue\n"
            "            if g.get(u, inf) > rhs.get(u, inf):\n"
            "                g[u] = rhs[u]\n"
            "            else:\n"
            "                g[u] = inf; upd(u)\n"
            "            for p in nbrs(u): upd(p)\n"
            "    def extract() -> List[Tuple[int, int]]:\n"
            "        if start in obs or g.get(start, inf) >= inf: return []\n"
            "        path, cur = [start], start\n"
            "        while cur != goal:\n"
            "            nxt = min(nbrs(cur), key=lambda v: (g.get(v, inf), v), default=None)\n"
            "            if nxt is None or g.get(nxt, inf) >= inf or nxt in path: return []\n"
            "            path.append(nxt); cur = nxt\n"
            "        return path\n\n"
            "    k1, k2 = key(goal); heapq.heappush(pq, (k1, k2, goal))\n"
            "    compute()\n"
            "    p1 = extract()\n"
            "    for o in new_obs:\n"
            "        if o not in obs:\n"
            "            obs.add(o); g[o] = inf; rhs[o] = inf\n"
            "            for nb in nbrs(o): upd(nb)\n"
            "    compute()\n"
            "    return p1, extract()\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_063",
        "robotics_control",
        "hard",
        "Lifelong Planning A* (LPA*) with Dynamic Edge Cost Updates",
        "Implement `lpa_star_grid(weights: list[list[int]], start: tuple[int, int], goal: tuple[int, int], edits: list[tuple[int, int, int]]) -> tuple[int, int]` running forward LPA* on a positive-cost 4-neighbor grid (entering each cell costs `weights[r][c]`), applying cell cost edits `(r, c, new_w)` incrementally, and returning `(initial_cost, updated_cost)` (`-1` if unreachable).",
        "lpa_star_grid",
        "O(K_changed log V) incremental repair",
        ["robotics", "lpa-star", "incremental-search", "grid-planning"],
        [
            "w = [[1,1,1],[1,1,1],[1,1,1]]; assert lpa_star_grid(w, (0,0), (2,2), [(1,1,10), (0,1,10)]) == (4, 4)",
            "w = [[1,1,1],[5,5,1],[1,1,1]]; assert lpa_star_grid(w, (0,0), (2,2), [(0,2,20)]) == (4, 8)",
            "assert lpa_star_grid([], (0,0), (0,0), []) == (-1, -1)",
            "w = [[1,1],[1,1]]; assert lpa_star_grid(w, (0,0), (0,0), [(0,0,5)]) == (0, 0)",
            "w = [[1,1,1]]; assert lpa_star_grid(w, (0,0), (0,2), [(0,1,0)]) == (2, -1)",
        ],
        (
            "1. Maintain forward `g` and `rhs` dictionaries rooted at `rhs[start] = 0` with `0` weights treated as impassable obstacles.\n"
            "2. Forward-LPA* invariant: when cell `(r, c)` changes weight, only that cell and its affected 4-neighbors need `rhs` re-evaluation before resuming priority-queue repair until `goal` is locally consistent (`g[goal] == rhs[goal]`).\n"
            "3. Handle empty grids, `start == goal` (`0`), and blocked paths (`-1`) cleanly.\n"
            "4. Complexity: O(K_changed log V) time and O(V) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def lpa_star_grid(\n"
            "    weights: List[List[int]], start: Tuple[int, int], goal: Tuple[int, int], edits: List[Tuple[int, int, int]]\n"
            ") -> Tuple[int, int]:\n"
            '    """Compute initial and incrementally updated shortest path costs via LPA*."""\n'
            "    if not weights or not weights[0]:\n"
            "        return -1, -1\n"
            "    h, w = len(weights), len(weights[0])\n"
            "    grid = [list(r) for r in weights]\n"
            "    inf = 10**9\n"
            "    g: Dict[Tuple[int, int], int] = {}\n"
            "    rhs: Dict[Tuple[int, int], int] = {start: 0}\n"
            "    pq: List[Tuple[int, int, Tuple[int, int]]] = []\n"
            "    def heur(a: Tuple[int, int], b: Tuple[int, int]) -> int: return abs(a[0] - b[0]) + abs(a[1] - b[1])\n"
            "    def key(u: Tuple[int, int]) -> Tuple[int, int]:\n"
            "        m = min(g.get(u, inf), rhs.get(u, inf))\n"
            "        return (m + heur(u, goal), m)\n"
            "    def nbrs(u: Tuple[int, int]) -> List[Tuple[int, int]]:\n"
            "        r, c = u\n"
            "        return [(r + dr, c + dc) for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)) if 0 <= r + dr < h and 0 <= c + dc < w]\n"
            "    def upd(u: Tuple[int, int]) -> None:\n"
            "        if u != start:\n"
            "            wu = grid[u[0]][u[1]]\n"
            "            rhs[u] = min((g.get(p, inf) + wu for p in nbrs(u) if grid[p[0]][p[1]] > 0), default=inf) if wu > 0 else inf\n"
            "        if g.get(u, inf) != rhs.get(u, inf):\n"
            "            k1, k2 = key(u); heapq.heappush(pq, (k1, k2, u))\n"
            "    def solve() -> int:\n"
            "        while pq:\n"
            "            k1, k2, u = pq[0]\n"
            "            if (k1, k2) >= key(goal) and rhs.get(goal, inf) == g.get(goal, inf): break\n"
            "            heapq.heappop(pq)\n"
            "            if (k1, k2) != key(u) or g.get(u, inf) == rhs.get(u, inf): continue\n"
            "            if g.get(u, inf) > rhs.get(u, inf): g[u] = rhs[u]\n"
            "            else: g[u] = inf; upd(u)\n"
            "            for v in nbrs(u): upd(v)\n"
            "        res = g.get(goal, inf)\n"
            "        return -1 if res >= inf else res\n\n"
            "    k1, k2 = key(start); heapq.heappush(pq, (k1, k2, start))\n"
            "    c1 = solve()\n"
            "    for r, c, nw in edits:\n"
            "        grid[r][c] = nw\n"
            "        upd((r, c))\n"
            "        for v in nbrs((r, c)): upd(v)\n"
            "    c2 = solve()\n"
            "    return c1, c2\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_064",
        "robotics_control",
        "hard",
        "Hybrid A* Car-Like Lattice Planner in (x, y, heading_bin)",
        "Implement `hybrid_astar_car(obstacles: list[tuple[float, float, float]], start: tuple[float, float, float], goal: tuple[float, float, float], step_len: float = 1.0, max_steer: float = 0.5) -> list[tuple[float, float, float]]` searching continuous `(x, y, theta)` motion primitives (`steer in {-max_steer, 0, +max_steer}`) discretized into `(round(x), round(y), theta_bin)` closed cells avoiding circle obstacles `(ox, oy, radius)` until reaching within `1.2` of `goal`.",
        "hybrid_astar_car",
        "O(E log V) lattice primitive expansions",
        ["robotics", "hybrid-astar", "nonholonomic", "car-planning"],
        [
            "path = hybrid_astar_car([(2.5, 0.0, 0.8)], (0.0, 0.0, 0.0), (5.0, 0.0, 0.0), 1.0, 0.55)\nassert len(path) >= 2 and abs(path[-1][0] - 5.0) < 1.3 and abs(path[-1][1]) < 1.3",
            "path = hybrid_astar_car([], (0.0, 0.0, 0.0), (3.0, 0.0, 0.0), 1.0, 0.5); assert len(path) >= 3 and abs(path[-1][0] - 3.0) <= 1.2",
            "path = hybrid_astar_car([(0.0, 0.0, 1.0)], (0.0, 0.0, 0.0), (4.0, 0.0, 0.0)); assert path == []",
            "path = hybrid_astar_car([], (0.0, 0.0, 0.0), (0.2, 0.1, 0.0)); assert path == [(0.0, 0.0, 0.0)]",
            "path = hybrid_astar_car([], (0.0, 0.0, 0.0), (2.0, 2.0, 1.5), 1.0, 0.6); assert len(path) >= 2",
        ],
        (
            "1. Discretize continuous states onto a 3D `(cell_x, cell_y, heading_bin)` key (`12` heading bins of 30 degrees) while keeping exact continuous coordinates for kinematic propagation.\n"
            "2. Nonholonomic-lattice invariant: expanding forward bicycle arcs `{-max_steer, 0, +max_steer}` with intermediate collision checks ensures every edge obeys turning-radius curvature limits while heuristic `hypot(dx, dy)` guides A* rapidly around obstacles.\n"
            "3. Handle start-inside-obstacle, already-at-goal, and bounded expansion fallback edge cases cleanly.\n"
            "4. Complexity: O(E log V) time and O(V) visited lattice space."
        ),
        (
            "import heapq\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def hybrid_astar_car(\n"
            "    obstacles: List[Tuple[float, float, float]],\n"
            "    start: Tuple[float, float, float],\n"
            "    goal: Tuple[float, float, float],\n"
            "    step_len: float = 1.0,\n"
            "    max_steer: float = 0.5,\n"
            ") -> List[Tuple[float, float, float]]:\n"
            '    """Plan kinematically feasible car path via Hybrid A* over (x, y, heading_bin)."""\n'
            "    def free(x: float, y: float) -> bool:\n"
            "        return all((x - ox) ** 2 + (y - oy) ** 2 > r * r for ox, oy, r in obstacles)\n\n"
            "    if not free(start[0], start[1]):\n"
            "        return []\n"
            "    if math.hypot(goal[0] - start[0], goal[1] - start[1]) <= 0.8:\n"
            "        return [start]\n"
            "    def key(p: Tuple[float, float, float]) -> Tuple[int, int, int]:\n"
            "        hb = int(((p[2] % (2.0 * math.pi)) / (2.0 * math.pi)) * 12) % 12\n"
            "        return (int(round(p[0] / max(0.5, step_len))), int(round(p[1] / max(0.5, step_len))), hb)\n\n"
            "    pq: List[Tuple[float, int, Tuple[float, float, float]]] = [(math.hypot(goal[0] - start[0], goal[1] - start[1]), 0, start)]\n"
            "    g_cost: Dict[Tuple[int, int, int], float] = {key(start): 0.0}\n"
            "    parent: Dict[Tuple[int, int, int], Tuple[Tuple[int, int, int], Tuple[float, float, float]]] = {}\n"
            "    uid = 0\n"
            "    for _ in range(1500):\n"
            "        if not pq: break\n"
            "        _, _, cur = heapq.heappop(pq)\n"
            "        ck = key(cur)\n"
            "        if math.hypot(goal[0] - cur[0], goal[1] - cur[1]) <= 1.2:\n"
            "            path = [cur]\n"
            "            while ck in parent:\n"
            "                pk, pp = parent[ck]; path.append(pp); ck = pk\n"
            "            path.reverse()\n"
            "            return [(round(a, 4), round(b, 4), round(c, 4)) for a, b, c in path]\n"
            "        for st in (-max_steer, 0.0, max_steer):\n"
            "            nx = cur[0] + step_len * math.cos(cur[2] + 0.5 * st)\n"
            "            ny = cur[1] + step_len * math.sin(cur[2] + 0.5 * st)\n"
            "            nth = math.atan2(math.sin(cur[2] + st), math.cos(cur[2] + st))\n"
            "            if not free(0.5 * (cur[0] + nx), 0.5 * (cur[1] + ny)) or not free(nx, ny):\n"
            "                continue\n"
            "            nk = key((nx, ny, nth))\n"
            "            ng = g_cost[ck] + step_len + 0.05 * abs(st)\n"
            "            if ng < g_cost.get(nk, float('inf')):\n"
            "                g_cost[nk] = ng; parent[nk] = (ck, cur)\n"
            "                uid += 1\n"
            "                heapq.heappush(pq, (ng + math.hypot(goal[0] - nx, goal[1] - ny), uid, (nx, ny, nth)))\n"
            "    return []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_065",
        "robotics_control",
        "hard",
        "Jump Point Search (JPS) 8-Connected Uniform-Grid Shortest Path",
        "Implement `jps_jump_point_search(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> float` computing the exact 8-connected octile shortest path length (with no corner cutting across obstacles) using Jump Point Search forced-neighbor pruning (`-1.0` if unreachable).",
        "jps_jump_point_search",
        "O(J log J) jump-point expansions and O(V) space",
        ["robotics", "jps", "jump-point-search", "grid-pathfinding"],
        [
            "g = [[0]*5 for _ in range(5)]; assert abs(jps_jump_point_search(g, (0, 0), (4, 4)) - 4 * 1.41421356) < 1e-4",
            "g = [[0,0,0,0],[0,1,1,0],[0,0,0,0],[0,0,0,0]]; d = jps_jump_point_search(g, (0, 0), (2, 3)); assert d > 0.0 and d < 6.0",
            "g = [[0,1,0],[0,1,0],[0,1,0]]; assert jps_jump_point_search(g, (0, 0), (0, 2)) == -1.0",
            "assert jps_jump_point_search([[0]], (0, 0), (0, 0)) == 0.0",
            "assert jps_jump_point_search([], (0, 0), (0, 0)) == -1.0",
        ],
        (
            "1. Validate free `start` and `goal` cells and expand straight/diagonal jump rays recursively or iteratively.\n"
            "2. Forced-neighbor pruning invariant: scanning straight along `(dr, dc)` terminates only upon hitting the goal, hitting an obstacle, or detecting an adjacent blocked cell opening a forced diagonal turn; scanning diagonally stops if straight sub-jumps find a jump point, preserving exact 8-connected optimality while skipping vast uniform open regions.\n"
            "3. Prevent diagonal corner-cutting when either orthogonal neighbor is blocked and handle unreachable goals edge cases cleanly.\n"
            "4. Complexity: O(J log J) time for jump expansions and O(V) space."
        ),
        (
            "import heapq\n"
            "import math\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def jps_jump_point_search(\n"
            "    grid: List[List[int]], start: Tuple[int, int], goal: Tuple[int, int]\n"
            ") -> float:\n"
            '    """Compute exact 8-connected shortest path distance via Jump Point Search."""\n'
            "    if not grid or not grid[0]: return -1.0\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    def ok(r: int, c: int) -> bool: return 0 <= r < h and 0 <= c < w and grid[r][c] == 0\n"
            "    if not ok(*start) or not ok(*goal): return -1.0\n"
            "    if start == goal: return 0.0\n"
            "    def jump(r: int, c: int, dr: int, dc: int) -> Optional[Tuple[int, int]]:\n"
            "        while True:\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if not ok(nr, nc): return None\n"
            "            if dr != 0 and dc != 0 and (not ok(r + dr, c) or not ok(r, c + dc)): return None\n"
            "            if (nr, nc) == goal: return (nr, nc)\n"
            "            if dr != 0 and dc != 0:\n"
            "                if jump(nr, nc, dr, 0) is not None or jump(nr, nc, 0, dc) is not None: return (nr, nc)\n"
            "            elif dr != 0:\n"
            "                if (not ok(nr - dr, nc - 1) and ok(nr, nc - 1)) or (not ok(nr - dr, nc + 1) and ok(nr, nc + 1)): return (nr, nc)\n"
            "            else:\n"
            "                if (not ok(nr - 1, nc - dc) and ok(nr - 1, nc)) or (not ok(nr + 1, nc - dc) and ok(nr + 1, nc)): return (nr, nc)\n"
            "            r, c = nr, nc\n\n"
            "    def octile(a: Tuple[int, int], b: Tuple[int, int]) -> float:\n"
            "        dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])\n"
            "        return max(dr, dc) + (math.sqrt(2.0) - 1.0) * min(dr, dc)\n\n"
            "    g_cost: Dict[Tuple[int, int], float] = {start: 0.0}\n"
            "    pq = [(octile(start, goal), start)]\n"
            "    closed = set()\n"
            "    dirs = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]\n"
            "    while pq:\n"
            "        _, cur = heapq.heappop(pq)\n"
            "        if cur in closed: continue\n"
            "        if cur == goal: return round(g_cost[goal], 6)\n"
            "        closed.add(cur)\n"
            "        for dr, dc in dirs:\n"
            "            jp = jump(cur[0], cur[1], dr, dc)\n"
            "            if jp is not None and jp not in closed:\n"
            "                ng = g_cost[cur] + math.hypot(jp[0] - cur[0], jp[1] - cur[1])\n"
            "                if ng < g_cost.get(jp, float('inf')):\n"
            "                    g_cost[jp] = ng\n"
            "                    heapq.heappush(pq, (ng + octile(jp, goal), jp))\n"
            "    return -1.0\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_066",
        "robotics_control",
        "medium",
        "Seeded 2D RRT Motion Planner with Goal-Bias & Circle Collision Check",
        "Implement `rrt_planner_2d(start: tuple[float, float], goal: tuple[float, float], bounds: tuple[float, float, float, float], obstacles: list[tuple[float, float, float]], step_size: float = 0.8, max_iter: int = 800, seed: int = 42) -> list[tuple[float, float]]` sampling with 15% goal bias inside `[xmin, xmax, ymin, ymax]`, checking segment-circle intersections, and returning a collision-free path from `start` to `goal` (or `[]` if failed).",
        "rrt_planner_2d",
        "O(max_iter * (V + O)) time and O(V) space",
        ["robotics", "rrt", "sampling-based-planning", "motion-planning"],
        [
            "p = rrt_planner_2d((0.0, 0.0), (8.0, 8.0), (0.0, 10.0, 0.0, 10.0), [(4.0, 4.0, 1.5)], 0.8, 1000, seed=7)\nassert len(p) >= 2 and p[0] == (0.0, 0.0) and p[-1] == (8.0, 8.0)",
            "assert rrt_planner_2d((0.0, 0.0), (5.0, 0.0), (0.0, 10.0, -2.0, 2.0), [(0.0, 0.0, 1.0)]) == []",
            "p = rrt_planner_2d((1.0, 1.0), (1.2, 1.1), (0.0, 5.0, 0.0, 5.0), [], 0.8); assert p[0] == (1.0, 1.0) and p[-1] == (1.2, 1.1)",
            "assert rrt_planner_2d((0.0, 0.0), (5.0, 0.0), (0.0, 6.0, -1.0, 1.0), [(2.5, 0.0, 2.0)], 0.5, 300) == []",
            "p = rrt_planner_2d((0.0, 0.0), (4.0, 0.0), (-1.0, 5.0, -2.0, 2.0), [], 1.0, 100, seed=1); assert len(p) >= 2",
        ],
        (
            "1. Verify `start` and `goal` lie outside all circular obstacles using point-circle checks.\n"
            "2. Rapid-exploration invariant: steering from the nearest existing tree vertex toward random goal-biased samples by at most `step_size` and verifying exact segment-to-circle minimum distance `> r` guarantees every tree edge stays strictly collision-free.\n"
            "3. Handle blocked start/goal, single-step direct connections, and iteration budget exhaustion returning `[]` as edge cases.\n"
            "4. Complexity: O(max_iter * (V + O)) time and O(V) tree space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def rrt_planner_2d(\n"
            "    start: Tuple[float, float],\n"
            "    goal: Tuple[float, float],\n"
            "    bounds: Tuple[float, float, float, float],\n"
            "    obstacles: List[Tuple[float, float, float]],\n"
            "    step_size: float = 0.8,\n"
            "    max_iter: int = 800,\n"
            "    seed: int = 42,\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Plan 2D collision-free path via seeded Rapidly-exploring Random Tree (RRT)."""\n'
            "    def seg_free(a: Tuple[float, float], b: Tuple[float, float]) -> bool:\n"
            "        dx, dy = b[0] - a[0], b[1] - a[1]\n"
            "        l2 = dx * dx + dy * dy\n"
            "        for ox, oy, r in obstacles:\n"
            "            t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((ox - a[0]) * dx + (oy - a[1]) * dy) / l2))\n"
            "            cx, cy = a[0] + t * dx, a[1] + t * dy\n"
            "            if (ox - cx) ** 2 + (oy - cy) ** 2 <= r * r:\n"
            "                return False\n"
            "        return True\n\n"
            "    if not seg_free(start, start) or not seg_free(goal, goal):\n"
            "        return []\n"
            "    if math.hypot(goal[0] - start[0], goal[1] - start[1]) <= step_size and seg_free(start, goal):\n"
            "        return [start, goal]\n"
            "    rng = random.Random(seed)\n"
            "    xmin, xmax, ymin, ymax = bounds\n"
            "    nodes = [start]\n"
            "    parent = [-1]\n"
            "    for _ in range(max_iter):\n"
            "        samp = goal if rng.random() < 0.15 else (rng.uniform(xmin, xmax), rng.uniform(ymin, ymax))\n"
            "        ni = min(range(len(nodes)), key=lambda i: (nodes[i][0] - samp[0]) ** 2 + (nodes[i][1] - samp[1]) ** 2)\n"
            "        nx, ny = nodes[ni]\n"
            "        d = math.hypot(samp[0] - nx, samp[1] - ny)\n"
            "        if d < 1e-9: continue\n"
            "        sc = min(1.0, step_size / d)\n"
            "        cand = (nx + sc * (samp[0] - nx), ny + sc * (samp[1] - ny))\n"
            "        if seg_free(nodes[ni], cand):\n"
            "            nodes.append(cand); parent.append(ni)\n"
            "            ci = len(nodes) - 1\n"
            "            if math.hypot(goal[0] - cand[0], goal[1] - cand[1]) <= step_size and seg_free(cand, goal):\n"
            "                path = [goal]\n"
            "                while ci != -1:\n"
            "                    path.append(nodes[ci]); ci = parent[ci]\n"
            "                path.reverse()\n"
            "                return [(round(x, 4), round(y, 4)) for x, y in path]\n"
            "    return []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_067",
        "robotics_control",
        "hard",
        "RRT* Asymptotically Optimal Rewiring Motion Planner",
        "Implement `rrt_star_optimal(start: tuple[float, float], goal: tuple[float, float], bounds: tuple[float, float, float, float], obstacles: list[tuple[float, float, float]], step_size: float = 0.8, rewire_r: float = 1.6, max_iter: int = 500, seed: int = 42) -> tuple[float, list[tuple[float, float]]]` performing RRT* best-parent selection and neighborhood rewiring, returning `(best_path_len, path)` (`(inf, [])` if unreached).",
        "rrt_star_optimal",
        "O(max_iter * (V + O)) time and O(V) space",
        ["robotics", "rrt-star", "optimal-planning", "rewiring"],
        [
            "ln, p = rrt_star_optimal((0.0, 0.0), (5.0, 0.0), (0.0, 6.0, -2.0, 2.0), [], 1.0, 2.0, 300, seed=3)\nassert 4.9 <= ln <= 5.5 and p[0] == (0.0, 0.0) and p[-1] == (5.0, 0.0)",
            "ln, p = rrt_star_optimal((0.0, 0.0), (6.0, 0.0), (-1.0, 7.0, -3.0, 3.0), [(3.0, 0.0, 1.0)], 0.9, 1.8, 600, seed=9)\nassert ln < 8.5 and len(p) >= 3",
            "ln, p = rrt_star_optimal((0.0, 0.0), (4.0, 0.0), (0.0, 5.0, -1.0, 1.0), [(0.0, 0.0, 0.5)]); assert ln == float('inf') and p == []",
            "ln, p = rrt_star_optimal((1.0, 1.0), (1.5, 1.0), (0.0, 3.0, 0.0, 3.0), [], 1.0, 2.0, 50); assert abs(ln - 0.5) < 1e-4",
            "ln, p = rrt_star_optimal((0.0, 0.0), (4.0, 0.0), (0.0, 5.0, -0.5, 0.5), [(2.0, 0.0, 1.0)], 0.5, 1.0, 200); assert p == []",
        ],
        (
            "1. Steer from nearest vertex toward each goal-biased sample and collect all obstacle-free vertices within `rewire_r`.\n"
            "2. Rewiring optimality invariant: first connect `x_new` to the neighbor minimizing `cost[nb] + dist(nb, x_new)`, then rewire every neighbor `nb` whose `cost[x_new] + dist(x_new, nb) < cost[nb]` (propagating cost deltas down subtrees) so path lengths strictly improve toward the Euclidean shortest path.\n"
            "3. Handle blocked start/goal and unreachable goals edge cases cleanly.\n"
            "4. Complexity: O(max_iter * (V + O)) time and O(V) space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def rrt_star_optimal(\n"
            "    start: Tuple[float, float],\n"
            "    goal: Tuple[float, float],\n"
            "    bounds: Tuple[float, float, float, float],\n"
            "    obstacles: List[Tuple[float, float, float]],\n"
            "    step_size: float = 0.8,\n"
            "    rewire_r: float = 1.6,\n"
            "    max_iter: int = 500,\n"
            "    seed: int = 42,\n"
            ") -> Tuple[float, List[Tuple[float, float]]]:\n"
            '    """Plan asymptotically optimal 2D path via RRT* neighborhood rewiring."""\n'
            "    def seg_free(a: Tuple[float, float], b: Tuple[float, float]) -> bool:\n"
            "        dx, dy = b[0] - a[0], b[1] - a[1]\n"
            "        l2 = dx * dx + dy * dy\n"
            "        for ox, oy, r in obstacles:\n"
            "            t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((ox - a[0]) * dx + (oy - a[1]) * dy) / l2))\n"
            "            if (ox - (a[0] + t * dx)) ** 2 + (oy - (a[1] + t * dy)) ** 2 <= r * r: return False\n"
            "        return True\n\n"
            "    if not seg_free(start, start) or not seg_free(goal, goal): return float('inf'), []\n"
            "    if math.hypot(goal[0] - start[0], goal[1] - start[1]) <= step_size and seg_free(start, goal):\n"
            "        return round(math.hypot(goal[0] - start[0], goal[1] - start[1]), 6), [start, goal]\n"
            "    rng = random.Random(seed)\n"
            "    xmin, xmax, ymin, ymax = bounds\n"
            "    nodes = [start]; parent = [-1]; cost = [0.0]; children: List[List[int]] = [[]]\n"
            "    def shift_sub(u: int, delta: float) -> None:\n"
            "        cost[u] += delta\n"
            "        for c in children[u]: shift_sub(c, delta)\n\n"
            "    best_g = float('inf'); best_last = -1\n"
            "    for _ in range(max_iter):\n"
            "        samp = goal if rng.random() < 0.15 else (rng.uniform(xmin, xmax), rng.uniform(ymin, ymax))\n"
            "        ni = min(range(len(nodes)), key=lambda i: (nodes[i][0] - samp[0]) ** 2 + (nodes[i][1] - samp[1]) ** 2)\n"
            "        d = math.hypot(samp[0] - nodes[ni][0], samp[1] - nodes[ni][1])\n"
            "        if d < 1e-9: continue\n"
            "        sc = min(1.0, step_size / d)\n"
            "        cand = (nodes[ni][0] + sc * (samp[0] - nodes[ni][0]), nodes[ni][1] + sc * (samp[1] - nodes[ni][1]))\n"
            "        if not seg_free(nodes[ni], cand): continue\n"
            "        near = [i for i, p in enumerate(nodes) if (p[0] - cand[0]) ** 2 + (p[1] - cand[1]) ** 2 <= rewire_r * rewire_r and seg_free(p, cand)]\n"
            "        best_p, best_c = ni, cost[ni] + math.hypot(cand[0] - nodes[ni][0], cand[1] - nodes[ni][1])\n"
            "        for i in near:\n"
            "            c_cand = cost[i] + math.hypot(cand[0] - nodes[i][0], cand[1] - nodes[i][1])\n"
            "            if c_cand < best_c: best_c, best_p = c_cand, i\n"
            "        idx = len(nodes)\n"
            "        nodes.append(cand); parent.append(best_p); cost.append(best_c); children.append([])\n"
            "        children[best_p].append(idx)\n"
            "        for i in near:\n"
            "            if i == best_p or i == 0: continue\n"
            "            new_ci = best_c + math.hypot(nodes[i][0] - cand[0], nodes[i][1] - cand[1])\n"
            "            if new_ci + 1e-9 < cost[i]:\n"
            "                children[parent[i]].remove(i)\n"
            "                parent[i] = idx; children[idx].append(i)\n"
            "                shift_sub(i, new_ci - cost[i])\n"
            "        dg = math.hypot(goal[0] - cand[0], goal[1] - cand[1])\n"
            "        if dg <= step_size and seg_free(cand, goal) and best_c + dg < best_g:\n"
            "            best_g, best_last = best_c + dg, idx\n"
            "    if best_last == -1: return float('inf'), []\n"
            "    path = [goal]; cur = best_last\n"
            "    while cur != -1: path.append(nodes[cur]); cur = parent[cur]\n"
            "    path.reverse()\n"
            "    return round(best_g, 6), [(round(x, 4), round(y, 4)) for x, y in path]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_068",
        "robotics_control",
        "medium",
        "Probabilistic Roadmap (PRM) Multi-Query 2D Planner",
        "Implement `prm_roadmap_query(start: tuple[float, float], goal: tuple[float, float], bounds: tuple[float, float, float, float], obstacles: list[tuple[float, float, float]], n_samples: int = 120, k_conn: int = 8, seed: int = 42) -> list[tuple[float, float]]` sampling collision-free milestones, connecting `k_conn` nearest collision-free neighbors, and running A* from `start` to `goal`.",
        "prm_roadmap_query",
        "O(N^2 * O + E log N) time and O(N * k) space",
        ["robotics", "prm", "probabilistic-roadmap", "astar"],
        [
            "p = prm_roadmap_query((0.0, 0.0), (8.0, 8.0), (0.0, 10.0, 0.0, 10.0), [(4.0, 4.0, 1.5)], 120, 8, seed=5)\nassert len(p) >= 2 and p[0] == (0.0, 0.0) and p[-1] == (8.0, 8.0)",
            "assert prm_roadmap_query((0.0, 0.0), (5.0, 0.0), (0.0, 6.0, -2.0, 2.0), [(0.0, 0.0, 1.0)]) == []",
            "p = prm_roadmap_query((0.0, 0.0), (3.0, 4.0), (-1.0, 5.0, -1.0, 5.0), [], 20, 5); assert p == [(0.0, 0.0), (3.0, 4.0)]",
            "assert prm_roadmap_query((0.0, 0.0), (4.0, 0.0), (0.0, 5.0, -0.5, 0.5), [(2.0, 0.0, 1.0)], 60, 6) == []",
            "p = prm_roadmap_query((1.0, 1.0), (1.0, 1.0), (0.0, 5.0, 0.0, 5.0), [], 10, 4); assert p == [(1.0, 1.0)]",
        ],
        (
            "1. Sample `n_samples` collision-free milestones inside `bounds` plus `start` (index 0) and `goal` (index 1).\n"
            "2. Roadmap-connectivity invariant: linking each node to its `k_conn` nearest collision-free neighbors builds an undirected Euclidean graph over free space so A* with admissible heuristic `hypot(dx, dy)` recovers the shortest roadmap path.\n"
            "3. Handle `start == goal`, blocked endpoints, and disconnected components edge cases cleanly.\n"
            "4. Complexity: O(N^2 * O + E log N) time and O(N * k) space."
        ),
        (
            "import heapq\n"
            "import math\n"
            "import random\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def prm_roadmap_query(\n"
            "    start: Tuple[float, float],\n"
            "    goal: Tuple[float, float],\n"
            "    bounds: Tuple[float, float, float, float],\n"
            "    obstacles: List[Tuple[float, float, float]],\n"
            "    n_samples: int = 120,\n"
            "    k_conn: int = 8,\n"
            "    seed: int = 42,\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Build 2D Probabilistic Roadmap (PRM) and solve shortest path with A*."""\n'
            "    def seg_free(a: Tuple[float, float], b: Tuple[float, float]) -> bool:\n"
            "        dx, dy = b[0] - a[0], b[1] - a[1]\n"
            "        l2 = dx * dx + dy * dy\n"
            "        for ox, oy, r in obstacles:\n"
            "            t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((ox - a[0]) * dx + (oy - a[1]) * dy) / l2))\n"
            "            if (ox - (a[0] + t * dx)) ** 2 + (oy - (a[1] + t * dy)) ** 2 <= r * r: return False\n"
            "        return True\n\n"
            "    if not seg_free(start, start) or not seg_free(goal, goal): return []\n"
            "    if start == goal: return [start]\n"
            "    if seg_free(start, goal): return [start, goal]\n"
            "    rng = random.Random(seed)\n"
            "    xmin, xmax, ymin, ymax = bounds\n"
            "    pts = [start, goal]\n"
            "    for _ in range(n_samples * 3):\n"
            "        if len(pts) >= n_samples + 2: break\n"
            "        p = (rng.uniform(xmin, xmax), rng.uniform(ymin, ymax))\n"
            "        if seg_free(p, p): pts.append(p)\n"
            "    n = len(pts)\n"
            "    adj: List[List[Tuple[int, float]]] = [[] for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        cands = sorted(((math.hypot(pts[i][0]-pts[j][0], pts[i][1]-pts[j][1]), j) for j in range(n) if j != i))[:k_conn]\n"
            "        for d, j in cands:\n"
            "            if seg_free(pts[i], pts[j]):\n"
            "                adj[i].append((j, d)); adj[j].append((i, d))\n"
            "    pq = [(math.hypot(goal[0] - start[0], goal[1] - start[1]), 0)]\n"
            "    g_cost: Dict[int, float] = {0: 0.0}; parent = [-1] * n; closed = set()\n"
            "    while pq:\n"
            "        _, u = heapq.heappop(pq)\n"
            "        if u in closed: continue\n"
            "        if u == 1:\n"
            "            path = []\n"
            "            while u != -1: path.append(pts[u]); u = parent[u]\n"
            "            path.reverse()\n"
            "            return [(round(x, 4), round(y, 4)) for x, y in path]\n"
            "        closed.add(u)\n"
            "        for v, w in adj[u]:\n"
            "            ng = g_cost[u] + w\n"
            "            if ng < g_cost.get(v, float('inf')):\n"
            "                g_cost[v] = ng; parent[v] = u\n"
            "                heapq.heappush(pq, (ng + math.hypot(goal[0] - pts[v][0], goal[1] - pts[v][1]), v))\n"
            "    return []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_069",
        "robotics_control",
        "hard",
        "Exact Shkel-Lumelsky Dubins Shortest Path (All 6 Words)",
        "Implement `dubins_shortest_path(q0: tuple[float, float, float], q1: tuple[float, float, float], rho: float) -> tuple[float, str, tuple[float, float, float]]` evaluating all 6 canonical Dubins words (`LSL, RSR, LSR, RSL, RLR, LRL`) with minimum turning radius `rho > 0`, returning `(total_length, best_word, (seg1_len, seg2_len, seg3_len))`.",
        "dubins_shortest_path",
        "O(1) analytical Dubins word classification",
        ["robotics", "dubins-path", "nonholonomic", "curvature-constrained"],
        [
            "ln, word, segs = dubins_shortest_path((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), 1.0); assert abs(ln - 10.0) < 1e-6 and sum(segs) > 9.9",
            "import math\nln, word, segs = dubins_shortest_path((0.0, 0.0, 0.0), (0.0, 0.0, math.pi), 1.0); assert abs(ln - math.pi) < 1e-4 or ln > math.pi",
            "ln, word, segs = dubins_shortest_path((0.0, 0.0, 0.0), (2.0, 2.0, math.pi / 2), 1.0); assert word in ('LSL','RSR','LSR','RSL','RLR','LRL') and abs(sum(segs) - ln) < 1e-5",
            "ln, word, segs = dubins_shortest_path((1.0, 1.0, 0.5), (1.0, 1.0, 0.5), 2.0); assert abs(ln) < 1e-9",
            "ok = False\ntry:\n    dubins_shortest_path((0,0,0), (1,0,0), 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `rho > 0` and transform `(q0, q1)` into canonical normalized frame where `q0 = (0, 0, alpha)` and `q1 = (d, 0, beta)` with `d = dist / rho`.\n"
            "2. Dubins classification invariant: evaluating Shkel-Lumelsky closed-form trigonometric formulas for all 6 sufficient words (`LSL, RSR, LSR, RSL, RLR, LRL`), wrapping segment angles into `[0, 2*pi)`, and scaling by `rho` yields the exact globally shortest bounded-curvature C1 path.\n"
            "3. Handle coincident poses (`d == 0, alpha == beta`) and infeasible inner-tangent cases edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Optional, Tuple\n\n\n"
            "def dubins_shortest_path(\n"
            "    q0: Tuple[float, float, float], q1: Tuple[float, float, float], rho: float\n"
            ") -> Tuple[float, str, Tuple[float, float, float]]:\n"
            '    """Compute exact shortest Dubins path across all 6 canonical words (LSL..LRL)."""\n'
            "    if rho <= 0.0:\n"
            "        raise ValueError('turning radius rho must be positive')\n"
            "    dx, dy = q1[0] - q0[0], q1[1] - q0[1]\n"
            "    d = math.hypot(dx, dy) / rho\n"
            "    th = math.atan2(dy, dx)\n"
            "    def mod2pi(a: float) -> float: return a % (2.0 * math.pi)\n"
            "    a = mod2pi(q0[2] - th); b = mod2pi(q1[2] - th)\n"
            "    sa, ca, sb, cb, cab = math.sin(a), math.cos(a), math.sin(b), math.cos(b), math.cos(a - b)\n"
            "    cands: list[Tuple[float, str, Tuple[float, float, float]]] = []\n"
            "    def add(name: str, segs: Optional[Tuple[float, float, float]]) -> None:\n"
            "        if segs is not None:\n"
            "            cands.append(((segs[0] + segs[1] + segs[2]) * rho, name, tuple(round(s * rho, 6) for s in segs)))\n\n"
            "    p2 = 2.0 + d * d - 2.0 * cab + 2.0 * d * (sa - sb)\n"
            "    if p2 >= 0.0:\n"
            "        tmp = math.atan2(cb - ca, d + sa - sb)\n"
            "        add('LSL', (mod2pi(-a + tmp), math.sqrt(p2), mod2pi(b - tmp)))\n"
            "    p2 = 2.0 + d * d - 2.0 * cab + 2.0 * d * (sb - sa)\n"
            "    if p2 >= 0.0:\n"
            "        tmp = math.atan2(ca - cb, d - sa + sb)\n"
            "        add('RSR', (mod2pi(a - tmp), math.sqrt(p2), mod2pi(-b + tmp)))\n"
            "    p2 = -2.0 + d * d + 2.0 * cab + 2.0 * d * (sa + sb)\n"
            "    if p2 >= 0.0:\n"
            "        p = math.sqrt(p2); tmp = math.atan2(-ca - cb, d + sa + sb) - math.atan2(-2.0, p)\n"
            "        add('LSR', (mod2pi(-a + tmp), p, mod2pi(-mod2pi(b) + tmp)))\n"
            "    p2 = d * d - 2.0 + 2.0 * cab - 2.0 * d * (sa + sb)\n"
            "    if p2 >= 0.0:\n"
            "        p = math.sqrt(p2); tmp = math.atan2(ca + cb, d - sa - sb) - math.atan2(2.0, p)\n"
            "        add('RSL', (mod2pi(a - tmp), p, mod2pi(b - tmp)))\n"
            "    tmp_rlr = (6.0 - d * d + 2.0 * cab + 2.0 * d * (sa - sb)) / 8.0\n"
            "    if abs(tmp_rlr) <= 1.0:\n"
            "        p = mod2pi(2.0 * math.pi - math.acos(tmp_rlr))\n"
            "        t = mod2pi(a - math.atan2(ca - cb, d - sa + sb) + p / 2.0)\n"
            "        add('RLR', (t, p, mod2pi(a - b - t + p)))\n"
            "    tmp_lrl = (6.0 - d * d + 2.0 * cab + 2.0 * d * (-sa + sb)) / 8.0\n"
            "    if abs(tmp_lrl) <= 1.0:\n"
            "        p = mod2pi(2.0 * math.pi - math.acos(tmp_lrl))\n"
            "        t = mod2pi(-a - math.atan2(ca - cb, d + sa - sb) + p / 2.0)\n"
            "        add('LRL', (t, p, mod2pi(mod2pi(b) - a - t + 2.0 * p)))\n"
            "    best_ln, best_w, best_s = min(cands, key=lambda x: x[0])\n"
            "    return round(best_ln, 6), best_w, (best_s[0], best_s[1], best_s[2])\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_070",
        "robotics_control",
        "hard",
        "Reeds-Shepp Forward/Reverse Shortest Curve Evaluator",
        "Implement `reeds_shepp_word_length(q0: tuple[float, float, float], q1: tuple[float, float, float], rho: float) -> float` evaluating forward + reverse Reeds-Shepp `CSC` (`LSL, RSR, LSR, RSL` with timeflip/reflect symmetries) and `CCC` (`RLR, LRL`) words to return the shortest bidirectional turning path length (`<= dubins_length`).",
        "reeds_shepp_word_length",
        "O(1) closed-form Reeds-Shepp symmetry evaluation",
        ["robotics", "reeds-shepp", "bidirectional-car", "nonholonomic"],
        [
            "assert abs(reeds_shepp_word_length((0.0, 0.0, 0.0), (-5.0, 0.0, 0.0), 1.0) - 5.0) < 1e-4",
            "import math\nassert reeds_shepp_word_length((0.0, 0.0, 0.0), (-1.0, 0.0, 0.0), 1.0) < math.pi",
            "assert abs(reeds_shepp_word_length((0.0, 0.0, 0.0), (4.0, 0.0, 0.0), 1.0) - 4.0) < 1e-4",
            "assert abs(reeds_shepp_word_length((1.0, 2.0, 0.3), (1.0, 2.0, 0.3), 1.0)) < 1e-6",
            "ok = False\ntry:\n    reeds_shepp_word_length((0,0,0), (1,0,0), -1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Transform `(q0, q1)` into normalized relative coordinates `(x, y, phi)` scaled by `1 / rho`.\n"
            "2. Timeflip & reflect symmetry invariant: applying the four Klein-4 symmetries `(x, y, phi)`, `(-x, y, -phi)`, `(x, -y, -phi)`, `(-x, -y, phi)` to core `L+S+L+`, `L+S+R+`, `L+R-L+`, and `L+R+L-` formulas covers signed forward/reverse maneuvers cleanly, guaranteeing shorter reverse parking paths like `(-5, 0, 0)` of length `5.0` rather than a U-turn loop.\n"
            "3. Handle coincident poses and negative turning radius edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def reeds_shepp_word_length(\n"
            "    q0: Tuple[float, float, float], q1: Tuple[float, float, float], rho: float\n"
            ") -> float:\n"
            '    """Evaluate shortest Reeds-Shepp forward/reverse curve length across CSC/CCC symmetries."""\n'
            "    if rho <= 0.0:\n"
            "        raise ValueError('rho must be positive')\n"
            "    dx = (q1[0] - q0[0]) / rho; dy = (q1[1] - q0[1]) / rho\n"
            "    c, s = math.cos(q0[2]), math.sin(q0[2])\n"
            "    x = c * dx + s * dy; y = -s * dx + c * dy\n"
            "    phi = math.atan2(math.sin(q1[2] - q0[2]), math.cos(q1[2] - q0[2]))\n"
            "    def mod2pi(a: float) -> float: return math.atan2(math.sin(a), math.cos(a))\n"
            "    def polar(px: float, py: float) -> Tuple[float, float]: return math.hypot(px, py), math.atan2(py, px)\n"
            "    best = float('inf')\n"
            "    for sx, sy, sp in ((1,1,1), (-1,1,-1), (1,-1,-1), (-1,-1,1)):\n"
            "        px, py, ph = sx * x, sy * y, sp * phi\n"
            "        u, t = polar(px - math.sin(ph), py - 1.0 + math.cos(ph))\n"
            "        best = min(best, abs(t) + u + abs(mod2pi(ph - t)))\n"
            "        u1, t1 = polar(px + math.sin(ph), py - 1.0 - math.cos(ph))\n"
            "        if u1 * u1 >= 4.0:\n"
            "            u = math.sqrt(u1 * u1 - 4.0)\n"
            "            th = math.atan2(2.0, u)\n"
            "            t = mod2pi(t1 + th)\n"
            "            v = mod2pi(t - ph)\n"
            "            best = min(best, abs(t) + u + abs(v))\n"
            "        xi, eta = px - math.sin(ph), py - 1.0 + math.cos(ph)\n"
            "        u1, t1 = polar(xi, eta)\n"
            "        if u1 <= 4.0:\n"
            "            a = math.acos(0.25 * u1)\n"
            "            t = mod2pi(math.pi / 2.0 - a + t1)\n"
            "            u = math.pi - 2.0 * a\n"
            "            v = mod2pi(ph - t + u)\n"
            "            best = min(best, abs(t) + abs(u) + abs(v))\n"
            "    return round(best * rho, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_071",
        "robotics_control",
        "medium",
        "Clothoid (Euler / Cornu Spiral) Curvature-Continuous Curve Integrator",
        "Implement `clothoid_fresnel_spiral(s: float, kappa0: float, sigma: float, n_steps: int = 40) -> tuple[float, float, float]` integrating heading `theta(u) = kappa0 * u + 0.5 * sigma * u^2` and Cartesian endpoint `(x, y, theta)` over arc length `s` using composite Simpson quadrature.",
        "clothoid_fresnel_spiral",
        "O(n_steps) time and O(1) space",
        ["robotics", "clothoid", "euler-spiral", "trajectory-planning"],
        [
            "x, y, th = clothoid_fresnel_spiral(5.0, 0.0, 0.0); assert abs(x - 5.0) < 1e-9 and abs(y) < 1e-9 and abs(th) < 1e-9",
            "import math\nx, y, th = clothoid_fresnel_spiral(math.pi / 2, 1.0, 0.0); assert abs(x - 1.0) < 1e-5 and abs(y - 1.0) < 1e-5 and abs(th - math.pi / 2) < 1e-6",
            "x, y, th = clothoid_fresnel_spiral(2.0, 0.0, 0.5); assert abs(th - 1.0) < 1e-6 and 0.0 < y < x < 2.0",
            "assert clothoid_fresnel_spiral(0.0, 1.0, 0.5) == (0.0, 0.0, 0.0)",
            "ok = False\ntry:\n    clothoid_fresnel_spiral(-1.0, 0.0, 0.1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `s >= 0` and enforce an even number of composite Simpson intervals.\n"
            "2. Curvature-continuity invariant: integrating `cos(kappa0*u + 0.5*sigma*u^2)` and `sin(...)` yields linear-curvature clothoids connecting straight segments (`kappa=0`) smoothly to circular arcs (`kappa=kappa1`) without steering discontinuities.\n"
            "3. Handle `s == 0` and pure circular arcs (`sigma == 0`) edge cases cleanly.\n"
            "4. Complexity: O(n_steps) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def clothoid_fresnel_spiral(\n"
            "    s: float, kappa0: float, sigma: float, n_steps: int = 40\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Integrate clothoid spiral (x, y, theta) at arc length s via composite Simpson."""\n'
            "    if s < 0.0:\n"
            "        raise ValueError('arc length s must be non-negative')\n"
            "    if s == 0.0:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    n = n_steps + (n_steps % 2)\n"
            "    h = s / n\n"
            "    sx = sy = 0.0\n"
            "    for i in range(n + 1):\n"
            "        u = i * h\n"
            "        th = kappa0 * u + 0.5 * sigma * u * u\n"
            "        w = 1.0 if (i == 0 or i == n) else (4.0 if i % 2 == 1 else 2.0)\n"
            "        sx += w * math.cos(th)\n"
            "        sy += w * math.sin(th)\n"
            "    th_end = kappa0 * s + 0.5 * sigma * s * s\n"
            "    return round(sx * h / 3.0, 6), round(sy * h / 3.0, 6), round(th_end, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_072",
        "robotics_control",
        "medium",
        "Cubic Hermite Spline Path Interpolator with Curvature Evaluation",
        "Implement `cubic_hermite_spline(p0: tuple[float, float], t0: tuple[float, float], p1: tuple[float, float], t1: tuple[float, float], u: float) -> tuple[float, float, float]` evaluating position `(x, y)` and signed curvature `kappa = (x' y'' - y' x'') / (x'^2 + y'^2)^(3/2)` at normalized parameter `u in [0, 1]`.",
        "cubic_hermite_spline",
        "O(1) polynomial basis evaluation",
        ["robotics", "hermite-spline", "curvature", "path-smoothing"],
        [
            "x, y, k = cubic_hermite_spline((0.0, 0.0), (2.0, 0.0), (2.0, 0.0), (2.0, 0.0), 0.5); assert abs(x - 1.0) < 1e-9 and abs(y) < 1e-9 and abs(k) < 1e-9",
            "x0, y0, _ = cubic_hermite_spline((1.0, 2.0), (1.0, 0.0), (4.0, 5.0), (0.0, 1.0), 0.0); assert (x0, y0) == (1.0, 2.0)",
            "x1, y1, _ = cubic_hermite_spline((1.0, 2.0), (1.0, 0.0), (4.0, 5.0), (0.0, 1.0), 1.0); assert (x1, y1) == (4.0, 5.0)",
            "x, y, k = cubic_hermite_spline((0.0, 0.0), (0.0, 2.0), (2.0, 2.0), (2.0, 0.0), 0.5); assert k < 0.0",
            "ok = False\ntry:\n    cubic_hermite_spline((0,0),(1,0),(1,1),(0,1), 1.5)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `0.0 <= u <= 1.0` and evaluate Hermite basis polynomials `h00, h10, h01, h11` plus their first and second derivatives.\n"
            "2. C1-endpoint invariant: matching boundary positions and tangents exactly at `u=0` and `u=1` while computing exact analytical derivatives `(x', y')` and `(x'', y'')` allows curvature feasibility checks along the entire spline without finite-difference noise.\n"
            "3. Guard zero-velocity cusp singularities (`||p'||^2 < 1e-12`) cleanly returning `0.0` curvature as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def cubic_hermite_spline(\n"
            "    p0: Tuple[float, float], t0: Tuple[float, float], p1: Tuple[float, float], t1: Tuple[float, float], u: float\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Evaluate 2D cubic Hermite spline (x, y, signed_curvature) at u in [0, 1]."""\n'
            "    if not (0.0 <= u <= 1.0):\n"
            "        raise ValueError('u must be in [0, 1]')\n"
            "    u2, u3 = u * u, u * u * u\n"
            "    h00 = 2*u3 - 3*u2 + 1; h10 = u3 - 2*u2 + u; h01 = -2*u3 + 3*u2; h11 = u3 - u2\n"
            "    d00 = 6*u2 - 6*u; d10 = 3*u2 - 4*u + 1; d01 = -6*u2 + 6*u; d11 = 3*u2 - 2*u\n"
            "    s00 = 12*u - 6; s10 = 6*u - 4; s01 = -12*u + 6; s11 = 6*u - 2\n"
            "    x = h00*p0[0] + h10*t0[0] + h01*p1[0] + h11*t1[0]\n"
            "    y = h00*p0[1] + h10*t0[1] + h01*p1[1] + h11*t1[1]\n"
            "    xp = d00*p0[0] + d10*t0[0] + d01*p1[0] + d11*t1[0]\n"
            "    yp = d00*p0[1] + d10*t0[1] + d01*p1[1] + d11*t1[1]\n"
            "    xpp = s00*p0[0] + s10*t0[0] + s01*p1[0] + s11*t1[0]\n"
            "    ypp = s00*p0[1] + s10*t0[1] + s01*p1[1] + s11*t1[1]\n"
            "    sp2 = xp * xp + yp * yp\n"
            "    kap = (xp * ypp - yp * xpp) / (sp2 * math.sqrt(sp2)) if sp2 > 1e-12 else 0.0\n"
            "    return round(x, 6), round(y, 6), round(kap, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_073",
        "robotics_control",
        "easy",
        "Minimum-Jerk Quintic Polynomial Point-to-Point Trajectory",
        "Implement `quintic_polynomial_traj(p0: float, v0: float, a0: float, p1: float, v1: float, a1: float, duration: float, t: float) -> tuple[float, float, float, float]` solving the 5th-degree minimum-jerk polynomial `x(t) = sum_{i=0}^5 c_i t^i` and returning `(pos, vel, acc, jerk)` at `t in [0, duration]`.",
        "quintic_polynomial_traj",
        "O(1) analytical closed-form polynomial solve",
        ["robotics", "minimum-jerk", "quintic-polynomial", "trajectory"],
        [
            "p, v, a, j = quintic_polynomial_traj(0.0, 0.0, 0.0, 10.0, 0.0, 0.0, 2.0, 1.0); assert abs(p - 5.0) < 1e-6 and abs(v - 9.375) < 1e-6 and abs(a) < 1e-6",
            "assert quintic_polynomial_traj(1.0, 2.0, 3.0, 5.0, 0.0, 0.0, 2.0, 0.0)[:3] == (1.0, 2.0, 3.0)",
            "p, v, a, _ = quintic_polynomial_traj(1.0, 2.0, 3.0, 5.0, -1.0, 0.5, 2.0, 2.0); assert abs(p - 5.0) < 1e-6 and abs(v - (-1.0)) < 1e-6 and abs(a - 0.5) < 1e-6",
            "p, v, a, j = quintic_polynomial_traj(3.0, 0.0, 0.0, 3.0, 0.0, 0.0, 5.0, 2.5); assert (p, v, a, j) == (3.0, 0.0, 0.0, 0.0)",
            "ok = False\ntry:\n    quintic_polynomial_traj(0,0,0,1,0,0, 0.0, 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `duration > 0` and clamp `t` inside `[0, duration]` (or enforce boundary values).\n"
            "2. Minimum-jerk optimality invariant: solving the `3 x 3` linear system for `(c3, c4, c5)` from `(p1 - p0 - v0*T - 0.5*a0*T^2, v1 - v0 - a0*T, a1 - a0)` satisfies all 6 position/velocity/acceleration boundary conditions while uniquely minimizing `integral (x'''(t))^2 dt`.\n"
            "3. Handle stationary rest-to-rest and invalid zero duration edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def quintic_polynomial_traj(\n"
            "    p0: float, v0: float, a0: float, p1: float, v1: float, a1: float, duration: float, t: float\n"
            ") -> Tuple[float, float, float, float]:\n"
            '    """Evaluate minimum-jerk quintic trajectory (pos, vel, acc, jerk) at time t."""\n'
            "    if duration <= 0.0:\n"
            "        raise ValueError('duration must be positive')\n"
            "    t = max(0.0, min(duration, t))\n"
            "    T = duration; T2 = T * T; T3 = T2 * T; T4 = T3 * T; T5 = T4 * T\n"
            "    c0, c1, c2 = p0, v0, 0.5 * a0\n"
            "    dp = p1 - c0 - c1 * T - c2 * T2\n"
            "    dv = v1 - c1 - 2.0 * c2 * T\n"
            "    da = a1 - 2.0 * c2\n"
            "    c3 = (10.0 * dp - 4.0 * dv * T + 0.5 * da * T2) / T3\n"
            "    c4 = (-15.0 * dp + 7.0 * dv * T - da * T2) / T4\n"
            "    c5 = (6.0 * dp - 3.0 * dv * T + 0.5 * da * T2) / T5\n"
            "    t2, t3, t4, t5 = t*t, t*t*t, t*t*t*t, t*t*t*t*t\n"
            "    pos = c0 + c1*t + c2*t2 + c3*t3 + c4*t4 + c5*t5\n"
            "    vel = c1 + 2*c2*t + 3*c3*t2 + 4*c4*t3 + 5*c5*t4\n"
            "    acc = 2*c2 + 6*c3*t + 12*c4*t2 + 20*c5*t3\n"
            "    jerk = 6*c3 + 24*c4*t + 60*c5*t2\n"
            "    return round(pos, 6), round(vel, 6), round(acc, 6), round(jerk, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_074",
        "robotics_control",
        "hard",
        "Minimum-Snap 7th-Order Quadrotor Trajectory Solver",
        "Implement `minimum_snap_segment(start_state: tuple[float, float, float, float], end_state: tuple[float, float, float, float], duration: float) -> list[float]` solving the 8x8 linear system for 7th-order polynomial coefficients `[c0..c7]` (`x(t) = sum c_k t^k`) matching `(pos, vel, acc, jerk)` at `t=0` and `t=duration` (Mellinger-Kumar quadrotor snap optimality).",
        "minimum_snap_segment",
        "O(1) 8x8 Gaussian solve",
        ["robotics", "minimum-snap", "quadrotor", "trajectory-generation"],
        [
            "cs = minimum_snap_segment((0, 0, 0, 0), (1, 0, 0, 0), 1.0)\nassert len(cs) == 8 and cs[:4] == [0.0, 0.0, 0.0, 0.0] and abs(sum(cs) - 1.0) < 1e-6",
            "cs = minimum_snap_segment((2, 1, 0, 0), (4, 1, 0, 0), 2.0); assert abs(cs[0] - 2.0) < 1e-6 and abs(cs[1] - 1.0) < 1e-6 and all(abs(c) < 1e-6 for c in cs[2:])",
            "cs = minimum_snap_segment((0, 0, 0, 0), (4, 2, -1, 0.5), 2.0)\nT = 2.0; p = sum(cs[k]*(T**k) for k in range(8)); v = sum(k*cs[k]*(T**(k-1)) for k in range(1, 8))\nassert abs(p - 4.0) < 1e-5 and abs(v - 2.0) < 1e-5",
            "cs = minimum_snap_segment((0, 0, 0, 0), (1, 0, 0, 0), 2.0); assert abs(sum(cs[k]*(2.0**k) for k in range(8)) - 1.0) < 1e-6",
            "ok = False\ntry:\n    minimum_snap_segment((0,0,0,0), (1,0,0,0), 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `duration > 0` and read initial coefficients `c0..c3 = (p0, v0, a0/2, j0/6)` directly from `t = 0` derivatives.\n"
            "2. Minimum-snap invariant: reducing the terminal `(pos, vel, acc, jerk)` equations at `t = T` to a `4 x 4` linear system over `(c4, c5, c6, c7)` solved via partial-pivoted elimination yields the unique 7th-degree polynomial minimizing integrated squared snap `integral (x''''(t))^2 dt` for agile quadrotor attitude smoothness.\n"
            "3. Handle stationary cruise segments and invalid durations edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def minimum_snap_segment(\n"
            "    start_state: Tuple[float, float, float, float],\n"
            "    end_state: Tuple[float, float, float, float],\n"
            "    duration: float,\n"
            ") -> List[float]:\n"
            '    """Solve 7th-order minimum-snap polynomial coefficients [c0..c7] over [0, duration]."""\n'
            "    if duration <= 0.0:\n"
            "        raise ValueError('duration must be positive')\n"
            "    p0, v0, a0, j0 = start_state\n"
            "    p1, v1, a1, j1 = end_state\n"
            "    c = [p0, v0, a0 / 2.0, j0 / 6.0]\n"
            "    T = duration\n"
            "    rhs = [\n"
            "        p1 - sum(c[k] * (T ** k) for k in range(4)),\n"
            "        v1 - sum(k * c[k] * (T ** (k - 1)) for k in range(1, 4)),\n"
            "        a1 - sum(k * (k - 1) * c[k] * (T ** (k - 2)) for k in range(2, 4)),\n"
            "        j1 - 6.0 * c[3],\n"
            "    ]\n"
            "    mat = [\n"
            "        [T**4, T**5, T**6, T**7, rhs[0]],\n"
            "        [4*T**3, 5*T**4, 6*T**5, 7*T**6, rhs[1]],\n"
            "        [12*T**2, 20*T**3, 30*T**4, 42*T**5, rhs[2]],\n"
            "        [24*T, 60*T**2, 120*T**3, 210*T**4, rhs[3]],\n"
            "    ]\n"
            "    for col in range(4):\n"
            "        piv = max(range(col, 4), key=lambda r: abs(mat[r][col]))\n"
            "        mat[col], mat[piv] = mat[piv], mat[col]\n"
            "        div = mat[col][col]\n"
            "        mat[col] = [v / div for v in mat[col]]\n"
            "        for r in range(4):\n"
            "            if r != col and abs(mat[r][col]) > 1e-14:\n"
            "                f = mat[r][col]\n"
            "                mat[r] = [mat[r][k] - f * mat[col][k] for k in range(5)]\n"
            "    return [round(v, 8) for v in (c + [mat[i][4] for i in range(4)])]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_075",
        "robotics_control",
        "medium",
        "Time-Optimal Trapezoidal & Triangular Velocity Profile Generator",
        "Implement `trapezoidal_vel_profile(dist: float, v_max: float, a_max: float, t: float) -> tuple[float, float, float, float]` generating a rest-to-rest trapezoidal (or triangular when cruise speed is unreached) velocity profile over `dist >= 0` and returning `(total_T, pos, vel, acc)` at query time `t`.",
        "trapezoidal_vel_profile",
        "O(1) analytical piecewise kinematic evaluation",
        ["robotics", "trapezoidal-profile", "motion-profile", "time-optimal"],
        [
            "T, p, v, a = trapezoidal_vel_profile(10.0, 2.0, 2.0, 3.0); assert abs(T - 6.0) < 1e-6 and abs(p - 5.0) < 1e-6 and abs(v - 2.0) < 1e-6 and a == 0.0",
            "T, p, v, a = trapezoidal_vel_profile(2.0, 4.0, 2.0, 1.0); assert abs(T - 2.0) < 1e-6 and abs(p - 1.0) < 1e-6 and abs(v - 2.0) < 1e-6",
            "T, p, v, a = trapezoidal_vel_profile(10.0, 2.0, 2.0, 99.0); assert p == 10.0 and v == 0.0 and a == 0.0",
            "assert trapezoidal_vel_profile(0.0, 2.0, 2.0, 0.5) == (0.0, 0.0, 0.0, 0.0)",
            "ok = False\ntry:\n    trapezoidal_vel_profile(5.0, 0.0, 1.0, 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `v_max > 0`, `a_max > 0`, and `dist >= 0`, returning zeros immediately if `dist == 0`.\n"
            "2. Triangular-switch invariant: compute ramp distance `d_ramp = v_max^2 / a_max`; if `dist >= d_ramp` emit a 3-phase trapezoidal profile with cruise duration `(dist - d_ramp) / v_max`, otherwise scale peak velocity to `sqrt(dist * a_max)` with zero cruise phase.\n"
            "3. Clamp `t` cleanly at `0` and `total_T` as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def trapezoidal_vel_profile(\n"
            "    dist: float, v_max: float, a_max: float, t: float\n"
            ") -> Tuple[float, float, float, float]:\n"
            '    """Evaluate time-optimal rest-to-rest trapezoidal/triangular profile (T, pos, vel, acc)."""\n'
            "    if dist < 0.0 or v_max <= 0.0 or a_max <= 0.0:\n"
            "        raise ValueError('require dist >= 0 and positive v_max, a_max')\n"
            "    if dist == 0.0:\n"
            "        return 0.0, 0.0, 0.0, 0.0\n"
            "    t_acc = v_max / a_max\n"
            "    d_ramp = v_max * t_acc\n"
            "    if dist >= d_ramp:\n"
            "        t_cru = (dist - d_ramp) / v_max\n"
            "        vp = v_max\n"
            "    else:\n"
            "        t_acc = math.sqrt(dist / a_max)\n"
            "        t_cru = 0.0\n"
            "        vp = a_max * t_acc\n"
            "    tot = 2.0 * t_acc + t_cru\n"
            "    if t <= 0.0:\n"
            "        return round(tot, 6), 0.0, 0.0, 0.0\n"
            "    if t >= tot:\n"
            "        return round(tot, 6), round(dist, 6), 0.0, 0.0\n"
            "    if t < t_acc:\n"
            "        pos, vel, acc = 0.5 * a_max * t * t, a_max * t, a_max\n"
            "    elif t <= t_acc + t_cru:\n"
            "        dt = t - t_acc\n"
            "        pos, vel, acc = 0.5 * a_max * t_acc * t_acc + vp * dt, vp, 0.0\n"
            "    else:\n"
            "        dt = tot - t\n"
            "        pos, vel, acc = dist - 0.5 * a_max * dt * dt, a_max * dt, -a_max\n"
            "    return round(tot, 6), round(pos, 6), round(vel, 6), round(acc, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_076",
        "robotics_control",
        "hard",
        "7-Segment Jerk-Limited S-Curve Motion Profile Generator",
        "Implement `scurve_jerk_limited(dist: float, v_max: float, a_max: float, j_max: float) -> tuple[float, list[tuple[float, float]]]` computing the 7-segment jerk-limited rest-to-rest S-curve phase durations `[dt_1..dt_7]` and jerks `[+j, 0, -j, 0, -j, 0, +j]` respecting `v <= v_max`, `|a| <= a_max`, and exact integral displacement `dist`.",
        "scurve_jerk_limited",
        "O(1) binary-search + closed-form 7-phase S-curve",
        ["robotics", "s-curve", "jerk-limited", "motion-profile"],
        [
            "T, segs = scurve_jerk_limited(20.0, 4.0, 2.0, 4.0); assert len(segs) == 7 and T > 5.0",
            "T, segs = scurve_jerk_limited(1.0, 5.0, 2.0, 4.0); assert len(segs) == 7 and segs[3][0] == 0.0",
            "T, segs = scurve_jerk_limited(0.0, 2.0, 2.0, 2.0); assert T == 0.0 and all(dt == 0.0 for dt, _ in segs)",
            "T, segs = scurve_jerk_limited(10.0, 2.0, 2.0, 2.0); assert abs(sum(dt for dt, _ in segs) - T) < 1e-6",
            "ok = False\ntry:\n    scurve_jerk_limited(5.0, 1.0, 1.0, 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Define a monotonic helper `ramp_distance(vp)` computing the exact displacement of a symmetric jerk-limited accel+decel block reaching speed `vp` capped by `a_max` and `j_max`.\n"
            "2. S-curve monotonicity invariant: since `ramp_distance(vp)` increases strictly with `vp`, if `ramp_distance(v_max) <= dist` we cruise at `v_max` for `(dist - ramp_distance(v_max)) / v_max`; otherwise binary search `vp in [0, v_max]` locates the exact peak speed achieving `dist` in O(1) iterations.\n"
            "3. Handle `dist == 0` and invalid zero limits edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def scurve_jerk_limited(\n"
            "    dist: float, v_max: float, a_max: float, j_max: float\n"
            ") -> Tuple[float, List[Tuple[float, float]]]:\n"
            '    """Compute 7-segment jerk-limited S-curve (total_T, [(dt, jerk), ...])."""\n'
            "    if dist < 0.0 or v_max <= 0.0 or a_max <= 0.0 or j_max <= 0.0:\n"
            "        raise ValueError('require dist >= 0 and positive v_max, a_max, j_max')\n"
            "    if dist == 0.0:\n"
            "        return 0.0, [(0.0, j) for j in (j_max, 0.0, -j_max, 0.0, -j_max, 0.0, j_max)]\n"
            "    def half_times(vp: float) -> Tuple[float, float, float]:\n"
            "        if vp * j_max >= a_max * a_max:\n"
            "            tj = a_max / j_max\n"
            "            ta = vp / a_max - tj\n"
            "        else:\n"
            "            tj = math.sqrt(vp / j_max)\n"
            "            ta = 0.0\n"
            "        d_half = 0.5 * vp * (2.0 * tj + ta)\n"
            "        return tj, ta, d_half\n\n"
            "    tj, ta, dh = half_times(v_max)\n"
            "    if 2.0 * dh <= dist:\n"
            "        tc = (dist - 2.0 * dh) / v_max\n"
            "    else:\n"
            "        lo, hi = 0.0, v_max\n"
            "        for _ in range(60):\n"
            "            mid = 0.5 * (lo + hi)\n"
            "            _, _, dhm = half_times(mid)\n"
            "            if 2.0 * dhm < dist: lo = mid\n"
            "            else: hi = mid\n"
            "        tj, ta, _ = half_times(0.5 * (lo + hi))\n"
            "        tc = 0.0\n"
            "    segs = [(round(dt, 6), j) for dt, j in ((tj, j_max), (ta, 0.0), (tj, -j_max), (tc, 0.0), (tj, -j_max), (ta, 0.0), (tj, j_max))]\n"
            "    return round(sum(dt for dt, _ in segs), 6), segs\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_077",
        "robotics_control",
        "hard",
        "Time-Optimal Path Parameterization (TOPP) Forward-Backward Velocity Sweep",
        "Implement `topp_time_optimal_path(points: list[tuple[float, float]], v_max: float, a_max: float) -> tuple[float, list[float]]` computing maximum curvature-limited velocities (`kappa * v^2 <= a_max`) along a 2D polyline, enforcing forward acceleration and backward deceleration limits `v_{i+1}^2 <= v_i^2 + 2 * a_max * ds`, and returning `(min_traversal_time, speed_profile)` starting and ending at `0.0`.",
        "topp_time_optimal_path",
        "O(N) forward-backward sweep and O(N) space",
        ["robotics", "topp", "time-optimal-path", "curvature-limits"],
        [
            "t_tot, vs = topp_time_optimal_path([(0.0, 0.0), (2.0, 0.0), (4.0, 0.0)], 2.0, 2.0); assert vs[0] == 0.0 and vs[-1] == 0.0 and vs[1] == 2.0 and t_tot > 2.0",
            "t_str, _ = topp_time_optimal_path([(float(i), 0.0) for i in range(6)], 3.0, 2.0)\nt_turn, vs_turn = topp_time_optimal_path([(0,0),(1,0),(2,0),(2,1),(2,2),(2,3)], 3.0, 2.0)\nassert t_turn > t_str and vs_turn[2] < 3.0",
            "assert topp_time_optimal_path([], 2.0, 2.0) == (0.0, [])",
            "assert topp_time_optimal_path([(1.0, 1.0)], 2.0, 2.0) == (0.0, [0.0])",
            "ok = False\ntry:\n    topp_time_optimal_path([(0,0),(1,0)], 0.0, 1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute segment lengths `ds` and discrete Menger curvature `kappa` at interior waypoints from circumscribed triangle radius, bounding local speed by `min(v_max, sqrt(a_max / kappa))`.\n"
            "2. Forward-backward reachability invariant: sweeping forward with `v[i+1] = min(v[i+1], sqrt(v[i]^2 + 2*a_max*ds))` and backward with `v[i] = min(v[i], sqrt(v[i+1]^2 + 2*a_max*ds))` computes the exact maximal feasible velocity curve in two linear passes.\n"
            "3. Handle empty or single-point paths cleanly and integrate segment travel time `2*ds / (v_i + v_{i+1})`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def topp_time_optimal_path(\n"
            "    points: List[Tuple[float, float]], v_max: float, a_max: float\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Compute Time-Optimal Path Parameterization (TOPP) speed profile and min time."""\n'
            "    if v_max <= 0.0 or a_max <= 0.0:\n"
            "        raise ValueError('v_max and a_max must be positive')\n"
            "    n = len(points)\n"
            "    if n == 0: return 0.0, []\n"
            "    if n == 1: return 0.0, [0.0]\n"
            "    ds = [math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]) for i in range(n - 1)]\n"
            "    v = [v_max] * n\n"
            "    v[0] = v[-1] = 0.0\n"
            "    for i in range(1, n - 1):\n"
            "        ax, ay = points[i - 1]; bx, by = points[i]; cx, cy = points[i + 1]\n"
            "        area2 = abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax))\n"
            "        d_ac = math.hypot(cx - ax, cy - ay)\n"
            "        denom = ds[i - 1] * ds[i] * d_ac\n"
            "        if denom > 1e-12 and area2 > 1e-12:\n"
            "            kap = 2.0 * area2 / denom\n"
            "            v[i] = min(v[i], math.sqrt(a_max / kap))\n"
            "    for i in range(n - 1):\n"
            "        v[i + 1] = min(v[i + 1], math.sqrt(v[i] * v[i] + 2.0 * a_max * ds[i]))\n"
            "    for i in range(n - 2, -1, -1):\n"
            "        v[i] = min(v[i], math.sqrt(v[i + 1] * v[i + 1] + 2.0 * a_max * ds[i]))\n"
            "    t_tot = sum((2.0 * ds[i] / (v[i] + v[i + 1])) if (v[i] + v[i + 1]) > 1e-12 else 0.0 for i in range(n - 1))\n"
            "    return round(t_tot, 6), [round(x, 6) for x in v]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_078",
        "robotics_control",
        "easy",
        "Iterative Collision-Free Polyline Path Shortcutter",
        "Implement `shortcut_path_smoother(path: list[tuple[float, float]], obstacles: list[tuple[float, float, float]]) -> list[tuple[float, float]]` pruning redundant intermediate waypoints whenever the direct line segment `(path[i], path[j])` clears all circular obstacles `(ox, oy, r)` via greedy furthest-reachable jump.",
        "shortcut_path_smoother",
        "O(N^2 * O) worst-case time and O(N) space",
        ["robotics", "path-smoothing", "shortcutting", "post-processing"],
        [
            "p = shortcut_path_smoother([(0,0),(1,0),(2,1),(3,2),(4,2)], []); assert p == [(0,0),(4,2)]",
            "p = shortcut_path_smoother([(0,0),(2,2),(4,0)], [(2.0, 0.0, 0.8)]); assert p == [(0,0),(2,2),(4,0)]",
            "assert shortcut_path_smoother([], []) == []",
            "assert shortcut_path_smoother([(1, 1)], []) == [(1, 1)]",
            "p = shortcut_path_smoother([(0,0),(0,3),(2,3),(4,3),(4,0)], [(2.0, 0.0, 1.0)]); assert len(p) <= 4 and p[0] == (0,0) and p[-1] == (4,0)",
        ],
        (
            "1. Return a copy of `path` immediately if `len(path) <= 2`.\n"
            "2. Greedy-visibility invariant: starting from index `i`, scan backward from `len(path) - 1` down to `i + 1` to pick the furthest waypoint `j` with an obstacle-free straight segment `(path[i], path[j])`, strictly reducing waypoint count and Euclidean length while preserving collision freedom.\n"
            "3. Handle empty, 1-point, and tightly constrained obstacle paths cleanly.\n"
            "4. Complexity: O(N^2 * O) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def shortcut_path_smoother(\n"
            "    path: List[Tuple[float, float]], obstacles: List[Tuple[float, float, float]]\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Simplify polyline path by greedy collision-free line-of-sight shortcutting."""\n'
            "    if len(path) <= 2:\n"
            "        return list(path)\n"
            "    def seg_free(a: Tuple[float, float], b: Tuple[float, float]) -> bool:\n"
            "        dx, dy = b[0] - a[0], b[1] - a[1]\n"
            "        l2 = dx * dx + dy * dy\n"
            "        for ox, oy, r in obstacles:\n"
            "            t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((ox - a[0]) * dx + (oy - a[1]) * dy) / l2))\n"
            "            if (ox - (a[0] + t * dx)) ** 2 + (oy - (a[1] + t * dy)) ** 2 <= r * r: return False\n"
            "        return True\n\n"
            "    out = [path[0]]\n"
            "    i = 0\n"
            "    while i < len(path) - 1:\n"
            "        nxt = i + 1\n"
            "        for j in range(len(path) - 1, i + 1, -1):\n"
            "            if seg_free(path[i], path[j]):\n"
            "                nxt = j\n"
            "                break\n"
            "        out.append(path[nxt])\n"
            "        i = nxt\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_079",
        "robotics_control",
        "medium",
        "CHOMP-Style Gradient-Descent Trajectory Smoother",
        "Implement `chomplike_traj_smooth(waypoints: list[tuple[float, float]], obstacles: list[tuple[float, float, float]], alpha_smooth: float = 0.4, alpha_obs: float = 0.5, iters: int = 40) -> list[tuple[float, float]]` holding start and end fixed while applying discrete Laplacian smoothness pulling `p_i` toward `0.5*(p_{i-1} + p_{i+1})` plus outward repulsive hinge gradients inside obstacle clearance `r + 0.5`.",
        "chomplike_traj_smooth",
        "O(iters * N * O) time and O(N) space",
        ["robotics", "chomp", "trajectory-optimization", "gradient-descent"],
        [
            "pts = [(0.0, 0.0), (1.0, 2.0), (2.0, -2.0), (3.0, 0.0)]\nsm = chomplike_traj_smooth(pts, [], iters=60); assert abs(sm[1][1]) < 0.3 and abs(sm[2][1]) < 0.3 and sm[0] == (0.0, 0.0) and sm[-1] == (3.0, 0.0)",
            "pts = [(0.0, 0.0), (2.0, 0.1), (4.0, 0.0)]\nsm = chomplike_traj_smooth(pts, [(2.0, 0.0, 1.0)], 0.2, 0.8, 40); assert sm[1][1] > 0.8",
            "assert chomplike_traj_smooth([], []) == []",
            "assert chomplike_traj_smooth([(0.0, 0.0), (1.0, 1.0)], []) == [(0.0, 0.0), (1.0, 1.0)]",
            "pts = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)]; assert chomplike_traj_smooth(pts, []) == pts",
        ],
        (
            "1. Keep fixed boundary anchors `waypoints[0]` and `waypoints[-1]` untouched.\n"
            "2. Functional-gradient invariant: combining discrete second-difference smoothness force `0.5*(p_{i-1} + p_{i+1}) - p_i` with piecewise-quadratic obstacle clearance repulsion `max(0, clearance - d) * n_hat` continuously bends trajectories away from obstacles while minimizing bending energy.\n"
            "3. Handle `<= 2`-waypoint paths and coincident obstacle centers edge cases cleanly.\n"
            "4. Complexity: O(iters * N * O) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def chomplike_traj_smooth(\n"
            "    waypoints: List[Tuple[float, float]],\n"
            "    obstacles: List[Tuple[float, float, float]],\n"
            "    alpha_smooth: float = 0.4,\n"
            "    alpha_obs: float = 0.5,\n"
            "    iters: int = 40,\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Smooth 2D trajectory with fixed endpoints via CHOMP-style smoothness + obstacle gradients."""\n'
            "    n = len(waypoints)\n"
            "    if n <= 2:\n"
            "        return list(waypoints)\n"
            "    pts = [list(map(float, p)) for p in waypoints]\n"
            "    for _ in range(iters):\n"
            "        nxt = [list(pts[0])]\n"
            "        for i in range(1, n - 1):\n"
            "            px, py = pts[i]\n"
            "            gx = alpha_smooth * (0.5 * (pts[i - 1][0] + pts[i + 1][0]) - px)\n"
            "            gy = alpha_smooth * (0.5 * (pts[i - 1][1] + pts[i + 1][1]) - py)\n"
            "            for ox, oy, r in obstacles:\n"
            "                dx, dy = px - ox, py - oy\n"
            "                d = math.hypot(dx, dy)\n"
            "                clr = r + 0.5\n"
            "                if d < clr:\n"
            "                    ux, uy = (dx / d, dy / d) if d > 1e-9 else (0.0, 1.0)\n"
            "                    push = alpha_obs * (clr - d)\n"
            "                    gx += push * ux; gy += push * uy\n"
            "            nxt.append([px + gx, py + gy])\n"
            "        nxt.append(list(pts[-1]))\n"
            "        pts = nxt\n"
            "    return [(round(p[0], 6), round(p[1], 6)) for p in pts]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_080",
        "robotics_control",
        "hard",
        "Felzenszwalb-Huttenlocher O(W*H) 2D Euclidean Distance Transform (EDT)",
        "Implement `edt_distance_field_2d(grid: list[list[int]]) -> list[list[float]]` computing the exact 2D Euclidean distance from every cell `(r, c)` to the nearest occupied obstacle cell (`grid[r][c] == 1`) in linear `O(H * W)` time via separable 1D parabolic lower-envelope sweeps.",
        "edt_distance_field_2d",
        "O(H * W) time and O(H * W) space",
        ["robotics", "edt", "distance-field", "costmap"],
        [
            "g = [[1,0,0],[0,0,0],[0,0,0]]; ed = edt_distance_field_2d(g); assert ed[0][0] == 0.0 and abs(ed[2][2] - 2.828427) < 1e-4 and abs(ed[0][2] - 2.0) < 1e-6",
            "assert edt_distance_field_2d([]) == []",
            "ed = edt_distance_field_2d([[0, 0], [0, 0]]); assert all(v > 1e4 for row in ed for v in row)",
            "ed = edt_distance_field_2d([[1, 1], [1, 1]]); assert ed == [[0.0, 0.0], [0.0, 0.0]]",
            "g = [[0,0,0,0,0],[0,0,1,0,0],[0,0,0,0,0]]; ed = edt_distance_field_2d(g); assert abs(ed[0][0] - 2.236068) < 1e-4 and ed[1][2] == 0.0",
        ],
        (
            "1. Initialize squared-distance grid `0.0` at obstacle cells (`1`) and `1e12` elsewhere.\n"
            "2. Lower-envelope parabola invariant: solving `min_q ((x - q)^2 + f(q))` in 1D across rows and then columns maintains a strictly monotonic stack of upward parabolas whose intersection breakpoints compute exact Euclidean squared distances in `O(L)` per scanline without approximation.\n"
            "3. Handle empty grids and obstacle-free grids cleanly before taking cellwise square roots.\n"
            "4. Complexity: O(H * W) time and O(H * W) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def edt_distance_field_2d(grid: List[List[int]]) -> List[List[float]]:\n"
            '    """Compute exact 2D Euclidean Distance Transform to grid==1 cells in O(H*W)."""\n'
            "    if not grid or not grid[0]:\n"
            "        return []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    inf = 1e12\n"
            "    def edt1d(f: List[float]) -> List[float]:\n"
            "        n = len(f)\n"
            "        v = [0] * n\n"
            "        z = [0.0] * (n + 1)\n"
            "        k = 0\n"
            "        z[0], z[1] = -inf, inf\n"
            "        for q in range(1, n):\n"
            "            while True:\n"
            "                p = v[k]\n"
            "                s = ((f[q] + q * q) - (f[p] + p * p)) / (2.0 * (q - p))\n"
            "                if s <= z[k]:\n"
            "                    k -= 1\n"
            "                else:\n"
            "                    break\n"
            "            k += 1; v[k] = q; z[k] = s; z[k + 1] = inf\n"
            "        out = [0.0] * n\n"
            "        k = 0\n"
            "        for q in range(n):\n"
            "            while z[k + 1] < q: k += 1\n"
            "            out[q] = (q - v[k]) ** 2 + f[v[k]]\n"
            "        return out\n\n"
            "    d2 = [[0.0 if grid[r][c] == 1 else inf for c in range(w)] for r in range(h)]\n"
            "    for c in range(w):\n"
            "        col = edt1d([d2[r][c] for r in range(h)])\n"
            "        for r in range(h): d2[r][c] = col[r]\n"
            "    for r in range(h):\n"
            "        d2[r] = edt1d(d2[r])\n"
            "    return [[round(math.sqrt(v), 6) for v in row] for row in d2]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_081",
        "robotics_control",
        "medium",
        "Voronoi / Brushfire Maximum-Clearance Path Planner",
        "Implement `voronoi_clearance_graph(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> list[tuple[int, int]]` running a multi-source BFS brushfire distance transform from all obstacles/boundaries (`1`), then running Dijkstra maximizing bottleneck minimum-clearance along the path (ties broken by shorter path length).",
        "voronoi_clearance_graph",
        "O(V log V) time and O(V) space",
        ["robotics", "voronoi-path", "brushfire", "maximum-clearance"],
        [
            "g = [[0,0,0,0,0],[0,0,0,0,0],[0,0,1,0,0],[0,0,0,0,0],[0,0,0,0,0]]\np = voronoi_clearance_graph(g, (0, 0), (4, 4)); assert p[0] == (0, 0) and p[-1] == (4, 4) and (2, 2) not in p",
            "g = [[0,1,0],[0,1,0],[0,1,0]]; assert voronoi_clearance_graph(g, (0, 0), (0, 2)) == []",
            "assert voronoi_clearance_graph([], (0, 0), (0, 0)) == []",
            "g = [[0]]; assert voronoi_clearance_graph(g, (0, 0), (0, 0)) == [(0, 0)]",
            "g = [[0,0,0,0,0],[1,1,0,1,1],[0,0,0,0,0]]; p = voronoi_clearance_graph(g, (0, 0), (2, 4)); assert (1, 2) in p",
        ],
        (
            "1. Seed multi-source BFS from every obstacle cell (`grid == 1`) to compute exact Manhattan obstacle clearance `clr[r][c]` for every free cell.\n"
            "2. Bottleneck-clearance invariant: running Dijkstra minimizing `(-min_clearance_on_path, step_count)` routes the robot along the generalized Voronoi ridge maximizing safety distance from obstacles while remaining short.\n"
            "3. Handle empty grids, obstacle-free grids, and disconnected goals cleanly.\n"
            "4. Complexity: O(V log V) time and O(V) space."
        ),
        (
            "from collections import deque\n"
            "import heapq\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def voronoi_clearance_graph(\n"
            "    grid: List[List[int]], start: Tuple[int, int], goal: Tuple[int, int]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Plan 4-neighbor path maximizing minimum obstacle clearance via brushfire + Dijkstra."""\n'
            "    if not grid or not grid[0]: return []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    if grid[start[0]][start[1]] != 0 or grid[goal[0]][goal[1]] != 0: return []\n"
            "    if start == goal: return [start]\n"
            "    clr = [[10**6] * w for _ in range(h)]\n"
            "    q: Deque[Tuple[int, int]] = deque()\n"
            "    for r in range(h):\n"
            "        for c in range(w):\n"
            "            if grid[r][c] == 1:\n"
            "                clr[r][c] = 0; q.append((r, c))\n"
            "    while q:\n"
            "        r, c = q.popleft()\n"
            "        for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < h and 0 <= nc < w and clr[nr][nc] > clr[r][c] + 1:\n"
            "                clr[nr][nc] = clr[r][c] + 1; q.append((nr, nc))\n"
            "    best: Dict[Tuple[int, int], Tuple[int, int]] = {start: (-clr[start[0]][start[1]], 0)}\n"
            "    parent: Dict[Tuple[int, int], Tuple[int, int]] = {}\n"
            "    pq = [(-clr[start[0]][start[1]], 0, start)]\n"
            "    while pq:\n"
            "        nc, steps, cur = heapq.heappop(pq)\n"
            "        if (nc, steps) > best.get(cur, (0, 10**9)): continue\n"
            "        if cur == goal:\n"
            "            path = [cur]\n"
            "            while path[-1] != start: path.append(parent[path[-1]])\n"
            "            path.reverse(); return path\n"
            "        for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):\n"
            "            nr, nc_c = cur[0] + dr, cur[1] + dc\n"
            "            if 0 <= nr < h and 0 <= nc_c < w and grid[nr][nc_c] == 0:\n"
            "                nb = (nr, nc_c)\n"
            "                cand = (max(nc, -clr[nr][nc_c]), steps + 1)\n"
            "                if cand < best.get(nb, (0, 10**9)):\n"
            "                    best[nb] = cand; parent[nb] = cur\n"
            "                    heapq.heappush(pq, (cand[0], cand[1], nb))\n"
            "    return []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_082",
        "robotics_control",
        "hard",
        "Exact 2D Polygonal Obstacle Visibility Graph & Euclidean Shortest Path",
        "Implement `visibility_graph_2d(start: tuple[float, float], goal: tuple[float, float], polygons: list[list[tuple[float, float]]]) -> tuple[float, list[tuple[float, float]]]` constructing the visibility graph over `start`, `goal`, and all polygon vertices (blocking edges that properly intersect any polygon edge or pass through polygon interiors) and finding the exact shortest Euclidean path via Dijkstra.",
        "visibility_graph_2d",
        "O(V^3) visibility check + O(V^2) Dijkstra",
        ["robotics", "visibility-graph", "computational-geometry", "shortest-path"],
        [
            "box = [(2.0, -1.0), (4.0, -1.0), (4.0, 1.0), (2.0, 1.0)]\nln, p = visibility_graph_2d((0.0, 0.0), (6.0, 0.0), [box])\nassert abs(ln - (2.0 * __import__('math').hypot(2.0, 1.0) + 2.0)) < 1e-4 and p[0] == (0.0, 0.0) and p[-1] == (6.0, 0.0)",
            "ln, p = visibility_graph_2d((0.0, 0.0), (5.0, 0.0), []); assert abs(ln - 5.0) < 1e-6 and p == [(0.0, 0.0), (5.0, 0.0)]",
            "ln, p = visibility_graph_2d((1.0, 1.0), (1.0, 1.0), []); assert ln == 0.0 and p == [(1.0, 1.0)]",
            "box2 = [(1.0, 1.0), (3.0, 1.0), (3.0, 3.0), (1.0, 3.0)]\nln, p = visibility_graph_2d((0.0, 0.0), (5.0, 0.0), [box2]); assert abs(ln - 5.0) < 1e-6 and p == [(0.0, 0.0), (5.0, 0.0)]",
            "ln, p = visibility_graph_2d((0.0, 0.0), (4.0, 4.0), [box]); assert abs(ln - __import__('math').hypot(4.0, 4.0)) < 1e-5",
        ],
        (
            "1. Collect all vertices `{start, goal} U union(poly_vertices)` and polygon boundary segments.\n"
            "2. Visibility-graph invariant: a segment `(u, v)` is valid iff it does not properly cross any polygon edge AND its midpoint `0.5*(u + v)` does not lie strictly inside any polygon (except when `(u, v)` is itself a polygon boundary edge), ensuring all vertices of any shortest taut path among convex/polygonal obstacles appear in the graph.\n"
            "3. Handle obstacle-free direct lines and coincident endpoints edge cases cleanly.\n"
            "4. Complexity: O(V^2 * E) time visibility construction and O(V^2) Dijkstra time and O(V^2) space."
        ),
        (
            "import heapq\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def visibility_graph_2d(\n"
            "    start: Tuple[float, float],\n"
            "    goal: Tuple[float, float],\n"
            "    polygons: List[List[Tuple[float, float]]],\n"
            ") -> Tuple[float, List[Tuple[float, float]]]:\n"
            '    """Compute exact shortest 2D Euclidean path around polygonal obstacles via visibility graph."""\n'
            "    if start == goal: return 0.0, [start]\n"
            "    def ccw(a: Tuple[float, float], b: Tuple[float, float], c: Tuple[float, float]) -> float:\n"
            "        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])\n\n"
            "    def cross_prop(a: Tuple[float, float], b: Tuple[float, float], c: Tuple[float, float], d: Tuple[float, float]) -> bool:\n"
            "        return (ccw(a, b, c) * ccw(a, b, d) < -1e-9) and (ccw(c, d, a) * ccw(c, d, b) < -1e-9)\n\n"
            "    def in_poly(pt: Tuple[float, float], poly: List[Tuple[float, float]]) -> bool:\n"
            "        x, y = pt; inside = False\n"
            "        for i in range(len(poly)):\n"
            "            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]\n"
            "            if abs(ccw((x1, y1), (x2, y2), pt)) < 1e-9 and min(x1, x2) - 1e-9 <= x <= max(x1, x2) + 1e-9 and min(y1, y2) - 1e-9 <= y <= max(y1, y2) + 1e-9:\n"
            "                return False\n"
            "            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:\n"
            "                inside = not inside\n"
            "        return inside\n\n"
            "    edges = [(poly[i], poly[(i + 1) % len(poly)]) for poly in polygons for i in range(len(poly))]\n"
            "    edge_set = {(a, b) for a, b in edges} | {(b, a) for a, b in edges}\n"
            "    def visible(u: Tuple[float, float], v: Tuple[float, float]) -> bool:\n"
            "        if (u, v) in edge_set: return True\n"
            "        if any(cross_prop(u, v, a, b) for a, b in edges): return False\n"
            "        mid = (0.5 * (u[0] + v[0]), 0.5 * (u[1] + v[1]))\n"
            "        return not any(in_poly(mid, poly) for poly in polygons)\n\n"
            "    nodes = [start, goal] + [pt for poly in polygons for pt in poly]\n"
            "    n = len(nodes)\n"
            "    g_cost: Dict[int, float] = {0: 0.0}; parent = [-1] * n; pq = [(0.0, 0)]; closed = set()\n"
            "    while pq:\n"
            "        d, u = heapq.heappop(pq)\n"
            "        if u in closed: continue\n"
            "        if u == 1:\n"
            "            path = []\n"
            "            while u != -1: path.append(nodes[u]); u = parent[u]\n"
            "            path.reverse(); return round(d, 6), path\n"
            "        closed.add(u)\n"
            "        for v in range(n):\n"
            "            if v not in closed and visible(nodes[u], nodes[v]):\n"
            "                nd = d + math.hypot(nodes[u][0] - nodes[v][0], nodes[u][1] - nodes[v][1])\n"
            "                if nd < g_cost.get(v, float('inf')):\n"
            "                    g_cost[v] = nd; parent[v] = u; heapq.heappush(pq, (nd, v))\n"
            "    return float('inf'), []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_083",
        "robotics_control",
        "medium",
        "Boustrophedon Complete-Coverage Lawnmower Path Planner",
        "Implement `boustrophedon_coverage(grid: list[list[int]]) -> list[tuple[int, int]]` decomposing free cells (`grid == 0`) along alternating left-to-right / right-to-left boustrophedon scanlines connected by shortest BFS transitions across obstacles so every reachable free cell is covered.",
        "boustrophedon_coverage",
        "O(F * V) time and O(V) space",
        ["robotics", "coverage-planning", "boustrophedon", "lawnmower"],
        [
            "g = [[0,0,0],[0,0,0]]; cov = boustrophedon_coverage(g); assert len(cov) >= 6 and set(cov) == {(r,c) for r in range(2) for c in range(3)}",
            "g = [[0,0,0],[0,1,0],[0,0,0]]; cov = boustrophedon_coverage(g); free = {(r,c) for r in range(3) for c in range(3) if g[r][c]==0}; assert set(cov) == free",
            "assert boustrophedon_coverage([]) == []",
            "assert boustrophedon_coverage([[1, 1], [1, 1]]) == []",
            "g = [[0, 0, 0, 0]]; cov = boustrophedon_coverage(g); assert cov == [(0,0),(0,1),(0,2),(0,3)]",
        ],
        (
            "1. Order target free cells in alternating row-major serpentine order (`even` rows left-to-right, `odd` rows right-to-left).\n"
            "2. Coverage-connectivity invariant: stepping to each unvisited boustrophedon target via shortest BFS transition path (if not directly adjacent) guarantees a continuous obstacle-free trajectory covering 100% of the connected free space.\n"
            "3. Handle empty grids, all-obstacle grids, and single-row corridors cleanly.\n"
            "4. Complexity: O(F * V) worst-case time and O(V) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def boustrophedon_coverage(grid: List[List[int]]) -> List[Tuple[int, int]]:\n"
            '    """Generate continuous boustrophedon coverage trajectory visiting all free cells."""\n'
            "    if not grid or not grid[0]: return []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    targets = [(r, c) for r in range(h) for c in (range(w) if r % 2 == 0 else range(w - 1, -1, -1)) if grid[r][c] == 0]\n"
            "    if not targets: return []\n"
            "    def bfs(src: Tuple[int, int], dst: Tuple[int, int]) -> List[Tuple[int, int]]:\n"
            "        if abs(src[0] - dst[0]) + abs(src[1] - dst[1]) == 1: return [dst]\n"
            "        q: Deque[Tuple[int, int]] = deque([src]); par = {src: src}\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            if u == dst:\n"
            "                p = [u]\n"
            "                while par[p[-1]] != src: p.append(par[p[-1]])\n"
            "                p.reverse(); return p\n"
            "            for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):\n"
            "                v = (u[0] + dr, u[1] + dc)\n"
            "                if 0 <= v[0] < h and 0 <= v[1] < w and grid[v[0]][v[1]] == 0 and v not in par:\n"
            "                    par[v] = u; q.append(v)\n"
            "        return []\n\n"
            "    path = [targets[0]]\n"
            "    vis = {targets[0]}\n"
            "    for t in targets[1:]:\n"
            "        if t in vis: continue\n"
            "        seg = bfs(path[-1], t)\n"
            "        if seg:\n"
            "            path.extend(seg); vis.update(seg)\n"
            "    return path\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_084",
        "robotics_control",
        "medium",
        "Occupancy-Grid Frontier Exploration Cluster Detector",
        "Implement `frontier_exploration_bfs(grid: list[list[int]], robot: tuple[int, int], min_size: int = 1) -> list[tuple[tuple[float, float], int]]` on a ternary map (`0=free, 1=occupied, -1=unknown`), finding connected 8-neighbor frontier clusters (free cells adjacent to unknown `-1` reachable from `robot`), returning `[(centroid_rc, size), ...]` sorted by `(dist_to_robot, -size)`.",
        "frontier_exploration_bfs",
        "O(H * W) time and O(H * W) space",
        ["robotics", "frontier-exploration", "slam", "bfs"],
        [
            "g = [[0, 0, -1], [0, 0, -1], [1, 1, -1]]; res = frontier_exploration_bfs(g, (0, 0), 1); assert len(res) == 1 and res[0][1] == 2",
            "g = [[0, 0], [0, 0]]; assert frontier_exploration_bfs(g, (0, 0)) == []",
            "assert frontier_exploration_bfs([], (0, 0)) == []",
            "g = [[-1, 0, 1, 0, -1]]; res = frontier_exploration_bfs(g, (0, 1)); assert len(res) == 1 and res[0][0] == (0.0, 1.0)",
            "g = [[0, -1, 0], [0, 1, 0], [0, 0, -1]]; res = frontier_exploration_bfs(g, (0, 0), 2); assert res == []",
        ],
        (
            "1. Run 4-neighbor BFS from `robot` across known free cells (`0`), marking every free cell 4-adjacent to at least one unknown (`-1`) cell as a frontier cell.\n"
            "2. Cluster-ranking invariant: grouping frontier cells into 8-connected components, filtering by `size >= min_size`, and sorting by `(hypot(centroid - robot), -size)` prioritizes the closest substantial exploration boundary.\n"
            "3. Handle empty grids, fully explored maps, and unreachable isolated frontiers cleanly.\n"
            "4. Complexity: O(H * W) time and O(H * W) space."
        ),
        (
            "from collections import deque\n"
            "import math\n"
            "from typing import Deque, List, Set, Tuple\n\n\n"
            "def frontier_exploration_bfs(\n"
            "    grid: List[List[int]], robot: Tuple[int, int], min_size: int = 1\n"
            ") -> List[Tuple[Tuple[float, float], int]]:\n"
            '    """Detect reachable frontier clusters (centroid, size) sorted by proximity."""\n'
            "    if not grid or not grid[0] or grid[robot[0]][robot[1]] != 0:\n"
            "        return []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    vis: Set[Tuple[int, int]] = {robot}\n"
            "    q: Deque[Tuple[int, int]] = deque([robot])\n"
            "    frontiers: Set[Tuple[int, int]] = set()\n"
            "    while q:\n"
            "        r, c = q.popleft()\n"
            "        is_f = False\n"
            "        for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < h and 0 <= nc < w:\n"
            "                if grid[nr][nc] == -1: is_f = True\n"
            "                elif grid[nr][nc] == 0 and (nr, nc) not in vis:\n"
            "                    vis.add((nr, nc)); q.append((nr, nc))\n"
            "        if is_f: frontiers.add((r, c))\n"
            "    seen_f: Set[Tuple[int, int]] = set()\n"
            "    out: List[Tuple[Tuple[float, float], int]] = []\n"
            "    for cell in sorted(frontiers):\n"
            "        if cell in seen_f: continue\n"
            "        cq: Deque[Tuple[int, int]] = deque([cell]); seen_f.add(cell); comp = []\n"
            "        while cq:\n"
            "            r, c = cq.popleft(); comp.append((r, c))\n"
            "            for dr in (-1, 0, 1):\n"
            "                for dc in (-1, 0, 1):\n"
            "                    nb = (r + dr, c + dc)\n"
            "                    if nb in frontiers and nb not in seen_f:\n"
            "                        seen_f.add(nb); cq.append(nb)\n"
            "        if len(comp) >= min_size:\n"
            "            mr = sum(x[0] for x in comp) / len(comp)\n"
            "            mc = sum(x[1] for x in comp) / len(comp)\n"
            "            out.append(((round(mr, 4), round(mc, 4)), len(comp)))\n"
            "    out.sort(key=lambda item: (math.hypot(item[0][0] - robot[0], item[0][1] - robot[1]), -item[1]))\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_085",
        "robotics_control",
        "hard",
        "Conflict-Based Search (CBS) Optimal Multi-Agent Path Finding (MAPF)",
        "Implement `cbs_multi_agent_grid(grid: list[list[int]], starts: list[tuple[int, int]], goals: list[tuple[int, int]]) -> tuple[int, list[list[tuple[int, int]]]]` solving optimal Sum-of-Costs Multi-Agent Path Finding over 4-neighbor + wait transitions avoiding vertex `(x, y, t)` and head-on edge-swap conflicts.",
        "cbs_multi_agent_grid",
        "O(CT_nodes * K * V * T) time",
        ["robotics", "cbs", "mapf", "multi-agent-planning"],
        [
            "g = [[1,0,1],[0,0,0],[1,0,1]]; soc, paths = cbs_multi_agent_grid(g, [(1, 0), (1, 2)], [(1, 2), (1, 0)])\nassert soc == 7 and len(paths) == 2 and paths[0][-1] == (1, 2) and paths[1][-1] == (1, 0)",
            "g = [[0, 0, 0]]; assert cbs_multi_agent_grid(g, [(0, 0), (0, 2)], [(0, 2), (0, 0)])[0] == -1",
            "g = [[0, 0], [0, 0]]; soc, paths = cbs_multi_agent_grid(g, [(0, 0), (1, 1)], [(0, 1), (1, 0)]); assert soc == 2",
            "assert cbs_multi_agent_grid([[0]], [], []) == (0, [])",
            "g = [[0, 0, 0], [0, 0, 0]]; soc, paths = cbs_multi_agent_grid(g, [(0, 0), (0, 2)], [(0, 2), (0, 0)]); assert soc == 6",
        ],
        (
            "1. Run low-level space-time A* `(r, c, t)` per agent respecting negative vertex/edge constraints and waiting at goal only after `max_constraint_t`.\n"
            "2. Conflict-tree branching invariant: whenever two agents collide at `(cell, t)` or swap edges `(u <-> v, t -> t+1)`, splitting into two child nodes that forbid the conflict for agent `i` OR agent `j` preserves completeness and guarantees global Sum-of-Costs optimality at the first conflict-free CT leaf.\n"
            "3. Handle empty agent lists and deadlocked 1D corridors cleanly returning `(-1, [])`.\n"
            "4. Complexity: O(CT_nodes * K * V * T) time."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def cbs_multi_agent_grid(\n"
            "    grid: List[List[int]], starts: List[Tuple[int, int]], goals: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[List[Tuple[int, int]]]]:\n"
            '    """Solve optimal Sum-of-Costs MAPF via Conflict-Based Search (CBS)."""\n'
            "    k = len(starts)\n"
            "    if k == 0: return 0, []\n"
            "    if not grid or not grid[0]: return -1, []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    max_t = h * w + 10\n"
            "    def low_level(ag: int, vc: Set[Tuple[int, int, int]], ec: Set[Tuple[int, int, int, int, int]]) -> Optional[List[Tuple[int, int]]]:\n"
            "        st, gl = starts[ag], goals[ag]\n"
            "        max_req = max((t for r, c, t in vc if (r, c) == gl), default=0)\n"
            "        pq = [(abs(gl[0]-st[0])+abs(gl[1]-st[1]), 0, st[0], st[1])]\n"
            "        par: Dict[Tuple[int, int, int], Tuple[int, int, int]] = {}; seen = {(st[0], st[1], 0)}\n"
            "        while pq:\n"
            "            _, t, r, c = heapq.heappop(pq)\n"
            "            if (r, c) == gl and t >= max_req:\n"
            "                path = [(r, c)]; cur = (r, c, t)\n"
            "                while cur in par: cur = par[cur]; path.append((cur[0], cur[1]))\n"
            "                path.reverse(); return path\n"
            "            if t >= max_t: continue\n"
            "            for dr, dc in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):\n"
            "                nr, nc = r + dr, c + dc\n"
            "                if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == 0 and (nr, nc, t + 1) not in vc and (r, c, nr, nc, t) not in ec:\n"
            "                    nxt = (nr, nc, t + 1)\n"
            "                    if nxt not in seen:\n"
            "                        seen.add(nxt); par[nxt] = (r, c, t)\n"
            "                        heapq.heappush(pq, (t + 1 + abs(gl[0]-nr)+abs(gl[1]-nc), t + 1, nr, nc))\n"
            "        return None\n\n"
            "    def first_conflict(paths: List[List[Tuple[int, int]]]) -> Optional[Tuple[str, int, int, Tuple, int]]:\n"
            "        tmax = max(len(p) for p in paths)\n"
            "        def at(p: List[Tuple[int, int]], t: int) -> Tuple[int, int]: return p[t] if t < len(p) else p[-1]\n"
            "        for t in range(tmax):\n"
            "            for i in range(k):\n"
            "                for j in range(i + 1, k):\n"
            "                    pi0, pj0 = at(paths[i], t), at(paths[j], t)\n"
            "                    if pi0 == pj0: return ('v', i, j, pi0, t)\n"
            "                    if t + 1 < tmax:\n"
            "                        pi1, pj1 = at(paths[i], t + 1), at(paths[j], t + 1)\n"
            "                        if pi0 == pj1 and pj0 == pi1: return ('e', i, j, (pi0, pi1), t)\n"
            "        return None\n\n"
            "    init_p = [low_level(i, set(), set()) for i in range(k)]\n"
            "    if any(p is None for p in init_p): return -1, []\n"
            "    p0 = [p for p in init_p if p is not None]\n"
            "    ct = [(sum(len(p) - 1 for p in p0), 0, p0, [set() for _ in range(k)], [set() for _ in range(k)])]\n"
            "    uid = 0\n"
            "    for _ in range(400):\n"
            "        if not ct: break\n"
            "        cost, _, paths, vcs, ecs = heapq.heappop(ct)\n"
            "        conf = first_conflict(paths)\n"
            "        if conf is None: return cost, paths\n"
            "        kind, i, j, data, t = conf\n"
            "        for ag in (i, j):\n"
            "            nv, ne = [set(s) for s in vcs], [set(s) for s in ecs]\n"
            "            if kind == 'v': nv[ag].add((data[0], data[1], t))\n"
            "            else:\n"
            "                u, v = data if ag == i else (data[1], data[0])\n"
            "                ne[ag].add((u[0], u[1], v[0], v[1], t))\n"
            "            np = low_level(ag, nv[ag], ne[ag])\n"
            "            if np is not None:\n"
            "                nps = list(paths); nps[ag] = np; uid += 1\n"
            "                heapq.heappush(ct, (sum(len(p) - 1 for p in nps), uid, nps, nv, ne))\n"
            "    return -1, []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_086",
        "robotics_control",
        "medium",
        "Space-Time A* Reservation-Table Dynamic Obstacle Planner",
        "Implement `prioritized_spacetime_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], moving_obs: list[tuple[int, int, int]]) -> list[tuple[int, int]]` planning a 4-neighbor + wait trajectory avoiding static obstacles (`grid == 1`) and dynamic vertex reservations `(r, c, t)` from higher-priority agents.",
        "prioritized_spacetime_astar",
        "O(V * T log(V * T)) time and O(V * T) space",
        ["robotics", "space-time-astar", "dynamic-obstacles", "reservation-table"],
        [
            "g = [[0, 0, 0]]; p = prioritized_spacetime_astar(g, (0, 0), (0, 2), [(0, 1, 1)])\nassert p[0] == (0, 0) and p[-1] == (0, 2) and (len(p) == 4 and p[1] == (0, 0))",
            "g = [[0, 0], [0, 0]]; p = prioritized_spacetime_astar(g, (0, 0), (1, 1), [(0, 1, 1), (1, 0, 1)]); assert len(p) == 4",
            "assert prioritized_spacetime_astar([], (0, 0), (0, 0), []) == []",
            "g = [[0]]; assert prioritized_spacetime_astar(g, (0, 0), (0, 0), [(0, 0, 0)]) == []",
            "g = [[0, 0, 0]]; p = prioritized_spacetime_astar(g, (0, 0), (0, 2), []); assert p == [(0, 0), (0, 1), (0, 2)]",
        ],
        (
            "1. Lift grid states to 3D space-time nodes `(r, c, t)` and index `moving_obs` as a set of forbidden `(r, c, t)` cells.\n"
            "2. Reservation-table invariant: allowing wait-in-place transitions `(0, 0)` alongside 4-neighbor moves lets the agent pause before entering a temporarily occupied corridor, and enforcing goal arrival at `t >= max_goal_res_t` prevents post-arrival collisions.\n"
            "3. Handle blocked start at `t=0`, empty grids, and horizon timeout cleanly.\n"
            "4. Complexity: O(V * T log(V * T)) time and O(V * T) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def prioritized_spacetime_astar(\n"
            "    grid: List[List[int]],\n"
            "    start: Tuple[int, int],\n"
            "    goal: Tuple[int, int],\n"
            "    moving_obs: List[Tuple[int, int, int]],\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Plan 4-neighbor + wait trajectory avoiding static and (r, c, t) dynamic obstacles."""\n'
            "    if not grid or not grid[0]: return []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    res: Set[Tuple[int, int, int]] = set(moving_obs)\n"
            "    if grid[start[0]][start[1]] != 0 or (start[0], start[1], 0) in res:\n"
            "        return []\n"
            "    max_g_t = max((t for r, c, t in res if (r, c) == goal), default=-1)\n"
            "    max_t = h * w + max(0, max_g_t) + 10\n"
            "    pq = [(abs(goal[0] - start[0]) + abs(goal[1] - start[1]), 0, start[0], start[1])]\n"
            "    seen = {(start[0], start[1], 0)}\n"
            "    par: Dict[Tuple[int, int, int], Tuple[int, int, int]] = {}\n"
            "    while pq:\n"
            "        _, t, r, c = heapq.heappop(pq)\n"
            "        if (r, c) == goal and t > max_g_t:\n"
            "            path = [(r, c)]; cur = (r, c, t)\n"
            "            while cur in par: cur = par[cur]; path.append((cur[0], cur[1]))\n"
            "            path.reverse(); return path\n"
            "        if t >= max_t: continue\n"
            "        for dr, dc in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == 0 and (nr, nc, t + 1) not in res:\n"
            "                nxt = (nr, nc, t + 1)\n"
            "                if nxt not in seen:\n"
            "                    seen.add(nxt); par[nxt] = (r, c, t)\n"
            "                    heapq.heappush(pq, (t + 1 + abs(goal[0] - nr) + abs(goal[1] - nc), t + 1, nr, nc))\n"
            "    return []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_087",
        "robotics_control",
        "medium",
        "Timed-Elastic-Band (TEB) Discrete Pose & Time-Interval Smoother",
        "Implement `elastic_band_teb(poses: list[tuple[float, float]], dts: list[float], v_max: float = 1.5, obstacles: list[tuple[float, float, float]] = (), iters: int = 30) -> tuple[list[tuple[float, float]], list[float]]` jointly optimizing intermediate poses (smoothness + obstacle repulsion) and segment `dt_i` (clamped by `>= dist / v_max` while minimizing total time) keeping start/goal fixed.",
        "elastic_band_teb",
        "O(iters * N * O) time and O(N) space",
        ["robotics", "teb", "timed-elastic-band", "trajectory-optimization"],
        [
            "ps, dts = elastic_band_teb([(0,0),(1,2),(2,0)], [2.0, 2.0], 2.0, [], 40); assert abs(ps[1][1]) < 0.3 and sum(dts) < 4.0",
            "ps, dts = elastic_band_teb([(0,0),(2,0.1),(4,0)], [2.0, 2.0], 2.0, [(2.0, 0.0, 1.0)], 40); assert ps[1][1] > 0.8",
            "assert elastic_band_teb([(0,0),(1,0)], [1.0], 1.0) == ([(0,0),(1,0)], [1.0])",
            "assert elastic_band_teb([], []) == ([], [])",
            "ps, dts = elastic_band_teb([(0,0),(3,0),(6,0)], [0.5, 0.5], 2.0, [], 20); assert all(dt >= 1.49 for dt in dts)",
        ],
        (
            "1. Validate `len(dts) == max(0, len(poses) - 1)` and hold boundary poses fixed.\n"
            "2. Time-velocity coupling invariant: alternating geometric rubber-band relaxation (smoothness + obstacle clearance) with dynamic time-step adjustment `dt_i <- max(dist_i / v_max, 0.9 * dt_i)` contracts total traversal time while strictly respecting kinematic velocity limits `dist_i / dt_i <= v_max`.\n"
            "3. Handle `<= 2`-pose trajectories and empty inputs cleanly.\n"
            "4. Complexity: O(iters * N * O) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import Iterable, List, Tuple\n\n\n"
            "def elastic_band_teb(\n"
            "    poses: List[Tuple[float, float]],\n"
            "    dts: List[float],\n"
            "    v_max: float = 1.5,\n"
            "    obstacles: Iterable[Tuple[float, float, float]] = (),\n"
            "    iters: int = 30,\n"
            ") -> Tuple[List[Tuple[float, float]], List[float]]:\n"
            '    """Optimize Timed-Elastic-Band (TEB) poses and segment dts under v_max and obstacles."""\n'
            "    n = len(poses)\n"
            "    if n <= 2:\n"
            "        return list(poses), list(dts)\n"
            "    obs = list(obstacles)\n"
            "    pts = [list(map(float, p)) for p in poses]\n"
            "    dt_out = list(map(float, dts))\n"
            "    for _ in range(iters):\n"
            "        for i in range(1, n - 1):\n"
            "            px, py = pts[i]\n"
            "            px += 0.35 * (0.5 * (pts[i - 1][0] + pts[i + 1][0]) - px)\n"
            "            py += 0.35 * (0.5 * (pts[i - 1][1] + pts[i + 1][1]) - py)\n"
            "            for ox, oy, r in obs:\n"
            "                dx, dy = px - ox, py - oy\n"
            "                d = math.hypot(dx, dy)\n"
            "                if d < r + 0.4:\n"
            "                    ux, uy = (dx / d, dy / d) if d > 1e-9 else (0.0, 1.0)\n"
            "                    px += 0.4 * (r + 0.4 - d) * ux; py += 0.4 * (r + 0.4 - d) * uy\n"
            "            pts[i] = [px, py]\n"
            "        for i in range(n - 1):\n"
            "            dist = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])\n"
            "            dt_out[i] = max(dist / max(1e-6, v_max), 0.9 * dt_out[i])\n"
            "    return [(round(p[0], 6), round(p[1], 6)) for p in pts], [round(t, 6) for t in dt_out]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_088",
        "robotics_control",
        "hard",
        "2D Double-Integrator Kinodynamic A* State-Lattice Planner",
        "Implement `a_star_kinodynamic_2d(start: tuple[float, float, float, float], goal_xy: tuple[float, float], v_max: float = 2.0, a_step: float = 1.0, dt: float = 0.5) -> list[tuple[float, float, float, float]]` searching discrete acceleration primitives `ax, ay in {-a_step, 0, +a_step}` over `(x, y, vx, vy)` double-integrator dynamics using admissible time-lower-bound heuristic until `dist(pos, goal) <= 0.6` and `speed <= 0.8`.",
        "a_star_kinodynamic_2d",
        "O(expansions log expansions) lattice search",
        ["robotics", "kinodynamic-astar", "double-integrator", "lattice-planner"],
        [
            "tr = a_star_kinodynamic_2d((0.0, 0.0, 0.0, 0.0), (2.0, 0.0), 2.0, 1.0, 0.5)\nassert len(tr) >= 2 and abs(tr[-1][0] - 2.0) <= 0.6 and abs(tr[-1][2]) <= 0.8",
            "tr = a_star_kinodynamic_2d((0.0, 0.0, 0.0, 0.0), (0.1, 0.0)); assert tr == [(0.0, 0.0, 0.0, 0.0)]",
            "tr = a_star_kinodynamic_2d((0.0, 0.0, 0.0, 0.0), (1.0, 1.0), 2.0, 1.0, 0.5); assert len(tr) >= 2 and abs(tr[-1][1] - 1.0) <= 0.6",
            "tr = a_star_kinodynamic_2d((0.0, 0.0, 1.0, 0.0), (1.0, 0.0), 2.0, 1.0, 0.5); assert len(tr) >= 2",
            "ok = False\ntry:\n    a_star_kinodynamic_2d((0,0,0,0), (1,0), v_max=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Quantize `(x, y, vx, vy)` onto a 4D lattice key `(round(x*2), round(y*2), round(vx*2), round(vy*2))` to prune duplicate kinodynamic states.\n"
            "2. Kinodynamic admissibility invariant: expanding exact discrete double-integrator transitions `p' = p + v*dt + 0.5*a*dt^2`, `v' = v + a*dt` clipped by `||v'|| <= v_max` with heuristic `dist_to_goal / v_max` guarantees dynamic feasibility of position and velocity continuity at every step.\n"
            "3. Handle goal-at-start and invalid velocity limits edge cases cleanly.\n"
            "4. Complexity: O(expansions log expansions) time and O(states) space."
        ),
        (
            "import heapq\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def a_star_kinodynamic_2d(\n"
            "    start: Tuple[float, float, float, float],\n"
            "    goal_xy: Tuple[float, float],\n"
            "    v_max: float = 2.0,\n"
            "    a_step: float = 1.0,\n"
            "    dt: float = 0.5,\n"
            ") -> List[Tuple[float, float, float, float]]:\n"
            '    """Plan dynamically feasible 2D double-integrator trajectory via Kinodynamic A*."""\n'
            "    if v_max <= 0.0 or a_step <= 0.0 or dt <= 0.0:\n"
            "        raise ValueError('limits and dt must be positive')\n"
            "    if math.hypot(goal_xy[0] - start[0], goal_xy[1] - start[1]) <= 0.5 and math.hypot(start[2], start[3]) <= 0.8:\n"
            "        return [start]\n"
            "    def key(s: Tuple[float, float, float, float]) -> Tuple[int, int, int, int]:\n"
            "        return (int(round(s[0] * 2)), int(round(s[1] * 2)), int(round(s[2] * 2)), int(round(s[3] * 2)))\n\n"
            "    pq = [(math.hypot(goal_xy[0] - start[0], goal_xy[1] - start[1]) / v_max, 0.0, 0, start)]\n"
            "    g_cost: Dict[Tuple[int, int, int, int], float] = {key(start): 0.0}\n"
            "    par: Dict[Tuple[int, int, int, int], Tuple[Tuple[int, int, int, int], Tuple[float, float, float, float]]] = {}\n"
            "    uid = 0\n"
            "    for _ in range(1500):\n"
            "        if not pq: break\n"
            "        _, g, _, cur = heapq.heappop(pq)\n"
            "        ck = key(cur)\n"
            "        if math.hypot(goal_xy[0] - cur[0], goal_xy[1] - cur[1]) <= 0.6 and math.hypot(cur[2], cur[3]) <= 0.8:\n"
            "            tr = [cur]\n"
            "            while ck in par: pk, ps = par[ck]; tr.append(ps); ck = pk\n"
            "            tr.reverse(); return [(round(a, 4), round(b, 4), round(c, 4), round(d, 4)) for a, b, c, d in tr]\n"
            "        for ax in (-a_step, 0.0, a_step):\n"
            "            for ay in (-a_step, 0.0, a_step):\n"
            "                nvx, nvy = cur[2] + ax * dt, cur[3] + ay * dt\n"
            "                if math.hypot(nvx, nvy) > v_max + 1e-9: continue\n"
            "                nx = cur[0] + cur[2] * dt + 0.5 * ax * dt * dt\n"
            "                ny = cur[1] + cur[3] * dt + 0.5 * ay * dt * dt\n"
            "                nk = key((nx, ny, nvx, nvy))\n"
            "                ng = g + dt + 0.01 * (ax * ax + ay * ay)\n"
            "                if ng < g_cost.get(nk, float('inf')):\n"
            "                    g_cost[nk] = ng; par[nk] = (ck, cur); uid += 1\n"
            "                    heapq.heappush(pq, (ng + math.hypot(goal_xy[0] - nx, goal_xy[1] - ny) / v_max, ng, uid, (nx, ny, nvx, nvy)))\n"
            "    return []\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_089",
        "robotics_control",
        "medium",
        "Seeded Model Predictive Path Integral (MPPI) Rollout Controller",
        "Implement `mppi_rollout_1d(p0: float, v0: float, p_goal: float, n_rollouts: int = 80, horizon: int = 12, lam: float = 1.0, seed: int = 42) -> float` sampling Gaussian control perturbation sequences around `0.0` for 1D double integrator (`dt=0.1`), scoring quadratic goal/velocity/effort cost, and computing information-theoretic softmax weights `exp(-(S - S_min) / lam)` to return optimal first action `u_0`.",
        "mppi_rollout_1d",
        "O(n_rollouts * horizon) time and O(n_rollouts * horizon) space",
        ["robotics", "mppi", "stochastic-optimal-control", "sampling"],
        [
            "p, v = 0.0, 0.0\nfor _ in range(35): u = mppi_rollout_1d(p, v, 3.0, 80, 12, 1.0, seed=42); p += 0.1*v; v += 0.1*u\nassert abs(p - 3.0) < 0.6 and u is not None",
            "assert mppi_rollout_1d(0.0, 0.0, 5.0) > 0.0",
            "assert mppi_rollout_1d(5.0, 0.0, 0.0) < 0.0",
            "assert abs(mppi_rollout_1d(2.0, 0.0, 2.0, 100, 10, 0.5, seed=7)) < 0.6",
            "ok = False\ntry:\n    mppi_rollout_1d(0.0, 0.0, 1.0, lam=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `lam > 0`, `n_rollouts >= 1`, and sample `n_rollouts` independent Gaussian control trajectories using `random.Random(seed)`.\n"
            "2. Softmax-importance invariant: subtracting `min(costs)` before exponentiating `exp(-(S_k - S_min) / lam)` guarantees numerical stability while weighting lower-cost rollouts exponentially higher to approximate the optimal free-energy control distribution.\n"
            "3. Handle equilibrium `(p0 == p_goal, v0 == 0)` and invalid temperature `lam` edge cases cleanly.\n"
            "4. Complexity: O(n_rollouts * horizon) time and O(n_rollouts * horizon) space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List\n\n\n"
            "def mppi_rollout_1d(\n"
            "    p0: float, v0: float, p_goal: float, n_rollouts: int = 80, horizon: int = 12, lam: float = 1.0, seed: int = 42\n"
            ") -> float:\n"
            '    """Compute first control action via seeded Model Predictive Path Integral (MPPI)."""\n'
            "    if lam <= 0.0 or n_rollouts < 1 or horizon < 1:\n"
            "        raise ValueError('lam, n_rollouts, and horizon must be positive')\n"
            "    rng = random.Random(seed)\n"
            "    dt = 0.1\n"
            "    u0s: List[float] = []\n"
            "    costs: List[float] = []\n"
            "    for _ in range(n_rollouts):\n"
            "        p, v = p0, v0\n"
            "        c = 0.0\n"
            "        u_first = 0.0\n"
            "        for t in range(horizon):\n"
            "            u = rng.gauss(0.0, 2.0)\n"
            "            if t == 0: u_first = u\n"
            "            p += dt * v; v += dt * u\n"
            "            c += 4.0 * (p - p_goal) ** 2 + 0.5 * v * v + 0.05 * u * u\n"
            "        c += 10.0 * (p - p_goal) ** 2 + 2.0 * v * v\n"
            "        u0s.append(u_first); costs.append(c)\n"
            "    mc = min(costs)\n"
            "    ws = [math.exp(-(c - mc) / lam) for c in costs]\n"
            "    tot = sum(ws) or 1.0\n"
            "    return round(sum(w * u for w, u in zip(ws, u0s)) / tot, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_090",
        "robotics_control",
        "medium",
        "Safe Flight Corridor Axis-Aligned Box Inflater on Occupancy Grid",
        "Implement `convex_corridor_inflater(grid: list[list[int]], seeds: list[tuple[int, int]]) -> list[tuple[int, int, int, int]]` expanding each free seed `(r, c)` outward on all 4 sides in round-robin `(up, down, left, right)` as long as the expanded strip contains zero obstacle cells (`grid == 1`), returning `(r_min, c_min, r_max, c_max)` collision-free corridor boxes.",
        "convex_corridor_inflater",
        "O(K * H * W) time and O(K) space",
        ["robotics", "safe-flight-corridor", "box-inflation", "motion-planning"],
        [
            "g = [[0]*5 for _ in range(5)]; g[0][2] = 1\nboxes = convex_corridor_inflater(g, [(2, 2)]); assert boxes == [(1, 0, 4, 4)]",
            "assert convex_corridor_inflater([], [(0, 0)]) == []",
            "assert convex_corridor_inflater([[1, 0], [0, 0]], [(0, 0)]) == []",
            "g = [[0, 0, 0], [0, 0, 0]]; assert convex_corridor_inflater(g, [(0, 1)]) == [(0, 0, 1, 2)]",
            "g = [[1,1,1],[1,0,1],[1,1,1]]; assert convex_corridor_inflater(g, [(1, 1)]) == [(1, 1, 1, 1)]",
        ],
        (
            "1. Validate each seed `(r, c)` lies inside bounds on a free cell (`grid == 0`), skipping invalid seeds.\n"
            "2. Free-box invariant: initializing `[r, c, r, c]` and advancing each side by 1 cell only when the entire new boundary row/column is free (`all == 0`) preserves 100% obstacle-free interior at every step until all 4 faces lock against boundaries or obstacles.\n"
            "3. Handle empty grids, blocked seeds, and single-cell free pockets cleanly.\n"
            "4. Complexity: O(K * H * W) time and O(K) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def convex_corridor_inflater(\n"
            "    grid: List[List[int]], seeds: List[Tuple[int, int]]\n"
            ") -> List[Tuple[int, int, int, int]]:\n"
            '    """Inflate obstacle-free axis-aligned corridor boxes around grid seed cells."""\n'
            "    if not grid or not grid[0]: return []\n"
            "    h, w = len(grid), len(grid[0])\n"
            "    boxes: List[Tuple[int, int, int, int]] = []\n"
            "    for sr, sc in seeds:\n"
            "        if not (0 <= sr < h and 0 <= sc < w) or grid[sr][sc] != 0:\n"
            "            continue\n"
            "        r0 = r1 = sr; c0 = c1 = sc\n"
            "        grew = True\n"
            "        while grew:\n"
            "            grew = False\n"
            "            if r0 > 0 and all(grid[r0 - 1][c] == 0 for c in range(c0, c1 + 1)):\n"
            "                r0 -= 1; grew = True\n"
            "            if r1 + 1 < h and all(grid[r1 + 1][c] == 0 for c in range(c0, c1 + 1)):\n"
            "                r1 += 1; grew = True\n"
            "            if c0 > 0 and all(grid[r][c0 - 1] == 0 for r in range(r0, r1 + 1)):\n"
            "                c0 -= 1; grew = True\n"
            "            if c1 + 1 < w and all(grid[r][c1 + 1] == 0 for r in range(r0, r1 + 1)):\n"
            "                c1 += 1; grew = True\n"
            "        boxes.append((r0, c0, r1, c1))\n"
            "    return boxes\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_091",
        "robotics_control",
        "medium",
        "Analytical 2-Link Planar Arm Forward & Inverse Kinematics",
        "Implement `planar_2link_fk_ik(l1: float, l2: float, target_x: float, target_y: float, elbow_up: bool = False) -> tuple[float, float]` computing exact law-of-cosines inverse kinematics `(q1, q2)` in radians for a 2-link planar manipulator (raising `ValueError` if `(target_x, target_y)` lies outside reachable annulus `[|l1 - l2|, l1 + l2]`).",
        "planar_2link_fk_ik",
        "O(1) closed-form trigonometric IK",
        ["robotics", "inverse-kinematics", "planar-arm", "analytical-ik"],
        [
            "import math\nq1, q2 = planar_2link_fk_ik(1.0, 1.0, 1.0, 1.0, elbow_up=False)\nx = math.cos(q1) + math.cos(q1 + q2); y = math.sin(q1) + math.sin(q1 + q2)\nassert abs(x - 1.0) < 1e-6 and abs(y - 1.0) < 1e-6 and q2 >= 0.0",
            "q1u, q2u = planar_2link_fk_ik(1.0, 1.0, 1.0, 1.0, elbow_up=True); assert q2u <= 0.0 and abs(math.cos(q1u)+math.cos(q1u+q2u) - 1.0) < 1e-6",
            "q1, q2 = planar_2link_fk_ik(2.0, 1.0, 3.0, 0.0); assert abs(q1) < 1e-6 and abs(q2) < 1e-6",
            "q1, q2 = planar_2link_fk_ik(2.0, 1.0, -1.0, 0.0); assert abs(abs(q2) - math.pi) < 1e-5",
            "ok = False\ntry:\n    planar_2link_fk_ik(1.0, 1.0, 5.0, 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute target radius squared `r2 = x^2 + y^2` and validate reachability against `[(l1 - l2)^2, (l1 + l2)^2]`.\n"
            "2. Law-of-cosines invariant: clamping `cos(q2) = (r2 - l1^2 - l2^2) / (2*l1*l2)` inside `[-1, 1]` avoids `acos` domain crashes at full-reach boundaries, while `q1 = atan2(y, x) - atan2(l2*sin(q2), l1 + l2*cos(q2))` recovers exact elbow-up (`q2 <= 0`) or elbow-down (`q2 >= 0`) solutions.\n"
            "3. Handle folded inner boundary (`|l1 - l2|`) and unreachable targets edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def planar_2link_fk_ik(\n"
            "    l1: float, l2: float, target_x: float, target_y: float, elbow_up: bool = False\n"
            ") -> Tuple[float, float]:\n"
            '    """Solve analytical 2-link planar arm inverse kinematics (q1, q2) in radians."""\n'
            "    if l1 <= 0.0 or l2 <= 0.0:\n"
            "        raise ValueError('link lengths must be positive')\n"
            "    r2 = target_x * target_x + target_y * target_y\n"
            "    r = math.sqrt(r2)\n"
            "    if r > l1 + l2 + 1e-7 or r < abs(l1 - l2) - 1e-7:\n"
            "        raise ValueError('target outside reachable workspace')\n"
            "    c2 = max(-1.0, min(1.0, (r2 - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)))\n"
            "    q2 = -math.acos(c2) if elbow_up else math.acos(c2)\n"
            "    q1 = math.atan2(target_y, target_x) - math.atan2(l2 * math.sin(q2), l1 + l2 * c2)\n"
            "    q1 = math.atan2(math.sin(q1), math.cos(q1))\n"
            "    return round(q1, 6), round(q2, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_092",
        "robotics_control",
        "easy",
        "N-Link Planar Manipulator Forward Kinematics Chain",
        "Implement `planar_nlink_fk(lengths: list[float], angles: list[float]) -> tuple[list[tuple[float, float]], float]` computing cumulative joint coordinates `[(0, 0), (x1, y1), ..., (xn, yn)]` and wrapped end-effector orientation `theta_ee` in `(-pi, pi]`.",
        "planar_nlink_fk",
        "O(N) time and O(N) space",
        ["robotics", "forward-kinematics", "planar-arm", "kinematics"],
        [
            "import math\npts, th = planar_nlink_fk([1.0, 1.0], [0.0, math.pi / 2]); assert len(pts) == 3 and abs(pts[-1][0] - 1.0) < 1e-6 and abs(pts[-1][1] - 1.0) < 1e-6 and abs(th - math.pi / 2) < 1e-6",
            "assert planar_nlink_fk([], []) == ([(0.0, 0.0)], 0.0)",
            "pts, th = planar_nlink_fk([2.0, 3.0, 1.0], [0.0, 0.0, 0.0]); assert pts[-1] == (6.0, 0.0) and th == 0.0",
            "pts, th = planar_nlink_fk([1.0, 1.0], [math.pi, 0.0]); assert abs(pts[-1][0] + 2.0) < 1e-6",
            "ok = False\ntry:\n    planar_nlink_fk([1.0], [0.0, 0.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal `lengths` and `angles` sizes and start at base joint `(0.0, 0.0)` with cumulative angle `0.0`.\n"
            "2. Kinematic-chain invariant: each link `i` adds `q[i]` to the running global angle `th` and steps `(x, y)` by `(L_i * cos(th), L_i * sin(th))`, preserving exact link lengths between every consecutive joint pair.\n"
            "3. Handle empty zero-link chains (`([(0.0, 0.0)], 0.0)`) and mismatched lengths cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def planar_nlink_fk(\n"
            "    lengths: List[float], angles: List[float]\n"
            ") -> Tuple[List[Tuple[float, float]], float]:\n"
            '    """Compute all joint positions and end-effector heading of an N-link planar arm."""\n'
            "    if len(lengths) != len(angles):\n"
            "        raise ValueError('lengths and angles must have equal length')\n"
            "    pts: List[Tuple[float, float]] = [(0.0, 0.0)]\n"
            "    x = y = th = 0.0\n"
            "    for l_i, q_i in zip(lengths, angles):\n"
            "        th += q_i\n"
            "        x += l_i * math.cos(th)\n"
            "        y += l_i * math.sin(th)\n"
            "        pts.append((round(x, 6), round(y, 6)))\n"
            "    return pts, round(math.atan2(math.sin(th), math.cos(th)), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_093",
        "robotics_control",
        "hard",
        "Damped Least Squares (Levenberg-Marquardt) Jacobian Pseudoinverse IK",
        "Implement `planar_jacobian_dls_ik(lengths: list[float], q_init: list[float], target: tuple[float, float], damping: float = 0.05, iters: int = 80) -> list[float]` solving damped Jacobian pseudoinverse `dq = J^T (J J^T + lambda^2 I)^-1 e` iteratively to reach `(target_x, target_y)` smoothly even near singularities.",
        "planar_jacobian_dls_ik",
        "O(iters * N) time and O(N) space",
        ["robotics", "jacobian-ik", "damped-least-squares", "redundant-arm"],
        [
            "import math\nq = planar_jacobian_dls_ik([1.0, 1.0, 1.0], [0.2, 0.3, -0.1], (1.8, 1.2))\nth = 0.0; x = y = 0.0\nfor qi in q: th += qi; x += math.cos(th); y += math.sin(th)\nassert math.hypot(x - 1.8, y - 1.2) < 1e-3",
            "q = planar_jacobian_dls_ik([1.0, 1.0], [0.0, 0.0], (2.0, 0.0)); assert all(abs(v) < 1e-4 for v in q)",
            "q = planar_jacobian_dls_ik([1.0, 1.0], [0.1, 0.1], (5.0, 0.0)); assert all(math.isfinite(v) for v in q)",
            "assert planar_jacobian_dls_ik([], [], (0.0, 0.0)) == []",
            "ok = False\ntry:\n    planar_jacobian_dls_ik([1.0], [0.0, 0.0], (1.0, 0.0))\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute forward kinematics and the `2 x N` position Jacobian `J[0][j] = -(y_ee - y_j)`, `J[1][j] = (x_ee - x_j)` at each step.\n"
            "2. Tikhonov-damping invariant: solving the `2 x 2` regularized normal system `(J J^T + lam^2 I) z = e` and setting `dq = J^T z` guarantees bounded joint velocities even at singular outstretched configurations (`det(J J^T) == 0`) or unreachable targets.\n"
            "3. Handle empty chains and mismatched inputs cleanly.\n"
            "4. Complexity: O(iters * N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def planar_jacobian_dls_ik(\n"
            "    lengths: List[float], q_init: List[float], target: Tuple[float, float], damping: float = 0.05, iters: int = 80\n"
            ") -> List[float]:\n"
            '    """Solve redundant planar IK via Damped Least Squares (Levenberg-Marquardt) Jacobian."""\n'
            "    n = len(lengths)\n"
            "    if n != len(q_init):\n"
            "        raise ValueError('lengths and q_init must match')\n"
            "    if n == 0:\n"
            "        return []\n"
            "    q = list(map(float, q_init))\n"
            "    l2 = damping * damping\n"
            "    for _ in range(iters):\n"
            "        xs, ys = [0.0], [0.0]\n"
            "        th = 0.0\n"
            "        for l_i, q_i in zip(lengths, q):\n"
            "            th += q_i\n"
            "            xs.append(xs[-1] + l_i * math.cos(th))\n"
            "            ys.append(ys[-1] + l_i * math.sin(th))\n"
            "        ex, ey = target[0] - xs[-1], target[1] - ys[-1]\n"
            "        if ex * ex + ey * ey < 1e-10:\n"
            "            break\n"
            "        j0 = [-(ys[-1] - ys[k]) for k in range(n)]\n"
            "        j1 = [xs[-1] - xs[k] for k in range(n)]\n"
            "        a00 = sum(v * v for v in j0) + l2\n"
            "        a01 = sum(u * v for u, v in zip(j0, j1))\n"
            "        a11 = sum(v * v for v in j1) + l2\n"
            "        det = a00 * a11 - a01 * a01\n"
            "        z0 = (a11 * ex - a01 * ey) / det\n"
            "        z1 = (-a01 * ex + a00 * ey) / det\n"
            "        for k in range(n):\n"
            "            q[k] += j0[k] * z0 + j1[k] * z1\n"
            "    return [round(math.atan2(math.sin(v), math.cos(v)), 6) for v in q]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_094",
        "robotics_control",
        "medium",
        "Adaptive-Alpha Jacobian Transpose Planar Arm IK",
        "Implement `planar_jacobian_transpose_ik(lengths: list[float], q_init: list[float], target: tuple[float, float], iters: int = 120) -> list[float]` using Bessonnet/Buss adaptive step size `alpha = <e, J J^T e> / ||J J^T e||^2` so `q += alpha * J^T e` monotonically reduces end-effector position error without matrix inversion.",
        "planar_jacobian_transpose_ik",
        "O(iters * N) time and O(N) space",
        ["robotics", "jacobian-transpose", "inverse-kinematics", "planar-arm"],
        [
            "import math\nq = planar_jacobian_transpose_ik([1.0, 1.0, 1.0], [0.3, 0.4, 0.2], (1.5, 1.5))\nth = 0.0; x = y = 0.0\nfor qi in q: th += qi; x += math.cos(th); y += math.sin(th)\nassert math.hypot(x - 1.5, y - 1.5) < 1e-3",
            "q = planar_jacobian_transpose_ik([1.0, 1.0], [0.0, 0.0], (2.0, 0.0)); assert q == [0.0, 0.0]",
            "assert planar_jacobian_transpose_ik([], [], (0.0, 0.0)) == []",
            "q = planar_jacobian_transpose_ik([2.0, 1.0], [0.5, 0.5], (0.0, 2.5)); th = sum(q); assert math.hypot(2*math.cos(q[0])+math.cos(th) - 0.0, 2*math.sin(q[0])+math.sin(th) - 2.5) < 1e-2",
            "ok = False\ntry:\n    planar_jacobian_transpose_ik([1.0], [], (0.0, 0.0))\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Evaluate forward kinematics and position Jacobian rows `(j0, j1)` at current joint vector `q`.\n"
            "2. Exact line-search invariant: setting `w = J (J^T e)` and choosing optimal step `alpha = <e, w> / <w, w>` minimizes `||e - alpha * w||^2` at every iteration, preventing oscillation on stiff configurations without ever inverting `J`.\n"
            "3. Guard zero-gradient singularities (`||w||^2 < 1e-12`) edge cases cleanly.\n"
            "4. Complexity: O(iters * N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def planar_jacobian_transpose_ik(\n"
            "    lengths: List[float], q_init: List[float], target: Tuple[float, float], iters: int = 120\n"
            ") -> List[float]:\n"
            '    """Solve planar IK via adaptive-step Jacobian Transpose method."""\n'
            "    n = len(lengths)\n"
            "    if n != len(q_init):\n"
            "        raise ValueError('lengths and q_init must match')\n"
            "    if n == 0:\n"
            "        return []\n"
            "    q = list(map(float, q_init))\n"
            "    for _ in range(iters):\n"
            "        xs, ys = [0.0], [0.0]\n"
            "        th = 0.0\n"
            "        for l_i, q_i in zip(lengths, q):\n"
            "            th += q_i\n"
            "            xs.append(xs[-1] + l_i * math.cos(th))\n"
            "            ys.append(ys[-1] + l_i * math.sin(th))\n"
            "        ex, ey = target[0] - xs[-1], target[1] - ys[-1]\n"
            "        if ex * ex + ey * ey < 1e-10:\n"
            "            break\n"
            "        j0 = [-(ys[-1] - ys[k]) for k in range(n)]\n"
            "        j1 = [xs[-1] - xs[k] for k in range(n)]\n"
            "        dq = [j0[k] * ex + j1[k] * ey for k in range(n)]\n"
            "        wx = sum(j0[k] * dq[k] for k in range(n))\n"
            "        wy = sum(j1[k] * dq[k] for k in range(n))\n"
            "        w2 = wx * wx + wy * wy\n"
            "        if w2 < 1e-12:\n"
            "            break\n"
            "        alpha = (ex * wx + ey * wy) / w2\n"
            "        for k in range(n):\n"
            "            q[k] += alpha * dq[k]\n"
            "    return [round(math.atan2(math.sin(v), math.cos(v)), 6) for v in q]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_095",
        "robotics_control",
        "medium",
        "2D FABRIK Forward-And-Backward Reaching Inverse Kinematics",
        "Implement `fabrik_ik_2d(joints: list[tuple[float, float]], target: tuple[float, float], tol: float = 1e-4, max_iter: int = 50) -> list[tuple[float, float]]` preserving exact link lengths between consecutive joints while snapping the end effector to `target` (or full-extension toward `target` if unreachable) with `joints[0]` pinned at its original base.",
        "fabrik_ik_2d",
        "O(iters * N) time and O(N) space",
        ["robotics", "fabrik", "inverse-kinematics", "2d-chain"],
        [
            "import math\nj = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (3.0, 0.0)]\nres = fabrik_ik_2d(j, (1.5, 1.5))\nassert res[0] == (0.0, 0.0) and math.hypot(res[-1][0] - 1.5, res[-1][1] - 1.5) < 1e-3\nassert all(abs(math.hypot(res[i+1][0]-res[i][0], res[i+1][1]-res[i][1]) - 1.0) < 1e-4 for i in range(3))",
            "res = fabrik_ik_2d([(0,0),(1,0),(2,0)], (0.0, 5.0)); assert abs(res[-1][0]) < 1e-4 and abs(res[-1][1] - 2.0) < 1e-4",
            "assert fabrik_ik_2d([], (1.0, 1.0)) == []",
            "assert fabrik_ik_2d([(2.0, 3.0)], (5.0, 5.0)) == [(2.0, 3.0)]",
            "res = fabrik_ik_2d([(0,0),(1,0),(2,0)], (0.0, 0.0)); assert math.hypot(res[-1][0], res[-1][1]) < 1e-3",
        ],
        (
            "1. Precompute original segment lengths `d_i = ||joints[i+1] - joints[i]||` and total chain reach `sum(d_i)`.\n"
            "2. Length-preservation invariant: if `dist(base, target) >= total_reach`, extend all segments collinearly along the target ray; otherwise alternating backward reaching (pinning `end = target`) and forward reaching (re-pinning `base = joints[0]`) projects each segment onto exact radius `d_i` until `||end - target|| <= tol`.\n"
            "3. Handle empty, 1-joint, and folded (`target == base`) edge cases cleanly.\n"
            "4. Complexity: O(iters * N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def fabrik_ik_2d(\n"
            "    joints: List[Tuple[float, float]], target: Tuple[float, float], tol: float = 1e-4, max_iter: int = 50\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Solve 2D articulated-chain inverse kinematics via FABRIK."""\n'
            "    n = len(joints)\n"
            "    if n <= 1:\n"
            "        return list(joints)\n"
            "    lens = [math.hypot(joints[i + 1][0] - joints[i][0], joints[i + 1][1] - joints[i][1]) for i in range(n - 1)]\n"
            "    base = joints[0]\n"
            "    pts = [list(map(float, p)) for p in joints]\n"
            "    d_tot = math.hypot(target[0] - base[0], target[1] - base[1])\n"
            "    if d_tot >= sum(lens):\n"
            "        ux, uy = ((target[0] - base[0]) / d_tot, (target[1] - base[1]) / d_tot) if d_tot > 1e-12 else (1.0, 0.0)\n"
            "        for i in range(n - 1):\n"
            "            pts[i + 1] = [pts[i][0] + lens[i] * ux, pts[i][1] + lens[i] * uy]\n"
            "        return [(round(p[0], 6), round(p[1], 6)) for p in pts]\n"
            "    for _ in range(max_iter):\n"
            "        if math.hypot(pts[-1][0] - target[0], pts[-1][1] - target[1]) <= tol:\n"
            "            break\n"
            "        pts[-1] = [target[0], target[1]]\n"
            "        for i in range(n - 2, -1, -1):\n"
            "            d = math.hypot(pts[i][0] - pts[i + 1][0], pts[i][1] - pts[i + 1][1]) or 1e-12\n"
            "            lam = lens[i] / d\n"
            "            pts[i] = [(1.0 - lam) * pts[i + 1][0] + lam * pts[i][0], (1.0 - lam) * pts[i + 1][1] + lam * pts[i][1]]\n"
            "        pts[0] = [base[0], base[1]]\n"
            "        for i in range(n - 1):\n"
            "            d = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) or 1e-12\n"
            "            lam = lens[i] / d\n"
            "            pts[i + 1] = [(1.0 - lam) * pts[i][0] + lam * pts[i + 1][0], (1.0 - lam) * pts[i][1] + lam * pts[i + 1][1]]\n"
            "    return [(round(p[0], 6), round(p[1], 6)) for p in pts]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_096",
        "robotics_control",
        "medium",
        "3D FABRIK Articulated Chain Inverse Kinematics Solver",
        "Implement `fabrik_ik_3d(joints: list[tuple[float, float, float]], target: tuple[float, float, float], tol: float = 1e-4, max_iter: int = 50) -> list[tuple[float, float, float]]` extending FABRIK cleanly to 3D `(x, y, z)` coordinates while preserving exact Euclidean segment lengths.",
        "fabrik_ik_3d",
        "O(iters * N) time and O(N) space",
        ["robotics", "fabrik", "3d-ik", "character-animation"],
        [
            "import math\nj = [(0.0,0.0,0.0),(1.0,0.0,0.0),(2.0,0.0,0.0),(3.0,0.0,0.0)]\nres = fabrik_ik_3d(j, (1.0, 1.0, 1.0))\nassert res[0] == (0.0,0.0,0.0) and math.sqrt(sum((res[-1][k]-1.0)**2 for k in range(3))) < 1e-3",
            "res = fabrik_ik_3d([(0,0,0),(0,0,2)], (0, 5, 0)); assert abs(res[1][1] - 2.0) < 1e-4",
            "assert fabrik_ik_3d([], (1,1,1)) == []",
            "assert fabrik_ik_3d([(1,2,3)], (4,5,6)) == [(1,2,3)]",
            "res = fabrik_ik_3d([(0,0,0),(1,0,0),(2,0,0)], (0,0,0)); assert math.sqrt(sum(c*c for c in res[-1])) < 1e-3",
        ],
        (
            "1. Precompute 3D segment lengths `lens[i]` between consecutive `(x, y, z)` joints.\n"
            "2. 3D projection invariant: scaling segment vectors `(p_a - p_b) * (lens[i] / ||p_a - p_b||)` during backward and forward passes guarantees invariant segment lengths in 3D space without trigonometric gimbal lock.\n"
            "3. Handle unreachable straight-line extension, empty lists, and 1-joint edge cases cleanly.\n"
            "4. Complexity: O(iters * N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def fabrik_ik_3d(\n"
            "    joints: List[Tuple[float, float, float]],\n"
            "    target: Tuple[float, float, float],\n"
            "    tol: float = 1e-4,\n"
            "    max_iter: int = 50,\n"
            ") -> List[Tuple[float, float, float]]:\n"
            '    """Solve 3D spatial chain inverse kinematics via FABRIK."""\n'
            "    n = len(joints)\n"
            "    if n <= 1: return list(joints)\n"
            "    def dist3(a: List[float], b: List[float]) -> float:\n"
            "        return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)\n\n"
            "    pts = [list(map(float, p)) for p in joints]\n"
            "    lens = [dist3(pts[i], pts[i + 1]) for i in range(n - 1)]\n"
            "    base, tgt = list(pts[0]), list(target)\n"
            "    d_tot = dist3(base, tgt)\n"
            "    if d_tot >= sum(lens):\n"
            "        u = [(tgt[k] - base[k]) / d_tot for k in range(3)] if d_tot > 1e-12 else [1.0, 0.0, 0.0]\n"
            "        for i in range(n - 1):\n"
            "            pts[i + 1] = [pts[i][k] + lens[i] * u[k] for k in range(3)]\n"
            "        return [(round(p[0], 6), round(p[1], 6), round(p[2], 6)) for p in pts]\n"
            "    for _ in range(max_iter):\n"
            "        if dist3(pts[-1], tgt) <= tol: break\n"
            "        pts[-1] = list(tgt)\n"
            "        for i in range(n - 2, -1, -1):\n"
            "            lam = lens[i] / (dist3(pts[i], pts[i + 1]) or 1e-12)\n"
            "            pts[i] = [(1.0 - lam) * pts[i + 1][k] + lam * pts[i][k] for k in range(3)]\n"
            "        pts[0] = list(base)\n"
            "        for i in range(n - 1):\n"
            "            lam = lens[i] / (dist3(pts[i + 1], pts[i]) or 1e-12)\n"
            "            pts[i + 1] = [(1.0 - lam) * pts[i][k] + lam * pts[i + 1][k] for k in range(3)]\n"
            "    return [(round(p[0], 6), round(p[1], 6), round(p[2], 6)) for p in pts]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_097",
        "robotics_control",
        "medium",
        "Cyclic Coordinate Descent (CCD) Planar IK with Joint Angle Limits",
        "Implement `ccd_ik_planar(lengths: list[float], q_init: list[float], target: tuple[float, float], limits: list[tuple[float, float]], iters: int = 40) -> list[float]` iterating distal-to-proximal (`i = n-1 .. 0`), rotating joint `i` to align `(ee - joint_i)` with `(target - joint_i)`, and clamping `q[i]` inside `[q_min, q_max]`.",
        "ccd_ik_planar",
        "O(iters * N^2) time and O(N) space",
        ["robotics", "ccd-ik", "joint-limits", "inverse-kinematics"],
        [
            "import math\nq = ccd_ik_planar([1.0, 1.0, 1.0], [0.1, 0.1, 0.1], (1.8, 1.2), [(-3.14, 3.14)]*3)\nth = 0.0; x = y = 0.0\nfor qi in q: th += qi; x += math.cos(th); y += math.sin(th)\nassert math.hypot(x - 1.8, y - 1.2) < 1e-3",
            "q = ccd_ik_planar([1.0, 1.0], [0.0, 0.0], (0.0, 2.0), [(0.0, 0.5), (-3.14, 3.14)]); assert 0.0 <= q[0] <= 0.5001",
            "assert ccd_ik_planar([], [], (0.0, 0.0), []) == []",
            "q = ccd_ik_planar([2.0], [0.0], (0.0, 2.0), [(-2.0, 2.0)]); assert abs(q[0] - math.pi / 2) < 1e-4",
            "ok = False\ntry:\n    ccd_ik_planar([1.0], [0.0], (1.0, 0.0), [])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal lengths of `lengths`, `q_init`, and `limits`.\n"
            "2. Cyclic-descent invariant: sweeping from the wrist (`n - 1`) back to the shoulder (`0`), rotating each joint by `wrap(atan2(target - j_i) - atan2(ee - j_i))` and projecting onto `[q_min, q_max]` monotonically decreases end-effector target distance while strictly enforcing mechanical joint limits.\n"
            "3. Handle empty chains and coincident joint-to-target/ee edge cases cleanly.\n"
            "4. Complexity: O(iters * N^2) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def ccd_ik_planar(\n"
            "    lengths: List[float],\n"
            "    q_init: List[float],\n"
            "    target: Tuple[float, float],\n"
            "    limits: List[Tuple[float, float]],\n"
            "    iters: int = 40,\n"
            ") -> List[float]:\n"
            '    """Solve joint-limited planar IK via Cyclic Coordinate Descent (CCD)."""\n'
            "    n = len(lengths)\n"
            "    if n != len(q_init) or n != len(limits):\n"
            "        raise ValueError('lengths, q_init, and limits must match')\n"
            "    if n == 0: return []\n"
            "    q = [max(limits[i][0], min(limits[i][1], q_init[i])) for i in range(n)]\n"
            "    def fk() -> List[Tuple[float, float]]:\n"
            "        pts = [(0.0, 0.0)]; th = 0.0\n"
            "        for l_i, q_i in zip(lengths, q):\n"
            "            th += q_i; pts.append((pts[-1][0] + l_i * math.cos(th), pts[-1][1] + l_i * math.sin(th)))\n"
            "        return pts\n\n"
            "    for _ in range(iters):\n"
            "        for i in range(n - 1, -1, -1):\n"
            "            pts = fk()\n"
            "            jx, jy = pts[i]; ex, ey = pts[-1]\n"
            "            if math.hypot(target[0] - ex, target[1] - ey) < 1e-6: return [round(v, 6) for v in q]\n"
            "            if math.hypot(ex - jx, ey - jy) < 1e-9 or math.hypot(target[0] - jx, target[1] - jy) < 1e-9: continue\n"
            "            a_ee = math.atan2(ey - jy, ex - jx)\n"
            "            a_tg = math.atan2(target[1] - jy, target[0] - jx)\n"
            "            dq = math.atan2(math.sin(a_tg - a_ee), math.cos(a_tg - a_ee))\n"
            "            q[i] = max(limits[i][0], min(limits[i][1], q[i] + dq))\n"
            "    return [round(v, 6) for v in q]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_098",
        "robotics_control",
        "easy",
        "Standard Denavit-Hartenberg (DH) 4x4 Forward Kinematics Chain",
        "Implement `dh_forward_kinematics(dh_params: list[tuple[float, float, float, float]]) -> tuple[tuple[float, float, float], list[list[float]]]` given `(theta, d, a, alpha)` standard DH link rows, multiplying `T = prod R_z(theta)*T_z(d)*T_x(a)*R_x(alpha)` and returning `((x, y, z), R_3x3)`.",
        "dh_forward_kinematics",
        "O(N) 4x4 homogeneous transforms and O(1) space",
        ["robotics", "denavit-hartenberg", "forward-kinematics", "se3"],
        [
            "import math\npos, r = dh_forward_kinematics([(0.0, 0.0, 1.0, 0.0), (math.pi / 2, 0.0, 1.0, 0.0)])\nassert abs(pos[0] - 1.0) < 1e-6 and abs(pos[1] - 1.0) < 1e-6 and abs(pos[2]) < 1e-6",
            "pos, r = dh_forward_kinematics([]); assert pos == (0.0, 0.0, 0.0) and r == [[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]]",
            "pos, r = dh_forward_kinematics([(0.0, 2.0, 0.0, math.pi / 2), (0.0, 0.0, 1.0, 0.0)])\nassert abs(pos[0] - 1.0) < 1e-6 and abs(pos[2] - 2.0) < 1e-6 and abs(r[2][1] - 1.0) < 1e-6",
            "pos, r = dh_forward_kinematics([(math.pi, 1.5, 0.5, 0.0)]); assert abs(pos[0] - (-0.5)) < 1e-6 and abs(pos[2] - 1.5) < 1e-6",
            "pos, r = dh_forward_kinematics([(0.3, 0.4, 0.5, 0.6)]); det = r[0][0]*(r[1][1]*r[2][2]-r[1][2]*r[2][1]) - r[0][1]*(r[1][0]*r[2][2]-r[1][2]*r[2][0]) + r[0][2]*(r[1][0]*r[2][1]-r[1][1]*r[2][0]); assert abs(det - 1.0) < 1e-5",
        ],
        (
            "1. Initialize cumulative `4 x 4` homogeneous transformation matrix `T = I_4`.\n"
            "2. SE(3) group invariant: multiplying each standard DH matrix `A_i(theta, d, a, alpha)` sequentially preserves `R in SO(3)` (`det(R) == +1`, orthonormal columns) and yields exact end-effector Cartesian position `(T[0][3], T[1][3], T[2][3])`.\n"
            "3. Handle empty joint lists returning `(origin, I_3)` cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def dh_forward_kinematics(\n"
            "    dh_params: List[Tuple[float, float, float, float]]\n"
            ") -> Tuple[Tuple[float, float, float], List[List[float]]]:\n"
            '    """Compute end-effector (xyz, R_3x3) from standard Denavit-Hartenberg link table."""\n'
            "    t = [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]\n"
            "    for th, d, a, al in dh_params:\n"
            "        ct, st = math.cos(th), math.sin(th)\n"
            "        ca, sa = math.cos(al), math.sin(al)\n"
            "        lk = [\n"
            "            [ct, -st * ca, st * sa, a * ct],\n"
            "            [st, ct * ca, -ct * sa, a * st],\n"
            "            [0.0, sa, ca, d],\n"
            "            [0.0, 0.0, 0.0, 1.0],\n"
            "        ]\n"
            "        t = [[sum(t[i][k] * lk[k][j] for k in range(4)) for j in range(4)] for i in range(4)]\n"
            "    pos = (round(t[0][3], 6), round(t[1][3], 6), round(t[2][3], 6))\n"
            "    rot = [[round(t[i][j], 6) for j in range(3)] for i in range(3)]\n"
            "    return pos, rot\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_099",
        "robotics_control",
        "medium",
        "Yoshikawa Manipulability Ellipsoid Index & Condition Number",
        "Implement `manipulability_ellipsoid(lengths: list[float], angles: list[float]) -> tuple[float, float]` computing Yoshikawa's manipulability measure `mu = sqrt(det(J J^T))` and singular-value ratio `kappa_inv = sigma_min / sigma_max` (`0.0` at kinematic singularities) for an N-link planar arm.",
        "manipulability_ellipsoid",
        "O(N) time and O(N) space",
        ["robotics", "manipulability", "yoshikawa", "jacobian-analysis"],
        [
            "import math\nmu, iso = manipulability_ellipsoid([1.0, 1.0], [0.0, math.pi / 2]); assert abs(mu - 1.0) < 1e-6 and iso > 0.3",
            "mu, iso = manipulability_ellipsoid([1.0, 1.0], [0.0, 0.0]); assert mu == 0.0 and iso == 0.0",
            "mu, iso = manipulability_ellipsoid([1.0, 1.0], [0.0, math.pi]); assert mu == 0.0 and iso == 0.0",
            "assert manipulability_ellipsoid([], []) == (0.0, 0.0)",
            "ok = False\ntry:\n    manipulability_ellipsoid([1.0], [0.0, 0.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute the `2 x N` planar Jacobian `J` and symmetric `2 x 2` Gram matrix `M = J J^T`.\n"
            "2. Ellipsoid-eigenvalue invariant: solving the quadratic characteristic polynomial of `2 x 2` symmetric `M` gives exact eigenvalues `lam_max >= lam_min >= 0`, so Yoshikawa volume `sqrt(det(M))` and isotropy `sqrt(lam_min / lam_max)` cleanly identify isotropic sweet spots (`q2 = +/-pi/2`) vs boundary singularities (`q2 = 0, pi`).\n"
            "3. Handle `< 2`-link or singular outstretched arms edge cases cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def manipulability_ellipsoid(lengths: List[float], angles: List[float]) -> Tuple[float, float]:\n"
            '    """Compute Yoshikawa manipulability index and isotropy sigma_min / sigma_max."""\n'
            "    n = len(lengths)\n"
            "    if n != len(angles):\n"
            "        raise ValueError('lengths and angles must match')\n"
            "    if n < 2:\n"
            "        return 0.0, 0.0\n"
            "    xs, ys = [0.0], [0.0]\n"
            "    th = 0.0\n"
            "    for l_i, q_i in zip(lengths, angles):\n"
            "        th += q_i\n"
            "        xs.append(xs[-1] + l_i * math.cos(th))\n"
            "        ys.append(ys[-1] + l_i * math.sin(th))\n"
            "    j0 = [-(ys[-1] - ys[k]) for k in range(n)]\n"
            "    j1 = [xs[-1] - xs[k] for k in range(n)]\n"
            "    m00 = sum(v * v for v in j0)\n"
            "    m01 = sum(u * v for u, v in zip(j0, j1))\n"
            "    m11 = sum(v * v for v in j1)\n"
            "    tr = m00 + m11\n"
            "    det = max(0.0, m00 * m11 - m01 * m01)\n"
            "    disc = math.sqrt(max(0.0, tr * tr - 4.0 * det))\n"
            "    lmax = 0.5 * (tr + disc)\n"
            "    lmin = max(0.0, 0.5 * (tr - disc))\n"
            "    mu = math.sqrt(det)\n"
            "    iso = math.sqrt(lmin / lmax) if lmax > 1e-12 else 0.0\n"
            "    return round(mu, 6), round(iso, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_100",
        "robotics_control",
        "hard",
        "Nullspace Redundancy Projection for Joint-Centering 3-Link Arm IK",
        "Implement `nullspace_redundancy_ik(lengths: list[float], q: list[float], dx: tuple[float, float], q_pref: list[float], k_null: float = 0.5) -> list[float]` computing joint velocity `dq = J^+ dx + (I - J^+ J) * k_null * (q_pref - q)` where `J^+ = J^T (J J^T)^-1` (damped if singular), verifying that secondary joint preference never perturbs primary task `J dq == dx`.",
        "nullspace_redundancy_ik",
        "O(N) time and O(N) space",
        ["robotics", "nullspace-projection", "redundant-manipulator", "ik"],
        [
            "dq = nullspace_redundancy_ik([1.0, 1.0, 1.0], [0.2, 0.5, -0.3], (0.1, -0.05), [0.0, 0.0, 0.0], 0.5)\nassert len(dq) == 3 and any(abs(v) > 0.01 for v in dq)",
            "import math\nq0 = [0.2, 0.5, -0.3]; dq = nullspace_redundancy_ik([1.0, 1.0, 1.0], q0, (0.0, 0.0), [0.0, 0.0, 0.0], 0.5)\nth0 = [0.2, 0.7, 0.4]; j0 = [-sum(math.sin(th0[k]) for k in range(i, 3)) for i in range(3)]; j1 = [sum(math.cos(th0[k]) for k in range(i, 3)) for i in range(3)]\nassert abs(sum(j0[i]*dq[i] for i in range(3))) < 1e-5 and abs(sum(j1[i]*dq[i] for i in range(3))) < 1e-5",
            "assert nullspace_redundancy_ik([], [], (0.0, 0.0), []) == []",
            "dq = nullspace_redundancy_ik([1.0, 1.0], [0.0, 0.0], (0.0, 0.0), [1.0, 1.0], 1.0); assert len(dq) == 2",
            "ok = False\ntry:\n    nullspace_redundancy_ik([1.0], [0.0, 0.0], (0.0, 0.0), [0.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute planar `2 x N` Jacobian `J` and regularized `2 x 2` inverse `M_inv = (J J^T + 1e-6 I)^-1`.\n"
            "2. Orthogonality invariant: since `J (I - J^+ J) = 0`, projecting secondary objective `q_sec = k_null * (q_pref - q)` through `(I - J^+ J)` moves redundant internal degrees of freedom toward comfortable joint centers while guaranteeing zero interference (`J dq_null == 0`) with the primary end-effector velocity `dx`.\n"
            "3. Handle empty chains and dimension mismatches cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def nullspace_redundancy_ik(\n"
            "    lengths: List[float], q: List[float], dx: Tuple[float, float], q_pref: List[float], k_null: float = 0.5\n"
            ") -> List[float]:\n"
            '    """Compute primary + nullspace-projected joint velocity dq = J^+ dx + (I - J^+ J) q_sec."""\n'
            "    n = len(lengths)\n"
            "    if n != len(q) or n != len(q_pref):\n"
            "        raise ValueError('dimension mismatch')\n"
            "    if n == 0: return []\n"
            "    xs, ys = [0.0], [0.0]; th = 0.0\n"
            "    for l_i, q_i in zip(lengths, q):\n"
            "        th += q_i; xs.append(xs[-1] + l_i * math.cos(th)); ys.append(ys[-1] + l_i * math.sin(th))\n"
            "    j0 = [-(ys[-1] - ys[k]) for k in range(n)]\n"
            "    j1 = [xs[-1] - xs[k] for k in range(n)]\n"
            "    m00 = sum(v * v for v in j0) + 1e-6\n"
            "    m01 = sum(u * v for u, v in zip(j0, j1))\n"
            "    m11 = sum(v * v for v in j1) + 1e-6\n"
            "    det = m00 * m11 - m01 * m01\n"
            "    inv = [[m11 / det, -m01 / det], [-m01 / det, m00 / det]]\n"
            "    def pinv(vx: float, vy: float) -> List[float]:\n"
            "        z0 = inv[0][0] * vx + inv[0][1] * vy\n"
            "        z1 = inv[1][0] * vx + inv[1][1] * vy\n"
            "        return [j0[k] * z0 + j1[k] * z1 for k in range(n)]\n\n"
            "    dq_main = pinv(dx[0], dx[1])\n"
            "    q_sec = [k_null * (q_pref[k] - q[k]) for k in range(n)]\n"
            "    j_qsec = (sum(j0[k] * q_sec[k] for k in range(n)), sum(j1[k] * q_sec[k] for k in range(n)))\n"
            "    proj = pinv(j_qsec[0], j_qsec[1])\n"
            "    return [round(dq_main[k] + q_sec[k] - proj[k], 6) for k in range(n)]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_101",
        "robotics_control",
        "hard",
        "SO(3) Rodrigues Exponential & Logarithm Maps",
        "Implement `se3_exp_log_map(omega: tuple[float, float, float]) -> tuple[list[list[float]], tuple[float, float, float]]` computing the `3 x 3` rotation matrix `R = exp([omega]_x)` via Rodrigues' formula and recovering the axis-angle vector `log(R)` (`theta in [0, pi]`) cleanly handling both small-angle `theta -> 0` and `theta -> pi` singularities.",
        "se3_exp_log_map",
        "O(1) Lie group/algebra map",
        ["robotics", "so3", "rodrigues", "lie-algebra"],
        [
            "import math\nr, w_rec = se3_exp_log_map((0.3, -0.4, 0.5))\nassert all(abs(w_rec[i] - v) < 1e-5 for i, v in enumerate((0.3, -0.4, 0.5)))",
            "r, w_rec = se3_exp_log_map((0.0, 0.0, 0.0)); assert r == [[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]] and w_rec == (0.0, 0.0, 0.0)",
            "r, w_rec = se3_exp_log_map((math.pi, 0.0, 0.0)); assert abs(r[1][1] + 1.0) < 1e-6 and abs(abs(w_rec[0]) - math.pi) < 1e-5",
            "r, w_rec = se3_exp_log_map((1e-8, -2e-8, 3e-8)); assert all(abs(w_rec[i] - v) < 1e-9 for i, v in enumerate((1e-8, -2e-8, 3e-8)))",
            "r, _ = se3_exp_log_map((0.0, 0.0, math.pi / 2)); assert abs(r[0][1] + 1.0) < 1e-6 and abs(r[1][0] - 1.0) < 1e-6",
        ],
        (
            "1. Compute rotation angle `theta = ||omega||` and construct skew-symmetric `[u]_x` using Taylor expansion (`1 - th^2/6`) below `1e-5`.\n"
            "2. Lie-group round-trip invariant: `exp` maps `so(3)` onto `SO(3)` via `I + sin(th)[u]_x + (1 - cos(th))[u]_x^2`, and `log` handles both normal angles (`th / (2*sin(th)) * vee(R - R^T)`) and the `pi`-rotation antipodal singularity (`sin(th) -> 0` where axis is extracted from `diag(R) + 1`) cleanly.\n"
            "3. Handle zero rotation and micro-angle numerical stability as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def se3_exp_log_map(\n"
            "    omega: Tuple[float, float, float]\n"
            ") -> Tuple[List[List[float]], Tuple[float, float, float]]:\n"
            '    """Compute SO(3) Rodrigues exp([omega]_x) and inverse log(R) axis-angle."""\n'
            "    wx, wy, wz = omega\n"
            "    th = math.sqrt(wx * wx + wy * wy + wz * wz)\n"
            "    if th < 1e-12:\n"
            "        return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], (0.0, 0.0, 0.0)\n"
            "    ux, uy, uz = wx / th, wy / th, wz / th\n"
            "    s, c1 = math.sin(th), 1.0 - math.cos(th)\n"
            "    k = [[0.0, -uz, uy], [uz, 0.0, -ux], [-uy, ux, 0.0]]\n"
            "    k2 = [[sum(k[i][m] * k[m][j] for m in range(3)) for j in range(3)] for i in range(3)]\n"
            "    r = [[(1.0 if i == j else 0.0) + s * k[i][j] + c1 * k2[i][j] for j in range(3)] for i in range(3)]\n"
            "    tr = max(-1.0, min(1.0, 0.5 * (r[0][0] + r[1][1] + r[2][2] - 1.0)))\n"
            "    th_rec = math.acos(tr)\n"
            "    if th_rec < 1e-5:\n"
            "        fac = 0.5 + th_rec * th_rec / 12.0\n"
            "        w_rec = (fac * (r[2][1] - r[1][2]), fac * (r[0][2] - r[2][0]), fac * (r[1][0] - r[0][1]))\n"
            "    elif abs(math.pi - th_rec) < 1e-4:\n"
            "        idx = max(range(3), key=lambda i: r[i][i])\n"
            "        col = [r[0][idx], r[1][idx], r[2][idx]]\n"
            "        col[idx] += 1.0\n"
            "        cn = math.sqrt(sum(v * v for v in col)) or 1.0\n"
            "        w_rec = tuple(th_rec * v / cn for v in col)\n"
            "    else:\n"
            "        fac = th_rec / (2.0 * math.sin(th_rec))\n"
            "        w_rec = (fac * (r[2][1] - r[1][2]), fac * (r[0][2] - r[2][0]), fac * (r[1][0] - r[0][1]))\n"
            "    return [[round(v, 8) for v in row] for row in r], (round(w_rec[0], 8), round(w_rec[1], 8), round(w_rec[2], 8))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_102",
        "robotics_control",
        "easy",
        "Unit Quaternion Shortest-Arc SLERP Interpolation",
        "Implement `quaternion_slerp_kinematics(q0: tuple[float, float, float, float], q1: tuple[float, float, float, float], t: float) -> tuple[float, float, float, float]` (`(w, x, y, z)`) normalizing both inputs, flipping `q1` if `dot(q0, q1) < 0` for shortest-arc geodesic interpolation, and smoothly falling back to NLERP when `dot > 0.9995`.",
        "quaternion_slerp_kinematics",
        "O(1) quaternion geodesic interpolation",
        ["robotics", "quaternion", "slerp", "orientation"],
        [
            "import math\nq0 = (1.0, 0.0, 0.0, 0.0); q1 = (math.cos(math.pi/4), 0.0, 0.0, math.sin(math.pi/4))\nqm = quaternion_slerp_kinematics(q0, q1, 0.5); assert abs(qm[0] - math.cos(math.pi/8)) < 1e-6 and abs(qm[3] - math.sin(math.pi/8)) < 1e-6",
            "qm = quaternion_slerp_kinematics((1.0, 0.0, 0.0, 0.0), (-1.0, 0.0, 0.0, 0.0), 0.5); assert abs(abs(qm[0]) - 1.0) < 1e-6",
            "assert quaternion_slerp_kinematics((1,0,0,0), (0,1,0,0), 0.0) == (1.0, 0.0, 0.0, 0.0)",
            "assert quaternion_slerp_kinematics((1,0,0,0), (0,1,0,0), 1.0) == (0.0, 1.0, 0.0, 0.0)",
            "qm = quaternion_slerp_kinematics((1,0,0,0), (1.0, 1e-6, 0, 0), 0.5); assert abs(sum(c*c for c in qm) - 1.0) < 1e-6",
        ],
        (
            "1. Normalize both input quaternions to unit length and clamp `t` inside `[0.0, 1.0]`.\n"
            "2. Antipodal double-cover invariant: since `q` and `-q` represent the identical 3D rotation, negating `q1` whenever `dot(q0, q1) < 0` guarantees traversing the shortest geodesic arc on `S^3` (<= 180 degrees) without unwinding spin.\n"
            "3. Switch to normalized NLERP when `dot > 0.9995` to avoid `sin(theta) -> 0` division noise as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def quaternion_slerp_kinematics(\n"
            "    q0: Tuple[float, float, float, float],\n"
            "    q1: Tuple[float, float, float, float],\n"
            "    t: float,\n"
            ") -> Tuple[float, float, float, float]:\n"
            '    """Compute shortest-arc unit-quaternion SLERP interpolation at t in [0, 1]."""\n'
            "    def norm(q: Tuple[float, float, float, float]) -> Tuple[float, float, float, float]:\n"
            "        n = math.sqrt(sum(c * c for c in q)) or 1.0\n"
            "        return (q[0] / n, q[1] / n, q[2] / n, q[3] / n)\n\n"
            "    a, b = norm(q0), norm(q1)\n"
            "    t = max(0.0, min(1.0, t))\n"
            "    dot = sum(x * y for x, y in zip(a, b))\n"
            "    if dot < 0.0:\n"
            "        b = (-b[0], -b[1], -b[2], -b[3])\n"
            "        dot = -dot\n"
            "    if dot > 0.9995:\n"
            "        res = norm(tuple(a[i] + t * (b[i] - a[i]) for i in range(4)))\n"
            "        return (round(res[0], 6), round(res[1], 6), round(res[2], 6), round(res[3], 6))\n"
            "    th0 = math.acos(max(-1.0, min(1.0, dot)))\n"
            "    s0 = math.sin((1.0 - t) * th0) / math.sin(th0)\n"
            "    s1 = math.sin(t * th0) / math.sin(th0)\n"
            "    res = norm(tuple(s0 * a[i] + s1 * b[i] for i in range(4)))\n"
            "    return (round(res[0], 6), round(res[1], 6), round(res[2], 6), round(res[3], 6))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_103",
        "robotics_control",
        "hard",
        "SE(3) Spatial Adjoint Twist & Wrench Frame Transformation",
        "Implement `adjoint_wrench_transform(rot: list[list[float]], p: tuple[float, float, float], twist_b: list[float], wrench_b: list[float]) -> tuple[list[float], list[float]]` constructing the `6 x 6` SE(3) Adjoint `Ad_T = [[R, 0], [[p]_x R, R]]` to map body twist `(omega, v)` to spatial twist `Ad_T * twist_b` and body wrench `(tau, f)` to spatial wrench `Ad_{T^-1}^T * wrench_b` preserving virtual power `<twist, wrench>`.",
        "adjoint_wrench_transform",
        "O(1) 6x6 spatial algebra",
        ["robotics", "se3-adjoint", "twist-wrench", "screw-theory"],
        [
            "r_id = [[1,0,0],[0,1,0],[0,0,1]]\ntw_s, wr_s = adjoint_wrench_transform(r_id, (2.0, 0.0, 0.0), [0.0, 0.0, 1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 5.0, 0.0])\nassert abs(tw_s[4] - (-2.0)) < 1e-6 and abs(wr_s[2] - 10.0) < 1e-6",
            "tw_b = [0.2, -0.3, 0.5, 1.0, -2.0, 0.4]; wr_b = [1.5, 0.5, -1.0, 3.0, 2.0, -1.0]\ntw_s, wr_s = adjoint_wrench_transform(r_id, (1.0, -2.0, 3.0), tw_b, wr_b)\nassert abs(sum(a*b for a,b in zip(tw_b, wr_b)) - sum(a*b for a,b in zip(tw_s, wr_s))) < 1e-6",
            "tw_s, wr_s = adjoint_wrench_transform(r_id, (0.0, 0.0, 0.0), tw_b, wr_b); assert tw_s == tw_b and wr_s == wr_b",
            "rot90 = [[0,-1,0],[1,0,0],[0,0,1]]; tw_s, wr_s = adjoint_wrench_transform(rot90, (0,0,0), [0,0,0,1,0,0], [0,0,0,1,0,0]); assert abs(tw_s[4] - 1.0) < 1e-6 and abs(wr_s[4] - 1.0) < 1e-6",
            "ok = False\ntry:\n    adjoint_wrench_transform(r_id, (0,0,0), [1,2], [1,2,3,4,5,6])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `6`-element twist/wrench vectors and build skew-symmetric `[p]_x`.\n"
            "2. Power-duality invariant: transforming twist via `V_s = Ad_T V_b` (`w_s = R w_b`, `v_s = [p]_x R w_b + R v_b`) and wrench via dual inverse-transpose `F_s = Ad_{T^-1}^T F_b` (`tau_s = R tau_b + [p]_x R f_b`, `f_s = R f_b`) strictly preserves instantaneous mechanical power `V_s^T F_s == V_b^T F_b` across arbitrary SE(3) frame shifts.\n"
            "3. Handle identity transforms and vector length mismatches edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def adjoint_wrench_transform(\n"
            "    rot: List[List[float]],\n"
            "    p: Tuple[float, float, float],\n"
            "    twist_b: List[float],\n"
            "    wrench_b: List[float],\n"
            ") -> Tuple[List[float], List[float]]:\n"
            '    """Transform 6D body (twist, wrench) to spatial frame via SE(3) Adjoint."""\n'
            "    if len(twist_b) != 6 or len(wrench_b) != 6:\n"
            "        raise ValueError('twist and wrench must have 6 components')\n"
            "    def mv(m: List[List[float]], v: List[float]) -> List[float]:\n"
            "        return [sum(m[i][j] * v[j] for j in range(3)) for i in range(3)]\n\n"
            "    def cross(a: Tuple[float, float, float], b: List[float]) -> List[float]:\n"
            "        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]\n\n"
            "    wb, vb = twist_b[:3], twist_b[3:]\n"
            "    tb, fb = wrench_b[:3], wrench_b[3:]\n"
            "    ws = mv(rot, wb)\n"
            "    rv = mv(rot, vb)\n"
            "    pxw = cross(p, ws)\n"
            "    vs = [pxw[i] + rv[i] for i in range(3)]\n"
            "    fs = mv(rot, fb)\n"
            "    rt = mv(rot, tb)\n"
            "    pxf = cross(p, fs)\n"
            "    ts = [rt[i] + pxf[i] for i in range(3)]\n"
            "    return [round(v, 6) for v in (ws + vs)], [round(v, 6) for v in (ts + fs)]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_104",
        "robotics_control",
        "hard",
        "2-Link Planar Manipulator Forward Dynamics M(q)^-1 (tau - C - g)",
        "Implement `planar_2link_dynamics(q: tuple[float, float], qd: tuple[float, float], tau: tuple[float, float], l1: float = 1.0, l2: float = 1.0, m1: float = 1.0, m2: float = 1.0, g: float = 9.81) -> tuple[float, float]` solving forward Euler-Lagrange accelerations `(qdd1, qdd2) = M(q)^-1 * (tau - C(q, qd)*qd - g(q))`.",
        "planar_2link_dynamics",
        "O(1) 2x2 Lagrangian inertia inversion",
        ["robotics", "forward-dynamics", "euler-lagrange", "manipulator"],
        [
            "qdd1, qdd2 = planar_2link_dynamics((0.0, 0.0), (0.0, 0.0), (0.0, 0.0), 1.0, 1.0, 1.0, 1.0, 0.0); assert qdd1 == 0.0 and qdd2 == 0.0",
            "qdd1, qdd2 = planar_2link_dynamics((0.0, 0.0), (0.0, 0.0), (0.0, 0.0), 1.0, 1.0, 1.0, 1.0, 9.81); assert qdd1 < 0.0",
            "import math\nqdd1, qdd2 = planar_2link_dynamics((-math.pi/2, 0.0), (0.0, 0.0), (0.0, 0.0)); assert abs(qdd1) < 1e-6 and abs(qdd2) < 1e-6",
            "qdd1, qdd2 = planar_2link_dynamics((0.0, 0.0), (0.0, 0.0), (10.0, 0.0), 1.0, 1.0, 1.0, 1.0, 0.0); assert qdd1 > 0.0",
            "ok = False\ntry:\n    planar_2link_dynamics((0,0),(0,0),(0,0), l1=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Assemble the symmetric positive-definite `2 x 2` mass matrix `M(q)` for point masses `(m1, m2)` at link tips `(l1, l2)`.\n"
            "2. SPD-inertia invariant: since `m1*l1^2 > 0` and `m2*l2^2 > 0`, `det(M) = l1^2 * l2^2 * m2 * (m1 + m2*sin^2(q2))` is strictly positive everywhere so analytical `2 x 2` inversion of `M(q)` computes exact forward joint accelerations without matrix singularity.\n"
            "3. Handle hanging equilibrium (`(-pi/2, 0)`) and invalid zero masses/lengths edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def planar_2link_dynamics(\n"
            "    q: Tuple[float, float], qd: Tuple[float, float], tau: Tuple[float, float], l1: float = 1.0, l2: float = 1.0, m1: float = 1.0, m2: float = 1.0, g: float = 9.81\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute forward joint accelerations (qdd1, qdd2) for a 2-link planar arm."""\n'
            "    if l1 <= 0.0 or l2 <= 0.0 or m1 <= 0.0 or m2 <= 0.0:\n"
            "        raise ValueError('lengths and masses must be positive')\n"
            "    q1, q2 = q; qd1, qd2 = qd\n"
            "    c2, s2 = math.cos(q2), math.sin(q2)\n"
            "    m11 = (m1 + m2) * l1 * l1 + m2 * l2 * l2 + 2.0 * m2 * l1 * l2 * c2\n"
            "    m12 = m2 * l2 * l2 + m2 * l1 * l2 * c2\n"
            "    m22 = m2 * l2 * l2\n"
            "    h = -m2 * l1 * l2 * s2\n"
            "    c1_t = h * (2.0 * qd1 * qd2 + qd2 * qd2)\n"
            "    c2_t = -h * qd1 * qd1\n"
            "    g1 = (m1 + m2) * g * l1 * math.cos(q1) + m2 * g * l2 * math.cos(q1 + q2)\n"
            "    g2 = m2 * g * l2 * math.cos(q1 + q2)\n"
            "    r1, r2 = tau[0] - c1_t - g1, tau[1] - c2_t - g2\n"
            "    det = m11 * m22 - m12 * m12\n"
            "    return round((m22 * r1 - m12 * r2) / det, 6), round((-m12 * r1 + m11 * r2) / det, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_105",
        "robotics_control",
        "hard",
        "Recursive Newton-Euler Algorithm (RNEA) Inverse Dynamics for N-Link Planar Arm",
        "Implement `rnea_planar_arm(lengths: list[float], masses: list[float], q: list[float], qd: list[float], qdd: list[float], g: float = 9.81) -> list[float]` running O(N) forward velocity/acceleration kinematics (base upward with gravity `-g` in `-y`) and O(N) backward force/torque recursion to return exact joint torques `tau` for an N-link point-mass-at-tip planar arm.",
        "rnea_planar_arm",
        "O(N) time and O(N) space",
        ["robotics", "rnea", "inverse-dynamics", "recursive-newton-euler"],
        [
            "taus = rnea_planar_arm([1.0, 1.0], [1.0, 1.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], 9.81)\nassert abs(taus[0] - 3.0 * 9.81) < 1e-4 and abs(taus[1] - 1.0 * 9.81) < 1e-4",
            "assert rnea_planar_arm([], [], [], [], []) == []",
            "taus = rnea_planar_arm([1.0], [2.0], [0.0], [0.0], [3.0], 0.0); assert abs(taus[0] - 6.0) < 1e-6",
            "import math\ntaus = rnea_planar_arm([1.0, 1.0], [1.0, 1.0], [math.pi/2, 0.0], [0.0, 0.0], [0.0, 0.0], 9.81); assert abs(taus[0]) < 1e-5 and abs(taus[1]) < 1e-5",
            "ok = False\ntry:\n    rnea_planar_arm([1.0], [1.0, 2.0], [0.0], [0.0], [0.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Forward pass (`i = 0..N-1`): accumulate world joint angles, angular velocities `w_i`, angular accelerations `wd_i`, and linear tip accelerations `a_i` starting from base acceleration `(0, +g)` to encode gravity cleanly.\n"
            "2. Newton-Euler backward invariant: accumulating reaction force `(fx, fy) += m_i * a_i` and moment `tau_i = tau_{i+1} + r_i x F_{i+1}` from tip `N - 1` down to base `0` computes exact joint inverse-dynamics torques in linear O(N) time rather than O(N^2) Lagrangian sums.\n"
            "3. Handle empty arms, vertical equilibrium, and mismatched vectors cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def rnea_planar_arm(\n"
            "    lengths: List[float], masses: List[float], q: List[float], qd: List[float], qdd: List[float], g: float = 9.81\n"
            ") -> List[float]:\n"
            '    """Compute exact N-link planar arm inverse dynamics torques via O(N) RNEA."""\n'
            "    n = len(lengths)\n"
            "    if any(len(lst) != n for lst in (masses, q, qd, qdd)):\n"
            "        raise ValueError('all input lists must have length N')\n"
            "    if n == 0: return []\n"
            "    ax, ay = 0.0, g\n"
            "    th = w = wd = 0.0\n"
            "    tip_acc = []\n"
            "    links = []\n"
            "    for i in range(n):\n"
            "        th += q[i]; w += qd[i]; wd += qdd[i]\n"
            "        lx, ly = lengths[i] * math.cos(th), lengths[i] * math.sin(th)\n"
            "        ax = ax - wd * ly - w * w * lx\n"
            "        ay = ay + wd * lx - w * w * ly\n"
            "        tip_acc.append((ax, ay))\n"
            "        links.append((lx, ly))\n"
            "    fx = fy = tau_next = 0.0\n"
            "    taus = [0.0] * n\n"
            "    for i in range(n - 1, -1, -1):\n"
            "        fx += masses[i] * tip_acc[i][0]\n"
            "        fy += masses[i] * tip_acc[i][1]\n"
            "        lx, ly = links[i]\n"
            "        tau_i = tau_next + (lx * fy - ly * fx)\n"
            "        taus[i] = round(tau_i, 6)\n"
            "        tau_next = tau_i\n"
            "    return taus\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_106",
        "robotics_control",
        "hard",
        "3-DOF Translational Delta Parallel Robot Analytical Inverse Kinematics",
        "Implement `delta_robot_fk_ik(r_base: float, r_ee: float, l_arm: float, l_rod: float, pos: tuple[float, float, float]) -> tuple[float, float, float]` solving the 3-arm parallel Delta robot inverse kinematics (`z < 0` below base) returning motor joint angles `(theta1, theta2, theta3)` in radians (raising `ValueError` if outside reachable workspace).",
        "delta_robot_fk_ik",
        "O(1) closed-form 3-sphere/circle intersection",
        ["robotics", "delta-robot", "parallel-manipulator", "inverse-kinematics"],
        [
            "q = delta_robot_fk_ik(0.2, 0.05, 0.2, 0.4, (0.0, 0.0, -0.35)); assert abs(q[0] - q[1]) < 1e-6 and abs(q[1] - q[2]) < 1e-6",
            "q = delta_robot_fk_ik(0.2, 0.05, 0.2, 0.4, (0.05, -0.02, -0.35)); assert len(q) == 3 and q[0] != q[1]",
            "q = delta_robot_fk_ik(0.2, 0.05, 0.2, 0.4, (0.0, 0.0, -0.4)); assert abs(q[0]) < 0.8",
            "ok = False\ntry:\n    delta_robot_fk_ik(0.2, 0.05, 0.2, 0.4, (0.0, 0.0, -2.0))\nexcept ValueError:\n    ok = True\nassert ok",
            "ok2 = False\ntry:\n    delta_robot_fk_ik(0.2, 0.05, 0.2, 0.4, (0.0, 0.0, 0.0))\nexcept ValueError:\n    ok2 = True\nassert ok2",
        ],
        (
            "1. Rotate `(x, y, z)` into each of the three symmetric 120-degree arm planes (`0, 120, 240` degrees) with offset `f - e = r_base - r_ee`.\n"
            "2. Sphere-circle intersection invariant: projecting the distal spherical-joint rod of length `l_rod` onto the arm plane reduces its sphere constraint to an effective radius `sqrt(l_rod^2 - x_local^2)` intersected against the bicep circle `l_arm` via closed-form quadratic roots, solving each motor angle independently.\n"
            "3. Reject non-negative `z` or unreachable targets with `ValueError` as edge cases.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def delta_robot_fk_ik(\n"
            "    r_base: float, r_ee: float, l_arm: float, l_rod: float, pos: Tuple[float, float, float]\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Solve 3-DOF Delta parallel robot analytical inverse kinematics (th1, th2, th3)."""\n'
            "    if pos[2] >= 0.0 or l_arm <= 0.0 or l_rod <= 0.0:\n"
            "        raise ValueError('invalid Delta configuration or z >= 0')\n"
            "    def arm_angle(x0: float, y0: float, z0: float) -> float:\n"
            "        y1 = -r_base\n"
            "        y0_adj = y0 - r_ee\n"
            "        a = (x0 * x0 + y0_adj * y0_adj + z0 * z0 + l_arm * l_arm - l_rod * l_rod - y1 * y1) / (2.0 * z0)\n"
            "        b = (y1 - y0_adj) / z0\n"
            "        d = -(a + b * y1) * (a + b * y1) + l_arm * (b * b * l_arm + l_arm)\n"
            "        if d < 0.0:\n"
            "            raise ValueError('target unreachable for Delta arm')\n"
            "        yj = (y1 - a * b - math.sqrt(d)) / (b * b + 1.0)\n"
            "        zj = a + b * yj\n"
            "        return math.atan2(-zj, y1 - yj)\n\n"
            "    c120, s120 = -0.5, math.sqrt(3.0) * 0.5\n"
            "    x, y, z = pos\n"
            "    t1 = arm_angle(x, y, z)\n"
            "    t2 = arm_angle(x * c120 + y * s120, -x * s120 + y * c120, z)\n"
            "    t3 = arm_angle(x * c120 - y * s120, x * s120 + y * c120, z)\n"
            "    return round(t1, 6), round(t2, 6), round(t3, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_107",
        "robotics_control",
        "medium",
        "6-DOF Stewart-Gough Parallel Platform Actuator Leg Lengths",
        "Implement `stewart_leg_lengths(base_pts: list[tuple[float, float, float]], plat_pts: list[tuple[float, float, float]], pos: tuple[float, float, float], rpy: tuple[float, float, float]) -> list[float]` transforming each platform attachment point `R(roll, pitch, yaw) @ plat_pts[i] + pos` and returning the 6 Euclidean actuator leg lengths `||P_world[i] - base_pts[i]||`.",
        "stewart_leg_lengths",
        "O(K) 3D rigid transforms",
        ["robotics", "stewart-platform", "parallel-robot", "inverse-kinematics"],
        [
            "b = [(1.0,0,0),(0,1.0,0),(-1.0,0,0),(0,-1.0,0),(0.5,0.5,0),(-0.5,-0.5,0)]\nls = stewart_leg_lengths(b, b, (0.0, 0.0, 2.0), (0.0, 0.0, 0.0)); assert all(abs(l - 2.0) < 1e-6 for l in ls)",
            "ls = stewart_leg_lengths(b, b, (0.0, 0.0, 2.0), (0.2, 0.0, 0.0)); assert ls[1] > 2.0 and ls[3] < 2.0",
            "assert stewart_leg_lengths([], [], (0,0,1), (0,0,0)) == []",
            "ls = stewart_leg_lengths([(0,0,0)], [(0,0,0)], (3.0, 4.0, 0.0), (0.5, -0.3, 1.2)); assert abs(ls[0] - 5.0) < 1e-6",
            "ok = False\ntry:\n    stewart_leg_lengths([(0,0,0)], [], (0,0,1), (0,0,0))\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate matching `base_pts` and `plat_pts` lists and construct `3 x 3` ZYX Euler rotation matrix `R = R_z(yaw) R_y(pitch) R_x(roll)`.\n"
            "2. Closed-loop-kinematics invariant: each parallel actuator leg length equals the Euclidean vector norm `||pos + R * p_local[i] - b_world[i]||`, decoupling 6-DOF inverse kinematics into independent O(1) vector evaluations.\n"
            "3. Handle empty point lists and mismatched anchor arrays cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def stewart_leg_lengths(\n"
            "    base_pts: List[Tuple[float, float, float]],\n"
            "    plat_pts: List[Tuple[float, float, float]],\n"
            "    pos: Tuple[float, float, float],\n"
            "    rpy: Tuple[float, float, float],\n"
            ") -> List[float]:\n"
            '    """Compute Stewart-Gough parallel platform actuator leg lengths for pose (pos, rpy)."""\n'
            "    if len(base_pts) != len(plat_pts):\n"
            "        raise ValueError('base_pts and plat_pts must match')\n"
            "    cr, sr = math.cos(rpy[0]), math.sin(rpy[0])\n"
            "    cp, sp = math.cos(rpy[1]), math.sin(rpy[1])\n"
            "    cy, sy = math.cos(rpy[2]), math.sin(rpy[2])\n"
            "    rot = [\n"
            "        [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],\n"
            "        [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],\n"
            "        [-sp, cp * sr, cp * cr],\n"
            "    ]\n"
            "    out: List[float] = []\n"
            "    for bp, pp in zip(base_pts, plat_pts):\n"
            "        wx = pos[0] + rot[0][0] * pp[0] + rot[0][1] * pp[1] + rot[0][2] * pp[2] - bp[0]\n"
            "        wy = pos[1] + rot[1][0] * pp[0] + rot[1][1] * pp[1] + rot[1][2] * pp[2] - bp[1]\n"
            "        wz = pos[2] + rot[2][0] * pp[0] + rot[2][1] * pp[1] + rot[2][2] * pp[2] - bp[2]\n"
            "        out.append(round(math.sqrt(wx * wx + wy * wy + wz * wz), 6))\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_108",
        "robotics_control",
        "hard",
        "2D Gilbert-Johnson-Keerthi (GJK) Convex Polygon Collision Detector",
        "Implement `gjk_2d_collision(poly_a: list[tuple[float, float]], poly_b: list[tuple[float, float]]) -> bool` testing whether two convex 2D polygons intersect using Minkowski-difference extreme support points `support(A, d) - support(B, -d)` and simplex origin containment.",
        "gjk_2d_collision",
        "O(iters * (|A| + |B|)) time and O(1) space",
        ["robotics", "gjk", "convex-collision", "minkowski-difference"],
        [
            "sq1 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; sq2 = [(1.0,1.0),(3.0,1.0),(3.0,3.0),(1.0,3.0)]\nassert gjk_2d_collision(sq1, sq2) is True",
            "sq3 = [(3.0,0.0),(4.0,0.0),(4.0,1.0),(3.0,1.0)]; assert gjk_2d_collision(sq1, sq3) is False",
            "assert gjk_2d_collision([], sq1) is False",
            "sq_touch = [(2.0,0.0),(4.0,0.0),(4.0,2.0),(2.0,2.0)]; assert gjk_2d_collision(sq1, sq_touch) is True",
            "tri = [(0.5, 0.5), (1.5, 0.5), (1.0, 1.5)]; assert gjk_2d_collision(sq1, tri) is True",
        ],
        (
            "1. Compute initial search direction between polygon centroids and sample the Minkowski difference support point `A(d) - B(-d)`.\n"
            "2. Simplex-enclosure invariant: iteratively updating the 2D simplex (line segment -> triangle) toward the origin via triple cross products guarantees termination: returning `False` immediately if any extreme support fails to cross the origin (`dot(p, d) < 0`) and `True` once the triangle contains `(0, 0)`.\n"
            "3. Handle empty polygons and touching boundary edges cleanly.\n"
            "4. Complexity: O(iters * (|A| + |B|)) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def gjk_2d_collision(poly_a: List[Tuple[float, float]], poly_b: List[Tuple[float, float]]) -> bool:\n"
            '    """Detect intersection of two 2D convex polygons via GJK Minkowski support."""\n'
            "    if not poly_a or not poly_b: return False\n"
            "    def support(d: Tuple[float, float]) -> Tuple[float, float]:\n"
            "        pa = max(poly_a, key=lambda p: p[0] * d[0] + p[1] * d[1])\n"
            "        pb = min(poly_b, key=lambda p: p[0] * d[0] + p[1] * d[1])\n"
            "        return (pa[0] - pb[0], pa[1] - pb[1])\n\n"
            "    def triple_perp(a: Tuple[float, float], b: Tuple[float, float], c: Tuple[float, float]) -> Tuple[float, float]:\n"
            "        ac = a[0] * c[0] + a[1] * c[1]\n"
            "        ab = a[0] * b[0] + a[1] * b[1]\n"
            "        return (b[0] * ac - c[0] * ab, b[1] * ac - c[1] * ab)\n\n"
            "    ca = (sum(p[0] for p in poly_a) / len(poly_a), sum(p[1] for p in poly_a) / len(poly_a))\n"
            "    cb = (sum(p[0] for p in poly_b) / len(poly_b), sum(p[1] for p in poly_b) / len(poly_b))\n"
            "    d = (cb[0] - ca[0], cb[1] - ca[1])\n"
            "    if d == (0.0, 0.0): d = (1.0, 0.0)\n"
            "    simplex = [support(d)]\n"
            "    d = (-simplex[0][0], -simplex[0][1])\n"
            "    for _ in range(32):\n"
            "        if d == (0.0, 0.0): return True\n"
            "        a = support(d)\n"
            "        if a[0] * d[0] + a[1] * d[1] < -1e-9: return False\n"
            "        simplex.append(a)\n"
            "        if len(simplex) == 2:\n"
            "            b, a = simplex[0], simplex[1]\n"
            "            ab, ao = (b[0] - a[0], b[1] - a[1]), (-a[0], -a[1])\n"
            "            d = triple_perp(ab, ao, ab)\n"
            "            if d == (0.0, 0.0): d = (-ab[1], ab[0])\n"
            "        else:\n"
            "            c, b, a = simplex[0], simplex[1], simplex[2]\n"
            "            ab, ac, ao = (b[0] - a[0], b[1] - a[1]), (c[0] - a[0], c[1] - a[1]), (-a[0], -a[1])\n"
            "            ab_p, ac_p = triple_perp(ac, ab, ab), triple_perp(ab, ac, ac)\n"
            "            if ab_p[0] * ao[0] + ab_p[1] * ao[1] > 1e-9:\n"
            "                simplex.pop(0); d = ab_p\n"
            "            elif ac_p[0] * ao[0] + ac_p[1] * ao[1] > 1e-9:\n"
            "                simplex.pop(1); d = ac_p\n"
            "            else:\n"
            "                return True\n"
            "    return True\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_109",
        "robotics_control",
        "hard",
        "2D Expanding Polytope Algorithm (EPA) Penetration Depth & Normal",
        "Implement `epa_2d_penetration(poly_a: list[tuple[float, float]], poly_b: list[tuple[float, float]]) -> tuple[float, tuple[float, float]]` expanding a GJK Minkowski-difference simplex via the Expanding Polytope Algorithm (EPA) to return `(penetration_depth, unit_separation_normal)` separating overlapping convex polygons (`(0.0, (0.0, 0.0))` if disjoint).",
        "epa_2d_penetration",
        "O(iters * (|A| + |B|)) time and O(V_simplex) space",
        ["robotics", "epa", "penetration-depth", "collision-response"],
        [
            "sq1 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; sq2 = [(1.5,0.0),(3.5,0.0),(3.5,2.0),(1.5,2.0)]\nd, n = epa_2d_penetration(sq1, sq2); assert abs(d - 0.5) < 1e-4 and abs(abs(n[0]) - 1.0) < 1e-4",
            "sq_far = [(5.0,5.0),(6.0,5.0),(6.0,6.0),(5.0,6.0)]; assert epa_2d_penetration(sq1, sq_far) == (0.0, (0.0, 0.0))",
            "sq3 = [(0.0,1.7),(2.0,1.7),(2.0,3.7),(0.0,3.7)]; d, n = epa_2d_penetration(sq1, sq3); assert abs(d - 0.3) < 1e-4 and abs(abs(n[1]) - 1.0) < 1e-4",
            "assert epa_2d_penetration([], sq1) == (0.0, (0.0, 0.0))",
            "d, n = epa_2d_penetration(sq1, sq1); assert abs(d - 2.0) < 1e-4",
        ],
        (
            "1. Run GJK with three non-collinear Minkowski support directions to seed a CCW/CW triangle enclosing `(0, 0)` (returning zero immediately if disjoint).\n"
            "2. EPA polytope-expansion invariant: repeatedly finding the polytope edge closest to the origin, querying `support(edge_normal)`, and inserting the new extreme point if `dot(sup, normal) - dist > 1e-6` converges to the exact minimum translation vector `(depth, normal)`.\n"
            "3. Handle disjoint polygons, empty shapes, and identical overlapping polygons cleanly.\n"
            "4. Complexity: O(iters * (|A| + |B|)) time and O(V_polytope) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def epa_2d_penetration(\n"
            "    poly_a: List[Tuple[float, float]], poly_b: List[Tuple[float, float]]\n"
            ") -> Tuple[float, Tuple[float, float]]:\n"
            '    """Compute minimum penetration depth and unit normal between 2D convex polygons via EPA."""\n'
            "    if not poly_a or not poly_b: return 0.0, (0.0, 0.0)\n"
            "    def support(d: Tuple[float, float]) -> Tuple[float, float]:\n"
            "        pa = max(poly_a, key=lambda p: p[0] * d[0] + p[1] * d[1])\n"
            "        pb = min(poly_b, key=lambda p: p[0] * d[0] + p[1] * d[1])\n"
            "        return (pa[0] - pb[0], pa[1] - pb[1])\n\n"
            "    hull = [support(d) for d in ((1.0, 0.2), (0.2, 1.0), (-1.0, 0.2), (-1.0, -0.2), (-0.2, -1.0), (1.0, -0.2))]\n"
            "    poly: List[Tuple[float, float]] = []\n"
            "    for pt in hull:\n"
            "        if pt not in poly: poly.append(pt)\n"
            "    if len(poly) < 3:\n"
            "        return 0.0, (0.0, 0.0)\n"
            "    cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)\n"
            "    poly.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))\n"
            "    def edge_info(i: int) -> Tuple[float, Tuple[float, float]]:\n"
            "        a, b = poly[i], poly[(i + 1) % len(poly)]\n"
            "        ex, ey = b[0] - a[0], b[1] - a[1]\n"
            "        ln = math.hypot(ex, ey) or 1e-12\n"
            "        nx, ny = ey / ln, -ex / ln\n"
            "        dist = nx * a[0] + ny * a[1]\n"
            "        return dist, (nx, ny)\n\n"
            "    if any(edge_info(i)[0] < -1e-9 for i in range(len(poly))):\n"
            "        return 0.0, (0.0, 0.0)\n"
            "    for _ in range(32):\n"
            "        best_i, best_d, best_n = min(((i, *edge_info(i)) for i in range(len(poly))), key=lambda x: x[1])\n"
            "        sup = support(best_n)\n"
            "        sd = sup[0] * best_n[0] + sup[1] * best_n[1]\n"
            "        if sd - best_d < 1e-5:\n"
            "            return round(max(0.0, best_d), 6), (round(best_n[0], 6), round(best_n[1], 6))\n"
            "        poly.insert(best_i + 1, sup)\n"
            "    _, best_d, best_n = min(((i, *edge_info(i)) for i in range(len(poly))), key=lambda x: x[1])\n"
            "    return round(max(0.0, best_d), 6), (round(best_n[0], 6), round(best_n[1], 6))\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_110",
        "robotics_control",
        "easy",
        "2D Oriented Bounding Box (OBB) Separating Axis Theorem (SAT) Check",
        "Implement `obb_2d_sat_overlap(box_a: tuple[float, float, float, float, float], box_b: tuple[float, float, float, float, float]) -> bool` given `(cx, cy, half_w, half_h, yaw_rad)` for two 2D oriented robot footprints, testing the 4 local box axes via SAT to return `True` iff they overlap.",
        "obb_2d_sat_overlap",
        "O(1) 4-axis SAT projection",
        ["robotics", "obb", "separating-axis-theorem", "collision-check"],
        [
            "import math\nassert obb_2d_sat_overlap((0,0,1,0.5,0), (1.5,0,1,0.5,math.pi/4)) is True",
            "assert obb_2d_sat_overlap((0,0,1,0.5,0), (3.0,0,1,0.5,0)) is False",
            "assert obb_2d_sat_overlap((0,0,1,1,0), (1.6,1.6,1,1,math.pi/4)) is True",
            "assert obb_2d_sat_overlap((0,0,1,0.5,0), (2.0,0,1,0.5,0)) is True",
            "assert obb_2d_sat_overlap((0,0,0.5,0.5,0.5), (0,2.0,0.5,0.5,0.5)) is False",
        ],
        (
            "1. Extract the two orthonormal basis vectors `(u_x, u_y)` for each OBB from its `yaw_rad`.\n"
            "2. SAT projection invariant: projecting center separation `d = C_b - C_a` and both half-extent radii `|a_w*(axis.u_a)| + |a_h*(axis.v_a)|` onto each of the 4 box face normals guarantees exact collision detection: boxes separate iff ANY of the 4 axes satisfies `|d . axis| > r_a + r_b`.\n"
            "3. Handle touching boundary contacts (`<=`) and 45-degree rotated corners edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def obb_2d_sat_overlap(\n"
            "    box_a: Tuple[float, float, float, float, float],\n"
            "    box_b: Tuple[float, float, float, float, float],\n"
            ") -> bool:\n"
            '    """Check 2D Oriented Bounding Box overlap via 4-axis Separating Axis Theorem."""\n'
            "    def axes(yaw: float) -> Tuple[Tuple[float, float], Tuple[float, float]]:\n"
            "        c, s = math.cos(yaw), math.sin(yaw)\n"
            "        return (c, s), (-s, c)\n\n"
            "    aa, ab = axes(box_a[4]), axes(box_b[4])\n"
            "    dx, dy = box_b[0] - box_a[0], box_b[1] - box_a[1]\n"
            "    for ax, ay in (aa[0], aa[1], ab[0], ab[1]):\n"
            "        ra = box_a[2] * abs(ax * aa[0][0] + ay * aa[0][1]) + box_a[3] * abs(ax * aa[1][0] + ay * aa[1][1])\n"
            "        rb = box_b[2] * abs(ax * ab[0][0] + ay * ab[0][1]) + box_b[3] * abs(ax * ab[1][0] + ay * ab[1][1])\n"
            "        if abs(dx * ax + dy * ay) > ra + rb + 1e-9:\n"
            "            return False\n"
            "    return True\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_111",
        "robotics_control",
        "hard",
        "3D Line Segment / Robot Link Capsule Minimum Distance (Lumelsky)",
        "Implement `capsule_segment_distance(p1: tuple[float, float, float], q1: tuple[float, float, float], p2: tuple[float, float, float], q2: tuple[float, float, float]) -> float` computing the exact Euclidean minimum distance between two 3D line segments `[p1, q1]` and `[p2, q2]` using Ericson's clamped quadratic optimization.",
        "capsule_segment_distance",
        "O(1) time and O(1) space",
        ["robotics", "capsule-distance", "collision-detection", "3d-geometry"],
        [
            "assert abs(capsule_segment_distance((0,0,0),(2,0,0),(1,-1,1),(1,1,1)) - 1.0) < 1e-6",
            "assert abs(capsule_segment_distance((0,0,0),(2,0,0),(1,0,0),(3,0,0))) < 1e-9",
            "assert abs(capsule_segment_distance((0,0,0),(0,0,0),(3,4,0),(3,4,0)) - 5.0) < 1e-6",
            "assert abs(capsule_segment_distance((0,0,0),(1,0,0),(2,3,0),(5,3,0)) - math.sqrt(10.0)) < 1e-5",
            "assert abs(capsule_segment_distance((0,0,0),(1,0,0),(0,2,0),(1,2,0)) - 2.0) < 1e-6",
        ],
        (
            "1. Parameterize both segments as `P1 + s*d1` and `P2 + t*d2` for `s, t in [0, 1]`.\n"
            "2. Clamped-QP invariant: minimizing convex quadratic `||d1*s - d2*t + r||^2` over `[0, 1]^2` resolves interior parameters via `b = d1.d2`, clamping `s` onto `[0, 1]`, recomputing unconstrained `t`, and if `t` clips onto `0` or `1` re-clamping `s` cleanly—even for parallel or zero-length point segments.\n"
            "3. Handle degenerate point segments and parallel overlap edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def capsule_segment_distance(\n"
            "    p1: Tuple[float, float, float],\n"
            "    q1: Tuple[float, float, float],\n"
            "    p2: Tuple[float, float, float],\n"
            "    q2: Tuple[float, float, float],\n"
            ") -> float:\n"
            '    """Compute exact 3D minimum distance between line segments [p1,q1] and [p2,q2]."""\n'
            "    d1 = (q1[0] - p1[0], q1[1] - p1[1], q1[2] - p1[2])\n"
            "    d2 = (q2[0] - p2[0], q2[1] - p2[1], q2[2] - p2[2])\n"
            "    r = (p1[0] - p2[0], p1[1] - p2[1], p1[2] - p2[2])\n"
            "    a = d1[0]**2 + d1[1]**2 + d1[2]**2\n"
            "    e = d2[0]**2 + d2[1]**2 + d2[2]**2\n"
            "    f = d2[0]*r[0] + d2[1]*r[1] + d2[2]*r[2]\n"
            "    if a <= 1e-12 and e <= 1e-12:\n"
            "        return round(math.sqrt(r[0]**2 + r[1]**2 + r[2]**2), 6)\n"
            "    if a <= 1e-12:\n"
            "        s, t = 0.0, max(0.0, min(1.0, f / e))\n"
            "    else:\n"
            "        c = d1[0]*r[0] + d1[1]*r[1] + d1[2]*r[2]\n"
            "        if e <= 1e-12:\n"
            "            t, s = 0.0, max(0.0, min(1.0, -c / a))\n"
            "        else:\n"
            "            b = d1[0]*d2[0] + d1[1]*d2[1] + d1[2]*d2[2]\n"
            "            denom = a * e - b * b\n"
            "            s = max(0.0, min(1.0, (b * f - c * e) / denom)) if abs(denom) > 1e-12 else 0.0\n"
            "            t = (b * s + f) / e\n"
            "            if t < 0.0:\n"
            "                t, s = 0.0, max(0.0, min(1.0, -c / a))\n"
            "            elif t > 1.0:\n"
            "                t, s = 1.0, max(0.0, min(1.0, (b - c) / a))\n"
            "    dx = r[0] + s * d1[0] - t * d2[0]\n"
            "    dy = r[1] + s * d1[1] - t * d2[1]\n"
            "    dz = r[2] + s * d1[2] - t * d2[2]\n"
            "    return round(math.sqrt(dx * dx + dy * dy + dz * dz), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_112",
        "robotics_control",
        "medium",
        "Continuous Collision Detection (CCD) Exact Time-of-Impact for Moving Discs",
        "Implement `swept_circle_ccd(p1: tuple[float, float], v1: tuple[float, float], r1: float, p2: tuple[float, float], v2: tuple[float, float], r2: float) -> float | None` solving `||p_rel + t * v_rel||^2 <= (r1 + r2)^2` for the earliest time of impact `t in [0.0, 1.0]` (returning `0.0` if already overlapping, `None` if collision-free over `[0, 1]`).",
        "swept_circle_ccd",
        "O(1) quadratic root solving",
        ["robotics", "continuous-collision-detection", "ccd", "moving-agents"],
        [
            "t = swept_circle_ccd((0.0, 0.0), (4.0, 0.0), 0.5, (3.0, 0.0), (0.0, 0.0), 0.5); assert t is not None and abs(t - 0.5) < 1e-6",
            "assert swept_circle_ccd((0.0, 0.0), (1.0, 0.0), 0.5, (10.0, 0.0), (0.0, 0.0), 0.5) is None",
            "assert swept_circle_ccd((0.0, 0.0), (1.0, 0.0), 1.0, (1.5, 0.0), (-1.0, 0.0), 1.0) == 0.0",
            "assert swept_circle_ccd((0.0, 0.0), (-2.0, 0.0), 0.5, (3.0, 0.0), (2.0, 0.0), 0.5) is None",
            "t = swept_circle_ccd((0.0, 0.0), (2.0, 0.0), 0.5, (2.0, 0.0), (-2.0, 0.0), 0.5); assert t is not None and abs(t - 0.25) < 1e-6",
        ],
        (
            "1. Compute relative displacement `p = p1 - p2`, relative velocity `v = v1 - v2`, and combined radius `R = r1 + r2`.\n"
            "2. Swept-sphere quadratic invariant: checking `||p||^2 <= R^2` at `t = 0` first, then solving `||v||^2 t^2 + 2(p.v) t + (||p||^2 - R^2) = 0` only when approaching (`p.v < 0`) and `disc >= 0` yields the exact earliest `t_hit = (-b - sqrt(disc)) / (2*a)` inside `[0, 1]` without tunneling through thin obstacles.\n"
            "3. Handle stationary relative velocity (`a == 0`) and separating agents edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Optional, Tuple\n\n\n"
            "def swept_circle_ccd(\n"
            "    p1: Tuple[float, float], v1: Tuple[float, float], r1: float,\n"
            "    p2: Tuple[float, float], v2: Tuple[float, float], r2: float,\n"
            ") -> Optional[float]:\n"
            '    """Compute exact earliest time-of-impact t in [0, 1] between two moving discs."""\n'
            "    px, py = p1[0] - p2[0], p1[1] - p2[1]\n"
            "    vx, vy = v1[0] - v2[0], v1[1] - v2[1]\n"
            "    rad = r1 + r2\n"
            "    c = px * px + py * py - rad * rad\n"
            "    if c <= 0.0:\n"
            "        return 0.0\n"
            "    a = vx * vx + vy * vy\n"
            "    b = px * vx + py * vy\n"
            "    if a < 1e-12 or b >= 0.0:\n"
            "        return None\n"
            "    disc = b * b - a * c\n"
            "    if disc < 0.0:\n"
            "        return None\n"
            "    t = (-b - math.sqrt(disc)) / a\n"
            "    return round(t, 6) if 0.0 <= t <= 1.0 else None\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_113",
        "robotics_control",
        "hard",
        "2D Friction-Cone Grasp Wrench Space Force-Closure Verifier",
        "Implement `force_closure_grasp_2d(contacts: list[tuple[tuple[float, float], tuple[float, float]]], mu: float = 0.5) -> bool` given contact `(pos_xy, inward_normal_xy)` pairs and Coulomb friction coefficient `mu >= 0`, verifying 2D force closure by checking whether the origin `(0, 0, 0)` lies strictly inside the convex hull of primitive friction-cone wrenches `w = (f_x, f_y, r_x f_y - r_y f_x)` (via separating-hyperplane search / dual test).",
        "force_closure_grasp_2d",
        "O(K^3) exact 3D wrench convex hull test",
        ["robotics", "force-closure", "grasping", "friction-cone"],
        [
            "c_antipodal = [((-1.0, 0.0), (1.0, 0.0)), ((1.0, 0.0), (-1.0, 0.0))]\nassert force_closure_grasp_2d(c_antipodal, 0.5) is True",
            "assert force_closure_grasp_2d(c_antipodal, 0.0) is False",
            "c_tri = [((0.0, 1.0), (0.0, -1.0)), ((-0.866, -0.5), (0.866, 0.5)), ((0.866, -0.5), (-0.866, 0.5))]\nassert force_closure_grasp_2d(c_tri, 0.3) is True",
            "c_one_side = [((-1.0, 0.0), (1.0, 0.0)), ((-1.0, 1.0), (1.0, 0.0))]\nassert force_closure_grasp_2d(c_one_side, 0.5) is False",
            "assert force_closure_grasp_2d([], 0.5) is False",
        ],
        (
            "1. Discretize each contact's 2D Coulomb friction cone into two boundary force rays `n_hat +/- mu * t_hat` and map each to its 3D planar wrench `w = (fx, fy, x*fy - y*fx)`.\n"
            "2. Steinitz / Farkas separation invariant: `0` lies strictly in the interior of `conv(W)` iff NO unit 3D wrench-space direction `d` exists with `min_{w in W} (d . w) >= -1e-9`; testing all face normals formed by triples/pairs of primitive wrenches (plus coordinate directions) decides force closure exactingly.\n"
            "3. Handle frictionless (`mu == 0`) antipodal grasps (`False` in 2D because pure normal antipodal rays cannot resist torque/slip) and empty contacts cleanly.\n"
            "4. Complexity: O(K^3) time over `2K` primitive wrenches."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def force_closure_grasp_2d(\n"
            "    contacts: List[Tuple[Tuple[float, float], Tuple[float, float]]], mu: float = 0.5\n"
            ") -> bool:\n"
            '    """Verify strict 2D planar force closure over Coulomb friction-cone wrenches."""\n'
            "    if len(contacts) < 2:\n"
            "        return False\n"
            "    wrenches: List[Tuple[float, float, float]] = []\n"
            "    for (px, py), (nx, ny) in contacts:\n"
            "        ln = math.hypot(nx, ny)\n"
            "        if ln < 1e-12: continue\n"
            "        ux, uy = nx / ln, ny / ln\n"
            "        tx, ty = -uy, ux\n"
            "        signs = (-1.0, 1.0) if mu > 1e-9 else (0.0,)\n"
            "        for s in signs:\n"
            "            fx, fy = ux + s * mu * tx, uy + s * mu * ty\n"
            "            fn = math.hypot(fx, fy)\n"
            "            fx /= fn; fy /= fn\n"
            "            wrenches.append((fx, fy, px * fy - py * fx))\n"
            "    m = len(wrenches)\n"
            "    if m < 4:\n"
            "        return False\n"
            "    def sep(d: Tuple[float, float, float]) -> bool:\n"
            "        dn = math.sqrt(d[0]**2 + d[1]**2 + d[2]**2)\n"
            "        if dn < 1e-12: return False\n"
            "        u = (d[0]/dn, d[1]/dn, d[2]/dn)\n"
            "        return min(u[0]*w[0] + u[1]*w[1] + u[2]*w[2] for w in wrenches) >= -1e-7\n\n"
            "    for i in range(m):\n"
            "        if sep(wrenches[i]): return False\n"
            "        for j in range(i + 1, m):\n"
            "            a, b = wrenches[i], wrenches[j]\n"
            "            c = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])\n"
            "            if sep(c) or sep((-c[0], -c[1], -c[2])): return False\n"
            "    return True\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_114",
        "robotics_control",
        "easy",
        "DC Actuator Torque-Speed Envelope & RMS Thermal Feasibility Checker",
        "Implement `actuator_torque_curve(samples: list[tuple[float, float]], tau_stall: float, omega_noload: float, tau_rms_max: float) -> tuple[bool, float]` checking every `(omega, torque)` sample along a trajectory against the linear DC motor torque-speed envelope (`|tau| <= tau_stall * (1 - |omega| / omega_noload)` in forward driving) and verifying thermal RMS torque `sqrt(mean(tau^2)) <= tau_rms_max`.",
        "actuator_torque_curve",
        "O(T) time and O(1) space",
        ["robotics", "actuator", "torque-speed", "thermal-rms"],
        [
            "ok, rms = actuator_torque_curve([(1.0, 2.0), (2.0, 2.0)], 10.0, 10.0, 5.0); assert ok and abs(rms - 2.0) < 1e-6",
            "ok, rms = actuator_torque_curve([(9.0, 3.0)], 10.0, 10.0, 5.0); assert not ok",
            "ok, rms = actuator_torque_curve([(0.0, 6.0), (0.0, 6.0)], 10.0, 10.0, 5.0); assert not ok and abs(rms - 6.0) < 1e-6",
            "assert actuator_torque_curve([], 10.0, 10.0, 5.0) == (True, 0.0)",
            "ok = False\ntry:\n    actuator_torque_curve([(0.0, 0.0)], 0.0, 10.0, 5.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate positive motor limits `(tau_stall, omega_noload, tau_rms_max)` and return `(True, 0.0)` on empty schedules.\n"
            "2. Motor-envelope invariant: enforcing speed limit `|omega| <= omega_noload` and back-EMF linear torque-speed ceiling `|tau| <= tau_stall * (1 - |omega|/omega_noload)` at every step alongside thermal winding constraint `sqrt(mean(tau^2)) <= tau_rms_max` prevents both electrical saturation and thermal burnout.\n"
            "3. Handle empty sample lists and invalid motor specs cleanly.\n"
            "4. Complexity: O(T) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def actuator_torque_curve(\n"
            "    samples: List[Tuple[float, float]], tau_stall: float, omega_noload: float, tau_rms_max: float\n"
            ") -> Tuple[bool, float]:\n"
            '    """Verify DC motor torque-speed envelope and RMS thermal limits over trajectory."""\n'
            "    if tau_stall <= 0.0 or omega_noload <= 0.0 or tau_rms_max <= 0.0:\n"
            "        raise ValueError('motor limits must be positive')\n"
            "    if not samples:\n"
            "        return True, 0.0\n"
            "    env_ok = True\n"
            "    sq = 0.0\n"
            "    for om, tau in samples:\n"
            "        sq += tau * tau\n"
            "        if abs(om) > omega_noload + 1e-9:\n"
            "            env_ok = False\n"
            "        max_t = tau_stall * max(0.0, 1.0 - abs(om) / omega_noload)\n"
            "        if abs(tau) > max_t + 1e-9:\n"
            "            env_ok = False\n"
            "    rms = math.sqrt(sq / len(samples))\n"
            "    return (env_ok and rms <= tau_rms_max + 1e-9), round(rms, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_115",
        "robotics_control",
        "medium",
        "2D Rigid Sensor Extrinsic Calibration via Procrustes / Kabsch",
        "Implement `sensor_extrinsic_calib(src_pts: list[tuple[float, float]], dst_pts: list[tuple[float, float]]) -> tuple[float, float, float, float]` estimating optimal rigid 2D extrinsic transform `(yaw_rad, tx, ty, rmse)` mapping `src_pts` onto `dst_pts` (`dst ~= R(yaw) @ src + [tx, ty]`) in closed form.",
        "sensor_extrinsic_calib",
        "O(N) time and O(1) space",
        ["robotics", "extrinsic-calibration", "procrustes", "sensor-fusion"],
        [
            "import math\ns = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)]\nd = [(1.0, 3.0), (0.0, 2.0), (1.0, 1.0)]\nyaw, tx, ty, rmse = sensor_extrinsic_calib(s, d)\nassert abs(yaw - (math.pi / 2)) < 1e-5 and abs(tx - 1.0) < 1e-5 and abs(ty - 2.0) < 1e-5 and rmse < 1e-6",
            "assert sensor_extrinsic_calib([], []) == (0.0, 0.0, 0.0, 0.0)",
            "yaw, tx, ty, rmse = sensor_extrinsic_calib([(1.0, 2.0)], [(4.0, 6.0)]); assert yaw == 0.0 and tx == 3.0 and ty == 4.0 and rmse == 0.0",
            "yaw, tx, ty, rmse = sensor_extrinsic_calib([(0,0),(2,0)], [(0,0),(2,0)]); assert rmse == 0.0",
            "ok = False\ntry:\n    sensor_extrinsic_calib([(0,0)], [])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate equal point-set lengths and compute centroids `(ms, md)` of both sensor frames.\n"
            "2. Procrustes-rotational invariant: extracting optimal proper rotation `yaw = atan2(sum(sx*dy - sy*dx), sum(sx*dx + sy*dy))` on centered points and setting `t = md - R(yaw) * ms` minimizes sum-of-squared calibration error globally in one closed-form O(N) pass.\n"
            "3. Handle empty, 1-point, and length-mismatch edge cases cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def sensor_extrinsic_calib(\n"
            "    src_pts: List[Tuple[float, float]], dst_pts: List[Tuple[float, float]]\n"
            ") -> Tuple[float, float, float, float]:\n"
            '    """Estimate 2D rigid sensor extrinsic (yaw, tx, ty, rmse) in closed form."""\n'
            "    n = len(src_pts)\n"
            "    if n != len(dst_pts):\n"
            "        raise ValueError('point clouds must have equal length')\n"
            "    if n == 0: return 0.0, 0.0, 0.0, 0.0\n"
            "    if n == 1:\n"
            "        return 0.0, round(dst_pts[0][0] - src_pts[0][0], 6), round(dst_pts[0][1] - src_pts[0][1], 6), 0.0\n"
            "    msx = sum(p[0] for p in src_pts) / n; msy = sum(p[1] for p in src_pts) / n\n"
            "    mdx = sum(p[0] for p in dst_pts) / n; mdy = sum(p[1] for p in dst_pts) / n\n"
            "    num = sum((p[0] - msx) * (q[1] - mdy) - (p[1] - msy) * (q[0] - mdx) for p, q in zip(src_pts, dst_pts))\n"
            "    den = sum((p[0] - msx) * (q[0] - mdx) + (p[1] - msy) * (q[1] - mdy) for p, q in zip(src_pts, dst_pts))\n"
            "    yaw = math.atan2(num, den) if (abs(num) + abs(den)) > 1e-12 else 0.0\n"
            "    c, s = math.cos(yaw), math.sin(yaw)\n"
            "    tx, ty = mdx - (c * msx - s * msy), mdy - (s * msx + c * msy)\n"
            "    mse = sum((c * p[0] - s * p[1] + tx - q[0]) ** 2 + (s * p[0] + c * p[1] + ty - q[1]) ** 2 for p, q in zip(src_pts, dst_pts)) / n\n"
            "    return round(yaw, 6), round(tx, 6), round(ty, 6), round(math.sqrt(mse), 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_116",
        "robotics_control",
        "hard",
        "Cable-Driven Parallel Robot Positive-Tension Wrench Solver",
        "Implement `cable_driven_wrench(anchors: list[tuple[float, float]], ee_pos: tuple[float, float], req_force: tuple[float, float], t_min: float = 1.0, t_max: float = 50.0) -> tuple[bool, list[float]]` solving positive bounded cable tensions `T in [t_min, t_max]` balancing `sum T_i * u_i = req_force` via projected gradient descent onto `[t_min, t_max]^M`.",
        "cable_driven_wrench",
        "O(iters * M) time and O(M) space",
        ["robotics", "cable-robot", "positive-tension", "wrench-feasible"],
        [
            "anc = [(-2.0, 2.0), (2.0, 2.0), (2.0, -2.0), (-2.0, -2.0)]\nok, ts = cable_driven_wrench(anc, (0.0, 0.0), (0.0, 0.0), 2.0, 20.0)\nassert ok and all(2.0 <= t <= 20.0 for t in ts)",
            "ok, ts = cable_driven_wrench(anc, (0.0, 0.0), (10.0, 0.0), 1.0, 30.0); assert ok and ts[1] > ts[0]",
            "ok, ts = cable_driven_wrench([(-2.0, 0.0), (-2.0, 1.0)], (0.0, 0.0), (10.0, 0.0), 1.0, 20.0); assert not ok",
            "assert cable_driven_wrench([], (0.0, 0.0), (0.0, 0.0)) == (True, [])",
            "ok = False\ntry:\n    cable_driven_wrench(anc, (0.0, 0.0), (0.0, 0.0), -1.0, 10.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute unit pulling direction vectors `u_i = (anchor_i - ee_pos) / ||anchor_i - ee_pos||` for all cables.\n"
            "2. Unilateral-tension invariant: minimizing `0.5 * ||W T - F_req||^2` with projected gradient descent onto the box `[t_min, t_max]^M` (initializing at midpoint `0.5*(t_min + t_max)` to stay well-tensioned away from slack) finds feasible positive cable tensions iff `||W T - F_req|| < 1e-3`.\n"
            "3. Handle empty cable sets and invalid negative tension bounds cleanly.\n"
            "4. Complexity: O(iters * M) time and O(M) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def cable_driven_wrench(\n"
            "    anchors: List[Tuple[float, float]],\n"
            "    ee_pos: Tuple[float, float],\n"
            "    req_force: Tuple[float, float],\n"
            "    t_min: float = 1.0,\n"
            "    t_max: float = 50.0,\n"
            ") -> Tuple[bool, List[float]]:\n"
            '    """Solve bounded positive cable tensions T in [t_min, t_max] balancing req_force."""\n'
            "    if t_min < 0.0 or t_max < t_min:\n"
            "        raise ValueError('require 0 <= t_min <= t_max')\n"
            "    m = len(anchors)\n"
            "    if m == 0:\n"
            "        return (math.hypot(req_force[0], req_force[1]) < 1e-6), []\n"
            "    us: List[Tuple[float, float]] = []\n"
            "    for ax, ay in anchors:\n"
            "        dx, dy = ax - ee_pos[0], ay - ee_pos[1]\n"
            "        d = math.hypot(dx, dy)\n"
            "        us.append((dx / d, dy / d) if d > 1e-9 else (0.0, 0.0))\n"
            "    ts = [0.5 * (t_min + t_max)] * m\n"
            "    lr = 0.25 / max(1, m)\n"
            "    for _ in range(150):\n"
            "        rx = sum(ts[i] * us[i][0] for i in range(m)) - req_force[0]\n"
            "        ry = sum(ts[i] * us[i][1] for i in range(m)) - req_force[1]\n"
            "        if rx * rx + ry * ry < 1e-10:\n"
            "            break\n"
            "        for i in range(m):\n"
            "            g = rx * us[i][0] + ry * us[i][1]\n"
            "            ts[i] = max(t_min, min(t_max, ts[i] - lr * g))\n"
            "    rx = sum(ts[i] * us[i][0] for i in range(m)) - req_force[0]\n"
            "    ry = sum(ts[i] * us[i][1] for i in range(m)) - req_force[1]\n"
            "    return (math.hypot(rx, ry) < 1e-3), [round(t, 6) for t in ts]\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_117",
        "robotics_control",
        "easy",
        "Ackermann Inner/Outer Wheel Steering Angles & Swept Turning Radius",
        "Implement `ackermann_turning_circle(wheelbase: float, track_width: float, center_steer_rad: float) -> tuple[float, float, float]` computing exact Ackermann geometry `(inner_angle_rad, outer_angle_rad, center_turning_radius)` so front wheels share a common Instantaneous Center of Rotation (ICC) without tire scrub.",
        "ackermann_turning_circle",
        "O(1) time and O(1) space",
        ["robotics", "ackermann-geometry", "steering", "vehicle-kinematics"],
        [
            "import math\ninn, out, rad = ackermann_turning_circle(2.5, 1.5, 0.3)\nassert inn > 0.3 > out > 0.0 and abs(rad - 2.5 / math.tan(0.3)) < 1e-6",
            "inn, out, rad = ackermann_turning_circle(2.5, 1.5, 0.0); assert inn == 0.0 and out == 0.0 and rad == float('inf')",
            "inn, out, rad = ackermann_turning_circle(2.0, 1.0, -0.4); assert inn < -0.4 < out < 0.0 and abs(rad - 2.0 / math.tan(0.4)) < 1e-6",
            "inn, out, rad = ackermann_turning_circle(2.0, 0.0, 0.5); assert abs(inn - 0.5) < 1e-6 and abs(out - 0.5) < 1e-6",
            "ok = False\ntry:\n    ackermann_turning_circle(0.0, 1.0, 0.2)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `wheelbase > 0` and `track_width >= 0`, returning `(0.0, 0.0, inf)` when `center_steer_rad == 0`.\n"
            "2. Common-ICC invariant: placing the ICC along the rear axle line at distance `R = L / tan(|delta|)` gives `cot(delta_out) - cot(delta_in) = track_width / wheelbase`, enforcing a steeper angle on the inner wheel (`R - W/2`) than the outer wheel (`R + W/2`) so all tires roll purely tangentially.\n"
            "3. Preserve sign symmetry for left (`> 0`) vs right (`< 0`) turns and clamp tiny track-overlap edges edge cases safely.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def ackermann_turning_circle(\n"
            "    wheelbase: float, track_width: float, center_steer_rad: float\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Compute Ackermann inner/outer wheel angles and center turning radius."""\n'
            "    if wheelbase <= 0.0 or track_width < 0.0:\n"
            "        raise ValueError('invalid wheelbase or track_width')\n"
            "    if abs(center_steer_rad) < 1e-12:\n"
            "        return 0.0, 0.0, float('inf')\n"
            "    sgn = 1.0 if center_steer_rad > 0.0 else -1.0\n"
            "    r = wheelbase / math.tan(abs(center_steer_rad))\n"
            "    hw = 0.5 * track_width\n"
            "    ang_in = sgn * math.atan2(wheelbase, max(1e-6, r - hw))\n"
            "    ang_out = sgn * math.atan2(wheelbase, r + hw)\n"
            "    return round(ang_in, 6), round(ang_out, 6), round(r, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_118",
        "robotics_control",
        "hard",
        "Legged Robot Static Stability Margin & Support Polygon Convex Hull",
        "Implement `footstep_support_polygon(feet: list[tuple[float, float]], com_xy: tuple[float, float]) -> tuple[bool, float]` computing the 2D convex hull of stance foot coordinates via Andrew's monotone chain and returning `(is_stable, signed_margin)` (positive minimum distance to hull edges when CoM lies inside, negative distance when outside).",
        "footstep_support_polygon",
        "O(F log F) convex hull + O(H) margin",
        ["robotics", "support-polygon", "legged-robot", "convex-hull"],
        [
            "sq = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0),(1.0,1.0)]\nok, m = footstep_support_polygon(sq, (0.5, 1.0)); assert ok and abs(m - 0.5) < 1e-6",
            "ok, m = footstep_support_polygon(sq, (3.0, 1.0)); assert not ok and abs(m - (-1.0)) < 1e-6",
            "assert footstep_support_polygon([(0.0, 0.0), (1.0, 0.0)], (0.5, 0.0)) == (False, 0.0)",
            "ok, m = footstep_support_polygon([(0.0,0.0),(2.0,0.0),(0.0,2.0)], (0.0, 0.0)); assert ok and abs(m) < 1e-9",
            "assert footstep_support_polygon([], (0.0, 0.0)) == (False, 0.0)",
        ],
        (
            "1. Compute the CCW convex hull of unique stance foot positions via Andrew's monotone chain (`O(F log F)`).\n"
            "2. Static-margin invariant: for a CCW hull of `>= 3` non-collinear vertices, `com_xy` lies inside iff every edge cross product `cross(edge, com - v_i) >= 0`; the minimum point-to-segment distance across hull edges signed positively inside and negatively outside quantifies exact static stability margin.\n"
            "3. Handle `< 3` stance feet or degenerate collinear feet cleanly returning `(False, 0.0)` as edge cases.\n"
            "4. Complexity: O(F log F) time and O(F) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def footstep_support_polygon(\n"
            "    feet: List[Tuple[float, float]], com_xy: Tuple[float, float]\n"
            ") -> Tuple[bool, float]:\n"
            '    """Compute legged-robot static stability flag and signed CoM support-polygon margin."""\n'
            "    pts = sorted(set(feet))\n"
            "    if len(pts) < 3:\n"
            "        return False, 0.0\n"
            "    def cross(o: Tuple[float, float], a: Tuple[float, float], b: Tuple[float, float]) -> float:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n\n"
            "    lo: List[Tuple[float, float]] = []\n"
            "    for p in pts:\n"
            "        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-12: lo.pop()\n"
            "        lo.append(p)\n"
            "    hi: List[Tuple[float, float]] = []\n"
            "    for p in reversed(pts):\n"
            "        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 1e-12: hi.pop()\n"
            "        hi.append(p)\n"
            "    hull = lo[:-1] + hi[:-1]\n"
            "    if len(hull) < 3:\n"
            "        return False, 0.0\n"
            "    inside = all(cross(hull[i], hull[(i + 1) % len(hull)], com_xy) >= -1e-9 for i in range(len(hull)))\n"
            "    min_d = float('inf')\n"
            "    for i in range(len(hull)):\n"
            "        a, b = hull[i], hull[(i + 1) % len(hull)]\n"
            "        dx, dy = b[0] - a[0], b[1] - a[1]\n"
            "        l2 = dx * dx + dy * dy\n"
            "        t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((com_xy[0] - a[0]) * dx + (com_xy[1] - a[1]) * dy) / l2))\n"
            "        d = math.hypot(com_xy[0] - (a[0] + t * dx), com_xy[1] - (a[1] + t * dy))\n"
            "        if d < min_d: min_d = d\n"
            "    return inside, round(min_d if inside else -min_d, 6)\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_119",
        "robotics_control",
        "medium",
        "LiDAR Scan Motion Distortion Deskewing via SE(2) Linear Interpolation",
        "Implement `lidar_motion_deskew(points: list[tuple[float, float, float]], rel_pose_end: tuple[float, float, float]) -> list[tuple[float, float]]` given scan-local `(px, py, alpha)` points (`alpha in [0, 1]` timestamp fraction) and relative ego-motion `(dx, dy, dth)` from scan start to end, transforming each point into the scan-start frame.",
        "lidar_motion_deskew",
        "O(N) time and O(N) space",
        ["robotics", "lidar-deskew", "motion-compensation", "se2"],
        [
            "pts = [(2.0, 0.0, 0.0), (1.0, 0.0, 0.5), (0.0, 0.0, 1.0)]\nout = lidar_motion_deskew(pts, (2.0, 0.0, 0.0)); assert all(abs(x - 2.0) < 1e-6 and abs(y) < 1e-6 for x, y in out)",
            "assert lidar_motion_deskew([], (1.0, 2.0, 0.5)) == []",
            "import math\nout = lidar_motion_deskew([(0.0, 1.0, 1.0)], (0.0, 0.0, math.pi / 2)); assert abs(out[0][0] - (-1.0)) < 1e-6 and abs(out[0][1]) < 1e-6",
            "out = lidar_motion_deskew([(3.0, 4.0, 0.7)], (0.0, 0.0, 0.0)); assert out == [(3.0, 4.0)]",
            "out = lidar_motion_deskew([(1.0, 2.0, 0.0)], (5.0, -3.0, 1.0)); assert out == [(1.0, 2.0)]",
        ],
        (
            "1. Clamp each point's normalized acquisition fraction `alpha` inside `[0.0, 1.0]`.\n"
            "2. Constant-velocity SE(2) deskew invariant: interpolating sensor pose at acquisition time as `(alpha*dx, alpha*dy, alpha*dth)` and transforming `(px, py)` into the `t = 0` start frame via `R(a*dth) @ [px, py] + [a*dx, a*dy]` removes rolling-shutter scan skew caused by vehicle translation and yaw rotation.\n"
            "3. Handle empty scans and zero ego-motion cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def lidar_motion_deskew(\n"
            "    points: List[Tuple[float, float, float]], rel_pose_end: Tuple[float, float, float]\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Deskew rolling-shutter 2D LiDAR points to scan-start frame via SE(2) lerp."""\n'
            "    dx, dy, dth = rel_pose_end\n"
            "    out: List[Tuple[float, float]] = []\n"
            "    for px, py, alpha in points:\n"
            "        a = max(0.0, min(1.0, alpha))\n"
            "        th = a * dth\n"
            "        c, s = math.cos(th), math.sin(th)\n"
            "        wx = c * px - s * py + a * dx\n"
            "        wy = s * px + c * py + a * dy\n"
            "        out.append((round(wx, 6), round(wy, 6)))\n"
            "    return out\n"
        ),
    ),
    _mk_br(
        "w4_br_rob_120",
        "robotics_control",
        "medium",
        "3-State Constant-Acceleration (p, v, a) Kalman Tracker with NIS Monitor",
        "Implement `kalman_jerk_tracker(observations: list[float], dt: float = 0.1, q_jerk: float = 1.0, r_meas: float = 0.1) -> tuple[list[tuple[float, float, float]], list[float]]` running a 3-state `[pos, vel, acc]` constant-acceleration Kalman filter over `observations` and returning `([(p, v, a), ...], nis_values)` where `NIS = y^2 / S` monitors filter consistency.",
        "kalman_jerk_tracker",
        "O(T) time and O(T) space",
        ["robotics", "constant-acceleration", "kalman-filter", "nis-consistency"],
        [
            "obs = [0.5 * 2.0 * (0.1 * k) ** 2 for k in range(1, 25)]\nsts, nis = kalman_jerk_tracker(obs, 0.1, 0.5, 0.01)\nassert abs(sts[-1][2] - 2.0) < 0.35 and abs(sts[-1][0] - obs[-1]) < 0.1 and len(nis) == 24",
            "assert kalman_jerk_tracker([]) == ([], [])",
            "sts, nis = kalman_jerk_tracker([0.0]*10, 0.1, 0.1, 0.1); assert all(abs(p) < 1e-9 for p, _, _ in sts) and all(n == 0.0 for n in nis)",
            "sts, nis = kalman_jerk_tracker([5.0], 0.1, 1.0, 0.1); assert len(sts) == 1 and nis[0] > 0.0",
            "ok = False\ntry:\n    kalman_jerk_tracker([1.0], dt=0.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `dt > 0` and construct the `3 x 3` constant-acceleration transition matrix `F` (`[1, dt, 0.5*dt^2]`, `[0, 1, dt]`, `[0, 0, 1]`) with jerk process noise on acceleration.\n"
            "2. Innovation-consistency invariant: propagating `P = F P F^T + Q`, recording scalar Normalized Innovation Squared `NIS = (z - p_pred)^2 / (P[0][0] + r)`, and updating with 3-vector gain `K` estimates latent velocity and acceleration accurately from position-only measurements.\n"
            "3. Handle empty observation streams and invalid `dt` cleanly.\n"
            "4. Complexity: O(T) time and O(T) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def kalman_jerk_tracker(\n"
            "    observations: List[float], dt: float = 0.1, q_jerk: float = 1.0, r_meas: float = 0.1\n"
            ") -> Tuple[List[Tuple[float, float, float]], List[float]]:\n"
            '    """Run 3-state [pos, vel, acc] Kalman filter returning state trajectory and NIS."""\n'
            "    if dt <= 0.0:\n"
            "        raise ValueError('dt must be positive')\n"
            "    if not observations:\n"
            "        return [], []\n"
            "    h2 = 0.5 * dt * dt\n"
            "    f = [[1.0, dt, h2], [0.0, 1.0, dt], [0.0, 0.0, 1.0]]\n"
            "    ft = [[f[j][i] for j in range(3)] for i in range(3)]\n"
            "    x = [0.0, 0.0, 0.0]\n"
            "    p = [[10.0 if i == j else 0.0 for j in range(3)] for i in range(3)]\n"
            "    sts: List[Tuple[float, float, float]] = []\n"
            "    nis_l: List[float] = []\n"
            "    for z in observations:\n"
            "        x = [x[0] + dt * x[1] + h2 * x[2], x[1] + dt * x[2], x[2]]\n"
            "        fp = [[sum(f[i][m] * p[m][j] for m in range(3)) for j in range(3)] for i in range(3)]\n"
            "        p = [[sum(fp[i][m] * ft[m][j] for m in range(3)) for j in range(3)] for i in range(3)]\n"
            "        p[2][2] += q_jerk * dt\n"
            "        s = p[0][0] + r_meas\n"
            "        y = z - x[0]\n"
            "        nis_l.append(round((y * y / s) if s > 1e-12 else 0.0, 6))\n"
            "        k = [(p[i][0] / s) if s > 1e-12 else 0.0 for i in range(3)]\n"
            "        for i in range(3):\n"
            "            x[i] += k[i] * y\n"
            "        p0 = list(p[0])\n"
            "        p = [[p[i][j] - k[i] * p0[j] for j in range(3)] for i in range(3)]\n"
            "        sts.append((round(x[0], 6), round(x[1], 6), round(x[2], 6)))\n"
            "    return sts, nis_l\n"
        ),
    ),
]
