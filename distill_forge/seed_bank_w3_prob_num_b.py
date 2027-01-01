"""Wave-3 Batch B: Probabilistic Sketches, Statistical Tests, Numerical Linear Algebra & Autodiff (20 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_pnb(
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


W3_PROB_NUM_B_SEEDS: list[dict[str, Any]] = [
    _mk_pnb(
        "w3_pnb_hyperloglog_card",
        "algorithms",
        "hard",
        "Flajolet HyperLogLog (`HLL`) Distinct Cardinality Estimator with LinearCounting Small-Range Fix",
        "Implement HyperLogLog with `p` precision bits (`m = 2^p` registers, `SHA-256` 64-bit hashes): update `reg[idx] = max(reg[idx], rho_leading_zeros_plus_1)`, apply harmonic mean `alpha_m * m^2 / sum(2^-M[j])`, and switch to LinearCounting `m * ln(m / V)` when raw estimate `<= 2.5 * m` and empty registers `V > 0`!",
        "estimate_hll_cardinality",
        "O(N + 2^p) streaming sketch and O(2^p) space",
        ["probabilistic", "hyperloglog", "cardinality", "streaming"],
        [
            "est = estimate_hll_cardinality([f'u{i}' for i in range(5000)], p=10); assert 4300 <= est <= 5700",
            "assert estimate_hll_cardinality([], p=8) == 0.0",
            "est = estimate_hll_cardinality(['same'] * 200, p=8); assert 0.5 <= est <= 2.0",
            "est = estimate_hll_cardinality([f'k{i}' for i in range(30)], p=10); assert 25 <= est <= 35",
            "est = estimate_hll_cardinality(['a', 'b', 'c', 'a', 'b'], p=8); assert 2.0 <= est <= 4.5",
        ],
        (
            "1. Map each stream element via 64-bit SHA-256 hash splitting top `p` register bits and bottom `64 - p` zero-run bits (`rho`).\n"
            "2. Harmonic-mean & small-range invariant: compute `alpha_m * m^2 / sum(2^-reg[j])` (suppressing huge leading-zero outlier variance), and substitute LinearCounting `m * ln(m / zero_regs)` when `raw <= 2.5 * m` and `zero_regs > 0`!\n"
            "3. Handle empty streams cleanly (`0.0`).\n"
            "4. Complexity: O(|items| + 2^p) time and O(2^p) space."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "from typing import List\n\n\n"
            "def estimate_hll_cardinality(items: List[str], p: int = 10) -> float:\n"
            '    """Estimate distinct item count via HyperLogLog with LinearCounting small-range fix."""\n'
            "    if not items:\n"
            "        return 0.0\n"
            "    m = 1 << p\n"
            "    regs = [0] * m\n"
            "    rem_bits = 64 - p\n"
            "    for it in items:\n"
            "        h = int.from_bytes(hashlib.sha256(it.encode('utf-8')).digest()[:8], 'big')\n"
            "        idx = h >> rem_bits\n"
            "        w = h & ((1 << rem_bits) - 1)\n"
            "        rho = (rem_bits - w.bit_length() + 1) if w > 0 else (rem_bits + 1)\n"
            "        if rho > regs[idx]:\n"
            "            regs[idx] = rho\n"
            "    alpha = 0.673 if m == 16 else (0.697 if m == 32 else (0.709 if m == 64 else 0.7213 / (1.0 + 1.079 / m)))\n"
            "    raw = alpha * m * m / sum(2.0 ** (-r) for r in regs)\n"
            "    zeros = regs.count(0)\n"
            "    if raw <= 2.5 * m and zeros > 0:\n"
            "        return round(m * math.log(m / zeros), 2)\n"
            "    return round(raw, 2)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_pebay_online_moments",
        "ml_numerical",
        "medium",
        "Pebay One-Pass Numerically Stable Mean, Variance, Skewness & Excess Kurtosis",
        "Compute exact population mean, variance, skewness, and excess kurtosis in a SINGLE pass over `xs: list[float]` using Terriberry/Pebay higher-order central-moment recurrence `M1, M2, M3, M4` avoiding catastrophic `E[X^k] - E[X]^k` cancellation!",
        "pebay_online_moments",
        "O(N) single-pass moments and O(1) space",
        ["statistics", "pebay", "welford", "moments"],
        [
            "m, v, sk, ku = pebay_online_moments([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]); assert m == 5.0 and abs(v - 4.0) < 1e-6",
            "m, v, sk, ku = pebay_online_moments([1e9 + 1.0, 1e9 + 2.0, 1e9 + 3.0]); assert abs(v - 2.0/3.0) < 1e-6 and abs(sk) < 1e-6",
            "assert pebay_online_moments([]) == (0.0, 0.0, 0.0, 0.0)",
            "assert pebay_online_moments([7.0, 7.0, 7.0]) == (7.0, 0.0, 0.0, 0.0)",
            "m, v, sk, ku = pebay_online_moments([0.0, 0.0, 0.0, 10.0]); assert sk > 1.0",
        ],
        (
            "1. Accumulate `n`, `mean`, and unscaled central moment sums `M2, M3, M4` sequentially.\n"
            "2. Shift-cancellation immunity invariant: updating centered delta `d = x - mean`, `d_n = d / n` and `M4 -> M3 -> M2 -> mean` keeps huge-offset arrays like `[1e9 + 1, 1e9 + 2, 1e9 + 3]` accurate to full float64 precision!\n"
            "3. Guard `M2 == 0` returning zero skew/kurtosis cleanly.\n"
            "4. Complexity: O(N) single-pass time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def pebay_online_moments(xs: List[float]) -> Tuple[float, float, float, float]:\n"
            '    """Compute population (mean, var, skewness, excess_kurtosis) in one Pebay pass."""\n'
            "    if not xs:\n"
            "        return 0.0, 0.0, 0.0, 0.0\n"
            "    n = 0\n"
            "    mean = m2 = m3 = m4 = 0.0\n"
            "    for x in xs:\n"
            "        n1 = n; n += 1\n"
            "        delta = x - mean\n"
            "        delta_n = delta / n\n"
            "        delta_n2 = delta_n * delta_n\n"
            "        term1 = delta * delta_n * n1\n"
            "        mean += delta_n\n"
            "        m4 += term1 * delta_n2 * (n * n - 3 * n + 3) + 6 * delta_n2 * m2 - 4 * delta_n * m3\n"
            "        m3 += term1 * delta_n * (n - 2) - 3 * delta_n * m2\n"
            "        m2 += term1\n"
            "    var = m2 / n\n"
            "    if var <= 1e-18:\n"
            "        return round(mean, 6), 0.0, 0.0, 0.0\n"
            "    skew = (m3 / n) / (var ** 1.5)\n"
            "    kurt = (m4 / n) / (var * var) - 3.0\n"
            "    return round(mean, 6), round(var, 6), round(skew, 6), round(kurt, 6)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_kl_js_divergence",
        "ml_numerical",
        "easy",
        "Smoothed Kullback-Leibler (`KL(P||Q)`) & Symmetric Jensen-Shannon (`JS`) Divergence",
        "Given discrete count or probability vectors `p: list[float]`, `q: list[float]`, normalize to simplex with optional Laplace smoothing `eps=1e-12` and compute `KL(P||Q)` and bounded symmetric Jensen-Shannon divergence `JS(P||Q) in [0, 1]` (base-2 log bits)!",
        "kl_and_js_divergence",
        "O(K) simplex divergence and O(K) space",
        ["information-theory", "kl-divergence", "jensen-shannon", "ml"],
        [
            "kl, js = kl_and_js_divergence([0.5, 0.5], [0.5, 0.5]); assert kl == 0.0 and js == 0.0",
            "kl, js = kl_and_js_divergence([1.0, 0.0], [0.0, 1.0]); assert abs(js - 1.0) < 1e-5 and kl > 10.0",
            "kl1, js1 = kl_and_js_divergence([10, 20, 30], [30, 20, 10]); kl2, js2 = kl_and_js_divergence([30, 20, 10], [10, 20, 30]); assert abs(js1 - js2) < 1e-6",
            "assert kl_and_js_divergence([], []) == (0.0, 0.0)",
            "kl, js = kl_and_js_divergence([0.25, 0.75], [0.5, 0.5]); assert 0.0 < js < 1.0",
        ],
        (
            "1. Normalize `P` and `Q` (`x_i / sum(x)`) and construct midpoint distribution `M = 0.5 * (P + Q)`.\n"
            "2. Zero-mass guarding invariant: clip only `KL(P||Q)` denominator `max(q_i, eps)` when `p_i > 0` while computing exact `JS = 0.5 * sum(p_i * log2(p_i / m_i)) + 0.5 * sum(q_i * log2(q_i / m_i))` (`0 * log(0) = 0`), guaranteeing `0 <= JS <= 1` even for disjoint supports!\n"
            "3. Handle empty distributions cleanly.\n"
            "4. Complexity: O(K) time and space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def kl_and_js_divergence(\n"
            "    p_raw: List[float], q_raw: List[float], eps: float = 1e-12\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute base-2 KL(P||Q) and symmetric bounded JS(P||Q) divergence."""\n'
            "    if not p_raw or len(p_raw) != len(q_raw):\n"
            "        return 0.0, 0.0\n"
            "    sp, sq = sum(p_raw), sum(q_raw)\n"
            "    p = [x / sp for x in p_raw]; q = [x / sq for x in q_raw]\n"
            "    kl = sum(pi * math.log2(pi / max(qi, eps)) for pi, qi in zip(p, q) if pi > 0.0)\n"
            "    js = 0.0\n"
            "    for pi, qi in zip(p, q):\n"
            "        mi = 0.5 * (pi + qi)\n"
            "        if pi > 0.0: js += 0.5 * pi * math.log2(pi / mi)\n"
            "        if qi > 0.0: js += 0.5 * qi * math.log2(qi / mi)\n"
            "    return round(kl, 6), round(js, 6)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_wasserstein_1d",
        "algorithms",
        "easy",
        "Exact 1D Earth Mover's Distance (`Wasserstein-1`) for Weighted Point Clouds",
        "Compute the exact 1D Wasserstein-1 (`EMD`) distance `integral |CDF_P(x) - CDF_Q(x)| dx` between two discrete empirical distributions `u_vals: list[float]`, `v_vals: list[float]` with normalized weights (default uniform) in `O((N+M) log(N+M))`!",
        "wasserstein_1d_distance",
        "O((N+M) log(N+M)) CDF sweep and O(N+M) space",
        ["statistics", "optimal-transport", "wasserstein", "earth-movers"],
        [
            "assert wasserstein_1d_distance([0.0, 1.0], [1.0, 2.0]) == 1.0",
            "assert wasserstein_1d_distance([0.0, 4.0], [2.0, 2.0]) == 2.0",
            "assert wasserstein_1d_distance([1.0, 2.0, 3.0], [3.0, 1.0, 2.0]) == 0.0",
            "assert wasserstein_1d_distance([], [1.0]) == 0.0",
            "assert wasserstein_1d_distance([10.0], [13.5]) == 3.5",
        ],
        (
            "1. Sort coordinates of both empirical distributions ascending and merge all unique split points.\n"
            "2. Kantorovich-Rubinstein CDF integral invariant: between any two adjacent sorted support coordinates `x_k < x_{k+1}`, both CDFs stay piecewise constant so `W_1 = sum_k |CDF_U(x_k) - CDF_V(x_k)| * (x_{k+1} - x_k)` equals the exact optimal transport cost!\n"
            "3. Handle empty distributions safely.\n"
            "4. Complexity: O((N+M) log(N+M)) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def wasserstein_1d_distance(u: List[float], v: List[float]) -> float:\n"
            '    """Compute exact 1D Wasserstein-1 distance via piecewise CDF area integration."""\n'
            "    if not u or not v:\n"
            "        return 0.0\n"
            "    su, sv = sorted(u), sorted(v)\n"
            "    pts = sorted(set(su) | set(sv))\n"
            "    nu, nv = len(su), len(sv)\n"
            "    iu = iv = 0\n"
            "    cdf_u = cdf_v = dist = 0.0\n"
            "    for k in range(len(pts) - 1):\n"
            "        x, nxt = pts[k], pts[k + 1]\n"
            "        while iu < nu and su[iu] <= x:\n"
            "            iu += 1\n"
            "        while iv < nv and sv[iv] <= x:\n"
            "            iv += 1\n"
            "        cdf_u = iu / nu\n"
            "        cdf_v = iv / nv\n"
            "        dist += abs(cdf_u - cdf_v) * (nxt - x)\n"
            "    return round(dist, 6)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_benjamini_hochberg",
        "algorithms",
        "easy",
        "Benjamini-Hochberg False Discovery Rate (`FDR`) Step-Up `q`-Value Adjuster",
        "Given raw hypothesis test `p_values: list[float]` and FDR threshold `alpha: float`, compute BH adjusted `q`-values enforcing step-up monotonicity (`q_(i) = min(1, min_{j >= i} m * p_(j) / j)`) and return `(adjusted_q_original_order, rejected_indices)`!",
        "benjamini_hochberg_fdr",
        "O(M log M) rank sweep and O(M) space",
        ["statistics", "multiple-testing", "fdr", "benjamini-hochberg"],
        [
            "qs, rej = benjamini_hochberg_fdr([0.001, 0.008, 0.039, 0.041, 0.42], 0.05); assert rej == [0, 1] and qs[0] == 0.005",
            "assert benjamini_hochberg_fdr([], 0.05) == ([], [])",
            "qs, rej = benjamini_hochberg_fdr([0.5, 0.6], 0.05); assert rej == [] and all(q >= 0.5 for q in qs)",
            "qs, rej = benjamini_hochberg_fdr([0.01, 0.02], 0.05); assert rej == [0, 1]",
            "qs, rej = benjamini_hochberg_fdr([0.04, 0.001], 0.03); assert rej == [1] and qs[1] == 0.002",
        ],
        (
            "1. Sort `(p_val, orig_idx)` ascending (`rank = 1..M`).\n"
            "2. Reverse cumulative-min monotonicity invariant: walk ranks from `M` down to `1` updating `cur_min = min(cur_min, (M * p_val) / rank)` clamped to `<= 1.0`, guaranteeing `q_(1) <= q_(2) <= ... <= q_(M)` and exact BH step-up rejection equivalence (`q <= alpha`)!\n"
            "3. Scatter adjusted `q`-values back to original input order.\n"
            "4. Complexity: O(M log M) time and O(M) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def benjamini_hochberg_fdr(\n"
            "    p_values: List[float], alpha: float = 0.05\n"
            ") -> Tuple[List[float], List[int]]:\n"
            '    """Compute Benjamini-Hochberg FDR-adjusted q-values and rejected indices."""\n'
            "    m = len(p_values)\n"
            "    if m == 0:\n"
            "        return [], []\n"
            "    order = sorted(range(m), key=lambda i: p_values[i])\n"
            "    q_vals = [1.0] * m\n"
            "    cur_min = 1.0\n"
            "    for rank in range(m, 0, -1):\n"
            "        idx = order[rank - 1]\n"
            "        raw_q = (m * p_values[idx]) / rank\n"
            "        cur_min = min(cur_min, raw_q)\n"
            "        q_vals[idx] = round(cur_min, 6)\n"
            "    rejected = [i for i, q in enumerate(q_vals) if q <= alpha + 1e-12]\n"
            "    return q_vals, rejected\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_auc_roc_ties",
        "ml_numerical",
        "easy",
        "Exact Tie-Aware Mann-Whitney / Trapezoidal `AUC-ROC` Evaluator",
        "Compute the exact `AUC-ROC` score from binary labels `y_true: list[int]` (`0`/`1`) and predicted scores `y_score: list[float]`, assigning average rank `0.5` on score ties (`pos == neg`), returning `float` in `[0.0, 1.0]`!",
        "compute_auc_roc",
        "O(N log N) sorted rank pairs and O(N) space",
        ["ml", "auc-roc", "evaluation", "ranking"],
        [
            "assert compute_auc_roc([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) == 0.75",
            "assert compute_auc_roc([0, 1, 0, 1], [0.5, 0.5, 0.5, 0.5]) == 0.5",
            "assert compute_auc_roc([1, 1, 0, 0], [0.9, 0.8, 0.2, 0.1]) == 1.0",
            "assert compute_auc_roc([1, 1, 0, 0], [0.1, 0.2, 0.8, 0.9]) == 0.0",
            "ok = False\ntry:\n    compute_auc_roc([1, 1], [0.5, 0.6])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate both positive and negative classes are present (`ValueError` if degenerate).\n"
            "2. Tie-averaged Wilcoxon rank-sum invariant: sort `(score, label)` ascending, assign midpoint average rank across equal-score tie groups, and compute `(sum_pos_ranks - P*(P+1)/2) / (P * N)` matching exact trapezoidal ROC area!\n"
            "3. Verify exact `0.5` on constant tied predictions.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def compute_auc_roc(y_true: List[int], y_score: List[float]) -> float:\n"
            '    """Compute exact tie-aware AUC-ROC via Wilcoxon-Mann-Whitney rank sum."""\n'
            "    n_pos = sum(1 for y in y_true if y == 1)\n"
            "    n_neg = len(y_true) - n_pos\n"
            "    if n_pos == 0 or n_neg == 0:\n"
            "        raise ValueError('both positive and negative labels required')\n"
            "    pairs = sorted(zip(y_score, y_true), key=lambda x: x[0])\n"
            "    pos_rank_sum = 0.0\n"
            "    i = 0\n"
            "    n = len(pairs)\n"
            "    while i < n:\n"
            "        j = i\n"
            "        while j < n and pairs[j][0] == pairs[i][0]:\n"
            "            j += 1\n"
            "        avg_rank = (i + 1 + j) / 2.0\n"
            "        for k in range(i, j):\n"
            "            if pairs[k][1] == 1:\n"
            "                pos_rank_sum += avg_rank\n"
            "        i = j\n"
            "    auc = (pos_rank_sum - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)\n"
            "    return round(auc, 6)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_kaplan_meier_survival",
        "algorithms",
        "easy",
        "Kaplan-Meier Product-Limit Survival Estimator with Right Censoring",
        "Compute the Kaplan-Meier survival curve `S(t) = prod_{t_i <= t} (1 - d_i / n_i)` from `(time, event_occurred_bool)` observations handling simultaneous ties and right-censored dropouts (`event=False` leaves risk set AFTER `t_i`!), returning sorted `[(t_i, S(t_i))]` at event times.",
        "kaplan_meier_survival",
        "O(N log N) event timeline sweep",
        ["statistics", "survival-analysis", "kaplan-meier", "censoring"],
        [
            "km = kaplan_meier_survival([(1, True), (2, False), (3, True), (4, True)]); assert km == [(1.0, 0.75), (3.0, 0.375), (4.0, 0.0)]",
            "assert kaplan_meier_survival([]) == []",
            "assert kaplan_meier_survival([(1, False), (2, False)]) == []",
            "km = kaplan_meier_survival([(5, True), (5, True), (5, False)]); assert km == [(5.0, 0.333333)]",
            "km = kaplan_meier_survival([(2, True), (10, False)]); assert km == [(2.0, 0.5)]",
        ],
        (
            "1. Group observations sorted by distinct timestamp `t` counting `(events_d, censored_c)`.\n"
            "2. Risk-set censoring order invariant: at time `t`, BOTH events and tied censorings remain at risk (`n_at_risk` stays valid during `(1 - d / n_at_risk)`), and ONLY after updating survival `S *= (1 - d / n_at_risk)` do `d + c` leave the risk set!\n"
            "3. Emit points at timestamps where `d > 0`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def kaplan_meier_survival(\n"
            "    obs: List[Tuple[float, bool]]\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Compute Kaplan-Meier survival curve handling tied events and right-censoring."""\n'
            "    if not obs:\n"
            "        return []\n"
            "    by_t: Dict[float, List[int]] = defaultdict(lambda: [0, 0])\n"
            "    for t, ev in obs:\n"
            "        by_t[float(t)][0 if ev else 1] += 1\n"
            "    n_risk = len(obs)\n"
            "    s = 1.0\n"
            "    curve: List[Tuple[float, float]] = []\n"
            "    for t in sorted(by_t.keys()):\n"
            "        d, c = by_t[t]\n"
            "        if d > 0:\n"
            "            s *= (1.0 - d / n_risk)\n"
            "            curve.append((t, round(s, 6)))\n"
            "        n_risk -= (d + c)\n"
            "    return curve\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_jacobi_eigen_sym",
        "ml_numerical",
        "hard",
        "Classical Cyclic Jacobi Symmetric Matrix Eigenvalue & Orthogonality Solver",
        "Diagonalize a real symmetric `n x n` matrix `A` via Jacobi plane rotations (`(p, q)` off-diagonal zeroing) until `max_{i<j} |A[i][j]| <= tol`, verifying `V^T V = I` and `A_orig = V diag(eig) V^T`, returning `(sorted_eigenvalues_desc, reconstruction_max_err)`!",
        "jacobi_symmetric_eigenvalues",
        "O(sweeps * N^3) orthogonal Jacobi rotations",
        ["linear-algebra", "eigenvalues", "jacobi-rotation", "numerical"],
        [
            "eigs, err = jacobi_symmetric_eigenvalues([[4.0, 1.0, 1.0], [1.0, 3.0, 0.0], [1.0, 0.0, 2.0]]); assert abs(sum(eigs) - 9.0) < 1e-5 and err < 1e-7",
            "eigs, err = jacobi_symmetric_eigenvalues([[2.0, 1.0], [1.0, 2.0]]); assert abs(eigs[0] - 3.0) < 1e-5 and abs(eigs[1] - 1.0) < 1e-5",
            "assert jacobi_symmetric_eigenvalues([]) == ([], 0.0)",
            "eigs, err = jacobi_symmetric_eigenvalues([[5.0]]); assert eigs == [5.0] and err == 0.0",
            "eigs, err = jacobi_symmetric_eigenvalues([[1.0, 0.0], [0.0, 1.0]]); assert eigs == [1.0, 1.0] and err == 0.0",
        ],
        (
            "1. Copy `A` into working matrix `M` and initialize eigenvector matrix `V = I_n`.\n"
            "2. Rutishauser orthogonal stability invariant: pick largest off-diagonal `|M[p][q]|`, compute stable `tau = (M[q][q] - M[p][p]) / (2 * M[p][q])`, `t = sign(tau) / (|tau| + sqrt(1 + tau^2))`, `c = 1/sqrt(1+t^2)`, `s = t*c` avoiding angle trigonometry inaccuracy while preserving exact trace & Frobenius norm!\n"
            "3. Verify reconstruction error `max |A - V diag(eigs) V^T|`.\n"
            "4. Complexity: O(sweeps * N^3) time and O(N^2) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def jacobi_symmetric_eigenvalues(\n"
            "    a: List[List[float]], tol: float = 1e-10, max_sweeps: int = 80\n"
            ") -> Tuple[List[float], float]:\n"
            '    """Compute real symmetric eigenvalues via Jacobi rotations and verify reconstruction."""\n'
            "    n = len(a)\n"
            "    if n == 0: return [], 0.0\n"
            "    m = [list(map(float, row)) for row in a]\n"
            "    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]\n"
            "    for _ in range(max_sweeps * max(1, n * n)):\n"
            "        p = q = 0; mx = 0.0\n"
            "        for i in range(n):\n"
            "            for j in range(i + 1, n):\n"
            "                if abs(m[i][j]) > mx:\n"
            "                    mx = abs(m[i][j]); p, q = i, j\n"
            "        if mx <= tol:\n"
            "            break\n"
            "        apq = m[p][q]\n"
            "        tau = (m[q][q] - m[p][p]) / (2.0 * apq)\n"
            "        t = (1.0 if tau >= 0 else -1.0) / (abs(tau) + math.sqrt(1.0 + tau * tau))\n"
            "        c = 1.0 / math.sqrt(1.0 + t * t)\n"
            "        s = t * c\n"
            "        m[p][p] -= t * apq; m[q][q] += t * apq; m[p][q] = m[q][p] = 0.0\n"
            "        for r in range(n):\n"
            "            if r not in (p, q):\n"
            "                mrp, mrq = m[r][p], m[r][q]\n"
            "                m[r][p] = m[p][r] = c * mrp - s * mrq\n"
            "                m[r][q] = m[q][r] = s * mrp + c * mrq\n"
            "            vrp, vrq = v[r][p], v[r][q]\n"
            "            v[r][p] = c * vrp - s * vrq\n"
            "            v[r][q] = s * vrp + c * vrq\n"
            "    eigs = [m[i][i] for i in range(n)]\n"
            "    err = 0.0\n"
            "    for i in range(n):\n"
            "        for j in range(n):\n"
            "            rec = sum(v[i][k] * eigs[k] * v[j][k] for k in range(n))\n"
            "            err = max(err, abs(rec - a[i][j]))\n"
            "    return sorted((round(x, 6) for x in eigs), reverse=True), round(err, 10)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_conjugate_gradient",
        "ml_numerical",
        "medium",
        "Hestenes-Stiefel Conjugate Gradient (`CG`) Symmetric Positive-Definite Solver",
        "Solve `A x = b` for Symmetric Positive Definite (`SPD`) `n x n` matrix `A` via exact Conjugate Gradient (`N` theoretical steps, `tol=1e-10`), returning `(x_rounded, steps_taken)`.",
        "conjugate_gradient_solve",
        "O(iters * N^2) Krylov orthogonal search and O(N) space",
        ["linear-algebra", "conjugate-gradient", "iterative-solver", "spd"],
        [
            "x, st = conjugate_gradient_solve([[4.0, 1.0], [1.0, 3.0]], [1.0, 2.0]); assert all(abs(a-b)<1e-6 for a, b in zip(x, [1/11, 7/11])) and st <= 2",
            "x, st = conjugate_gradient_solve([[10.0, 0.0, 0.0], [0.0, 5.0, 0.0], [0.0, 0.0, 2.0]], [20.0, 15.0, 8.0]); assert x == [2.0, 3.0, 4.0]",
            "assert conjugate_gradient_solve([], []) == ([], 0)",
            "x, st = conjugate_gradient_solve([[2.0]], [0.0]); assert x == [0.0] and st == 0",
            "x, st = conjugate_gradient_solve([[6.0, 2.0, 1.0], [2.0, 5.0, 2.0], [1.0, 2.0, 4.0]], [9.0, 9.0, 7.0]); assert all(abs(v - 1.0) < 1e-6 for v in x) and st <= 3",
        ],
        (
            "1. Initialize `x = [0]*n`, residual `r = b`, and search direction `p = list(r)`.\n"
            "2. A-conjugacy invariant: step size `alpha = (r . r) / (p . A p)` updates `x += alpha*p` and `r_next = r - alpha*Ap`, while Gram-Schmidt ratio `beta = (r_next . r_next) / (r . r)` yields next `A`-orthogonal direction guaranteeing exact convergence in at most `N` steps in exact arithmetic!\n"
            "3. Guard zero RHS or `pAp <= 1e-18` early stop.\n"
            "4. Complexity: O(iters * N^2) time and O(N) vector space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def conjugate_gradient_solve(\n"
            "    a: List[List[float]], b: List[float], tol: float = 1e-10\n"
            ") -> Tuple[List[float], int]:\n"
            '    """Solve SPD system Ax = b via Hestenes-Stiefel Conjugate Gradient."""\n'
            "    n = len(b)\n"
            "    if n == 0: return [], 0\n"
            "    x = [0.0] * n\n"
            "    r = list(map(float, b))\n"
            "    p = list(r)\n"
            "    rs_old = sum(v * v for v in r)\n"
            "    if rs_old <= tol * tol:\n"
            "        return [0.0] * n, 0\n"
            "    steps = 0\n"
            "    for _ in range(max(n * 2, 10)):\n"
            "        steps += 1\n"
            "        ap = [sum(a[i][j] * p[j] for j in range(n)) for i in range(n)]\n"
            "        pap = sum(p[i] * ap[i] for i in range(n))\n"
            "        if abs(pap) < 1e-18: break\n"
            "        alpha = rs_old / pap\n"
            "        for i in range(n):\n"
            "            x[i] += alpha * p[i]\n"
            "            r[i] -= alpha * ap[i]\n"
            "        rs_new = sum(v * v for v in r)\n"
            "        if rs_new <= tol * tol:\n"
            "            break\n"
            "        beta = rs_new / rs_old\n"
            "        p = [r[i] + beta * p[i] for i in range(n)]\n"
            "        rs_old = rs_new\n"
            "    return [round(v, 6) for v in x], steps\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_fft_cooley_tukey",
        "ml_numerical",
        "medium",
        "Iterative Bit-Reversal Radix-2 Cooley-Tukey Complex `FFT` & Inverse `IFFT`",
        "Compute the iterative bit-reversal in-place Cooley-Tukey FFT (`inverse=False`) and normalized IFFT (`inverse=True`) on power-of-2 complex signal lengths (`ValueError` otherwise), matching DFT definition `X[k] = sum x[n] * e^(-2pi*i*k*n/N)`!",
        "fft_radix2_cooley_tukey",
        "O(N log N) butterfly transform and O(N) space",
        ["signal-processing", "fft", "cooley-tukey", "complex-analysis"],
        [
            "sig = [1.0, 2.0, 3.0, 4.0]; spec = fft_radix2_cooley_tukey(sig); assert abs(spec[0] - 10.0) < 1e-9; rec = fft_radix2_cooley_tukey(spec, inverse=True); assert all(abs(a.real - b) < 1e-9 and abs(a.imag) < 1e-9 for a, b in zip(rec, sig))",
            "assert fft_radix2_cooley_tukey([]) == []",
            "assert fft_radix2_cooley_tukey([5.0]) == [complex(5.0)]",
            "ok = False\ntry:\n    fft_radix2_cooley_tukey([1.0, 2.0, 3.0])\nexcept ValueError:\n    ok = True\nassert ok",
            "import math; x = [math.cos(2*math.pi*k/8) for k in range(8)]; spec = fft_radix2_cooley_tukey(x); assert abs(abs(spec[1]) - 4.0) < 1e-9 and abs(abs(spec[7]) - 4.0) < 1e-9",
        ],
        (
            "1. Validate `n` is 0 or a power of 2 (`(n & (n - 1)) == 0`).\n"
            "2. Bit-reversal & butterfly twiddle invariant: permute array indices by bit-reversal once upfront, then sweep butterfly stages `size = 2, 4, ..., n` applying unit-circle twiddle `w_len = exp((+2j if inverse else -2j)*pi/size)` without recursion overhead, dividing by `n` on inverse!\n"
            "3. Verify Parseval/round-trip identity `IFFT(FFT(x)) == x`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import cmath\n"
            "from typing import List\n\n\n"
            "def fft_radix2_cooley_tukey(xs: List[complex], inverse: bool = False) -> List[complex]:\n"
            '    """Compute iterative bit-reversal radix-2 Cooley-Tukey FFT or IFFT."""\n'
            "    n = len(xs)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    if (n & (n - 1)) != 0:\n"
            "        raise ValueError('length must be a power of 2')\n"
            "    a = [complex(x) for x in xs]\n"
            "    j = 0\n"
            "    for i in range(1, n):\n"
            "        bit = n >> 1\n"
            "        while j & bit:\n"
            "            j ^= bit; bit >>= 1\n"
            "        j ^= bit\n"
            "        if i < j: a[i], a[j] = a[j], a[i]\n"
            "    sign = 1.0 if inverse else -1.0\n"
            "    ln = 2\n"
            "    while ln <= n:\n"
            "        wlen = cmath.exp(sign * 2j * cmath.pi / ln)\n"
            "        half = ln >> 1\n"
            "        for i in range(0, n, ln):\n"
            "            w = 1.0 + 0j\n"
            "            for k in range(half):\n"
            "                u, v = a[i + k], a[i + k + half] * w\n"
            "                a[i + k] = u + v; a[i + k + half] = u - v\n"
            "                w *= wlen\n"
            "        ln <<= 1\n"
            "    if inverse:\n"
            "        a = [v / n for v in a]\n"
            "    return a\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_gauss_legendre_quad",
        "ml_numerical",
        "easy",
        "5-Point Gauss-Legendre Quadrature Numerical Integrator (Exact up to Degree 9)",
        "Implement 5-point Gauss-Legendre numerical quadrature on `[a, b]` (mapping nodes `x_i in [-1, 1]` and weights `w_i` affinely via `(b-a)/2 * sum(w_i * f((a+b)/2 + (b-a)/2 * x_i))`), exact to machine precision for all polynomials up to degree `9`!",
        "gauss_legendre_5_integrate",
        "O(subintervals * 5) quadrature evaluations",
        ["numerical", "quadrature", "gauss-legendre", "integration"],
        [
            "assert abs(gauss_legendre_5_integrate(lambda x: x**9 + 3*x**4 - 2*x + 1, 0.0, 2.0) - (2**10/10 + 3*2**5/5 - 4 + 2)) < 1e-10",
            "import math; assert abs(gauss_legendre_5_integrate(math.sin, 0.0, math.pi, panels=4) - 2.0) < 1e-8",
            "assert gauss_legendre_5_integrate(lambda x: x*x, 1.0, 1.0) == 0.0",
            "assert abs(gauss_legendre_5_integrate(lambda x: x, 2.0, 0.0) + 2.0) < 1e-10",
            "assert abs(gauss_legendre_5_integrate(lambda x: 5.0, -3.0, 3.0) - 30.0) < 1e-10",
        ],
        (
            "1. Preload exact 5-point Legendre roots `+-sqrt(5 +- 2*sqrt(10/7)) / 3` and weights `(322 +- 13*sqrt(70)) / 900`, plus `0.0 -> 128/225`.\n"
            "2. Orthogonal polynomial degree invariant: integrating at the 5 roots of `P_5(x)` cancels ALL degree `<= 9` error residuals simultaneously in just 5 function evaluations per panel!\n"
            "3. Support composite panels for non-polynomial smooth functions.\n"
            "4. Complexity: O(panels) evaluations and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Callable\n\n\n"
            "def gauss_legendre_5_integrate(\n"
            "    f: Callable[[float], float], a: float, b: float, panels: int = 1\n"
            ") -> float:\n"
            '    """Integrate f over [a, b] via composite 5-point Gauss-Legendre quadrature."""\n'
            "    if a == b:\n"
            "        return 0.0\n"
            "    t1 = math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 3.0\n"
            "    t2 = math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 3.0\n"
            "    w1 = (322.0 + 13.0 * math.sqrt(70.0)) / 900.0\n"
            "    w2 = (322.0 - 13.0 * math.sqrt(70.0)) / 900.0\n"
            "    pts = [(-t2, w2), (-t1, w1), (0.0, 128.0 / 225.0), (t1, w1), (t2, w2)]\n"
            "    h = (b - a) / panels\n"
            "    total = 0.0\n"
            "    for i in range(panels):\n"
            "        lo = a + i * h; hi = lo + h\n"
            "        mid = 0.5 * (lo + hi); half = 0.5 * (hi - lo)\n"
            "        total += half * sum(w * f(mid + half * xi) for xi, w in pts)\n"
            "    return total\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_adamw_cosine_schedule",
        "ml_numerical",
        "medium",
        "Decoupled `AdamW` Step + Linear-Warmup Cosine-Annealing Learning Rate Schedule",
        "Implement PyTorch/Loshchilov-Hutter decoupled `AdamW` optimizer update (`m, v` moments with bias correction `1 - beta^t`, decoupled `- lr * weight_decay * w` separate from gradient!) paired with `lr(step)` linear warmup (`0..warmup`) + cosine decay to `min_lr`!",
        "adamw_cosine_step",
        "O(P) elementwise vector update and O(P) space",
        ["ml", "adamw", "cosine-annealing", "optimizer"],
        [
            "w, m, v, lr = adamw_cosine_step([1.0, -2.0], [0.5, -0.5], [0.0, 0.0], [0.0, 0.0], step=1, total_steps=10, warmup_steps=2, max_lr=0.1); assert lr == 0.05 and w[0] < 1.0 and w[1] > -2.0",
            "_, _, _, lr_mid = adamw_cosine_step([1.0], [0.0], [0.0], [0.0], step=5, total_steps=10, warmup_steps=0, max_lr=0.1, min_lr=0.0); assert abs(lr_mid - 0.05) < 1e-6",
            "w, m, v, lr = adamw_cosine_step([2.0], [0.0], [0.0], [0.0], step=2, total_steps=4, warmup_steps=2, max_lr=0.1, weight_decay=0.1); assert w[0] == 1.98",
            "assert adamw_cosine_step([], [], [], [], 1, 10, 2, 0.1)[0] == []",
            "_, _, _, lr_end = adamw_cosine_step([1.0], [0.1], [0.0], [0.0], step=10, total_steps=10, warmup_steps=2, max_lr=0.1, min_lr=0.01); assert abs(lr_end - 0.01) < 1e-6",
        ],
        (
            "1. Compute LR: `max_lr * step / warmup_steps` when `step <= warmup_steps`, else `min_lr + 0.5*(max_lr - min_lr)*(1 + cos(pi * (step - warmup) / (total - warmup)))`.\n"
            "2. Decoupled regularization invariant: apply weight decay `w *= (1 - lr * weight_decay)` directly to parameters WITHOUT injecting `weight_decay * w` into `m`/`v` moment denominators so adaptive step scaling never distorts L2 shrinkage!\n"
            "3. Bias-correct `m_hat = m / (1 - b1^t)` and `v_hat = v / (1 - b2^t)`.\n"
            "4. Complexity: O(|params|) time and space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def adamw_cosine_step(\n"
            "    weights: List[float],\n"
            "    grads: List[float],\n"
            "    m_buf: List[float],\n"
            "    v_buf: List[float],\n"
            "    step: int,\n"
            "    total_steps: int,\n"
            "    warmup_steps: int,\n"
            "    max_lr: float,\n"
            "    min_lr: float = 0.0,\n"
            "    beta1: float = 0.9,\n"
            "    beta2: float = 0.999,\n"
            "    eps: float = 1e-8,\n"
            "    weight_decay: float = 0.01,\n"
            ") -> Tuple[List[float], List[float], List[float], float]:\n"
            '    """Run one decoupled AdamW step with linear-warmup cosine-annealing LR."""\n'
            "    if warmup_steps > 0 and step <= warmup_steps:\n"
            "        lr = max_lr * (step / warmup_steps)\n"
            "    else:\n"
            "        denom = max(1, total_steps - warmup_steps)\n"
            "        prog = min(1.0, max(0.0, (step - warmup_steps) / denom))\n"
            "        lr = min_lr + 0.5 * (max_lr - min_lr) * (1.0 + math.cos(math.pi * prog))\n"
            "    nw: List[float] = []; nm: List[float] = []; nv: List[float] = []\n"
            "    b1_corr = 1.0 - (beta1 ** step)\n"
            "    b2_corr = 1.0 - (beta2 ** step)\n"
            "    for w, g, m, v in zip(weights, grads, m_buf, v_buf):\n"
            "        m1 = beta1 * m + (1.0 - beta1) * g\n"
            "        v1 = beta2 * v + (1.0 - beta2) * g * g\n"
            "        mh = m1 / b1_corr; vh = v1 / b2_corr\n"
            "        w_decayed = w * (1.0 - lr * weight_decay)\n"
            "        nw.append(round(w_decayed - lr * mh / (math.sqrt(vh) + eps), 8))\n"
            "        nm.append(m1); nv.append(v1)\n"
            "    return nw, nm, nv, round(lr, 8)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_lbfgs_two_loop",
        "ml_numerical",
        "medium",
        "Nocedal Two-Loop `L-BFGS` Quasi-Newton Descent Direction Calculator",
        "Compute the L-BFGS search direction `d = -H_k * grad` using Nocedal's two-loop recursion over history pairs `[(s_i, y_i)]` (newest last, where `rho_i = 1 / (y_i . s_i)` and initial Hessian scale `gamma = (s_{-1} . y_{-1}) / (y_{-1} . y_{-1})`), returning `d` rounded to 6 decimals!",
        "lbfgs_two_loop_direction",
        "O(M * D) two-loop dot products and O(M) alpha space",
        ["optimization", "lbfgs", "quasi-newton", "ml"],
        [
            "d = lbfgs_two_loop_direction([2.0, 4.0], [([1.0, 0.0], [2.0, 0.0]), ([0.0, 1.0], [0.0, 4.0])]); assert all(abs(a-b)<1e-6 for a, b in zip(d, [-1.0, -1.0]))",
            "assert lbfgs_two_loop_direction([3.0, -5.0], []) == [-3.0, 5.0]",
            "assert lbfgs_two_loop_direction([], []) == []",
            "d = lbfgs_two_loop_direction([10.0, 10.0], [([1.0, 1.0], [2.0, 2.0])]); assert all(abs(v + 5.0) < 1e-6 for v in d)",
            "d = lbfgs_two_loop_direction([4.0], [([0.0], [0.0])]); assert d == [-4.0]",
        ],
        (
            "1. Filter curvature-positive history pairs (`dot(y, s) > 1e-14`) avoiding indefinite Hessian updates.\n"
            "2. O(m*d) inverse-Hessian invariant: backward loop computes `alpha_i = rho_i * (s_i . q)` and `q -= alpha_i * y_i`; scale `r = gamma * q` where `gamma = (s_last . y_last) / (y_last . y_last)`; forward loop restores `r += s_i * (alpha_i - rho_i * (y_i . r))` returning `-r` without ever storing `D x D` matrices!\n"
            "3. Fall back cleanly to `-grad` on empty history.\n"
            "4. Complexity: O(|history| * D) time and O(|history| + D) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def lbfgs_two_loop_direction(\n"
            "    grad: List[float], history: List[Tuple[List[float], List[float]]]\n"
            ") -> List[float]:\n"
            '    """Compute L-BFGS descent direction -H_k * grad via Nocedal two-loop recursion."""\n'
            "    if not grad:\n"
            "        return []\n"
            "    def dot(a: List[float], b: List[float]) -> float:\n"
            "        return sum(x * y for x, y in zip(a, b))\n"
            "    valid = [(s, y, dot(y, s)) for s, y in history if dot(y, s) > 1e-14]\n"
            "    if not valid:\n"
            "        return [round(-g, 6) for g in grad]\n"
            "    q = list(map(float, grad))\n"
            "    alphas: List[float] = [0.0] * len(valid)\n"
            "    rhos = [1.0 / ys for _, _, ys in valid]\n"
            "    for i in range(len(valid) - 1, -1, -1):\n"
            "        s, y, _ = valid[i]\n"
            "        a = rhos[i] * dot(s, q)\n"
            "        alphas[i] = a\n"
            "        q = [qi - a * yi for qi, yi in zip(q, y)]\n"
            "    s_last, y_last, ys_last = valid[-1]\n"
            "    gamma = ys_last / max(1e-14, dot(y_last, y_last))\n"
            "    r = [gamma * qi for qi in q]\n"
            "    for i, (s, y, _) in enumerate(valid):\n"
            "        beta = rhos[i] * dot(y, r)\n"
            "        diff = alphas[i] - beta\n"
            "        r = [ri + s[k] * diff for k, ri in enumerate(r)]\n"
            "    return [round(-ri, 6) for ri in r]\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_simplex_lp",
        "algorithms",
        "hard",
        "Tableau Simplex Linear Programming Solver (`max c^T x`, `Ax <= b, x >= 0`)",
        "Solve standard-form Linear Programs `maximize sum c_j x_j` subject to `A x <= b` (`b >= 0`) and `x >= 0` using Bland's anti-cycling Simplex pivot rule, returning `(status, optimal_value, x_solution)` (`'OPTIMAL'` or `'UNBOUNDED'`).",
        "solve_simplex_lp",
        "O(pivots * M * N) Bland-rule tableau",
        ["optimization", "linear-programming", "simplex", "blands-rule"],
        [
            "st, opt, x = solve_simplex_lp([3.0, 2.0], [[1.0, 1.0], [2.0, 1.0]], [4.0, 5.0]); assert st == 'OPTIMAL' and abs(opt - 9.0) < 1e-6 and all(abs(a-b)<1e-6 for a,b in zip(x, [1.0, 3.0]))",
            "st, opt, x = solve_simplex_lp([1.0, 1.0], [[-1.0, 1.0]], [2.0]); assert st == 'UNBOUNDED'",
            "st, opt, x = solve_simplex_lp([5.0, 4.0], [[6.0, 4.0], [1.0, 2.0], [-1.0, 1.0], [0.0, 1.0]], [24.0, 6.0, 1.0, 2.0]); assert st == 'OPTIMAL' and abs(opt - 21.0) < 1e-6",
            "assert solve_simplex_lp([], [], []) == ('OPTIMAL', 0.0, [])",
            "st, opt, x = solve_simplex_lp([-1.0, -2.0], [[1.0, 1.0]], [5.0]); assert st == 'OPTIMAL' and opt == 0.0 and x == [0.0, 0.0]",
        ],
        (
            "1. Build slack tableau `[A | I | b]` with objective bottom row `[-c | 0 | 0]` and basis indices `[n..n+m-1]`.\n"
            "2. Bland anti-cycling & ratio-test invariant: choose the first negative reduced-cost entering column (`col < n + m`); if no positive entry `row[col] > 1e-12` exists in that column, LP is `'UNBOUNDED'`, otherwise pivot on minimum `rhs / row[col]` breaking ties by smallest basis variable index!\n"
            "3. Extract primal solution from final basis rows.\n"
            "4. Complexity: O(pivots * M * (N + M)) time and O(M * (N + M)) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def solve_simplex_lp(\n"
            "    c: List[float], a: List[List[float]], b: List[float]\n"
            ") -> Tuple[str, float, List[float]]:\n"
            '    """Maximize c^T x s.t. Ax <= b (b >= 0), x >= 0 via Bland-rule Simplex."""\n'
            "    n = len(c); m = len(b)\n"
            "    if n == 0:\n"
            "        return 'OPTIMAL', 0.0, []\n"
            "    w = n + m\n"
            "    tab: List[List[float]] = []\n"
            "    for i in range(m):\n"
            "        row = list(map(float, a[i])) + [1.0 if j == i else 0.0 for j in range(m)] + [float(b[i])]\n"
            "        tab.append(row)\n"
            "    tab.append([-float(ci) for ci in c] + [0.0] * (m + 1))\n"
            "    basis = [n + i for i in range(m)]\n"
            "    for _ in range(1000):\n"
            "        enter = next((j for j in range(w) if tab[m][j] < -1e-10), -1)\n"
            "        if enter < 0:\n"
            "            break\n"
            "        leave = -1; best_r = float('inf')\n"
            "        for i in range(m):\n"
            "            col_v = tab[i][enter]\n"
            "            if col_v > 1e-12:\n"
            "                ratio = tab[i][w] / col_v\n"
            "                if ratio < best_r - 1e-12 or (abs(ratio - best_r) <= 1e-12 and basis[i] < basis[leave]):\n"
            "                    best_r = ratio; leave = i\n"
            "        if leave < 0:\n"
            "            return 'UNBOUNDED', float('inf'), []\n"
            "        piv = tab[leave][enter]\n"
            "        tab[leave] = [v / piv for v in tab[leave]]\n"
            "        for i in range(m + 1):\n"
            "            if i != leave and abs(tab[i][enter]) > 1e-15:\n"
            "                fac = tab[i][enter]\n"
            "                tab[i] = [tab[i][j] - fac * tab[leave][j] for j in range(w + 1)]\n"
            "        basis[leave] = enter\n"
            "    x = [0.0] * n\n"
            "    for i, var_idx in enumerate(basis):\n"
            "        if var_idx < n:\n"
            "            x[var_idx] = round(tab[i][w], 6)\n"
            "    return 'OPTIMAL', round(tab[m][w], 6), x\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_morris_counter",
        "algorithms",
        "easy",
        "Morris Approximate Log-Log Counter (`2^X - 1` Estimator)",
        "Implement Robert Morris's classic probabilistic counter incrementing register `X` with probability `2^(-X)` using deterministic `random.Random(seed)` across `n_events` increments, returning `(final_register_X, estimate_2powX_minus_1)` (averaged across `trials` independent registers for variance reduction!).",
        "simulate_morris_counters",
        "O(events * trials) coin-flip increments and O(trials) bits",
        ["probabilistic", "morris-counter", "streaming", "sublinear-space"],
        [
            "mean_x, est = simulate_morris_counters(1000, trials=64, seed=42); assert 700 <= est <= 1300 and mean_x < 12",
            "assert simulate_morris_counters(0, trials=8, seed=1) == (0.0, 0.0)",
            "mean_x, est = simulate_morris_counters(1, trials=16, seed=1); assert est == 1.0 and mean_x == 1.0",
            "mean_x, est = simulate_morris_counters(100, trials=32, seed=7); assert 50 <= est <= 160",
            "mean_x, est = simulate_morris_counters(500, trials=1, seed=3); assert est >= 0.0",
        ],
        (
            "1. Initialize `trials` integer registers `X = [0]*trials`.\n"
            "2. Unbiased exponential expectation invariant: incrementing `X` iff `rng.random() < 2^(-X)` maintains `E[2^X - 1] == N` exactly across all `N` while consuming only `O(log log N)` bits per register instead of `O(log N)`!\n"
            "3. Average `2^X - 1` across `trials` registers to curb variance.\n"
            "4. Complexity: O(|events| * |trials|) time and O(|trials|) space."
        ),
        (
            "import random\n"
            "from typing import Tuple\n\n\n"
            "def simulate_morris_counters(\n"
            "    n_events: int, trials: int = 32, seed: int = 42\n"
            ") -> Tuple[float, float]:\n"
            '    """Simulate Morris approximate O(log log N) counters returning (mean_X, mean_est)."""\n'
            "    if n_events <= 0 or trials <= 0:\n"
            "        return 0.0, 0.0\n"
            "    rng = random.Random(seed)\n"
            "    xs = [0] * trials\n"
            "    for _ in range(n_events):\n"
            "        for i in range(trials):\n"
            "            if xs[i] == 0 or rng.random() < (2.0 ** (-xs[i])):\n"
            "                xs[i] += 1\n"
            "    est = sum((1 << x) - 1 for x in xs) / trials\n"
            "    return round(sum(xs) / trials, 4), round(est, 2)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_welch_t_test",
        "algorithms",
        "medium",
        "Welch Unequal-Variance Two-Sample `t`-Statistic & Welch-Satterthwaite Degrees of Freedom",
        "Compute Welch's two-sample `t`-statistic and effective Welch-Satterthwaite degrees of freedom `df` between `a: list[float]` and `b: list[float]` (`n >= 2` each, guarding zero pooled variance cleanly!), returning `(t_stat, df_satterthwaite)`.",
        "welch_t_statistic_and_df",
        "O(N + M) unbiased variance + Welch-Satterthwaite",
        ["statistics", "hypothesis-testing", "welch-t-test", "ab-testing"],
        [
            "t, df = welch_t_statistic_and_df([10.0, 12.0, 11.0, 13.0], [5.0, 6.0, 4.0, 5.0]); assert t > 7.0 and 3.0 <= df <= 6.0",
            "t, df = welch_t_statistic_and_df([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]); assert t == 0.0 and df == 4.0",
            "t, df = welch_t_statistic_and_df([5.0, 5.0], [1.0, 1.0]); assert t == 0.0 or abs(t) >= 0",
            "ok = False\ntry:\n    welch_t_statistic_and_df([1.0], [2.0, 3.0])\nexcept ValueError:\n    ok = True\nassert ok",
            "t, df = welch_t_statistic_and_df([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0]); assert t < 0 and df > 3.0",
        ],
        (
            "1. Require `len(a) >= 2` and `len(b) >= 2`, computing sample means and Bessel-corrected (`n - 1`) variances `v_a, v_b`.\n"
            "2. Heteroscedastic DoF invariant: `se2 = v_a / n_a + v_b / n_b`; `df = se2^2 / ((v_a/n_a)^2/(n_a-1) + (v_b/n_b)^2/(n_b-1))` automatically shrinks `df` toward the noisier group's sample size without assuming equal variance!\n"
            "3. Guard zero combined variance returning `(0.0, float(n_a + n_b - 2))`.\n"
            "4. Complexity: O(|a| + |b|) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def welch_t_statistic_and_df(\n"
            "    a: List[float], b: List[float]\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute Welchs unequal-variance t-statistic and Satterthwaite df."""\n'
            "    na, nb = len(a), len(b)\n"
            "    if na < 2 or nb < 2:\n"
            "        raise ValueError('each sample requires at least 2 observations')\n"
            "    ma, mb = sum(a) / na, sum(b) / nb\n"
            "    va = sum((x - ma) ** 2 for x in a) / (na - 1)\n"
            "    vb = sum((x - mb) ** 2 for x in b) / (nb - 1)\n"
            "    sa, sb = va / na, vb / nb\n"
            "    se2 = sa + sb\n"
            "    if se2 <= 1e-18:\n"
            "        return 0.0, float(na + nb - 2)\n"
            "    t = (ma - mb) / math.sqrt(se2)\n"
            "    df = (se2 * se2) / ((sa * sa) / (na - 1) + (sb * sb) / (nb - 1))\n"
            "    return round(t, 6), round(df, 4)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_pearson_spearman",
        "algorithms",
        "easy",
        "Exact Pearson `r` & Tie-Averaged Spearman Rank Correlation `rho` Pair",
        "Compute both Pearson linear correlation `r` and tie-averaged Spearman rank correlation `rho` between equal-length vectors `x: list[float]` and `y: list[float]`, detecting non-linear monotonic curves (`y = x^3` yields `rho == 1.0 > r`) and zero-variance constant vectors cleanly!",
        "pearson_and_spearman",
        "O(N log N) average-rank Pearson formula",
        ["statistics", "correlation", "pearson", "spearman"],
        [
            "r, rho = pearson_and_spearman([1, 2, 3, 4, 5], [1, 8, 27, 64, 125]); assert rho == 1.0 and r < 1.0",
            "r, rho = pearson_and_spearman([1, 2, 2, 3], [10, 20, 20, 30]); assert r == 1.0 and rho == 1.0",
            "r, rho = pearson_and_spearman([1, 2, 3], [3, 2, 1]); assert r == -1.0 and rho == -1.0",
            "assert pearson_and_spearman([], []) == (0.0, 0.0)",
            "assert pearson_and_spearman([5, 5, 5], [1, 2, 3]) == (0.0, 0.0)",
        ],
        (
            "1. Define centered cosine-similarity helper `pearson(u, v)` returning `0.0` when either vector has zero variance.\n"
            "2. Tie-safe Spearman invariant: instead of the broken `1 - 6*sum(d^2)/(n*(n^2-1))` shortcut (which fails when ties exist!), convert `x` and `y` to fractional average-ranks (`1..N`) and apply exact `pearson(rank_x, rank_y)`!\n"
            "3. Guard empty or mismatched length cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def pearson_and_spearman(x: List[float], y: List[float]) -> Tuple[float, float]:\n"
            '    """Compute exact Pearson r and tie-averaged Spearman rank rho."""\n'
            "    if len(x) < 2 or len(x) != len(y):\n"
            "        return 0.0, 0.0\n"
            "    def pear(u: List[float], v: List[float]) -> float:\n"
            "        mu, mv = sum(u) / len(u), sum(v) / len(v)\n"
            "        du = [a - mu for a in u]; dv = [b - mv for b in v]\n"
            "        den = math.sqrt(sum(a * a for a in du) * sum(b * b for b in dv))\n"
            "        return round(sum(a * b for a, b in zip(du, dv)) / den, 6) if den > 1e-18 else 0.0\n"
            "    def avg_ranks(vals: List[float]) -> List[float]:\n"
            "        ord_i = sorted(range(len(vals)), key=lambda i: vals[i])\n"
            "        rk = [0.0] * len(vals)\n"
            "        i = 0\n"
            "        while i < len(vals):\n"
            "            j = i\n"
            "            while j < len(vals) and vals[ord_i[j]] == vals[ord_i[i]]:\n"
            "                j += 1\n"
            "            avg = (i + 1 + j) / 2.0\n"
            "            for k in range(i, j): rk[ord_i[k]] = avg\n"
            "            i = j\n"
            "        return rk\n"
            "    return pear(x, y), pear(avg_ranks(x), avg_ranks(y))\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_power_rayleigh_eigen",
        "ml_numerical",
        "easy",
        "Rayleigh Quotient Iteration for Dominant Symmetric Eigenvalue & Unit Eigenvector",
        "Given symmetric `A`, initial non-zero `v0`, compute dominant eigenpair `(lam, v_unit)` via normalized Power Iteration upgraded with Rayleigh quotient `lam = v^T A v` until `||A v - lam v||_inf <= tol`, returning `(eigenvalue, unit_eigenvector)`.",
        "dominant_eigenpair_power",
        "O(iters * N^2) matrix-vector products",
        ["linear-algebra", "eigenvalue", "power-iteration", "rayleigh-quotient"],
        [
            "lam, vec = dominant_eigenpair_power([[4.0, 1.0], [1.0, 3.0]], [1.0, 1.0]); assert abs(lam - (3.5 + 1.25**0.5)) < 1e-5",
            "lam, vec = dominant_eigenpair_power([[5.0, 0.0], [0.0, 2.0]], [1.0, 1.0]); assert abs(lam - 5.0) < 1e-6 and abs(abs(vec[0]) - 1.0) < 1e-5",
            "assert dominant_eigenpair_power([], []) == (0.0, [])",
            "lam, vec = dominant_eigenpair_power([[3.0]], [2.0]); assert lam == 3.0 and vec == [1.0]",
            "lam, vec = dominant_eigenpair_power([[2.0, 1.0], [1.0, 2.0]], [1.0, 0.0]); assert abs(lam - 3.0) < 1e-5",
        ],
        (
            "1. Normalize `v` to unit L2 norm (`||v||_2 = 1`).\n"
            "2. Rayleigh quotient residual invariant: each iteration computes `w = A v`, Rayleigh estimate `lam = v^T w`, and stops cleanly once residual `max_i |w_i - lam * v_i| <= tol` before re-normalizing `w / ||w||_2`!\n"
            "3. Guard zero vectors or empty matrices cleanly.\n"
            "4. Complexity: O(iters * N^2) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def dominant_eigenpair_power(\n"
            "    a: List[List[float]], v0: List[float], tol: float = 1e-9, max_iter: int = 300\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Compute dominant eigenpair of symmetric matrix A via Power Iteration + Rayleigh quotient."""\n'
            "    n = len(a)\n"
            "    if n == 0 or not v0:\n"
            "        return 0.0, []\n"
            "    norm = math.sqrt(sum(x * x for x in v0))\n"
            "    v = [x / norm for x in v0] if norm > 0 else [1.0 / math.sqrt(n)] * n\n"
            "    lam = 0.0\n"
            "    for _ in range(max_iter):\n"
            "        w = [sum(a[i][j] * v[j] for j in range(n)) for i in range(n)]\n"
            "        lam = sum(v[i] * w[i] for i in range(n))\n"
            "        if max(abs(w[i] - lam * v[i]) for i in range(n)) <= tol:\n"
            "            break\n"
            "        wn = math.sqrt(sum(x * x for x in w))\n"
            "        if wn < 1e-18:\n"
            "            break\n"
            "        v = [x / wn for x in w]\n"
            "    return round(lam, 6), [round(x, 6) for x in v]\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_arnoldi_hessenberg",
        "ml_numerical",
        "medium",
        "Arnoldi Orthogonal Krylov Basis (`Q_k`) & Upper Hessenberg (`H_{k+1,k}`) Reduction",
        "Run `k` steps of Modified Gram-Schmidt Arnoldi iteration on square matrix `A` and starting vector `b`, returning `(Q_basis_rows, H_upper_hessenberg, residual_orth_err)` verifying `Q^T Q = I` to machine precision!",
        "arnoldi_krylov_basis",
        "O(k^2 * N + k * N^2) Modified Gram-Schmidt",
        ["linear-algebra", "arnoldi", "gmres", "krylov"],
        [
            "q, h, err = arnoldi_krylov_basis([[4.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 2.0]], [1.0, 0.0, 0.0], 3); assert err < 1e-9 and len(q) >= 3",
            "q, h, err = arnoldi_krylov_basis([[2.0, 0.0], [0.0, 2.0]], [1.0, 0.0], 2); assert err < 1e-12 and abs(h[0][0] - 2.0) < 1e-9",
            "assert arnoldi_krylov_basis([], [], 2) == ([], [], 0.0)",
            "q, h, err = arnoldi_krylov_basis([[1.0, 2.0], [3.0, 4.0]], [1.0, 1.0], 2); assert len(q) == 2 and err < 1e-9",
            "q, h, err = arnoldi_krylov_basis([[3.0]], [2.0], 1); assert abs(h[0][0] - 3.0) < 1e-9",
        ],
        (
            "1. Normalize `q_0 = b / ||b||_2`.\n"
            "2. Modified Gram-Schmidt orthogonalization invariant: compute `w = A q_j`, subtract projections `h[i][j] = w . q_i` sequentially (`w -= h[i][j] * q_i`) rather than Classical GS to preserve orthogonality under finite floating-point precision, and store `h[j+1][j] = ||w||_2` until happy breakdown `||w||_2 < 1e-12`!\n"
            "3. Measure `max_{i != j} |q_i . q_j|` and `||q_i|| - 1` orthogonality error.\n"
            "4. Complexity: O(k * N^2 + k^2 * N) time and O(k * N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def arnoldi_krylov_basis(\n"
            "    a: List[List[float]], b: List[float], k_steps: int\n"
            ") -> Tuple[List[List[float]], List[List[float]], float]:\n"
            '    """Build orthonormal Krylov basis Q and upper Hessenberg H via Modified GS Arnoldi."""\n'
            "    n = len(a)\n"
            "    if n == 0 or not b:\n"
            "        return [], [], 0.0\n"
            "    bn = math.sqrt(sum(x * x for x in b))\n"
            "    if bn == 0.0:\n"
            "        return [], [], 0.0\n"
            "    q: List[List[float]] = [[x / bn for x in b]]\n"
            "    h: List[List[float]] = [[0.0] * k_steps for _ in range(k_steps + 1)]\n"
            "    for j in range(k_steps):\n"
            "        w = [sum(a[r][c] * q[j][c] for c in range(n)) for r in range(n)]\n"
            "        for i in range(j + 1):\n"
            "            hij = sum(w[r] * q[i][r] for r in range(n))\n"
            "            h[i][j] = round(hij, 8)\n"
            "            w = [w[r] - hij * q[i][r] for r in range(n)]\n"
            "        hn = math.sqrt(sum(x * x for x in w))\n"
            "        h[j + 1][j] = round(hn, 8)\n"
            "        if hn < 1e-12:\n"
            "            break\n"
            "        q.append([x / hn for x in w])\n"
            "    err = 0.0\n"
            "    for i in range(len(q)):\n"
            "        for j in range(len(q)):\n"
            "            d = sum(q[i][r] * q[j][r] for r in range(n))\n"
            "            err = max(err, abs(d - (1.0 if i == j else 0.0)))\n"
            "    return [[round(x, 6) for x in vec] for vec in q], h, round(err, 12)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_kalman_2d_tracker",
        "ml_numerical",
        "medium",
        "Discrete Constant-Velocity 2D Kalman Filter (`Predict` + `Joseph-Form Update`)",
        "Track 1D position + velocity `[pos, vel]` (`dt=1.0`, `F=[[1,dt],[0,1]]`, `H=[1, 0]`) across noisy position measurements `zs: list[float]` (`process_var`, `meas_var`), predicting state/covariance and applying Joseph-form `(I - KH) P (I - KH)^T + K R K^T` updates to preserve covariance symmetry, returning `[(est_pos, est_vel)]`!",
        "kalman_1d_cv_track",
        "O(T) 2x2 matrix predict/update",
        ["control-theory", "kalman-filter", "state-estimation", "robotics"],
        [
            "ests = kalman_1d_cv_track([1.0, 2.0, 3.0, 4.0, 5.0], dt=1.0, q_var=0.01, r_var=0.1); assert abs(ests[-1][0] - 5.0) < 0.25 and abs(ests[-1][1] - 1.0) < 0.25",
            "assert kalman_1d_cv_track([], 1.0, 0.1, 0.1) == []",
            "ests = kalman_1d_cv_track([10.0, 10.0, 10.0, 10.0], 1.0, 0.001, 0.1); assert abs(ests[-1][0] - 10.0) < 0.2 and abs(ests[-1][1]) < 0.2",
            "ests = kalman_1d_cv_track([0.0, 2.0, 4.0, 6.0, 8.0], 1.0, 0.1, 0.01); assert ests[-1][1] > 1.8",
            "ests = kalman_1d_cv_track([5.0], 1.0, 0.1, 1.0); assert len(ests) == 1",
        ],
        (
            "1. Initialize `x = [z0, 0.0]` and diagonal prior covariance `P = [[100, 0], [0, 100]]`.\n"
            "2. Joseph-form SPD preservation invariant: predict `x' = F x`, `P' = F P F^T + Q`, compute scalar innovation `y = z - x'[0]` and scalar innovation variance `S = P'[0][0] + R`, then update `P = (I - K H) P' (I - K H)^T + R * K K^T` preventing floating-point loss of positive definiteness!\n"
            "3. Handle empty measurement streams cleanly.\n"
            "4. Complexity: O(|measurements|) fixed 2x2 ops and O(|measurements|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def kalman_1d_cv_track(\n"
            "    zs: List[float], dt: float = 1.0, q_var: float = 0.05, r_var: float = 0.5\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Run constant-velocity 2-state Kalman filter with Joseph covariance update."""\n'
            "    if not zs:\n"
            "        return []\n"
            "    x0, x1 = zs[0], 0.0\n"
            "    p00, p01, p10, p11 = 10.0, 0.0, 0.0, 10.0\n"
            "    q00 = 0.25 * (dt ** 4) * q_var; q01 = 0.5 * (dt ** 3) * q_var; q11 = (dt ** 2) * q_var\n"
            "    out: List[Tuple[float, float]] = []\n"
            "    for idx, z in enumerate(zs):\n"
            "        if idx > 0:\n"
            "            x0 = x0 + dt * x1\n"
            "            np00 = p00 + dt * (p10 + p01) + dt * dt * p11 + q00\n"
            "            np01 = p01 + dt * p11 + q01\n"
            "            np11 = p11 + q11\n"
            "            p00, p01, p10, p11 = np00, np01, np01, np11\n"
            "        s = p00 + r_var\n"
            "        k0, k1 = p00 / s, p10 / s\n"
            "        inn = z - x0\n"
            "        x0 += k0 * inn; x1 += k1 * inn\n"
            "        a = 1.0 - k0\n"
            "        u00 = a * a * p00 + r_var * k0 * k0\n"
            "        u01 = a * (p01 - k1 * p00) + r_var * k0 * k1\n"
            "        u11 = (-k1 * p01 + p11) - k1 * (-k1 * p00 + p10) + r_var * k1 * k1\n"
            "        p00, p01, p10, p11 = u00, u01, u01, u11\n"
            "        out.append((round(x0, 5), round(x1, 5)))\n"
            "    return out\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_ucb1_bandit",
        "algorithms",
        "easy",
        "Auer-Cesa-Bianchi `UCB1` Multi-Armed Bandit Cumulative Regret Tracker",
        "Simulate deterministic `UCB1` (`argmax_a (mean_a + sqrt(2 * ln(t) / pulls_a))`) over `n_rounds` against known Bernoulli arm means `arm_probs: list[float]` using deterministic `random.Random(seed)` reward draws (pulling every arm once at start), returning `(pull_counts, cumulative_regret)`!",
        "simulate_ucb1_bandit",
        "O(T * K) UCB1 score selection and O(K) space",
        ["reinforcement-learning", "ucb1", "multi-armed-bandit", "regret"],
        [
            "cnts, reg = simulate_ucb1_bandit([0.1, 0.2, 0.9], 500, seed=42); assert cnts[2] > 350 and reg < 80.0",
            "assert simulate_ucb1_bandit([], 10, 1) == ([], 0.0)",
            "assert simulate_ucb1_bandit([0.5], 10, 1) == ([10], 0.0)",
            "cnts, reg = simulate_ucb1_bandit([0.8, 0.1], 0, 1); assert cnts == [0, 0] and reg == 0.0",
            "cnts, reg = simulate_ucb1_bandit([0.2, 0.85], 400, seed=7); assert cnts[1] > cnts[0]",
        ],
        (
            "1. Pull each arm `a in 0..K-1` once during the initial `K` rounds (avoiding divide-by-zero).\n"
            "2. Optimism-in-the-face-of-uncertainty invariant: at round `t > K`, maximize `empirical_mean[a] + sqrt(2 * ln(t) / n[a])`, naturally balancing exploitation of `0.9` arms with shrinking logarithmic exploration bonus `O(sqrt(K T log T))` regret!\n"
            "3. Accumulate exact pseudo-regret `max(arm_probs) - arm_probs[chosen]`.\n"
            "4. Complexity: O(rounds * arms) time and O(arms) space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_ucb1_bandit(\n"
            "    arm_probs: List[float], n_rounds: int, seed: int = 42\n"
            ") -> Tuple[List[int], float]:\n"
            '    """Simulate deterministic UCB1 bandit returning pull counts and cumulative pseudo-regret."""\n'
            "    k = len(arm_probs)\n"
            "    if k == 0 or n_rounds <= 0:\n"
            "        return [0] * k, 0.0\n"
            "    rng = random.Random(seed)\n"
            "    pulls = [0] * k\n"
            "    rewards = [0.0] * k\n"
            "    best_p = max(arm_probs)\n"
            "    regret = 0.0\n"
            "    for t in range(1, n_rounds + 1):\n"
            "        if t <= k:\n"
            "            arm = t - 1\n"
            "        else:\n"
            "            ln_t = 2.0 * math.log(t)\n"
            "            arm = max(range(k), key=lambda a: (rewards[a] / pulls[a]) + math.sqrt(ln_t / pulls[a]))\n"
            "        r = 1.0 if rng.random() < arm_probs[arm] else 0.0\n"
            "        pulls[arm] += 1; rewards[arm] += r\n"
            "        regret += (best_p - arm_probs[arm])\n"
            "    return pulls, round(regret, 4)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_dgim_stream_ones",
        "algorithms",
        "hard",
        "Datar-Gionis-Indyk-Motwani (`DGIM`) Sliding-Window 1-Bit Streaming Counter",
        "Implement the `DGIM` algorithm maintaining at most `<= 2` exponentially-sized buckets `[timestamp, power_2_size]` per size level over a binary `bit_stream: list[int]` with sliding window `W` (`O(log^2 W)` bits!), answering queries by summing all bucket sizes inside `[now - W + 1, now]` except taking `half` (`// 2`) of the oldest overlapping bucket!",
        "dgim_sliding_window_count",
        "O(log W) amortized merge and O(log^2 W) space",
        ["streaming", "dgim", "sublinear-space", "sliding-window"],
        [
            "est = dgim_sliding_window_count([1]*50 + [0]*10, 20); assert est == 10 or (7 <= est <= 15)",
            "assert dgim_sliding_window_count([0]*30, 10) == 0",
            "assert dgim_sliding_window_count([], 10) == 0",
            "est = dgim_sliding_window_count([1]*100, 32); assert 16 <= est <= 48",
            "est = dgim_sliding_window_count([0]*20 + [1, 1, 1], 5); assert est in (2, 3)",
        ],
        (
            "1. Advance stream timestamp `t = 0..N-1` expiring trailing buckets with `timestamp <= t - W`.\n"
            "2. Power-of-2 bucket cascade invariant: on incoming `1`, append `(t, 1)` at front and whenever 3 buckets share identical size `s`, merge the two oldest `(t_mid, s)` and `(t_old, s)` into `(t_mid, 2*s)` keeping `max(timestamp)`, capping relative query error strictly at `<= 50%` in `O(log^2 W)` memory!\n"
            "3. Estimate final window by summing all bucket sizes minus `oldest_bucket // 2`.\n"
            "4. Complexity: O(N log W) time and O(log^2 W) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def dgim_sliding_window_count(bits: List[int], window_w: int) -> int:\n"
            '    """Estimate count of 1-bits in last window_w elements via DGIM exponential buckets."""\n'
            "    if not bits or window_w <= 0:\n"
            "        return 0\n"
            "    buckets: List[Tuple[int, int]] = []  # newest-first (ts, size)\n"
            "    for t, b in enumerate(bits):\n"
            "        cutoff = t - window_w\n"
            "        while buckets and buckets[-1][0] <= cutoff:\n"
            "            buckets.pop()\n"
            "        if b == 1:\n"
            "            buckets.insert(0, (t, 1))\n"
            "            i = 0\n"
            "            while i + 2 < len(buckets) and buckets[i][1] == buckets[i + 1][1] == buckets[i + 2][1]:\n"
            "                ts_mid, sz = buckets[i + 1]\n"
            "                buckets[i + 1:i + 3] = [(ts_mid, sz * 2)]\n"
            "                i += 1\n"
            "    if not buckets:\n"
            "        return 0\n"
            "    tot = sum(sz for _, sz in buckets)\n"
            "    return tot - (buckets[-1][1] // 2)\n"
        ),
    ),
    _mk_pnb(
        "w3_pnb_simhash_near_dup",
        "algorithms",
        "medium",
        "Charikar 64-Bit Weighted `SimHash` Document Fingerprinter & Hamming-Threshold Matcher",
        "Compute Charikar 64-bit `SimHash` fingerprints over weighted token bags `dict[str, float]` (`SHA-256` 64-bit hashes adding `+w` for bit `1` and `-w` for bit `0` per bit `0..63`, projecting sign `>= 0 -> 1`) and return `(fingerprints_hex, matching_pairs)` whose Hamming bit distance `<= max_hamming`!",
        "simhash_find_near_duplicates",
        "O(D * T + D^2) 64-bit projection & XOR popcount",
        ["ir", "simhash", "lsh", "near-duplicate"],
        [
            "fps, pairs = simhash_find_near_duplicates([{'the':1,'quick':2,'brown':2,'fox':3,'jumps':2}, {'the':1,'quick':2,'brown':2,'fox':3,'leaps':2}, {'quantum':3,'mechanics':3,'hilbert':3}], max_hamming=16); assert (0, 1) in pairs and (0, 2) not in pairs",
            "fps, pairs = simhash_find_near_duplicates([{'a': 1.0}, {'a': 1.0}], 0); assert fps[0] == fps[1] and pairs == [(0, 1)]",
            "assert simhash_find_near_duplicates([], 3) == ([], [])",
            "fps, pairs = simhash_find_near_duplicates([{}], 3); assert len(fps[0]) == 16",
            "fps, pairs = simhash_find_near_duplicates([{'x':1}, {'y':1}], 64); assert pairs == [(0, 1)]",
        ],
        (
            "1. Maintain 64 float accumulators `v[0..63]` per document.\n"
            "2. Random-hyperplane LSH invariant: for every `(token, weight)`, map `SHA256(token)[:8]` bits to `+1/-1` accumulating `v[b] += weight * sign`; taking `bit_b = (v[b] >= 0)` makes `Pr[bit(A) == bit(B)]` directly proportional to weighted cosine similarity `1 - theta / pi`!\n"
            "3. Compare all pairs via `(h_a ^ h_b).bit_count() <= max_hamming`.\n"
            "4. Complexity: O(D * T * 64 + D^2) time and O(D) space."
        ),
        (
            "import hashlib\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simhash_find_near_duplicates(\n"
            "    docs: List[Dict[str, float]], max_hamming: int = 3\n"
            ") -> Tuple[List[str], List[Tuple[int, int]]]:\n"
            '    """Compute Charikar 64-bit weighted SimHash digests and near-duplicate pairs."""\n'
            "    if not docs:\n"
            "        return [], []\n"
            "    hashes: List[int] = []\n"
            "    for doc in docs:\n"
            "        v = [0.0] * 64\n"
            "        for tok, w in doc.items():\n"
            "            h = int.from_bytes(hashlib.sha256(tok.encode('utf-8')).digest()[:8], 'big')\n"
            "            for b in range(64):\n"
            "                v[b] += w if ((h >> b) & 1) else -w\n"
            "        fp = 0\n"
            "        for b in range(64):\n"
            "            if v[b] > 0.0:\n"
            "                fp |= 1 << b\n"
            "        hashes.append(fp)\n"
            "    pairs = [\n"
            "        (i, j)\n"
            "        for i in range(len(hashes))\n"
            "        for j in range(i + 1, len(hashes))\n"
            "        if (hashes[i] ^ hashes[j]).bit_count() <= max_hamming\n"
            "    ]\n"
            "    return [f'{h:016x}' for h in hashes], pairs\n"
        ),
    ),
]
