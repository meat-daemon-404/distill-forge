"""Wave-2 Deep Expansion Batch 6: ML/Numerical, Advanced Algorithms, Geometry, Graphs, DP & Number Theory (56 unique tasks)."""

from __future__ import annotations

from typing import Any


def _mk_b6(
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


WAVE2_BATCH6_SEEDS: list[dict[str, Any]] = [
    # ==================== ML & NUMERICAL (22) ====================
    _mk_b6(
        "ml_conj_gradient_spd_solver",
        "ml_numerical",
        "hard",
        "Conjugate Gradient Iterative Linear Solver for Symmetric Positive Definite Matrices",
        "Implement `conjugate_gradient_solve(a: list[list[float]], b: list[float], tol: float = 1e-8, max_iter: int = 200) -> list[float]` solving `A x = b` for symmetric positive definite `A`, returning solution vector `x` rounded to 6 decimal places.",
        "conjugate_gradient_solve",
        "O(k * N^2) time and O(N) vector space",
        ["ml", "numerical", "conjugate-gradient", "linear-algebra"],
        [
            "x = conjugate_gradient_solve([[4.0, 1.0], [1.0, 3.0]], [1.0, 2.0]); assert abs(x[0] - 1/11) < 1e-5 and abs(x[1] - 7/11) < 1e-5",
            "x = conjugate_gradient_solve([[2.0, 0.0, 0.0], [0.0, 5.0, 0.0], [0.0, 0.0, 4.0]], [4.0, 15.0, 8.0]); assert x == [2.0, 3.0, 2.0]",
            "assert conjugate_gradient_solve([], []) == []",
            "x = conjugate_gradient_solve([[1.0]], [7.5]); assert x == [7.5]",
            "x = conjugate_gradient_solve([[3.0, 1.0], [1.0, 3.0]], [0.0, 0.0]); assert x == [0.0, 0.0]",
        ],
        (
            "1. Initialize `x = [0]*n`, residual `r = b - A x`, search direction `p = list(r)`, and `rsold = r . r`.\n"
            "2. A-orthogonality invariant: at each step compute `Ap = A @ p`, step length `alpha = rsold / (p . Ap)`, update `x += alpha * p` and `r -= alpha * Ap`, halt when `sqrt(rsnew) < tol`, else conjugate direction `p = r + (rsnew / rsold) * p` guaranteeing exact convergence in at most `N` steps under exact arithmetic!\n"
            "3. Guard empty systems and zero right-hand-side (`rsold == 0`) early.\n"
            "4. Complexity: O(k * N^2) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def conjugate_gradient_solve(\n"
            "    a: List[List[float]], b: List[float], tol: float = 1e-8, max_iter: int = 200\n"
            ") -> List[float]:\n"
            '    """Solve SPD system Ax=b via Hestenes-Stiefel Conjugate Gradient method."""\n'
            "    n = len(b)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    x = [0.0] * n\n"
            "    r = list(b)\n"
            "    p = list(r)\n"
            "    rsold = sum(v * v for v in r)\n"
            "    if math.sqrt(rsold) <= tol:\n"
            "        return [round(v, 6) for v in x]\n"
            "    for _ in range(max_iter):\n"
            "        ap = [sum(a[i][j] * p[j] for j in range(n)) for i in range(n)]\n"
            "        denom = sum(p[i] * ap[i] for i in range(n))\n"
            "        if abs(denom) < 1e-18:\n"
            "            break\n"
            "        alpha = rsold / denom\n"
            "        for i in range(n):\n"
            "            x[i] += alpha * p[i]\n"
            "            r[i] -= alpha * ap[i]\n"
            "        rsnew = sum(v * v for v in r)\n"
            "        if math.sqrt(rsnew) <= tol:\n"
            "            break\n"
            "        beta = rsnew / rsold\n"
            "        p = [r[i] + beta * p[i] for i in range(n)]\n"
            "        rsold = rsnew\n"
            "    return [round(v, 6) for v in x]\n"
        ),
    ),
    _mk_b6(
        "ml_dbscan_density_cluster",
        "ml_numerical",
        "medium",
        "DBSCAN Density-Based Spatial Clustering with Noise Detection (`-1`)",
        "Implement `dbscan_cluster(points: list[tuple[float, float]], eps: float, min_pts: int) -> list[int]` assigning 0-based cluster labels (`-1` for noise points), expanding clusters via core-point epsilon-neighborhood BFS and preserving density-reachable border points cleanly.",
        "dbscan_cluster",
        "O(N^2) pairwise radius graph and O(N) queue",
        ["ml", "dbscan", "clustering", "density"],
        [
            "labels = dbscan_cluster([(0.0, 0.0), (0.1, 0.0), (0.0, 0.1), (5.0, 5.0), (5.1, 5.0), (5.0, 5.1), (99.0, 99.0)], 0.5, 3); assert labels[:3] == [0, 0, 0] and labels[3:6] == [1, 1, 1] and labels[6] == -1",
            "assert dbscan_cluster([], 1.0, 2) == []",
            "assert dbscan_cluster([(0.0, 0.0), (10.0, 10.0)], 1.0, 2) == [-1, -1]",
            "labels = dbscan_cluster([(0.0, 0.0), (0.4, 0.0), (0.8, 0.0)], 0.5, 2); assert labels == [0, 0, 0]",
            "labels = dbscan_cluster([(0.0, 0.0)], 1.0, 1); assert labels == [0]",
        ],
        (
            "1. Precompute `eps`-neighborhoods `nbrs[i]` using squared Euclidean distance `dx*dx + dy*dy <= eps*eps`.\n"
            "2. Core-reachability invariant: unvisited points with `len(nbrs[i]) < min_pts` are marked `-1` noise initially, and ONLY core points (`len(nbrs[q]) >= min_pts`) push their neighbors onto the cluster expansion queue so border points can still be absorbed into a reachable cluster without falsely chaining further!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(N^2) time and O(N^2) neighbor lists."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Tuple\n\n\n"
            "def dbscan_cluster(\n"
            "    points: List[Tuple[float, float]], eps: float, min_pts: int\n"
            ") -> List[int]:\n"
            '    """Cluster 2D points via DBSCAN density reachability with -1 noise label."""\n'
            "    n = len(points)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    eps2 = eps * eps + 1e-12\n"
            "    nbrs = [\n"
            "        [j for j, (xj, yj) in enumerate(points) if (xi - xj) ** 2 + (yi - yj) ** 2 <= eps2]\n"
            "        for xi, yi in points\n"
            "    ]\n"
            "    labels = [-2] * n\n"
            "    cid = 0\n"
            "    for i in range(n):\n"
            "        if labels[i] != -2:\n"
            "            continue\n"
            "        if len(nbrs[i]) < min_pts:\n"
            "            labels[i] = -1\n"
            "            continue\n"
            "        labels[i] = cid\n"
            "        q = deque(nbrs[i])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            if labels[u] == -1:\n"
            "                labels[u] = cid\n"
            "            if labels[u] != -2:\n"
            "                continue\n"
            "            labels[u] = cid\n"
            "            if len(nbrs[u]) >= min_pts:\n"
            "                q.extend(nbrs[u])\n"
            "        cid += 1\n"
            "    return labels\n"
        ),
    ),
    _mk_b6(
        "ml_lasso_coordinate_descent",
        "ml_numerical",
        "hard",
        "Lasso L1-Regularized Regression via Soft-Threshold Coordinate Descent",
        "Minimize `(1 / (2*N)) ||y - X w||^2 + alpha * sum(|w_j|)` (no intercept) over `n_iters` passes using cyclic coordinate descent with exact soft-thresholding `S(rho, alpha) = sign(rho) * max(0, |rho| - alpha)`, returning `w` rounded to 5 decimal places.",
        "lasso_coordinate_descent",
        "O(iters * N * D) coordinate sweeps and O(N + D) space",
        ["ml", "lasso", "coordinate-descent", "sparsity"],
        [
            "X = [[1.0, 0.0], [0.0, 1.0], [1.0, 0.0], [0.0, 1.0]]; y = [4.0, 0.1, 4.0, -0.1]\nw = lasso_coordinate_descent(X, y, alpha=0.5, n_iters=100)\nassert abs(w[0] - 3.0) < 1e-3 and w[1] == 0.0",
            "assert lasso_coordinate_descent([], [], 0.1) == []",
            "w = lasso_coordinate_descent([[2.0], [2.0]], [6.0, 6.0], alpha=0.0, n_iters=50); assert abs(w[0] - 3.0) < 1e-4",
            "w = lasso_coordinate_descent([[1.0, 0.0], [0.0, 1.0]], [0.2, 0.2], alpha=1.0, n_iters=20); assert w == [0.0, 0.0]",
            "w = lasso_coordinate_descent([[0.0], [0.0]], [1.0, 1.0], alpha=0.1, n_iters=10); assert w == [0.0]",
        ],
        (
            "1. Precompute column squared norms `z_j = (1/N) * sum(X[i][j]^2)` and initialize `w = [0.0]*D`.\n"
            "2. Soft-thresholding optimality invariant: holding other coordinates fixed, KKT subgradient stationarity yields closed-form update `w_j = soft(rho_j, alpha) / z_j` where `rho_j = (1/N) * sum_i X[i][j] * (y[i] - (pred_i - X[i][j] * w_j))`, forcing exact `0.0` sparsity whenever `|rho_j| <= alpha`!\n"
            "3. Guard zero-variance columns (`z_j == 0`) cleanly.\n"
            "4. Complexity: O(iters * N * D) time and O(N + D) space."
        ),
        (
            "from typing import List\n\n\n"
            "def lasso_coordinate_descent(\n"
            "    x: List[List[float]], y: List[float], alpha: float, n_iters: int = 100\n"
            ") -> List[float]:\n"
            '    """Fit L1-penalized linear weights via cyclic soft-thresholding coordinate descent."""\n'
            "    n = len(x)\n"
            "    if n == 0 or not x[0]:\n"
            "        return []\n"
            "    d = len(x[0])\n"
            "    w = [0.0] * d\n"
            "    col_sq = [sum(x[i][j] * x[i][j] for i in range(n)) / n for j in range(d)]\n"
            "    for _ in range(n_iters):\n"
            "        for j in range(d):\n"
            "            if col_sq[j] <= 1e-12:\n"
            "                w[j] = 0.0\n"
            "                continue\n"
            "            rho = 0.0\n"
            "            for i in range(n):\n"
            "                partial = sum(x[i][k] * w[k] for k in range(d) if k != j)\n"
            "                rho += x[i][j] * (y[i] - partial)\n"
            "            rho /= n\n"
            "            if rho < -alpha:\n"
            "                w[j] = (rho + alpha) / col_sq[j]\n"
            "            elif rho > alpha:\n"
            "                w[j] = (rho - alpha) / col_sq[j]\n"
            "            else:\n"
            "                w[j] = 0.0\n"
            "    return [round(v, 5) for v in w]\n"
        ),
    ),
    _mk_b6(
        "ml_flash_online_softmax_tiled",
        "ml_numerical",
        "medium",
        "FlashAttention-Style Online Streaming Softmax Normalization (Two-Pass Equivalence)",
        "Implement `online_softmax_weighted_sum(scores: list[float], values: list[list[float]], block_size: int = 2) -> list[float]` processing `scores` & `values` in blocks of `block_size` using the online FlashAttention rescaling state `(m_running, l_running, o_running)` WITHOUT ever storing the full softmax probability vector, returning the exact weighted value vector.",
        "online_softmax_weighted_sum",
        "O(N * D) single streaming pass and O(D) state",
        ["ml", "flash-attention", "online-softmax", "streaming"],
        [
            "out = online_softmax_weighted_sum([1.0, 2.0, 3.0, 4.0], [[1.0, 0.0], [0.0, 1.0], [2.0, 2.0], [4.0, 0.0]], 2)\nimport math\nexps = [math.exp(s - 4.0) for s in [1.0, 2.0, 3.0, 4.0]]; tot = sum(exps)\nref = [sum(exps[i] * v[d] for i, v in enumerate([[1,0],[0,1],[2,2],[4,0]])) / tot for d in range(2)]\nassert all(abs(a - b) < 1e-6 for a, b in zip(out, ref))",
            "assert online_softmax_weighted_sum([], [], 2) == []",
            "out = online_softmax_weighted_sum([1000.0, 1000.0], [[2.0], [6.0]], 1); assert abs(out[0] - 4.0) < 1e-6",
            "out = online_softmax_weighted_sum([-500.0], [[3.0, 7.0]], 4); assert out == [3.0, 7.0]",
            "out = online_softmax_weighted_sum([0.0, 10.0, -10.0], [[1.0], [5.0], [9.0]], 2); assert abs(out[0] - 5.0) < 1e-3",
        ],
        (
            "1. Initialize running max `m = -inf`, running normalizer `l = 0.0`, and accumulator `acc = [0.0]*D`.\n"
            "2. FlashAttention online-rescaling invariant: for each tile `(m_blk, l_blk, acc_blk)`, set `m_new = max(m, m_blk)` and rescale prior and current blocks simultaneously by `alpha = exp(m - m_new)` and `beta = exp(m_blk - m_new)` so `l = l*alpha + l_blk*beta` and `acc = acc*alpha + acc_blk*beta`, dividing once by `l` at the end!\n"
            "3. Handle large shifts (`1000.0`, `-500.0`) overflow-free.\n"
            "4. Complexity: O(N * D) time and O(D) auxiliary memory."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def online_softmax_weighted_sum(\n"
            "    scores: List[float], values: List[List[float]], block_size: int = 2\n"
            ") -> List[float]:\n"
            '    """Compute exact softmax(scores) @ values in O(D) state via tiled FlashAttention rescaling."""\n'
            "    if not scores or not values:\n"
            "        return []\n"
            "    d = len(values[0])\n"
            "    bs = max(1, block_size)\n"
            "    m = -math.inf\n"
            "    l_sum = 0.0\n"
            "    acc = [0.0] * d\n"
            "    for start in range(0, len(scores), bs):\n"
            "        s_blk = scores[start : start + bs]\n"
            "        v_blk = values[start : start + bs]\n"
            "        m_blk = max(s_blk)\n"
            "        p_blk = [math.exp(s - m_blk) for s in s_blk]\n"
            "        l_blk = sum(p_blk)\n"
            "        m_new = max(m, m_blk)\n"
            "        alpha = 0.0 if m == -math.inf else math.exp(m - m_new)\n"
            "        beta = math.exp(m_blk - m_new)\n"
            "        for j in range(d):\n"
            "            blk_v = sum(p_blk[r] * v_blk[r][j] for r in range(len(s_blk)))\n"
            "            acc[j] = acc[j] * alpha + blk_v * beta\n"
            "        l_sum = l_sum * alpha + l_blk * beta\n"
            "        m = m_new\n"
            "    return [round(v / l_sum, 6) for v in acc]\n"
        ),
    ),
    _mk_b6(
        "ml_spectral_jacobi_eigen_all",
        "ml_numerical",
        "hard",
        "Jacobi Cyclic Eigen-Decomposition for Real Symmetric Matrices (`A = V D V^T`)",
        "Implement `jacobi_symmetric_eigen(mat: list[list[float]], tol: float = 1e-10, max_sweeps: int = 50) -> list[float]` iteratively zeroing the largest off-diagonal `|mat[p][q]|` via exact Givens orthogonal rotations, returning sorted eigenvalues rounded to 5 decimal places.",
        "jacobi_symmetric_eigen",
        "O(sweeps * N^3) rotation time and O(N^2) space",
        ["ml", "numerical", "eigenvalues", "jacobi"],
        [
            "evals = jacobi_symmetric_eigen([[4.0, 1.0], [1.0, 3.0]]); assert abs(evals[0] - (3.5 - 1.25**0.5)) < 1e-4 and abs(evals[1] - (3.5 + 1.25**0.5)) < 1e-4",
            "assert jacobi_symmetric_eigen([[5.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 3.0]]) == [1.0, 3.0, 5.0]",
            "evals = jacobi_symmetric_eigen([[2.0, -1.0, 0.0], [-1.0, 2.0, -1.0], [0.0, -1.0, 2.0]]); assert [round(x, 3) for x in evals] == [0.586, 2.0, 3.414]",
            "assert jacobi_symmetric_eigen([]) == []",
            "assert jacobi_symmetric_eigen([[7.0]]) == [7.0]",
        ],
        (
            "1. Copy `mat` cleanly so caller's matrix isn't mutated.\n"
            "2. Orthogonal similarity invariant: pick off-diagonal `(p, q)` maximizing `|A[p][q]|`; compute exact rotation tangent `t = sign(tau)/(|tau| + sqrt(1 + tau^2))` where `tau = (A[q][q] - A[p][p]) / (2 * A[p][q])` so similarity transform `J^T A J` zeroes `A[p][q]`, monotonically drives Frobenius off-diagonal norm toward zero, and preserves eigenvalues identically!\n"
            "3. Sort diagonal entries ascending after convergence.\n"
            "4. Complexity: O(sweeps * N^3) time and O(N^2) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def jacobi_symmetric_eigen(\n"
            "    mat: List[List[float]], tol: float = 1e-10, max_sweeps: int = 50\n"
            ") -> List[float]:\n"
            '    """Compute all eigenvalues of a real symmetric matrix via Jacobi Givens rotations."""\n'
            "    n = len(mat)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    a = [list(map(float, row)) for row in mat]\n"
            "    for _ in range(max_sweeps * n * n):\n"
            "        best, p, q = 0.0, 0, 1\n"
            "        for i in range(n):\n"
            "            for j in range(i + 1, n):\n"
            "                val = abs(a[i][j])\n"
            "                if val > best:\n"
            "                    best, p, q = val, i, j\n"
            "        if best <= tol:\n"
            "            break\n"
            "        tau = (a[q][q] - a[p][p]) / (2.0 * a[p][q])\n"
            "        t = (1.0 if tau >= 0 else -1.0) / (abs(tau) + math.sqrt(1.0 + tau * tau))\n"
            "        c = 1.0 / math.sqrt(1.0 + t * t)\n"
            "        s = t * c\n"
            "        app, aqq, apq = a[p][p], a[q][q], a[p][q]\n"
            "        a[p][p] = app - t * apq\n"
            "        a[q][q] = aqq + t * apq\n"
            "        a[p][q] = a[q][p] = 0.0\n"
            "        for k in range(n):\n"
            "            if k != p and k != q:\n"
            "                akp, akq = a[k][p], a[k][q]\n"
            "                a[k][p] = a[p][k] = c * akp - s * akq\n"
            "                a[k][q] = a[q][k] = s * akp + c * akq\n"
            "    return sorted(round(a[i][i], 5) for i in range(n))\n"
        ),
    ),
    _mk_b6(
        "ml_bpe_pair_frequency_trainer",
        "ml_numerical",
        "medium",
        "Deterministic Byte-Pair Encoding (BPE) Vocabulary & Merge Rule Learner",
        "Given corpus strings `texts: list[str]` and `num_merges: int`, split each whitespace word into character tuples + `'</w>'`, run `num_merges` deterministic BPE merges breaking ties lexicographically (`min` pair with highest frequency -> deterministic tie-break), and return `(merges_list, encoded_word_tokens_for_first_word)`.",
        "train_bpe_merges",
        "O(M * W * L) merge sweeps and O(W * L) space",
        ["ml", "bpe", "tokenizer", "llm"],
        [
            "merges, tok = train_bpe_merges(['low low lowest newer wider'], 4); assert len(merges) == 4 and ('l', 'o') in merges",
            "merges, tok = train_bpe_merges(['aa aa aa'], 2); assert merges == [('a', '</w>'), ('a', 'a</w>')] and tok == ['aa</w>']",
            "assert train_bpe_merges([], 5) == ([], [])",
            "merges, tok = train_bpe_merges(['ab cd'], 0); assert merges == [] and tok == ['a', 'b', '</w>']",
            "merges, _ = train_bpe_merges(['x'], 5); assert len(merges) == 1 and merges[0] == ('x', '</w>')",
        ],
        (
            "1. Pre-tokenize words with trailing `</w>` end-of-word marker and aggregate distinct word counts.\n"
            "2. Tie-deterministic merge invariant: score adjacent bigrams weighted by word frequency, selecting `max(counts, key=lambda p: (counts[p], (-ord_tie...))` or simply deterministic `(-count, pair)` min so identical corpora always emit identical BPE merge sequences!\n"
            "3. Merge occurrences greedily left-to-right per distinct word and halt early if no pairs remain.\n"
            "4. Complexity: O(M * V * L) time and O(V * L) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def train_bpe_merges(\n"
            "    texts: List[str], num_merges: int\n"
            ") -> Tuple[List[Tuple[str, str]], List[str]]:\n"
            '    """Train deterministic Byte-Pair Encoding merge rules over corpus words."""\n'
            "    words = [w for txt in texts for w in txt.split() if w]\n"
            "    if not words:\n"
            "        return [], []\n"
            "    first_raw = tuple(words[0]) + ('</w>',)\n"
            "    vocab: Dict[Tuple[str, ...], int] = Counter(tuple(w) + ('</w>',) for w in words)\n"
            "    merges: List[Tuple[str, str]] = []\n"
            "    def apply_pair(seq: Tuple[str, ...], pair: Tuple[str, str]) -> Tuple[str, ...]:\n"
            "        out: List[str] = []\n"
            "        i = 0\n"
            "        while i < len(seq):\n"
            "            if i + 1 < len(seq) and seq[i] == pair[0] and seq[i + 1] == pair[1]:\n"
            "                out.append(pair[0] + pair[1])\n"
            "                i += 2\n"
            "            else:\n"
            "                out.append(seq[i])\n"
            "                i += 1\n"
            "        return tuple(out)\n"
            "    first_seq = first_raw\n"
            "    for _ in range(num_merges):\n"
            "        pairs: Dict[Tuple[str, str], int] = Counter()\n"
            "        for seq, cnt in vocab.items():\n"
            "            for i in range(len(seq) - 1):\n"
            "                pairs[(seq[i], seq[i + 1])] += cnt\n"
            "        if not pairs:\n"
            "            break\n"
            "        best = min(pairs.keys(), key=lambda p: (-pairs[p], p))\n"
            "        merges.append(best)\n"
            "        vocab = {apply_pair(seq, best): cnt for seq, cnt in vocab.items()}\n"
            "        first_seq = apply_pair(first_seq, best)\n"
            "    return merges, list(first_seq)\n"
        ),
    ),
    _mk_b6(
        "ml_huber_loss_and_grad_vector",
        "ml_numerical",
        "easy",
        "Mean Huber Smooth-L1 Loss & Analytical Derivative for Regression Outliers",
        "Given predictions `y_pred`, targets `y_true`, and threshold `delta > 0`, compute exact mean Huber loss `L(r)` (`0.5*r^2` if `|r| <= delta` else `delta*(|r| - 0.5*delta)`, where `r = y_pred - y_true`) and elementwise analytical gradient `dL/dy_pred` divided by `N`.",
        "huber_loss_and_grad",
        "O(N) single pass and O(N) gradient space",
        ["ml", "huber-loss", "robust-regression", "gradients"],
        [
            "loss, grad = huber_loss_and_grad([1.0, 5.0], [1.5, 1.0], delta=1.0); assert loss == 1.8125 and grad == [-0.25, 0.5]",
            "loss, grad = huber_loss_and_grad([2.0, 2.0], [2.0, 2.0], 1.0); assert loss == 0.0 and grad == [0.0, 0.0]",
            "assert huber_loss_and_grad([], [], 1.0) == (0.0, [])",
            "loss, grad = huber_loss_and_grad([-4.0], [0.0], delta=1.5); assert abs(loss - 4.875) < 1e-6 and grad == [-1.5]",
            "loss, grad = huber_loss_and_grad([0.5], [0.0], delta=1.0); assert loss == 0.125 and grad == [0.5]",
        ],
        (
            "1. Compute residual `r_i = y_pred[i] - y_true[i]` across all `N` elements.\n"
            "2. C1 smoothness invariant: matching quadratic `0.5*r^2` inside `|r| <= delta` with linear `delta*(|r| - 0.5*delta)` outside makes both loss AND gradient (`r/N` vs `delta*sign(r)/N`) continuous at `|r| == delta`, bounding outlier gradients without exploding!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def huber_loss_and_grad(\n"
            "    y_pred: List[float], y_true: List[float], delta: float = 1.0\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Compute mean Huber Smooth-L1 loss and exact gradient wrt y_pred."""\n'
            "    n = len(y_pred)\n"
            "    if n == 0 or n != len(y_true):\n"
            "        return 0.0, []\n"
            "    tot = 0.0\n"
            "    grad: List[float] = []\n"
            "    for yp, yt in zip(y_pred, y_true):\n"
            "        r = yp - yt\n"
            "        ar = abs(r)\n"
            "        if ar <= delta:\n"
            "            tot += 0.5 * r * r\n"
            "            grad.append(round(r / n, 6))\n"
            "        else:\n"
            "            tot += delta * (ar - 0.5 * delta)\n"
            "            s = delta if r > 0 else -delta\n"
            "            grad.append(round(s / n, 6))\n"
            "    return round(tot / n, 6), grad\n"
        ),
    ),
    _mk_b6(
        "ml_kv_cache_block_evict_lru",
        "ml_numerical",
        "medium",
        "vLLM-Style PagedAttention Prefix-Cached KV Block Manager with Refcounts & LRU Eviction",
        "Implement `PrefixKVCache(num_blocks: int)` storing prefix-hashed KV blocks (`allocate_prefix(tokens) -> (hits, allocated_blocks)`, `release(blocks)`) where shared prefix hashes reuse resident blocks incrementing `refcount`, unreferenced blocks (`refcount == 0`) enter an LRU eviction tail, and new allocations evict unreferenced blocks FIFO/LRU or raise `MemoryError` when capacity is exhausted by active pinned blocks.",
        "PrefixKVCache",
        "O(T) prefix block hash & LRU O(1) evict",
        ["ml", "paged-attention", "vllm", "kv-cache"],
        [
            "c = PrefixKVCache(4); h1, b1 = c.allocate_prefix(['a', 'b']); h2, b2 = c.allocate_prefix(['a', 'b', 'c']); assert h1 == 0 and h2 == 2 and len(b2) == 3",
            "c = PrefixKVCache(2); _, b1 = c.allocate_prefix(['x', 'y']); c.release(b1); _, b2 = c.allocate_prefix(['p', 'q']); assert len(b2) == 2",
            "c = PrefixKVCache(2); _, b1 = c.allocate_prefix(['x', 'y'])\nok = False\ntry:\n    c.allocate_prefix(['z'])\nexcept MemoryError:\n    ok = True\nassert ok",
            "c = PrefixKVCache(3); _, b1 = c.allocate_prefix(['a', 'b']); c.release(b1); h, b2 = c.allocate_prefix(['a', 'b']); assert h == 2 and b1 == b2",
            "c = PrefixKVCache(2); assert c.allocate_prefix([]) == (0, [])",
        ],
        (
            "1. Compute cumulative prefix hash tuples `prefix_key = hash_prefix(tokens[:i+1])` per token/block.\n"
            "2. Prefix-sharing & safe-eviction invariant: hitting an existing cached block removes it from the free/LRU eviction list and increments `refcount`; `release(blocks)` decrements refcounts and pushes `refcount == 0` blocks onto the LRU tail STILL retaining their prefix hash so subsequent identical prompts hit warm cached prefixes unless evicted!\n"
            "3. Raise `MemoryError` only when neither free pool nor `refcount == 0` LRU blocks remain.\n"
            "4. Complexity: O(|tokens|) allocation time and O(num_blocks) space."
        ),
        (
            "from collections import OrderedDict\n"
            "import hashlib\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "class PrefixKVCache:\n"
            '    """vLLM-style prefix-caching KV block allocator with refcounts and LRU eviction."""\n\n'
            "    def __init__(self, num_blocks: int) -> None:\n"
            "        self.cap = num_blocks\n"
            "        self.free_ids: List[int] = list(range(num_blocks))\n"
            "        self.hash_to_blk: Dict[str, int] = {}\n"
            "        self.blk_hash: Dict[int, str] = {}\n"
            "        self.refs: Dict[int, int] = {}\n"
            "        self.evictable: OrderedDict[int, None] = OrderedDict()\n\n"
            "    def allocate_prefix(self, tokens: List[str]) -> Tuple[int, List[int]]:\n"
            "        hits = 0\n"
            "        allocated: List[int] = []\n"
            "        h_acc = ''\n"
            "        for tok in tokens:\n"
            "            h_acc = hashlib.sha256(f'{h_acc}|{tok}'.encode('utf-8')).hexdigest()[:16]\n"
            "            if h_acc in self.hash_to_blk:\n"
            "                bid = self.hash_to_blk[h_acc]\n"
            "                self.refs[bid] = self.refs.get(bid, 0) + 1\n"
            "                self.evictable.pop(bid, None)\n"
            "                hits += 1\n"
            "                allocated.append(bid)\n"
            "                continue\n"
            "            if self.free_ids:\n"
            "                bid = self.free_ids.pop()\n"
            "            elif self.evictable:\n"
            "                bid, _ = self.evictable.popitem(last=False)\n"
            "                old_h = self.blk_hash.pop(bid, None)\n"
            "                if old_h is not None:\n"
            "                    self.hash_to_blk.pop(old_h, None)\n"
            "            else:\n"
            "                raise MemoryError('KV cache exhausted by active blocks')\n"
            "            self.hash_to_blk[h_acc] = bid\n"
            "            self.blk_hash[bid] = h_acc\n"
            "            self.refs[bid] = 1\n"
            "            allocated.append(bid)\n"
            "        return hits, allocated\n\n"
            "    def release(self, blocks: List[int]) -> None:\n"
            "        for bid in blocks:\n"
            "            if bid in self.refs and self.refs[bid] > 0:\n"
            "                self.refs[bid] -= 1\n"
            "                if self.refs[bid] == 0:\n"
            "                    self.evictable[bid] = None\n"
        ),
    ),
    _mk_b6(
        "ml_speculative_decode_accept",
        "ml_numerical",
        "medium",
        "Lossless Speculative Decoding Draft-Verification Rejection Sampler",
        "Given draft probabilities `q_probs: list[float]`, target probabilities `p_probs: list[float]` for `K` drafted tokens, and deterministic uniform draws `u_draws: list[float]` in `[0, 1)`, simulate speculative verification: accept step `i` if `u_draws[i] <= min(1.0, p_probs[i] / q_probs[i])`, halting at the FIRST rejection (returning `(accepted_count, bonus_resamp_needed_bool)`).",
        "speculative_accept_count",
        "O(K) verification loop and O(1) space",
        ["ml", "speculative-decoding", "llm-inference", "rejection-sampling"],
        [
            "assert speculative_accept_count([0.5, 0.4, 0.8], [0.6, 0.2, 0.9], [0.9, 0.6]) == (1, False)",
            "assert speculative_accept_count([0.5, 0.5], [0.5, 0.5], [0.1, 0.99]) == (2, True)",
            "assert speculative_accept_count([0.5], [0.1], [0.5]) == (0, False)",
            "assert speculative_accept_count([], [], []) == (0, True)",
            "assert speculative_accept_count([0.0, 0.5], [0.5, 0.5], [0.9, 0.2]) == (2, True)",
        ],
        (
            "1. Iterate drafted positions `i = 0 .. K-1` sequentially.\n"
            "2. Leviathan et al. exact-distribution invariant: accepting token `x_i` with probability `min(1, p(x_i) / q(x_i))` and rejecting at first `u_i > p/q` (so residual `max(0, p - q)` is sampled ONLY once there) guarantees the exact same token marginal distribution as autoregressive target sampling; if all `K` tokens pass, emit `(K, True)` indicating a free `K+1`-th bonus token from `p`!\n"
            "3. Guard `q_probs[i] == 0` when `p_probs[i] > 0` (`ratio = 1.0`).\n"
            "4. Complexity: O(K) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def speculative_accept_count(\n"
            "    q_probs: List[float], p_probs: List[float], u_draws: List[float]\n"
            ") -> Tuple[int, bool]:\n"
            '    """Run lossless speculative decoding rejection check returning (accepted_prefix, all_accepted)."""\n'
            "    accepted = 0\n"
            "    for q, p, u in zip(q_probs, p_probs, u_draws):\n"
            "        ratio = 1.0 if q <= 0.0 else min(1.0, p / q)\n"
            "        if u <= ratio:\n"
            "            accepted += 1\n"
            "        else:\n"
            "            return accepted, False\n"
            "    return accepted, True\n"
        ),
    ),
    _mk_b6(
        "ml_svd_power_rank1_deflate",
        "ml_numerical",
        "medium",
        "Deterministic Rank-K Truncated SVD via Power Iteration on `A^T A` & Deflation",
        "Compute the top-`k` singular values of dense matrix `A: list[list[float]]` via deterministic Gram power iteration (`B = A^T A`, initialized to unit vector `[1/sqrt(d), ...]`) with Wielandt/Hotelling rank-1 deflation `A <- A - sigma * u v^T`, returning descending singular values rounded to 4 decimal places.",
        "top_k_singular_values",
        "O(k * iters * M * N) time and O(M * N) space",
        ["ml", "svd", "low-rank", "linear-algebra"],
        [
            "sv = top_k_singular_values([[3.0, 0.0], [0.0, 4.0], [0.0, 0.0]], 2); assert [round(x, 2) for x in sv] == [4.0, 3.0]",
            "sv = top_k_singular_values([[1.0, 1.0], [1.0, 1.0]], 2); assert abs(sv[0] - 2.0) < 1e-3 and sv[1] < 1e-3",
            "assert top_k_singular_values([], 2) == []",
            "assert top_k_singular_values([[0.0, 0.0]], 1) == [0.0]",
            "sv = top_k_singular_values([[2.0, 0.0], [0.0, 5.0]], 1); assert abs(sv[0] - 5.0) < 1e-3",
        ],
        (
            "1. Work on a mutable copy of `A` (`m x n`).\n"
            "2. Rank-1 deflation invariant: iterate `v <- normalize(A^T (A v))` (`100` steps) using asymmetric starting weights so degenerate equal eigenvalues still decouple smoothly, recover `u = normalize(A v)` and `sigma = norm(A v)`, then deflate `A -= sigma * u v^T` to isolate the orthogonal next singular mode!\n"
            "3. Guard zero matrices returning `0.0` cleanly.\n"
            "4. Complexity: O(k * iters * M * N) time and O(M * N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def top_k_singular_values(mat: List[List[float]], k: int, iters: int = 80) -> List[float]:\n"
            '    """Estimate top-k singular values via power iteration and Hotelling rank-1 deflation."""\n'
            "    if not mat or not mat[0] or k <= 0:\n"
            "        return []\n"
            "    m, n = len(mat), len(mat[0])\n"
            "    a = [list(map(float, r)) for r in mat]\n"
            "    out: List[float] = []\n"
            "    for _ in range(min(k, m, n)):\n"
            "        v = [1.0 + 0.13 * j for j in range(n)]\n"
            "        vn = math.sqrt(sum(x * x for x in v)) or 1.0\n"
            "        v = [x / vn for x in v]\n"
            "        for _ in range(iters):\n"
            "            av = [sum(a[i][j] * v[j] for j in range(n)) for i in range(m)]\n"
            "            atav = [sum(a[i][j] * av[i] for i in range(m)) for j in range(n)]\n"
            "            norm = math.sqrt(sum(x * x for x in atav))\n"
            "            if norm < 1e-12:\n"
            "                break\n"
            "            v = [x / norm for x in atav]\n"
            "        u_raw = [sum(a[i][j] * v[j] for j in range(n)) for i in range(m)]\n"
            "        sig = math.sqrt(sum(x * x for x in u_raw))\n"
            "        out.append(round(sig, 4))\n"
            "        if sig < 1e-12:\n"
            "            continue\n"
            "        u = [x / sig for x in u_raw]\n"
            "        for i in range(m):\n"
            "            for j in range(n):\n"
            "                a[i][j] -= sig * u[i] * v[j]\n"
            "    return out\n"
        ),
    ),
    _mk_b6(
        "ml_group_norm_forward_3d",
        "ml_numerical",
        "easy",
        "GroupNorm Forward Pass Over `(C, L)` Feature Map with Affine `(gamma, beta)`",
        "Given `(C, L)` tensor `x: list[list[float]]`, `num_groups: int`, `gamma: list[float]`, `beta: list[float]`, and `eps: float = 1e-5`, normalize each channel group of size `C // num_groups` across its `(group_size * L)` slice independently of batch size, then apply channelwise `gamma[c] * norm + beta[c]`.",
        "group_norm_2d",
        "O(C * L) single pass per group and O(C * L) space",
        ["ml", "group-norm", "normalization", "cnn"],
        [
            "out = group_norm_2d([[1.0, 3.0], [1.0, 3.0], [10.0, 10.0], [10.0, 10.0]], 2, [1.0]*4, [0.0]*4); assert abs(out[0][0] + 1.0) < 1e-3 and abs(out[0][1] - 1.0) < 1e-3 and out[2] == [0.0, 0.0]",
            "out = group_norm_2d([[2.0, 4.0], [6.0, 8.0]], 1, [2.0, 0.5], [1.0, -1.0]); assert abs(out[0][0] - (1.0 + 2.0 * (-3.0 / (5.0**0.5)))) < 1e-3",
            "assert group_norm_2d([], 1, [], []) == []",
            "ok = False\ntry:\n    group_norm_2d([[1.0], [2.0], [3.0]], 2, [1.0]*3, [0.0]*3)\nexcept ValueError:\n    ok = True\nassert ok",
            "out = group_norm_2d([[5.0, 5.0]], 1, [3.0], [2.0]); assert out == [[2.0, 2.0]]",
        ],
        (
            "1. Validate `num_groups > 0` and `len(x) % num_groups == 0`.\n"
            "2. Group-statistics invariant: for group `g` covering channels `[g*gs .. (g+1)*gs)`, pool all `gs * L` elements to compute one shared `mean` and `var`, keeping output statistics invariant to batch size unlike BatchNorm while allowing `gs < C` unlike LayerNorm!\n"
            "3. Scale and shift per channel with `(gamma[c], beta[c])`.\n"
            "4. Complexity: O(C * L) time and O(C * L) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def group_norm_2d(\n"
            "    x: List[List[float]],\n"
            "    num_groups: int,\n"
            "    gamma: List[float],\n"
            "    beta: List[float],\n"
            "    eps: float = 1e-5,\n"
            ") -> List[List[float]]:\n"
            '    """Compute GroupNorm over (C, L) feature map with channelwise gamma/beta."""\n'
            "    c = len(x)\n"
            "    if c == 0:\n"
            "        return []\n"
            "    if num_groups <= 0 or c % num_groups != 0:\n"
            "        raise ValueError('channels must be divisible by num_groups')\n"
            "    gs = c // num_groups\n"
            "    out = [[0.0] * len(row) for row in x]\n"
            "    for g in range(num_groups):\n"
            "        c0, c1 = g * gs, (g + 1) * gs\n"
            "        vals = [v for row in x[c0:c1] for v in row]\n"
            "        if not vals:\n"
            "            continue\n"
            "        mean = sum(vals) / len(vals)\n"
            "        var = sum((v - mean) ** 2 for v in vals) / len(vals)\n"
            "        inv_std = 1.0 / math.sqrt(var + eps)\n"
            "        for ch in range(c0, c1):\n"
            "            for idx, v in enumerate(x[ch]):\n"
            "                out[ch][idx] = round(gamma[ch] * ((v - mean) * inv_std) + beta[ch], 6)\n"
            "    return out\n"
        ),
    ),
    _mk_b6(
        "ml_lora_merge_low_rank_delta",
        "ml_numerical",
        "easy",
        "LoRA Low-Rank Weight Adapter Merging (`W_merged = W + (alpha / r) * B @ A`)",
        "Given frozen base matrix `W` `(d_out x d_in)`, LoRA down-projection `A` `(r x d_in)`, up-projection `B` `(d_out x r)`, and scaling `alpha: float`, compute merged inference weights `W + (alpha / r) * (B @ A)` returning matrix rounded to 5 decimal places.",
        "merge_lora_weights",
        "O(d_out * d_in * r) multiply-accumulate",
        ["ml", "lora", "fine-tuning", "linear-algebra"],
        [
            "w = merge_lora_weights([[1.0, 0.0], [0.0, 1.0]], [[1.0, 2.0]], [[3.0], [4.0]], alpha=2.0)\nassert w == [[7.0, 12.0], [8.0, 17.0]]",
            "w = merge_lora_weights([[2.0, 3.0]], [[1.0, 0.0], [0.0, 1.0]], [[1.0, 2.0]], alpha=4.0)\nassert w == [[4.0, 7.0]]",
            "assert merge_lora_weights([], [], [], 8.0) == []",
            "w = merge_lora_weights([[1.0]], [[0.0]], [[9.0]], alpha=16.0); assert w == [[1.0]]",
            "ok = False\ntry:\n    merge_lora_weights([[1.0, 2.0]], [[1.0]], [[1.0]], 1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate dimensions: `B` is `(d_out x r)` and `A` is `(r x d_in)` matching `W` `(d_out x d_in)` with rank `r > 0`.\n"
            "2. Zero-overhead inference invariant: scaling low-rank product `B @ A` by `scale = alpha / r` and folding it directly into `W` eliminates adapter runtime latency completely while preserving exact linear forward parity `W x + (alpha/r) B(Ax)`!\n"
            "3. Guard empty matrices cleanly.\n"
            "4. Complexity: O(d_out * d_in * r) time and O(d_out * d_in) space."
        ),
        (
            "from typing import List\n\n\n"
            "def merge_lora_weights(\n"
            "    w: List[List[float]],\n"
            "    a: List[List[float]],\n"
            "    b: List[List[float]],\n"
            "    alpha: float,\n"
            ") -> List[List[float]]:\n"
            '    """Fold LoRA low-rank adapter (alpha/r) * B @ A into base weight matrix W."""\n'
            "    if not w:\n"
            "        return []\n"
            "    d_out, d_in = len(w), len(w[0])\n"
            "    r = len(a)\n"
            "    if r == 0 or len(a[0]) != d_in or len(b) != d_out or len(b[0]) != r:\n"
            "        raise ValueError('incompatible LoRA matrix shapes')\n"
            "    scale = alpha / r\n"
            "    merged: List[List[float]] = []\n"
            "    for i in range(d_out):\n"
            "        row: List[float] = []\n"
            "        for j in range(d_in):\n"
            "            delta = sum(b[i][k] * a[k][j] for k in range(r))\n"
            "            row.append(round(w[i][j] + scale * delta, 5))\n"
            "        merged.append(row)\n"
            "    return merged\n"
        ),
    ),
    _mk_b6(
        "ml_gqa_grouped_query_attention",
        "ml_numerical",
        "medium",
        "Grouped-Query Attention (GQA) KV-Head Replication & Causal Masked Attention",
        "Given `Q` `(n_q_heads, seq, d_k)`, `K` `(n_kv_heads, seq, d_k)`, `V` `(n_kv_heads, seq, d_v)` where `n_q_heads % n_kv_heads == 0`, broadcast each KV head across `group_size = n_q_heads // n_kv_heads` query heads, apply upper-triangular causal mask (`-1e9` for `j > i`) + scaled softmax (`1/sqrt(d_k)`), and return `(n_q_heads, seq, d_v)` rounded to 5 decimal places.",
        "grouped_query_attention",
        "O(H_q * T^2 * d) attention time and O(H_q * T^2) space",
        ["ml", "gqa", "transformer", "causal-attention"],
        [
            "q = [[[1.0, 0.0], [0.0, 1.0]], [[0.0, 1.0], [1.0, 0.0]]]; k = [[[1.0, 0.0], [0.0, 1.0]]]; v = [[[10.0], [20.0]]]\nout = grouped_query_attention(q, k, v)\nassert len(out) == 2 and out[0][0] == [10.0] and out[1][0] == [10.0] and out[0][1][0] > out[1][1][0]",
            "assert grouped_query_attention([], [], []) == []",
            "ok = False\ntry:\n    grouped_query_attention([[[1.0]], [[1.0]], [[1.0]]], [[[1.0]], [[1.0]]], [[[1.0]], [[1.0]]])\nexcept ValueError:\n    ok = True\nassert ok",
            "out = grouped_query_attention([[[0.0, 0.0], [0.0, 0.0]]], [[[0.0, 0.0], [0.0, 0.0]]], [[[2.0], [6.0]]]); assert out == [[[2.0], [4.0]]]",
            "out = grouped_query_attention([[[1.0]]], [[[1.0]]], [[[42.0]]]); assert out == [[[42.0]]]",
        ],
        (
            "1. Validate `n_q % n_kv == 0` and compute `group = n_q // n_kv`, mapping query head `hq` to KV head `hkv = hq // group`.\n"
            "2. Causal-GQA invariant: sharing `K[hq // group], V[hq // group]` cuts KV-cache footprint by `group`x while masking `j > i` prevents future token leakage (`t=0` attends strictly to token `0`)!\n"
            "3. Stabilize row softmax by subtracting row max over valid `j <= i` positions.\n"
            "4. Complexity: O(n_q * T^2 * d) time and O(n_q * T^2) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def grouped_query_attention(\n"
            "    q: List[List[List[float]]],\n"
            "    k: List[List[List[float]]],\n"
            "    v: List[List[List[float]]],\n"
            ") -> List[List[List[float]]]:\n"
            '    """Compute causal Grouped-Query Attention sharing KV heads across query groups."""\n'
            "    if not q:\n"
            "        return []\n"
            "    hq, hkv = len(q), len(k)\n"
            "    if hkv == 0 or hq % hkv != 0:\n"
            "        raise ValueError('n_q_heads must be a positive multiple of n_kv_heads')\n"
            "    grp = hq // hkv\n"
            "    t = len(q[0])\n"
            "    dk = len(q[0][0])\n"
            "    dv = len(v[0][0])\n"
            "    scale = 1.0 / math.sqrt(max(1, dk))\n"
            "    out: List[List[List[float]]] = []\n"
            "    for h in range(hq):\n"
            "        kh = k[h // grp]\n"
            "        vh = v[h // grp]\n"
            "        head_out: List[List[float]] = []\n"
            "        for i in range(t):\n"
            "            logits = [sum(q[h][i][d] * kh[j][d] for d in range(dk)) * scale for j in range(i + 1)]\n"
            "            mx = max(logits)\n"
            "            exps = [math.exp(x - mx) for x in logits]\n"
            "            denom = sum(exps)\n"
            "            probs = [e / denom for e in exps]\n"
            "            row = [round(sum(probs[j] * vh[j][d] for j in range(i + 1)), 5) for d in range(dv)]\n"
            "            head_out.append(row)\n"
            "        out.append(head_out)\n"
            "    return out\n"
        ),
    ),
    _mk_b6(
        "ml_dpo_preference_loss",
        "ml_numerical",
        "medium",
        "Direct Preference Optimization (DPO) Pairwise Log-Ratio Loss & Reward Margin",
        "Given policy log-probs `(pi_win, pi_lose)` and frozen reference log-probs `(ref_win, ref_lose)` across `N` preference pairs plus `beta: float`, compute exact mean DPO loss `-mean(logsigmoid(beta * ((pi_win - ref_win) - (pi_lose - ref_lose))))` and mean implicit reward margin `beta * mean((pi_win - ref_win) - (pi_lose - ref_lose))`.",
        "compute_dpo_loss",
        "O(N) numerically stable logaddexp pass",
        ["ml", "dpo", "rlhf", "alignment"],
        [
            "loss, margin = compute_dpo_loss([-1.0], [-2.0], [-1.0], [-2.0], beta=0.1); assert abs(loss - 0.693147) < 1e-5 and margin == 0.0",
            "loss, margin = compute_dpo_loss([-0.5], [-3.0], [-1.0], [-1.0], beta=1.0); assert loss < 0.1 and margin == 2.5",
            "loss, margin = compute_dpo_loss([-500.0], [0.0], [0.0], [0.0], beta=1.0); assert abs(loss - 500.0) < 1e-4 and margin == -500.0",
            "assert compute_dpo_loss([], [], [], [], 0.1) == (0.0, 0.0)",
            "loss, margin = compute_dpo_loss([0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], 0.5); assert abs(loss - 0.693147) < 1e-5",
        ],
        (
            "1. Compute log-ratio difference `logits = beta * ((pw - rw) - (pl - rl))` per pair.\n"
            "2. Overflow-free softplus invariant: evaluate `-logsigmoid(z)` as `softplus(-z) = max(0, -z) + log1p(exp(-abs(-z)))` so large negative margins like `z = -500` return exact `+500.0` cleanly instead of overflowing `exp(500)`!\n"
            "3. Guard empty inputs returning `(0.0, 0.0)`.\n"
            "4. Complexity: O(N) time and O(1) extra space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def compute_dpo_loss(\n"
            "    pi_win: List[float],\n"
            "    pi_lose: List[float],\n"
            "    ref_win: List[float],\n"
            "    ref_lose: List[float],\n"
            "    beta: float = 0.1,\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute numerically stable DPO preference loss and mean reward margin."""\n'
            "    n = len(pi_win)\n"
            "    if n == 0:\n"
            "        return 0.0, 0.0\n"
            "    tot_loss = 0.0\n"
            "    tot_margin = 0.0\n"
            "    for pw, pl, rw, rl in zip(pi_win, pi_lose, ref_win, ref_lose):\n"
            "        z = beta * ((pw - rw) - (pl - rl))\n"
            "        nz = -z\n"
            "        loss_i = max(0.0, nz) + math.log1p(math.exp(-abs(nz)))\n"
            "        tot_loss += loss_i\n"
            "        tot_margin += z\n"
            "    return round(tot_loss / n, 6), round(tot_margin / n, 6)\n"
        ),
    ),
    _mk_b6(
        "ml_newton_raphson_2d_opt",
        "ml_numerical",
        "medium",
        "Damped Newton-Raphson Multivariate Root Finder via Exact Jacobian Inverse",
        "Find a root of smooth 2D vector function `f(x, y) = (u(x, y), v(x, y))` given analytical Jacobian `jac(x, y) -> [[ux, uy], [vx, vy]]` from initial guess `(x0, y0)` using backtracking step damping if residual grows, returning `(x, y)` rounded to 6 decimal places.",
        "newton_2d_root",
        "O(iters) 2x2 solves and O(1) space",
        ["ml", "numerical", "newton-raphson", "root-finding"],
        [
            "f = lambda x, y: (x*x + y*y - 5.0, x - y - 1.0)\nj = lambda x, y: [[2*x, 2*y], [1.0, -1.0]]\nrx, ry = newton_2d_root(f, j, 3.0, 2.0)\nassert abs(rx - 2.0) < 1e-5 and abs(ry - 1.0) < 1e-5",
            "f = lambda x, y: (2*x - 6.0, 3*y + 9.0)\nj = lambda x, y: [[2.0, 0.0], [0.0, 3.0]]\nassert newton_2d_root(f, j, 0.0, 0.0) == (3.0, -3.0)",
            "f = lambda x, y: (x**3 - 8.0, y**2 - 9.0)\nj = lambda x, y: [[3*x*x, 0.0], [0.0, 2*y]]\nrx, ry = newton_2d_root(f, j, 5.0, 5.0); assert abs(rx - 2.0) < 1e-5 and abs(ry - 3.0) < 1e-5",
            "f = lambda x, y: (x, y); j = lambda x, y: [[1.0, 0.0], [0.0, 1.0]]\nassert newton_2d_root(f, j, 0.0, 0.0) == (0.0, 0.0)",
            "ok = False\ntry:\n    newton_2d_root(lambda x, y: (1.0, 1.0), lambda x, y: [[0.0, 0.0], [0.0, 0.0]], 1.0, 1.0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Evaluate residual `r = (u, v)` and exit immediately once `hypot(u, v) <= tol`.\n"
            "2. Cramer 2x2 Newton step + Armijo damping invariant: invert `2x2` Jacobian `J` analytically (`det = ux*vy - uy*vx`, raising `ValueError` on singular Jacobian), compute `dx, dy`, and halve step size `alpha` until `||f(x + alpha*dx, y + alpha*dy)|| < ||f(x, y)||` for monotone global descent!\n"
            "3. Guard singular Jacobians cleanly.\n"
            "4. Complexity: O(iters) evaluations and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Callable, List, Tuple\n\n\n"
            "def newton_2d_root(\n"
            "    f: Callable[[float, float], Tuple[float, float]],\n"
            "    jac: Callable[[float, float], List[List[float]]],\n"
            "    x0: float,\n"
            "    y0: float,\n"
            "    tol: float = 1e-9,\n"
            "    max_iter: int = 50,\n"
            ") -> Tuple[float, float]:\n"
            '    """Solve 2D nonlinear system f(x, y) = (0, 0) via backtracking-damped Newton method."""\n'
            "    x, y = float(x0), float(y0)\n"
            "    for _ in range(max_iter):\n"
            "        u, v = f(x, y)\n"
            "        norm0 = math.hypot(u, v)\n"
            "        if norm0 <= tol:\n"
            "            break\n"
            "        j = jac(x, y)\n"
            "        det = j[0][0] * j[1][1] - j[0][1] * j[1][0]\n"
            "        if abs(det) < 1e-14:\n"
            "            raise ValueError('singular Jacobian')\n"
            "        dx = (-u * j[1][1] + v * j[0][1]) / det\n"
            "        dy = (-j[0][0] * v + j[1][0] * u) / det\n"
            "        alpha = 1.0\n"
            "        while alpha > 1e-6:\n"
            "            un, vn = f(x + alpha * dx, y + alpha * dy)\n"
            "            if math.hypot(un, vn) < norm0:\n"
            "                break\n"
            "            alpha *= 0.5\n"
            "        x += alpha * dx\n"
            "        y += alpha * dy\n"
            "    return round(x, 6), round(y, 6)\n"
        ),
    ),
    _mk_b6(
        "ml_trapezoidal_pr_auc",
        "ml_numerical",
        "medium",
        "Precision-Recall Area Under Curve (PR-AUC) Step-Exact Average Precision",
        "Given binary `y_true: list[int]` (`0/1`) and predicted scores `y_score: list[float]`, sort descending by score (grouping tied scores simultaneously so threshold step jumps happen atomically!) and compute exact step-wise Average Precision `AP = sum_k (R_k - R_{k-1}) * P_k` rounded to 5 decimal places.",
        "average_precision_score",
        "O(N log N) sort and O(N) scan",
        ["ml", "metrics", "pr-auc", "average-precision"],
        [
            "assert average_precision_score([1, 0, 1, 0], [0.9, 0.8, 0.7, 0.1]) == round(0.5 * 1.0 + 0.5 * (2/3), 5)",
            "assert average_precision_score([1, 1, 0], [0.9, 0.9, 0.1]) == 1.0",
            "assert average_precision_score([0, 0, 0], [0.9, 0.5, 0.1]) == 0.0",
            "assert average_precision_score([], []) == 0.0",
            "assert average_precision_score([0, 1], [0.5, 0.5]) == 0.5",
        ],
        (
            "1. Count total positives `P_tot`; return `0.0` if empty or `P_tot == 0`.\n"
            "2. Tie-group threshold invariant: sort `(score, label)` descending and process ALL items sharing the same `score` together as one threshold decision step BEFORE updating `recall` and multiplying `delta_recall * precision`, eliminating optimistic tie-ordering bias!\n"
            "3. Accumulate `(new_tp - prev_tp) / P_tot * (new_tp / total_seen)` cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def average_precision_score(y_true: List[int], y_score: List[float]) -> float:\n"
            '    """Compute exact tie-aware step-wise Average Precision (PR-AUC)."""\n'
            "    if not y_true or len(y_true) != len(y_score):\n"
            "        return 0.0\n"
            "    pos_total = sum(1 for y in y_true if y == 1)\n"
            "    if pos_total == 0:\n"
            "        return 0.0\n"
            "    pairs = sorted(zip(y_score, y_true), key=lambda x: x[0], reverse=True)\n"
            "    tp = 0\n"
            "    seen = 0\n"
            "    ap = 0.0\n"
            "    i, n = 0, len(pairs)\n"
            "    while i < n:\n"
            "        sc = pairs[i][0]\n"
            "        prev_tp = tp\n"
            "        while i < n and pairs[i][0] == sc:\n"
            "            seen += 1\n"
            "            if pairs[i][1] == 1:\n"
            "                tp += 1\n"
            "            i += 1\n"
            "        if tp > prev_tp:\n"
            "            ap += ((tp - prev_tp) / pos_total) * (tp / seen)\n"
            "    return round(ap, 5)\n"
        ),
    ),
    _mk_b6(
        "ml_knn_kdtree_nearest_exact",
        "ml_numerical",
        "hard",
        "Exact 2D KD-Tree Construction & Branch-and-Bound k-Nearest Neighbors Search",
        "Build a 2D KD-tree over `points: list[tuple[float, float]]` alternating `x`/`y` median splits, and answer `k_nearest_2d(points, query, k)` returning the `k` closest points sorted by `(dist_sq, point)` using branch-and-bound hyperplane pruning.",
        "k_nearest_2d",
        "O(N log N) build + O(k log N) typical query",
        ["ml", "kd-tree", "knn", "spatial"],
        [
            "pts = [(0.0, 0.0), (2.0, 0.0), (5.0, 5.0), (1.0, 1.0), (-1.0, 0.5)]\nassert k_nearest_2d(pts, (0.2, 0.1), 2) == [(0.0, 0.0), (1.0, 1.0)]",
            "assert k_nearest_2d([], (0.0, 0.0), 3) == []",
            "assert k_nearest_2d([(1.0, 1.0)], (0.0, 0.0), 5) == [(1.0, 1.0)]",
            "pts = [(0.0, 1.0), (1.0, 0.0), (-1.0, 0.0), (0.0, -1.0)]\nassert len(k_nearest_2d(pts, (0.0, 0.0), 4)) == 4",
            "assert k_nearest_2d([(3.0, 4.0), (0.0, 0.0)], (1.0, 1.0), 0) == []",
        ],
        (
            "1. Build balanced KD-tree recursively selecting median along `axis = depth % 2`.\n"
            "2. Max-heap branch-and-bound pruning invariant: descend into the half-space containing `query` first maintaining a size-`k` max-heap of `(-dist_sq, point)`; inspect the opposite subtree ONLY if `len(heap) < k` OR perpendicular distance `delta^2 <= -heap[0][0]` guaranteeing exactness!\n"
            "3. Sort final results by `(dist_sq, point)`.\n"
            "4. Complexity: O(N log N) build and O(log N + k) average query."
        ),
        (
            "import heapq\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def k_nearest_2d(\n"
            "    points: List[Tuple[float, float]], query: Tuple[float, float], k: int\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Query exact k nearest 2D neighbors using a KD-tree with hyperplane pruning."""\n'
            "    if not points or k <= 0:\n"
            "        return []\n"
            "    def build(pts: List[Tuple[float, float]], depth: int) -> Optional[Tuple[Any, ...]]:\n"
            "        if not pts:\n"
            "            return None\n"
            "        ax = depth & 1\n"
            "        s = sorted(pts, key=lambda p: p[ax])\n"
            "        mid = len(s) >> 1\n"
            "        return (s[mid], ax, build(s[:mid], depth + 1), build(s[mid + 1 :], depth + 1))\n"
            "    root = build(points, 0)\n"
            "    heap: List[Tuple[float, Tuple[float, float]]] = []\n"
            "    def search(node: Optional[Tuple[Any, ...]]) -> None:\n"
            "        if node is None:\n"
            "            return\n"
            "        pt, ax, left, right = node\n"
            "        d2 = (pt[0] - query[0]) ** 2 + (pt[1] - query[1]) ** 2\n"
            "        item = (-d2, (-pt[0], -pt[1]), pt)\n"
            "        if len(heap) < k:\n"
            "            heapq.heappush(heap, item)\n"
            "        elif item > heap[0]:\n"
            "            heapq.heapreplace(heap, item)\n"
            "        diff = query[ax] - pt[ax]\n"
            "        near, far = (left, right) if diff <= 0 else (right, left)\n"
            "        search(near)\n"
            "        if len(heap) < k or diff * diff <= -heap[0][0]:\n"
            "            search(far)\n"
            "    search(root)\n"
            "    return [p for _, _, p in sorted(heap, key=lambda x: (-x[0], x[2]))]\n"
        ),
    ),
    _mk_b6(
        "ml_cosine_similarity_topk_ann",
        "ml_numerical",
        "easy",
        "L2-Normalized Vector Corpus Top-K Cosine Similarity Retriever",
        "Given dense query `q: list[float]` and document embeddings `docs: list[tuple[str, list[float]]]` (some possibly zero-norm!), compute exact cosine similarities safely (`0.0` on zero vectors) and return top-`k` `(doc_id, round(sim, 5))` sorted by `(-sim, doc_id)`.",
        "topk_cosine_search",
        "O(N * D + N log K) time and O(N) space",
        ["ml", "embeddings", "cosine-similarity", "retrieval"],
        [
            "res = topk_cosine_search([1.0, 0.0], [('d1', [2.0, 0.0]), ('d2', [0.0, 5.0]), ('d3', [1.0, 1.0])], 2); assert res == [('d1', 1.0), ('d3', 0.70711)]",
            "assert topk_cosine_search([0.0, 0.0], [('d1', [1.0, 0.0])], 1) == [('d1', 0.0)]",
            "assert topk_cosine_search([1.0], [('z', [0.0]), ('a', [3.0])], 2) == [('a', 1.0), ('z', 0.0)]",
            "assert topk_cosine_search([1.0], [], 3) == []",
            "assert topk_cosine_search([1.0], [('a', [1.0])], 0) == []",
        ],
        (
            "1. Compute query Euclidean norm `qn = hypot(*q)` (`math.sqrt(sum(v*v))`); if zero, return `0.0` similarities sorted by `doc_id`.\n"
            "2. Zero-norm & deterministic tie-break invariant: compute `dot(q, d) / (qn * dn)` guarding `dn == 0` with `0.0` rather than `ZeroDivisionError`, sorting by `(-round(sim, 5), doc_id)`!\n"
            "3. Slice top `k` safely.\n"
            "4. Complexity: O(N * D + N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def topk_cosine_search(\n"
            "    query: List[float], docs: List[Tuple[str, List[float]]], k: int\n"
            ") -> List[Tuple[str, float]]:\n"
            '    """Retrieve top-k documents by zero-safe L2-normalized cosine similarity."""\n'
            "    if not docs or k <= 0:\n"
            "        return []\n"
            "    qn = math.sqrt(sum(v * v for v in query))\n"
            "    scored: List[Tuple[str, float]] = []\n"
            "    for doc_id, vec in docs:\n"
            "        dn = math.sqrt(sum(v * v for v in vec))\n"
            "        if qn == 0.0 or dn == 0.0:\n"
            "            sim = 0.0\n"
            "        else:\n"
            "            sim = sum(a * b for a, b in zip(query, vec)) / (qn * dn)\n"
            "        scored.append((doc_id, round(sim, 5)))\n"
            "    scored.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return scored[:k]\n"
        ),
    ),
    _mk_b6(
        "ml_ridge_gd_vs_closed_norm_eq",
        "ml_numerical",
        "medium",
        "Linear System Solver with Tikhonov Ridge Regularization (`(X^T X + lam I) w = X^T y`)",
        "Solve L2-regularized linear regression `w = argmin ||Xw - y||^2 + lam * ||w||^2` by assembling normal equations `A = X^T X + lam * I`, `b = X^T y` and running partial-pivot Gaussian elimination returning weights rounded to 5 decimal places.",
        "solve_ridge_normal_eq",
        "O(N * D^2 + D^3) normal solve and O(D^2) space",
        ["ml", "ridge", "tikhonov", "gaussian-elimination"],
        [
            "w = solve_ridge_normal_eq([[1.0, 1.0], [2.0, 2.0]], [2.0, 4.0], lam=1.0); assert w == [0.90909, 0.90909]",
            "w = solve_ridge_normal_eq([[1.0, 0.0], [0.0, 2.0]], [3.0, 8.0], lam=0.0); assert w == [3.0, 4.0]",
            "assert solve_ridge_normal_eq([], [], 1.0) == []",
            "w = solve_ridge_normal_eq([[1.0, 1.0], [1.0, 1.0]], [4.0, 4.0], lam=0.5); assert w == [1.77778, 1.77778]",
            "w = solve_ridge_normal_eq([[0.0]], [5.0], lam=1.0); assert w == [0.0]",
        ],
        (
            "1. Accumulate symmetric Gram matrix `A = X^T X` adding `lam` on every diagonal `A[j][j] += lam`, and RHS `b = X^T y`.\n"
            "2. Positive-definite conditioning invariant: even on rank-deficient collinear columns (`[[1, 1], [2, 2]]`), adding `lam > 0` makes `X^T X + lam I` strictly SPD and nonsingular for stable partial-pivot elimination!\n"
            "3. Perform partial-pivot Gaussian elimination and back-substitution cleanly.\n"
            "4. Complexity: O(N * D^2 + D^3) time and O(D^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def solve_ridge_normal_eq(\n"
            "    x: List[List[float]], y: List[float], lam: float\n"
            ") -> List[float]:\n"
            '    """Solve Ridge regression (X^T X + lam*I) w = X^T y via partial-pivot elimination."""\n'
            "    n = len(x)\n"
            "    if n == 0 or not x[0]:\n"
            "        return []\n"
            "    d = len(x[0])\n"
            "    aug = [[0.0] * (d + 1) for _ in range(d)]\n"
            "    for i in range(d):\n"
            "        aug[i][i] = lam\n"
            "        for j in range(d):\n"
            "            aug[i][j] += sum(x[r][i] * x[r][j] for r in range(n))\n"
            "        aug[i][d] = sum(x[r][i] * y[r] for r in range(n))\n"
            "    for col in range(d):\n"
            "        piv = max(range(col, d), key=lambda r: abs(aug[r][col]))\n"
            "        aug[col], aug[piv] = aug[piv], aug[col]\n"
            "        if abs(aug[col][col]) < 1e-14:\n"
            "            raise ValueError('singular matrix')\n"
            "        for r in range(col + 1, d):\n"
            "            fac = aug[r][col] / aug[col][col]\n"
            "            for c in range(col, d + 1):\n"
            "                aug[r][c] -= fac * aug[col][c]\n"
            "    w = [0.0] * d\n"
            "    for i in range(d - 1, -1, -1):\n"
            "        rhs = aug[i][d] - sum(aug[i][j] * w[j] for j in range(i + 1, d))\n"
            "        w[i] = round(rhs / aug[i][i], 5)\n"
            "    return w\n"
        ),
    ),
    _mk_b6(
        "ml_batch_norm_running_stats",
        "ml_numerical",
        "easy",
        "BatchNorm1D Train/Eval Mode with Momentum Running Mean/Var Tracker",
        "Implement `BatchNorm1D(num_features: int, momentum: float = 0.1, eps: float = 1e-5)` supporting `forward(batch, training=True)` returning normalized outputs (`gamma=1, beta=0`) while updating running mean/var via biased batch variance and Bessel-corrected unbiased `(n / (n - 1)) * batch_var` running variance during `training=True`, using frozen running stats during `training=False`.",
        "BatchNorm1D",
        "O(B * C) per forward pass and O(C) state",
        ["ml", "batchnorm", "training-eval", "normalization"],
        [
            "bn = BatchNorm1D(2, 0.1); out = bn.forward([[1.0, 2.0], [3.0, 6.0]], training=True); assert out == [[-1.0, -1.0], [1.0, 1.0]] and bn.running_mean == [0.2, 0.4]",
            "bn = BatchNorm1D(1, 0.5); bn.forward([[0.0], [2.0]], True); eval_out = bn.forward([[1.0]], False); assert abs(eval_out[0][0] - 0.40825) < 1e-3",
            "bn = BatchNorm1D(2); assert bn.forward([], True) == []",
            "bn = BatchNorm1D(1); out = bn.forward([[5.0], [5.0]], True); assert out == [[0.0], [0.0]]",
            "bn = BatchNorm1D(1); out = bn.forward([[3.0]], False); assert abs(out[0][0] - 3.0) < 1e-4",
        ],
        (
            "1. Keep `running_mean = [0.0]*C` and `running_var = [1.0]*C`.\n"
            "2. Train/Eval statistics invariant: in `training=True` normalize by current batch `(mean, var)` while updating `running_mean = (1-m)*rm + m*mean` and `running_var = (1-m)*rv + m*unbiased_var`; in `training=False` freeze state and normalize solely with `(running_mean, running_var)` so single-sample inference works cleanly!\n"
            "3. Guard `B <= 1` unbiased denominator cleanly.\n"
            "4. Complexity: O(B * C) time and O(C) state."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "class BatchNorm1D:\n"
            '    """1D BatchNorm tracking running mean and Bessel-corrected variance across train/eval modes."""\n\n'
            "    def __init__(self, num_features: int, momentum: float = 0.1, eps: float = 1e-5) -> None:\n"
            "        self.c = num_features\n"
            "        self.mom = momentum\n"
            "        self.eps = eps\n"
            "        self.running_mean = [0.0] * num_features\n"
            "        self.running_var = [1.0] * num_features\n\n"
            "    def forward(self, batch: List[List[float]], training: bool = True) -> List[List[float]]:\n"
            "        b = len(batch)\n"
            "        if b == 0:\n"
            "            return []\n"
            "        if training:\n"
            "            means = [sum(batch[r][j] for r in range(b)) / b for j in range(self.c)]\n"
            "            vars_b = [sum((batch[r][j] - means[j]) ** 2 for r in range(b)) / b for j in range(self.c)]\n"
            "            for j in range(self.c):\n"
            "                unbiased = vars_b[j] * (b / (b - 1)) if b > 1 else vars_b[j]\n"
            "                self.running_mean[j] = round((1.0 - self.mom) * self.running_mean[j] + self.mom * means[j], 6)\n"
            "                self.running_var[j] = round((1.0 - self.mom) * self.running_var[j] + self.mom * unbiased, 6)\n"
            "            mu, var = means, vars_b\n"
            "        else:\n"
            "            mu, var = self.running_mean, self.running_var\n"
            "        inv = [1.0 / math.sqrt(v + self.eps) for v in var]\n"
            "        return [[round((batch[r][j] - mu[j]) * inv[j], 5) for j in range(self.c)] for r in range(b)]\n"
        ),
    ),
    _mk_b6(
        "ml_beam_search_ngram_ban",
        "ml_numerical",
        "medium",
        "Autoregressive Beam Search with No-Repeat N-Gram Blocking & Length Penalty",
        "Given step-by-step transition log-prob callback `step_fn(prefix) -> dict[int, float]`, `eos_id: int`, `beam_width: int`, `max_steps: int`, `no_repeat_ngram: int`, and `alpha: float` (`score / (len ** alpha)`), decode the highest length-penalized sequence prohibiting any repeated `no_repeat_ngram` tuple inside a hypothesis.",
        "beam_search_no_repeat",
        "O(T * B * V) search and O(B * T) space",
        ["ml", "beam-search", "decoding", "ngram-blocking"],
        [
            "def step(p):\n    if not p: return {1: -0.1, 2: -1.0}\n    if p[-1] == 1: return {1: -0.05, 3: -0.2}\n    return {99: -0.1}\nassert beam_search_no_repeat(step, 99, 2, 5, 2, 0.0) == [1, 3, 99]",
            "def step(p):\n    return {99: -0.2} if len(p) >= 2 else {5: -0.1}\nassert beam_search_no_repeat(step, 99, 2, 4, 0, 0.6) == [5, 5, 99]",
            "assert beam_search_no_repeat(lambda p: {99: -0.1}, 99, 2, 3, 2, 0.0) == [99]",
            "assert beam_search_no_repeat(lambda p: {1: -0.5}, 99, 1, 2, 0, 0.0) == [1, 1]",
            "assert beam_search_no_repeat(lambda p: {}, 99, 2, 3, 2, 0.0) == []",
        ],
        (
            "1. Track active beams `(raw_logprob, token_list)` and finished EOS-terminated candidates.\n"
            "2. No-repeat n-gram invariant: when `no_repeat_ngram >= 2` and `len(prefix) >= n - 1`, ban any candidate next token `tok` whose `(prefix[-(n-1):] + [tok])` already occurred as an earlier n-gram slice of `prefix`!\n"
            "3. Rank finished beams (falling back to active if none reached EOS) by Wu et al. length-penalized score `raw_logprob / (len(seq) ** alpha)`.\n"
            "4. Complexity: O(max_steps * beam_width * |V|) time."
        ),
        (
            "from typing import Callable, Dict, List, Set, Tuple\n\n\n"
            "def beam_search_no_repeat(\n"
            "    step_fn: Callable[[List[int]], Dict[int, float]],\n"
            "    eos_id: int,\n"
            "    beam_width: int,\n"
            "    max_steps: int,\n"
            "    no_repeat_ngram: int = 2,\n"
            "    alpha: float = 0.6,\n"
            ") -> List[int]:\n"
            '    """Decode autoregressive beam search enforcing no-repeat n-gram blocking and length penalty."""\n'
            "    beams: List[Tuple[float, List[int]]] = [(0.0, [])]\n"
            "    finished: List[Tuple[float, List[int]]] = []\n"
            "    def blocked_tokens(seq: List[int]) -> Set[int]:\n"
            "        if no_repeat_ngram < 2 or len(seq) < no_repeat_ngram - 1:\n"
            "            return set()\n"
            "        n1 = no_repeat_ngram - 1\n"
            "        tail = tuple(seq[-n1:])\n"
            "        banned: Set[int] = set()\n"
            "        for i in range(len(seq) - no_repeat_ngram + 1):\n"
            "            if tuple(seq[i : i + n1]) == tail:\n"
            "                banned.add(seq[i + n1])\n"
            "        return banned\n"
            "    for _ in range(max_steps):\n"
            "        if not beams:\n"
            "            break\n"
            "        cands: List[Tuple[float, List[int]]] = []\n"
            "        for lp, seq in beams:\n"
            "            banned = blocked_tokens(seq)\n"
            "            for tok, tlp in step_fn(seq).items():\n"
            "                if tok in banned:\n"
            "                    continue\n"
            "                nseq = seq + [tok]\n"
            "                nlp = lp + tlp\n"
            "                if tok == eos_id:\n"
            "                    finished.append((nlp, nseq))\n"
            "                else:\n"
            "                    cands.append((nlp, nseq))\n"
            "        cands.sort(key=lambda x: (-x[0], x[1]))\n"
            "        beams = cands[:beam_width]\n"
            "    pool = finished if finished else beams\n"
            "    if not pool:\n"
            "        return []\n"
            "    best = max(pool, key=lambda x: x[0] / (max(1, len(x[1])) ** alpha))\n"
            "    return best[1]\n"
        ),
    ),
    _mk_b6(
        "ml_silu_geglu_ffn_block",
        "ml_numerical",
        "easy",
        "SwiGLU / GeGLU Gated Feed-Forward Layer (`(W_gate x * silu_or_gelu) * (W_up x)`)",
        "Implement single-vector `swiglu_ffn_forward(x, w_gate, w_up, w_down) -> list[float]` evaluating `SiLU(w_gate @ x) * (w_up @ x)` followed by `w_down` linear down-projection (where `SiLU(z) = z / (1 + exp(-z))` overflow-safe!).",
        "swiglu_ffn_forward",
        "O(d_ff * d_model) matvecs and O(d_ff) space",
        ["ml", "swiglu", "llama", "ffn"],
        [
            "out = swiglu_ffn_forward([2.0, 0.0], [[0.0, 0.0], [1.0, 0.0]], [[3.0, 0.0], [1.0, 0.0]], [[1.0, 0.5]]); assert len(out) == 1 and abs(out[0] - 0.5 * (2.0 / (1.0 + 2.718281828**(-2.0))) * 2.0) < 1e-4",
            "assert swiglu_ffn_forward([], [], [], []) == []",
            "out = swiglu_ffn_forward([-1000.0], [[1.0]], [[5.0]], [[1.0]]); assert out == [0.0]",
            "out = swiglu_ffn_forward([0.0], [[1.0]], [[1.0]], [[2.0]]); assert out == [0.0]",
            "out = swiglu_ffn_forward([1.0], [[1000.0]], [[2.0]], [[1.0]]); assert abs(out[0] - 2000.0) < 1e-2",
        ],
        (
            "1. Evaluate linear projections `g = w_gate @ x` and `u = w_up @ x` of hidden dimension `d_ff`.\n"
            "2. Overflow-safe SiLU invariant: compute `sigmoid(z)` piecewise (`1/(1+exp(-z))` for `z >= 0`, `exp(z)/(1+exp(z))` for `z < 0`) so extreme logits like `-1000.0` evaluate cleanly to `0.0` without `OverflowError` before elementwise Hadamard product `silu(g) * u` and `w_down` projection!\n"
            "3. Guard empty vectors cleanly.\n"
            "4. Complexity: O(d_ff * d_model) time and O(d_ff) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def _silu(z: float) -> float:\n"
            "    if z >= 0:\n"
            "        return z / (1.0 + math.exp(-z))\n"
            "    ez = math.exp(z)\n"
            "    return z * ez / (1.0 + ez)\n\n\n"
            "def swiglu_ffn_forward(\n"
            "    x: List[float],\n"
            "    w_gate: List[List[float]],\n"
            "    w_up: List[List[float]],\n"
            "    w_down: List[List[float]],\n"
            ") -> List[float]:\n"
            '    """Evaluate LLaMA-style SwiGLU FFN block w_down @ (SiLU(w_gate @ x) * (w_up @ x))."""\n'
            "    if not x or not w_gate or not w_down:\n"
            "        return []\n"
            "    hid = [\n"
            "        _silu(sum(row_g[j] * x[j] for j in range(len(x))))\n"
            "        * sum(row_u[j] * x[j] for j in range(len(x)))\n"
            "        for row_g, row_u in zip(w_gate, w_up)\n"
            "    ]\n"
            "    return [round(sum(row_d[k] * hid[k] for k in range(len(hid))), 5) for row_d in w_down]\n"
        ),
    ),
    _mk_b6(
        "ml_p2_streaming_median",
        "ml_numerical",
        "hard",
        "Jain-Chlamtac P2 O(1)-Memory Streaming Quantile Estimator (Median / P95)",
        "Implement `P2QuantileEstimator(p: float)` maintaining `5` markers (`q`, `n`, `np_desired`, `dn`) with parabolic P2 update and linear fallback (exact sorted list while `< 5` samples observed!), returning the estimated quantile `q[2]`.",
        "P2QuantileEstimator",
        "O(1) per sample and O(1) memory",
        ["ml", "streaming", "quantile", "p2-algorithm"],
        [
            "est = P2QuantileEstimator(0.5)\nfor x in range(1, 1001):\n    est.observe(float(x))\nassert abs(est.quantile() - 500.5) < 25.0",
            "est = P2QuantileEstimator(0.5); est.observe(10.0); est.observe(30.0); est.observe(20.0); assert est.quantile() == 20.0",
            "est = P2QuantileEstimator(0.95)\nfor x in range(1, 501):\n    est.observe(float(x))\nassert 440.0 <= est.quantile() <= 500.0",
            "est = P2QuantileEstimator(0.5); assert est.quantile() == 0.0",
            "est = P2QuantileEstimator(0.5); [est.observe(7.0) for _ in range(20)]; assert est.quantile() == 7.0",
        ],
        (
            "1. Buffer up to `5` observations initially to initialize sorted heights `q[0..4]`, integer positions `n = [1, 2, 3, 4, 5]`, and target increments `[0, p/2, p, (1+p)/2, 1]`.\n"
            "2. P2 piecewise-parabolic invariant: as each sample shifts extreme bounds or falls into cell `k`, advance right-hand positions `n[j] += 1` and shift each interior marker `i in {1, 2, 3}` toward desired `np[i]` using parabolic interpolation whenever `q[i-1] < q_new < q[i+1]` else linear fallback, ensuring `q` remains strictly monotonic in O(1) space!\n"
            "3. Handle `< 5` observations cleanly via exact empirical interpolation.\n"
            "4. Complexity: O(1) per observation and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "class P2QuantileEstimator:\n"
            '    """O(1)-space Jain-Chlamtac P2 streaming quantile estimator."""\n\n'
            "    def __init__(self, p: float = 0.5) -> None:\n"
            "        self.p = p\n"
            "        self._init: List[float] = []\n"
            "        self.q: List[float] = []\n"
            "        self.n: List[int] = [1, 2, 3, 4, 5]\n"
            "        self.np = [1.0, 1.0 + 2.0 * p, 1.0 + 4.0 * p, 3.0 + 2.0 * p, 5.0]\n"
            "        self.dn = [0.0, p / 2.0, p, (1.0 + p) / 2.0, 1.0]\n\n"
            "    def observe(self, x: float) -> None:\n"
            "        if len(self._init) < 5:\n"
            "            self._init.append(x)\n"
            "            if len(self._init) == 5:\n"
            "                self.q = sorted(self._init)\n"
            "            return\n"
            "        if x < self.q[0]:\n"
            "            self.q[0] = x\n"
            "            k = 0\n"
            "        elif x >= self.q[4]:\n"
            "            self.q[4] = x\n"
            "            k = 3\n"
            "        else:\n"
            "            k = 0\n"
            "            while k < 3 and x >= self.q[k + 1]:\n"
            "                k += 1\n"
            "        for i in range(k + 1, 5):\n"
            "            self.n[i] += 1\n"
            "        for i in range(5):\n"
            "            self.np[i] += self.dn[i]\n"
            "        for i in range(1, 4):\n"
            "            d = self.np[i] - self.n[i]\n"
            "            if (d >= 1.0 and self.n[i + 1] - self.n[i] > 1) or (d <= -1.0 and self.n[i - 1] - self.n[i] < -1):\n"
            "                ds = 1 if d >= 1.0 else -1\n"
            "                n_i, n_l, n_r = self.n[i], self.n[i - 1], self.n[i + 1]\n"
            "                qp = self.q[i] + (ds / (n_r - n_l)) * (\n"
            "                    (n_i - n_l + ds) * (self.q[i + 1] - self.q[i]) / (n_r - n_i)\n"
            "                    + (n_r - n_i - ds) * (self.q[i] - self.q[i - 1]) / (n_i - n_l)\n"
            "                )\n"
            "                if self.q[i - 1] < qp < self.q[i + 1]:\n"
            "                    self.q[i] = qp\n"
            "                else:\n"
            "                    self.q[i] += ds * (self.q[i + ds] - self.q[i]) / (self.n[i + ds] - n_i)\n"
            "                self.n[i] += ds\n\n"
            "    def quantile(self) -> float:\n"
            "        if len(self._init) < 5:\n"
            "            if not self._init:\n"
            "                return 0.0\n"
            "            s = sorted(self._init)\n"
            "            idx = min(len(s) - 1, max(0, round(self.p * (len(s) - 1))))\n"
            "            return s[idx]\n"
            "        return round(self.q[2], 4)\n"
        ),
    ),
    _mk_b6(
        "ml_levenshtein_wer_cer",
        "ml_numerical",
        "easy",
        "Speech/OCR Word Error Rate (WER) Substitutions/Insertions/Deletions Breakdown",
        "Given reference word list `ref` and hypothesis word list `hyp`, compute minimum Levenshtein edit operations `(substitutions, deletions, insertions)` and `wer = round((S + D + I) / len(ref), 4)` (breaking ties conservatively by preferring diagonal/match or lowest cumulative error).",
        "compute_wer_breakdown",
        "O(|ref| * |hyp|) DP and O(|hyp|) or O(|ref|*|hyp|) space",
        ["ml", "asr", "wer", "evaluation"],
        [
            "s, d, ins, wer = compute_wer_breakdown(['the', 'cat', 'sat'], ['the', 'dog', 'sat', 'now']); assert (s, d, ins) == (1, 0, 1) and wer == round(2/3, 4)",
            "assert compute_wer_breakdown(['a', 'b'], ['a', 'b']) == (0, 0, 0, 0.0)",
            "assert compute_wer_breakdown(['a', 'b'], []) == (0, 2, 0, 1.0)",
            "assert compute_wer_breakdown([], ['x', 'y']) == (0, 0, 2, 2.0)",
            "assert compute_wer_breakdown([], []) == (0, 0, 0, 0.0)",
        ],
        (
            "1. Construct DP table storing `(total_edits, S, D, I)` tuples across `(len(ref)+1) x (len(hyp)+1)`.\n"
            "2. Edit-breakdown invariant: minimizing total edits `(dp[i-1][j-1] + cost, ...)` vs deletion `(dp[i-1][j][0]+1, S, D+1, I)` vs insertion `(dp[i][j-1][0]+1, S, D, I+1)` cleanly tracks exact S/D/I attribution alongside WER!\n"
            "3. Guard empty `ref` gracefully (`len(hyp) * 1.0` or `0.0` if `hyp` also empty).\n"
            "4. Complexity: O(|ref| * |hyp|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compute_wer_breakdown(\n"
            "    ref: List[str], hyp: List[str]\n"
            ") -> Tuple[int, int, int, float]:\n"
            '    """Compute ASR Word Error Rate and (substitutions, deletions, insertions) breakdown."""\n'
            "    m, n = len(ref), len(hyp)\n"
            "    dp = [[(0, 0, 0, 0) for _ in range(n + 1)] for _ in range(m + 1)]\n"
            "    for i in range(1, m + 1):\n"
            "        dp[i][0] = (i, 0, i, 0)\n"
            "    for j in range(1, n + 1):\n"
            "        dp[0][j] = (j, 0, 0, j)\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            cost = 0 if ref[i - 1] == hyp[j - 1] else 1\n"
            "            t, s, d, ins = dp[i - 1][j - 1]\n"
            "            cand_sub = (t + cost, s + cost, d, ins)\n"
            "            td, sd, dd, ind = dp[i - 1][j]\n"
            "            cand_del = (td + 1, sd, dd + 1, ind)\n"
            "            ti, si, di, ini = dp[i][j - 1]\n"
            "            cand_ins = (ti + 1, si, di, ini + 1)\n"
            "            dp[i][j] = min(cand_sub, cand_del, cand_ins, key=lambda x: x[0])\n"
            "    tot, s, d, ins = dp[m][n]\n"
            "    wer = round(tot / m, 4) if m > 0 else float(n)\n"
            "    return s, d, ins, wer\n"
        ),
    ),
    _mk_b6(
        "ml_top_k_and_min_p_sampler",
        "ml_numerical",
        "easy",
        "LLM Min-P + Temperature + Top-K Logit Truncation & Probability Renormalizer",
        "Given raw `logits: list[float]`, `temperature > 0`, `top_k: int` (`0` = disabled), and `min_p: float` (`0.0..1.0`, drops tokens whose probability `< min_p * p_max`), apply temperature scaling, compute softmax, mask tokens outside top-`k` and below `min_p * p_max` (always keeping the argmax token!), and renormalize returning probabilities rounded to 5 decimal places.",
        "min_p_top_k_probs",
        "O(V log V) sort & normalize and O(V) space",
        ["ml", "sampling", "min-p", "top-k"],
        [
            "p = min_p_top_k_probs([4.0, 2.0, 0.0, -5.0], temperature=1.0, top_k=2, min_p=0.0); assert p[2] == 0.0 and p[3] == 0.0 and abs(sum(p) - 1.0) < 1e-4",
            "p = min_p_top_k_probs([5.0, 1.0, 0.0], temperature=1.0, top_k=0, min_p=0.2); assert p == [1.0, 0.0, 0.0]",
            "assert min_p_top_k_probs([], 1.0, 5, 0.1) == []",
            "p = min_p_top_k_probs([1.0, 1.0], temperature=1.0, top_k=1, min_p=0.9); assert sum(x > 0 for x in p) == 1 and sum(p) == 1.0",
            "p = min_p_top_k_probs([100.0, 100.0], temperature=0.5, top_k=2, min_p=0.1); assert p == [0.5, 0.5]",
        ],
        (
            "1. Scale logits by `1.0 / max(1e-6, temperature)` and stabilize via max subtraction before `exp`.\n"
            "2. Adaptive Min-P invariant: after ranking tokens descending by probability, threshold `cutoff = min_p * p_max` scales dynamically with model confidence (pruning long tail when peaked while keeping rich alternatives when flat) while `top_k` hard-caps survivor count!\n"
            "3. Ensure at least the top-1 token always survives and renormalize to `1.0`.\n"
            "4. Complexity: O(V log V) time and O(V) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def min_p_top_k_probs(\n"
            "    logits: List[float],\n"
            "    temperature: float = 1.0,\n"
            "    top_k: int = 0,\n"
            "    min_p: float = 0.05,\n"
            ") -> List[float]:\n"
            '    """Apply temperature scaling, Top-K truncation, and Min-P filtering to LLM logits."""\n'
            "    if not logits:\n"
            "        return []\n"
            "    t = max(1e-6, temperature)\n"
            "    scaled = [x / t for x in logits]\n"
            "    mx = max(scaled)\n"
            "    exps = [math.exp(x - mx) for x in scaled]\n"
            "    tot = sum(exps)\n"
            "    probs = [e / tot for e in exps]\n"
            "    order = sorted(range(len(probs)), key=lambda i: (-probs[i], i))\n"
            "    if top_k > 0:\n"
            "        order = order[:top_k]\n"
            "    p_max = probs[order[0]]\n"
            "    thresh = min_p * p_max\n"
            "    kept = [i for idx, i in enumerate(order) if idx == 0 or probs[i] >= thresh]\n"
            "    kept_sum = sum(probs[i] for i in kept)\n"
            "    out = [0.0] * len(logits)\n"
            "    for i in kept:\n"
            "        out[i] = round(probs[i] / kept_sum, 5)\n"
            "    return out\n"
        ),
    ),
    _mk_b6(
        "ml_kahan_compensated_dot",
        "ml_numerical",
        "easy",
        "Neumaier-Kahan Compensated Summation for Ill-Conditioned Floating-Point Vectors",
        "Implement `neumaier_sum(vals: list[float]) -> float` canceling floating-point rounding drift across extreme dynamic ranges (e.g. `[1.0, 1e16, 1.0, -1e16]` returning `2.0` instead of `0.0`!).",
        "neumaier_sum",
        "O(N) single pass and O(1) space",
        ["ml", "numerical-stability", "kahan", "floating-point"],
        [
            "assert neumaier_sum([1.0, 1e16, 1.0, -1e16]) == 2.0",
            "assert neumaier_sum([1e16, 1.0, -1e16]) == 1.0",
            "assert neumaier_sum([]) == 0.0",
            "assert neumaier_sum([-0.5, 0.25, 0.25]) == 0.0",
            "assert abs(neumaier_sum([0.1] * 10) - 1.0) < 1e-15",
        ],
        (
            "1. Maintain running sum `s` and lost low-order bits compensation `c = 0.0`.\n"
            "2. Neumaier conditioning invariant: unlike classic Kahan which fails when `|x| > |s|`, Neumaier branches on `abs(s) >= abs(x)` (`c += (s - t) + x` vs `c += (x - t) + s`) so low-order precision of `[1.0, 1e16, 1.0, -1e16]` is preserved regardless of term order!\n"
            "3. Return `s + c` cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def neumaier_sum(vals: List[float]) -> float:\n"
            '    """Compute floating-point sum using Neumaier compensated summation."""\n'
            "    s = 0.0\n"
            "    c = 0.0\n"
            "    for x in vals:\n"
            "        t = s + x\n"
            "        if abs(s) >= abs(x):\n"
            "            c += (s - t) + x\n"
            "        else:\n"
            "            c += (x - t) + s\n"
            "        s = t\n"
            "    return s + c\n"
        ),
    ),
    _mk_b6(
        "ml_gaussian_nb_logpost",
        "ml_numerical",
        "easy",
        "Gaussian Naive Bayes Classifier Fit & Log-Posterior Predictor",
        "Fit per-class feature mean & smoothed variance (`var + var_smoothing`) from `X_train, y_train` and predict classes for `X_test` by maximizing `log P(c) - 0.5 * sum(log(2*pi*var) + (x-mu)^2/var)` (tie-breaking smallest class label).",
        "gaussian_nb_predict",
        "O(N*D + M*C*D) fit/predict time and O(C*D) space",
        ["ml", "naive-bayes", "classification", "generative"],
        [
            "Xtr = [[0.0, 0.0], [0.2, -0.1], [5.0, 5.0], [5.2, 4.9]]; ytr = [0, 0, 1, 1]\nassert gaussian_nb_predict(Xtr, ytr, [[0.1, 0.1], [4.8, 5.1]]) == [0, 1]",
            "assert gaussian_nb_predict([], [], [[1.0]]) == []",
            "assert gaussian_nb_predict([[1.0]], [7], [[99.0]]) == [7]",
            "Xtr = [[1.0], [1.0], [10.0], [10.0]]; ytr = [0, 0, 1, 1]; assert gaussian_nb_predict(Xtr, ytr, [[1.0], [10.0]]) == [0, 1]",
            "assert gaussian_nb_predict([[0.0], [1.0]], [0, 1], []) == []",
        ],
        (
            "1. Group training samples by label computing empirical log-priors `log(n_c / N)` and per-feature `(mean, var + smoothing)`.\n"
            "2. Log-space posterior invariant: summing Gaussian log-likelihood terms in log space prevents product underflow in high dimension `D` while variance smoothing avoids zero-variance blowup on constant features!\n"
            "3. Tie-break symmetrically by `(-log_post, cls)`.\n"
            "4. Complexity: O(N*D + M*C*D) time and O(C*D) space."
        ),
        (
            "from collections import defaultdict\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def gaussian_nb_predict(\n"
            "    x_train: List[List[float]],\n"
            "    y_train: List[int],\n"
            "    x_test: List[List[float]],\n"
            "    var_smoothing: float = 1e-6,\n"
            ") -> List[int]:\n"
            '    """Fit Gaussian Naive Bayes and predict labels via log-posterior maximization."""\n'
            "    if not x_train or not x_test:\n"
            "        return []\n"
            "    n, d = len(x_train), len(x_train[0])\n"
            "    by_cls: Dict[int, List[List[float]]] = defaultdict(list)\n"
            "    for row, lbl in zip(x_train, y_train):\n"
            "        by_cls[lbl].append(row)\n"
            "    stats: List[Tuple[int, float, List[float], List[float]]] = []\n"
            "    for lbl in sorted(by_cls.keys()):\n"
            "        rows = by_cls[lbl]\n"
            "        nc = len(rows)\n"
            "        mu = [sum(r[j] for r in rows) / nc for j in range(d)]\n"
            "        var = [sum((r[j] - mu[j]) ** 2 for r in rows) / nc + var_smoothing for j in range(d)]\n"
            "        stats.append((lbl, math.log(nc / n), mu, var))\n"
            "    preds: List[int] = []\n"
            "    for x in x_test:\n"
            "        best_lbl = stats[0][0]\n"
            "        best_lp = -math.inf\n"
            "        for lbl, prior, mu, var in stats:\n"
            "            ll = prior - 0.5 * sum(math.log(2.0 * math.pi * var[j]) + ((x[j] - mu[j]) ** 2) / var[j] for j in range(d))\n"
            "            if ll > best_lp:\n"
            "                best_lp = ll\n"
            "                best_lbl = lbl\n"
            "        preds.append(best_lbl)\n"
            "    return preds\n"
        ),
    ),
    _mk_b6(
        "ml_wasserstein_1d_emd",
        "ml_numerical",
        "easy",
        "1D Exact Wasserstein-1 (Earth Mover's) Distance Between Equal-Weight Samples",
        "Compute the exact 1D Wasserstein-1 distance `W_1(u, v) = (1/N) * sum(|sort(u)[i] - sort(v)[i]|)` when `len(u) == len(v)` (or general sorted-CDF integral over merged breakpoints when lengths differ!).",
        "wasserstein_1d",
        "O((N+M) log(N+M)) CDF integral",
        ["ml", "wasserstein", "optimal-transport", "distribution"],
        [
            "assert wasserstein_1d([0.0, 1.0], [1.0, 2.0]) == 1.0",
            "assert wasserstein_1d([0.0, 1.0], [0.0, 0.5, 1.0, 1.0]) == 0.125",
            "assert wasserstein_1d([5.0, 1.0], [1.0, 5.0]) == 0.0",
            "assert wasserstein_1d([], []) == 0.0",
            "assert wasserstein_1d([0.0], [3.5]) == 3.5",
        ],
        (
            "1. Sort both empirical sample lists `u` and `v`.\n"
            "2. Kantorovich-Rubinstein 1D CDF duality invariant: `W_1(P, Q) = integral |F_P(t) - F_Q(t)| dt`; integrating piecewise-constant empirical CDF differences across sorted merged coordinates works seamlessly for ANY equal OR unequal sample sizes `N != M`!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O((N+M) log(N+M)) time and O(N+M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def wasserstein_1d(u: List[float], v: List[float]) -> float:\n"
            '    """Compute exact 1D Wasserstein-1 Earth Mover distance via empirical CDF L1 integral."""\n'
            "    if not u or not v:\n"
            "        return 0.0\n"
            "    su = sorted(u)\n"
            "    sv = sorted(v)\n"
            "    pts = sorted(set(su + sv))\n"
            "    nu, nv = len(su), len(sv)\n"
            "    iu = iv = 0\n"
            "    emd = 0.0\n"
            "    for k in range(len(pts) - 1):\n"
            "        x = pts[k]\n"
            "        while iu < nu and su[iu] <= x:\n"
            "            iu += 1\n"
            "        while iv < nv and sv[iv] <= x:\n"
            "            iv += 1\n"
            "        emd += abs((iu / nu) - (iv / nv)) * (pts[k + 1] - x)\n"
            "    return round(emd, 6)\n"
        ),
    ),
    _mk_b6(
        "ml_dropout_inverted_mask",
        "ml_numerical",
        "easy",
        "Deterministic Inverted Dropout Forward & Backward Gradient Mask",
        "Given activations `x: list[float]`, upstream gradient `dy: list[float]`, deterministic keep mask `keep_mask: list[int]` (`0` or `1`), and keep probability `keep_p` (`0 < keep_p <= 1`), apply inverted dropout scaling `(x_i * m_i) / keep_p` and gradient pass-through `(dy_i * m_i) / keep_p` returning `(out, dx)`.",
        "inverted_dropout_step",
        "O(N) elementwise pass and O(N) space",
        ["ml", "dropout", "backprop", "regularization"],
        [
            "y, dx = inverted_dropout_step([2.0, 4.0, 6.0], [1.0, 1.0, 1.0], [1, 0, 1], 0.5); assert y == [4.0, 0.0, 12.0] and dx == [2.0, 0.0, 2.0]",
            "y, dx = inverted_dropout_step([3.0], [2.0], [1], 1.0); assert y == [3.0] and dx == [2.0]",
            "assert inverted_dropout_step([], [], [], 0.5) == ([], [])",
            "ok = False\ntry:\n    inverted_dropout_step([1.0], [1.0], [1], 0.0)\nexcept ValueError:\n    ok = True\nassert ok",
            "y, dx = inverted_dropout_step([5.0, 5.0], [3.0, 4.0], [0, 0], 0.8); assert y == [0.0, 0.0] and dx == [0.0, 0.0]",
        ],
        (
            "1. Validate `0.0 < keep_p <= 1.0`.\n"
            "2. Unbiased expectation invariant: dividing surviving activations by `keep_p` during training keeps `E[y] == x` so inference requires zero multiplicative scaling, and backprop applies the exact same `m_i / keep_p` factor to `dy`!\n"
            "3. Handle empty tensors cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def inverted_dropout_step(\n"
            "    x: List[float], dy: List[float], mask: List[int], keep_p: float\n"
            ") -> Tuple[List[float], List[float]]:\n"
            '    """Apply inverted dropout forward scaling and identical mask-scaled backward gradient."""\n'
            "    if keep_p <= 0.0 or keep_p > 1.0:\n"
            "        raise ValueError('keep_p must be in (0, 1]')\n"
            "    inv = 1.0 / keep_p\n"
            "    y = [round(xi * inv if mi else 0.0, 6) for xi, mi in zip(x, mask)]\n"
            "    dx = [round(gi * inv if mi else 0.0, 6) for gi, mi in zip(dy, mask)]\n"
            "    return y, dx\n"
        ),
    ),
    _mk_b6(
        "ml_bce_with_logits_stable",
        "ml_numerical",
        "easy",
        "Numerically Stable Binary Cross-Entropy with Logits & Analytic Gradient",
        "Compute mean BCE-with-logits loss `mean(max(z, 0) - z*t + log1p(exp(-abs(z))))` and analytical gradient `(sigmoid(z) - t) / N` across `logits` and targets `t` in `{0.0, 1.0}` without overflow for extreme logits like `+/-500.0`.",
        "bce_with_logits_loss_grad",
        "O(N) overflow-safe pass and O(N) space",
        ["ml", "bce-loss", "logits", "numerical-stability"],
        [
            "loss, grad = bce_with_logits_loss_grad([0.0, 0.0], [1.0, 0.0]); assert abs(loss - 0.693147) < 1e-5 and grad == [-0.25, 0.25]",
            "loss, grad = bce_with_logits_loss_grad([500.0, -500.0], [1.0, 0.0]); assert loss == 0.0 and grad == [0.0, 0.0]",
            "loss, grad = bce_with_logits_loss_grad([-500.0], [1.0]); assert loss == 500.0 and grad == [-1.0]",
            "assert bce_with_logits_loss_grad([], []) == (0.0, [])",
            "loss, grad = bce_with_logits_loss_grad([500.0], [0.0]); assert loss == 500.0 and grad == [1.0]",
        ],
        (
            "1. Rewrite `log(1 + exp(z))` using `max(z, 0) + log1p(exp(-abs(z)))` so `exp` always receives a non-positive argument `<= 0`!\n"
            "2. Sigmoid overflow invariant: evaluate `sigmoid(z)` piecewise (`1/(1+exp(-z))` for `z >= 0` else `exp(z)/(1+exp(z))`), returning exact analytical gradient `(sigmoid(z) - t) / N` without NaNs!\n"
            "3. Guard empty slices cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def bce_with_logits_loss_grad(\n"
            "    logits: List[float], targets: List[float]\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Compute overflow-free BCE-with-logits mean loss and analytical gradient."""\n'
            "    n = len(logits)\n"
            "    if n == 0:\n"
            "        return 0.0, []\n"
            "    tot = 0.0\n"
            "    grad: List[float] = []\n"
            "    for z, t in zip(logits, targets):\n"
            "        tot += max(z, 0.0) - z * t + math.log1p(math.exp(-abs(z)))\n"
            "        sig = 1.0 / (1.0 + math.exp(-z)) if z >= 0 else math.exp(z) / (1.0 + math.exp(z))\n"
            "        grad.append(round((sig - t) / n, 6))\n"
            "    return round(tot / n, 6), grad\n"
        ),
    ),

    # ==================== ADVANCED ALGORITHMS, FLOW, GEOMETRY, DP, NT (34) ====================
    _mk_b6(
        "adv_dinic_maxflow_mincut_edges",
        "graphs",
        "hard",
        "Dinic Maximum Flow & Saturated Min-Cut Edge Cutset Extractor",
        "Given `n` vertices, directed edges `[(u, v, cap)]`, `src`, and `sink`, run Dinic's level-graph BFS + DFS blocking flow (`cur` arc pointer optimization) and extract `(max_flow, sorted_cut_edges)` where `cut_edges` are original edges `(u, v)` going from `S`-reachable to unreachable vertices in the final residual graph.",
        "dinic_flow_and_cut",
        "O(E * V^2) worst / O(E * sqrt(V)) unit and O(V + E) space",
        ["graphs", "dinic", "max-flow", "min-cut"],
        [
            "f, cut = dinic_flow_and_cut(4, [(0, 1, 3), (0, 2, 2), (1, 2, 1), (1, 3, 2), (2, 3, 3)], 0, 3); assert f == 5 and sum(c for u, v, c in [(0,1,3),(0,2,2),(1,2,1),(1,3,2),(2,3,3)] if (u, v) in cut) == 5",
            "assert dinic_flow_and_cut(2, [(0, 1, 7)], 0, 1) == (7, [(0, 1)])",
            "assert dinic_flow_and_cut(3, [(0, 1, 5)], 0, 2) == (0, [])",
            "assert dinic_flow_and_cut(2, [(0, 1, 4), (0, 1, 6)], 0, 1) == (10, [(0, 1)])",
            "assert dinic_flow_and_cut(2, [], 0, 1) == (0, [])",
        ],
        (
            "1. Construct residual graph with forward + backward edges (`[to, rev_idx, cap]`).\n"
            "2. Dinic blocking-flow invariant: rebuild shortest-hop level DAG via BFS each phase and advance `ptr[u]` pointers during DFS so dead-end edges are never re-explored within the same phase!\n"
            "3. Max-flow min-cut duality: after the final BFS fails to reach `sink`, reachable vertices form `S`, and original edges crossing `(u in S, v not in S)` form an exact minimum cut!\n"
            "4. Complexity: O(V^2 * E) worst-case time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Tuple\n\n\n"
            "def dinic_flow_and_cut(\n"
            "    n: int, edges: List[Tuple[int, int, int]], src: int, sink: int\n"
            ") -> Tuple[int, List[Tuple[int, int]]]:\n"
            '    """Compute maximum s-t flow via Dinic and return saturated min-cut edges."""\n'
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, c in edges:\n"
            "        adj[u].append([v, len(adj[v]), c])\n"
            "        adj[v].append([u, len(adj[u]) - 1, 0])\n"
            "    level = [-1] * n\n"
            "    def bfs() -> bool:\n"
            "        for i in range(n):\n"
            "            level[i] = -1\n"
            "        level[src] = 0\n"
            "        q = deque([src])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v, _, cap in adj[u]:\n"
            "                if cap > 0 and level[v] < 0:\n"
            "                    level[v] = level[u] + 1\n"
            "                    q.append(v)\n"
            "        return level[sink] >= 0\n"
            "    def dfs(u: int, pushed: int, ptr: List[int]) -> int:\n"
            "        if pushed == 0 or u == sink:\n"
            "            return pushed\n"
            "        while ptr[u] < len(adj[u]):\n"
            "            edge = adj[u][ptr[u]]\n"
            "            v, rev, cap = edge\n"
            "            if level[v] == level[u] + 1 and cap > 0:\n"
            "                tr = dfs(v, min(pushed, cap), ptr)\n"
            "                if tr > 0:\n"
            "                    edge[2] -= tr\n"
            "                    adj[v][rev][2] += tr\n"
            "                    return tr\n"
            "            ptr[u] += 1\n"
            "        return 0\n"
            "    flow = 0\n"
            "    while bfs():\n"
            "        ptr = [0] * n\n"
            "        while True:\n"
            "            pushed = dfs(src, 10**18, ptr)\n"
            "            if pushed == 0:\n"
            "                break\n"
            "            flow += pushed\n"
            "    bfs()\n"
            "    cut = sorted({(u, v) for u, v, c in edges if c > 0 and level[u] >= 0 and level[v] < 0})\n"
            "    return flow, cut\n"
        ),
    ),
    _mk_b6(
        "adv_hungarian_min_bipartite",
        "graphs",
        "hard",
        "Jonker-Volgenant / Hungarian O(N^3) Minimum-Cost Perfect Bipartite Assignment",
        "Given an `N x N` cost matrix `cost: list[list[int]]`, compute the exact minimum total assignment cost and matched column `assignment[row]` in `O(N^3)` using Hungarian potentials `(u, v)` and `way` augmenting array.",
        "hungarian_min_assignment",
        "O(N^3) time and O(N) auxiliary space",
        ["graphs", "hungarian", "bipartite-matching", "assignment"],
        [
            "c, assn = hungarian_min_assignment([[4, 1, 3], [2, 0, 5], [3, 2, 2]]); assert c == 5 and len(set(assn)) == 3",
            "c, assn = hungarian_min_assignment([[10, 5], [2, 8]]); assert c == 7 and assn == [1, 0]",
            "assert hungarian_min_assignment([]) == (0, [])",
            "assert hungarian_min_assignment([[42]]) == (42, [0])",
            "c, assn = hungarian_min_assignment([[1, 2, 3], [2, 4, 6], [3, 6, 9]]); assert c == 10",
        ],
        (
            "1. Pad to 1-indexed potentials `u[0..N]`, `v[0..N]`, and column matches `p[0..N]`.\n"
            "2. Dual feasibility invariant: maintaining `u[i] + v[j] <= cost[i-1][j-1]` across augmenting Dijkstra-style slack updates reduces `min` slacks monotonically until an unmatched column `j0` is reached, yielding exact optimal primal-dual matching in `O(N^3)`!\n"
            "3. Reconstruct 0-indexed `row -> col` mapping from `p`.\n"
            "4. Complexity: O(N^3) time and O(N) extra space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hungarian_min_assignment(cost: List[List[int]]) -> Tuple[int, List[int]]:\n"
            '    """Solve N x N minimum-cost bipartite matching in O(N^3) via Hungarian potentials."""\n'
            "    n = len(cost)\n"
            "    if n == 0:\n"
            "        return 0, []\n"
            "    inf = 10**18\n"
            "    u = [0] * (n + 1)\n"
            "    v = [0] * (n + 1)\n"
            "    p = [0] * (n + 1)\n"
            "    way = [0] * (n + 1)\n"
            "    for i in range(1, n + 1):\n"
            "        p[0] = i\n"
            "        j0 = 0\n"
            "        minv = [inf] * (n + 1)\n"
            "        used = [False] * (n + 1)\n"
            "        while True:\n"
            "            used[j0] = True\n"
            "            i0 = p[j0]\n"
            "            delta = inf\n"
            "            j1 = 0\n"
            "            for j in range(1, n + 1):\n"
            "                if not used[j]:\n"
            "                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]\n"
            "                    if cur < minv[j]:\n"
            "                        minv[j] = cur\n"
            "                        way[j] = j0\n"
            "                    if minv[j] < delta:\n"
            "                        delta = minv[j]\n"
            "                        j1 = j\n"
            "            for j in range(n + 1):\n"
            "                if used[j]:\n"
            "                    u[p[j]] += delta\n"
            "                    v[j] -= delta\n"
            "                else:\n"
            "                    minv[j] -= delta\n"
            "            j0 = j1\n"
            "            if p[j0] == 0:\n"
            "                break\n"
            "        while True:\n"
            "            j1 = way[j0]\n"
            "            p[j0] = p[j1]\n"
            "            j0 = j1\n"
            "            if j0 == 0:\n"
            "                break\n"
            "    ans = [0] * n\n"
            "    for j in range(1, n + 1):\n"
            "        if p[j] > 0:\n"
            "            ans[p[j] - 1] = j - 1\n"
            "    return -v[0], ans\n"
        ),
    ),
    _mk_b6(
        "adv_tarjan_scc_toposort_dag",
        "graphs",
        "medium",
        "Tarjan Strongly Connected Components (SCC) & Reverse-Topological Condensation",
        "Given directed graph `(n, edges)` (`0 <= u, v < n`), run iterative/recursive Tarjan SCC returning `(scc_list_topo_order, condensation_edges)` where `scc_list` lists components in valid topological source-to-sink order and `condensation_edges` are sorted deduplicated DAG edges `(comp_u, comp_v)`.",
        "tarjan_scc_condensation",
        "O(V + E) linear time and O(V + E) space",
        ["graphs", "tarjan", "scc", "condensation"],
        [
            "sccs, dag = tarjan_scc_condensation(4, [(0, 1), (1, 0), (1, 2), (2, 3), (3, 2)]); assert len(sccs) == 2 and dag == [(0, 1)] and set(sccs[0]) == {0, 1} and set(sccs[1]) == {2, 3}",
            "sccs, dag = tarjan_scc_condensation(3, [(0, 1), (1, 2)]); assert [set(c) for c in sccs] == [{0}, {1}, {2}] and dag == [(0, 1), (1, 2)]",
            "assert tarjan_scc_condensation(0, []) == ([], [])",
            "sccs, dag = tarjan_scc_condensation(2, []); assert len(sccs) == 2 and dag == []",
            "sccs, dag = tarjan_scc_condensation(3, [(0, 1), (1, 2), (2, 0)]); assert len(sccs) == 1 and dag == []",
        ],
        (
            "1. Run Tarjan DFS tracking `disc[u]`, `low[u]`, active `on_stack`, and `stack`.\n"
            "2. Reverse-topological emission invariant: Tarjan pops sinks FIRST, so reversing the popped SCC list places source SCCs before sink SCCs (`comp_u < comp_v` for every condensation edge `u -> v`)!\n"
            "3. Deduplicate and sort cross-component edges.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def tarjan_scc_condensation(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[List[List[int]], List[Tuple[int, int]]]:\n"
            '    """Compute Tarjan SCCs in topological source-to-sink order plus condensation DAG edges."""\n'
            "    if n == 0:\n"
            "        return [], []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "    disc = [-1] * n\n"
            "    low = [0] * n\n"
            "    on_stk = [False] * n\n"
            "    stk: List[int] = []\n"
            "    timer = 0\n"
            "    sccs_rev: List[List[int]] = []\n"
            "    def dfs(u: int) -> None:\n"
            "        nonlocal timer\n"
            "        disc[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        stk.append(u)\n"
            "        on_stk[u] = True\n"
            "        for v in adj[u]:\n"
            "            if disc[v] == -1:\n"
            "                dfs(v)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "            elif on_stk[v] and disc[v] < low[u]:\n"
            "                low[u] = disc[v]\n"
            "        if low[u] == disc[u]:\n"
            "            comp: List[int] = []\n"
            "            while True:\n"
            "                w = stk.pop()\n"
            "                on_stk[w] = False\n"
            "                comp.append(w)\n"
            "                if w == u:\n"
            "                    break\n"
            "            sccs_rev.append(sorted(comp))\n"
            "    for i in range(n):\n"
            "        if disc[i] == -1:\n"
            "            dfs(i)\n"
            "    sccs = list(reversed(sccs_rev))\n"
            "    cid = [0] * n\n"
            "    for idx, comp in enumerate(sccs):\n"
            "        for node in comp:\n"
            "            cid[node] = idx\n"
            "    dag: Set[Tuple[int, int]] = {(cid[u], cid[v]) for u, v in edges if cid[u] != cid[v]}\n"
            "    return sccs, sorted(dag)\n"
        ),
    ),
    _mk_b6(
        "adv_tarjan_biconnected_cuts",
        "graphs",
        "medium",
        "Tarjan Articulation Points & Bridge Edges in Undirected Graphs",
        "Given undirected multigraph `(n, edges)`, return `(sorted_articulation_points, sorted_bridge_edges)` where every bridge edge is normalized as `(min(u,v), max(u,v))` (multi-edges between the same pair mean neither is a bridge!).",
        "find_cuts_and_bridges",
        "O(V + E) DFS time and O(V + E) space",
        ["graphs", "tarjan", "bridges", "articulation-points"],
        [
            "aps, brs = find_cuts_and_bridges(5, [(0, 1), (1, 2), (2, 0), (1, 3), (3, 4)]); assert aps == [1, 3] and brs == [(1, 3), (3, 4)]",
            "aps, brs = find_cuts_and_bridges(2, [(0, 1), (0, 1)]); assert aps == [] and brs == []",
            "assert find_cuts_and_bridges(0, []) == ([], [])",
            "aps, brs = find_cuts_and_bridges(3, [(0, 1), (1, 2)]); assert aps == [1] and brs == [(0, 1), (1, 2)]",
            "aps, brs = find_cuts_and_bridges(4, [(0, 1), (1, 2), (2, 3), (3, 0)]); assert aps == [] and brs == []",
        ],
        (
            "1. Index edges with unique IDs `(neighbor, edge_id)` rather than tracking parent vertex ID so parallel multi-edges are handled accurately!\n"
            "2. DFS lowlink invariant: edge `(u, v)` is a bridge iff `low[v] > disc[u]`, and vertex `u` is an articulation point iff `(u is root and children > 1)` OR `(u is not root and some child v has low[v] >= disc[u])`!\n"
            "3. Sort articulation vertices and normalized `(min, max)` bridges.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def find_cuts_and_bridges(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[List[int], List[Tuple[int, int]]]:\n"
            '    """Find articulation points and bridge edges handling multi-edges via edge IDs."""\n'
            "    if n == 0:\n"
            "        return [], []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        if u == v:\n"
            "            continue\n"
            "        adj[u].append((v, eid))\n"
            "        adj[v].append((u, eid))\n"
            "    disc = [-1] * n\n"
            "    low = [0] * n\n"
            "    aps: Set[int] = set()\n"
            "    bridges: List[Tuple[int, int]] = []\n"
            "    timer = 0\n"
            "    def dfs(u: int, peid: int) -> None:\n"
            "        nonlocal timer\n"
            "        disc[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        children = 0\n"
            "        for v, eid in adj[u]:\n"
            "            if eid == peid:\n"
            "                continue\n"
            "            if disc[v] == -1:\n"
            "                children += 1\n"
            "                dfs(v, eid)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "                if peid != -1 and low[v] >= disc[u]:\n"
            "                    aps.add(u)\n"
            "                if low[v] > disc[u]:\n"
            "                    bridges.append((min(u, v), max(u, v)))\n"
            "            elif disc[v] < low[u]:\n"
            "                low[u] = disc[v]\n"
            "        if peid == -1 and children > 1:\n"
            "            aps.add(u)\n"
            "    for i in range(n):\n"
            "        if disc[i] == -1:\n"
            "            dfs(i, -1)\n"
            "    return sorted(aps), sorted(bridges)\n"
        ),
    ),
    _mk_b6(
        "adv_heavy_light_path_query",
        "trees",
        "hard",
        "Heavy-Light Decomposition (HLD) Path-Sum & Point-Update Query Engine",
        "Implement `HLDTree(n, edges, values)` supporting `update(node, new_val)` and `path_sum(u, v) -> int` in `O(log^2 N)` per query via two-pass heavy-child sizing + Fenwick tree over Euler HLD order.",
        "HLDTree",
        "O(N log N) build and O(log^2 N) per query",
        ["trees", "hld", "fenwick", "path-queries"],
        [
            "t = HLDTree(5, [(0, 1), (0, 2), (1, 3), (1, 4)], [10, 20, 30, 40, 50]); assert t.path_sum(3, 2) == 100 and t.path_sum(3, 4) == 110",
            "t = HLDTree(5, [(0, 1), (0, 2), (1, 3), (1, 4)], [10, 20, 30, 40, 50]); t.update(1, 5); assert t.path_sum(3, 2) == 85",
            "t = HLDTree(1, [], [9]); assert t.path_sum(0, 0) == 9",
            "t = HLDTree(3, [(0, 1), (1, 2)], [1, 2, 3]); t.update(2, 10); assert t.path_sum(0, 2) == 13",
            "t = HLDTree(2, [(0, 1)], [7, 8]); assert t.path_sum(1, 1) == 8",
        ],
        (
            "1. Pass 1 computes `parent`, `depth`, `subtree_size`, and `heavy[u]` (largest child).\n"
            "2. Chain-continuity invariant: Pass 2 assigns contiguous `pos[u]` descending `heavy[u]` FIRST with shared `head[u]`, so any `u -> v` path decomposes into `O(log N)` contiguous Fenwick intervals jumped in bottom-up chain order!\n"
            "3. Point-update sets `delta = new_val - vals[u]` directly in Fenwick.\n"
            "4. Complexity: O(N) build and O(log^2 N) per path query."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class HLDTree:\n"
            '    """Heavy-Light Decomposition with Fenwick tree for O(log^2 N) path sums and updates."""\n\n'
            "    def __init__(self, n: int, edges: List[Tuple[int, int]], values: List[int]) -> None:\n"
            "        self.n = n\n"
            "        self.vals = list(values)\n"
            "        adj: List[List[int]] = [[] for _ in range(n)]\n"
            "        for u, v in edges:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n"
            "        self.parent = [-1] * n\n"
            "        self.depth = [0] * n\n"
            "        self.heavy = [-1] * n\n"
            "        self.head = [0] * n\n"
            "        self.pos = [0] * n\n"
            "        size = [1] * n\n"
            "        def dfs1(u: int, p: int) -> int:\n"
            "            best = 0\n"
            "            for v in adj[u]:\n"
            "                if v != p:\n"
            "                    self.parent[v] = u\n"
            "                    self.depth[v] = self.depth[u] + 1\n"
            "                    s = dfs1(v, u)\n"
            "                    size[u] += s\n"
            "                    if s > best:\n"
            "                        best = s\n"
            "                        self.heavy[u] = v\n"
            "            return size[u]\n"
            "        cur = 0\n"
            "        def dfs2(u: int, h: int) -> None:\n"
            "            nonlocal cur\n"
            "            self.head[u] = h\n"
            "            self.pos[u] = cur\n"
            "            cur += 1\n"
            "            if self.heavy[u] != -1:\n"
            "                dfs2(self.heavy[u], h)\n"
            "            for v in adj[u]:\n"
            "                if v != self.parent[u] and v != self.heavy[u]:\n"
            "                    dfs2(v, v)\n"
            "        dfs1(0, -1)\n"
            "        dfs2(0, 0)\n"
            "        self.bit = [0] * (n + 1)\n"
            "        for i, v in enumerate(values):\n"
            "            self._bit_add(self.pos[i] + 1, v)\n\n"
            "    def _bit_add(self, i: int, d: int) -> None:\n"
            "        while i <= self.n:\n"
            "            self.bit[i] += d\n"
            "            i += i & -i\n\n"
            "    def _bit_sum(self, i: int) -> int:\n"
            "        s = 0\n"
            "        while i > 0:\n"
            "            s += self.bit[i]\n"
            "            i -= i & -i\n"
            "        return s\n\n"
            "    def update(self, node: int, new_val: int) -> None:\n"
            "        d = new_val - self.vals[node]\n"
            "        self.vals[node] = new_val\n"
            "        self._bit_add(self.pos[node] + 1, d)\n\n"
            "    def path_sum(self, u: int, v: int) -> int:\n"
            "        ans = 0\n"
            "        while self.head[u] != self.head[v]:\n"
            "            if self.depth[self.head[u]] < self.depth[self.head[v]]:\n"
            "                u, v = v, u\n"
            "            l, r = self.pos[self.head[u]], self.pos[u]\n"
            "            ans += self._bit_sum(r + 1) - self._bit_sum(l)\n"
            "            u = self.parent[self.head[u]]\n"
            "        if self.depth[u] > self.depth[v]:\n"
            "            u, v = v, u\n"
            "        ans += self._bit_sum(self.pos[v] + 1) - self._bit_sum(self.pos[u])\n"
            "        return ans\n"
        ),
    ),
    _mk_b6(
        "adv_segtree_lazy_add_max",
        "data_structures",
        "medium",
        "Iterative-Style / Recursive Lazy Segment Tree (Range Add & Range Max Query)",
        "Implement `LazyMaxSegTree(arr: list[int])` supporting `range_add(l, r, delta)` (inclusive `[l, r]`) and `range_max(l, r) -> int` in `O(log N)` per operation.",
        "LazyMaxSegTree",
        "O(N) build and O(log N) range add/max",
        ["data-structures", "segment-tree", "lazy-propagation"],
        [
            "st = LazyMaxSegTree([1, 3, 5, 7, 9]); assert st.range_max(1, 3) == 7; st.range_add(0, 2, 10); assert st.range_max(0, 4) == 15 and st.range_max(3, 4) == 9",
            "st = LazyMaxSegTree([-5, -2, -9]); st.range_add(0, 2, 3); assert st.range_max(0, 2) == 1",
            "st = LazyMaxSegTree([42]); st.range_add(0, 0, -2); assert st.range_max(0, 0) == 40",
            "st = LazyMaxSegTree([0, 0, 0, 0]); st.range_add(1, 2, 5); st.range_add(2, 3, 4); assert st.range_max(0, 3) == 9",
            "st = LazyMaxSegTree([10, 20]); assert st.range_max(1, 1) == 20",
        ],
        (
            "1. Build `4 * N` tree and lazy arrays.\n"
            "2. Lazy pushdown invariant: before descending from node `idx` into children `2*idx` and `2*idx+1`, push accumulated `lazy[idx]` down into BOTH `tree[child]` and `lazy[child]` and clear `lazy[idx] = 0`, keeping queries/updates strictly `O(log N)` without touching covered subtrees!\n"
            "3. Handle negative values with `-10**18` identity.\n"
            "4. Complexity: O(N) build and O(log N) per operation."
        ),
        (
            "from typing import List\n\n\n"
            "class LazyMaxSegTree:\n"
            '    """Segment tree with lazy propagation for O(log N) range-add and range-max queries."""\n\n'
            "    def __init__(self, arr: List[int]) -> None:\n"
            "        self.n = len(arr)\n"
            "        self.tree = [-10**18] * (4 * max(1, self.n))\n"
            "        self.lazy = [0] * (4 * max(1, self.n))\n"
            "        if self.n > 0:\n"
            "            self._build(arr, 1, 0, self.n - 1)\n\n"
            "    def _build(self, arr: List[int], idx: int, l: int, r: int) -> None:\n"
            "        if l == r:\n"
            "            self.tree[idx] = arr[l]\n"
            "            return\n"
            "        mid = (l + r) >> 1\n"
            "        self._build(arr, idx * 2, l, mid)\n"
            "        self._build(arr, idx * 2 + 1, mid + 1, r)\n"
            "        self.tree[idx] = max(self.tree[idx * 2], self.tree[idx * 2 + 1])\n\n"
            "    def _push(self, idx: int) -> None:\n"
            "        if self.lazy[idx] != 0:\n"
            "            d = self.lazy[idx]\n"
            "            for c in (idx * 2, idx * 2 + 1):\n"
            "                self.tree[c] += d\n"
            "                self.lazy[c] += d\n"
            "            self.lazy[idx] = 0\n\n"
            "    def range_add(self, ql: int, qr: int, delta: int) -> None:\n"
            "        def upd(idx: int, l: int, r: int) -> None:\n"
            "            if ql <= l and r <= qr:\n"
            "                self.tree[idx] += delta\n"
            "                self.lazy[idx] += delta\n"
            "                return\n"
            "            self._push(idx)\n"
            "            mid = (l + r) >> 1\n"
            "            if ql <= mid:\n"
            "                upd(idx * 2, l, mid)\n"
            "            if qr > mid:\n"
            "                upd(idx * 2 + 1, mid + 1, r)\n"
            "            self.tree[idx] = max(self.tree[idx * 2], self.tree[idx * 2 + 1])\n"
            "        upd(1, 0, self.n - 1)\n\n"
            "    def range_max(self, ql: int, qr: int) -> int:\n"
            "        def qry(idx: int, l: int, r: int) -> int:\n"
            "            if ql <= l and r <= qr:\n"
            "                return self.tree[idx]\n"
            "            self._push(idx)\n"
            "            mid = (l + r) >> 1\n"
            "            res = -10**18\n"
            "            if ql <= mid:\n"
            "                res = max(res, qry(idx * 2, l, mid))\n"
            "            if qr > mid:\n"
            "                res = max(res, qry(idx * 2 + 1, mid + 1, r))\n"
            "            return res\n"
            "        return qry(1, 0, self.n - 1)\n"
        ),
    ),
    _mk_b6(
        "adv_fenwick_order_statistic",
        "data_structures",
        "medium",
        "Binary Indexed Tree (Fenwick) Binary-Lifting `k`-th Order Statistic (`O(log N)`)",
        "Implement `FenwickOrderSet(max_val: int)` supporting `add(x, delta)`, `count_le(x) -> int`, and `kth_smallest(k: int) -> int | None` (1-indexed `k` across multiset counts) via `O(log max_val)` single-pass binary lifting without outer `O(log^2 N)` binary search!",
        "FenwickOrderSet",
        "O(log M) add and binary-lifted kth",
        ["data-structures", "fenwick-tree", "binary-lifting", "order-statistics"],
        [
            "f = FenwickOrderSet(16); [f.add(x, 1) for x in [5, 2, 5, 9, 1]]; assert [f.kth_smallest(k) for k in range(1, 6)] == [1, 2, 5, 5, 9]",
            "f = FenwickOrderSet(16); f.add(4, 1); f.add(4, -1); assert f.kth_smallest(1) is None",
            "f = FenwickOrderSet(10); f.add(0, 2); f.add(10, 1); assert f.kth_smallest(2) == 0 and f.kth_smallest(3) == 10",
            "f = FenwickOrderSet(8); f.add(3, 1); assert f.count_le(3) == 1 and f.count_le(2) == 0",
            "f = FenwickOrderSet(8); assert f.kth_smallest(0) is None",
        ],
        (
            "1. Map `0 <= x <= max_val` to 1-indexed BIT slots `x + 1` up to size `max_val + 1`.\n"
            "2. BIT binary-lifting invariant: step descending powers of two `bit = 1 << max_log` down to `1`; test `idx + bit <= size` AND `acc + tree[idx + bit] < k`! Because `tree[idx + bit]` already holds the prefix sum over `(idx, idx + bit]`, advancing only when strictly `< k` lands one slot before the `k`-th item in a single `O(log M)` pass!\n"
            "3. Guard `k <= 0` or `k > total` returning `None`.\n"
            "4. Complexity: O(log max_val) per operation and O(max_val) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "class FenwickOrderSet:\n"
            '    """Multiset supporting O(log M) binary-lifted kth_smallest on Fenwick tree."""\n\n'
            "    def __init__(self, max_val: int) -> None:\n"
            "        self.size = max_val + 1\n"
            "        self.tree = [0] * (self.size + 1)\n"
            "        self.total = 0\n\n"
            "    def add(self, x: int, delta: int = 1) -> None:\n"
            "        self.total += delta\n"
            "        i = x + 1\n"
            "        while i <= self.size:\n"
            "            self.tree[i] += delta\n"
            "            i += i & -i\n\n"
            "    def count_le(self, x: int) -> int:\n"
            "        s = 0\n"
            "        i = min(self.size, x + 1)\n"
            "        while i > 0:\n"
            "            s += self.tree[i]\n"
            "            i -= i & -i\n"
            "        return s\n\n"
            "    def kth_smallest(self, k: int) -> Optional[int]:\n"
            "        if k <= 0 or k > self.total:\n"
            "            return None\n"
            "        idx = 0\n"
            "        acc = 0\n"
            "        step = 1 << (self.size.bit_length())\n"
            "        while step > 0:\n"
            "            nxt = idx + step\n"
            "            if nxt <= self.size and acc + self.tree[nxt] < k:\n"
            "                idx = nxt\n"
            "                acc += self.tree[nxt]\n"
            "            step >>= 1\n"
            "        return idx\n"
        ),
    ),
    _mk_b6(
        "adv_geom_convex_polygon_area_clip",
        "geometry",
        "hard",
        "Sutherland-Hodgman Convex Half-Plane Polygon Clipping & Shoelace Area",
        "Clip subject polygon `poly` (CCW `[(x, y)]`) against the left half-planes (`p -> q`) of a convex clip polygon `clip_poly`, returning the resulting clipped vertex list and exact area rounded to 4 decimal places (`(vertices, area)`).",
        "clip_convex_polygons",
        "O(|P| * |C|) Sutherland-Hodgman clipping",
        ["geometry", "polygon-clipping", "sutherland-hodgman", "half-plane"],
        [
            "sq1 = [(0.0, 0.0), (4.0, 0.0), (4.0, 4.0), (0.0, 4.0)]\nsq2 = [(2.0, 2.0), (6.0, 2.0), (6.0, 6.0), (2.0, 6.0)]\nverts, area = clip_convex_polygons(sq1, sq2); assert area == 4.0",
            "sq1 = [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)]\nsq2 = [(5.0, 5.0), (6.0, 5.0), (6.0, 6.0), (5.0, 6.0)]\nassert clip_convex_polygons(sq1, sq2) == ([], 0.0)",
            "tri = [(0.0, 0.0), (3.0, 0.0), (0.0, 3.0)]\nbox = [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)]\nverts, area = clip_convex_polygons(tri, box); assert area == 3.5",
            "assert clip_convex_polygons([], [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]) == ([], 0.0)",
            "box = [(0.0, 0.0), (3.0, 0.0), (3.0, 3.0), (0.0, 3.0)]\nassert clip_convex_polygons(box, box)[1] == 9.0",
        ],
        (
            "1. Clip `poly` iteratively against every directed CCW edge `a -> b` of `clip_poly`.\n"
            "2. Half-plane inside test invariant: point `p` is inside/on CCW boundary edge `a -> b` iff 2D cross product `(b - a) x (p - a) >= -1e-12`; emitting exact line-segment intersection `s + t*(e - s)` whenever consecutive polygon vertices cross the boundary preserves convexity without self-intersections!\n"
            "3. Measure final area with Shoelace formula.\n"
            "4. Complexity: O(|poly| * |clip_poly|) time and O(|poly| + |clip_poly|) space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "Pt = Tuple[float, float]\n\n\n"
            "def clip_convex_polygons(poly: List[Pt], clip_poly: List[Pt]) -> Tuple[List[Pt], float]:\n"
            '    """Clip polygon against convex CCW clip_poly via Sutherland-Hodgman returning (verts, area)."""\n'
            "    if not poly or len(clip_poly) < 3:\n"
            "        return [], 0.0\n"
            "    def inside(p: Pt, a: Pt, b: Pt) -> bool:\n"
            "        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12\n"
            "    def intersect(s: Pt, e: Pt, a: Pt, b: Pt) -> Pt:\n"
            "        dc = (a[0] - b[0], a[1] - b[1])\n"
            "        dp = (s[0] - e[0], s[1] - e[1])\n"
            "        n1 = a[0] * b[1] - a[1] * b[0]\n"
            "        n2 = s[0] * e[1] - s[1] * e[0]\n"
            "        den = dc[0] * dp[1] - dc[1] * dp[0]\n"
            "        if abs(den) < 1e-15:\n"
            "            return s\n"
            "        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)\n"
            "    out = list(poly)\n"
            "    m = len(clip_poly)\n"
            "    for i in range(m):\n"
            "        a, b = clip_poly[i], clip_poly[(i + 1) % m]\n"
            "        inp = out\n"
            "        out = []\n"
            "        if not inp:\n"
            "            break\n"
            "        s = inp[-1]\n"
            "        for e in inp:\n"
            "            if inside(e, a, b):\n"
            "                if not inside(s, a, b):\n"
            "                    out.append(intersect(s, e, a, b))\n"
            "                out.append(e)\n"
            "            elif inside(s, a, b):\n"
            "                out.append(intersect(s, e, a, b))\n"
            "            s = e\n"
            "    if len(out) < 3:\n"
            "        return [], 0.0\n"
            "    area = 0.5 * abs(sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out))))\n"
            "    return out, round(area, 4)\n"
        ),
    ),
    _mk_b6(
        "adv_geom_min_enclosing_circle",
        "geometry",
        "hard",
        "Minimum Enclosing Circle (`Welzl` / Deterministic O(N^3->N) Smallest Circle)",
        "Given 2D points `pts: list[tuple[float, float]]`, compute the unique smallest enclosing circle `(cx, cy, radius)` rounded to 4 decimal places using incremental circle-update with guaranteed deterministic O(N) expected / shuffle-free boundary tightening.",
        "min_enclosing_circle",
        "O(N) randomized / incremental boundary update",
        ["geometry", "smallest-enclosing-circle", "welzl"],
        [
            "cx, cy, r = min_enclosing_circle([(0.0, 0.0), (4.0, 0.0), (0.0, 4.0), (4.0, 4.0)]); assert abs(cx - 2.0) < 1e-3 and abs(cy - 2.0) < 1e-3 and abs(r - 2.0 * 2**0.5) < 1e-3",
            "assert min_enclosing_circle([(3.0, 4.0)]) == (3.0, 4.0, 0.0)",
            "assert min_enclosing_circle([(0.0, 0.0), (6.0, 0.0)]) == (3.0, 0.0, 3.0)",
            "assert min_enclosing_circle([]) == (0.0, 0.0, 0.0)",
            "cx, cy, r = min_enclosing_circle([(0.0, 0.0), (2.0, 0.0), (1.0, 0.2)]); assert abs(cx - 1.0) < 1e-3 and abs(cy) < 1e-3 and abs(r - 1.0) < 1e-3",
        ],
        (
            "1. Seed random permutation with fixed seed (`random.Random(42)`) so runtime stays expected `O(N)` while remaining 100% deterministic!\n"
            "2. Welzl incremental invariant: whenever `p_i` lies outside current circle `C`, `p_i` MUST lie on the boundary of the smallest circle covering `{p_0..p_i}`, allowing nested `min_circle_with_1pt` and `min_circle_with_2pts` to tighten via exact circumcenter of 3 non-collinear points!\n"
            "3. Handle `0`, `1`, `2`, and collinear point triples cleanly.\n"
            "4. Complexity: O(N) expected time and O(N) space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n"
            "Pt = Tuple[float, float]\n\n\n"
            "def min_enclosing_circle(pts: List[Pt]) -> Tuple[float, float, float]:\n"
            '    """Compute smallest enclosing circle (cx, cy, r) via deterministic Welzl incremental refinement."""\n'
            "    if not pts:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    p = list(pts)\n"
            "    random.Random(42).shuffle(p)\n"
            "    def c2(a: Pt, b: Pt) -> Tuple[float, float, float]:\n"
            "        return (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, math.hypot(a[0] - b[0], a[1] - b[1]) * 0.5\n"
            "    def c3(a: Pt, b: Pt, c: Pt) -> Tuple[float, float, float]:\n"
            "        ax, ay = b[0] - a[0], b[1] - a[1]\n"
            "        bx, by = c[0] - a[0], c[1] - a[1]\n"
            "        d = 2.0 * (ax * by - ay * bx)\n"
            "        if abs(d) < 1e-12:\n"
            "            pairs = [c2(a, b), c2(b, c), c2(a, c)]\n"
            "            return max(pairs, key=lambda cir: cir[2])\n"
            "        a2 = ax * ax + ay * ay\n"
            "        b2 = bx * bx + by * by\n"
            "        ux = (by * a2 - ay * b2) / d + a[0]\n"
            "        uy = (ax * b2 - bx * a2) / d + a[1]\n"
            "        return ux, uy, math.hypot(ux - a[0], uy - a[1])\n"
            "    def inside(cir: Tuple[float, float, float], pt: Pt) -> bool:\n"
            "        return math.hypot(pt[0] - cir[0], pt[1] - cir[1]) <= cir[2] + 1e-9\n"
            "    cir = (p[0][0], p[0][1], 0.0)\n"
            "    for i in range(1, len(p)):\n"
            "        if not inside(cir, p[i]):\n"
            "            cir = (p[i][0], p[i][1], 0.0)\n"
            "            for j in range(i):\n"
            "                if not inside(cir, p[j]):\n"
            "                    cir = c2(p[i], p[j])\n"
            "                    for k in range(j):\n"
            "                        if not inside(cir, p[k]):\n"
            "                            cir = c3(p[i], p[j], p[k])\n"
            "    return round(cir[0], 4), round(cir[1], 4), round(cir[2], 4)\n"
        ),
    ),
    _mk_b6(
        "adv_geom_convex_hull_and_perim",
        "geometry",
        "easy",
        "Andrew's Monotone Chain 2D Convex Hull & Perimeter Calculator",
        "Compute the strictly convex hull vertices in counter-clockwise order (starting from lexicographically smallest `(x, y)`, omitting redundant collinear boundary points) and perimeter rounded to 4 decimal places.",
        "convex_hull_perimeter",
        "O(N log N) sort + O(N) sweep",
        ["geometry", "convex-hull", "monotone-chain"],
        [
            "hull, per = convex_hull_perimeter([(0, 0), (2, 0), (2, 2), (0, 2), (1, 1), (1, 0)]); assert hull == [(0, 0), (2, 0), (2, 2), (0, 2)] and per == 8.0",
            "assert convex_hull_perimeter([(1, 1)]) == ([(1, 1)], 0.0)",
            "assert convex_hull_perimeter([]) == ([], 0.0)",
            "hull, per = convex_hull_perimeter([(0, 0), (3, 0), (0, 4)]); assert per == 12.0",
            "hull, per = convex_hull_perimeter([(0, 0), (1, 0), (2, 0)]); assert hull == [(0, 0), (2, 0)] and per == 4.0",
        ],
        (
            "1. Deduplicate and sort points lexicographically by `(x, y)`.\n"
            "2. Cross-product convexity invariant: pop while `cross(hull[-2], hull[-1], p) <= 0` when sweeping lower hull then upper hull so collinear interior points are cleanly stripped and vertices follow strict CCW order!\n"
            "3. Sum consecutive Euclidean edge lengths (including wrap-around; for 2 points `2 * dist`).\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n"
            "PtI = Tuple[int, int]\n\n\n"
            "def convex_hull_perimeter(points: List[PtI]) -> Tuple[List[PtI], float]:\n"
            '    """Compute strict CCW convex hull via Andrew monotone chain and its perimeter."""\n'
            "    pts = sorted(set(points))\n"
            "    if len(pts) <= 1:\n"
            "        return pts, 0.0\n"
            "    def cross(o: PtI, a: PtI, b: PtI) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n"
            "    lower: List[PtI] = []\n"
            "    for p in pts:\n"
            "        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:\n"
            "            lower.pop()\n"
            "        lower.append(p)\n"
            "    upper: List[PtI] = []\n"
            "    for p in reversed(pts):\n"
            "        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:\n"
            "            upper.pop()\n"
            "        upper.append(p)\n"
            "    hull = lower[:-1] + upper[:-1]\n"
            "    per = sum(math.hypot(hull[(i + 1) % len(hull)][0] - hull[i][0], hull[(i + 1) % len(hull)][1] - hull[i][1]) for i in range(len(hull)))\n"
            "    return hull, round(per, 4)\n"
        ),
    ),
    _mk_b6(
        "adv_nt_mod_inverse_linear_sieve",
        "number_theory",
        "medium",
        "Euler Linear Sieve for Primes, Phi Totient & Mobius `mu` in `O(N)`",
        "Compute exact `(primes, phi, mu)` arrays up to `limit: int` in strictly `O(limit)` time using Euler's single-smallest-prime-factor linear sieve (where every composite is crossed out ONCE by its smallest prime factor!).",
        "euler_linear_sieve_all",
        "O(N) linear sieve time and O(N) space",
        ["number-theory", "linear-sieve", "totient", "mobius"],
        [
            "pr, phi, mu = euler_linear_sieve_all(10); assert pr == [2, 3, 5, 7] and phi[1:] == [1, 1, 2, 2, 4, 2, 6, 4, 6, 4] and mu[1:] == [1, -1, -1, 0, -1, 1, -1, 0, 0, 1]",
            "assert euler_linear_sieve_all(1) == ([], [0, 1], [0, 1])",
            "pr, phi, mu = euler_linear_sieve_all(12); assert sum(mu[d] for d in [1,2,3,4,6,12]) == 0 and sum(phi[d] for d in [1,2,3,4,6,12]) == 12",
            "pr, _, _ = euler_linear_sieve_all(0); assert pr == []",
            "pr, phi, mu = euler_linear_sieve_all(2); assert pr == [2] and phi[2] == 1 and mu[2] == -1",
        ],
        (
            "1. Initialize `is_comp = [False]*(N+1)`, `phi[1] = 1`, `mu[1] = 1`.\n"
            "2. Smallest-prime-factor invariant: for each `i >= 2` and prime `p <= N // i`, if `i % p == 0`, set `phi[i*p] = phi[i] * p` and `mu[i*p] = 0` AND `break` immediately (so `p` is guaranteed the smallest prime factor of `i*p`); else set `phi[i*p] = phi[i] * (p - 1)` and `mu[i*p] = -mu[i]`!\n"
            "3. Handle `limit <= 0` cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def euler_linear_sieve_all(limit: int) -> Tuple[List[int], List[int], List[int]]:\n"
            '    """Compute primes, Euler phi, and Mobius mu up to limit in O(N) linear time."""\n'
            "    if limit <= 0:\n"
            "        return [], [], []\n"
            "    comp = [False] * (limit + 1)\n"
            "    primes: List[int] = []\n"
            "    phi = [0] * (limit + 1)\n"
            "    mu = [0] * (limit + 1)\n"
            "    phi[1] = 1\n"
            "    mu[1] = 1\n"
            "    for i in range(2, limit + 1):\n"
            "        if not comp[i]:\n"
            "            primes.append(i)\n"
            "            phi[i] = i - 1\n"
            "            mu[i] = -1\n"
            "        for p in primes:\n"
            "            ip = i * p\n"
            "            if ip > limit:\n"
            "                break\n"
            "            comp[ip] = True\n"
            "            if i % p == 0:\n"
            "                phi[ip] = phi[i] * p\n"
            "                mu[ip] = 0\n"
            "                break\n"
            "            phi[ip] = phi[i] * (p - 1)\n"
            "            mu[ip] = -mu[i]\n"
            "    return primes, phi, mu\n"
        ),
    ),
    _mk_b6(
        "adv_nt_fft_cooley_tukey_mul",
        "number_theory",
        "hard",
        "Iterative Radix-2 Cooley-Tukey Complex FFT Exact Integer Polynomial Multiplier",
        "Implement bit-reversed iterative complex FFT (`cmath.exp`) and multiply two integer polynomials `a` and `b` in `O(N log N)` time returning exact rounded integer coefficient list (trimming trailing zeros unless `[0]`).",
        "fft_poly_multiply",
        "O(N log N) iterative radix-2 FFT and O(N) space",
        ["number-theory", "fft", "cooley-tukey", "polynomial"],
        [
            "assert fft_poly_multiply([1, 2, 3], [4, 5]) == [4, 13, 22, 15]",
            "assert fft_poly_multiply([0], [1, 2, 3]) == []",
            "assert fft_poly_multiply([1, -1], [1, 1]) == [1, 0, -1]",
            "assert fft_poly_multiply([2], [3]) == [6]",
            "assert fft_poly_multiply([], [1, 2]) == []",
        ],
        (
            "1. Pad both polynomials with zeros up to next power of 2 `L >= len(a) + len(b) - 1`.\n"
            "2. Bit-reversal + butterfly invariant: iteratively permute indices via `bit_rev` then apply bottom-up length-`2, 4, ..., L` complex butterflies using roots of unity `exp(invert * 2j * pi / step)`, taking inverse via conjugate / negative angle divided by `L` and rounding real parts to `int`!\n"
            "3. Trim trailing zero coefficients cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import cmath\n"
            "import math\n"
            "from typing import List\n\n\n"
            "def _fft(arr: List[complex], invert: bool) -> None:\n"
            "    n = len(arr)\n"
            "    j = 0\n"
            "    for i in range(1, n):\n"
            "        bit = n >> 1\n"
            "        while j & bit:\n"
            "            j ^= bit\n"
            "            bit >>= 1\n"
            "        j ^= bit\n"
            "        if i < j:\n"
            "            arr[i], arr[j] = arr[j], arr[i]\n"
            "    length = 2\n"
            "    while length <= n:\n"
            "        ang = 2.0 * math.pi / length * (-1 if invert else 1)\n"
            "        wlen = complex(math.cos(ang), math.sin(ang))\n"
            "        half = length >> 1\n"
            "        for i in range(0, n, length):\n"
            "            w = 1.0 + 0j\n"
            "            for k in range(half):\n"
            "                u = arr[i + k]\n"
            "                v = arr[i + k + half] * w\n"
            "                arr[i + k] = u + v\n"
            "                arr[i + k + half] = u - v\n"
            "                w *= wlen\n"
            "        length <<= 1\n"
            "    if invert:\n"
            "        for i in range(n):\n"
            "            arr[i] /= n\n\n\n"
            "def fft_poly_multiply(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Multiply integer polynomials in O(N log N) via iterative Cooley-Tukey FFT."""\n'
            "    if not a or not b:\n"
            "        return []\n"
            "    need = len(a) + len(b) - 1\n"
            "    n = 1\n"
            "    while n < need:\n"
            "        n <<= 1\n"
            "    fa = [complex(x) for x in a] + [0j] * (n - len(a))\n"
            "    fb = [complex(x) for x in b] + [0j] * (n - len(b))\n"
            "    _fft(fa, False)\n"
            "    _fft(fb, False)\n"
            "    for i in range(n):\n"
            "        fa[i] *= fb[i]\n"
            "    _fft(fa, True)\n"
            "    res = [int(round(fa[i].real)) for i in range(need)]\n"
            "    while res and res[-1] == 0:\n"
            "        res.pop()\n"
            "    return res\n"
        ),
    ),
    _mk_b6(
        "adv_nt_garner_big_crt",
        "number_theory",
        "medium",
        "Garner's Mixed-Radix Chinese Remainder Theorem for Coprime Moduli",
        "Given pairwise coprime moduli `mods: list[int]` and residues `rems: list[int]`, reconstruct the exact non-negative unique solution `x mod prod(mods)` using Garner's mixed-radix coefficients `c_i` without overflowing intermediate products in fixed-width thinking.",
        "garner_crt_solve",
        "O(K^2) modular inversions and O(K) space",
        ["number-theory", "crt", "garner", "modular-arithmetic"],
        [
            "assert garner_crt_solve([3, 5, 7], [2, 3, 2]) == 23",
            "assert garner_crt_solve([998244353, 1000000007], [123456, 789012]) % 998244353 == 123456 and garner_crt_solve([998244353, 1000000007], [123456, 789012]) % 1000000007 == 789012",
            "assert garner_crt_solve([7], [5]) == 5",
            "assert garner_crt_solve([], []) == 0",
            "assert garner_crt_solve([11, 13], [0, 0]) == 0",
        ],
        (
            "1. Compute mixed-radix coefficients `x[i] = ((rems[i] - cur) * inv) % mods[i]` incrementally over `j < i`.\n"
            "2. Mixed-radix Horner invariant: evaluating `x = x_0 + x_1 * m_0 + x_2 * m_0 m_1 + ...` constructs the canonical solution strictly inside `[0, prod(mods))` using only pairwise inversions `pow(mods[j], -1, mods[i])`!\n"
            "3. Handle empty lists returning `0`.\n"
            "4. Complexity: O(K^2) time and O(K) space."
        ),
        (
            "from typing import List\n\n\n"
            "def garner_crt_solve(mods: List[int], rems: List[int]) -> int:\n"
            '    """Reconstruct canonical Chinese Remainder solution via Garner mixed-radix form."""\n'
            "    if not mods:\n"
            "        return 0\n"
            "    k = len(mods)\n"
            "    x = [0] * k\n"
            "    for i in range(k):\n"
            "        cur = rems[i] % mods[i]\n"
            "        mult = 1\n"
            "        val = 0\n"
            "        for j in range(i):\n"
            "            val = (val + x[j] * mult) % mods[i]\n"
            "            mult = (mult * mods[j]) % mods[i]\n"
            "        x[i] = ((cur - val) * pow(mult, -1, mods[i])) % mods[i]\n"
            "    ans = 0\n"
            "    mult = 1\n"
            "    for i in range(k):\n"
            "        ans += x[i] * mult\n"
            "        mult *= mods[i]\n"
            "    return ans\n"
        ),
    ),
    _mk_b6(
        "adv_nt_discrete_root_bsgs",
        "number_theory",
        "hard",
        "Baby-Step Giant-Step (BSGS) Discrete Logarithm `g^x = h (mod p)` Solver",
        "Given prime `p`, generator/base `g`, and target `h` (`0 < h < p`), return the smallest non-negative integer `x` satisfying `pow(g, x, p) == h` in `O(sqrt(p))` time via Shanks Baby-Step Giant-Step, or `None` if no solution exists.",
        "bsgs_discrete_log",
        "O(sqrt(p)) time and O(sqrt(p)) hash space",
        ["number-theory", "bsgs", "discrete-log", "cryptography"],
        [
            "assert bsgs_discrete_log(5, 3, 23) == 16 or pow(5, bsgs_discrete_log(5, 3, 23), 23) == 3",
            "x = bsgs_discrete_log(2, 1, 17); assert x == 0",
            "assert bsgs_discrete_log(4, 3, 7) is None",
            "h = pow(3, 54321, 1000003); x = bsgs_discrete_log(3, h, 1000003); assert x is not None and pow(3, x, 1000003) == h",
            "assert bsgs_discrete_log(2, 0, 7) is None",
        ],
        (
            "1. Handle trivial `h == 1 -> 0` and degenerate `g % p == 0`.\n"
            "2. Meet-in-the-middle invariant: set `m = isqrt(p) + 1`, store Baby Steps `(h * g^j) % p -> j` (`0 <= j < m`), then probe Giant Steps `(g^m)^i` for `i = 1..m`; keeping the FIRST giant-step hit while storing the LARGEST `j` for duplicate residues yields the exact smallest `x = i*m - j`!\n"
            "3. Guard zero targets (`h % p == 0`) cleanly.\n"
            "4. Complexity: O(sqrt(p)) time and O(sqrt(p)) space."
        ),
        (
            "import math\n"
            "from typing import Dict, Optional\n\n\n"
            "def bsgs_discrete_log(g: int, h: int, p: int) -> Optional[int]:\n"
            '    """Solve g^x == h (mod p) for prime p via Shanks Baby-Step Giant-Step."""\n'
            "    g %= p\n"
            "    h %= p\n"
            "    if p == 1 or h == 1:\n"
            "        return 0\n"
            "    if g == 0:\n"
            "        return 1 if h == 0 else None\n"
            "    if h == 0:\n"
            "        return None\n"
            "    m = math.isqrt(p) + 1\n"
            "    table: Dict[int, int] = {}\n"
            "    cur = h\n"
            "    for j in range(m):\n"
            "        table[cur] = j\n"
            "        cur = (cur * g) % p\n"
            "    step = pow(g, m, p)\n"
            "    lhs = 1\n"
            "    for i in range(1, m + 1):\n"
            "        lhs = (lhs * step) % p\n"
            "        if lhs in table:\n"
            "            ans = i * m - table[lhs]\n"
            "            if ans >= 0:\n"
            "                return ans\n"
            "    return None\n"
        ),
    ),
    _mk_b6(
        "adv_dp_edit_distance_hirschberg",
        "dynamic_programming",
        "hard",
        "Linear-Space (`O(min(M, N))`) Hirschberg Sequence Alignment Edit Script",
        "Compute the minimum-cost Longest Common Subsequence string between `a: str` and `b: str` using Hirschberg's divide-and-conquer DP in `O(min(M, N))` space (NOT `O(M * N)` table!), returning the actual LCS string.",
        "hirschberg_lcs",
        "O(M * N) time and O(M + N) linear space",
        ["dynamic-programming", "hirschberg", "lcs", "linear-space"],
        [
            "assert hirschberg_lcs('ABCBDAB', 'BDCABA') in {'BCBA', 'BDAB', 'BCAB'}",
            "assert hirschberg_lcs('', 'ABC') == '' and hirschberg_lcs('ABC', '') == ''",
            "assert hirschberg_lcs('XMJYAUZ', 'MZJAWXU') == 'MJAU'",
            "assert hirschberg_lcs('A', 'A') == 'A' and hirschberg_lcs('A', 'B') == ''",
            "s = hirschberg_lcs('AGGTAB', 'GXTXAYB'); assert s == 'GTAB'",
        ],
        (
            "1. Base cases: empty strings yield `''`; single-character `len(a) == 1` returns `a` if `a in b` else `''`.\n"
            "2. Hirschberg space-saving invariant: split `a` at `mid = len(a) // 2`, compute forward 1D LCS row on `(a[:mid], b)` and backward 1D LCS row on `(reversed(a[mid:]), reversed(b))`, pick split `k` maximizing `fwd[k] + bwd[len(b) - k]`, and recurse on halves using only `O(min(M, N))` memory!\n"
            "3. Combine left and right LCS results cleanly.\n"
            "4. Complexity: O(M * N) time and O(M + N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def _lcs_row(a: str, b: str) -> List[int]:\n"
            "    prev = [0] * (len(b) + 1)\n"
            "    for ch in a:\n"
            "        cur = [0] * (len(b) + 1)\n"
            "        for j, cb in enumerate(b, 1):\n"
            "            if ch == cb:\n"
            "                cur[j] = prev[j - 1] + 1\n"
            "            else:\n"
            "                cur[j] = cur[j - 1] if cur[j - 1] >= prev[j] else prev[j]\n"
            "        prev = cur\n"
            "    return prev\n\n\n"
            "def hirschberg_lcs(a: str, b: str) -> str:\n"
            '    """Reconstruct exact Longest Common Subsequence in linear O(M + N) space via Hirschberg."""\n'
            "    if not a or not b:\n"
            "        return ''\n"
            "    if len(a) == 1:\n"
            "        return a if a in b else ''\n"
            "    mid = len(a) >> 1\n"
            "    l1 = _lcs_row(a[:mid], b)\n"
            "    l2 = _lcs_row(a[mid:][::-1], b[::-1])\n"
            "    m = len(b)\n"
            "    k = max(range(m + 1), key=lambda idx: l1[idx] + l2[m - idx])\n"
            "    return hirschberg_lcs(a[:mid], b[:k]) + hirschberg_lcs(a[mid:], b[k:])\n"
        ),
    ),
    _mk_b6(
        "adv_dp_li_chao_convex_hull_trick",
        "dynamic_programming",
        "hard",
        "Li Chao Dynamic Segment Tree for Arbitrary-Slope Line Minimum Queries",
        "Implement `LiChaoMinTree(x_lo, x_hi)` supporting `add_line(m, b)` (`y = m*x + b`) in arbitrary non-monotonic slope order and `query(x) -> int` returning minimum `m*x + b` across `[x_lo, x_hi]` in `O(log X)`.",
        "LiChaoMinTree",
        "O(log(x_hi - x_lo)) per add and query",
        ["dynamic-programming", "li-chao", "convex-hull-trick"],
        [
            "lc = LiChaoMinTree(-10, 10); lc.add_line(2, 5); lc.add_line(-1, 8); lc.add_line(0, 4); assert lc.query(-3) == -1 and lc.query(1) == 4 and lc.query(6) == 2",
            "lc = LiChaoMinTree(0, 100); assert lc.query(50) == 10**18",
            "lc = LiChaoMinTree(0, 10); lc.add_line(1, 0); lc.add_line(1, -5); assert lc.query(3) == -2",
            "lc = LiChaoMinTree(-5, 5); lc.add_line(3, 1); assert lc.query(-2) == -5 and lc.query(2) == 7",
            "lc = LiChaoMinTree(0, 10); lc.add_line(-2, 20); lc.add_line(2, 0); assert lc.query(5) == 10 and lc.query(6) == 8",
        ],
        (
            "1. Represent implicit tree nodes dynamically over domain `[l, r]` storing one dominant line `(m, b)`.\n"
            "2. Single-intersection dominance invariant: at midpoint `mid = (l + r) // 2`, keep whichever line is smaller at `mid`, and push the losing line ONLY into the single half (`[l, mid]` or `[mid+1, r]`) where its left/right endpoint comparison beats the winner!\n"
            "3. Query takes `min` over lines visited along `[x_lo, x_hi] -> x`.\n"
            "4. Complexity: O(log X) per add and query."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "class _LCNode:\n"
            "    def __init__(self, line: Tuple[int, int]) -> None:\n"
            "        self.line = line\n"
            "        self.left: Optional['_LCNode'] = None\n"
            "        self.right: Optional['_LCNode'] = None\n\n\n"
            "class LiChaoMinTree:\n"
            '    """Dynamic Li Chao segment tree supporting non-monotonic Convex Hull Trick min queries."""\n\n'
            "    def __init__(self, x_lo: int, x_hi: int) -> None:\n"
            "        self.lo = x_lo\n"
            "        self.hi = x_hi\n"
            "        self.root: Optional[_LCNode] = None\n\n"
            "    def _eval(self, line: Tuple[int, int], x: int) -> int:\n"
            "        return line[0] * x + line[1]\n\n"
            "    def add_line(self, m: int, b: int) -> None:\n"
            "        new_l = (m, b)\n"
            "        def insert(node: Optional[_LCNode], l: int, r: int, line: Tuple[int, int]) -> _LCNode:\n"
            "            if node is None:\n"
            "                return _LCNode(line)\n"
            "            mid = (l + r) >> 1\n"
            "            if self._eval(line, mid) < self._eval(node.line, mid):\n"
            "                node.line, line = line, node.line\n"
            "            if l == r:\n"
            "                return node\n"
            "            if self._eval(line, l) < self._eval(node.line, l):\n"
            "                node.left = insert(node.left, l, mid, line)\n"
            "            elif self._eval(line, r) < self._eval(node.line, r):\n"
            "                node.right = insert(node.right, mid + 1, r, line)\n"
            "            return node\n"
            "        self.root = insert(self.root, self.lo, self.hi, new_l)\n\n"
            "    def query(self, x: int) -> int:\n"
            "        res = 10**18\n"
            "        node = self.root\n"
            "        l, r = self.lo, self.hi\n"
            "        while node is not None:\n"
            "            res = min(res, self._eval(node.line, x))\n"
            "            if l == r:\n"
            "                break\n"
            "            mid = (l + r) >> 1\n"
            "            if x <= mid:\n"
            "                node = node.left\n"
            "                r = mid\n"
            "            else:\n"
            "                node = node.right\n"
            "                l = mid + 1\n"
            "        return res\n"
        ),
    ),
    _mk_b6(
        "adv_dp_sos_bitwise_and_or",
        "dynamic_programming",
        "medium",
        "Sum-Over-Subsets (SOS) DP Exact Subset & Superset Count",
        "Given integer array `arr` of values in `[0, (1 << bits) - 1]`, run Sum-Over-Subsets (SOS) DP in `O(bits * 2^bits)` to answer queries `(sub_cnt, sup_cnt)` for each `x`: count of `a in arr` with `(a & x) == a` (submasks of `x`) and count with `(a & x) == x` (supermasks of `x`).",
        "sos_sub_and_super_counts",
        "O(B * 2^B + N) SOS DP and O(2^B) space",
        ["dynamic-programming", "sos-dp", "bitmask", "combinatorics"],
        [
            "sub, sup = sos_sub_and_super_counts([1, 3, 5, 7], 3); assert sub[7] == 4 and sub[3] == 2 and sup[1] == 4 and sup[5] == 2",
            "sub, sup = sos_sub_and_super_counts([0], 2); assert sub == [1, 1, 1, 1] and sup == [1, 0, 0, 0]",
            "sub, sup = sos_sub_and_super_counts([], 2); assert sub == [0, 0, 0, 0] and sup == [0, 0, 0, 0]",
            "sub, sup = sos_sub_and_super_counts([2, 2], 2); assert sub[2] == 2 and sup[2] == 2 and sub[3] == 2",
            "sub, sup = sos_sub_and_super_counts([1, 2], 2); assert sub[3] == 2 and sup[3] == 0",
        ],
        (
            "1. Count exact occurrences into `dp_sub` and `dp_sup` arrays of size `1 << bits`.\n"
            "2. Dimension-by-dimension SOS invariant: iterating outer bit `b = 0 .. bits-1` and adding `dp_sub[mask ^ (1 << b)]` into `dp_sub[mask]` when `(mask & (1 << b))` (and reverse for `dp_sup`) sums over all `2^bits` submasks/supermasks cleanly without double-counting!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(N + bits * 2^bits) time and O(2^bits) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def sos_sub_and_super_counts(arr: List[int], bits: int) -> Tuple[List[int], List[int]]:\n"
            '    """Compute exact submask and supermask counts via O(B * 2^B) SOS DP."""\n'
            "    lim = 1 << bits\n"
            "    sub = [0] * lim\n"
            "    sup = [0] * lim\n"
            "    for v in arr:\n"
            "        sub[v] += 1\n"
            "        sup[v] += 1\n"
            "    for b in range(bits):\n"
            "        bit = 1 << b\n"
            "        for mask in range(lim):\n"
            "            if mask & bit:\n"
            "                sub[mask] += sub[mask ^ bit]\n"
            "            else:\n"
            "                sup[mask] += sup[mask ^ bit]\n"
            "    return sub, sup\n"
        ),
    ),
    _mk_b6(
        "adv_str_z_and_kmp_period",
        "strings",
        "easy",
        "Smallest Cyclic Primitive String Period via KMP Prefix-Function `pi`",
        "Given string `s: str`, compute the KMP prefix function `pi` (`O(N)`), find the smallest period `p` such that `s` equals a repetition (or truncated prefix) of `s[:p]`, and return `(smallest_exact_repeating_period, smallest_border_period)` where exact period divides `len(s)` (else `len(s)`).",
        "string_periods_kmp",
        "O(N) KMP prefix pass and O(N) space",
        ["strings", "kmp", "string-period", "prefix-function"],
        [
            "assert string_periods_kmp('ababab') == (2, 2)",
            "assert string_periods_kmp('ababa') == (5, 2)",
            "assert string_periods_kmp('abcde') == (5, 5)",
            "assert string_periods_kmp('') == (0, 0)",
            "assert string_periods_kmp('aaaa') == (1, 1)",
        ],
        (
            "1. Compute KMP border array `pi[0..N-1]` in linear amortized time.\n"
            "2. Border-period duality invariant: `p = N - pi[N - 1]` is ALWAYS the smallest fractional prefix period generating `s`, and `s` is an exact integer repetition of `s[:p]` iff `N % p == 0` (else exact period is `N`)!\n"
            "3. Handle empty strings returning `(0, 0)`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def string_periods_kmp(s: str) -> Tuple[int, int]:\n"
            '    """Return (exact_divisor_period, fractional_prefix_period) via KMP prefix function."""\n'
            "    n = len(s)\n"
            "    if n == 0:\n"
            "        return 0, 0\n"
            "    pi = [0] * n\n"
            "    for i in range(1, n):\n"
            "        j = pi[i - 1]\n"
            "        while j > 0 and s[i] != s[j]:\n"
            "            j = pi[j - 1]\n"
            "        if s[i] == s[j]:\n"
            "            j += 1\n"
            "        pi[i] = j\n"
            "    p = n - pi[-1]\n"
            "    exact = p if n % p == 0 else n\n"
            "    return exact, p\n"
        ),
    ),
    _mk_b6(
        "adv_str_manacher_all_pal_count",
        "strings",
        "medium",
        "Manacher Linear-Time Palindromic Substring Counter & Longest Bounds",
        "Using odd/even centered Manacher radii in `O(N)` time, return `(total_palindromic_substrings, longest_palindrome_str)` (tie-breaking earliest start index).",
        "manacher_count_and_longest",
        "O(N) linear Manacher expansion and O(N) space",
        ["strings", "manacher", "palindromes"],
        [
            "assert manacher_count_and_longest('aaa') == (6, 'aaa')",
            "assert manacher_count_and_longest('ababa') == (9, 'ababa')",
            "assert manacher_count_and_longest('abc') == (3, 'a')",
            "assert manacher_count_and_longest('') == (0, '')",
            "assert manacher_count_and_longest('cbbd') == (5, 'bb')",
        ],
        (
            "1. Transform `s` with sentinel separators `^#a#b#...#$` so odd and even palindromes map uniformly onto centered radii `p[i]`!\n"
            "2. Mirror-expansion invariant: reusing `p[2*c - i]` bounded by `r - i` makes total `r` advances across all `i` strictly `<= 2*N`; each transformed radius `p[i]` contributes exact original palindromes `(p[i] + 1) // 2`!\n"
            "3. Track first-seen max `(p[i], -start)` for tie-deterministic longest slice.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def manacher_count_and_longest(s: str) -> Tuple[int, str]:\n"
            '    """Count all palindromic substrings and extract earliest longest via O(N) Manacher."""\n'
            "    if not s:\n"
            "        return 0, ''\n"
            "    t = '^#' + '#'.join(s) + '#$'\n"
            "    m = len(t)\n"
            "    p = [0] * m\n"
            "    c = r = 0\n"
            "    total = 0\n"
            "    best_len = 0\n"
            "    best_start = 0\n"
            "    for i in range(1, m - 1):\n"
            "        if i < r:\n"
            "            p[i] = min(r - i, p[2 * c - i])\n"
            "        while t[i + p[i] + 1] == t[i - p[i] - 1]:\n"
            "            p[i] += 1\n"
            "        if i + p[i] > r:\n"
            "            c, r = i, i + p[i]\n"
            "        total += (p[i] + 1) >> 1\n"
            "        if p[i] > best_len:\n"
            "            best_len = p[i]\n"
            "            best_start = (i - p[i]) >> 1\n"
            "    return total, s[best_start : best_start + best_len]\n"
        ),
    ),
    _mk_b6(
        "adv_str_suffix_array_kasai_unique",
        "strings",
        "medium",
        "Prefix-Doubling Suffix Array + Kasai LCP Distinct Substring Counter",
        "Build the Suffix Array (`O(N log N)`) and Kasai `LCP` array (`O(N)`) for string `s: str`, returning `(sa, lcp, num_distinct_substrings)` (`N*(N+1)//2 - sum(lcp)`).",
        "suffix_array_lcp_distinct",
        "O(N log N) SA build + O(N) Kasai LCP",
        ["strings", "suffix-array", "kasai-lcp", "distinct-substrings"],
        [
            "sa, lcp, dist = suffix_array_lcp_distinct('banana'); assert sa == [5, 3, 1, 0, 4, 2] and lcp == [1, 3, 0, 0, 2, 0] and dist == 15",
            "sa, lcp, dist = suffix_array_lcp_distinct('aaaa'); assert sa == [3, 2, 1, 0] and dist == 4",
            "assert suffix_array_lcp_distinct('') == ([], [], 0)",
            "assert suffix_array_lcp_distinct('a') == ([0], [0], 1)",
            "sa, lcp, dist = suffix_array_lcp_distinct('abc'); assert dist == 6",
        ],
        (
            "1. Build `sa` by iterative `2^k` rank doubling with pair keys `(rk[i], rk[i+k])`.\n"
            "2. Kasai monotonicity invariant: iterating text positions `i = 0 .. N-1` in text order while decaying matched prefix `h = max(0, h - 1)` performs at most `2*N` character comparisons total; each suffix adds `(N - sa[r]) - lcp[r]` new distinct substrings!\n"
            "3. Guard empty and length-1 strings cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def suffix_array_lcp_distinct(s: str) -> Tuple[List[int], List[int], int]:\n"
            '    """Build Suffix Array, Kasai LCP, and count distinct substrings of s."""\n'
            "    n = len(s)\n"
            "    if n == 0:\n"
            "        return [], [], 0\n"
            "    sa = list(range(n))\n"
            "    rk = [ord(c) for c in s]\n"
            "    k = 1\n"
            "    while k < n:\n"
            "        sa.sort(key=lambda i: (rk[i], rk[i + k] if i + k < n else -1))\n"
            "        tmp = [0] * n\n"
            "        for idx in range(1, n):\n"
            "            a, b = sa[idx - 1], sa[idx]\n"
            "            ka = (rk[a], rk[a + k] if a + k < n else -1)\n"
            "            kb = (rk[b], rk[b + k] if b + k < n else -1)\n"
            "            tmp[b] = tmp[a] + (1 if ka != kb else 0)\n"
            "        rk = tmp\n"
            "        if rk[sa[-1]] == n - 1:\n"
            "            break\n"
            "        k <<= 1\n"
            "    rank = [0] * n\n"
            "    for idx, pos in enumerate(sa):\n"
            "        rank[pos] = idx\n"
            "    lcp = [0] * n\n"
            "    h = 0\n"
            "    for i in range(n):\n"
            "        r = rank[i]\n"
            "        if r == n - 1:\n"
            "            h = 0\n"
            "            continue\n"
            "        j = sa[r + 1]\n"
            "        while i + h < n and j + h < n and s[i + h] == s[j + h]:\n"
            "            h += 1\n"
            "        lcp[r] = h\n"
            "        if h > 0:\n"
            "            h -= 1\n"
            "    distinct = n * (n + 1) // 2 - sum(lcp)\n"
            "    return sa, lcp, distinct\n"
        ),
    ),
    _mk_b6(
        "adv_graph_two_sat_implication",
        "graphs",
        "medium",
        "2-SAT Boolean Constraint Solver via Implication Graph Tarjan SCC",
        "Given `num_vars` (1-indexed variables `1..num_vars`, negative `-x` means `NOT x`) and 2-CNF clauses `[(a, b)]` (`a OR b`), build the `2*num_vars` implication graph (`~a -> b`, `~b -> a`), run Kosaraju/Tarjan SCC, and return `(satisfiable, assignment_bool_list)` (or `(False, [])` on contradiction).",
        "solve_two_sat",
        "O(V + C) linear SCC time and O(V + C) space",
        ["graphs", "2-sat", "scc", "sat-solver"],
        [
            "ok, vals = solve_two_sat(2, [(1, 2), (-1, 2), (1, -2)]); assert ok and vals == [True, True]",
            "assert solve_two_sat(1, [(1, 1), (-1, -1)]) == (False, [])",
            "ok, vals = solve_two_sat(3, [(1, 2), (-2, 3), (-3, -1)]); assert ok and len(vals) == 3 and all((a > 0 and vals[a-1]) or (a < 0 and not vals[-a-1]) or (b > 0 and vals[b-1]) or (b < 0 and not vals[-b-1]) for a, b in [(1,2), (-2,3), (-3,-1)])",
            "assert solve_two_sat(0, []) == (True, [])",
            "ok, vals = solve_two_sat(2, [(1, 1)]); assert ok and vals[0] is True",
        ],
        (
            "1. Encode literal `v > 0` as `2*(v-1)` and `-v` as `2*(v-1) + 1`, adding directed implications `~a -> b` and `~b -> a`.\n"
            "2. Implication-SCC invariant: a 2-SAT instance is satisfiable iff NO variable `x` shares an SCC with `~x`, and picking `val[x] = (comp[x] > comp[~x])` in topological order guarantees false never implies true!\n"
            "3. Handle `num_vars == 0` cleanly.\n"
            "4. Complexity: O(num_vars + len(clauses)) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def solve_two_sat(\n"
            "    num_vars: int, clauses: List[Tuple[int, int]]\n"
            ") -> Tuple[bool, List[bool]]:\n"
            '    """Solve 2-SAT via implication graph Kosaraju SCC in linear time."""\n'
            "    if num_vars == 0:\n"
            "        return True, []\n"
            "    m = 2 * num_vars\n"
            "    g: List[List[int]] = [[] for _ in range(m)]\n"
            "    gr: List[List[int]] = [[] for _ in range(m)]\n"
            "    def lit(x: int) -> int:\n"
            "        return (2 * (x - 1)) if x > 0 else (2 * (-x - 1) + 1)\n"
            "    for a, b in clauses:\n"
            "        la, lb = lit(a), lit(b)\n"
            "        g[la ^ 1].append(lb)\n"
            "        g[lb ^ 1].append(la)\n"
            "        gr[lb].append(la ^ 1)\n"
            "        gr[la].append(lb ^ 1)\n"
            "    vis = [False] * m\n"
            "    order: List[int] = []\n"
            "    for s in range(m):\n"
            "        if vis[s]:\n"
            "            continue\n"
            "        stk = [(s, 0)]\n"
            "        vis[s] = True\n"
            "        while stk:\n"
            "            u, idx = stk[-1]\n"
            "            if idx < len(g[u]):\n"
            "                stk[-1] = (u, idx + 1)\n"
            "                v = g[u][idx]\n"
            "                if not vis[v]:\n"
            "                    vis[v] = True\n"
            "                    stk.append((v, 0))\n"
            "            else:\n"
            "                stk.pop()\n"
            "                order.append(u)\n"
            "    comp = [-1] * m\n"
            "    cid = 0\n"
            "    for s in reversed(order):\n"
            "        if comp[s] != -1:\n"
            "            continue\n"
            "        q = [s]\n"
            "        comp[s] = cid\n"
            "        while q:\n"
            "            u = q.pop()\n"
            "            for v in gr[u]:\n"
            "                if comp[v] == -1:\n"
            "                    comp[v] = cid\n"
            "                    q.append(v)\n"
            "        cid += 1\n"
            "    ans = [False] * num_vars\n"
            "    for i in range(num_vars):\n"
            "        if comp[2 * i] == comp[2 * i + 1]:\n"
            "            return False, []\n"
            "        ans[i] = comp[2 * i] > comp[2 * i + 1]\n"
            "    return True, ans\n"
        ),
    ),
    _mk_b6(
        "adv_graph_edmonds_karp_paths",
        "graphs",
        "medium",
        "Edmonds-Karp Shortest-Augmenting-Path Max Flow & Augmenting Step Trace",
        "Implement Edmonds-Karp BFS shortest-augmenting-path max flow on directed `edges: list[tuple[int, int, int]]` from `src` to `sink`, returning `(total_max_flow, augmenting_step_bottlenecks)`.",
        "edmonds_karp_trace",
        "O(V * E^2) worst-case time and O(V + E) space",
        ["graphs", "edmonds-karp", "max-flow", "bfs"],
        [
            "f, trace = edmonds_karp_trace(4, [(0, 1, 3), (1, 3, 2), (0, 2, 4), (2, 3, 3)], 0, 3); assert f == 5 and sum(trace) == 5",
            "assert edmonds_karp_trace(2, [(0, 1, 10)], 0, 1) == (10, [10])",
            "assert edmonds_karp_trace(3, [(0, 1, 5)], 0, 2) == (0, [])",
            "assert edmonds_karp_trace(2, [], 0, 0) == (0, [])",
            "f, trace = edmonds_karp_trace(4, [(0, 1, 100), (0, 2, 100), (1, 2, 1), (1, 3, 100), (2, 3, 100)], 0, 3); assert f == 200 and len(trace) == 2",
        ],
        (
            "1. Guard `src == sink` returning `(0, [])` and build adjacency-indexed residual edge lists.\n"
            "2. Shortest-hop augmenting path invariant: running unweighted BFS on residual edges `cap > 0` ALWAYS picks an augmenting path with minimum hop count, preventing pathological zig-zag steps on large capacities and bounding augmentations to `O(V * E)`!\n"
            "3. Record each bottleneck pushed along parent pointers.\n"
            "4. Complexity: O(V * E^2) time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Tuple\n\n\n"
            "def edmonds_karp_trace(\n"
            "    n: int, edges: List[Tuple[int, int, int]], src: int, sink: int\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Compute max flow via Edmonds-Karp BFS shortest augmenting paths and return step trace."""\n'
            "    if src == sink or n == 0:\n"
            "        return 0, []\n"
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, c in edges:\n"
            "        adj[u].append([v, len(adj[v]), c])\n"
            "        adj[v].append([u, len(adj[u]) - 1, 0])\n"
            "    total = 0\n"
            "    steps: List[int] = []\n"
            "    while True:\n"
            "        par: List[Tuple[int, int]] = [(-1, -1)] * n\n"
            "        par[src] = (src, -1)\n"
            "        q = deque([src])\n"
            "        while q and par[sink][0] == -1:\n"
            "            u = q.popleft()\n"
            "            for ei, (v, _, cap) in enumerate(adj[u]):\n"
            "                if cap > 0 and par[v][0] == -1:\n"
            "                    par[v] = (u, ei)\n"
            "                    q.append(v)\n"
            "        if par[sink][0] == -1:\n"
            "            break\n"
            "        push = 10**18\n"
            "        cur = sink\n"
            "        while cur != src:\n"
            "            pu, ei = par[cur]\n"
            "            push = min(push, adj[pu][ei][2])\n"
            "            cur = pu\n"
            "        cur = sink\n"
            "        while cur != src:\n"
            "            pu, ei = par[cur]\n"
            "            rev = adj[pu][ei][1]\n"
            "            adj[pu][ei][2] -= push\n"
            "            adj[cur][rev][2] += push\n"
            "            cur = pu\n"
            "        total += push\n"
            "        steps.append(push)\n"
            "    return total, steps\n"
        ),
    ),
    _mk_b6(
        "adv_graph_kruskal_second_best_mst",
        "graphs",
        "hard",
        "Strict Second-Best Minimum Spanning Tree via Binary-Lifting Max-Edge Query",
        "Given connected undirected weighted graph `(n, edges)` (`(u, v, w)`), compute `(mst_weight, second_best_mst_weight)` where the second-best MST is strictly heavier than `mst_weight` (`None` if no strictly heavier spanning tree exists).",
        "strict_second_best_mst",
        "O(E log E + E log V) time and O(V log V) space",
        ["graphs", "mst", "binary-lifting", "lca"],
        [
            "assert strict_second_best_mst(4, [(0, 1, 1), (1, 2, 2), (2, 3, 3), (0, 2, 2), (1, 3, 4)]) == (6, 7)",
            "assert strict_second_best_mst(3, [(0, 1, 5), (1, 2, 5), (0, 2, 5)]) == (10, None)",
            "assert strict_second_best_mst(3, [(0, 1, 1), (1, 2, 2)]) == (3, None)",
            "assert strict_second_best_mst(4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 5)]) == (3, 7)",
            "assert strict_second_best_mst(1, []) == (0, None)",
        ],
        (
            "1. Build Kruskal MST recording which edges entered the tree vs unused edges.\n"
            "2. Cycle-exchange + strict-max2 invariant: adding non-MST edge `(u, v, w)` creates a cycle whose heaviest edge strictly `< w` (`max1` or `max2` when `w == max1`!) must be swapped out; tracking top-2 distinct edge weights `(m1, m2)` across `O(log N)` binary-lifting LCA jumps yields exact strict second-best weight in `O(E log V)`!\n"
            "3. Return `(mst_w, None)` when no replacement strictly exceeds `mst_w`.\n"
            "4. Complexity: O(E log E + E log V) time and O(V log V) space."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def strict_second_best_mst(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Tuple[int, Optional[int]]:\n"
            '    """Find MST and strictly heavier second-best MST via binary-lifting top-2 edge queries."""\n'
            "    if n <= 1:\n"
            "        return 0, None\n"
            "    par = list(range(n))\n"
            "    def find(x: int) -> int:\n"
            "        while par[x] != x:\n"
            "            par[x] = par[par[x]]\n"
            "            x = par[x]\n"
            "        return x\n"
            "    sorted_e = sorted(enumerate(edges), key=lambda x: x[1][2])\n"
            "    in_mst = [False] * len(edges)\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    mst_w = 0\n"
            "    for idx, (u, v, w) in sorted_e:\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru != rv:\n"
            "            par[ru] = rv\n"
            "            in_mst[idx] = True\n"
            "            mst_w += w\n"
            "            adj[u].append((v, w))\n"
            "            adj[v].append((u, w))\n"
            "    LOG = max(1, n.bit_length())\n"
            "    up = [[-1] * LOG for _ in range(n)]\n"
            "    mx1 = [[-1] * LOG for _ in range(n)]\n"
            "    mx2 = [[-1] * LOG for _ in range(n)]\n"
            "    depth = [0] * n\n"
            "    vis = [False] * n\n"
            "    q = deque([0])\n"
            "    vis[0] = True\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v, w in adj[u]:\n"
            "            if not vis[v]:\n"
            "                vis[v] = True\n"
            "                depth[v] = depth[u] + 1\n"
            "                up[v][0] = u\n"
            "                mx1[v][0] = w\n"
            "                q.append(v)\n"
            "    def comb(a1: int, a2: int, b1: int, b2: int) -> Tuple[int, int]:\n"
            "        vals = sorted({x for x in (a1, a2, b1, b2) if x >= 0}, reverse=True)\n"
            "        return (vals[0] if vals else -1), (vals[1] if len(vals) > 1 else -1)\n"
            "    for k in range(1, LOG):\n"
            "        for u in range(n):\n"
            "            mid = up[u][k - 1]\n"
            "            if mid != -1:\n"
            "                up[u][k] = up[mid][k - 1]\n"
            "                mx1[u][k], mx2[u][k] = comb(mx1[u][k - 1], mx2[u][k - 1], mx1[mid][k - 1], mx2[mid][k - 1])\n"
            "    def path_top2(u: int, v: int) -> Tuple[int, int]:\n"
            "        if depth[u] < depth[v]:\n"
            "            u, v = v, u\n"
            "        r1, r2 = -1, -1\n"
            "        diff = depth[u] - depth[v]\n"
            "        for k in range(LOG):\n"
            "            if (diff >> k) & 1:\n"
            "                r1, r2 = comb(r1, r2, mx1[u][k], mx2[u][k])\n"
            "                u = up[u][k]\n"
            "        if u == v:\n"
            "            return r1, r2\n"
            "        for k in range(LOG - 1, -1, -1):\n"
            "            if up[u][k] != up[v][k]:\n"
            "                r1, r2 = comb(r1, r2, mx1[u][k], mx2[u][k])\n"
            "                r1, r2 = comb(r1, r2, mx1[v][k], mx2[v][k])\n"
            "                u, v = up[u][k], up[v][k]\n"
            "        r1, r2 = comb(r1, r2, mx1[u][0], mx2[u][0])\n"
            "        return comb(r1, r2, mx1[v][0], mx2[v][0])\n"
            "    best2: Optional[int] = None\n"
            "    for idx, (u, v, w) in enumerate(edges):\n"
            "        if in_mst[idx] or u == v:\n"
            "            continue\n"
            "        m1, m2 = path_top2(u, v)\n"
            "        rem = m1 if m1 < w else m2\n"
            "        if rem >= 0 and w > rem:\n"
            "            cand = mst_w + w - rem\n"
            "            if best2 is None or cand < best2:\n"
            "                best2 = cand\n"
            "    return mst_w, best2\n"
        ),
    ),
    _mk_b6(
        "adv_graph_bellman_spfa_neg_cycle",
        "graphs",
        "medium",
        "SPFA Negative-Weight Cycle Detector & Shortest Path Vector",
        "Given directed graph `(n, edges, src)`, compute shortest distances from `src` allowing negative edge weights (`None` for unreachable vertices), OR return `(True, [])` if a negative-weight cycle is reachable from `src` (detected when any vertex is relaxed `>= n` times in SPFA!).",
        "spfa_shortest_or_neg_cycle",
        "O(kE) typical / O(VE) worst and O(V + E) space",
        ["graphs", "spfa", "bellman-ford", "negative-cycle"],
        [
            "has_nc, dist = spfa_shortest_or_neg_cycle(4, [(0, 1, 4), (0, 2, 5), (2, 1, -2), (1, 3, 1)], 0); assert has_nc is False and dist == [0, 3, 5, 4]",
            "has_nc, dist = spfa_shortest_or_neg_cycle(3, [(0, 1, 1), (1, 2, -2), (2, 1, -1)], 0); assert has_nc is True and dist == []",
            "has_nc, dist = spfa_shortest_or_neg_cycle(3, [(1, 2, -5), (2, 1, -5)], 0); assert has_nc is False and dist == [0, None, None]",
            "assert spfa_shortest_or_neg_cycle(1, [], 0) == (False, [0])",
            "assert spfa_shortest_or_neg_cycle(0, [], 0) == (False, [])",
        ],
        (
            "1. Initialize `dist[src] = 0`, all others `INF`, `in_q`, and `relax_cnt = [0]*n`.\n"
            "2. Pigeonhole shortest-path invariant: any simple path in an `n`-vertex graph uses at most `n - 1` edges, so relaxing any node `>= n` times proves a negative cycle is reachable from `src`, whereas disconnected negative cycles are safely ignored!\n"
            "3. Convert unreached `INF` slots to `None` cleanly.\n"
            "4. Complexity: O(V * E) worst-case time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def spfa_shortest_or_neg_cycle(\n"
            "    n: int, edges: List[Tuple[int, int, int]], src: int\n"
            ") -> Tuple[bool, List[Optional[int]]]:\n"
            '    """Run SPFA from src returning (has_reachable_neg_cycle, distances_or_empty)."""\n'
            "    if n == 0:\n"
            "        return False, []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "    inf = 10**18\n"
            "    dist = [inf] * n\n"
            "    cnt = [0] * n\n"
            "    in_q = [False] * n\n"
            "    dist[src] = 0\n"
            "    q = deque([src])\n"
            "    in_q[src] = True\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        in_q[u] = False\n"
            "        for v, w in adj[u]:\n"
            "            if dist[u] + w < dist[v]:\n"
            "                dist[v] = dist[u] + w\n"
            "                cnt[v] += 1\n"
            "                if cnt[v] >= n:\n"
            "                    return True, []\n"
            "                if not in_q[v]:\n"
            "                    q.append(v)\n"
            "                    in_q[v] = True\n"
            "    return False, [None if d == inf else d for d in dist]\n"
        ),
    ),
    _mk_b6(
        "adv_graph_euler_circuit_hierholzer",
        "graphs",
        "medium",
        "Hierholzer Eulerian Directed Path/Circuit Reconstructor",
        "Given directed graph `(n, edges)` (`0 <= u, v < n`, ignoring isolated degree-0 vertices), verify Eulerian directed circuit/path degree rules (all edges in one weak component; either `in == out` everywhere OR one start `out == in + 1` and one end `in == out + 1`) and return the exact vertex sequence `[v0, v1, ..., v_E]` using lexicographically smallest outgoing neighbor first (or `[]` if impossible).",
        "directed_euler_path",
        "O(E log E) sort + O(V + E) Hierholzer stack",
        ["graphs", "hierholzer", "eulerian-path"],
        [
            "assert directed_euler_path(3, [(0, 1), (1, 2), (2, 0)]) == [0, 1, 2, 0]",
            "assert directed_euler_path(4, [(0, 1), (1, 2), (2, 1), (1, 3)]) == [0, 1, 2, 1, 3]",
            "assert directed_euler_path(3, [(0, 1), (0, 2)]) == []",
            "assert directed_euler_path(3, []) == []",
            "assert directed_euler_path(4, [(0, 1), (1, 0), (2, 3), (3, 2)]) == []",
        ],
        (
            "1. Compute `in_deg` and `out_deg` over all edges and sort outgoing adjacency lists descending so `.pop()` yields lexicographically smallest edges first.\n"
            "2. Hierholzer degree & connectivity invariant: validate at most one `(out - in == 1)` start and matching `(in - out == 1)` end (all others balanced `in == out`), pick `start` (or smallest vertex with `out > 0`), run iterative stack traversal popping exhausted nodes, reverse, and verify `len(path) == len(edges) + 1` so disconnected cycles are rejected!\n"
            "3. Guard empty edge sets cleanly.\n"
            "4. Complexity: O(E log E + V) time and O(V + E) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def directed_euler_path(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Find lexicographically guided directed Eulerian path/circuit via Hierholzer."""\n'
            "    if not edges:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    ind = [0] * n\n"
            "    outd = [0] * n\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        outd[u] += 1\n"
            "        ind[v] += 1\n"
            "    starts = ends = 0\n"
            "    start = -1\n"
            "    for i in range(n):\n"
            "        adj[i].sort(reverse=True)\n"
            "        diff = outd[i] - ind[i]\n"
            "        if diff == 1:\n"
            "            starts += 1\n"
            "            start = i\n"
            "        elif diff == -1:\n"
            "            ends += 1\n"
            "        elif diff != 0:\n"
            "            return []\n"
            "    if not ((starts == 0 and ends == 0) or (starts == 1 and ends == 1)):\n"
            "        return []\n"
            "    if start == -1:\n"
            "        start = next(i for i in range(n) if outd[i] > 0)\n"
            "    stk = [start]\n"
            "    path: List[int] = []\n"
            "    while stk:\n"
            "        u = stk[-1]\n"
            "        if adj[u]:\n"
            "            stk.append(adj[u].pop())\n"
            "        else:\n"
            "            path.append(stk.pop())\n"
            "    path.reverse()\n"
            "    return path if len(path) == len(edges) + 1 else []\n"
        ),
    ),
    _mk_b6(
        "adv_graph_centroid_tree_paths",
        "trees",
        "hard",
        "Tree Centroid Decomposition Counting Simple Paths of Exact Length `K`",
        "Given an unweighted tree `(n, edges)` and target path length `k >= 1`, count the exact number of unordered vertex pairs `{u, v}` whose simple tree path has length `k` in `O(N log N)` via recursive Centroid Decomposition!",
        "count_paths_length_k",
        "O(N log N) centroid decomposition and O(N) space",
        ["trees", "centroid-decomposition", "divide-and-conquer"],
        [
            "assert count_paths_length_k(5, [(0, 1), (1, 2), (2, 3), (3, 4)], 2) == 3",
            "assert count_paths_length_k(5, [(0, 1), (0, 2), (0, 3), (0, 4)], 2) == 6",
            "assert count_paths_length_k(4, [(0, 1), (1, 2), (2, 3)], 1) == 3",
            "assert count_paths_length_k(3, [(0, 1), (1, 2)], 5) == 0",
            "assert count_paths_length_k(1, [], 1) == 0",
        ],
        (
            "1. Compute subtree sizes over unremoved nodes to locate centroid `c` where every branch has size `<= total / 2`.\n"
            "2. Cross-branch pairing invariant: for each child subtree `v` of centroid `c`, collect distances `d <= k` into a local list, query `global_dist_freq[k - d]` FIRST before merging into `global_dist_freq` (with `global_dist_freq[0] = 1` for centroid `c` itself!), counting every path passing through `c` exactly once without double-counting intra-branch pairs!\n"
            "3. Mark `c` removed and recurse on remaining components (`total_depth <= log2 N`).\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def count_paths_length_k(n: int, edges: List[Tuple[int, int]], k: int) -> int:\n"
            '    """Count unordered tree vertex pairs at exact distance k via O(N log N) centroid decomposition."""\n'
            "    if n <= 1 or k <= 0:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "    removed = [False] * n\n"
            "    sz = [0] * n\n"
            "    ans = 0\n"
            "    def get_sz(u: int, p: int) -> int:\n"
            "        s = 1\n"
            "        for v in adj[u]:\n"
            "            if v != p and not removed[v]:\n"
            "                s += get_sz(v, u)\n"
            "        sz[u] = s\n"
            "        return s\n"
            "    def get_cent(u: int, p: int, tot: int) -> int:\n"
            "        for v in adj[u]:\n"
            "            if v != p and not removed[v] and sz[v] * 2 > tot:\n"
            "                return get_cent(v, u, tot)\n"
            "        return u\n"
            "    def collect_d(u: int, p: int, d: int, out: List[int]) -> None:\n"
            "        if d > k:\n"
            "            return\n"
            "        out.append(d)\n"
            "        for v in adj[u]:\n"
            "            if v != p and not removed[v]:\n"
            "                collect_d(v, u, d + 1, out)\n"
            "    def solve(entry: int) -> None:\n"
            "        nonlocal ans\n"
            "        tot = get_sz(entry, -1)\n"
            "        c = get_cent(entry, -1, tot)\n"
            "        removed[c] = True\n"
            "        freq: Dict[int, int] = defaultdict(int)\n"
            "        freq[0] = 1\n"
            "        for v in adj[c]:\n"
            "            if removed[v]:\n"
            "                continue\n"
            "            sub_d: List[int] = []\n"
            "            collect_d(v, c, 1, sub_d)\n"
            "            for d in sub_d:\n"
            "                ans += freq.get(k - d, 0)\n"
            "            for d in sub_d:\n"
            "                freq[d] += 1\n"
            "        for v in adj[c]:\n"
            "            if not removed[v]:\n"
            "                solve(v)\n"
            "    solve(0)\n"
            "    return ans\n"
        ),
    ),
    _mk_b6(
        "adv_ds_disjoint_sparse_rmq",
        "data_structures",
        "medium",
        "Disjoint Sparse Table for `O(1)` Static Associative Range Product Queries (`mod P`)",
        "Build a Disjoint Sparse Table over `arr: list[int]` supporting `O(1)` queries for ANY associative non-idempotent operator `(prod mod m)` across `[l, r]` (`0 <= l <= r < N`) without requiring modular inverses!",
        "DisjointSparseProd",
        "O(N log N) build and O(1) query",
        ["data-structures", "disjoint-sparse-table", "rmq", "monoid"],
        [
            "ds = DisjointSparseProd([2, 3, 5, 7, 11], 100); assert ds.query(0, 4) == (2*3*5*7*11) % 100 and ds.query(1, 3) == 105 % 100 and ds.query(2, 2) == 5",
            "ds = DisjointSparseProd([0, 4, 5], 10); assert ds.query(0, 2) == 0 and ds.query(1, 2) == 0",
            "ds = DisjointSparseProd([42], 100); assert ds.query(0, 0) == 42",
            "ds = DisjointSparseProd([6, 7, 8, 9], 1000); assert ds.query(0, 1) == 42 and ds.query(2, 3) == 72",
            "ds = DisjointSparseProd([3, 3, 3, 3, 3], 1000); assert ds.query(0, 4) == 243",
        ],
        (
            "1. Pad `arr` with identity `1` up to power-of-two size `P`.\n"
            "2. Binary-XOR level invariant: for each level `h` splitting blocks around midpoint `mid`, precompute suffix products leftward `[l .. mid-1]` and prefix products rightward `[mid .. r]`! Then ANY query `l < r` falls in unique MSB `bit = (l ^ r).bit_length() - 1` where `mid` strictly separates `l` and `r`, yielding `(table[lvl][l] * table[lvl][r]) % mod` in ONE lookup (`O(1)`) even when elements are `0` (non-invertible)!\n"
            "3. Handle point queries `l == r` directly.\n"
            "4. Complexity: O(N log N) build and O(1) query."
        ),
        (
            "from typing import List\n\n\n"
            "class DisjointSparseProd:\n"
            '    """O(1)-query Disjoint Sparse Table for arbitrary modular products without inverses."""\n\n'
            "    def __init__(self, arr: List[int], mod: int) -> None:\n"
            "        self.mod = mod\n"
            "        self.raw = [x % mod for x in arr]\n"
            "        n = len(arr)\n"
            "        p = 1\n"
            "        while p < max(2, n):\n"
            "            p <<= 1\n"
            "        a = self.raw + [1] * (p - n)\n"
            "        levels = p.bit_length() - 1\n"
            "        self.tbl: List[List[int]] = [[1] * p for _ in range(levels)]\n"
            "        for h in range(levels):\n"
            "            half = 1 << h\n"
            "            step = half << 1\n"
            "            for mid in range(half, p, step):\n"
            "                self.tbl[h][mid - 1] = a[mid - 1]\n"
            "                for i in range(mid - 2, mid - half - 1, -1):\n"
            "                    self.tbl[h][i] = (a[i] * self.tbl[h][i + 1]) % mod\n"
            "                self.tbl[h][mid] = a[mid]\n"
            "                for i in range(mid + 1, mid + half):\n"
            "                    self.tbl[h][i] = (self.tbl[h][i - 1] * a[i]) % mod\n\n"
            "    def query(self, l: int, r: int) -> int:\n"
            "        if l == r:\n"
            "            return self.raw[l]\n"
            "        h = (l ^ r).bit_length() - 1\n"
            "        return (self.tbl[h][l] * self.tbl[h][r]) % self.mod\n"
        ),
    ),
    _mk_b6(
        "adv_ds_treap_implicit_split",
        "data_structures",
        "hard",
        "Implicit Treap Sequence Supporting `O(log N)` Cyclic Range Shift & Sum",
        "Implement an implicit Treap over initial array `arr: list[int]` supporting deterministic seeded priorities (`random.Random(7)`), `range_sum(l, r)` (`0`-indexed inclusive), and `rotate_right(l, r, k)` moving the last `k % (r - l + 1)` elements of subarray `[l, r]` to the front of `[l, r]` in `O(log N)` via split/merge!",
        "ImplicitTreap",
        "O(log N) expected split/merge per query",
        ["data-structures", "implicit-treap", "split-merge", "range-query"],
        [
            "tr = ImplicitTreap([1, 2, 3, 4, 5]); tr.rotate_right(1, 3, 1); assert tr.to_list() == [1, 4, 2, 3, 5] and tr.range_sum(1, 3) == 9",
            "tr = ImplicitTreap([10, 20, 30]); assert tr.range_sum(0, 2) == 60; tr.rotate_right(0, 2, 4); assert tr.to_list() == [30, 10, 20]",
            "tr = ImplicitTreap([7]); tr.rotate_right(0, 0, 5); assert tr.to_list() == [7]",
            "tr = ImplicitTreap([]); assert tr.to_list() == []",
            "tr = ImplicitTreap([1, 2, 3, 4]); tr.rotate_right(0, 3, 0); assert tr.to_list() == [1, 2, 3, 4]",
        ],
        (
            "1. Store `(val, prio, size, sub_sum, left, right)` in each Treap node.\n"
            "2. Rank-split invariant: `split(node, k)` slices first `k` elements by subtree sizes without invalidating heap priorities, so `rotate_right(l, r, k)` reduces cleanly to 3 splits `[0..l-1] | [l..r-k'] | [r-k'+1..r] | [r+1..n-1]` followed by re-merging `(A, C, B, D)`!\n"
            "3. Recompute `pull(node)` (`size` & `sub_sum`) after every structural link.\n"
            "4. Complexity: O(log N) expected time per operation and O(N) space."
        ),
        (
            "import random\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class _TNode:\n"
            "    def __init__(self, val: int, prio: int) -> None:\n"
            "        self.val = val\n"
            "        self.prio = prio\n"
            "        self.sz = 1\n"
            "        self.tot = val\n"
            "        self.l: Optional['_TNode'] = None\n"
            "        self.r: Optional['_TNode'] = None\n\n\n"
            "class ImplicitTreap:\n"
            '    """Implicit Treap supporting O(log N) subarray cyclic shift and range sums."""\n\n'
            "    def __init__(self, arr: List[int]) -> None:\n"
            "        rng = random.Random(7)\n"
            "        self.root: Optional[_TNode] = None\n"
            "        for x in arr:\n"
            "            self.root = self._merge(self.root, _TNode(x, rng.getrandbits(31)))\n\n"
            "    def _pull(self, t: Optional[_TNode]) -> None:\n"
            "        if t is None:\n"
            "            return\n"
            "        t.sz = 1 + (t.l.sz if t.l else 0) + (t.r.sz if t.r else 0)\n"
            "        t.tot = t.val + (t.l.tot if t.l else 0) + (t.r.tot if t.r else 0)\n\n"
            "    def _split(self, t: Optional[_TNode], k: int) -> Tuple[Optional[_TNode], Optional[_TNode]]:\n"
            "        if t is None:\n"
            "            return None, None\n"
            "        lsz = t.l.sz if t.l else 0\n"
            "        if k <= lsz:\n"
            "            a, t.l = self._split(t.l, k)\n"
            "            self._pull(t)\n"
            "            return a, t\n"
            "        t.r, b = self._split(t.r, k - lsz - 1)\n"
            "        self._pull(t)\n"
            "        return t, b\n\n"
            "    def _merge(self, a: Optional[_TNode], b: Optional[_TNode]) -> Optional[_TNode]:\n"
            "        if not a or not b:\n"
            "            return a or b\n"
            "        if a.prio > b.prio:\n"
            "            a.r = self._merge(a.r, b)\n"
            "            self._pull(a)\n"
            "            return a\n"
            "        b.l = self._merge(a, b.l)\n"
            "        self._pull(b)\n"
            "        return b\n\n"
            "    def rotate_right(self, l: int, r: int, k: int) -> None:\n"
            "        length = r - l + 1\n"
            "        k %= length\n"
            "        if k == 0:\n"
            "            return\n"
            "        a, rest = self._split(self.root, l)\n"
            "        mid, d = self._split(rest, length)\n"
            "        b, c = self._split(mid, length - k)\n"
            "        self.root = self._merge(a, self._merge(c, self._merge(b, d)))\n\n"
            "    def range_sum(self, l: int, r: int) -> int:\n"
            "        a, rest = self._split(self.root, l)\n"
            "        mid, d = self._split(rest, r - l + 1)\n"
            "        ans = mid.tot if mid else 0\n"
            "        self.root = self._merge(a, self._merge(mid, d))\n"
            "        return ans\n\n"
            "    def to_list(self) -> List[int]:\n"
            "        out: List[int] = []\n"
            "        def inorder(n: Optional[_TNode]) -> None:\n"
            "            if n is not None:\n"
            "                inorder(n.l)\n"
            "                out.append(n.val)\n"
            "                inorder(n.r)\n"
            "        inorder(self.root)\n"
            "        return out\n"
        ),
    ),
    _mk_b6(
        "adv_ds_monotonic_deque_k_jumps",
        "monotonic_queue",
        "medium",
        "Sliding-Window Monotonic Deque Max-Jump-Score DP (`O(N)`)",
        "Given `nums: list[int]` and max step `k >= 1`, start at index `0` and jump `1..k` steps forward collecting `nums[i]` at every visited index; compute the maximum score reaching `len(nums) - 1` in `O(N)` time using a decreasing monotonic deque.",
        "max_jump_score_deque",
        "O(N) monotonic deque DP and O(k) queue space",
        ["monotonic-queue", "dp", "sliding-window"],
        [
            "assert max_jump_score_deque([1, -1, -2, 4, -7, 3], 2) == 7",
            "assert max_jump_score_deque([10, -5, -2, 4, 0, 3], 3) == 17",
            "assert max_jump_score_deque([1, -5, -20, 4, -1, 3, -6, -3], 2) == 0",
            "assert max_jump_score_deque([5], 3) == 5",
            "assert max_jump_score_deque([], 2) == 0",
        ],
        (
            "1. Recurrence: `dp[i] = nums[i] + max(dp[j] for j in [max(0, i-k) .. i-1])`.\n"
            "2. Monotonic-window invariant: store indices `(i, dp[i])` in a deque ordered strictly decreasing by `dp` value; before computing `i`, pop expired head indices `< i - k`, read `dq[0]` in `O(1)` as window max, then pop dominated tails `<= dp[i]` before appending `i`!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(N) amortized time and O(min(N, k)) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def max_jump_score_deque(nums: List[int], k: int) -> int:\n"
            '    """Compute maximum constrained k-jump score in O(N) via decreasing monotonic deque."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    dq: Deque[Tuple[int, int]] = deque([(0, nums[0])])\n"
            "    best = nums[0]\n"
            "    for i in range(1, n):\n"
            "        while dq and dq[0][0] < i - k:\n"
            "            dq.popleft()\n"
            "        best = nums[i] + dq[0][1]\n"
            "        while dq and dq[-1][1] <= best:\n"
            "            dq.pop()\n"
            "        dq.append((i, best))\n"
            "    return best\n"
        ),
    ),
    _mk_b6(
        "adv_ds_monotonic_stack_sum_ranges",
        "monotonic_stack",
        "medium",
        "Sum of Subarray `(max - min)` Over All Contiguous Subarrays in `O(N)`",
        "Given `nums: list[int]`, compute `sum((max(sub) - min(sub)) for all subarrays)` in `O(N)` time using two monotonic stack contribution sweeps (`prev_greater/next_greater_eq` and `prev_smaller/next_smaller_eq`) avoiding double-counting equal values!",
        "sum_subarray_ranges_linear",
        "O(N) monotonic stack sweeps and O(N) space",
        ["monotonic-stack", "subarrays", "contribution-technique"],
        [
            "assert sum_subarray_ranges_linear([1, 2, 3]) == 4",
            "assert sum_subarray_ranges_linear([1, 3, 3]) == 4",
            "assert sum_subarray_ranges_linear([4, -2, -3, 4, 1]) == 59",
            "assert sum_subarray_ranges_linear([5]) == 0",
            "assert sum_subarray_ranges_linear([]) == 0",
        ],
        (
            "1. Linearity of summation: `sum(max - min) == sum(max) - sum(min)` computed via two independent `O(N)` contribution passes.\n"
            "2. Tie-breaking asymmetry invariant: when scanning duplicates like `[1, 3, 3]`, enforce strict `<`/`>` on the LEFT boundary (`prev`) and non-strict `<=`/`>=` on the RIGHT boundary (`next`) so every subarray has a UNIQUE canonical leftmost extreme element and zero double counting!\n"
            "3. Guard empty and 1-element arrays cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def sum_subarray_ranges_linear(nums: List[int]) -> int:\n"
            '    """Compute sum of (max - min) across all subarrays in O(N) via monotonic stacks."""\n'
            "    n = len(nums)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    total = 0\n"
            "    for sign in (1, -1):\n"
            "        stk: List[int] = []\n"
            "        for i in range(n + 1):\n"
            "            cur = sign * nums[i] if i < n else 10**18\n"
            "            while stk and (sign * nums[stk[-1]] < cur if i < n else True):\n"
            "                mid = stk.pop()\n"
            "                left = stk[-1] if stk else -1\n"
            "                total += nums[mid] * (mid - left) * (i - mid) * sign\n"
            "            stk.append(i)\n"
            "    return total\n"
        ),
    ),
    _mk_b6(
        "adv_binsearch_kth_smallest_matrix",
        "binary_search",
        "medium",
        "K-th Smallest Element in Row-and-Column Sorted Matrix via Saddleback Search",
        "Given an `N x N` matrix where every row and column is sorted non-decreasing, find the `k`-th smallest (`1`-indexed) element via value-space binary search + `O(N)` bottom-left staircase count in `O(N log(max - min))`.",
        "kth_smallest_sorted_matrix",
        "O(N log R) binary search + staircase count",
        ["binary-search", "matrix", "staircase-search"],
        [
            "assert kth_smallest_sorted_matrix([[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8) == 13",
            "assert kth_smallest_sorted_matrix([[-5]], 1) == -5",
            "assert kth_smallest_sorted_matrix([[1, 2], [1, 3]], 2) == 1",
            "assert kth_smallest_sorted_matrix([[1, 2], [3, 4]], 4) == 4",
            "assert kth_smallest_sorted_matrix([[1, 2], [3, 4]], 1) == 1",
        ],
        (
            "1. Search over integer value interval `[matrix[0][0], matrix[-1][-1]]`.\n"
            "2. Staircase monotone invariant: starting at bottom-left `(row = N-1, col = 0)`, walking right adds `row + 1` elements `<= mid` per column while walking up when `> mid`, counting elements `<= mid` in `O(N)` and converging to the smallest `mid` with `count >= k` (guaranteed to exist inside `matrix`!)!\n"
            "3. Handle negative entries and duplicate matrix values cleanly.\n"
            "4. Complexity: O(N log(max - min)) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def kth_smallest_sorted_matrix(matrix: List[List[int]], k: int) -> int:\n"
            '    """Find 1-indexed kth smallest element in sorted matrix via value binary search."""\n'
            "    n = len(matrix)\n"
            "    lo, hi = matrix[0][0], matrix[n - 1][n - 1]\n"
            "    def count_le(mid: int) -> int:\n"
            "        r, c = n - 1, 0\n"
            "        cnt = 0\n"
            "        while r >= 0 and c < n:\n"
            "            if matrix[r][c] <= mid:\n"
            "                cnt += r + 1\n"
            "                c += 1\n"
            "            else:\n"
            "                r -= 1\n"
            "        return cnt\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) >> 1\n"
            "        if count_le(mid) >= k:\n"
            "            hi = mid\n"
            "        else:\n"
            "            lo = mid + 1\n"
            "    return lo\n"
        ),
    ),
    _mk_b6(
        "adv_graph_mcmf_dijkstra_potentials",
        "graphs",
        "hard",
        "Min-Cost Max-Flow (MCMF) via Johnson Potentials + Dijkstra Successive Shortest Path",
        "Given directed network `(n, edges)` of `(u, v, cap, cost)` (`cost >= 0`) from `src` to `sink`, send up to `flow_limit` units of flow (or max possible) minimizing total cost via Successive Shortest Path Dijkstra with Johnson edge potentials `pi`, returning `(flow_sent, min_total_cost)`.",
        "min_cost_flow_potentials",
        "O(F * E log V) Dijkstra potential flow",
        ["graphs", "mcmf", "johnson-potentials", "dijkstra"],
        [
            "assert min_cost_flow_potentials(4, [(0, 1, 2, 1), (0, 2, 1, 2), (1, 2, 1, 1), (1, 3, 1, 3), (2, 3, 2, 1)], 0, 3, 3) == (3, 10)",
            "assert min_cost_flow_potentials(2, [(0, 1, 5, 4)], 0, 1, 3) == (3, 12)",
            "assert min_cost_flow_potentials(3, [(0, 1, 2, 1)], 0, 2, 5) == (0, 0)",
            "assert min_cost_flow_potentials(2, [(0, 1, 2, 5)], 0, 1, 0) == (0, 0)",
            "assert min_cost_flow_potentials(3, [(0, 1, 1, 1), (1, 2, 1, 1), (0, 2, 1, 5)], 0, 2, 2) == (2, 7)",
        ],
        (
            "1. Build residual forward/reverse edges carrying `(to, rev, cap, cost)`.\n"
            "2. Non-negative reduced-cost invariant: maintaining Johnson potentials `pi[v] += dist[v]` keeps every residual edge's reduced cost `cost + pi[u] - pi[v] >= 0` even across negative-cost reverse residual edges created after augmenting flow, enabling fast Dijkstra in every round!\n"
            "3. Cap each augmentation by remaining `flow_limit - pushed` and return `(flow, cost)`.\n"
            "4. Complexity: O(augmentations * E log V) time and O(V + E) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def min_cost_flow_potentials(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int, int]],\n"
            "    src: int,\n"
            "    sink: int,\n"
            "    flow_limit: int,\n"
            ") -> Tuple[int, int]:\n"
            '    """Compute min-cost flow up to flow_limit via Dijkstra with Johnson potentials."""\n'
            "    if flow_limit <= 0 or src == sink:\n"
            "        return 0, 0\n"
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, cap, cost in edges:\n"
            "        adj[u].append([v, len(adj[v]), cap, cost])\n"
            "        adj[v].append([u, len(adj[u]) - 1, 0, -cost])\n"
            "    pi = [0] * n\n"
            "    flow = cost_tot = 0\n"
            "    inf = 10**18\n"
            "    while flow < flow_limit:\n"
            "        dist = [inf] * n\n"
            "        pv = [(-1, -1)] * n\n"
            "        dist[src] = 0\n"
            "        pq: List[Tuple[int, int]] = [(0, src)]\n"
            "        while pq:\n"
            "            d, u = heapq.heappop(pq)\n"
            "            if d != dist[u]:\n"
            "                continue\n"
            "            for ei, (v, _, cap, c) in enumerate(adj[u]):\n"
            "                if cap > 0:\n"
            "                    nd = d + c + pi[u] - pi[v]\n"
            "                    if nd < dist[v]:\n"
            "                        dist[v] = nd\n"
            "                        pv[v] = (u, ei)\n"
            "                        heapq.heappush(pq, (nd, v))\n"
            "        if dist[sink] == inf:\n"
            "            break\n"
            "        for i in range(n):\n"
            "            if dist[i] < inf:\n"
            "                pi[i] += dist[i]\n"
            "        add = flow_limit - flow\n"
            "        cur = sink\n"
            "        while cur != src:\n"
            "            pu, ei = pv[cur]\n"
            "            add = min(add, adj[pu][ei][2])\n"
            "            cur = pu\n"
            "        cur = sink\n"
            "        while cur != src:\n"
            "            pu, ei = pv[cur]\n"
            "            rev = adj[pu][ei][1]\n"
            "            adj[pu][ei][2] -= add\n"
            "            adj[cur][rev][2] += add\n"
            "            cur = pu\n"
            "        flow += add\n"
            "        cost_tot += add * (pi[sink] - pi[src])\n"
            "    return flow, cost_tot\n"
        ),
    ),
    _mk_b6(
        "adv_graph_bridges_2ecc_condense",
        "graphs",
        "medium",
        "2-Edge-Connected Components (Bridge-Tree) Vertex Partitioner",
        "Given undirected graph `(n, edges)` (`0 <= u, v < n`), find all bridge edges via Tarjan DFS (handling parallel multi-edges properly!) and return `(bridge_count, sorted_2ecc_groups)` where each 2-edge-connected component is a sorted list of vertices sorted lexicographically.",
        "two_edge_connected_components",
        "O(V + E) DFS + DSU/BFS and O(V + E) space",
        ["graphs", "2ecc", "bridge-tree", "tarjan"],
        [
            "bc, comps = two_edge_connected_components(5, [(0, 1), (1, 2), (2, 0), (1, 3), (3, 4)]); assert bc == 2 and comps == [[0, 1, 2], [3], [4]]",
            "bc, comps = two_edge_connected_components(2, [(0, 1), (0, 1)]); assert bc == 0 and comps == [[0, 1]]",
            "assert two_edge_connected_components(0, []) == (0, [])",
            "bc, comps = two_edge_connected_components(3, []); assert bc == 0 and comps == [[0], [1], [2]]",
            "bc, comps = two_edge_connected_components(4, [(0, 1), (1, 2), (2, 3)]); assert bc == 3 and comps == [[0], [1], [2], [3]]",
        ],
        (
            "1. Run edge-ID Tarjan DFS to identify exact bridge edge IDs.\n"
            "2. Bridge-deletion component invariant: removing all bridge edges splits the graph cleanly into maximal 2-edge-connected components; running DFS/BFS across non-bridge edges visits every vertex in each 2ECC once without revisiting bridges!\n"
            "3. Sort vertices inside each component and sort components lexicographically.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def two_edge_connected_components(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[List[int]]]:\n"
            '    """Partition undirected multigraph into 2-edge-connected components and count bridges."""\n'
            "    if n == 0:\n"
            "        return 0, []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        adj[u].append((v, eid))\n"
            "        adj[v].append((u, eid))\n"
            "    disc = [-1] * n\n"
            "    low = [0] * n\n"
            "    is_bridge: Set[int] = set()\n"
            "    timer = 0\n"
            "    def dfs(u: int, peid: int) -> None:\n"
            "        nonlocal timer\n"
            "        disc[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        for v, eid in adj[u]:\n"
            "            if eid == peid:\n"
            "                continue\n"
            "            if disc[v] == -1:\n"
            "                dfs(v, eid)\n"
            "                low[u] = min(low[u], low[v])\n"
            "                if low[v] > disc[u]:\n"
            "                    is_bridge.add(eid)\n"
            "            else:\n"
            "                low[u] = min(low[u], disc[v])\n"
            "    for i in range(n):\n"
            "        if disc[i] == -1:\n"
            "            dfs(i, -1)\n"
            "    vis = [False] * n\n"
            "    comps: List[List[int]] = []\n"
            "    for i in range(n):\n"
            "        if vis[i]:\n"
            "            continue\n"
            "        stk = [i]\n"
            "        vis[i] = True\n"
            "        comp: List[int] = []\n"
            "        while stk:\n"
            "            u = stk.pop()\n"
            "            comp.append(u)\n"
            "            for v, eid in adj[u]:\n"
            "                if eid not in is_bridge and not vis[v]:\n"
            "                    vis[v] = True\n"
            "                    stk.append(v)\n"
            "        comps.append(sorted(comp))\n"
            "    comps.sort()\n"
            "    return len(is_bridge), comps\n"
        ),
    ),
    _mk_b6(
        "adv_graph_dijkstra_k_shortest_paths",
        "graphs",
        "medium",
        "K-Shortest Walk Lengths (`Eppstein` / Multi-Visit Dijkstra up to `K` Visits per Node)",
        "Given directed graph `(n, edges)` (`(u, v, w >= 0)`), `src`, `dst`, and `k >= 1`, return the `k` shortest walk costs (not necessarily simple, allowing repeated nodes/edges) from `src` to `dst` in non-decreasing order using count-bounded Dijkstra.",
        "k_shortest_walk_costs",
        "O(K * E log(K * V)) time and O(K * V) space",
        ["graphs", "k-shortest-paths", "dijkstra"],
        [
            "assert k_shortest_walk_costs(3, [(0, 1, 1), (1, 2, 2), (0, 2, 4)], 0, 2, 3) == [3, 4]",
            "assert k_shortest_walk_costs(2, [(0, 1, 2), (1, 0, 2)], 0, 1, 3) == [2, 6, 10]",
            "assert k_shortest_walk_costs(3, [(0, 1, 1)], 0, 2, 2) == []",
            "assert k_shortest_walk_costs(1, [], 0, 0, 2) == [0]",
            "assert k_shortest_walk_costs(2, [(0, 1, 5)], 0, 1, 0) == []",
        ],
        (
            "1. Maintain `pop_cnt[u]` counting how many times node `u` has been finalized from the min-heap.\n"
            "2. K-th shortest monotonic pop invariant: with non-negative weights, the `m`-th pop of any node `u` from the global min-heap is guaranteed to be its exact `m`-th shortest walk; stopping expansion once `pop_cnt[u] > k` prevents infinite cycle spinning while finding up to `k` shortest walks to `dst`!\n"
            "3. Guard `k <= 0` or unreachable `dst` returning `[]` or shorter list.\n"
            "4. Complexity: O(K * (V + E) log(K * V)) time."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def k_shortest_walk_costs(\n"
            "    n: int, edges: List[Tuple[int, int, int]], src: int, dst: int, k: int\n"
            ") -> List[int]:\n"
            '    """Find up to k shortest walk distances from src to dst via count-bounded Dijkstra."""\n'
            "    if k <= 0 or n == 0:\n"
            "        return []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "    cnt = [0] * n\n"
            "    pq: List[Tuple[int, int]] = [(0, src)]\n"
            "    ans: List[int] = []\n"
            "    while pq:\n"
            "        d, u = heapq.heappop(pq)\n"
            "        if cnt[u] >= k:\n"
            "            continue\n"
            "        cnt[u] += 1\n"
            "        if u == dst:\n"
            "            ans.append(d)\n"
            "            if len(ans) == k:\n"
            "                break\n"
            "        for v, w in adj[u]:\n"
            "            if cnt[v] < k:\n"
            "                heapq.heappush(pq, (d + w, v))\n"
            "    return ans\n"
        ),
    ),
    _mk_b6(
        "adv_graph_01_bfs_min_turns",
        "graphs",
        "medium",
        "0-1 BFS Deque Shortest Grid Path with Direction-Change Turn Cost",
        "Given an `R x C` binary grid (`0` = open, `1` = blocked), start `(0, 0)` facing any initial direction (`cost 0` for the first move), and goal `(R-1, C-1)`, find the minimum number of 90-degree direction turns required to reach the goal using 0-1 BFS (`deque.appendleft` for straight step cost `0`, `deque.append` for turn cost `1`), or `-1` if unreachable.",
        "min_turns_grid_01bfs",
        "O(R * C) 0-1 BFS time and O(R * C) state space",
        ["graphs", "01-bfs", "deque", "grid"],
        [
            "assert min_turns_grid_01bfs([[0, 0, 1], [1, 0, 0], [1, 1, 0]]) == 3",
            "assert min_turns_grid_01bfs([[0, 0, 0]]) == 0",
            "assert min_turns_grid_01bfs([[0, 1], [1, 0]]) == -1",
            "assert min_turns_grid_01bfs([[0]]) == 0",
            "assert min_turns_grid_01bfs([[1, 0], [0, 0]]) == -1",
        ],
        (
            "1. State space `(r, c, dir_idx)` captures current cell and incoming direction (`0..3`).\n"
            "2. 0-1 BFS deque invariant: continuing along `nd == d` has edge weight `0` and pushes to `appendleft`, whereas turning to `nd != d` has edge weight `1` and pushes to `append`, keeping the deque sorted with at most two distinct distance layers in strict `O(R * C)` time without a heap!\n"
            "3. Guard blocked start/end and single-cell grids cleanly.\n"
            "4. Complexity: O(R * C) time and O(R * C) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def min_turns_grid_01bfs(grid: List[List[int]]) -> int:\n"
            '    """Find minimum 90-degree turns from (0,0) to (R-1,C-1) via 0-1 BFS."""\n'
            "    if not grid or not grid[0] or grid[0][0] == 1 or grid[-1][-1] == 1:\n"
            "        return -1\n"
            "    r_n, c_n = len(grid), len(grid[0])\n"
            "    if r_n == 1 and c_n == 1:\n"
            "        return 0\n"
            "    dirs = [(-1, 0), (0, 1), (1, 0), (0, -1)]\n"
            "    inf = 10**9\n"
            "    dist = [[[inf] * 4 for _ in range(c_n)] for _ in range(r_n)]\n"
            "    dq: Deque[Tuple[int, int, int]] = deque()\n"
            "    for d in range(4):\n"
            "        dist[0][0][d] = 0\n"
            "        dq.append((0, 0, d))\n"
            "    while dq:\n"
            "        r, c, d = dq.popleft()\n"
            "        cur = dist[r][c][d]\n"
            "        if r == r_n - 1 and c == c_n - 1:\n"
            "            return cur\n"
            "        for nd, (dr, dc) in enumerate(dirs):\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < r_n and 0 <= nc < c_n and grid[nr][nc] == 0:\n"
            "                w = 0 if nd == d else 1\n"
            "                if cur + w < dist[nr][nc][nd]:\n"
            "                    dist[nr][nc][nd] = cur + w\n"
            "                    if w == 0:\n"
            "                        dq.appendleft((nr, nc, nd))\n"
            "                    else:\n"
            "                        dq.append((nr, nc, nd))\n"
            "    ans = min(dist[r_n - 1][c_n - 1])\n"
            "    return -1 if ans == inf else ans\n"
        ),
    ),
    _mk_b6(
        "adv_geom_sweep_rect_union_area",
        "geometry",
        "hard",
        "Coordinate-Compressed Line Sweep Union Area of Axis-Aligned Rectangles",
        "Given `rects: list[tuple[int, int, int, int]]` (`(x1, y1, x2, y2)` with `x1 <= x2, y1 <= y2`), compute exact total covered geometric area in `O(N^2)` / `O(N log N)` using x-event sweep + y-coordinate-compressed segment tree with active cover count.",
        "rect_union_area_exact",
        "O(N log N) sweep + segment tree and O(N) space",
        ["geometry", "sweep-line", "segment-tree", "rectangle-union"],
        [
            "assert rect_union_area_exact([(0, 0, 2, 2), (1, 1, 3, 3)]) == 7",
            "assert rect_union_area_exact([(0, 0, 10, 10), (2, 2, 5, 5)]) == 100",
            "assert rect_union_area_exact([]) == 0",
            "assert rect_union_area_exact([(0, 0, 0, 5), (1, 1, 4, 1)]) == 0",
            "assert rect_union_area_exact([(0, 0, 2, 2), (2, 0, 4, 2)]) == 8",
        ],
        (
            "1. Extract unique sorted `y` breakpoints and sort vertical sweep events `(x, delta, y1, y2)`.\n"
            "2. No-pushdown cover-count segment tree invariant: because full `[y1, y2]` updates always cancel cleanly in pairs `(x1, +1)` and `(x2, -1)`, each segment tree node needs ONLY `cnt[idx]` and `covered_len[idx]` updated solely from `cnt[idx] > 0` else `covered_len[2*idx] + covered_len[2*idx+1]` without ever needing lazy pushdown!\n"
            "3. Accumulate `active_y_len * (cur_x - prev_x)` across x slabs.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def rect_union_area_exact(rects: List[Tuple[int, int, int, int]]) -> int:\n"
            '    """Compute exact union area of rectangles in O(N log N) via sweep line + segtree."""\n'
            "    valid = [(x1, y1, x2, y2) for x1, y1, x2, y2 in rects if x1 < x2 and y1 < y2]\n"
            "    if not valid:\n"
            "        return 0\n"
            "    ys = sorted({y for _, y1, _, y2 in valid for y in (y1, y2)})\n"
            "    y_idx = {y: i for i, y in enumerate(ys)}\n"
            "    m = len(ys) - 1\n"
            "    events: List[Tuple[int, int, int, int]] = []\n"
            "    for x1, y1, x2, y2 in valid:\n"
            "        events.append((x1, 1, y_idx[y1], y_idx[y2]))\n"
            "        events.append((x2, -1, y_idx[y1], y_idx[y2]))\n"
            "    events.sort()\n"
            "    cnt = [0] * (4 * m)\n"
            "    cov = [0] * (4 * m)\n"
            "    def update(idx: int, l: int, r: int, ql: int, qr: int, d: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            cnt[idx] += d\n"
            "        else:\n"
            "            mid = (l + r) >> 1\n"
            "            if ql < mid:\n"
            "                update(idx * 2, l, mid, ql, qr, d)\n"
            "            if qr > mid:\n"
            "                update(idx * 2 + 1, mid, r, ql, qr, d)\n"
            "        if cnt[idx] > 0:\n"
            "            cov[idx] = ys[r] - ys[l]\n"
            "        elif r - l == 1:\n"
            "            cov[idx] = 0\n"
            "        else:\n"
            "            cov[idx] = cov[idx * 2] + cov[idx * 2 + 1]\n"
            "    area = 0\n"
            "    prev_x = events[0][0]\n"
            "    for x, d, yl, yr in events:\n"
            "        area += cov[1] * (x - prev_x)\n"
            "        update(1, 0, m, yl, yr, d)\n"
            "        prev_x = x\n"
            "    return area\n"
        ),
    ),
    _mk_b6(
        "adv_geom_closest_pair_nlogn",
        "geometry",
        "medium",
        "Divide-and-Conquer `O(N log N)` Closest Pair of 2D Points",
        "Given `points: list[tuple[float, float]]` (`len >= 2`), find the minimum Euclidean distance between any distinct pair `i != j` in `O(N log N)` using x-sorted divide-and-conquer + 7-neighbor vertical strip pruning, rounded to 5 decimal places.",
        "closest_pair_dist",
        "O(N log N) divide-and-conquer and O(N) space",
        ["geometry", "closest-pair", "divide-and-conquer"],
        [
            "assert closest_pair_dist([(0.0, 0.0), (3.0, 4.0), (1.0, 1.0), (10.0, 10.0)]) == round(2.0**0.5, 5)",
            "assert closest_pair_dist([(2.0, 3.0), (2.0, 3.0), (5.0, 5.0)]) == 0.0",
            "assert closest_pair_dist([(0.0, 0.0), (5.0, 0.0)]) == 5.0",
            "assert closest_pair_dist([(0.0, 0.0), (10.0, 0.0), (10.0, 0.1)]) == 0.1",
            "assert closest_pair_dist([(1.0, 2.0)]) == 0.0",
        ],
        (
            "1. Sort points by `x` ascending and recursively split into `[lo, mid)` and `[mid, hi)`.\n"
            "2. Strip-packing geometric invariant: given `d2 = min(left_d2, right_d2)`, sort strip candidates within `|x - mid_x|^2 < d2` by `y` (or maintain y-sorted slice); by geometric box packing, checking forward only while `(p_j.y - p_i.y)^2 < d2` inspects at most `7` successors per point, guaranteeing `O(N log N)`!\n"
            "3. Handle coincident duplicate points (`0.0`) and `< 2` points cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n"
            "Pt = Tuple[float, float]\n\n\n"
            "def closest_pair_dist(points: List[Pt]) -> float:\n"
            '    """Compute minimum Euclidean pair distance via O(N log N) divide-and-conquer."""\n'
            "    if len(points) < 2:\n"
            "        return 0.0\n"
            "    px = sorted(points)\n"
            "    def solve(arr_x: List[Pt]) -> Tuple[float, List[Pt]]:\n"
            "        n = len(arr_x)\n"
            "        if n <= 3:\n"
            "            best = math.inf\n"
            "            for i in range(n):\n"
            "                for j in range(i + 1, n):\n"
            "                    d2 = (arr_x[i][0] - arr_x[j][0]) ** 2 + (arr_x[i][1] - arr_x[j][1]) ** 2\n"
            "                    if d2 < best:\n"
            "                        best = d2\n"
            "            return best, sorted(arr_x, key=lambda p: p[1])\n"
            "        mid = n >> 1\n"
            "        mid_x = arr_x[mid][0]\n"
            "        dl, ly = solve(arr_x[:mid])\n"
            "        dr, ry = solve(arr_x[mid:])\n"
            "        d2 = min(dl, dr)\n"
            "        merged: List[Pt] = []\n"
            "        i = j = 0\n"
            "        while i < len(ly) and j < len(ry):\n"
            "            if ly[i][1] <= ry[j][1]:\n"
            "                merged.append(ly[i]); i += 1\n"
            "            else:\n"
            "                merged.append(ry[j]); j += 1\n"
            "        merged.extend(ly[i:]); merged.extend(ry[j:])\n"
            "        strip = [p for p in merged if (p[0] - mid_x) ** 2 < d2]\n"
            "        for idx, p in enumerate(strip):\n"
            "            for nxt in range(idx + 1, len(strip)):\n"
            "                dy = strip[nxt][1] - p[1]\n"
            "                if dy * dy >= d2:\n"
            "                    break\n"
            "                cand = (strip[nxt][0] - p[0]) ** 2 + dy * dy\n"
            "                if cand < d2:\n"
            "                    d2 = cand\n"
            "        return d2, merged\n"
            "    best_d2, _ = solve(px)\n"
            "    return round(math.sqrt(best_d2), 5)\n"
        ),
    ),
    _mk_b6(
        "adv_dp_knapsack_bounded_monotone",
        "dynamic_programming",
        "medium",
        "Bounded 0/K Knapsack via Binary-Splitting Items in `O(W * sum log count_i)`",
        "Given knapsack capacity `W` and item types `[(weight, value, max_count)]`, compute exact maximum achievable value using binary power bundling `(1, 2, 4, ..., rem)` converted to 0/1 knapsack in `O(W * sum(log2(max_count)))`.",
        "bounded_knapsack_max",
        "O(W * sum log count) DP and O(W) space",
        ["dynamic-programming", "knapsack", "binary-splitting"],
        [
            "assert bounded_knapsack_max(10, [(3, 4, 2), (4, 5, 3)]) == 13",
            "assert bounded_knapsack_max(0, [(1, 10, 5)]) == 0",
            "assert bounded_knapsack_max(10, []) == 0",
            "assert bounded_knapsack_max(7, [(2, 3, 10)]) == 9",
            "assert bounded_knapsack_max(5, [(6, 100, 3)]) == 0",
        ],
        (
            "1. Decompose each item's `count` greedily into powers of two `1, 2, 4, ...` plus remainder so every integer `0 .. count` has a unique subset representation.\n"
            "2. 0/1 backward-capacity invariant: iterating capacity `w` descending from `W` down to `bw` ensures each split bundle contributes at most once per DP pass while collapsing `O(W * sum(count))` down to `O(W * sum(log count))`!\n"
            "3. Guard zero capacity or oversized items cleanly.\n"
            "4. Complexity: O(W * sum log count) time and O(W) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bounded_knapsack_max(cap: int, items: List[Tuple[int, int, int]]) -> int:\n"
            '    """Solve bounded knapsack via binary-splitting item counts into O(log count) 0/1 bundles."""\n'
            "    if cap <= 0 or not items:\n"
            "        return 0\n"
            "    dp = [0] * (cap + 1)\n"
            "    for w, v, cnt in items:\n"
            "        if w <= 0 or cnt <= 0:\n"
            "            continue\n"
            "        k = 1\n"
            "        rem = min(cnt, cap // w)\n"
            "        while rem > 0:\n"
            "            take = k if k <= rem else rem\n"
            "            bw, bv = take * w, take * v\n"
            "            for c in range(cap, bw - 1, -1):\n"
            "                cand = dp[c - bw] + bv\n"
            "                if cand > dp[c]:\n"
            "                    dp[c] = cand\n"
            "            rem -= take\n"
            "            k <<= 1\n"
            "    return dp[cap]\n"
        ),
    ),
    _mk_b6(
        "adv_dp_digit_sum_divisible",
        "dynamic_programming",
        "medium",
        "Digit DP Counting Numbers in `[L, R]` Whose Digit Sum Is Divisible by `K`",
        "Count integers `x` in `[L, R]` (`0 <= L <= R <= 10^18`) such that the decimal sum of digits of `x` is divisible by `k >= 1`, using memoized digit DP `f(pos, tight, mod_k)` over `count(R) - count(L - 1)`.",
        "count_digit_sum_div_k",
        "O(digits * K * 10) memoized DP and O(digits * K) space",
        ["dynamic-programming", "digit-dp", "combinatorics"],
        [
            "assert count_digit_sum_div_k(1, 20, 3) == 6",
            "assert count_digit_sum_div_k(0, 0, 5) == 1",
            "assert count_digit_sum_div_k(10, 99, 9) == 10",
            "assert count_digit_sum_div_k(100, 50, 2) == 0",
            "assert count_digit_sum_div_k(1, 1000, 1) == 1000",
        ],
        (
            "1. Compute `prefix(R) - prefix(L - 1)` where `prefix(n)` counts `0 <= x <= n` (returning `0` for `n < 0`).\n"
            "2. Prefix-bound DP invariant: `dfs(pos, mod, tight)` tracks current digit index, `digit_sum % k`, and whether prefix still matches `str(n)` upper bound; cache `(pos, mod)` ONLY when `tight == False` so non-tight suffixes generalize cleanly across queries!\n"
            "3. Handle `L == 0` (`0 % k == 0` counts as 1) and inverted intervals (`L > R -> 0`) cleanly.\n"
            "4. Complexity: O(digits * K * 10) time and O(digits * K) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "def count_digit_sum_div_k(lo: int, hi: int, k: int) -> int:\n"
            '    """Count integers in [lo, hi] whose digit sum is divisible by k via Digit DP."""\n'
            "    if lo > hi or k <= 0:\n"
            "        return 0\n"
            "    def solve(n: int) -> int:\n"
            "        if n < 0:\n"
            "            return 0\n"
            "        s = str(n)\n"
            "        memo: Dict[Tuple[int, int], int] = {}\n"
            "        def dfs(pos: int, mod: int, tight: bool) -> int:\n"
            "            if pos == len(s):\n"
            "                return 1 if mod == 0 else 0\n"
            "            if not tight and (pos, mod) in memo:\n"
            "                return memo[(pos, mod)]\n"
            "            lim = int(s[pos]) if tight else 9\n"
            "            ans = 0\n"
            "            for d in range(lim + 1):\n"
            "                ans += dfs(pos + 1, (mod + d) % k, tight and d == lim)\n"
            "            if not tight:\n"
            "                memo[(pos, mod)] = ans\n"
            "            return ans\n"
            "        return dfs(0, 0, True)\n"
            "    return solve(hi) - solve(lo - 1)\n"
        ),
    ),
    _mk_b6(
        "adv_dp_bitmask_min_set_cover_cost",
        "dynamic_programming",
        "medium",
        "Bitmask Set-Cover Minimum Total Cost Across Weighted Subsets",
        "Given universe size `n <= 18` (`0..n-1`) and weighted subsets `[(mask, cost)]` (where bit `i` in `mask` indicates element `i` covered), find minimum total cost to cover all `n` bits `(1 << n) - 1`, or `-1` if impossible.",
        "min_weighted_set_cover",
        "O(M * 2^N) bitmask DP and O(2^N) space",
        ["dynamic-programming", "bitmask", "set-cover"],
        [
            "assert min_weighted_set_cover(3, [(0b011, 5), (0b110, 4), (0b101, 6)]) == 9",
            "assert min_weighted_set_cover(3, [(0b001, 2), (0b010, 3)]) == -1",
            "assert min_weighted_set_cover(0, []) == 0",
            "assert min_weighted_set_cover(2, [(0b11, 7), (0b01, 2), (0b10, 2)]) == 4",
            "assert min_weighted_set_cover(4, [(0b1111, 10)]) == 10",
        ],
        (
            "1. Initialize `dp[0] = 0` and `dp[1..full] = INF` (`full = (1 << n) - 1`).\n"
            "2. Monotonic mask-union invariant: iterating every reachable `mask` and candidate subset `(sm, cost)` updates `dp[mask | sm] = min(dp[mask | sm], dp[mask] + cost)` because `mask | sm >= mask` always progresses forward across bitmasks without cycles!\n"
            "3. Guard `n == 0` returning `0` and unreachable `dp[full] == INF` returning `-1`.\n"
            "4. Complexity: O(|subsets| * 2^N) time and O(2^N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def min_weighted_set_cover(n: int, subsets: List[Tuple[int, int]]) -> int:\n"
            '    """Compute minimum weighted cost covering all n bits via bitmask subset DP."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    full = (1 << n) - 1\n"
            "    inf = 10**18\n"
            "    dp = [inf] * (full + 1)\n"
            "    dp[0] = 0\n"
            "    for mask in range(full + 1):\n"
            "        cur = dp[mask]\n"
            "        if cur == inf:\n"
            "            continue\n"
            "        for sm, cost in subsets:\n"
            "            nxt = mask | sm\n"
            "            if cur + cost < dp[nxt]:\n"
            "                dp[nxt] = cur + cost\n"
            "    return -1 if dp[full] == inf else dp[full]\n"
        ),
    ),
    _mk_b6(
        "adv_nt_matrix_exp_kitamasa_fib",
        "number_theory",
        "medium",
        "Matrix Exponentiation `k`-Term Linear Recurrence Solver (`mod 10^9 + 7`)",
        "Given linear recurrence `a_n = sum_{j=0}^{k-1} c_j * a_{n-1-j} (mod P)` with initial terms `init = [a_0, ..., a_{k-1}]` and coefficients `coeff = [c_0, ..., c_{k-1}]`, compute `a_n mod P` for huge `n` (up to `10^18`) in `O(k^3 log n)` via companion matrix binary exponentiation.",
        "linear_recurrence_nth",
        "O(k^3 log N) matrix power and O(k^2) space",
        ["number-theory", "matrix-exponentiation", "linear-recurrence"],
        [
            "assert linear_recurrence_nth([0, 1], [1, 1], 10, 1000000007) == 55",
            "assert linear_recurrence_nth([1, 1, 2], [1, 1, 1], 6, 1000000007) == 24",
            "assert linear_recurrence_nth([3, 7], [2, 1], 0, 1000000007) == 3",
            "assert linear_recurrence_nth([3, 7], [2, 1], 1, 1000000007) == 7",
            "assert linear_recurrence_nth([1], [3], 5, 100) == 43",
        ],
        (
            "1. Return `init[n] % mod` immediately when `n < k`.\n"
            "2. Companion-matrix shift invariant: construct `k x k` matrix `M` with first row `[c_0, c_1, ..., c_{k-1}]` and subdiagonal ones `M[i][i-1] = 1`; raising `M^(n - k + 1)` via binary squaring maps state vector `[a_{k-1}, ..., a_0]^T` directly to `a_n` in `O(k^3 log n)`!\n"
            "3. Handle `k == 1` scalar powers cleanly inside the uniform `k x k` matrix loop.\n"
            "4. Complexity: O(k^3 log n) time and O(k^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def linear_recurrence_nth(\n"
            "    init: List[int], coeff: List[int], n: int, mod: int = 1000000007\n"
            ") -> int:\n"
            '    """Compute nth term of k-order linear recurrence mod P in O(k^3 log n)."""\n'
            "    k = len(init)\n"
            "    if n < k:\n"
            "        return init[n] % mod\n"
            "    def mul(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:\n"
            "        res = [[0] * k for _ in range(k)]\n"
            "        for i in range(k):\n"
            "            for p in range(k):\n"
            "                if a[i][p] == 0:\n"
            "                    continue\n"
            "                aip = a[i][p]\n"
            "                for j in range(k):\n"
            "                    res[i][j] = (res[i][j] + aip * b[p][j]) % mod\n"
            "        return res\n"
            "    m = [[0] * k for _ in range(k)]\n"
            "    m[0] = [c % mod for c in coeff]\n"
            "    for i in range(1, k):\n"
            "        m[i][i - 1] = 1\n"
            "    res = [[1 if i == j else 0 for j in range(k)] for i in range(k)]\n"
            "    exp = n - k + 1\n"
            "    while exp > 0:\n"
            "        if exp & 1:\n"
            "            res = mul(res, m)\n"
            "        m = mul(m, m)\n"
            "        exp >>= 1\n"
            "    state = [init[k - 1 - i] % mod for i in range(k)]\n"
            "    return sum(res[0][j] * state[j] for j in range(k)) % mod\n"
        ),
    ),
    _mk_b6(
        "adv_nt_pollard_miller_divisors",
        "number_theory",
        "medium",
        "Deterministic 64-Bit Miller-Rabin Primality & Euler Phi via Trial/Pollard Factorization",
        "Implement deterministic 64-bit Miller-Rabin primality test (`bases = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]`) and Pollard-rho integer factorization returning sorted prime factor powers `[(prime, exp)]` for integers `n >= 1`.",
        "prime_factorize_64",
        "O(n^{1/4}) Pollard-rho expected time and O(log n) space",
        ["number-theory", "miller-rabin", "pollard-rho", "factorization"],
        [
            "assert prime_factorize_64(360) == [(2, 3), (3, 2), (5, 1)]",
            "assert prime_factorize_64(998244353 * 1000000007) == [(998244353, 1), (1000000007, 1)]",
            "assert prime_factorize_64(1) == []",
            "assert prime_factorize_64(2) == [(2, 1)]",
            "assert prime_factorize_64(10000000019) == [(10000000019, 1)]",
        ],
        (
            "1. Factor out small primes and check deterministic Miller-Rabin using the first `12` prime bases (provably exact up to `2^64`!).\n"
            "2. Pollard-rho Brent cycle invariant: iterate `f(x) = (x*x + c) mod n` taking batched `gcd` every `128` steps to find a non-trivial factor quickly and recurse cleanly on both halves!\n"
            "3. Aggregate prime factor multiplicities sorted ascending.\n"
            "4. Complexity: O(N^{1/4}) expected time and O(log N) space."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "import random\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def _is_prime_64(n: int) -> bool:\n"
            "    if n < 2:\n"
            "        return False\n"
            "    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)\n"
            "    for p in small:\n"
            "        if n == p:\n"
            "            return True\n"
            "        if n % p == 0:\n"
            "            return False\n"
            "    d, s = n - 1, 0\n"
            "    while d % 2 == 0:\n"
            "        d //= 2\n"
            "        s += 1\n"
            "    for a in small:\n"
            "        if a >= n:\n"
            "            break\n"
            "        x = pow(a, d, n)\n"
            "        if x == 1 or x == n - 1:\n"
            "            continue\n"
            "        for _ in range(s - 1):\n"
            "            x = (x * x) % n\n"
            "            if x == n - 1:\n"
            "                break\n"
            "        else:\n"
            "            return False\n"
            "    return True\n\n\n"
            "def prime_factorize_64(n: int) -> List[Tuple[int, int]]:\n"
            '    """Factorize integer up to 64+ bits deterministically via Miller-Rabin + Pollard-rho."""\n'
            "    if n <= 1:\n"
            "        return []\n"
            "    rng = random.Random(1337)\n"
            "    counts: Dict[int, int] = Counter()\n"
            "    def pollard(m: int) -> int:\n"
            "        if m % 2 == 0:\n"
            "            return 2\n"
            "        while True:\n"
            "            c = rng.randrange(1, m)\n"
            "            x = y = rng.randrange(2, m)\n"
            "            d = 1\n"
            "            while d == 1:\n"
            "                x = (x * x + c) % m\n"
            "                y = (y * y + c) % m\n"
            "                y = (y * y + c) % m\n"
            "                d = math.gcd(abs(x - y), m)\n"
            "            if d < m:\n"
            "                return d\n"
            "    stk = [n]\n"
            "    while stk:\n"
            "        cur = stk.pop()\n"
            "        if cur == 1:\n"
            "            continue\n"
            "        if _is_prime_64(cur):\n"
            "            counts[cur] += 1\n"
            "            continue\n"
            "        f = pollard(cur)\n"
            "        stk.append(f)\n"
            "        stk.append(cur // f)\n"
            "    return sorted(counts.items())\n"
        ),
    ),
    _mk_b6(
        "adv_graph_floyd_minimax_edge",
        "graphs",
        "easy",
        "All-Pairs Minimax Bottleneck Path (`min over paths of max edge weight`) via Floyd-Warshall",
        "Given undirected weighted graph `(n, edges)` (`(u, v, w)`), compute for every pair `(u, v)` the minimum possible maximum-edge weight along any path from `u` to `v` (`0` for `u == v`, `None` if disconnected) in `O(N^3)`.",
        "all_pairs_minimax_bottleneck",
        "O(N^3) Floyd-Warshall tropical semiring and O(N^2) space",
        ["graphs", "floyd-warshall", "minimax", "bottleneck-path"],
        [
            "m = all_pairs_minimax_bottleneck(4, [(0, 1, 5), (1, 3, 2), (0, 2, 3), (2, 3, 4)]); assert m[0][3] == 4 and m[0][1] == 4",
            "m = all_pairs_minimax_bottleneck(3, [(0, 1, 7)]); assert m[0][2] is None and m[1][0] == 7 and m[2][2] == 0",
            "assert all_pairs_minimax_bottleneck(0, []) == []",
            "assert all_pairs_minimax_bottleneck(1, []) == [[0]]",
            "m = all_pairs_minimax_bottleneck(2, [(0, 1, 10), (0, 1, 3)]); assert m[0][1] == 3",
        ],
        (
            "1. Initialize `dist[i][i] = 0` and `dist[u][v] = min(dist[u][v], w)` across parallel edges.\n"
            "2. Tropical `(min, max)` semiring invariant: replacing `dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])` with `min(dist[i][j], max(dist[i][k], dist[k][j]))` preserves optimal substructure across intermediate vertices `k` to yield exact minimax bottleneck weights!\n"
            "3. Convert remaining `INF` cells to `None`.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def all_pairs_minimax_bottleneck(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> List[List[Optional[int]]]:\n"
            '    """Compute all-pairs minimum bottleneck path weight via (min, max) Floyd-Warshall."""\n'
            "    if n == 0:\n"
            "        return []\n"
            "    inf = 10**18\n"
            "    d = [[inf] * n for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        d[i][i] = 0\n"
            "    for u, v, w in edges:\n"
            "        if w < d[u][v]:\n"
            "            d[u][v] = w\n"
            "        if w < d[v][u]:\n"
            "            d[v][u] = w\n"
            "    for k in range(n):\n"
            "        for i in range(n):\n"
            "            if d[i][k] == inf:\n"
            "                continue\n"
            "            dik = d[i][k]\n"
            "            for j in range(n):\n"
            "                cand = dik if dik > d[k][j] else d[k][j]\n"
            "                if cand < d[i][j]:\n"
            "                    d[i][j] = cand\n"
            "    return [[None if v == inf else v for v in row] for row in d]\n"
        ),
    ),
    _mk_b6(
        "adv_tree_binary_lifting_kth_on_path",
        "trees",
        "medium",
        "Binary-Lifting Tree LCA & Exact `m`-th Node Along Path `u -> v` Query",
        "Given rooted tree `(n, edges)` (`0` root), preprocess `O(N log N)` binary-lifting ancestors and answer `kth_on_tree_path(n, edges, u, v, m)` returning the `0`-indexed `m`-th vertex along the unique simple path from `u` to `v` (`-1` if `m > path_edges`).",
        "kth_on_tree_path",
        "O(N log N) preprocess + O(log N) query",
        ["trees", "lca", "binary-lifting", "path-indexing"],
        [
            "edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5)]\nassert [kth_on_tree_path(6, edges, 3, 5, m) for m in range(5)] == [3, 1, 0, 2, 5]",
            "assert kth_on_tree_path(6, [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5)], 3, 5, 5) == -1",
            "assert kth_on_tree_path(1, [], 0, 0, 0) == 0",
            "assert kth_on_tree_path(3, [(0, 1), (1, 2)], 2, 0, 1) == 1",
            "assert kth_on_tree_path(3, [(0, 1), (1, 2)], 2, 2, 0) == 2",
        ],
        (
            "1. Precompute `depth[u]` and `up[u][k]` jumps via BFS from root `0`.\n"
            "2. Path split invariant: locate `l = lca(u, v)` with ascending jump distance `du = depth[u] - depth[l]` and descending distance `dv = depth[v] - depth[l]`; if `m <= du`, jump `m` steps up from `u`, else if `m <= du + dv`, jump `(du + dv - m)` steps up from `v`!\n"
            "3. Guard out-of-bounds `m` returning `-1`.\n"
            "4. Complexity: O(N log N) build and O(log N) query."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Tuple\n\n\n"
            "def kth_on_tree_path(\n"
            "    n: int, edges: List[Tuple[int, int]], u: int, v: int, m: int\n"
            ") -> int:\n"
            '    """Return 0-indexed mth vertex on unique tree path u -> v via binary-lifting LCA."""\n'
            "    if m < 0 or n <= 0:\n"
            "        return -1\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for a, b in edges:\n"
            "        adj[a].append(b)\n"
            "        adj[b].append(a)\n"
            "    log = max(1, n.bit_length())\n"
            "    up = [[-1] * log for _ in range(n)]\n"
            "    depth = [0] * n\n"
            "    vis = [False] * n\n"
            "    vis[0] = True\n"
            "    q = deque([0])\n"
            "    while q:\n"
            "        cur = q.popleft()\n"
            "        for nxt in adj[cur]:\n"
            "            if not vis[nxt]:\n"
            "                vis[nxt] = True\n"
            "                depth[nxt] = depth[cur] + 1\n"
            "                up[nxt][0] = cur\n"
            "                q.append(nxt)\n"
            "    for k in range(1, log):\n"
            "        for i in range(n):\n"
            "            if up[i][k - 1] != -1:\n"
            "                up[i][k] = up[up[i][k - 1]][k - 1]\n"
            "    def jump(node: int, steps: int) -> int:\n"
            "        for k in range(log):\n"
            "            if (steps >> k) & 1:\n"
            "                node = up[node][k]\n"
            "        return node\n"
            "    a, b = u, v\n"
            "    if depth[a] < depth[b]:\n"
            "        a, b = b, a\n"
            "    a = jump(a, depth[a] - depth[b])\n"
            "    if a != b:\n"
            "        for k in range(log - 1, -1, -1):\n"
            "            if up[a][k] != up[b][k]:\n"
            "                a, b = up[a][k], up[b][k]\n"
            "        lca = up[a][0]\n"
            "    else:\n"
            "        lca = a\n"
            "    du = depth[u] - depth[lca]\n"
            "    dv = depth[v] - depth[lca]\n"
            "    if m > du + dv:\n"
            "        return -1\n"
            "    if m <= du:\n"
            "        return jump(u, m)\n"
            "    return jump(v, du + dv - m)\n"
        ),
    ),
    _mk_b6(
        "adv_bit_xor_basis_kth_elem",
        "bitwise",
        "hard",
        "Gaussian XOR Linear Basis `k`-th Smallest Subset XOR Query (`k >= 1`)",
        "Insert `nums: list[int]` into a diagonalized RREF XOR basis (`O(B^2)` elimination so higher basis bits never conflict with lower basis pivots!), then return the `1`-indexed `k`-th smallest achievable subset XOR (including `0` when empty subset allowed) or `-1` if `k > 2^rank`.",
        "kth_smallest_subset_xor",
        "O(N*B + B^2) RREF basis and O(B) query",
        ["bitwise", "xor-basis", "gaussian-elimination", "kth-query"],
        [
            "assert [kth_smallest_subset_xor([1, 2, 3], k) for k in range(1, 6)] == [0, 1, 2, 3, -1]",
            "assert kth_smallest_subset_xor([5, 10], 4) == 15 and kth_smallest_subset_xor([5, 10], 1) == 0",
            "assert kth_smallest_subset_xor([], 1) == 0 and kth_smallest_subset_xor([], 2) == -1",
            "assert kth_smallest_subset_xor([0, 0, 4], 2) == 4 and kth_smallest_subset_xor([0, 0, 4], 3) == -1",
            "assert kth_smallest_subset_xor([8, 4, 2, 1], 16) == 15",
        ],
        (
            "1. Insert each element top-down from MSB bit `30..0` into `basis[b]`.\n"
            "2. Diagonalized RREF basis invariant: eliminating lower basis bits from higher basis pivots (`if basis[i] & (1 << j): basis[i] ^= basis[j]` for all `i > j`) guarantees that sorting the `r` non-zero pivots ascending lets bit `i` of `(k - 1)` toggle pivot `i` directly in exact lexicographic numerical order!\n"
            "3. Guard `k <= 0` or `k > (1 << len(pivots))` returning `-1`.\n"
            "4. Complexity: O(N * B + B^2) time and O(B) space."
        ),
        (
            "from typing import List\n\n\n"
            "def kth_smallest_subset_xor(nums: List[int], k: int) -> int:\n"
            '    """Return 1-indexed kth smallest distinct subset XOR (including 0) via RREF XOR basis."""\n'
            "    if k <= 0:\n"
            "        return -1\n"
            "    basis = [0] * 32\n"
            "    for x in nums:\n"
            "        v = x\n"
            "        for b in range(31, -1, -1):\n"
            "            if not (v & (1 << b)):\n"
            "                continue\n"
            "            if basis[b] == 0:\n"
            "                basis[b] = v\n"
            "                break\n"
            "            v ^= basis[b]\n"
            "    for i in range(32):\n"
            "        if basis[i] == 0:\n"
            "            continue\n"
            "        for j in range(i + 1, 32):\n"
            "            if basis[j] & (1 << i):\n"
            "                basis[j] ^= basis[i]\n"
            "    pivots = [b for b in basis if b != 0]\n"
            "    if k > (1 << len(pivots)):\n"
            "        return -1\n"
            "    idx = k - 1\n"
            "    ans = 0\n"
            "    for i, piv in enumerate(pivots):\n"
            "        if (idx >> i) & 1:\n"
            "            ans ^= piv\n"
            "    return ans\n"
        ),
    ),
    _mk_b6(
        "adv_bit_gray_code_nbit_pos",
        "bitwise",
        "easy",
        "N-Bit Binary-Reflected Gray Code Converter & Sequence Position Lookup",
        "Implement `gray_encode(x: int) -> int` (`x ^ (x >> 1)`) and inverse `gray_decode(g: int) -> int` returning index `0 <= x < 2^N` where `g` appears in the standard Gray code sequence.",
        "gray_decode",
        "O(log B) XOR-prefix inversion and O(1) space",
        ["bitwise", "gray-code", "inversion"],
        [
            "assert [gray_encode(i) for i in range(8)] == [0, 1, 3, 2, 6, 7, 5, 4]",
            "assert all(gray_decode(gray_encode(i)) == i for i in range(64))",
            "assert gray_decode(0) == 0",
            "assert gray_decode(gray_encode(123456789)) == 123456789",
            "assert all((gray_encode(i) ^ gray_encode(i + 1)).bit_count() == 1 for i in range(31))",
        ],
        (
            "1. Compute forward Gray code via single right-shift XOR `x ^ (x >> 1)`.\n"
            "2. Prefix-XOR parity inversion invariant: because `g_k = x_k ^ x_{k+1}`, recovering `x_k` equals the XOR of all bits of `g` at or above `k`, computed iteratively by `g ^= g >> 1; g >>= ...` (or doubling shifts `1, 2, 4, ...` for fixed widths)!\n"
            "3. Handle `0` cleanly.\n"
            "4. Complexity: O(bit_length) time and O(1) space."
        ),
        (
            "def gray_encode(x: int) -> int:\n"
            '    """Convert non-negative integer x to standard binary-reflected Gray code."""\n'
            "    return x ^ (x >> 1)\n\n\n"
            "def gray_decode(g: int) -> int:\n"
            '    """Invert standard Gray code back to its binary sequence index."""\n'
            "    x = g\n"
            "    shift = g >> 1\n"
            "    while shift:\n"
            "        x ^= shift\n"
            "        shift >>= 1\n"
            "    return x\n"
        ),
    ),
    _mk_b6(
        "adv_graph_dijkstra_state_fuel",
        "graphs",
        "medium",
        "State-Space Dijkstra with Battery/Fuel Cap & Refuel Node Multiplier",
        "Given weighted undirected graph `(n, edges)` (`(u, v, dist)`), `tank_cap: int`, `refuel_nodes: set[int]` (resetting fuel cleanly to `tank_cap` upon arrival), `src`, and `dst`, compute minimum total distance from `src` (starting with full tank `tank_cap`) to `dst` without ever letting remaining fuel drop `< 0`, or `-1` if unreachable.",
        "min_dist_with_refuel",
        "O((V * C + E * C) log(V * C)) state Dijkstra",
        ["graphs", "dijkstra", "state-space", "shortest-path"],
        [
            "assert min_dist_with_refuel(4, [(0, 1, 3), (1, 2, 3), (2, 3, 3)], 4, {1, 2}, 0, 3) == 9",
            "assert min_dist_with_refuel(4, [(0, 1, 3), (1, 2, 3), (2, 3, 3)], 4, set(), 0, 3) == -1",
            "assert min_dist_with_refuel(3, [(0, 1, 2), (1, 2, 4), (0, 2, 5)], 5, set(), 0, 2) == 5",
            "assert min_dist_with_refuel(2, [(0, 1, 6)], 5, {0, 1}, 0, 1) == -1",
            "assert min_dist_with_refuel(1, [], 3, set(), 0, 0) == 0",
        ],
        (
            "1. Track minimum distance per `(node, fuel_remaining)` state and also `best_fuel[node]` pruning strictly dominated states arriving later with LESS fuel.\n"
            "2. Fuel-dominance pruning invariant: in Dijkstra popped in non-decreasing distance order, if a node `u` was already settled at equal or smaller distance with `fuel >= cur_fuel`, any future visit with `<= fuel` is strictly dominated and skipped immediately!\n"
            "3. Reset `nf = tank_cap` when landing on `v in refuel_nodes`.\n"
            "4. Complexity: O(E * log(V * tank)) time."
        ),
        (
            "import heapq\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def min_dist_with_refuel(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    tank_cap: int,\n"
            "    refuel_nodes: Set[int],\n"
            "    src: int,\n"
            "    dst: int,\n"
            ") -> int:\n"
            '    """Find shortest src->dst path subject to bounded tank_cap and free refuel stations."""\n'
            "    if src == dst:\n"
            "        return 0\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "        adj[v].append((u, w))\n"
            "    best_fuel = [-1] * n\n"
            "    pq: List[Tuple[int, int, int]] = [(0, src, tank_cap)]\n"
            "    while pq:\n"
            "        d, u, fuel = heapq.heappop(pq)\n"
            "        if u == dst:\n"
            "            return d\n"
            "        if fuel <= best_fuel[u]:\n"
            "            continue\n"
            "        best_fuel[u] = fuel\n"
            "        for v, w in adj[u]:\n"
            "            if w > fuel:\n"
            "                continue\n"
            "            nf = tank_cap if v in refuel_nodes else (fuel - w)\n"
            "            if nf > best_fuel[v]:\n"
            "                heapq.heappush(pq, (d + w, v, nf))\n"
            "    return -1\n"
        ),
    ),
    _mk_b6(
        "adv_algo_boyer_moore_majority_k",
        "algorithms",
        "medium",
        "Misra-Gries / Extended Boyer-Moore Heavy Hitters (`> N // K` Frequency)",
        "Given `nums: list[int]` and integer `k >= 2`, find ALL elements occurring strictly more than `len(nums) // k` times in `O(N * k)` time and `O(k)` candidate memory (Misra-Gries streaming summary + exact verification pass!), returning sorted list.",
        "heavy_hitters_k",
        "O(N * k) two-pass streaming and O(k) space",
        ["algorithms", "misra-gries", "boyer-moore", "streaming"],
        [
            "assert heavy_hitters_k([3, 2, 3], 3) == [3]",
            "assert heavy_hitters_k([1, 2, 1, 3, 1, 2, 2], 3) == [1, 2]",
            "assert heavy_hitters_k([1, 2, 3, 4], 4) == []",
            "assert heavy_hitters_k([], 3) == []",
            "assert heavy_hitters_k([7], 2) == [7]",
        ],
        (
            "1. Pass 1 maintains a dictionary of at most `k - 1` `(val -> count)` slots; on unseen `x`, if `< k - 1` slots used insert `(x, 1)`, else decrement every counter by `1` deleting zeros!\n"
            "2. Pigeonhole cancellation invariant: decrementing `k` distinct elements simultaneously (the `k-1` stored plus incoming `x`) eliminates at most `N // k` groups of `k`, guaranteeing EVERY true `> N // k` heavy hitter survives into the final `k - 1` candidates!\n"
            "3. Pass 2 verifies exact frequencies across the `<= k - 1` survivors and sorts output.\n"
            "4. Complexity: O(N * k) time and O(k) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def heavy_hitters_k(nums: List[int], k: int) -> List[int]:\n"
            '    """Find all elements appearing > N // k times using O(k)-space Misra-Gries."""\n'
            "    if not nums or k < 2:\n"
            "        return []\n"
            "    cands: Dict[int, int] = {}\n"
            "    for x in nums:\n"
            "        if x in cands:\n"
            "            cands[x] += 1\n"
            "        elif len(cands) < k - 1:\n"
            "            cands[x] = 1\n"
            "        else:\n"
            "            for key in list(cands.keys()):\n"
            "                cands[key] -= 1\n"
            "                if cands[key] == 0:\n"
            "                    del cands[key]\n"
            "    thresh = len(nums) // k\n"
            "    real_counts = {key: 0 for key in cands}\n"
            "    for x in nums:\n"
            "        if x in real_counts:\n"
            "            real_counts[x] += 1\n"
            "    return sorted(key for key, c in real_counts.items() if c > thresh)\n"
        ),
    ),
    _mk_b6(
        "adv_algo_interval_merge_intersect",
        "intervals_greedy",
        "easy",
        "Two-Pointer Sorted Disjoint Interval-List Intersection & Gap Coverage",
        "Given two sorted, mutually disjoint closed interval lists `a: list[tuple[int, int]]` and `b: list[tuple[int, int]]`, return `(intersections, uncovered_span_length_inside_union)` over `[min_start, max_end]` in `O(|a| + |b|)`.",
        "interval_list_intersect_and_gaps",
        "O(|A| + |B|) linear sweep and O(|A| + |B|) space",
        ["intervals", "two-pointers", "sweep-line"],
        [
            "assert interval_list_intersect_and_gaps([(0, 2), (5, 10)], [(1, 5), (8, 12)]) == ([(1, 2), (5, 5), (8, 10)], 0)",
            "assert interval_list_intersect_and_gaps([(0, 2), (6, 8)], [(1, 3)]) == ([(1, 2)], 3)",
            "assert interval_list_intersect_and_gaps([], [(1, 4)]) == ([], 0)",
            "assert interval_list_intersect_and_gaps([(1, 2)], [(3, 4)]) == ([], 1)",
            "assert interval_list_intersect_and_gaps([], []) == ([], 0)",
        ],
        (
            "1. Compute two-pointer intersections `[max(a[i][0], b[j][0]), min(a[i][1], b[j][1])]` advancing whichever interval ends earlier.\n"
            "2. Gap coverage invariant: merge `(a + b)` sorted by start time to compute exact total covered union length inside `[min_start, max_end]`, yielding exact internal uncovered gap `(max_end - min_start) - covered_union_len` cleanly without double counting overlaps!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O((|A| + |B|) log(|A| + |B|)) time."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def interval_list_intersect_and_gaps(\n"
            "    a: List[Tuple[int, int]], b: List[Tuple[int, int]]\n"
            ") -> Tuple[List[Tuple[int, int]], int]:\n"
            '    """Compute closed interval intersections and uncovered gap span across union bounds."""\n'
            "    inter: List[Tuple[int, int]] = []\n"
            "    i = j = 0\n"
            "    while i < len(a) and j < len(b):\n"
            "        lo = max(a[i][0], b[j][0])\n"
            "        hi = min(a[i][1], b[j][1])\n"
            "        if lo <= hi:\n"
            "            inter.append((lo, hi))\n"
            "        if a[i][1] < b[j][1]:\n"
            "            i += 1\n"
            "        else:\n"
            "            j += 1\n"
            "    merged_in = sorted(a + b)\n"
            "    if not merged_in:\n"
            "        return inter, 0\n"
            "    cs, ce = merged_in[0]\n"
            "    gaps = 0\n"
            "    for s, e in merged_in[1:]:\n"
            "        if s > ce:\n"
            "            gaps += s - ce\n"
            "            cs, ce = s, e\n"
            "        elif e > ce:\n"
            "            ce = e\n"
            "    return inter, gaps\n"
        ),
    ),
    _mk_b6(
        "adv_algo_kway_heap_merge_dedup",
        "heap_scheduling",
        "easy",
        "K-Way Sorted Iterator Lazy Min-Heap Merger with Deduplication",
        "Merge `k` already-sorted ascending integer lists `streams: list[list[int]]` into a single deduplicated strictly ascending list using a `O(N log K)` min-heap.",
        "merge_k_sorted_dedup",
        "O(N log K) min-heap merge and O(K + N) space",
        ["heap", "k-way-merge", "deduplication"],
        [
            "assert merge_k_sorted_dedup([[1, 3, 5], [2, 3, 6], [], [1, 7]]) == [1, 2, 3, 5, 6, 7]",
            "assert merge_k_sorted_dedup([]) == []",
            "assert merge_k_sorted_dedup([[], []]) == []",
            "assert merge_k_sorted_dedup([[4, 4, 4]]) == [4]",
            "assert merge_k_sorted_dedup([[-5, 0], [-5, -1]]) == [-5, -1, 0]",
        ],
        (
            "1. Seed min-heap with `(stream[0], stream_idx, 0)` for every non-empty stream.\n"
            "2. Strict-dedup heap invariant: pop smallest `(val, sid, pos)`, push next element `(streams[sid][pos+1], sid, pos+1)` if available, and append `val` to output ONLY when `not out or out[-1] != val`!\n"
            "3. Handle empty streams and negative numbers cleanly.\n"
            "4. Complexity: O(N log K) time and O(K + N) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def merge_k_sorted_dedup(streams: List[List[int]]) -> List[int]:\n"
            '    """Merge k sorted integer lists into one strictly ascending deduplicated list."""\n'
            "    pq: List[Tuple[int, int, int]] = []\n"
            "    for sid, st in enumerate(streams):\n"
            "        if st:\n"
            "            heapq.heappush(pq, (st[0], sid, 0))\n"
            "    out: List[int] = []\n"
            "    while pq:\n"
            "        val, sid, pos = heapq.heappop(pq)\n"
            "        if not out or out[-1] != val:\n"
            "            out.append(val)\n"
            "        nxt = pos + 1\n"
            "        if nxt < len(streams[sid]):\n"
            "            heapq.heappush(pq, (streams[sid][nxt], sid, nxt))\n"
            "    return out\n"
        ),
    ),
    _mk_b6(
        "adv_algo_median_two_sorted_odd_even",
        "binary_search",
        "hard",
        "O(log(min(M, N))) Exact Median of Two Sorted Arrays via Partition Cut Binary Search",
        "Find the exact median (`float`) of two sorted arrays `a` and `b` (at least one non-empty) in `O(log(min(len(a), len(b))))` time without merging!",
        "median_sorted_arrays_exact",
        "O(log(min(M, N))) binary search and O(1) space",
        ["binary-search", "median", "partition"],
        [
            "assert median_sorted_arrays_exact([1, 3], [2]) == 2.0",
            "assert median_sorted_arrays_exact([1, 2], [3, 4]) == 2.5",
            "assert median_sorted_arrays_exact([], [5, 7, 9]) == 7.0",
            "assert median_sorted_arrays_exact([10], []) == 10.0",
            "assert median_sorted_arrays_exact([-5, 3, 6, 12, 15], [-12, -10, -6, -3, 4, 10]) == 3.0",
        ],
        (
            "1. Always binary-search on the shorter array `a` (`len(a) <= len(b)`) so cut `j = half - i` always stays in bounds `[0, len(b)]`.\n"
            "2. Cross-boundary partition invariant: half size `half = (m + n + 1) // 2` places median at `max(a_left, b_left)` for odd total or average with `min(a_right, b_right)` for even total whenever `a_left <= b_right and b_left <= a_right`, using `-inf`/`+inf` sentinels at array boundaries!\n"
            "3. Handle empty single array cleanly.\n"
            "4. Complexity: O(log(min(M, N))) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def median_sorted_arrays_exact(a: List[int], b: List[int]) -> float:\n"
            '    """Find median of two sorted arrays in O(log(min(M, N))) via partition binary search."""\n'
            "    if len(a) > len(b):\n"
            "        a, b = b, a\n"
            "    m, n = len(a), len(b)\n"
            "    half = (m + n + 1) >> 1\n"
            "    lo, hi = 0, m\n"
            "    while lo <= hi:\n"
            "        i = (lo + hi) >> 1\n"
            "        j = half - i\n"
            "        al = -math.inf if i == 0 else float(a[i - 1])\n"
            "        ar = math.inf if i == m else float(a[i])\n"
            "        bl = -math.inf if j == 0 else float(b[j - 1])\n"
            "        br = math.inf if j == n else float(b[j])\n"
            "        if al <= br and bl <= ar:\n"
            "            if (m + n) & 1:\n"
            "                return max(al, bl)\n"
            "            return (max(al, bl) + min(ar, br)) * 0.5\n"
            "        if al > br:\n"
            "            hi = i - 1\n"
            "        else:\n"
            "            lo = i + 1\n"
            "    raise ValueError('arrays not sorted')\n"
        ),
    ),
    _mk_b6(
        "adv_graph_stoer_wagner_global_cut",
        "graphs",
        "hard",
        "Stoer-Wagner Global Undirected Minimum Cut (`O(V^3)`)",
        "Given weighted undirected graph `(n, edges)` (`(u, v, w >= 0)`), compute the exact global minimum cut weight across ALL non-trivial partitions `(S, V\\S)` using Stoer-Wagner maximum adjacency search contractions (`0` if already disconnected or `n < 2`).",
        "stoer_wagner_min_cut",
        "O(V^3) maximum adjacency phases and O(V^2) space",
        ["graphs", "stoer-wagner", "min-cut", "global-cut"],
        [
            "assert stoer_wagner_min_cut(4, [(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 0, 1), (0, 2, 2)]) == 5",
            "assert stoer_wagner_min_cut(4, [(0, 1, 5), (2, 3, 5)]) == 0",
            "assert stoer_wagner_min_cut(2, [(0, 1, 9)]) == 9",
            "assert stoer_wagner_min_cut(3, [(0, 1, 1), (1, 2, 1), (0, 2, 1)]) == 2",
            "assert stoer_wagner_min_cut(1, []) == 0",
        ],
        (
            "1. Maintain dense symmetric `n x n` weight matrix across active vertices.\n"
            "2. Stoer-Wagner max-adjacency invariant: each phase greedily appends the unadded vertex with maximum connectivity `w_sum` to the growing set `A`; the cut separating the VERY LAST added vertex `t` from the rest of the graph is provably a minimum `s-t` cut for `(prev_s, t)`, allowing `s` and `t` to contract cleanly for the next phase!\n"
            "3. Track global minimum across all `n - 1` phases.\n"
            "4. Complexity: O(V^3) time and O(V^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def stoer_wagner_min_cut(n: int, edges: List[Tuple[int, int, int]]) -> int:\n"
            '    """Compute exact global minimum cut weight of undirected weighted graph via Stoer-Wagner."""\n'
            "    if n < 2:\n"
            "        return 0\n"
            "    g = [[0] * n for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        if u != v:\n"
            "            g[u][v] += w\n"
            "            g[v][u] += w\n"
            "    nodes = list(range(n))\n"
            "    best = 10**18\n"
            "    while len(nodes) > 1:\n"
            "        m = len(nodes)\n"
            "        added = [False] * m\n"
            "        wsum = [0] * m\n"
            "        prev = -1\n"
            "        for step in range(m):\n"
            "            sel = max((i for i in range(m) if not added[i]), key=lambda i: wsum[i])\n"
            "            added[sel] = True\n"
            "            if step == m - 1:\n"
            "                best = min(best, wsum[sel])\n"
            "                u_s, u_t = nodes[prev], nodes[sel]\n"
            "                for k in nodes:\n"
            "                    g[u_s][k] += g[u_t][k]\n"
            "                    g[k][u_s] += g[k][u_t]\n"
            "                nodes.pop(sel)\n"
            "                break\n"
            "            prev = sel\n"
            "            nu = nodes[sel]\n"
            "            for i in range(m):\n"
            "                if not added[i]:\n"
            "                    wsum[i] += g[nu][nodes[i]]\n"
            "    return best\n"
        ),
    ),
    _mk_b6(
        "adv_tree_euler_subtree_fenwick",
        "trees",
        "medium",
        "Euler Tour Subtree-Range Fenwick Point-Update & Subtree-Sum Engine",
        "Preprocess rooted tree `(n, edges, values)` (`0` root) into `[tin[u], tout[u]]` Euler intervals over a Fenwick tree supporting `add_node(u, delta)` and `subtree_sum(u) -> int` in `O(log N)`.",
        "EulerSubtreeTree",
        "O(N) build and O(log N) update/subtree query",
        ["trees", "euler-tour", "fenwick-tree", "subtree-sum"],
        [
            "et = EulerSubtreeTree(5, [(0, 1), (0, 2), (1, 3), (1, 4)], [1, 2, 3, 4, 5]); assert et.subtree_sum(1) == 11 and et.subtree_sum(0) == 15",
            "et = EulerSubtreeTree(5, [(0, 1), (0, 2), (1, 3), (1, 4)], [1, 2, 3, 4, 5]); et.add_node(4, 10); assert et.subtree_sum(1) == 21 and et.subtree_sum(2) == 3",
            "et = EulerSubtreeTree(1, [], [9]); et.add_node(0, -4); assert et.subtree_sum(0) == 5",
            "et = EulerSubtreeTree(3, [(0, 1), (1, 2)], [10, 20, 30]); assert et.subtree_sum(2) == 30 and et.subtree_sum(1) == 50",
            "et = EulerSubtreeTree(2, [(0, 1)], [0, 0]); et.add_node(1, 7); assert et.subtree_sum(0) == 7",
        ],
        (
            "1. Run iterative/recursive DFS from root `0` assigning entry time `tin[u]` and exit time `tout[u]`.\n"
            "2. Subtree contiguity invariant: every descendant of `u` enters and exits strictly inside `[tin[u], tout[u]]`, mapping every subtree sum directly onto a single Fenwick prefix difference `bit_sum(tout[u]) - bit_sum(tin[u] - 1)` in `O(log N)`!\n"
            "3. Update node `u` in `O(log N)` at `tin[u]`.\n"
            "4. Complexity: O(N) build and O(log N) per operation."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class EulerSubtreeTree:\n"
            '    """Euler Tour + Fenwick Tree for O(log N) node updates and subtree sums."""\n\n'
            "    def __init__(self, n: int, edges: List[Tuple[int, int]], values: List[int]) -> None:\n"
            "        self.n = n\n"
            "        adj: List[List[int]] = [[] for _ in range(n)]\n"
            "        for u, v in edges:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n"
            "        self.tin = [0] * n\n"
            "        self.tout = [0] * n\n"
            "        t = 0\n"
            "        stk: List[Tuple[int, int, int]] = [(0, -1, 0)]\n"
            "        while stk:\n"
            "            u, p, state = stk.pop()\n"
            "            if state == 0:\n"
            "                t += 1\n"
            "                self.tin[u] = t\n"
            "                stk.append((u, p, 1))\n"
            "                for v in reversed(adj[u]):\n"
            "                    if v != p:\n"
            "                        stk.append((v, u, 0))\n"
            "            else:\n"
            "                self.tout[u] = t\n"
            "        self.bit = [0] * (n + 1)\n"
            "        for i, val in enumerate(values):\n"
            "            self.add_node(i, val)\n\n"
            "    def add_node(self, u: int, delta: int) -> None:\n"
            "        i = self.tin[u]\n"
            "        while i <= self.n:\n"
            "            self.bit[i] += delta\n"
            "            i += i & -i\n\n"
            "    def _prefix(self, i: int) -> int:\n"
            "        s = 0\n"
            "        while i > 0:\n"
            "            s += self.bit[i]\n"
            "            i -= i & -i\n"
            "        return s\n\n"
            "    def subtree_sum(self, u: int) -> int:\n"
            "        return self._prefix(self.tout[u]) - self._prefix(self.tin[u] - 1)\n"
        ),
    ),
    _mk_b6(
        "adv_tree_reroot_max_edge_dist",
        "trees",
        "hard",
        "Tree Rerooting DP: Maximum Distance From Every Vertex (`Eccentricity` in `O(N)`)",
        "Given weighted tree `(n, edges)` (`(u, v, w >= 0)`), compute `ecc[u]` = maximum distance from vertex `u` to any other vertex in `O(N)` time using two-pass top-down / bottom-up rerooting DP!",
        "all_node_eccentricities",
        "O(N) two-pass tree rerooting DP and O(N) space",
        ["trees", "rerooting-dp", "eccentricity", "diameter"],
        [
            "assert all_node_eccentricities(4, [(0, 1, 2), (1, 2, 3), (1, 3, 4)]) == [6, 4, 7, 7]",
            "assert all_node_eccentricities(3, [(0, 1, 5), (1, 2, 5)]) == [10, 5, 10]",
            "assert all_node_eccentricities(1, []) == [0]",
            "assert all_node_eccentricities(2, [(0, 1, 7)]) == [7, 7]",
            "assert all_node_eccentricities(5, [(0, 1, 1), (0, 2, 2), (0, 3, 3), (0, 4, 4)]) == [4, 5, 6, 7, 7]",
        ],
        (
            "1. Pass 1 (post-order) stores top-2 deepest distinct-branch downward paths `(best1[u], best_child[u], best2[u])` inside `u`'s subtree.\n"
            "2. Rerooting parent-branch exclusion invariant: when propagating upward path `up_dist` to child `v`, exclude `v`'s own subtree by taking `best2[u]` if `v == best_child[u]` else `best1[u]`, combined with `up_dist[u]` plus edge `(u, v, w)` so `ecc[v] = max(best1[v], up_dist[v])` in exact `O(N)`!\n"
            "3. Handle single-node trees returning `[0]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def all_node_eccentricities(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> List[int]:\n"
            '    """Compute maximum tree distance from every vertex in O(N) via rerooting DP."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "        adj[v].append((u, w))\n"
            "    d1 = [0] * n\n"
            "    d2 = [0] * n\n"
            "    ch1 = [-1] * n\n"
            "    par = [-1] * n\n"
            "    order: List[int] = []\n"
            "    stk = [0]\n"
            "    pw = [0] * n\n"
            "    while stk:\n"
            "        u = stk.pop()\n"
            "        order.append(u)\n"
            "        for v, w in adj[u]:\n"
            "            if v != par[u]:\n"
            "                par[v] = u\n"
            "                pw[v] = w\n"
            "                stk.append(v)\n"
            "    for u in reversed(order):\n"
            "        for v, w in adj[u]:\n"
            "            if v == par[u]:\n"
            "                continue\n"
            "            cand = d1[v] + w\n"
            "            if cand > d1[u]:\n"
            "                d2[u] = d1[u]\n"
            "                d1[u] = cand\n"
            "                ch1[u] = v\n"
            "            elif cand > d2[u]:\n"
            "                d2[u] = cand\n"
            "    up = [0] * n\n"
            "    for u in order:\n"
            "        for v, w in adj[u]:\n"
            "            if v == par[u]:\n"
            "                continue\n"
            "            best_down_other = d2[u] if v == ch1[u] else d1[u]\n"
            "            up[v] = w + max(up[u], best_down_other)\n"
            "    return [max(d1[i], up[i]) for i in range(n)]\n"
        ),
    ),
    _mk_b6(
        "adv_dp_tree_max_indep_weighted",
        "trees",
        "easy",
        "Tree Maximum-Weight Independent Set DP (House Robber on General Trees)",
        "Given weighted tree `(n, edges, weights)` (`0 <= i < n`), compute the maximum sum of weights of a vertex subset containing NO two adjacent vertices.",
        "tree_max_weight_independent_set",
        "O(N) iterative bottom-up tree DP and O(N) space",
        ["trees", "dp", "independent-set"],
        [
            "assert tree_max_weight_independent_set(4, [(0, 1), (0, 2), (1, 3)], [3, 10, 2, 1]) == 12",
            "assert tree_max_weight_independent_set(5, [(0, 1), (0, 2), (0, 3), (0, 4)], [5, 2, 2, 2, 2]) == 8",
            "assert tree_max_weight_independent_set(1, [], [7]) == 7",
            "assert tree_max_weight_independent_set(1, [], [-5]) == 0",
            "assert tree_max_weight_independent_set(0, [], []) == 0",
        ],
        (
            "1. Traverse tree root-to-leaf to build topological post-order.\n"
            "2. Two-state subtree DP invariant: compute `take[u] = weights[u] + sum(skip[v])` (selecting `u` forces children skipped) and `skip[u] = sum(max(take[v], skip[v]))` (skipping `u` leaves every child free to choose its optimum), clamping negative-weight roots with `max(0, ...)` cleanly!\n"
            "3. Return `max(take[0], skip[0])`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def tree_max_weight_independent_set(\n"
            "    n: int, edges: List[Tuple[int, int]], weights: List[int]\n"
            ") -> int:\n"
            '    """Compute maximum-weight independent set on a general tree in O(N) iterative DP."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "    par = [-1] * n\n"
            "    order: List[int] = []\n"
            "    stk = [0]\n"
            "    while stk:\n"
            "        u = stk.pop()\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if v != par[u]:\n"
            "                par[v] = u\n"
            "                stk.append(v)\n"
            "    take = list(weights)\n"
            "    skip = [0] * n\n"
            "    for u in reversed(order):\n"
            "        for v in adj[u]:\n"
            "            if v == par[u]:\n"
            "                continue\n"
            "            take[u] += skip[v]\n"
            "            skip[u] += max(take[v], skip[v])\n"
            "    return max(0, take[0], skip[0])\n"
        ),
    ),
    _mk_b6(
        "adv_graph_toposort_dag_longest",
        "graphs",
        "easy",
        "Weighted DAG Longest Path & Critical-Chain Node Sequence Reconstruction",
        "Given weighted DAG `(n, edges)` (`(u, v, w)`), compute `(longest_total_weight, path_nodes)` across ANY starting and ending node via Kahn topological DP (`0` and single-node path if no positive edges exist).",
        "dag_longest_weighted_path",
        "O(V + E) Kahn topological DP and O(V + E) space",
        ["graphs", "dag", "longest-path", "topological-sort"],
        [
            "w, p = dag_longest_weighted_path(4, [(0, 1, 3), (0, 2, 2), (1, 3, 5), (2, 3, 7)]); assert w == 9 and p == [0, 2, 3]",
            "assert dag_longest_weighted_path(3, []) == (0, [0])",
            "assert dag_longest_weighted_path(0, []) == (0, [])",
            "w, p = dag_longest_weighted_path(3, [(0, 1, 10), (1, 2, -2)]); assert w == 10 and p == [0, 1]",
            "w, p = dag_longest_weighted_path(2, [(0, 1, 4)]); assert w == 4 and p == [0, 1]",
        ],
        (
            "1. Compute in-degrees and run Kahn BFS topological queue over zero-in-degree nodes.\n"
            "2. Multi-source topological DP invariant: initialize `dp[u] = 0` and `prev[u] = -1` for every vertex so paths may start anywhere (`dp[v] = max(dp[v], dp[u] + w)`), relaxing outgoing edges in strict topological order and picking global `argmax(dp)`!\n"
            "3. Backtrack `prev` pointers to return the exact critical path.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Tuple\n\n\n"
            "def dag_longest_weighted_path(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Find longest weighted path in a DAG and reconstruct node sequence."""\n'
            "    if n <= 0:\n"
            "        return 0, []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    ind = [0] * n\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "        ind[v] += 1\n"
            "    q = deque(i for i in range(n) if ind[i] == 0)\n"
            "    dp = [0] * n\n"
            "    prev = [-1] * n\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v, w in adj[u]:\n"
            "            if dp[u] + w > dp[v]:\n"
            "                dp[v] = dp[u] + w\n"
            "                prev[v] = u\n"
            "            ind[v] -= 1\n"
            "            if ind[v] == 0:\n"
            "                q.append(v)\n"
            "    end = max(range(n), key=lambda i: (dp[i], -i))\n"
            "    path: List[int] = []\n"
            "    cur = end\n"
            "    while cur != -1:\n"
            "        path.append(cur)\n"
            "        cur = prev[cur]\n"
            "    path.reverse()\n"
            "    return dp[end], path\n"
        ),
    ),
    _mk_b6(
        "adv_geom_point_in_poly_raycast",
        "geometry",
        "medium",
        "Robust Integer Point-in-Polygon Classifier (`'BOUNDARY'`, `'INSIDE'`, `'OUTSIDE'`)",
        "Given simple polygon vertices `poly: list[tuple[int, int]]` and query point `(px, py)`, classify exact containment returning `'BOUNDARY'` if on any edge/vertex, else `'INSIDE'` or `'OUTSIDE'` using exact integer winding / ray-casting without floating-point precision loss.",
        "classify_point_polygon",
        "O(V) exact integer orientation pass and O(1) space",
        ["geometry", "point-in-polygon", "winding-number", "exact-predicates"],
        [
            "sq = [(0, 0), (4, 0), (4, 4), (0, 4)]\nassert classify_point_polygon(sq, (2, 2)) == 'INSIDE' and classify_point_polygon(sq, (0, 2)) == 'BOUNDARY' and classify_point_polygon(sq, (5, 2)) == 'OUTSIDE'",
            "lshape = [(0, 0), (4, 0), (4, 2), (2, 2), (2, 4), (0, 4)]\nassert classify_point_polygon(lshape, (3, 3)) == 'OUTSIDE' and classify_point_polygon(lshape, (1, 3)) == 'INSIDE'",
            "assert classify_point_polygon([(0, 0), (4, 0), (2, 4)], (2, 4)) == 'BOUNDARY'",
            "assert classify_point_polygon([], (0, 0)) == 'OUTSIDE'",
            "assert classify_point_polygon([(0, 0), (4, 0), (2, 4)], (2, 0)) == 'BOUNDARY'",
        ],
        (
            "1. First test every edge `(ax, ay) -> (bx, by)` for collinear zero cross product AND bounding-box overlap to classify `'BOUNDARY'` cleanly.\n"
            "2. Exact half-open winding-number invariant: count upward crossings `(ay <= py < by)` with positive `cross(a, b, p) > 0` (`+1`) and downward crossings `(by <= py < ay)` with `cross(a, b, p) < 0` (`-1`) using pure integer multiplication (`cross` vs `(py - ay) * ...`) so horizontal edges or grazing vertices NEVER double-count or suffer float division rounding!\n"
            "3. Non-zero winding indicates `'INSIDE'`.\n"
            "4. Complexity: O(V) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "PtI = Tuple[int, int]\n\n\n"
            "def classify_point_polygon(poly: List[PtI], pt: PtI) -> str:\n"
            '    """Classify integer point wrt simple polygon using exact boundary + winding check."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return 'OUTSIDE'\n"
            "    px, py = pt\n"
            "    winding = 0\n"
            "    for i in range(n):\n"
            "        ax, ay = poly[i]\n"
            "        bx, by = poly[(i + 1) % n]\n"
            "        cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)\n"
            "        if cross == 0 and min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by):\n"
            "            return 'BOUNDARY'\n"
            "        if ay <= py:\n"
            "            if by > py and cross > 0:\n"
            "                winding += 1\n"
            "        else:\n"
            "            if by <= py and cross < 0:\n"
            "                winding -= 1\n"
            "    return 'INSIDE' if winding != 0 else 'OUTSIDE'\n"
        ),
    ),
]
