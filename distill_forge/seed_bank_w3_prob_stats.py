"""Wave-3 Deep Expansion: Probabilistic Data Structures & Statistical Estimation (32 unique tasks)."""

from __future__ import annotations

from typing import Any


def _mk_ps(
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


W3_PROB_STATS_SEEDS: list[dict[str, Any]] = [
    _mk_ps(
        "w3_prob_cms_conservative_update",
        "storage_engines",
        "medium",
        "Count-Min Sketch with Conservative Update (Estan-Varghese Overestimation Reduction)",
        "Implement `ConservativeCMS(depth: int, width: int)` using SHA-256 salted row hashes where `add(key: str, count: int = 1)` computes current `cur_min = min(table[r][idx_r])` FIRST and updates `table[r][idx_r] = max(table[r][idx_r], cur_min + count)` (conservative update cutting collision inflation!), plus `query(key: str) -> int`.",
        "ConservativeCMS",
        "O(depth) add/query and O(depth * width) space",
        ["probabilistic", "count-min-sketch", "conservative-update", "streaming"],
        [
            "cms = ConservativeCMS(4, 64); cms.add('hot', 10); cms.add('cold', 1); assert cms.query('hot') == 10 and 1 <= cms.query('cold') <= 2",
            "cms = ConservativeCMS(4, 32); [cms.add(f'k{i}', 1) for i in range(50)]; assert cms.query('hot_missing') <= 15 and cms.query('k0') >= 1",
            "cms = ConservativeCMS(3, 16); assert cms.query('absent') == 0",
            "cms = ConservativeCMS(4, 8); cms.add('a', 5); cms.add('a', 3); assert cms.query('a') == 8",
            "ok = False\ntry:\n    ConservativeCMS(4, 8).add('a', -1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Pre-allocate `depth x width` zero counters and hash each `(row, key)` via SHA-256 mod `width`.\n"
            "2. Conservative-update invariant: since `query(key)` already equals `cur_min = min_r table[r][h_r(key)]`, raising every hashed bucket ONLY up to `max(bucket, cur_min + count)` preserves the no-underestimation guarantee (`query(k) >= true_count(k)`) while blocking heavy hitters from over-inflating colliding cold counters!\n"
            "3. Guard negative increments with `ValueError`.\n"
            "4. Complexity: O(depth) per update/query and O(depth * width) space."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "class ConservativeCMS:\n"
            '    """Count-Min Sketch with Estan-Varghese conservative update."""\n\n'
            "    def __init__(self, depth: int = 4, width: int = 128) -> None:\n"
            "        self.d = max(1, depth)\n"
            "        self.w = max(1, width)\n"
            "        self.tbl: List[List[int]] = [[0] * self.w for _ in range(self.d)]\n\n"
            "    def _indices(self, key: str) -> List[int]:\n"
            "        kb = key.encode('utf-8')\n"
            "        return [int.from_bytes(hashlib.sha256(bytes([r]) + kb).digest()[:4], 'big') % self.w for r in range(self.d)]\n\n"
            "    def add(self, key: str, count: int = 1) -> None:\n"
            "        if count < 0:\n"
            "            raise ValueError('count must be non-negative')\n"
            "        idxs = self._indices(key)\n"
            "        cur = min(self.tbl[r][idxs[r]] for r in range(self.d))\n"
            "        tgt = cur + count\n"
            "        for r in range(self.d):\n"
            "            if self.tbl[r][idxs[r]] < tgt:\n"
            "                self.tbl[r][idxs[r]] = tgt\n\n"
            "    def query(self, key: str) -> int:\n"
            "        idxs = self._indices(key)\n"
            "        return min(self.tbl[r][idxs[r]] for r in range(self.d))\n"
        ),
    ),
    _mk_ps(
        "w3_prob_hyperloglog_bias_corr",
        "storage_engines",
        "hard",
        "HyperLogLog Cardinality Estimator with Small-Range Linear Counting Correction",
        "Implement `HyperLogLog(p: int = 10)` (`m = 1 << p` registers): `add(item: str)` hashes to 64 bits via SHA-256, uses top `p` bits as register index `j` and `1 + leading_zeros(lower 64-p bits)` as rank `rho`; `estimate() -> float` applies harmonic mean + Flajolet-Martin `alpha_m`, linear counting `m * ln(m / V)` when raw estimate `<= 2.5 * m` and empty registers `V > 0`!",
        "HyperLogLog",
        "O(1) add and O(2^p) register harmonic mean",
        ["probabilistic", "hyperloglog", "cardinality", "streaming"],
        [
            "h = HyperLogLog(10); [h.add(f'u-{i}') for i in range(5000)]; est = h.estimate(); assert 4500.0 <= est <= 5500.0",
            "h = HyperLogLog(10); [h.add('same') for _ in range(1000)]; assert 0.5 <= h.estimate() <= 2.0",
            "h = HyperLogLog(8); assert h.estimate() == 0.0",
            "h1 = HyperLogLog(10); h2 = HyperLogLog(10); [h1.add(f'a{i}') for i in range(100)]; [h2.add(f'b{i}') for i in range(100)]; h1.merge(h2); assert 170.0 <= h1.estimate() <= 230.0",
            "ok = False\ntry:\n    HyperLogLog(10).merge(HyperLogLog(8))\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Partition 64-bit SHA-256 digest into `p`-bit bucket `idx` and `(64 - p)`-bit value `w` computing `rho = (64 - p) - w.bit_length() + 1`.\n"
            "2. Small-cardinality linear counting invariant: raw HLL harmonic estimate `alpha_m * m^2 / sum(2^-M[j])` overestimates near zero, so switching to Balls-into-Bins Linear Counting `m * log(m / V)` whenever `E <= 2.5 * m` and zero-register count `V > 0` keeps small sets accurate down to 1 element!\n"
            "3. Support commutative `merge(other)` via elementwise `max`.\n"
            "4. Complexity: O(1) add and O(m) estimate."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "from typing import List\n\n\n"
            "class HyperLogLog:\n"
            '    """HyperLogLog distinct cardinality sketch with linear-counting small-range correction."""\n\n'
            "    def __init__(self, p: int = 10) -> None:\n"
            "        if not (4 <= p <= 16):\n"
            "            raise ValueError('precision p must be in 4..16')\n"
            "        self.p = p\n"
            "        self.m = 1 << p\n"
            "        self.regs: List[int] = [0] * self.m\n"
            "        if self.m == 16:\n"
            "            self.alpha = 0.673\n"
            "        elif self.m == 32:\n"
            "            self.alpha = 0.697\n"
            "        elif self.m == 64:\n"
            "            self.alpha = 0.709\n"
            "        else:\n"
            "            self.alpha = 0.7213 / (1.0 + 1.079 / self.m)\n\n"
            "    def add(self, item: str) -> None:\n"
            "        h = int.from_bytes(hashlib.sha256(item.encode('utf-8')).digest()[:8], 'big')\n"
            "        idx = h >> (64 - self.p)\n"
            "        rem_bits = 64 - self.p\n"
            "        w = h & ((1 << rem_bits) - 1)\n"
            "        rho = rem_bits + 1 if w == 0 else (rem_bits - w.bit_length() + 1)\n"
            "        if rho > self.regs[idx]:\n"
            "            self.regs[idx] = rho\n\n"
            "    def merge(self, other: 'HyperLogLog') -> None:\n"
            "        if self.p != other.p:\n"
            "            raise ValueError('precision mismatch')\n"
            "        for i in range(self.m):\n"
            "            if other.regs[i] > self.regs[i]:\n"
            "                self.regs[i] = other.regs[i]\n\n"
            "    def estimate(self) -> float:\n"
            "        z = sum(2.0 ** (-r) for r in self.regs)\n"
            "        raw = self.alpha * (self.m ** 2) / z\n"
            "        zeros = self.regs.count(0)\n"
            "        if raw <= 2.5 * self.m and zeros > 0:\n"
            "            return round(self.m * math.log(self.m / zeros), 2)\n"
            "        return round(raw, 2)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_tdigest_quantile_sketch",
        "ml_numerical",
        "hard",
        "TDigest-Style Bounded-Centroid Quantile Sketch (`add`, `merge_compress`, `quantile`)",
        "Implement centroid-compressed quantile sketch `TDigestLite(max_centroids: int = 40)`: insert `(mean, count=1)` pairs and compress sorted centroids greedily whenever `len > max_centroids` under quadratic K-size cap `4 * q * (1 - q) * total / max_centroids` (keeping extreme tails high-resolution!), answering `quantile(q)` via piecewise linear midpoint interpolation.",
        "TDigestLite",
        "O(C log C) periodic compression and O(C) query",
        ["probabilistic", "tdigest", "quantiles", "streaming"],
        [
            "td = TDigestLite(30)\nfor x in range(1, 1001):\n    td.add(float(x))\nassert abs(td.quantile(0.5) - 500.5) < 15.0 and abs(td.quantile(0.99) - 990.5) < 15.0",
            "td = TDigestLite(20); assert td.quantile(0.5) == 0.0",
            "td = TDigestLite(20); td.add(42.0); assert td.quantile(0.1) == 42.0 and td.quantile(0.9) == 42.0",
            "td = TDigestLite(20); td.add(10.0); td.add(20.0); assert td.quantile(0.0) == 10.0 and td.quantile(1.0) == 20.0",
            "td = TDigestLite(10); [td.add(float(i % 5)) for i in range(200)]; assert 0.0 <= td.quantile(0.95) <= 4.0",
        ],
        (
            "1. Buffer incoming `(val, 1.0)` points and trigger sort + greedy centroid merge once buffer exceeds `2 * max_centroids`.\n"
            "2. Scale-function tail precision invariant: bound merged centroid weight by `k_limit = max(1.0, 4 * n_total * q * (1 - q) / delta)` where `q` is cumulative normalized midpoint rank, making tail quantiles (`P99`, `P99.9`) keep tiny unit-weight clusters while compressing the center `q=0.5`!\n"
            "3. Interpolate linearly across centroid midpoints in `quantile(q)`.\n"
            "4. Complexity: O(C log C) amortized compression and O(C) query."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class TDigestLite:\n"
            '    """Bounded-centroid TDigest quantile sketch with extreme-tail resolution."""\n\n'
            "    def __init__(self, max_centroids: int = 40) -> None:\n"
            "        self.cap = max(8, max_centroids)\n"
            "        self.centroids: List[Tuple[float, float]] = []\n"
            "        self.total = 0.0\n"
            "        self.min_v = float('inf')\n"
            "        self.max_v = float('-inf')\n\n"
            "    def add(self, val: float, weight: float = 1.0) -> None:\n"
            "        self.centroids.append((float(val), float(weight)))\n"
            "        self.total += weight\n"
            "        if val < self.min_v: self.min_v = val\n"
            "        if val > self.max_v: self.max_v = val\n"
            "        if len(self.centroids) > self.cap * 2:\n"
            "            self.compress()\n\n"
            "    def compress(self) -> None:\n"
            "        if len(self.centroids) <= 1:\n"
            "            return\n"
            "        pts = sorted(self.centroids, key=lambda c: c[0])\n"
            "        out: List[Tuple[float, float]] = []\n"
            "        cur_m, cur_w = pts[0]\n"
            "        so_far = 0.0\n"
            "        for m, w in pts[1:]:\n"
            "            q = (so_far + cur_w * 0.5) / max(1.0, self.total)\n"
            "            limit = max(1.0, (4.0 * self.total * q * (1.0 - q)) / (self.cap * 0.5))\n"
            "            if cur_w + w <= limit:\n"
            "                tot_w = cur_w + w\n"
            "                cur_m = (cur_m * cur_w + m * w) / tot_w\n"
            "                cur_w = tot_w\n"
            "            else:\n"
            "                out.append((cur_m, cur_w))\n"
            "                so_far += cur_w\n"
            "                cur_m, cur_w = m, w\n"
            "        out.append((cur_m, cur_w))\n"
            "        self.centroids = out\n\n"
            "    def quantile(self, q: float) -> float:\n"
            "        if self.total <= 0.0:\n"
            "            return 0.0\n"
            "        self.compress()\n"
            "        if q <= 0.0:\n"
            "            return self.min_v\n"
            "        if q >= 1.0:\n"
            "            return self.max_v\n"
            "        if len(self.centroids) == 1:\n"
            "            return self.centroids[0][0]\n"
            "        idx_t = q * self.total\n"
            "        acc = 0.0\n"
            "        mids: List[Tuple[float, float]] = []\n"
            "        for m, w in self.centroids:\n"
            "            mids.append((acc + w * 0.5, m))\n"
            "            acc += w\n"
            "        if idx_t <= mids[0][0]:\n"
            "            return self.min_v + (mids[0][1] - self.min_v) * (idx_t / max(1e-9, mids[0][0]))\n"
            "        for i in range(len(mids) - 1):\n"
            "            p0, v0 = mids[i]\n"
            "            p1, v1 = mids[i + 1]\n"
            "            if idx_t <= p1:\n"
            "                t = (idx_t - p0) / max(1e-9, p1 - p0)\n"
            "                return round(v0 + t * (v1 - v0), 4)\n"
            "        p_last, v_last = mids[-1]\n"
            "        t = (idx_t - p_last) / max(1e-9, self.total - p_last)\n"
            "        return round(v_last + t * (self.max_v - v_last), 4)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_wilson_score_ci",
        "ml_numerical",
        "easy",
        "Wilson Score Binomial Confidence Interval (`lower`, `upper`, `center`) Without Small-N Collapse",
        "Compute the Wilson score interval `(lo, hi)` for `successes` out of `trials` at normal quantile `z` (`1.96` for 95% CI), returning `(round(lo, 5), round(hi, 5))` in `[0.0, 1.0]` without collapsing at `0%` or `100%` observed proportions (`(0, 0)` on `trials == 0`).",
        "wilson_confidence_interval",
        "O(1) closed-form Wilson score",
        ["statistics", "wilson-score", "confidence-interval", "ab-testing"],
        [
            "lo, hi = wilson_confidence_interval(5, 5, 1.96); assert 0.56 < lo < 0.60 and hi == 1.0",
            "lo, hi = wilson_confidence_interval(0, 10, 1.96); assert lo == 0.0 and 0.25 < hi < 0.30",
            "lo, hi = wilson_confidence_interval(500, 1000, 1.96); assert abs(lo - 0.469) < 0.002 and abs(hi - 0.531) < 0.002",
            "assert wilson_confidence_interval(0, 0, 1.96) == (0.0, 0.0)",
            "ok = False\ntry:\n    wilson_confidence_interval(6, 5, 1.96)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `0 <= successes <= trials`; return `(0.0, 0.0)` when `trials == 0`.\n"
            "2. Boundary-safe Wilson invariant: unlike Wald interval `p +/- z*sqrt(p(1-p)/n)` which collapses to `[1, 1]` on `5/5`, Wilson projects quadratic roots `((p + z^2/(2n)) +/- z*sqrt(p(1-p)/n + z^2/(4n^2))) / (1 + z^2/n)` keeping bounds strictly calibrated inside `[0, 1]` even at `0/n` or `n/n`!\n"
            "3. Clamp floating drift cleanly to `[0.0, 1.0]`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def wilson_confidence_interval(\n"
            "    successes: int, trials: int, z: float = 1.95996\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute Wilson score binomial confidence interval (lo, hi) avoiding 0/1 collapse."""\n'
            "    if trials < 0 or successes < 0 or successes > trials:\n"
            "        raise ValueError('invalid binomial counts')\n"
            "    if trials == 0:\n"
            "        return 0.0, 0.0\n"
            "    p = successes / trials\n"
            "    z2 = z * z\n"
            "    den = 1.0 + z2 / trials\n"
            "    center = (p + z2 / (2.0 * trials)) / den\n"
            "    rad = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * trials)) / trials)) / den\n"
            "    return round(max(0.0, center - rad), 5), round(min(1.0, center + rad), 5)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_reservoir_alg_l",
        "algorithms",
        "medium",
        "Vitter's Algorithm L `O(k * (1 + log(N/k)))` Geometric-Jump Reservoir Sampler",
        "Implement deterministic seeded Vitter's Algorithm L `reservoir_sample_alg_l(stream, k, seed=42)` drawing `k` uniformly random items from an iterator WITHOUT generating `O(N)` random numbers — jumping directly by geometric step `floor(log(u) / log(1 - W))` while updating `W *= exp(log(u)/k)`!",
        "reservoir_sample_alg_l",
        "O(k * (1 + log(N/k))) RNG draws and O(k) space",
        ["probabilistic", "reservoir-sampling", "algorithm-l", "streaming"],
        [
            "s1 = reservoir_sample_alg_l(range(1000), 10, seed=7); assert len(s1) == 10 and len(set(s1)) == 10 and all(0 <= x < 1000 for x in s1)",
            "assert reservoir_sample_alg_l(range(5), 10, seed=1) == [0, 1, 2, 3, 4]",
            "assert reservoir_sample_alg_l([], 5) == [] and reservoir_sample_alg_l(range(10), 0) == []",
            "cnt0 = sum(0 in reservoir_sample_alg_l(range(20), 5, seed=sd) for sd in range(400))\nassert 70 <= cnt0 <= 130",
            "assert reservoir_sample_alg_l([42], 1, seed=0) == [42]",
        ],
        (
            "1. Fill first `k` elements directly into `res`; return early if stream ends or `k <= 0`.\n"
            "2. Geometric skip invariant (Li 1994 Algorithm L): maintain `W = exp(log(rand()) / k)` and advance stream index `i += floor(log(rand()) / log(1 - W)) + 1` in ONE jump, replacing random slot `res[randrange(k)]` and shrinking `W *= exp(log(rand()) / k)` so total RNG calls drop from `N` to `O(k * log(N/k))` while preserving exact `k/N` inclusion probability!\n"
            "3. Guard `1 - W <= 0` safely.\n"
            "4. Complexity: O(N) iterator advance + O(k log(N/k)) RNG work and O(k) space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import Iterable, List, TypeVar\n\n"
            "T = TypeVar('T')\n\n\n"
            "def reservoir_sample_alg_l(\n"
            "    stream: Iterable[T], k: int, seed: int = 42\n"
            ") -> List[T]:\n"
            '    """Sample k uniform elements via Li Algorithm L geometric-jump reservoir sampling."""\n'
            "    if k <= 0:\n"
            "        return []\n"
            "    rng = random.Random(seed)\n"
            "    it = iter(stream)\n"
            "    res: List[T] = []\n"
            "    for _ in range(k):\n"
            "        try:\n"
            "            res.append(next(it))\n"
            "        except StopIteration:\n"
            "            return res\n"
            "    def u01() -> float:\n"
            "        return max(1e-12, rng.random())\n"
            "    w = math.exp(math.log(u01()) / k)\n"
            "    while True:\n"
            "        skip = int(math.log(u01()) / math.log(max(1e-15, 1.0 - w)))\n"
            "        try:\n"
            "            for _ in range(skip):\n"
            "                next(it)\n"
            "            item = next(it)\n"
            "        except StopIteration:\n"
            "            break\n"
            "        res[rng.randrange(k)] = item\n"
            "        w *= math.exp(math.log(u01()) / k)\n"
            "    return res\n"
        ),
    ),
    _mk_ps(
        "w3_prob_welford_skew_kurtosis",
        "ml_numerical",
        "easy",
        "Pebay / Welford Single-Pass Numerically Stable Mean, Variance, Skewness & Excess Kurtosis",
        "Implement `StreamingMoments` tracking `(n, mean, M2, M3, M4)` via Pebay's one-pass recurrence on `.push(x: float)` and returning `(mean, sample_var, skewness, excess_kurtosis)` rounded to 5 decimal places without storing the raw stream.",
        "StreamingMoments",
        "O(1) per sample and O(1) state",
        ["statistics", "welford", "pebay", "moments"],
        [
            "sm = StreamingMoments(); [sm.push(v) for v in [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]]\nmean, var, sk, ek = sm.summary()\nassert mean == 5.0 and abs(var - 32.0/7.0) < 1e-4 and abs(sk) < 1.0",
            "sm = StreamingMoments(); [sm.push(1.0) for _ in range(5)]; assert sm.summary() == (1.0, 0.0, 0.0, 0.0)",
            "assert StreamingMoments().summary() == (0.0, 0.0, 0.0, 0.0)",
            "sm = StreamingMoments(); sm.push(7.0); assert sm.summary() == (7.0, 0.0, 0.0, 0.0)",
            "sm = StreamingMoments(); [sm.push(v) for v in [1.0, 2.0, 3.0, 4.0, 100.0]]; assert sm.summary()[2] > 1.0",
        ],
        (
            "1. Store `n`, `mean`, and centered higher sums `M2, M3, M4` updated in-place per sample.\n"
            "2. Pebay centered-delta recurrence invariant: normalizing `delta = x - mean`, `delta_n = delta / n`, and updating `M4`, `M3`, `M2` in descending order from old `(M3, M2)` avoids catastrophic cancellation on huge offsets like `1e9 + [1, 2, 3]` in one `O(1)` pass!\n"
            "3. Guard `n < 2` / zero variance (`M2 == 0`) cleanly.\n"
            "4. Complexity: O(1) per push and O(1) state."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "class StreamingMoments:\n"
            '    """One-pass Pebay/Welford accumulator for mean, variance, skewness, and excess kurtosis."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.n = 0\n"
            "        self.mean = 0.0\n"
            "        self.m2 = 0.0\n"
            "        self.m3 = 0.0\n"
            "        self.m4 = 0.0\n\n"
            "    def push(self, x: float) -> None:\n"
            "        n1 = self.n\n"
            "        self.n += 1\n"
            "        n = self.n\n"
            "        delta = x - self.mean\n"
            "        delta_n = delta / n\n"
            "        delta_n2 = delta_n * delta_n\n"
            "        term1 = delta * delta_n * n1\n"
            "        self.mean += delta_n\n"
            "        self.m4 += term1 * delta_n2 * (n * n - 3 * n + 3) + 6.0 * delta_n2 * self.m2 - 4.0 * delta_n * self.m3\n"
            "        self.m3 += term1 * delta_n * (n - 2) - 3.0 * delta_n * self.m2\n"
            "        self.m2 += term1\n\n"
            "    def summary(self) -> Tuple[float, float, float, float]:\n"
            "        if self.n == 0:\n"
            "            return 0.0, 0.0, 0.0, 0.0\n"
            "        if self.n == 1 or self.m2 <= 1e-15:\n"
            "            return round(self.mean, 5), 0.0, 0.0, 0.0\n"
            "        var = self.m2 / (self.n - 1)\n"
            "        skew = (math.sqrt(self.n) * self.m3) / (self.m2 ** 1.5)\n"
            "        kurt = (self.n * self.m4) / (self.m2 * self.m2) - 3.0\n"
            "        return round(self.mean, 5), round(var, 5), round(skew, 5), round(kurt, 5)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_spacesaving_heavy_hitters",
        "storage_engines",
        "medium",
        "Space-Saving (`Metwally et al.`) Streaming Top-K Heavy Hitters with Error Bounds",
        "Implement `SpaceSavingTopK(capacity: int)` tracking `(count, err)` per monitored key: when `capacity` is full and unseen `key` arrives, evict the key with minimum `count`, replace it with `key` at `(min_count + 1, err = min_count)`, and support `top_k(k) -> list[tuple[str, int, int]]` (`(key, est_count, max_overestimation_err)`).",
        "SpaceSavingTopK",
        "O(capacity) update/evict and O(capacity) space",
        ["probabilistic", "space-saving", "heavy-hitters", "streaming"],
        [
            "ss = SpaceSavingTopK(3); [ss.add(x) for x in ['a']*10 + ['b']*5 + ['c']*1 + ['d']*1 + ['a']*5]; top = ss.top_k(2); assert [t[0] for t in top] == ['a', 'b'] and top[0][1] == 15 and top[0][2] == 0",
            "ss = SpaceSavingTopK(2); ss.add('x'); ss.add('y'); ss.add('z'); assert len(ss.top_k(5)) == 2 and all(t[1] >= 1 for t in ss.top_k(2))",
            "assert SpaceSavingTopK(3).top_k(2) == []",
            "ss = SpaceSavingTopK(1); ss.add('a'); ss.add('b'); assert ss.top_k(1) == [('b', 2, 1)]",
            "ss = SpaceSavingTopK(2); ss.add('a'); ss.add('a'); assert ss.top_k(1) == [('a', 2, 0)]",
        ],
        (
            "1. Store `entries: dict[str, tuple[int, int]]` (`count`, `err`) up to `capacity`.\n"
            "2. Guaranteed-bound Space-Saving invariant: replacing the minimum-count victim `(v_cnt, _)` with `(v_cnt + 1, err = v_cnt)` ensures `true_count(k) <= est_count <= true_count(k) + err` AND preserves exact stream sum `sum(est_counts) == N` so every item with `true_freq > N / capacity` is guaranteed to remain in the table!\n"
            "3. Sort `top_k` descending by `(count, -err, key)`.\n"
            "4. Complexity: O(capacity) per unseen insertion."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "class SpaceSavingTopK:\n"
            '    """Metwally Space-Saving bounded-memory heavy-hitters tracker with error bounds."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self.cap = max(1, capacity)\n"
            "        self.tbl: Dict[str, Tuple[int, int]] = {}\n\n"
            "    def add(self, key: str) -> None:\n"
            "        if key in self.tbl:\n"
            "            c, e = self.tbl[key]\n"
            "            self.tbl[key] = (c + 1, e)\n"
            "        elif len(self.tbl) < self.cap:\n"
            "            self.tbl[key] = (1, 0)\n"
            "        else:\n"
            "            victim = min(self.tbl.keys(), key=lambda k: (self.tbl[k][0], k))\n"
            "            vc, _ = self.tbl.pop(victim)\n"
            "            self.tbl[key] = (vc + 1, vc)\n\n"
            "    def top_k(self, k: int) -> List[Tuple[str, int, int]]:\n"
            "        rows = [(key, c, e) for key, (c, e) in self.tbl.items()]\n"
            "        rows.sort(key=lambda x: (-x[1], x[2], x[0]))\n"
            "        return rows[:k]\n"
        ),
    ),
    _mk_ps(
        "w3_prob_morris_approx_counter",
        "storage_engines",
        "easy",
        "Morris Approximate Probabilistic Counter (`O(log log N)` Bits Expected Value)",
        "Implement deterministic seeded Morris counter `MorrisCounter(seed=42, base=2.0)` storing ONLY integer exponent `c` (`0..255`), incrementing `c += 1` with probability `1 / (base ** c)` on `.inc()`, and estimating total increments via `(base ** c - 1) / (base - 1)`.",
        "MorrisCounter",
        "O(1) inc/estimate and O(log log N) bits",
        ["probabilistic", "morris-counter", "sublinear-space"],
        [
            "mc = MorrisCounter(seed=7); [mc.inc() for _ in range(1000)]; est = mc.estimate(); assert 200.0 <= est <= 3000.0 and mc.c <= 15",
            "assert MorrisCounter().estimate() == 0.0",
            "mc = MorrisCounter(seed=1, base=1.5); [mc.inc() for _ in range(500)]; assert 200.0 <= mc.estimate() <= 1000.0",
            "mc = MorrisCounter(seed=0); mc.inc(); assert mc.c == 1 and mc.estimate() == 1.0",
            "mc = MorrisCounter(seed=42); assert isinstance(mc.estimate(), float)",
        ],
        (
            "1. Initialize integer exponent `self.c = 0` and seeded `random.Random(seed)`.\n"
            "2. Unbiased geometric-expectation invariant: incrementing exponent `c` with probability `b^(-c)` makes `E[(b^c - 1) / (b - 1)] == N` exact by telescoping sum `b^c * ((b^{c+1} - b^c) / (b - 1)) * b^(-c) = 1` per increment while fitting counts up to `2^255` inside ONE byte!\n"
            "3. Support tunable `base > 1.0` (`base=1.5` cuts variance vs `base=2.0`).\n"
            "4. Complexity: O(1) time and O(log log N) bits."
        ),
        (
            "import random\n\n\n"
            "class MorrisCounter:\n"
            '    """O(log log N)-bit Morris approximate counter with generalized base."""\n\n'
            "    def __init__(self, seed: int = 42, base: float = 2.0) -> None:\n"
            "        self.rng = random.Random(seed)\n"
            "        self.base = base\n"
            "        self.c = 0\n\n"
            "    def inc(self) -> None:\n"
            "        if self.rng.random() < (self.base ** (-self.c)):\n"
            "            self.c += 1\n\n"
            "    def estimate(self) -> float:\n"
            "        return round((self.base ** self.c - 1.0) / (self.base - 1.0), 4)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_minhash_lsh_bands",
        "ml_numerical",
        "medium",
        "MinHash Signature Generator & Locality-Sensitive Hashing (`b x r` Band Bucketing)",
        "Compute `k = b * r` deterministic MinHash values over word/character token sets (`hash_i(tok) = (a_i * crc32(tok) + b_i) mod P`) and partition signatures into `b` bands of `r` rows returning sorted candidate near-duplicate pairs `(doc_a, doc_b)` sharing at least one `(band_idx, band_hash)` bucket!",
        "lsh_candidate_pairs",
        "O(D * (T * k + b)) signature + band index",
        ["probabilistic", "minhash", "lsh", "near-duplicate"],
        [
            "docs = {'d1': {'the', 'cat', 'sat', 'on', 'mat'}, 'd2': {'the', 'cat', 'sat', 'on', 'rug'}, 'd3': {'quantum', 'lattice', 'eigenvalue'}}\npairs = lsh_candidate_pairs(docs, bands=8, rows=4)\nassert ('d1', 'd2') in pairs and ('d1', 'd3') not in pairs",
            "assert lsh_candidate_pairs({}, 4, 4) == []",
            "assert lsh_candidate_pairs({'a': {'x'}, 'b': set()}, 4, 2) == []",
            "docs = {'a': {f't{i}' for i in range(30)}, 'b': {f't{i}' for i in range(30)}}\nassert lsh_candidate_pairs(docs, 4, 4) == [('a', 'b')]",
            "docs = {'a': {'x'}, 'b': {'x'}, 'c': {'x'}}\nassert len(lsh_candidate_pairs(docs, 2, 2)) == 3",
        ],
        (
            "1. Skip empty token sets and compute `k = bands * rows` universal hashes `(a_i * crc32 + b_i) mod 4294967311` taking minimum per permutation.\n"
            "2. S-curve LSH threshold invariant: two docs with Jaccard similarity `s` collide in a `b x r` band table with probability `1 - (1 - s^r)^b`, rapidly indexing candidate near-duplicates in linear `O(D * b)` bucket inserts instead of `O(D^2)` comparisons!\n"
            "3. Emit deduplicated sorted `(min_id, max_id)` candidate pairs.\n"
            "4. Complexity: O(D * T * k) time."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n"
            "import zlib\n\n\n"
            "def lsh_candidate_pairs(\n"
            "    docs: Dict[str, Set[str]], bands: int = 8, rows: int = 4\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Compute MinHash signatures and return LSH band-colliding candidate pairs."""\n'
            "    k = bands * rows\n"
            "    p = 4294967311\n"
            "    coeffs = [((i * 2654435761 + 12345) % (p - 1) + 1, (i * 2246822519 + 67890) % p) for i in range(k)]\n"
            "    buckets: Dict[Tuple[int, Tuple[int, ...]], List[str]] = defaultdict(list)\n"
            "    for doc_id in sorted(docs.keys()):\n"
            "        toks = docs[doc_id]\n"
            "        if not toks:\n"
            "            continue\n"
            "        tok_hs = [zlib.crc32(t.encode('utf-8')) for t in toks]\n"
            "        sig = [min((a * x + b) % p for x in tok_hs) for a, b in coeffs]\n"
            "        for b_idx in range(bands):\n"
            "            band = tuple(sig[b_idx * rows : (b_idx + 1) * rows])\n"
            "            buckets[(b_idx, band)].append(doc_id)\n"
            "    pairs: Set[Tuple[str, str]] = set()\n"
            "    for group in buckets.values():\n"
            "        for i in range(len(group)):\n"
            "            for j in range(i + 1, len(group)):\n"
            "                pairs.add((group[i], group[j]))\n"
            "    return sorted(pairs)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_simhash_hamming_near",
        "ml_numerical",
        "medium",
        "Charikar 64-Bit SimHash Fingerprint & Hamming-Distance Cluster Detector",
        "Compute 64-bit Charikar SimHash (`simhash64(features: list[tuple[str, float]]) -> int`) accumulating signed bit-weights `+w` / `-w` across SHA-256 64-bit feature hashes and thresholding `>= 0` to `1`, then return pairs `(id_a, id_b)` within `hamming_dist <= max_dist`.",
        "find_simhash_neighbors",
        "O(D * F * 64 + D^2) fingerprint & Hamming check",
        ["probabilistic", "simhash", "hamming-distance", "near-duplicate"],
        [
            "f1 = [('the', 1.0), ('cat', 2.0), ('sat', 1.5), ('mat', 1.0)]\nf2 = [('the', 1.0), ('cat', 2.0), ('sat', 1.5), ('rug', 1.0)]\nassert simhash64(f1) == simhash64(f1) and (simhash64(f1) ^ simhash64(f2)).bit_count() <= 20\nassert ('a', 'a2') in find_simhash_neighbors({'a': f1, 'a2': f1, 'b': [('z', 9.0)]}, 3)",
            "assert find_simhash_neighbors({}, 3) == []",
            "assert simhash64([]) == 0",
            "assert find_simhash_neighbors({'x': [('k', 1.0)], 'y': [('k', 2.0)]}, 0) == [('x', 'y')]",
            "assert 0 <= simhash64([('hello', 3.5)]) < (1 << 64)",
        ],
        (
            "1. Map each `(token, weight)` to 64-bit hash adding `+weight` for bit `1` and `-weight` for bit `0` across 64 accumulators.\n"
            "2. Cosine-angle hyperplane projection invariant: setting bit `i` to `1` iff `acc[i] >= 0` projects high-dimensional TF-IDF bags onto the 64-dimensional hypercube such that Hamming distance approximates angular cosine distance (`simhash64` stays invariant under uniform positive weight scaling!)!\n"
            "3. Compare `(ha ^ hb).bit_count() <= max_dist` across sorted doc IDs.\n"
            "4. Complexity: O(D * F * 64 + D^2) time."
        ),
        (
            "import hashlib\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simhash64(features: List[Tuple[str, float]]) -> int:\n"
            '    """Compute Charikar 64-bit weighted SimHash fingerprint."""\n'
            "    if not features:\n"
            "        return 0\n"
            "    acc = [0.0] * 64\n"
            "    for tok, w in features:\n"
            "        h = int.from_bytes(hashlib.sha256(tok.encode('utf-8')).digest()[:8], 'big')\n"
            "        for b in range(64):\n"
            "            acc[b] += w if ((h >> b) & 1) else -w\n"
            "    fp = 0\n"
            "    for b in range(64):\n"
            "        if acc[b] >= 0.0:\n"
            "            fp |= 1 << b\n"
            "    return fp\n\n\n"
            "def find_simhash_neighbors(\n"
            "    docs: Dict[str, List[Tuple[str, float]]], max_dist: int = 3\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Return sorted document pairs whose 64-bit SimHash Hamming distance <= max_dist."""\n'
            "    ids = sorted(docs.keys())\n"
            "    fps = [simhash64(docs[i]) for i in ids]\n"
            "    out: List[Tuple[str, str]] = []\n"
            "    for i in range(len(ids)):\n"
            "        for j in range(i + 1, len(ids)):\n"
            "            if (fps[i] ^ fps[j]).bit_count() <= max_dist:\n"
            "                out.append((ids[i], ids[j]))\n"
            "    return out\n"
        ),
    ),
    _mk_ps(
        "w3_prob_weighted_reservoir_ares",
        "algorithms",
        "medium",
        "Efraimidis-Spirakis Weighted Reservoir Sampling (`Algorithm A-Res`, `u^(1/w)`)",
        "Sample `k` distinct items without replacement from weighted stream `items: list[tuple[str, float]]` (`w > 0`) using Efraimidis-Spirakis key `u ** (1.0 / w)` (equivalent `-log(u) / w` min-key!) over a size-`k` min-heap, returning `k` selected item IDs deterministically for `seed=42`.",
        "weighted_reservoir_ares",
        "O(N log k) streaming heap and O(k) space",
        ["probabilistic", "weighted-sampling", "reservoir-sampling", "a-res"],
        [
            "cnt = sum('heavy' in weighted_reservoir_ares([('heavy', 100.0), ('a', 1.0), ('b', 1.0), ('c', 1.0)], 1, seed=s) for s in range(200)); assert cnt >= 180",
            "assert set(weighted_reservoir_ares([('a', 5.0), ('b', 2.0)], 5, seed=1)) == {'a', 'b'}",
            "assert weighted_reservoir_ares([], 3) == [] and weighted_reservoir_ares([('a', 1.0)], 0) == []",
            "res = weighted_reservoir_ares([('a', 2.0), ('b', 3.0), ('c', 4.0)], 2, seed=7); assert len(res) == 2 and len(set(res)) == 2",
            "assert weighted_reservoir_ares([('zero', 0.0), ('pos', 1.0)], 1, seed=5) == ['pos']",
        ],
        (
            "1. Skip non-positive weight entries (`w <= 0`) and maintain a size-`k` min-heap of `(key, item_id)`.\n"
            "2. Exponential race / power-key invariant: ranking each item by `k_i = u_i ** (1 / w_i)` (with `u_i ~ Uniform(0, 1)`) equals the exact probability law of drawing without replacement sequentially proportional to `w_i` in a single streaming pass!\n"
            "3. Guard `len <= k` cleanly returning all positive-weight items.\n"
            "4. Complexity: O(N log k) time and O(k) space."
        ),
        (
            "import heapq\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def weighted_reservoir_ares(\n"
            "    items: List[Tuple[str, float]], k: int, seed: int = 42\n"
            ") -> List[str]:\n"
            '    """Sample k weighted items without replacement in one pass via Algorithm A-Res."""\n'
            "    if k <= 0 or not items:\n"
            "        return []\n"
            "    rng = random.Random(seed)\n"
            "    heap: List[Tuple[float, str]] = []\n"
            "    for item_id, w in items:\n"
            "        if w <= 0.0:\n"
            "            continue\n"
            "        u = max(1e-12, rng.random())\n"
            "        key = u ** (1.0 / w)\n"
            "        if len(heap) < k:\n"
            "            heapq.heappush(heap, (key, item_id))\n"
            "        elif key > heap[0][0]:\n"
            "            heapq.heapreplace(heap, (key, item_id))\n"
            "    return [item_id for _, item_id in sorted(heap, reverse=True)]\n"
        ),
    ),
    _mk_ps(
        "w3_prob_bootstrap_percentile_ci",
        "ml_numerical",
        "easy",
        "Non-Parametric Deterministic Percentile Bootstrap Confidence Interval",
        "Given numeric `samples: list[float]`, compute `n_boot: int` deterministic seeded bootstrap resamples (`random.Random(seed)`), take the mean of each resample, and return `(observed_mean, ci_low, ci_high)` at `(alpha/2, 1 - alpha/2)` empirical percentiles rounded to 4 decimals.",
        "bootstrap_mean_ci",
        "O(B * N + B log B) resample & sort",
        ["statistics", "bootstrap", "confidence-interval", "nonparametric"],
        [
            "m, lo, hi = bootstrap_mean_ci([10.0, 12.0, 14.0, 16.0, 18.0], n_boot=400, alpha=0.05, seed=42); assert m == 14.0 and 10.0 <= lo < m < hi <= 18.0",
            "assert bootstrap_mean_ci([5.0, 5.0, 5.0], 100, 0.05, 1) == (5.0, 5.0, 5.0)",
            "assert bootstrap_mean_ci([], 100) == (0.0, 0.0, 0.0)",
            "assert bootstrap_mean_ci([7.0], 50) == (7.0, 7.0, 7.0)",
            "m, lo, hi = bootstrap_mean_ci([1.0, 2.0, 3.0, 4.0], 200, 0.10, 9); assert lo <= m <= hi",
        ],
        (
            "1. Guard empty samples returning `(0.0, 0.0, 0.0)` and single/constant samples returning `(val, val, val)`.\n"
            "2. Plug-in empirical bootstrap invariant: drawing `n` items WITH replacement via `rng.choices(samples, k=n)` `n_boot` times approximates the sampling distribution of the mean non-parametrically without normality assumptions!\n"
            "3. Extract `(alpha/2)` and `(1 - alpha/2)` quantiles cleanly from sorted bootstrap means.\n"
            "4. Complexity: O(n_boot * N + n_boot log n_boot) time."
        ),
        (
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def bootstrap_mean_ci(\n"
            "    samples: List[float],\n"
            "    n_boot: int = 500,\n"
            "    alpha: float = 0.05,\n"
            "    seed: int = 42,\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Compute deterministic percentile bootstrap (mean, ci_low, ci_high)."""\n'
            "    n = len(samples)\n"
            "    if n == 0:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    obs = sum(samples) / n\n"
            "    rng = random.Random(seed)\n"
            "    means = sorted(sum(rng.choices(samples, k=n)) / n for _ in range(max(1, n_boot)))\n"
            "    lo_i = max(0, min(len(means) - 1, int((alpha * 0.5) * len(means))))\n"
            "    hi_i = max(0, min(len(means) - 1, int((1.0 - alpha * 0.5) * (len(means) - 1))))\n"
            "    return round(obs, 4), round(means[lo_i], 4), round(means[hi_i], 4)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_exp_hist_sliding_window",
        "storage_engines",
        "medium",
        "Datar-Gionis-Indyk-Motwani (DGIM) Exponential Histogram Sliding-Window Bit Counter",
        "Implement DGIM `DGIMCounter(window: int)` tracking timestamped 1-bit events (`add(ts, bit_0_or_1)`) using logarithmic `O(log^2 W)` buckets of exponentially growing power-of-2 sizes (merging whenever `3` buckets share the same size!), answering `estimate_count(now_ts) -> int` within guaranteed <= 50% relative error (sum all in-window buckets minus half the oldest partial bucket!).",
        "DGIMCounter",
        "O(log W) amortized update and O(log^2 W) bits",
        ["probabilistic", "dgim", "sliding-window", "streaming"],
        [
            "dg = DGIMCounter(100)\nfor t in range(1, 201):\n    dg.add(t, 1 if t > 120 else 0)\nest = dg.estimate_count(200)\nassert 60 <= est <= 100",
            "dg = DGIMCounter(50); [dg.add(t, 1) for t in range(1, 51)]; est = dg.estimate_count(50); assert 30 <= est <= 50",
            "dg = DGIMCounter(10); assert dg.estimate_count(10) == 0",
            "dg = DGIMCounter(10); dg.add(1, 1); assert dg.estimate_count(20) == 0",
            "dg = DGIMCounter(10); dg.add(5, 1); assert dg.estimate_count(10) == 1",
        ],
        (
            "1. Store buckets `(timestamp_of_newest_1, size)` ordered newest-to-oldest, pruning buckets with `ts <= now_ts - window`.\n"
            "2. DGIM invariant (at most 2 buckets of any power-of-2 size): appending `(ts, 1)` on bit `1` triggers cascading merges whenever 3 consecutive buckets share equal size `2^j` (combining the two OLDEST into one `(newer_of_two_ts, 2^(j+1))`), keeping space strictly `O(log^2 W)` and estimation error bounded by `size(oldest) / 2`!\n"
            "3. Subtract `oldest_size // 2` (or `1` -> full `1`? `size // 2` if `> 1` else `1`, actually DGIM rounds down `size // 2` or `(size + 1) // 2`; using `size - (size // 2)` handles size-1 exact!) cleanly.\n"
            "4. Complexity: O(log W) amortized per bit."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class DGIMCounter:\n"
            '    """O(log^2 W)-space DGIM sliding-window approximate 1-bit counter."""\n\n'
            "    def __init__(self, window: int) -> None:\n"
            "        self.w = max(1, window)\n"
            "        self.buckets: List[Tuple[int, int]] = []  # newest first: (ts, power_of_2_size)\n\n"
            "    def _prune(self, now_ts: int) -> None:\n"
            "        cutoff = now_ts - self.w\n"
            "        while self.buckets and self.buckets[-1][0] <= cutoff:\n"
            "            self.buckets.pop()\n\n"
            "    def add(self, ts: int, bit: int) -> None:\n"
            "        self._prune(ts)\n"
            "        if bit != 1:\n"
            "            return\n"
            "        self.buckets.insert(0, (ts, 1))\n"
            "        i = 0\n"
            "        while i + 2 < len(self.buckets):\n"
            "            if self.buckets[i][1] == self.buckets[i + 1][1] == self.buckets[i + 2][1]:\n"
            "                t_new = self.buckets[i + 1][0]\n"
            "                sz_new = self.buckets[i + 1][1] * 2\n"
            "                self.buckets[i + 1 : i + 3] = [(t_new, sz_new)]\n"
            "                i += 1\n"
            "            else:\n"
            "                break\n\n"
            "    def estimate_count(self, now_ts: int) -> int:\n"
            "        self._prune(now_ts)\n"
            "        if not self.buckets:\n"
            "            return 0\n"
            "        tot = sum(sz for _, sz in self.buckets[:-1])\n"
            "        last_sz = self.buckets[-1][1]\n"
            "        return tot + (1 if last_sz == 1 else (last_sz >> 1))\n"
        ),
    ),
    _mk_ps(
        "w3_prob_mann_whitney_u",
        "ml_numerical",
        "medium",
        "Tie-Aware Mann-Whitney U Rank-Sum Statistic & Z-Score Significance",
        "Compute the two-sample non-parametric Mann-Whitney U statistic (`min(U1, U2)`) and normal-approximated tie-corrected `z`-score (`round(|z|, 4)`) between numeric samples `a` and `b` using average mid-ranks for ties.",
        "mann_whitney_u_test",
        "O((N+M) log(N+M)) mid-rank sort",
        ["statistics", "mann-whitney", "nonparametric", "ab-testing"],
        [
            "u, z = mann_whitney_u_test([1, 2, 3, 4], [10, 11, 12, 13]); assert u == 0.0 and z > 2.2",
            "u, z = mann_whitney_u_test([1, 2, 2, 5], [2, 3, 4, 6]); assert 0.0 <= u <= 8.0 and z >= 0.0",
            "assert mann_whitney_u_test([5, 5, 5], [5, 5, 5]) == (4.5, 0.0)",
            "assert mann_whitney_u_test([], [1, 2]) == (0.0, 0.0)",
            "u, z = mann_whitney_u_test([1, 3, 5], [2, 4, 6]); assert u == 3.0",
        ],
        (
            "1. Merge `a` and `b` tagged by group (`0` vs `1`), sort ascending, and assign exact average mid-ranks across tied value groups.\n"
            "2. Tie-corrected variance invariant: compute `U1 = R1 - n1*(n1+1)/2`, `U2 = n1*n2 - U1`, and adjust standard error by `(1 - sum(t^3 - t) / (N^3 - N))` so identical-value blocks (`[5,5,5] vs [5,5,5]`) safely yield `z = 0.0` without dividing by zero!\n"
            "3. Guard empty groups cleanly.\n"
            "4. Complexity: O(N log N) sort time."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def mann_whitney_u_test(a: List[float], b: List[float]) -> Tuple[float, float]:\n"
            '    """Compute tie-aware Mann-Whitney U statistic and normal |z| approximation."""\n'
            "    n1, n2 = len(a), len(b)\n"
            "    if n1 == 0 or n2 == 0:\n"
            "        return 0.0, 0.0\n"
            "    combined = sorted([(v, 0) for v in a] + [(v, 1) for v in b], key=lambda x: x[0])\n"
            "    n = n1 + n2\n"
            "    r1 = 0.0\n"
            "    tie_corr = 0.0\n"
            "    i = 0\n"
            "    while i < n:\n"
            "        j = i\n"
            "        while j < n and combined[j][0] == combined[i][0]:\n"
            "            j += 1\n"
            "        cnt = j - i\n"
            "        avg_rank = 0.5 * ((i + 1) + j)\n"
            "        for k in range(i, j):\n"
            "            if combined[k][1] == 0:\n"
            "                r1 += avg_rank\n"
            "        if cnt > 1:\n"
            "            tie_corr += cnt ** 3 - cnt\n"
            "        i = j\n"
            "    u1 = r1 - n1 * (n1 + 1) * 0.5\n"
            "    u2 = n1 * n2 - u1\n"
            "    u_min = min(u1, u2)\n"
            "    mu = n1 * n2 * 0.5\n"
            "    den = n * (n * n - 1)\n"
            "    var = (n1 * n2 / 12.0) * ((n + 1.0) - (tie_corr / den if den > 0 else 0.0))\n"
            "    if var <= 1e-12:\n"
            "        return round(u_min, 4), 0.0\n"
            "    z = abs(u_min - mu) / math.sqrt(var)\n"
            "    return round(u_min, 4), round(z, 4)\n"
        ),
    ),
    _mk_ps(
        "w3_prob_ucb1_bandit_arm",
        "ml_numerical",
        "easy",
        "Multi-Armed Bandit UCB1 & KL-UCB / Exp3 Deterministic Arm Selector",
        "Implement `UCB1Bandit(n_arms: int, c: float = 1.4142)` pulling every unvisited arm (`pulls == 0`) once first, then selecting `argmax(mean_reward[i] + c * sqrt(ln(total_pulls) / pulls[i]))` (tie-breaking smallest arm index) via `select_arm()` and `update(arm, reward)`.",
        "UCB1Bandit",
        "O(K) arm selection and O(K) state",
        ["ml", "multi-armed-bandit", "ucb1", "reinforcement-learning"],
        [
            "b = UCB1Bandit(3); assert [b.select_arm() for _ in range(1)] == [0]; b.update(0, 1.0); assert b.select_arm() == 1; b.update(1, 0.0); assert b.select_arm() == 2",
            "b = UCB1Bandit(2, c=1.0)\nfor _ in range(20):\n    a = b.select_arm(); b.update(a, 0.9 if a == 1 else 0.1)\nassert b.pulls[1] > b.pulls[0]",
            "b = UCB1Bandit(2); b.update(0, 0.5); b.update(1, 0.5); assert b.select_arm() == 0",
            "b = UCB1Bandit(1); assert b.select_arm() == 0",
            "ok = False\ntry:\n    UCB1Bandit(2).update(5, 1.0)\nexcept IndexError:\n    ok = True\nassert ok",
        ],
        (
            "1. Maintain `pulls[i]` and empirical `means[i]` per arm alongside `total_pulls`.\n"
            "2. Optimism-in-the-face-of-uncertainty invariant: explore every `pulls[i] == 0` arm once upfront so `ln(T)/n_i` is finite, then balance exploitation `means[i]` with upper confidence bonus `c * sqrt(ln(T) / pulls[i])` achieving logarithmic `O(K log T)` regret!\n"
            "3. Guard out-of-range arm index in `update`.\n"
            "4. Complexity: O(K) select and O(1) incremental update."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "class UCB1Bandit:\n"
            '    """Auer-Cesa-Bianchi UCB1 multi-armed bandit selector."""\n\n'
            "    def __init__(self, n_arms: int, c: float = 1.41421356) -> None:\n"
            "        self.n = max(1, n_arms)\n"
            "        self.c = c\n"
            "        self.pulls: List[int] = [0] * self.n\n"
            "        self.means: List[float] = [0.0] * self.n\n"
            "        self.total = 0\n\n"
            "    def select_arm(self) -> int:\n"
            "        for i in range(self.n):\n"
            "            if self.pulls[i] == 0:\n"
            "                return i\n"
            "        log_t = math.log(self.total)\n"
            "        return max(range(self.n), key=lambda i: (self.means[i] + self.c * math.sqrt(log_t / self.pulls[i]), -i))\n\n"
            "    def update(self, arm: int, reward: float) -> None:\n"
            "        if not (0 <= arm < self.n):\n"
            "            raise IndexError('arm out of range')\n"
            "        self.total += 1\n"
            "        self.pulls[arm] += 1\n"
            "        n = self.pulls[arm]\n"
            "        self.means[arm] += (reward - self.means[arm]) / n\n"
        ),
    ),
]
