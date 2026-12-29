"""Curated hard Mathematics, NTT/Polynomials, Probability, Sketches & Convex-Hull Trick seeds (27 problems)."""

from __future__ import annotations

from typing import Any

MATH_PROB_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "math_ntt_poly_mul",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Exact Polynomial Multiplication via Number-Theoretic Transform (NTT)",
        "prompt": (
            "Given two coefficient lists `a` and `b` of integers (`0 <= coeff < 998244353`), compute their "
            "polynomial product `(a * b) mod 998244353` in O(N log N) time using iterative Cooley-Tukey NTT."
        ),
        "entrypoint": "ntt_poly_multiply",
        "reference_complexity": "O(N log N) time, O(N) space",
        "tags": ["ntt", "fft", "polynomial", "number-theory"],
        "tests": [
            "assert ntt_poly_multiply([1, 2, 3], [4, 5]) == [4, 13, 22, 15]",
            "assert ntt_poly_multiply([], [1, 2]) == []",
            "assert ntt_poly_multiply([1, 1], [1, 998244352]) == [1, 0, 998244352]",
            "assert ntt_poly_multiply([0, 0, 5], [0, 7]) == [0, 0, 0, 35]",
        ],
        "reasoning": (
            "1. Modulus `P = 998244353 = 119 * 2^23 + 1` has primitive root `g = 3`, supporting exact integer "
            "transforms of any power-of-two size up to `2^23` with zero floating-point precision error!\n"
            "2. Pad `a` and `b` to power-of-two `size >= len(a) + len(b) - 1`, run bit-reversal permutation + "
            "in-place butterfly stages, multiply pointwise mod `P`, run inverse NTT (`g_inv`), and scale by `pow(size, -1, P)`.\n"
            "3. Truncate to exact output degree `len(a) + len(b) - 1`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def ntt_poly_multiply(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Multiply two polynomials modulo 998244353 in O(N log N) via NTT."""\n'
            "    if not a or not b:\n"
            "        return []\n"
            "    mod = 998244353\n"
            "    g = 3\n"
            "    out_len = len(a) + len(b) - 1\n"
            "    n = 1\n"
            "    while n < out_len:\n"
            "        n <<= 1\n\n"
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
            "        while length <= n:\n"
            "            wlen = pow(g, (mod - 1) // length, mod)\n"
            "            if invert:\n"
            "                wlen = pow(wlen, mod - 2, mod)\n"
            "            half = length // 2\n"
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
            "    fa = [x % mod for x in a] + [0] * (n - len(a))\n"
            "    fb = [x % mod for x in b] + [0] * (n - len(b))\n"
            "    ntt(fa, False)\n"
            "    ntt(fb, False)\n"
            "    for i in range(n):\n"
            "        fa[i] = (fa[i] * fb[i]) % mod\n"
            "    ntt(fa, True)\n"
            "    return fa[:out_len]\n"
        ),
    },
    {
        "task_id": "math_pollard_rho_factorize",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "64-Bit Integer Factorization via Miller-Rabin + Pollard's Rho",
        "prompt": (
            "Implement `factorize_64(n: int) -> list[int]` returning the sorted list of prime factors (with "
            "multiplicity) for any integer `1 <= n < 2**64`."
        ),
        "entrypoint": "factorize_64",
        "reference_complexity": "O(n^(1/4)) expected time, O(log n) stack space",
        "tags": ["number-theory", "pollard-rho", "miller-rabin", "factorization"],
        "tests": [
            "assert factorize_64(1) == []",
            "assert factorize_64(360) == [2, 2, 2, 3, 3, 5]",
            "assert factorize_64(999999999999999989) == [999999999999999989]",
            "assert factorize_64(1000000007 * 1000000009) == [1000000007, 1000000009]",
        ],
        "reasoning": (
            "1. Strip small primes first, then check `is_prime(n)` via deterministic 12-base Miller-Rabin.\n"
            "2. For composite `n`, run Brent's cycle-accelerated Pollard's Rho with batched `gcd` products (`f(x) = x^2 + c mod n`) "
            "to split `n` into a non-trivial factor `d` in O(n^(1/4)) expected steps.\n"
            "3. Recursively factorize `d` and `n // d` and return the sorted list.\n"
            "4. Complexity: O(n^(1/4)) expected time."
        ),
        "code": (
            "import math\n"
            "import random\n"
            "from typing import List\n\n\n"
            "def _is_prime(n: int) -> bool:\n"
            "    if n < 2:\n"
            "        return False\n"
            "    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)\n"
            "    for p in bases:\n"
            "        if n == p:\n"
            "            return True\n"
            "        if n % p == 0:\n"
            "            return False\n"
            "    d, s = n - 1, 0\n"
            "    while (d & 1) == 0:\n"
            "        d >>= 1\n"
            "        s += 1\n"
            "    for a in bases:\n"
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
            "    return True\n\n\n"
            "def factorize_64(n: int) -> List[int]:\n"
            '    """Return sorted prime factors (with multiplicity) of 1 <= n < 2^64."""\n'
            "    if n <= 1:\n"
            "        return []\n"
            "    factors: List[int] = []\n"
            "    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):\n"
            "        while n % p == 0:\n"
            "            factors.append(p)\n"
            "            n //= p\n"
            "    if n == 1:\n"
            "        return factors\n\n"
            "    rng = random.Random(2027)\n\n"
            "    def rho(m: int) -> int:\n"
            "        if m % 2 == 0:\n"
            "            return 2\n"
            "        while True:\n"
            "            c = rng.randrange(1, m)\n"
            "            y = rng.randrange(0, m)\n"
            "            m_step = 128\n"
            "            g = r = q = 1\n"
            "            ys = x = 0\n"
            "            while g == 1:\n"
            "                x = y\n"
            "                for _ in range(r):\n"
            "                    y = (y * y + c) % m\n"
            "                k = 0\n"
            "                while k < r and g == 1:\n"
            "                    ys = y\n"
            "                    lim = min(m_step, r - k)\n"
            "                    for _ in range(lim):\n"
            "                        y = (y * y + c) % m\n"
            "                        q = (q * abs(x - y)) % m\n"
            "                    g = math.gcd(q, m)\n"
            "                    k += m_step\n"
            "                r <<= 1\n"
            "            if g == m:\n"
            "                while True:\n"
            "                    ys = (ys * ys + c) % m\n"
            "                    g = math.gcd(abs(x - ys), m)\n"
            "                    if g > 1:\n"
            "                        break\n"
            "            if g != m:\n"
            "                return g\n\n"
            "    stack = [n]\n"
            "    while stack:\n"
            "        cur = stack.pop()\n"
            "        if cur == 1:\n"
            "            continue\n"
            "        if _is_prime(cur):\n"
            "            factors.append(cur)\n"
            "        else:\n"
            "            d = rho(cur)\n"
            "            stack.append(d)\n"
            "            stack.append(cur // d)\n"
            "    factors.sort()\n"
            "    return factors\n"
        ),
    },
    {
        "task_id": "math_totient_mobius_sieve",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Linear Euler Sieve for Totient phi(n) & Mobius mu(n)",
        "prompt": (
            "Given `n >= 1`, compute both Euler's totient array `phi[1..n]` and Mobius function `mu[1..n]` "
            "simultaneously in strict O(n) time via a linear Euler sieve, returning `(phi, mu)` (0-indexed arrays "
            "of length `n + 1` with `phi[0] = mu[0] = 0`)."
        ),
        "entrypoint": "linear_totient_mobius",
        "reference_complexity": "O(n) time and space",
        "tags": ["number-theory", "euler-sieve", "totient", "mobius"],
        "tests": [
            "phi, mu = linear_totient_mobius(10); assert phi[1:] == [1, 1, 2, 2, 4, 2, 6, 4, 6, 4] and mu[1:] == [1, -1, -1, 0, -1, 1, -1, 0, 0, 1]",
            "phi, mu = linear_totient_mobius(1); assert phi == [0, 1] and mu == [0, 1]",
            "phi, mu = linear_totient_mobius(12); assert sum(mu[d] for d in (1, 2, 3, 4, 6, 12)) == 0 and sum(phi[d] for d in (1, 2, 3, 4, 6, 12)) == 12",
        ],
        "reasoning": (
            "1. Linear Euler sieve marks every composite `x = i * p` ONCE by its smallest prime factor `p`.\n"
            "2. Multiplicative updates:\n"
            "   - If `i % p == 0`: `p` already divides `i`, so `phi[i * p] = phi[i] * p` and `mu[i * p] = 0`, then `break`!\n"
            "   - Else (`gcd(i, p) == 1`): `phi[i * p] = phi[i] * (p - 1)` and `mu[i * p] = -mu[i]`.\n"
            "3. Complexity: Strict O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def linear_totient_mobius(n: int) -> Tuple[List[int], List[int]]:\n"
            '    """Compute phi[0..n] and mu[0..n] simultaneously via O(n) Euler sieve."""\n'
            "    phi = [0] * (n + 1)\n"
            "    mu = [0] * (n + 1)\n"
            "    is_comp = [False] * (n + 1)\n"
            "    primes: List[int] = []\n"
            "    phi[1] = 1\n"
            "    mu[1] = 1\n"
            "    for i in range(2, n + 1):\n"
            "        if not is_comp[i]:\n"
            "            primes.append(i)\n"
            "            phi[i] = i - 1\n"
            "            mu[i] = -1\n"
            "        for p in primes:\n"
            "            ip = i * p\n"
            "            if ip > n:\n"
            "                break\n"
            "            is_comp[ip] = True\n"
            "            if i % p == 0:\n"
            "                phi[ip] = phi[i] * p\n"
            "                mu[ip] = 0\n"
            "                break\n"
            "            phi[ip] = phi[i] * (p - 1)\n"
            "            mu[ip] = -mu[i]\n"
            "    return (phi, mu)\n"
        ),
    },
    {
        "task_id": "math_lucas_ncr_small_prime",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Lucas Theorem for Huge N, K Binomial Coefficients Modulo Small Prime P",
        "prompt": (
            "Given huge non-negative integers `n` and `k` (up to `10**18`) and a small prime `p` (`2 <= p <= 10^5`), "
            "compute `C(n, k) % p` using Lucas's Theorem."
        ),
        "entrypoint": "lucas_ncr_mod",
        "reference_complexity": "O(p + log_p(n)) time, O(p) space",
        "tags": ["number-theory", "lucas-theorem", "combinatorics"],
        "tests": [
            "assert lucas_ncr_mod(10, 5, 7) == 252 % 7",
            "assert lucas_ncr_mod(10**18, 10**17, 13) == 0",
            "assert lucas_ncr_mod(1000, 500, 2) == 0 and lucas_ncr_mod(15, 7, 2) == 1",
            "assert lucas_ncr_mod(5, 6, 7) == 0 and lucas_ncr_mod(0, 0, 5) == 1",
        ],
        "reasoning": (
            "1. Precomputing factorials up to `n = 10^18` is impossible, and Fermat inverse fails when `n >= p` "
            "because `fact[n] == 0 (mod p)`!\n"
            "2. Lucas's Theorem decomposes `n` and `k` in base `p`: `C(n, k) == prod_i C(n_i, k_i) (mod p)` where "
            "`n_i, k_i < p`.\n"
            "3. Precompute `fact[0..p-1]` and `inv_fact[0..p-1]` modulo `p` once, then loop `while n or k` taking `% p` and `//= p`.\n"
            "4. Complexity: O(p + log_p(n)) time and O(p) space."
        ),
        "code": (
            "def lucas_ncr_mod(n: int, k: int, p: int) -> int:\n"
            '    """Compute C(n, k) % p for huge n, k and prime p via Lucas theorem."""\n'
            "    if k < 0 or k > n:\n"
            "        return 0\n"
            "    if k == 0 or k == n:\n"
            "        return 1 % p\n\n"
            "    fact = [1] * p\n"
            "    for i in range(1, p):\n"
            "        fact[i] = (fact[i - 1] * i) % p\n"
            "    inv_fact = [1] * p\n"
            "    inv_fact[p - 1] = pow(fact[p - 1], p - 2, p)\n"
            "    for i in range(p - 1, 0, -1):\n"
            "        inv_fact[i - 1] = (inv_fact[i] * i) % p\n\n"
            "    ans = 1\n"
            "    while n > 0 or k > 0:\n"
            "        ni = n % p\n"
            "        ki = k % p\n"
            "        if ki > ni:\n"
            "            return 0\n"
            "        c_small = (fact[ni] * inv_fact[ki] % p) * inv_fact[ni - ki] % p\n"
            "        ans = (ans * c_small) % p\n"
            "        n //= p\n"
            "        k //= p\n"
            "    return ans\n"
        ),
    },
    {
        "task_id": "math_kitamasa_linear_recurrence",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "N-th Term of Linear Recurrence via Kitamasa's O(k^2 log n) Polynomial Exponentiation",
        "prompt": (
            "Given initial terms `init = [a_0, ..., a_{k-1}]`, recurrence coefficients `coeffs = [c_1, ..., c_k]` "
            "meaning `a_m = sum_{j=1..k} c_j * a_{m-j} (mod 10**9 + 7)`, and target index `n >= 0` (up to `10**18`), "
            "return `a_n % (10**9 + 7)` in O(k^2 log n) time (beating O(k^3 log n) matrix exponentiation)."
        ),
        "entrypoint": "kitamasa_nth_term",
        "reference_complexity": "O(k^2 log n) time, O(k) space",
        "tags": ["number-theory", "kitamasa", "linear-recurrence", "polynomial"],
        "tests": [
            "assert kitamasa_nth_term([0, 1], [1, 1], 10) == 55",
            "assert kitamasa_nth_term([0, 1], [1, 1], 50) == 586268941",
            "assert kitamasa_nth_term([1, 1, 2], [1, 1, 1], 6) == 24",  # tribonacci: 1,1,2,4,7,13,24
            "assert kitamasa_nth_term([5, 9], [2, 3], 0) == 5",
        ],
        "reasoning": (
            "1. Any `a_n` is a linear combination `sum_{i=0..k-1} w_i * a_i` corresponding to `x^n mod char_poly(x)` "
            "where `char_poly(x) = x^k - c_1 x^{k-1} - ... - c_k`.\n"
            "2. Multiply two degree `< k` polynomials `A, B` in O(k^2), reducing degrees `>= k` down via "
            "`x^k = c_1 x^{k-1} + ... + c_k`.\n"
            "3. Binary exponentiate `x^n mod char_poly(x)` and take dot product with `init`.\n"
            "4. Complexity: O(k^2 log n) time and O(k) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def kitamasa_nth_term(init: List[int], coeffs: List[int], n: int) -> int:\n"
            '    """Compute a_n % (1e9+7) of order-k linear recurrence in O(k^2 log n)."""\n'
            "    mod = 1_000_000_007\n"
            "    k = len(coeffs)\n"
            "    if n < k:\n"
            "        return init[n] % mod\n\n"
            "    c = [x % mod for x in coeffs]\n\n"
            "    def poly_mul(a: List[int], b: List[int]) -> List[int]:\n"
            "        prod = [0] * (2 * k)\n"
            "        for i, ai in enumerate(a):\n"
            "            if ai == 0:\n"
            "                continue\n"
            "            for j, bj in enumerate(b):\n"
            "                prod[i + j] = (prod[i + j] + ai * bj) % mod\n"
            "        for deg in range(2 * k - 1, k - 1, -1):\n"
            "            v = prod[deg]\n"
            "            if v:\n"
            "                for j in range(1, k + 1):\n"
            "                    prod[deg - j] = (prod[deg - j] + v * c[j - 1]) % mod\n"
            "        return prod[:k]\n\n"
            "    res = [0] * k\n"
            "    res[0] = 1\n"
            "    base = [0] * k\n"
            "    if k > 1:\n"
            "        base[1] = 1\n"
            "    else:\n"
            "        base[0] = c[0]\n\n"
            "    exp = n\n"
            "    while exp > 0:\n"
            "        if exp & 1:\n"
            "            res = poly_mul(res, base)\n"
            "        exp >>= 1\n"
            "        if exp:\n"
            "            base = poly_mul(base, base)\n\n"
            "    return sum(res[i] * init[i] for i in range(k)) % mod\n"
        ),
    },
    {
        "task_id": "ds_count_min_sketch",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Count-Min Sketch Streaming Frequency Estimator",
        "prompt": (
            "Implement `CountMinSketch(width: int, depth: int)` using `depth` SHA-256-derived hash rows of "
            "size `width`, supporting `update(key: str, count: int = 1) -> None` and `query(key: str) -> int` "
            "(guaranteed `query(k) >= true_count(k)`)."
        ),
        "entrypoint": "CountMinSketch",
        "reference_complexity": "O(depth) update & query, O(depth * width) space",
        "tags": ["probabilistic-ds", "count-min-sketch", "streaming"],
        "tests": [
            "cms = CountMinSketch(256, 4); cms.update('hot', 50); [cms.update(f'noise_{i}', 1) for i in range(100)]; assert 50 <= cms.query('hot') <= 55",
            "cms = CountMinSketch(64, 3); assert cms.query('unseen') == 0",
            "cms = CountMinSketch(128, 4); cms.update('a', 7); cms.update('a', 3); assert cms.query('a') >= 10",
        ],
        "reasoning": (
            "1. Count-Min Sketch maintains a `depth x width` integer matrix initialized to 0.\n"
            "2. Double-hashing from a single SHA-256 digest `(h1, h2)` maps `key` to `depth` column indices `(h1 + r * h2) % width`.\n"
            "3. `update` increments all `depth` cells by `count`; `query` returns `min` across those `depth` cells "
            "(since counters only collide upward, the minimum is the tightest upper bound!).\n"
            "4. Complexity: O(depth) time per op and O(depth * width) space."
        ),
        "code": (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "class CountMinSketch:\n"
            '    """Streaming frequency estimator with guaranteed non-underestimation."""\n\n'
            "    def __init__(self, width: int, depth: int) -> None:\n"
            "        if width <= 0 or depth <= 0:\n"
            "            raise ValueError('width and depth must be positive')\n"
            "        self._w = width\n"
            "        self._d = depth\n"
            "        self._tbl: List[List[int]] = [[0] * width for _ in range(depth)]\n\n"
            "    def _cols(self, key: str) -> List[int]:\n"
            "        dig = hashlib.sha256(key.encode('utf-8')).digest()\n"
            "        h1 = int.from_bytes(dig[:8], 'big')\n"
            "        h2 = int.from_bytes(dig[8:16], 'big') | 1\n"
            "        return [(h1 + (r + 1) * h2) % self._w for r in range(self._d)]\n\n"
            "    def update(self, key: str, count: int = 1) -> None:\n"
            "        for r, c in enumerate(self._cols(key)):\n"
            "            self._tbl[r][c] += count\n\n"
            "    def query(self, key: str) -> int:\n"
            "        return min(self._tbl[r][c] for r, c in enumerate(self._cols(key)))\n"
        ),
    },
    {
        "task_id": "ds_hyperloglog_cardinality",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "HyperLogLog Distinct Cardinality Estimator (With Small-Range Linear Counting)",
        "prompt": (
            "Implement `HyperLogLog(precision: int = 10)` (`m = 1 << precision` 6-bit registers) with "
            "`add(item: str) -> None` and `estimate() -> int` using SHA-256 64-bit hashing, harmonic-mean "
            "bias correction, and LinearCounting correction for small cardinalities."
        ),
        "entrypoint": "HyperLogLog",
        "reference_complexity": "O(1) add, O(m) estimate, O(m) bytes space",
        "tags": ["probabilistic-ds", "hyperloglog", "cardinality", "streaming"],
        "tests": [
            "hll = HyperLogLog(10); assert hll.estimate() == 0",
            "hll = HyperLogLog(10); [hll.add(f'u_{i}') for i in range(5000)]; [hll.add(f'u_{i}') for i in range(5000)]; est = hll.estimate(); assert 4400 <= est <= 5600",
            "hll = HyperLogLog(10); [hll.add(f'small_{i}') for i in range(40)]; est = hll.estimate(); assert 35 <= est <= 45",
        ],
        "reasoning": (
            "1. Partition the 64-bit SHA-256 hash into `p` register-index bits (`idx = h >> (64 - p)`) and `64 - p` "
            "remaining bits `w`.\n"
            "2. Count leading zeros `rho = (64 - p) - w.bit_length() + 1` (capped at `64 - p + 1`) and update "
            "`registers[idx] = max(registers[idx], rho)`.\n"
            "3. Estimate raw harmonic mean `E = alpha_m * m^2 / sum(2^(-r))`, applying standard small-range "
            "LinearCounting `m * ln(m / zeros)` when `E <= 2.5 * m` and `zeros > 0`.\n"
            "4. Complexity: O(1) per `add`, O(m) bytes space."
        ),
        "code": (
            "import hashlib\n"
            "import math\n"
            "from typing import List\n\n\n"
            "class HyperLogLog:\n"
            '    """Fixed-memory distinct cardinality estimator using SHA-256 + LinearCounting."""\n\n'
            "    def __init__(self, precision: int = 10) -> None:\n"
            "        if not (4 <= precision <= 16):\n"
            "            raise ValueError('precision must be in [4, 16]')\n"
            "        self._p = precision\n"
            "        self._m = 1 << precision\n"
            "        self._regs: List[int] = [0] * self._m\n"
            "        if self._m == 16:\n"
            "            self._alpha = 0.673\n"
            "        elif self._m == 32:\n"
            "            self._alpha = 0.697\n"
            "        elif self._m == 64:\n"
            "            self._alpha = 0.709\n"
            "        else:\n"
            "            self._alpha = 0.7213 / (1.0 + 1.079 / self._m)\n\n"
            "    def add(self, item: str) -> None:\n"
            "        dig = hashlib.sha256(item.encode('utf-8')).digest()\n"
            "        h = int.from_bytes(dig[:8], 'big')\n"
            "        idx = h >> (64 - self._p)\n"
            "        rem_bits = 64 - self._p\n"
            "        w = h & ((1 << rem_bits) - 1)\n"
            "        rho = (rem_bits - w.bit_length() + 1) if w > 0 else (rem_bits + 1)\n"
            "        if rho > self._regs[idx]:\n"
            "            self._regs[idx] = rho\n\n"
            "    def estimate(self) -> int:\n"
            "        inv_sum = sum(2.0 ** (-r) for r in self._regs)\n"
            "        raw = self._alpha * (self._m * self._m) / inv_sum\n"
            "        if raw <= 2.5 * self._m:\n"
            "            zeros = self._regs.count(0)\n"
            "            if zeros == self._m:\n"
            "                return 0\n"
            "            if zeros > 0:\n"
            "                return round(self._m * math.log(self._m / zeros))\n"
            "        return round(raw)\n"
        ),
    },
    {
        "task_id": "ds_li_chao_segment_tree",
        "category": "data_structures",
        "difficulty": "hard",
        "title": "Li Chao Segment Tree for Dynamic Linear Envelope Minimum Queries",
        "prompt": (
            "Implement `LiChaoMinTree(x_min: int, x_max: int)` maintaining dynamic lines `y = m * x + b` "
            "over integer domain `[x_min, x_max]`, supporting:\n"
            "- `add_line(m: int, b: int) -> None`\n"
            "- `query_min(x: int) -> int`: return minimum `m * x + b` at integer point `x` in O(log(range))."
        ),
        "entrypoint": "LiChaoMinTree",
        "reference_complexity": "O(log(X_range)) add_line and query_min",
        "tags": ["li-chao-tree", "convex-hull-trick", "dp-optimization"],
        "tests": [
            "lc = LiChaoMinTree(-100, 100); lc.add_line(2, 10); lc.add_line(-1, 25); lc.add_line(0, 16); assert lc.query_min(0) == 10 and lc.query_min(5) == 16 and lc.query_min(20) == 5",
            "lc = LiChaoMinTree(0, 10); lc.add_line(3, 1); assert lc.query_min(4) == 13",
        ],
        "reasoning": (
            "1. Unlike the deque Convex Hull Trick which requires monotonic slopes/queries, a Li Chao Tree inserts "
            "arbitrary slopes in ANY order and queries arbitrary `x` in O(log(x_max - x_min)).\n"
            "2. Each dynamic sparse node stores the line dominating at its interval midpoint `mid`. When inserting "
            "a new line `new` vs `cur`, swap so `cur` wins at `mid`; then `new` can ONLY beat `cur` on at most ONE "
            "half (whichever endpoint `l` or `r` gives `new(x) < cur(x)`), so recurse into at most one child!\n"
            "3. Dynamic node allocation handles large domains cleanly without `4 * X` upfront memory.\n"
            "4. Complexity: O(log(X_range)) per insert and query."
        ),
        "code": (
            "from typing import Optional, Tuple\n\n\n"
            "class _LCNode:\n"
            "    __slots__ = ('line', 'left', 'right')\n\n"
            "    def __init__(self, line: Tuple[int, int]) -> None:\n"
            "        self.line = line\n"
            "        self.left: Optional[_LCNode] = None\n"
            "        self.right: Optional[_LCNode] = None\n\n\n"
            "class LiChaoMinTree:\n"
            '    """Dynamic sparse Li Chao segment tree for min(m*x + b) queries."""\n\n'
            "    def __init__(self, x_min: int, x_max: int) -> None:\n"
            "        self._lo = x_min\n"
            "        self._hi = x_max\n"
            "        self._root: Optional[_LCNode] = None\n\n"
            "    @staticmethod\n"
            "    def _eval(line: Tuple[int, int], x: int) -> int:\n"
            "        return line[0] * x + line[1]\n\n"
            "    def add_line(self, m: int, b: int) -> None:\n"
            "        self._root = self._insert(self._root, self._lo, self._hi, (m, b))\n\n"
            "    def _insert(self, node: Optional[_LCNode], l: int, r: int, new_l: Tuple[int, int]) -> _LCNode:\n"
            "        if node is None:\n"
            "            return _LCNode(new_l)\n"
            "        mid = (l + r) // 2\n"
            "        cur_l = node.line\n"
            "        if self._eval(new_l, mid) < self._eval(cur_l, mid):\n"
            "            node.line, new_l = new_l, cur_l\n"
            "        if l == r:\n"
            "            return node\n"
            "        if self._eval(new_l, l) < self._eval(node.line, l):\n"
            "            node.left = self._insert(node.left, l, mid, new_l)\n"
            "        elif self._eval(new_l, r) < self._eval(node.line, r):\n"
            "            node.right = self._insert(node.right, mid + 1, r, new_l)\n"
            "        return node\n\n"
            "    def query_min(self, x: int) -> int:\n"
            "        node = self._root\n"
            "        l, r = self._lo, self._hi\n"
            "        best: Optional[int] = None\n"
            "        while node is not None:\n"
            "            val = self._eval(node.line, x)\n"
            "            if best is None or val < best:\n"
            "                best = val\n"
            "            if l == r:\n"
            "                break\n"
            "            mid = (l + r) // 2\n"
            "            if x <= mid:\n"
            "                node = node.left\n"
            "                r = mid\n"
            "            else:\n"
            "                node = node.right\n"
            "                l = mid + 1\n"
            "        if best is None:\n"
            "            raise ValueError('No lines inserted')\n"
            "        return best\n"
        ),
    },
    {
        "task_id": "math_modular_sqrt_tonelli_shanks",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Modular Square Root via Tonelli-Shanks Algorithm",
        "prompt": (
            "Given integer `a` and odd prime `p` (`p >= 2`), find `x` in `[0, p - 1]` such that `x^2 == a (mod p)`, "
            "or return `None` if `a` is a quadratic non-residue modulo `p`."
        ),
        "entrypoint": "mod_sqrt",
        "reference_complexity": "O(log^2 p) time, O(1) space",
        "tags": ["number-theory", "tonelli-shanks", "quadratic-residue"],
        "tests": [
            "x = mod_sqrt(10, 13); assert x is not None and (x * x) % 13 == 10",
            "assert mod_sqrt(2, 5) is None",
            "assert mod_sqrt(0, 17) == 0",
            "x = mod_sqrt(5, 41); assert x is not None and (x * x) % 41 == 5",
            "x = mod_sqrt(123456789**2 % (10**9 + 7), 10**9 + 7); assert x is not None and (x * x) % (10**9 + 7) == (123456789**2 % (10**9 + 7))",
        ],
        "reasoning": (
            "1. Handle `a % p == 0` -> `0` and `p == 2` -> `a % 2`.\n"
            "2. Check Euler's Criterion: `pow(a, (p - 1) // 2, p) == 1`; if not, return `None`.\n"
            "3. Fast path for `p % 4 == 3`: `pow(a, (p + 1) // 4, p)`.\n"
            "4. General Tonelli-Shanks: factor `p - 1 = q * 2^s`, find non-residue `z`, and iteratively cancel "
            "powers of 2 from `t = a^q` until `t == 1`.\n"
            "5. Complexity: O(log^2 p) time and O(1) space."
        ),
        "code": (
            "from typing import Optional\n\n\n"
            "def mod_sqrt(a: int, p: int) -> Optional[int]:\n"
            '    """Find x in [0, p) with x^2 == a (mod p) via Tonelli-Shanks, or None."""\n'
            "    a %= p\n"
            "    if a == 0:\n"
            "        return 0\n"
            "    if p == 2:\n"
            "        return a\n"
            "    if pow(a, (p - 1) // 2, p) != 1:\n"
            "        return None\n"
            "    if p % 4 == 3:\n"
            "        return pow(a, (p + 1) // 4, p)\n\n"
            "    q, s = p - 1, 0\n"
            "    while (q & 1) == 0:\n"
            "        q >>= 1\n"
            "        s += 1\n"
            "    z = 2\n"
            "    while pow(z, (p - 1) // 2, p) != p - 1:\n"
            "        z += 1\n\n"
            "    m = s\n"
            "    c = pow(z, q, p)\n"
            "    t = pow(a, q, p)\n"
            "    r = pow(a, (q + 1) // 2, p)\n"
            "    while t != 1:\n"
            "        i = 1\n"
            "        tmp = (t * t) % p\n"
            "        while tmp != 1:\n"
            "            tmp = (tmp * tmp) % p\n"
            "            i += 1\n"
            "        b = pow(c, 1 << (m - i - 1), p)\n"
            "        m = i\n"
            "        c = (b * b) % p\n"
            "        t = (t * c) % p\n"
            "        r = (r * b) % p\n"
            "    return r\n"
        ),
    },
    {
        "task_id": "math_baby_step_giant_step",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Discrete Logarithm via Baby-Step Giant-Step (BSGS)",
        "prompt": (
            "Given integers `a`, `b`, and prime modulus `p` (`gcd(a, p) == 1`), return the smallest non-negative "
            "integer `x` such that `a^x == b (mod p)`, or `None` if no such `x` exists."
        ),
        "entrypoint": "discrete_log_bsgs",
        "reference_complexity": "O(sqrt(p)) time and space",
        "tags": ["number-theory", "bsgs", "discrete-log", "meet-in-the-middle"],
        "tests": [
            "assert discrete_log_bsgs(2, 1, 13) == 0",
            "assert discrete_log_bsgs(3, 13, 17) == 4",  # 3^4 = 81 = 4*17 + 13
            "assert discrete_log_bsgs(2, 3, 7) is None",  # 2^k mod 7 in {1,2,4}
            "x = discrete_log_bsgs(5, pow(5, 12345, 1000003), 1000003); assert x == 12345",
        ],
        "reasoning": (
            "1. Write `x = i * m - j` with `m = isqrt(p) + 1`, `0 <= j < m`, `1 <= i <= m`.\n"
            "2. Equation `a^(i*m - j) == b (mod p)` becomes `a^(i*m) == b * a^j (mod p)`.\n"
            "3. Baby steps: store `table[b * a^j % p] = j` (storing the LARGEST `j` so `i*m - j` is minimized!).\n"
            "4. Giant steps: compute `step = pow(a, m, p)` and check `cur = step^i % p` for `i = 1..m`; first hit "
            "returns `i * m - table[cur]` (with `b == 1` returning `0` immediately).\n"
            "5. Complexity: O(sqrt(p)) time and space."
        ),
        "code": (
            "import math\n"
            "from typing import Dict, Optional\n\n\n"
            "def discrete_log_bsgs(a: int, b: int, p: int) -> Optional[int]:\n"
            '    """Solve a^x == b (mod p) for minimal x >= 0 via Baby-Step Giant-Step."""\n'
            "    a %= p\n"
            "    b %= p\n"
            "    if p == 1 or b == 1:\n"
            "        return 0\n"
            "    m = math.isqrt(p) + 1\n"
            "    baby: Dict[int, int] = {}\n"
            "    cur = b\n"
            "    for j in range(m):\n"
            "        baby[cur] = j\n"
            "        cur = (cur * a) % p\n\n"
            "    giant = pow(a, m, p)\n"
            "    val = 1\n"
            "    for i in range(1, m + 1):\n"
            "        val = (val * giant) % p\n"
            "        if val in baby:\n"
            "            return i * m - baby[val]\n"
            "    return None\n"
        ),
    },
    {
        "task_id": "prob_markov_absorbing_absorption",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Exact Expected Steps to Absorption in Finite Markov Chain (Rational)",
        "prompt": (
            "Given an `n x n` transition matrix `probs` of `fractions.Fraction` rows (each row sums to `1`, "
            "absorbing states satisfy `probs[i][i] == 1`) and transient starting state `start`, compute the EXACT "
            "`Fraction` expected number of transitions from `start` until reaching ANY absorbing state."
        ),
        "entrypoint": "expected_steps_to_absorption",
        "reference_complexity": "O(n^3) exact Gaussian elimination",
        "tags": ["probability", "markov-chain", "linear-algebra", "exact-fraction"],
        "tests": [
            "from fractions import Fraction as F; m = [[F(0), F(1), F(0)], [F(1,2), F(0), F(1,2)], [F(0), F(0), F(1)]]; assert expected_steps_to_absorption(m, 0) == F(4)",
            "from fractions import Fraction as F; m = [[F(1), F(0)], [F(1, 3), F(2, 3)]]; assert expected_steps_to_absorption(m, 0) == F(0) and expected_steps_to_absorption(m, 1) == F(3)",
        ],
        "reasoning": (
            "1. Partition states into absorbing (`probs[i][i] == 1`) and transient `T`.\n"
            "2. For every transient state `i`, expected remaining steps `E[i]` satisfies: `E[i] = 1 + sum_{j in T} P[i][j] * E[j]`, "
            "i.e., linear system `(I - Q) E = 1` where `Q` is the transient-to-transient submatrix!\n"
            "3. Solve `(I - Q) E = 1` exactly using `fractions.Fraction` Gauss-Jordan elimination.\n"
            "4. Complexity: O(|T|^3) exact rational operations."
        ),
        "code": (
            "from fractions import Fraction\n"
            "from typing import List\n\n\n"
            "def expected_steps_to_absorption(probs: List[List[Fraction]], start: int) -> Fraction:\n"
            '    """Compute exact expected steps from start to absorption in a Markov chain."""\n'
            "    n = len(probs)\n"
            "    transient = [i for i in range(n) if probs[i][i] != 1]\n"
            "    if start not in transient:\n"
            "        return Fraction(0)\n"
            "    idx_of = {s: k for k, s in enumerate(transient)}\n"
            "    m = len(transient)\n"
            "    mat: List[List[Fraction]] = []\n"
            "    for r_i, s in enumerate(transient):\n"
            "        row = [-probs[s][t] for t in transient]\n"
            "        row[r_i] += 1\n"
            "        row.append(Fraction(1))\n"
            "        mat.append(row)\n\n"
            "    for col in range(m):\n"
            "        piv = next(r for r in range(col, m) if mat[r][col] != 0)\n"
            "        mat[col], mat[piv] = mat[piv], mat[col]\n"
            "        pv = mat[col][col]\n"
            "        for c in range(col, m + 1):\n"
            "            mat[col][c] /= pv\n"
            "        for r in range(m):\n"
            "            if r != col and mat[r][col] != 0:\n"
            "                fac = mat[r][col]\n"
            "                for c in range(col, m + 1):\n"
            "                    mat[r][c] -= fac * mat[col][c]\n"
            "    return mat[idx_of[start]][m]\n"
        ),
    },
    {
        "task_id": "prob_coupon_collector_exact",
        "category": "number_theory",
        "difficulty": "easy",
        "title": "Exact Expected Coupon Collector & Birthday-Style Collision Bound",
        "prompt": (
            "Given `n >= 1` distinct coupon types and `k` (`1 <= k <= n`), return the EXACT rational "
            "`fractions.Fraction` expected number of uniform draws needed to collect `k` distinct coupon types."
        ),
        "entrypoint": "expected_draws_k_distinct",
        "reference_complexity": "O(k) time, O(1) space",
        "tags": ["probability", "harmonic", "exact-fraction"],
        "tests": [
            "from fractions import Fraction as F; assert expected_draws_k_distinct(6, 6) == F(147, 10)",
            "from fractions import Fraction as F; assert expected_draws_k_distinct(5, 1) == F(1)",
            "from fractions import Fraction as F; assert expected_draws_k_distinct(4, 2) == F(7, 3)",
        ],
        "reasoning": (
            "1. When `i` distinct types have already been seen (`0 <= i < k`), each draw hits a new type with "
            "probability `(n - i) / n`, so waiting time is geometric with mean `n / (n - i)`.\n"
            "2. By linearity of expectation: `sum_{i=0..k-1} n / (n - i)`.\n"
            "3. Accumulate cleanly in `fractions.Fraction` for exact irreducible rational output.\n"
            "4. Complexity: O(k) time and O(1) space."
        ),
        "code": (
            "from fractions import Fraction\n\n\n"
            "def expected_draws_k_distinct(n: int, k: int) -> Fraction:\n"
            '    """Return exact expected uniform draws to observe k distinct out of n types."""\n'
            "    if k <= 0 or k > n:\n"
            "        raise ValueError('Require 1 <= k <= n')\n"
            "    total = Fraction(0)\n"
            "    for i in range(k):\n"
            "        total += Fraction(n, n - i)\n"
            "    return total\n"
        ),
    },
    {
        "task_id": "prob_reservoir_sampling_weighted",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "A-Res Weighted Streaming Reservoir Sampling (Efraimidis-Spirakis)",
        "prompt": (
            "Implement `weighted_reservoir_sample(items_with_weights: list[tuple[str, float]], k: int, seed: int = 42) -> list[str]` "
            "selecting `k` distinct items in a single streaming pass with probability proportional to positive weights "
            "using Efraimidis-Spirakis keys `u^(1/w)` (implemented stably as `log(u) / w`) in a size-`k` min-heap."
        ),
        "entrypoint": "weighted_reservoir_sample",
        "reference_complexity": "O(n log k) time, O(k) space",
        "tags": ["streaming", "sampling", "reservoir", "heap"],
        "tests": [
            "items = [('heavy', 9.0), ('light', 1.0)]; cnt = sum(weighted_reservoir_sample(items, 1, seed=i)[0] == 'heavy' for i in range(1, 501)); assert 400 <= cnt <= 490",
            "assert set(weighted_reservoir_sample([('a', 1.0), ('b', 2.0)], 5, seed=1)) == {'a', 'b'}",
            "assert weighted_reservoir_sample([('a', 1.0)], 0) == []",
        ],
        "reasoning": (
            "1. Efraimidis-Spirakis A-Res algorithm assigns each item `i` with weight `w_i > 0` a key `k_i = u_i^(1 / w_i)`. "
            "Equivalently in log-space (avoiding underflow for small `w`), `log_k = math.log(u) / w_i` — strictly monotonic!\n"
            "2. Keep the top-`k` largest keys using a min-heap of `(log_k, idx, item)` of size at most `k`.\n"
            "3. Complexity: O(n log k) time and O(k) streaming memory."
        ),
        "code": (
            "import heapq\n"
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def weighted_reservoir_sample(\n"
            "    items_with_weights: List[Tuple[str, float]],\n"
            "    k: int,\n"
            "    seed: int = 42,\n"
            ") -> List[str]:\n"
            '    """Single-pass weighted reservoir sampling via Efraimidis-Spirakis A-Res."""\n'
            "    if k <= 0 or not items_with_weights:\n"
            "        return []\n"
            "    rng = random.Random(seed)\n"
            "    heap: List[Tuple[float, int, str]] = []\n"
            "    for idx, (item, w) in enumerate(items_with_weights):\n"
            "        if w <= 0:\n"
            "            continue\n"
            "        u = rng.random()\n"
            "        while u == 0.0:\n"
            "            u = rng.random()\n"
            "        key = math.log(u) / float(w)\n"
            "        if len(heap) < k:\n"
            "            heapq.heappush(heap, (key, idx, item))\n"
            "        elif key > heap[0][0]:\n"
            "            heapq.heapreplace(heap, (key, idx, item))\n"
            "    heap.sort(reverse=True)\n"
            "    return [item for _key, _idx, item in heap]\n"
        ),
    },
    {
        "task_id": "geom_segment_intersection_exact",
        "category": "geometry",
        "difficulty": "medium",
        "title": "Exact Integer 2D Line Segment Intersection Predicate",
        "prompt": (
            "Given two closed 2D integer segments `((x1, y1), (x2, y2))` and `((x3, y3), (x4, y4))`, "
            "implement `segments_intersect(seg1, seg2) -> bool` returning `True` iff they share at least one "
            "point (including endpoints and collinear overlap) using exact integer orientation tests."
        ),
        "entrypoint": "segments_intersect",
        "reference_complexity": "O(1) time and space (exact integer arithmetic)",
        "tags": ["geometry", "cross-product", "exact-arithmetic"],
        "tests": [
            "assert segments_intersect(((0, 0), (4, 4)), ((0, 4), (4, 0))) is True",
            "assert segments_intersect(((0, 0), (2, 0)), ((2, 0), (5, 0))) is True",
            "assert segments_intersect(((0, 0), (2, 0)), ((3, 0), (5, 0))) is False",
            "assert segments_intersect(((0, 0), (4, 0)), ((1, 1), (3, 1))) is False",
            "assert segments_intersect(((0, 0), (4, 4)), ((2, 2), (6, 6))) is True",
        ],
        "reasoning": (
            "1. Compute 4 integer cross-product orientations `o1..o4`.\n"
            "2. General straddle intersection: `(o1 > 0) != (o2 > 0)` (actually opposite signs `o1 * o2 < 0` and `o3 * o4 < 0`).\n"
            "3. Collinear / endpoint touching: if `o_i == 0` AND the corresponding point lies inside the bounding "
            "box of the other segment (`min(ax, bx) <= px <= max(ax, bx)` and same for `y`), they intersect!\n"
            "4. Pure integer products avoid all floating-point division errors.\n"
            "5. Complexity: O(1) time and space."
        ),
        "code": (
            "from typing import Tuple\n\n"
            "Pt = Tuple[int, int]\n\n\n"
            "def _orient(a: Pt, b: Pt, c: Pt) -> int:\n"
            "    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])\n\n\n"
            "def _on_box(a: Pt, b: Pt, p: Pt) -> bool:\n"
            "    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])\n\n\n"
            "def segments_intersect(seg1: Tuple[Pt, Pt], seg2: Tuple[Pt, Pt]) -> bool:\n"
            '    """Exact integer predicate for closed 2D segment intersection."""\n'
            "    a, b = seg1\n"
            "    c, d = seg2\n"
            "    o1 = _orient(a, b, c)\n"
            "    o2 = _orient(a, b, d)\n"
            "    o3 = _orient(c, d, a)\n"
            "    o4 = _orient(c, d, b)\n"
            "    if ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0)) and ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0)):\n"
            "        return True\n"
            "    if o1 == 0 and _on_box(a, b, c):\n"
            "        return True\n"
            "    if o2 == 0 and _on_box(a, b, d):\n"
            "        return True\n"
            "    if o3 == 0 and _on_box(c, d, a):\n"
            "        return True\n"
            "    if o4 == 0 and _on_box(c, d, b):\n"
            "        return True\n"
            "    return False\n"
        ),
    },
    {
        "task_id": "geom_polygon_area_shoelace",
        "category": "geometry",
        "difficulty": "easy",
        "title": "Simple Polygon Area & Point-in-Polygon Winding Test",
        "prompt": (
            "Given a simple polygon as vertices `poly: list[tuple[int, int]]` (`len >= 3`) and a query point "
            "`pt: tuple[int, int]`, implement `polygon_area_and_contains(poly, pt)` returning `(double_area, inside)` "
            "where `double_area = 2 * Area` (exact integer via Shoelace) and `inside` is `True` if `pt` is strictly "
            "inside OR on the boundary of `poly`."
        ),
        "entrypoint": "polygon_area_and_contains",
        "reference_complexity": "O(n) time, O(1) space",
        "tags": ["geometry", "shoelace", "point-in-polygon"],
        "tests": [
            "assert polygon_area_and_contains([(0,0),(4,0),(4,3),(0,3)], (2, 1)) == (24, True)",
            "assert polygon_area_and_contains([(0,0),(4,0),(4,3),(0,3)], (0, 2)) == (24, True)",
            "assert polygon_area_and_contains([(0,0),(4,0),(4,3),(0,3)], (5, 2)) == (24, False)",
            "assert polygon_area_and_contains([(0,0),(4,0),(2,4),(2,1)], (2, 2)) == (10, True)",
        ],
        "reasoning": (
            "1. Compute `abs(sum(x_i * y_{i+1} - x_{i+1} * y_i))` for exact integer `2 * Area`.\n"
            "2. Check boundary containment explicitly on every edge using zero cross-product + bounding box.\n"
            "3. For strictly interior test on arbitrary (possibly non-convex!) polygons, use horizontal ray-casting "
            "with integer cross-product `(y1 <= py < y2)` parity toggle, avoiding all division-by-zero edge bugs!\n"
            "4. Complexity: O(n) time and O(1) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n"
            "Pt = Tuple[int, int]\n\n\n"
            "def polygon_area_and_contains(poly: List[Pt], pt: Pt) -> Tuple[int, bool]:\n"
            '    """Return (2 * Area, is_inside_or_on_boundary) for a simple integer polygon."""\n'
            "    n = len(poly)\n"
            "    px, py = pt\n"
            "    dbl_area = 0\n"
            "    inside = False\n"
            "    for i in range(n):\n"
            "        x1, y1 = poly[i]\n"
            "        x2, y2 = poly[(i + 1) % n]\n"
            "        dbl_area += x1 * y2 - x2 * y1\n"
            "        cross = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)\n"
            "        if cross == 0 and min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2):\n"
            "            inside = True\n"
            "        if (y1 > py) != (y2 > py):\n"
            "            # Check if ray +x crosses segment using exact integer sign\n"
            "            if y2 > y1:\n"
            "                if cross > 0:\n"
            "                    inside = not inside\n"
            "            else:\n"
            "                if cross < 0:\n"
            "                    inside = not inside\n"
            "    # Note: boundary hit overrides parity flip; re-check boundary cleanly\n"
            "    for i in range(n):\n"
            "        x1, y1 = poly[i]\n"
            "        x2, y2 = poly[(i + 1) % n]\n"
            "        cross = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)\n"
            "        if cross == 0 and min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2):\n"
            "            return (abs(dbl_area), True)\n"
            "    return (abs(dbl_area), inside)\n"
        ),
    },
    {
        "task_id": "math_simplex_rational_2var_or_gauss_det",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Exact Integer Matrix Determinant Modulo P (Bareiss / Modular Gauss)",
        "prompt": (
            "Given an `n x n` integer matrix `mat` and prime modulus `mod` (default `10**9 + 7`), compute "
            "`det(mat) % mod` in O(n^3) time."
        ),
        "entrypoint": "matrix_det_mod",
        "reference_complexity": "O(n^3) time, O(n^2) space",
        "tags": ["linear-algebra", "determinant", "modular-arithmetic"],
        "tests": [
            "assert matrix_det_mod([[1, 2], [3, 4]]) == (10**9 + 7 - 2)",
            "assert matrix_det_mod([[2, 1, 3], [0, 4, 5], [0, 0, 6]]) == 48",
            "assert matrix_det_mod([[1, 2], [2, 4]]) == 0",
            "assert matrix_det_mod([]) == 1",
        ],
        "reasoning": (
            "1. Reduce `mat` modulo `mod` into upper-triangular form using modular inverse `pow(pivot, mod - 2, mod)`.\n"
            "2. Swapping two rows flips the sign (`det = (-det) % mod`). If any column lacks a non-zero pivot, return `0`.\n"
            "3. Multiply diagonal elements modulo `mod`.\n"
            "4. Complexity: O(n^3) time and O(n^2) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def matrix_det_mod(mat: List[List[int]], mod: int = 1_000_000_007) -> int:\n"
            '    """Compute determinant of an n x n matrix modulo prime mod in O(n^3)."""\n'
            "    n = len(mat)\n"
            "    if n == 0:\n"
            "        return 1\n"
            "    a = [[x % mod for x in row] for row in mat]\n"
            "    det = 1\n"
            "    for col in range(n):\n"
            "        piv = -1\n"
            "        for r in range(col, n):\n"
            "            if a[r][col] != 0:\n"
            "                piv = r\n"
            "                break\n"
            "        if piv == -1:\n"
            "            return 0\n"
            "        if piv != col:\n"
            "            a[col], a[piv] = a[piv], a[col]\n"
            "            det = (-det) % mod\n"
            "        pv = a[col][col]\n"
            "        det = (det * pv) % mod\n"
            "        inv_pv = pow(pv, mod - 2, mod)\n"
            "        for r in range(col + 1, n):\n"
            "            if a[r][col] != 0:\n"
            "                fac = (a[r][col] * inv_pv) % mod\n"
            "                for c in range(col, n):\n"
            "                    a[r][c] = (a[r][c] - fac * a[col][c]) % mod\n"
            "    return det\n"
        ),
    },
    {
        "task_id": "math_kirchhoff_spanning_trees",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Count Spanning Trees of Any Graph via Kirchhoff's Matrix-Tree Theorem",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]` (parallel edges allowed, self-loops "
            "ignored), return the exact number of labeled spanning trees modulo `10**9 + 7` using Kirchhoff's "
            "Laplacian cofactor determinant."
        ),
        "entrypoint": "count_spanning_trees",
        "reference_complexity": "O(n^3) time, O(n^2) space",
        "tags": ["graph", "kirchhoff", "matrix-tree", "determinant"],
        "tests": [
            "assert count_spanning_trees(4, [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]) == 16",  # K_4 -> 4^2 = 16
            "assert count_spanning_trees(3, [(0,1),(1,2),(2,0)]) == 3",
            "assert count_spanning_trees(4, [(0,1),(2,3)]) == 0",
            "assert count_spanning_trees(1, []) == 1",
        ],
        "reasoning": (
            "1. Kirchhoff's Matrix-Tree Theorem: build the `n x n` Laplacian `L = D - A` (ignoring self-loops, adding "
            "`L[u][u] += 1, L[v][v] += 1, L[u][v] -= 1, L[v][u] -= 1` per edge).\n"
            "2. Delete any single row and column (say row/col `n - 1`) to form the `(n - 1) x (n - 1)` cofactor "
            "matrix, whose determinant modulo `10^9 + 7` equals the exact spanning tree count!\n"
            "3. Disconnected graphs have rank `< n - 1`, automatically yielding `0`.\n"
            "4. Complexity: O(n^3) time and O(n^2) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def count_spanning_trees(n: int, edges: List[Tuple[int, int]]) -> int:\n"
            '    """Count labeled spanning trees mod 1e9+7 via Kirchhoff Matrix-Tree theorem."""\n'
            "    if n <= 1:\n"
            "        return 1\n"
            "    mod = 1_000_000_007\n"
            "    lap = [[0] * n for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u != v:\n"
            "            lap[u][u] += 1\n"
            "            lap[v][v] += 1\n"
            "            lap[u][v] -= 1\n"
            "            lap[v][u] -= 1\n\n"
            "    m = n - 1\n"
            "    a = [[lap[i][j] % mod for j in range(m)] for i in range(m)]\n"
            "    det = 1\n"
            "    for col in range(m):\n"
            "        piv = -1\n"
            "        for r in range(col, m):\n"
            "            if a[r][col] != 0:\n"
            "                piv = r\n"
            "                break\n"
            "        if piv == -1:\n"
            "            return 0\n"
            "        if piv != col:\n"
            "            a[col], a[piv] = a[piv], a[col]\n"
            "            det = (-det) % mod\n"
            "        pv = a[col][col]\n"
            "        det = (det * pv) % mod\n"
            "        inv_pv = pow(pv, mod - 2, mod)\n"
            "        for r in range(col + 1, m):\n"
            "            if a[r][col] != 0:\n"
            "                fac = (a[r][col] * inv_pv) % mod\n"
            "                for c in range(col, m):\n"
            "                    a[r][c] = (a[r][c] - fac * a[col][c]) % mod\n"
            "    return det\n"
        ),
    },
    {
        "task_id": "math_burnside_necklace_count",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Count Distinct Necklaces Under Rotation (Burnside's Lemma + Euler Phi)",
        "prompt": (
            "Given `n >= 1` beads and `k >= 1` colors, return the number of distinct circular necklaces up to "
            "rotation modulo `10**9 + 7` using Burnside's Lemma."
        ),
        "entrypoint": "count_distinct_necklaces",
        "reference_complexity": "O(sqrt(n) log n) time, O(1) space",
        "tags": ["combinatorics", "burnside-lemma", "group-theory", "number-theory"],
        "tests": [
            "assert count_distinct_necklaces(4, 2) == 6",
            "assert count_distinct_necklaces(6, 2) == 14",
            "assert count_distinct_necklaces(1, 5) == 5",
            "assert count_distinct_necklaces(3, 3) == 11",
        ],
        "reasoning": (
            "1. Naive Burnside sums `k^gcd(i, n)` over `i = 1..n` in O(n). Grouping by divisor `d = gcd(i, n)` "
            "collapses it to O(sqrt(n)): `1/n * sum_{d | n} phi(n / d) * k^d (mod 10^9 + 7)`!\n"
            "2. Compute `phi(m)` in O(sqrt(m)) by factoring `m`, and multiply the final sum by `pow(n, mod - 2, mod)`.\n"
            "3. Complexity: O(sqrt(n) * log n) time even for `n = 10^12`!"
        ),
        "code": (
            "import math\n\n\n"
            "def _phi(m: int) -> int:\n"
            "    res = m\n"
            "    x = m\n"
            "    p = 2\n"
            "    while p * p <= x:\n"
            "        if x % p == 0:\n"
            "            while x % p == 0:\n"
            "                x //= p\n"
            "            res -= res // p\n"
            "        p += 1\n"
            "    if x > 1:\n"
            "        res -= res // x\n"
            "    return res\n\n\n"
            "def count_distinct_necklaces(n: int, k: int) -> int:\n"
            '    """Count rotation-distinct n-bead k-color necklaces mod 1e9+7 via Burnside."""\n'
            "    mod = 1_000_000_007\n"
            "    total = 0\n"
            "    for d in range(1, math.isqrt(n) + 1):\n"
            "        if n % d == 0:\n"
            "            total = (total + _phi(n // d) * pow(k, d, mod)) % mod\n"
            "            other = n // d\n"
            "            if other != d:\n"
            "                total = (total + _phi(n // other) * pow(k, other, mod)) % mod\n"
            "    return (total * pow(n, mod - 2, mod)) % mod\n"
        ),
    },
    {
        "task_id": "math_lagrange_interpolation_mod",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Exact Lagrange Polynomial Evaluation Modulo Prime P",
        "prompt": (
            "Given `k` distinct sample points `[(x_0, y_0), ..., (x_{k-1}, y_{k-1})]` and query `x_eval`, "
            "evaluate the unique degree `< k` interpolating polynomial `P(x_eval) % mod` (`mod = 10**9 + 7`)."
        ),
        "entrypoint": "lagrange_eval_mod",
        "reference_complexity": "O(k^2) time, O(k) space",
        "tags": ["number-theory", "lagrange-interpolation", "polynomial"],
        "tests": [
            "assert lagrange_eval_mod([(0, 1), (1, 3), (2, 7)], 5) == 31",  # x^2 + x + 1 at x=5 -> 31
            "assert lagrange_eval_mod([(1, 10), (2, 20)], 2) == 20",
            "assert lagrange_eval_mod([(3, 42)], 999) == 42",
        ],
        "reasoning": (
            "1. If `x_eval` equals any `x_i`, return `y_i % mod` directly.\n"
            "2. Otherwise compute `sum_i y_i * prod_{j != i} (x_eval - x_j) * (x_i - x_j)^(-1) (mod P)`.\n"
            "3. Multiplying each denominator product once before calling `pow(denom, mod - 2, mod)` uses just `k` "
            "modular inversions total instead of `k^2`!\n"
            "4. Complexity: O(k^2) time and O(k) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def lagrange_eval_mod(\n"
            "    points: List[Tuple[int, int]],\n"
            "    x_eval: int,\n"
            "    mod: int = 1_000_000_007,\n"
            ") -> int:\n"
            '    """Evaluate unique degree < k interpolating polynomial at x_eval modulo prime mod."""\n'
            "    for xi, yi in points:\n"
            "        if xi % mod == x_eval % mod:\n"
            "            return yi % mod\n"
            "    total = 0\n"
            "    k = len(points)\n"
            "    for i in range(k):\n"
            "        xi, yi = points[i]\n"
            "        num = yi % mod\n"
            "        den = 1\n"
            "        for j in range(k):\n"
            "            if i == j:\n"
            "                continue\n"
            "            xj = points[j][0]\n"
            "            num = (num * (x_eval - xj)) % mod\n"
            "            den = (den * (xi - xj)) % mod\n"
            "        total = (total + num * pow(den, mod - 2, mod)) % mod\n"
            "    return total\n"
        ),
    },
    {
        "task_id": "geom_rotating_calipers_diameter",
        "category": "geometry",
        "difficulty": "hard",
        "title": "Farthest Pair of 2D Points via Convex Hull + Rotating Calipers",
        "prompt": (
            "Given `n >= 2` 2D integer points `[(x, y), ...]`, return the maximum squared Euclidean distance "
            "between any two points in O(n log n) time."
        ),
        "entrypoint": "max_pair_dist_sq",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["geometry", "convex-hull", "rotating-calipers"],
        "tests": [
            "assert max_pair_dist_sq([(0,0),(0,3),(4,0)]) == 25",
            "assert max_pair_dist_sq([(1,1),(1,1)]) == 0",
            "assert max_pair_dist_sq([(0,0),(1,1),(5,5),(2,3),(-1,2)]) == 50",
        ],
        "reasoning": (
            "1. The farthest pair among any finite 2D point set always lies on its strict convex hull.\n"
            "2. Build the CCW convex hull `h` of size `m` via Andrew's Monotone Chain in O(n log n).\n"
            "3. Sweep antipodal vertex `j` forward around `h` while triangle area `|cross(h[i], h[i+1], h[j+1])| > "
            "|cross(h[i], h[i+1], h[j])|`, updating max squared distance in O(m) total time!\n"
            "4. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n"
            "Pt = Tuple[int, int]\n\n\n"
            "def max_pair_dist_sq(points: List[Pt]) -> int:\n"
            '    """Compute maximum squared Euclidean distance among 2D points via rotating calipers."""\n'
            "    pts = sorted(set(points))\n"
            "    if len(pts) <= 1:\n"
            "        return 0\n\n"
            "    def cross(o: Pt, a: Pt, b: Pt) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n\n"
            "    def dist_sq(a: Pt, b: Pt) -> int:\n"
            "        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2\n\n"
            "    lower: List[Pt] = []\n"
            "    for p in pts:\n"
            "        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:\n"
            "            lower.pop()\n"
            "        lower.append(p)\n"
            "    upper: List[Pt] = []\n"
            "    for p in reversed(pts):\n"
            "        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:\n"
            "            upper.pop()\n"
            "        upper.append(p)\n"
            "    hull = lower[:-1] + upper[:-1]\n"
            "    m = len(hull)\n"
            "    if m == 2:\n"
            "        return dist_sq(hull[0], hull[1])\n\n"
            "    best = 0\n"
            "    j = 1\n"
            "    for i in range(m):\n"
            "        ni = (i + 1) % m\n"
            "        while abs(cross(hull[i], hull[ni], hull[(j + 1) % m])) > abs(cross(hull[i], hull[ni], hull[j])):\n"
            "            j = (j + 1) % m\n"
            "        d1 = dist_sq(hull[i], hull[j])\n"
            "        d2 = dist_sq(hull[ni], hull[j])\n"
            "        if d1 > best:\n"
            "            best = d1\n"
            "        if d2 > best:\n"
            "            best = d2\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "math_stern_brocot_rational_approx",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Best Rational Approximation with Denominator <= MaxDen (Continued Fractions / Farey)",
        "prompt": (
            "Given target rational `num / den` (`num >= 0, den >= 1`) and maximum allowed denominator `max_den >= 1`, "
            "return `(best_p, best_q)` (`1 <= best_q <= max_den`, `gcd(best_p, best_q) == 1`) minimizing `|num/den - best_p/best_q|` "
            "(breaking ties by smaller denominator)."
        ),
        "entrypoint": "best_rational_approx",
        "reference_complexity": "O(log(den)) time via Stern-Brocot / Fractions limit_denominator logic",
        "tags": ["number-theory", "continued-fractions", "stern-brocot"],
        "tests": [
            "assert best_rational_approx(355, 113, 10) == (22, 7)",
            "assert best_rational_approx(314159, 100000, 1000) == (355, 113)",
            "assert best_rational_approx(2, 4, 1) == (0, 1) or best_rational_approx(2, 4, 1) == (1, 1)",
            "assert best_rational_approx(1, 3, 10) == (1, 3)",
        ],
        "reasoning": (
            "1. Using Python's continued fraction expansion (or `fractions.Fraction(num, den).limit_denominator(max_den)` "
            "logic derived from semi-convergents), find the exact closest mediant / semi-convergent with `q <= max_den`.\n"
            "2. Specifically, walk the Euclidean continued fraction `(p0, q0), (p1, q1)` until the next convergent's "
            "denominator `a * q1 + q0 > max_den`; compute `k = (max_den - q0) // q1` to form semi-convergent "
            "`(k * p1 + p0, k * q1 + q0)` and compare exact cross-multiplied distances against `(p1, q1)`.\n"
            "3. Complexity: O(log(den)) time and O(1) space."
        ),
        "code": (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def best_rational_approx(num: int, den: int, max_den: int) -> Tuple[int, int]:\n"
            '    """Find closest fraction p/q (1 <= q <= max_den) to num/den via continued fractions."""\n'
            "    g = math.gcd(num, den)\n"
            "    n, d = num // g, den // g\n"
            "    if d <= max_den:\n"
            "        return (n, d)\n\n"
            "    p0, q0, p1, q1 = 0, 1, 1, 0\n"
            "    rn, rd = n, d\n"
            "    while True:\n"
            "        a = rn // rd\n"
            "        q2 = q0 + a * q1\n"
            "        if q2 > max_den:\n"
            "            break\n"
            "        p0, p1 = p1, p0 + a * p1\n"
            "        q0, q1 = q1, q2\n"
            "        rn, rd = rd, rn - a * rd\n\n"
            "    k = (max_den - q0) // q1\n"
            "    cand_p = p0 + k * p1\n"
            "    cand_q = q0 + k * q1\n"
            "    # Compare |n/d - cand_p/cand_q| vs |n/d - p1/q1|\n"
            "    err_cand = abs(n * cand_q - cand_p * d) * q1\n"
            "    err_p1 = abs(n * q1 - p1 * d) * cand_q\n"
            "    if err_cand < err_p1 or (err_cand == err_p1 and cand_q < q1):\n"
            "        return (cand_p, cand_q)\n"
            "    return (p1, q1)\n"
        ),
    },
    {
        "task_id": "prob_dp_expected_dice_rolls",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Exact Number of Ways to Roll Target Sum with D Fair K-Sided Dice",
        "prompt": (
            "Given `d >= 1` dice, `faces >= 1` sides (`1..faces`), and `target`, return the exact number of "
            "ordered outcomes summing to `target` modulo `10**9 + 7` in O(d * target) time (NOT O(d * target * faces))."
        ),
        "entrypoint": "dice_sum_ways",
        "reference_complexity": "O(d * target) time via sliding-window prefix sum, O(target) space",
        "tags": ["dp", "sliding-window", "combinatorics"],
        "tests": [
            "assert dice_sum_ways(1, 6, 3) == 1",
            "assert dice_sum_ways(2, 6, 7) == 6",
            "assert dice_sum_ways(30, 30, 500) == 222616187",
            "assert dice_sum_ways(2, 6, 1) == 0",
        ],
        "reasoning": (
            "1. Naive DP takes O(d * target * faces) time because `new_dp[s] = sum_{f=1..faces} dp[s - f]`.\n"
            "2. Maintain a sliding window sum `win` over the previous row: as `s` increases by 1, add `dp[s - 1]` "
            "and subtract `dp[s - 1 - faces]` (if `s - 1 - faces >= 0`) in O(1) per cell!\n"
            "3. Complexity: O(d * target) time and O(target) space."
        ),
        "code": (
            "def dice_sum_ways(d: int, faces: int, target: int) -> int:\n"
            '    """Count ordered dice roll outcomes summing to target mod 1e9+7 in O(d * target)."""\n'
            "    if target < d or target > d * faces:\n"
            "        return 0\n"
            "    mod = 1_000_000_007\n"
            "    dp = [0] * (target + 1)\n"
            "    dp[0] = 1\n"
            "    for _ in range(d):\n"
            "        nxt = [0] * (target + 1)\n"
            "        win = 0\n"
            "        for s in range(1, target + 1):\n"
            "            win = (win + dp[s - 1]) % mod\n"
            "            if s - 1 - faces >= 0:\n"
            "                win = (win - dp[s - 1 - faces]) % mod\n"
            "            nxt[s] = win\n"
            "        dp = nxt\n"
            "    return dp[target]\n"
        ),
    },
    {
        "task_id": "math_gray_code_sequence",
        "category": "number_theory",
        "difficulty": "easy",
        "title": "N-Bit Binary Reflected Gray Code & Inverse Rank",
        "prompt": (
            "Given `n >= 1`, implement `gray_code_and_rank(n: int, x: int) -> tuple[list[int], int]` returning "
            "the full `2^n` reflected Gray code sequence (`0..2^n-1` where consecutive codes differ in 1 bit) AND "
            "the 0-based index of integer `x` in that Gray code sequence."
        ),
        "entrypoint": "gray_code_and_rank",
        "reference_complexity": "O(2^n + n) time",
        "tags": ["bitwise", "gray-code", "combinatorics"],
        "tests": [
            "seq, idx = gray_code_and_rank(2, 2); assert seq == [0, 1, 3, 2] and idx == 3",
            "seq, idx = gray_code_and_rank(3, 5); assert len(seq) == 8 and seq[idx] == 5 and all((a ^ b).bit_count() == 1 for a, b in zip(seq, seq[1:] + [seq[0]]))",
        ],
        "reasoning": (
            "1. The `i`-th Gray code is `g(i) = i ^ (i >> 1)`.\n"
            "2. The exact inverse mapping from Gray code `g` back to rank `i` accumulates suffix XORs: shift `g` right "
            "repeatedly and XOR into `res` until 0.\n"
            "3. Complexity: O(2^n) to build sequence, O(log x) to invert."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def gray_code_and_rank(n: int, x: int) -> Tuple[List[int], int]:\n"
            '    """Return n-bit reflected Gray code sequence and 0-based index of x."""\n'
            "    seq = [i ^ (i >> 1) for i in range(1 << n)]\n"
            "    rank = 0\n"
            "    cur = x\n"
            "    while cur:\n"
            "        rank ^= cur\n"
            "        cur >>= 1\n"
            "    return (seq, rank)\n"
        ),
    },
    {
        "task_id": "math_count_inversions_fenwick_coord",
        "category": "data_structures",
        "difficulty": "medium",
        "title": "Count Smaller Numbers After Self (Coordinate-Compressed Fenwick Tree)",
        "prompt": (
            "Given a list of arbitrary integers `nums`, return a list `counts` where `counts[i]` is the number "
            "of indices `j > i` such that `nums[j] < nums[i]`."
        ),
        "entrypoint": "count_smaller_after_self",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["fenwick-tree", "coordinate-compression", "inversions"],
        "tests": [
            "assert count_smaller_after_self([5, 2, 6, 1]) == [2, 1, 1, 0]",
            "assert count_smaller_after_self([-1, -1]) == [0, 0]",
            "assert count_smaller_after_self([]) == []",
            "assert count_smaller_after_self([10, 9, 8, 7]) == [3, 2, 1, 0]",
        ],
        "reasoning": (
            "1. Coordinate-compress unique sorted values of `nums` into `1..m`.\n"
            "2. Scan `nums` from right to left using a Fenwick Tree over `1..m`: query `prefix_sum(rank - 1)` for "
            "strictly smaller elements seen so far to the right, then `add(rank, 1)`.\n"
            "3. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "from typing import Dict, List\n\n\n"
            "def count_smaller_after_self(nums: List[int]) -> List[int]:\n"
            '    """Return per-index count of strictly smaller elements to the right in O(n log n)."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    uniq = sorted(set(nums))\n"
            "    rank_of: Dict[int, int] = {v: i + 1 for i, v in enumerate(uniq)}\n"
            "    m = len(uniq)\n"
            "    bit = [0] * (m + 1)\n\n"
            "    def add(i: int) -> None:\n"
            "        while i <= m:\n"
            "            bit[i] += 1\n"
            "            i += i & -i\n\n"
            "    def prefix(i: int) -> int:\n"
            "        s = 0\n"
            "        while i > 0:\n"
            "            s += bit[i]\n"
            "            i -= i & -i\n"
            "        return s\n\n"
            "    out = [0] * n\n"
            "    for i in range(n - 1, -1, -1):\n"
            "        r = rank_of[nums[i]]\n"
            "        out[i] = prefix(r - 1)\n"
            "        add(r)\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "geom_voronoi_sweep_or_k_closest",
        "category": "geometry",
        "difficulty": "medium",
        "title": "2D KD-Tree Exact Nearest Neighbor Search",
        "prompt": (
            "Implement `KDTree2D(points: list[tuple[int, int]])` supporting `nearest(query: tuple[int, int]) -> tuple[int, int]` "
            "returning a point in `points` minimizing squared Euclidean distance to `query`."
        ),
        "entrypoint": "KDTree2D",
        "reference_complexity": "O(n log n) build, O(log n) typical query",
        "tags": ["geometry", "kd-tree", "spatial-index"],
        "tests": [
            "kd = KDTree2D([(2,3),(5,4),(9,6),(4,7),(8,1),(7,2)]); assert kd.nearest((9, 2)) == (7, 2) or kd.nearest((9, 2)) == (8, 1); assert kd.nearest((8, 1)) == (8, 1)",
            "kd = KDTree2D([(0,0),(10,10),(10,0),(0,10)]); assert kd.nearest((2, 1)) == (0, 0) and kd.nearest((8, 9)) == (10, 10)",
        ],
        "reasoning": (
            "1. Build a balanced 2D KD-Tree recursively alternating split axis `depth % 2` (x vs y) at the median.\n"
            "2. Search `nearest(q)`: recurse into the near subtree first, update `(best_d2, best_pt)`, and prune the "
            "far subtree unless `(q[axis] - split_pt[axis])^2 < best_d2`!\n"
            "3. Using squared integer distances prevents floating-point rounding bugs.\n"
            "4. Complexity: O(n log n) build, fast spatial pruning on queries."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n"
            "Pt = Tuple[int, int]\n\n\n"
            "class _KDNode:\n"
            "    __slots__ = ('pt', 'axis', 'left', 'right')\n\n"
            "    def __init__(self, pt: Pt, axis: int, left: Optional['_KDNode'], right: Optional['_KDNode']) -> None:\n"
            "        self.pt = pt\n"
            "        self.axis = axis\n"
            "        self.left = left\n"
            "        self.right = right\n\n\n"
            "class KDTree2D:\n"
            '    """Balanced 2D KD-Tree for exact nearest-neighbor queries."""\n\n'
            "    def __init__(self, points: List[Pt]) -> None:\n"
            "        if not points:\n"
            "            raise ValueError('points must be non-empty')\n"
            "        self._root = self._build(list(points), 0)\n\n"
            "    def _build(self, pts: List[Pt], depth: int) -> Optional[_KDNode]:\n"
            "        if not pts:\n"
            "            return None\n"
            "        axis = depth & 1\n"
            "        pts.sort(key=lambda p: p[axis])\n"
            "        mid = len(pts) // 2\n"
            "        return _KDNode(pts[mid], axis, self._build(pts[:mid], depth + 1), self._build(pts[mid + 1 :], depth + 1))\n\n"
            "    def nearest(self, query: Pt) -> Pt:\n"
            "        best_pt = self._root.pt  # type: ignore[union-attr]\n"
            "        best_d2 = (best_pt[0] - query[0]) ** 2 + (best_pt[1] - query[1]) ** 2\n\n"
            "        def dfs(node: Optional[_KDNode]) -> None:\n"
            "            nonlocal best_pt, best_d2\n"
            "            if node is None:\n"
            "                return\n"
            "            dx = node.pt[0] - query[0]\n"
            "            dy = node.pt[1] - query[1]\n"
            "            d2 = dx * dx + dy * dy\n"
            "            if d2 < best_d2:\n"
            "                best_d2 = d2\n"
            "                best_pt = node.pt\n"
            "            diff = query[node.axis] - node.pt[node.axis]\n"
            "            first, second = (node.left, node.right) if diff <= 0 else (node.right, node.left)\n"
            "            dfs(first)\n"
            "            if diff * diff < best_d2:\n"
            "                dfs(second)\n\n"
            "        dfs(self._root)\n"
            "        return best_pt\n"
        ),
    },
    {
        "task_id": "math_fast_walsh_hadamard_xor_conv",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "XOR Convolution via Fast Walsh-Hadamard Transform (FWHT)",
        "prompt": (
            "Given two frequency arrays `a` and `b` of length `N = 2^k` (`N >= 1`), compute `c` where "
            "`c[x] = sum_{i ^ j == x} a[i] * b[j]` in O(N log N) time using in-place FWHT."
        ),
        "entrypoint": "xor_convolution",
        "reference_complexity": "O(N log N) time, O(N) space",
        "tags": ["fwht", "bitwise", "convolution", "number-theory"],
        "tests": [
            "assert xor_convolution([1, 2], [3, 4]) == [11, 10]",
            "assert xor_convolution([1, 0, 1, 0], [0, 1, 0, 1]) == [0, 2, 0, 2]",
            "assert xor_convolution([5], [7]) == [35]",
        ],
        "reasoning": (
            "1. Just as FFT diagonalizes cyclic convolution, the Fast Walsh-Hadamard Transform (FWHT) diagonalizes "
            "bitwise XOR convolution in O(N log N)!\n"
            "2. Butterfly step for block size `2 * step`: `(u, v) -> (u + v, u - v)`; inverse transform simply "
            "divides every element by `N` (`// n`) at the end.\n"
            "3. Complexity: O(N log N) time and O(N) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def xor_convolution(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Compute exact bitwise XOR convolution of length-2^k lists via FWHT."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n\n"
            "    def fwht(arr: List[int], invert: bool) -> None:\n"
            "        step = 1\n"
            "        while step < n:\n"
            "            for i in range(0, n, step * 2):\n"
            "                for j in range(step):\n"
            "                    u = arr[i + j]\n"
            "                    v = arr[i + j + step]\n"
            "                    arr[i + j] = u + v\n"
            "                    arr[i + j + step] = u - v\n"
            "            step <<= 1\n"
            "        if invert:\n"
            "            for i in range(n):\n"
            "                arr[i] //= n\n\n"
            "    fa = list(a)\n"
            "    fb = list(b)\n"
            "    fwht(fa, False)\n"
            "    fwht(fb, False)\n"
            "    for i in range(n):\n"
            "        fa[i] *= fb[i]\n"
            "    fwht(fa, True)\n"
            "    return fa\n"
        ),
    },
    {
        "task_id": "math_count_coprime_pairs_mobius",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Count Coprime Pairs in Array via Mobius Inversion",
        "prompt": (
            "Given a list of positive integers `nums` (`1 <= x <= 10^5`), return the number of index pairs "
            "`i < j` such that `gcd(nums[i], nums[j]) == 1` in O(M log M + n) time where `M = max(nums)`."
        ),
        "entrypoint": "count_coprime_pairs",
        "reference_complexity": "O(M log M + n) time, O(M) space",
        "tags": ["number-theory", "mobius-inversion", "sieve"],
        "tests": [
            "assert count_coprime_pairs([]) == 0",
            "assert count_coprime_pairs([1, 1, 1]) == 3",
            "assert count_coprime_pairs([2, 3, 4, 6]) == 2",  # (2,3), (3,4)
            "assert count_coprime_pairs([6, 10, 15]) == 0",
        ],
        "reasoning": (
            "1. Using Mobius identity `[gcd(a, b) == 1] = sum_{d | gcd(a, b)} mu[d]`, reverse summation order: "
            "`ans = sum_{d=1..M} mu[d] * C(multiples_of_d, 2)`!\n"
            "2. Count frequencies `freq[x]` and compute `cnt_mult[d] = sum(freq[m] for m = d, 2d, ...)` in O(M log M).\n"
            "3. Compute `mu[1..M]` via linear sieve and accumulate `mu[d] * c * (c - 1) // 2`.\n"
            "4. Complexity: O(M log M + n) time and O(M) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def count_coprime_pairs(nums: List[int]) -> int:\n"
            '    """Count pairs (i < j) with gcd(nums[i], nums[j]) == 1 via Mobius inversion."""\n'
            "    if len(nums) < 2:\n"
            "        return 0\n"
            "    max_v = max(nums)\n"
            "    freq = [0] * (max_v + 1)\n"
            "    for x in nums:\n"
            "        freq[x] += 1\n\n"
            "    mu = [0] * (max_v + 1)\n"
            "    is_comp = [False] * (max_v + 1)\n"
            "    primes: List[int] = []\n"
            "    mu[1] = 1\n"
            "    for i in range(2, max_v + 1):\n"
            "        if not is_comp[i]:\n"
            "            primes.append(i)\n"
            "            mu[i] = -1\n"
            "        for p in primes:\n"
            "            ip = i * p\n"
            "            if ip > max_v:\n"
            "                break\n"
            "            is_comp[ip] = True\n"
            "            if i % p == 0:\n"
            "                mu[ip] = 0\n"
            "                break\n"
            "            mu[ip] = -mu[i]\n\n"
            "    total = 0\n"
            "    for d in range(1, max_v + 1):\n"
            "        if mu[d] == 0:\n"
            "            continue\n"
            "        c = 0\n"
            "        for m in range(d, max_v + 1, d):\n"
            "            c += freq[m]\n"
            "        if c >= 2:\n"
            "            total += mu[d] * (c * (c - 1) // 2)\n"
            "    return total\n"
        ),
    },
    {
        "task_id": "geom_sweep_line_overlapping_segments",
        "category": "intervals_greedy",
        "difficulty": "medium",
        "title": "Maximum Weighted Overlapping 1D Intervals (Event Sweep)",
        "prompt": (
            "Given weighted closed intervals `[(start, end, weight), ...]` (`start <= end`), return `(max_weight, best_x)` "
            "where `best_x` is the smallest coordinate covered by intervals whose weights sum to `max_weight`."
        ),
        "entrypoint": "max_overlap_point",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["sweep-line", "intervals", "events"],
        "tests": [
            "assert max_overlap_point([]) == (0, 0)",
            "assert max_overlap_point([(1, 4, 5), (2, 5, 3), (4, 6, 4)]) == (12, 4)",
            "assert max_overlap_point([(1, 3, 2), (3, 5, 2)]) == (4, 3)",
        ],
        "reasoning": (
            "1. Because intervals are CLOSED `[start, end]`, an interval starting at `x` MUST be added BEFORE an "
            "interval ending at `x` is removed! Sort events by `(x, -delta)` so `+weight` precedes `-weight` at equal `x`.\n"
            "2. Sweep through sorted events, updating `best_w` and `best_x` only when `active > best_w` (strict `>` "
            "preserves smallest coordinate on ties!).\n"
            "3. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def max_overlap_point(intervals: List[Tuple[int, int, int]]) -> Tuple[int, int]:\n"
            '    """Find (max_weight, smallest_x) across closed weighted intervals."""\n'
            "    if not intervals:\n"
            "        return (0, 0)\n"
            "    events: List[Tuple[int, int]] = []\n"
            "    for s, e, w in intervals:\n"
            "        events.append((s, -w))  # negative second key so +w sorts BEFORE end events\n"
            "        events.append((e, w))\n"
            "    events.sort()\n"
            "    active = 0\n"
            "    best_w = -1\n"
            "    best_x = 0\n"
            "    for x, signed_w in events:\n"
            "        active += -signed_w\n"
            "        if active > best_w:\n"
            "            best_w = active\n"
            "            best_x = x\n"
            "    return (best_w, best_x)\n"
        ),
    },
    {
        "task_id": "prob_alias_or_markov_steady_state",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Exact Steady-State Distribution of Ergodic Markov Chain (Rational)",
        "prompt": (
            "Given an `n x n` row-stochastic transition matrix `P` of `fractions.Fraction` values with a unique "
            "stationary distribution `pi * P = pi` and `sum(pi) = 1`, compute `pi` exactly as a list of `Fraction`s."
        ),
        "entrypoint": "stationary_distribution",
        "reference_complexity": "O(n^3) exact Gaussian elimination",
        "tags": ["probability", "markov-chain", "linear-algebra", "exact-fraction"],
        "tests": [
            "from fractions import Fraction as F; P = [[F(1,2), F(1,2)], [F(1,4), F(3,4)]]; assert stationary_distribution(P) == [F(1, 3), F(2, 3)]",
            "from fractions import Fraction as F; P = [[F(0), F(1), F(0)], [F(0), F(0), F(1)], [F(1), F(0), F(0)]]; assert stationary_distribution(P) == [F(1, 3), F(1, 3), F(1, 3)]",
        ],
        "reasoning": (
            "1. Stationary distribution solves `(P^T - I) * pi = 0` subject to `sum(pi) = 1`.\n"
            "2. Replace the redundant last equation with the normalization row `[1, 1, ..., 1 | 1]` to obtain a "
            "full-rank `n x (n + 1)` augmented system.\n"
            "3. Solve via exact `Fraction` Gauss-Jordan elimination.\n"
            "4. Complexity: O(n^3) exact rational operations."
        ),
        "code": (
            "from fractions import Fraction\n"
            "from typing import List\n\n\n"
            "def stationary_distribution(p_mat: List[List[Fraction]]) -> List[Fraction]:\n"
            '    """Compute exact rational stationary distribution pi = pi * P."""\n'
            "    n = len(p_mat)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    mat: List[List[Fraction]] = []\n"
            "    for i in range(n - 1):\n"
            "        row = [p_mat[j][i] - (1 if i == j else 0) for j in range(n)] + [Fraction(0)]\n"
            "        mat.append(row)\n"
            "    mat.append([Fraction(1)] * n + [Fraction(1)])\n\n"
            "    for col in range(n):\n"
            "        piv = next(r for r in range(col, n) if mat[r][col] != 0)\n"
            "        mat[col], mat[piv] = mat[piv], mat[col]\n"
            "        pv = mat[col][col]\n"
            "        for c in range(col, n + 1):\n"
            "            mat[col][c] /= pv\n"
            "        for r in range(n):\n"
            "            if r != col and mat[r][col] != 0:\n"
            "                fac = mat[r][col]\n"
            "                for c in range(col, n + 1):\n"
            "                    mat[r][c] -= fac * mat[col][c]\n"
            "    return [mat[i][n] for i in range(n)]\n"
        ),
    },
    {
        "task_id": "math_simpson_adaptive_integral",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Adaptive Simpson Numerical Integration",
        "prompt": (
            "Implement `adaptive_simpson(fn, a: float, b: float, tol: float = 1e-9) -> float` computing the "
            "definite integral of `fn` on `[a, b]` using recursive Adaptive Simpson's Rule with error bound `|S2 - S1| / 15 < tol`."
        ),
        "entrypoint": "adaptive_simpson",
        "reference_complexity": "Adaptive subinterval refinement, O(1) per smooth region",
        "tags": ["numerical", "integration", "simpson", "recursion"],
        "tests": [
            "import math; assert abs(adaptive_simpson(math.sin, 0.0, math.pi) - 2.0) < 1e-8",
            "assert abs(adaptive_simpson(lambda x: x * x * x, 0.0, 2.0) - 4.0) < 1e-9",
            "import math; assert abs(adaptive_simpson(lambda x: math.exp(-x * x), -3.0, 3.0) - math.sqrt(math.pi)) < 1e-4",
        ],
        "reasoning": (
            "1. Standard Simpson's rule over `[a, b]` is `S(a, b) = (b - a)/6 * (f(a) + 4*f(mid) + f(b))`.\n"
            "2. Bisect at `mid` into `S_left` and `S_right`; Richardson error estimate is `|S_left + S_right - S| / 15`.\n"
            "3. When below `tol`, return `S_left + S_right + (S_left + S_right - S) / 15` (one extra accuracy order!). "
            "Otherwise recurse with `tol / 2` up to max depth `20`.\n"
            "4. Complexity: Exponentially fewer evaluations than uniform grids on localized peaks."
        ),
        "code": (
            "from typing import Callable\n\n\n"
            "def adaptive_simpson(\n"
            "    fn: Callable[[float], float],\n"
            "    a: float,\n"
            "    b: float,\n"
            "    tol: float = 1e-9,\n"
            ") -> float:\n"
            '    """Integrate fn on [a, b] via recursive Adaptive Simpson rule."""\n'
            "    def simp(l: float, r: float, fl: float, fm: float, fr: float) -> float:\n"
            "        return (r - l) * (fl + 4.0 * fm + fr) / 6.0\n\n"
            "    def rec(l: float, r: float, fl: float, fm: float, fr: float, s_whole: float, eps: float, depth: int) -> float:\n"
            "        mid = 0.5 * (l + r)\n"
            "        lm = 0.5 * (l + mid)\n"
            "        rm = 0.5 * (mid + r)\n"
            "        flm = fn(lm)\n"
            "        frm = fn(rm)\n"
            "        s_left = simp(l, mid, fl, flm, fm)\n"
            "        s_right = simp(mid, r, fm, frm, fr)\n"
            "        delta = s_left + s_right - s_whole\n"
            "        if depth <= 0 or abs(delta) <= 15.0 * eps:\n"
            "            return s_left + s_right + delta / 15.0\n"
            "        return (\n"
            "            rec(l, mid, fl, flm, fm, s_left, eps * 0.5, depth - 1)\n"
            "            + rec(mid, r, fm, frm, fr, s_right, eps * 0.5, depth - 1)\n"
            "        )\n\n"
            "    fa, fb = fn(a), fn(b)\n"
            "    fm = fn(0.5 * (a + b))\n"
            "    return rec(a, b, fa, fm, fb, simp(a, b, fa, fm, fb), tol, 20)\n"
        ),
    },
    {
        "task_id": "math_karatsuba_bigint_mul",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Decimal Digit-List Karatsuba Multiplication",
        "prompt": (
            "Implement `karatsuba_str_mul(a: str, b: str) -> str` multiplying two non-negative decimal integer "
            "strings without converting the full strings via `int(a) * int(b)` (base-10 Karatsuba divide & conquer)."
        ),
        "entrypoint": "karatsuba_str_mul",
        "reference_complexity": "O(n^1.585) time, O(n) space",
        "tags": ["divide-and-conquer", "karatsuba", "big-integer"],
        "tests": [
            "assert karatsuba_str_mul('12345678901234567890', '98765432109876543210') == str(12345678901234567890 * 98765432109876543210)",
            "assert karatsuba_str_mul('0', '999999') == '0'",
            "assert karatsuba_str_mul('999', '999') == '998001'",
        ],
        "reasoning": (
            "1. Represent numbers in little-endian base-10000 (`B = 10^4`) digit limbs so base-case schoolbook "
            "chunks run fast and carry propagation stays clean.\n"
            "2. Karatsuba identity splits at `m = len // 2`: `A = a1 * B^m + a0`, `B = b1 * B^m + b0` -> "
            "`z0 = a0*b0`, `z2 = a1*b1`, `z1 = (a0 + a1)*(b0 + b1) - z0 - z2` using 3 recursive multiplications instead of 4!\n"
            "3. Normalize carries and format back to decimal string.\n"
            "4. Complexity: O(n^log2(3)) = O(n^1.585) time."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def karatsuba_str_mul(a: str, b: str) -> str:\n"
            '    """Multiply two non-negative decimal strings via base-10000 Karatsuba."""\n'
            "    if a == '0' or b == '0':\n"
            "        return '0'\n"
            "    base = 10000\n\n"
            "    def to_limbs(s: str) -> List[int]:\n"
            "        out: List[int] = []\n"
            "        for i in range(len(s), 0, -4):\n"
            "            out.append(int(s[max(0, i - 4) : i]))\n"
            "        return out\n\n"
            "    def add_l(x: List[int], y: List[int]) -> List[int]:\n"
            "        n = max(len(x), len(y))\n"
            "        res = [0] * n\n"
            "        carry = 0\n"
            "        for i in range(n):\n"
            "            s = carry + (x[i] if i < len(x) else 0) + (y[i] if i < len(y) else 0)\n"
            "            res[i] = s % base\n"
            "            carry = s // base\n"
            "        if carry:\n"
            "            res.append(carry)\n"
            "        return res\n\n"
            "    def sub_l(x: List[int], y: List[int]) -> List[int]:\n"
            "        res = list(x)\n"
            "        borrow = 0\n"
            "        for i in range(len(y)):\n"
            "            d = res[i] - y[i] - borrow\n"
            "            if d < 0:\n"
            "                d += base\n"
            "                borrow = 1\n"
            "            else:\n"
            "                borrow = 0\n"
            "            res[i] = d\n"
            "        i = len(y)\n"
            "        while borrow and i < len(res):\n"
            "            d = res[i] - borrow\n"
            "            if d < 0:\n"
            "                d += base\n"
            "                borrow = 1\n"
            "            else:\n"
            "                borrow = 0\n"
            "            res[i] = d\n"
            "            i += 1\n"
            "        while len(res) > 1 and res[-1] == 0:\n"
            "            res.pop()\n"
            "        return res\n\n"
            "    def mul_l(x: List[int], y: List[int]) -> List[int]:\n"
            "        nx, ny = len(x), len(y)\n"
            "        if nx <= 16 or ny <= 16:\n"
            "            res = [0] * (nx + ny)\n"
            "            for i, xi in enumerate(x):\n"
            "                carry = 0\n"
            "                for j, yj in enumerate(y):\n"
            "                    cur = res[i + j] + xi * yj + carry\n"
            "                    res[i + j] = cur % base\n"
            "                    carry = cur // base\n"
            "                res[i + ny] += carry\n"
            "            while len(res) > 1 and res[-1] == 0:\n"
            "                res.pop()\n"
            "            return res\n"
            "        m = max(nx, ny) // 2\n"
            "        x0, x1 = x[:m], x[m:] or [0]\n"
            "        y0, y1 = y[:m], y[m:] or [0]\n"
            "        z0 = mul_l(x0, y0)\n"
            "        z2 = mul_l(x1, y1)\n"
            "        z1 = sub_l(sub_l(mul_l(add_l(x0, x1), add_l(y0, y1)), z0), z2)\n"
            "        out = [0] * max(len(z0), len(z1) + m, len(z2) + 2 * m)\n"
            "        for i, v in enumerate(z0):\n"
            "            out[i] += v\n"
            "        for i, v in enumerate(z1):\n"
            "            out[i + m] += v\n"
            "        for i, v in enumerate(z2):\n"
            "            out[i + 2 * m] += v\n"
            "        carry = 0\n"
            "        for i in range(len(out)):\n"
            "            cur = out[i] + carry\n"
            "            out[i] = cur % base\n"
            "            carry = cur // base\n"
            "        while carry:\n"
            "            out.append(carry % base)\n"
            "            carry //= base\n"
            "        while len(out) > 1 and out[-1] == 0:\n"
            "            out.pop()\n"
            "        return out\n\n"
            "    limbs = mul_l(to_limbs(a), to_limbs(b))\n"
            "    return str(limbs[-1]) + ''.join(f'{v:04d}' for v in reversed(limbs[:-1]))\n"
        ),
    },
    {
        "task_id": "geom_max_collinear_points",
        "category": "geometry",
        "difficulty": "medium",
        "title": "Maximum Collinear 2D Points (Exact Reduced-Slope Hash)",
        "prompt": (
            "Given a list of 2D integer points `[(x, y), ...]` (may contain duplicates), return the maximum "
            "number of points lying on a single straight line using exact reduced integer slopes `(dx, dy)`."
        ),
        "entrypoint": "max_points_on_line",
        "reference_complexity": "O(n^2) time, O(n) space",
        "tags": ["geometry", "gcd", "hash-map", "exact-arithmetic"],
        "tests": [
            "assert max_points_on_line([]) == 0",
            "assert max_points_on_line([(1, 1), (2, 2), (3, 3)]) == 3",
            "assert max_points_on_line([(1,1),(3,2),(5,3),(4,1),(2,3),(1,4)]) == 4",
            "assert max_points_on_line([(0,0),(0,0),(1,1)]) == 3",
        ],
        "reasoning": (
            "1. Floating-point slopes `dy / dx` suffer precision collisions and `ZeroDivisionError` on vertical lines.\n"
            "2. For each anchor point `i`, normalize direction `(dx, dy)` by `g = gcd(abs(dx), abs(dy))` and enforce "
            "canonical sign (`dx > 0`, or `dx == 0 and dy > 0`), counting duplicate points separately.\n"
            "3. Complexity: O(n^2) time and O(n) space."
        ),
        "code": (
            "import math\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def max_points_on_line(points: List[Tuple[int, int]]) -> int:\n"
            '    """Return max number of collinear integer 2D points using exact reduced slopes."""\n'
            "    n = len(points)\n"
            "    if n <= 2:\n"
            "        return n\n"
            "    best = 1\n"
            "    for i in range(n):\n"
            "        xi, yi = points[i]\n"
            "        dups = 1\n"
            "        slopes: Dict[Tuple[int, int], int] = defaultdict(int)\n"
            "        local_max = 0\n"
            "        for j in range(i + 1, n):\n"
            "            dx = points[j][0] - xi\n"
            "            dy = points[j][1] - yi\n"
            "            if dx == 0 and dy == 0:\n"
            "                dups += 1\n"
            "                continue\n"
            "            g = math.gcd(abs(dx), abs(dy))\n"
            "            dx //= g\n"
            "            dy //= g\n"
            "            if dx < 0 or (dx == 0 and dy < 0):\n"
            "                dx = -dx\n"
            "                dy = -dy\n"
            "            slopes[(dx, dy)] += 1\n"
            "            if slopes[(dx, dy)] > local_max:\n"
            "                local_max = slopes[(dx, dy)]\n"
            "        if local_max + dups > best:\n"
            "            best = local_max + dups\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "math_count_subsets_sum_k_mitm",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Meet-in-the-Middle Exact Subset Sum Count (Up to N=36 Large Weights)",
        "prompt": (
            "Given `nums: list[int]` (`len <= 36`, values possibly up to `10**12` or negative) and `target: int`, "
            "return the exact number of subsets of `nums` summing to `target` in O(2^(n/2)) time."
        ),
        "entrypoint": "count_subsets_sum_mitm",
        "reference_complexity": "O(2^(n/2)) time and space",
        "tags": ["meet-in-the-middle", "subset-sum", "hash-map"],
        "tests": [
            "assert count_subsets_sum_mitm([], 0) == 1",
            "assert count_subsets_sum_mitm([10**11, 2*10**11, 3*10**11, -10**11], 2*10**11) == 3",
            "assert count_subsets_sum_mitm([1, 2, 3, 4], 5) == 2",
            "assert count_subsets_sum_mitm([5, 5, 5], 10) == 3",
        ],
        "reasoning": (
            "1. Standard pseudo-polynomial DP O(n * target) is impossible when values are `10^12` or negative, "
            "and brute force `2^36` is ~68 billion.\n"
            "2. Split `nums` into halves `left` (`n // 2`) and `right` (`n - n // 2`). Enumerate all `2^(n/2)` "
            "subset sums for `left` into a frequency map `left_counts`.\n"
            "3. Enumerate all subset sums `sr` of `right` and add `left_counts.get(target - sr, 0)`.\n"
            "4. Complexity: O(2^(n/2)) time and space (~262k ops for N=36)."
        ),
        "code": (
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def count_subsets_sum_mitm(nums: List[int], target: int) -> int:\n"
            '    """Count exact subsets summing to target for large/negative ints via MITM."""\n'
            "    mid = len(nums) // 2\n"
            "    left, right = nums[:mid], nums[mid:]\n\n"
            "    def all_sums(arr: List[int]) -> List[int]:\n"
            "        sums = [0]\n"
            "        for x in arr:\n"
            "            sums += [s + x for s in sums]\n"
            "        return sums\n\n"
            "    left_cnt = Counter(all_sums(left))\n"
            "    return sum(left_cnt.get(target - sr, 0) for sr in all_sums(right))\n"
        ),
    },
    {
        "task_id": "prob_dp_knight_probability",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Exact Rational Knight Stay-On-Board Probability",
        "prompt": (
            "Given an `n x n` chessboard, starting cell `(row, col)`, and `k >= 0` uniform random knight moves, "
            "compute the EXACT `fractions.Fraction` probability that the knight remains on the board after `k` moves."
        ),
        "entrypoint": "knight_stay_probability",
        "reference_complexity": "O(k * n^2) time, O(n^2) space",
        "tags": ["probability", "dp", "exact-fraction"],
        "tests": [
            "from fractions import Fraction as F; assert knight_stay_probability(3, 0, 0, 2) == F(1, 16)",
            "from fractions import Fraction as F; assert knight_stay_probability(1, 0, 0, 0) == F(1)",
            "from fractions import Fraction as F; assert knight_stay_probability(1, 0, 0, 1) == F(0)",
        ],
        "reasoning": (
            "1. DP table `prob[r][c]` stores exact `Fraction` probability of occupying `(r, c)` after `step` moves.\n"
            "2. Each of the 8 knight jumps contributes `prob[r][c] * Fraction(1, 8)` to valid in-bounds destinations.\n"
            "3. Sum all cells after `k` transitions for exact zero-rounding rational probability.\n"
            "4. Complexity: O(k * n^2) time and O(n^2) space."
        ),
        "code": (
            "from fractions import Fraction\n"
            "from typing import List\n\n\n"
            "def knight_stay_probability(n: int, row: int, col: int, k: int) -> Fraction:\n"
            '    """Compute exact Fraction probability a knight stays on an n x n board after k moves."""\n'
            "    if not (0 <= row < n and 0 <= col < n):\n"
            "        return Fraction(0)\n"
            "    dp: List[List[Fraction]] = [[Fraction(0)] * n for _ in range(n)]\n"
            "    dp[row][col] = Fraction(1)\n"
            "    jumps = ((2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2))\n"
            "    eighth = Fraction(1, 8)\n"
            "    for _ in range(k):\n"
            "        nxt: List[List[Fraction]] = [[Fraction(0)] * n for _ in range(n)]\n"
            "        for r in range(n):\n"
            "            for c in range(n):\n"
            "                p = dp[r][c]\n"
            "                if p == 0:\n"
            "                    continue\n"
            "                contrib = p * eighth\n"
            "                for dr, dc in jumps:\n"
            "                    nr, nc = r + dr, c + dc\n"
            "                    if 0 <= nr < n and 0 <= nc < n:\n"
            "                        nxt[nr][nc] += contrib\n"
            "        dp = nxt\n"
            "    return sum((val for r_row in dp for val in r_row), Fraction(0))\n"
        ),
    },
    {
        "task_id": "math_permutation_rank_unrank",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Lehmer Code Permutation Rank & Unrank (Factoradic Base)",
        "prompt": (
            "Implement `perm_rank_and_unrank(perm: list[int], target_rank: int) -> tuple[int, list[int]]` where "
            "`perm` is a permutation of `0..n-1`: return `(lex_rank_of_perm, kth_permutation_of_0_to_n_minus_1)`."
        ),
        "entrypoint": "perm_rank_and_unrank",
        "reference_complexity": "O(n^2) time (or O(n log n) with Fenwick), O(n) space",
        "tags": ["combinatorics", "lehmer-code", "permutation"],
        "tests": [
            "assert perm_rank_and_unrank([2, 0, 1], 4) == (4, [2, 0, 1])",
            "assert perm_rank_and_unrank([0, 1, 2, 3], 23) == (0, [3, 2, 1, 0])",
            "assert perm_rank_and_unrank([0], 0) == (0, [0])",
        ],
        "reasoning": (
            "1. Lehmer code of `perm[i]` counts how many unused smaller elements precede `perm[i]`, weighting by `(n - 1 - i)!`.\n"
            "2. Unranking reverses factoradic division: `idx = rem // fact[n - 1 - i]`, popping `pool.pop(idx)`.\n"
            "3. Complexity: O(n^2) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def perm_rank_and_unrank(perm: List[int], target_rank: int) -> Tuple[int, List[int]]:\n"
            '    """Compute 0-based lexicographical rank of perm and unrank target_rank."""\n'
            "    n = len(perm)\n"
            "    fact = [1] * (n + 1)\n"
            "    for i in range(1, n + 1):\n"
            "        fact[i] = fact[i - 1] * i\n\n"
            "    avail = list(range(n))\n"
            "    rank = 0\n"
            "    for i, val in enumerate(perm):\n"
            "        pos = avail.index(val)\n"
            "        rank += pos * fact[n - 1 - i]\n"
            "        avail.pop(pos)\n\n"
            "    pool = list(range(n))\n"
            "    rem = target_rank\n"
            "    out: List[int] = []\n"
            "    for i in range(n):\n"
            "        f = fact[n - 1 - i]\n"
            "        idx = rem // f\n"
            "        rem %= f\n"
            "        out.append(pool.pop(idx))\n"
            "    return (rank, out)\n"
        ),
    },
    {
        "task_id": "geom_circle_lattice_points",
        "category": "geometry",
        "difficulty": "easy",
        "title": "Count Integer Lattice Points Inside or On Circle",
        "prompt": (
            "Given non-negative integer radius `r >= 0`, return the exact number of integer grid points `(x, y)` "
            "satisfying `x^2 + y^2 <= r^2` in O(r) time."
        ),
        "entrypoint": "count_circle_lattice_points",
        "reference_complexity": "O(r) time, O(1) space",
        "tags": ["geometry", "number-theory", "lattice-points"],
        "tests": [
            "assert count_circle_lattice_points(0) == 1",
            "assert count_circle_lattice_points(1) == 5",
            "assert count_circle_lattice_points(2) == 13",
            "assert count_circle_lattice_points(5) == 81",
        ],
        "reasoning": (
            "1. Count origin `(0, 0)` (1 point) + 4 symmetric quadrants `(x >= 1, y >= 0)` * 4.\n"
            "2. For each `x` in `1..r`, `max_y = math.isqrt(r*r - x*x)` gives `max_y + 1` points `(y = 0..max_y)`.\n"
            "3. Using `math.isqrt` avoids floating-point boundary errors completely.\n"
            "4. Complexity: O(r) time and O(1) space."
        ),
        "code": (
            "import math\n\n\n"
            "def count_circle_lattice_points(r: int) -> int:\n"
            '    """Count integer (x, y) with x^2 + y^2 <= r^2 in O(r) exact integer time."""\n'
            "    if r < 0:\n"
            "        return 0\n"
            "    r2 = r * r\n"
            "    quad = 0\n"
            "    for x in range(1, r + 1):\n"
            "        quad += math.isqrt(r2 - x * x) + 1\n"
            "    return 1 + 4 * quad\n"
        ),
    },
    {
        "task_id": "math_count_set_bits_prefix",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Total Population Count (Set Bits) Across 0..N in O(log N)",
        "prompt": (
            "Given non-negative integer `n` (up to `10**18`), return `sum(x.bit_count() for x in range(n + 1))` "
            "in strict O(log n) time."
        ),
        "entrypoint": "total_set_bits_up_to",
        "reference_complexity": "O(log n) time, O(1) space",
        "tags": ["bitwise", "math", "counting"],
        "tests": [
            "assert total_set_bits_up_to(0) == 0",
            "assert total_set_bits_up_to(7) == 12",
            "assert total_set_bits_up_to(10) == 17",
            "assert total_set_bits_up_to(1000) == sum(x.bit_count() for x in range(1001))",
        ],
        "reasoning": (
            "1. In `[0, n]` (containing `m = n + 1` numbers), bit position `k` cycles with period `P = 2^(k + 1)`: "
            "`2^k` zeros followed by `2^k` ones.\n"
            "2. Full cycles `m // P` contribute `(m // P) * 2^k` ones; the partial remainder `rem = m % P` contributes "
            "`max(0, rem - 2^k)` ones!\n"
            "3. Sum across `k = 0..n.bit_length()-1` in O(log n) exact integer arithmetic.\n"
            "4. Complexity: O(log n) time and O(1) space."
        ),
        "code": (
            "def total_set_bits_up_to(n: int) -> int:\n"
            '    """Return sum of 1-bits over all integers in [0, n] in O(log n) time."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    m = n + 1\n"
            "    total = 0\n"
            "    bit = 0\n"
            "    while (1 << bit) <= n:\n"
            "        half = 1 << bit\n"
            "        period = half << 1\n"
            "        full, rem = divmod(m, period)\n"
            "        total += full * half\n"
            "        if rem > half:\n"
            "            total += rem - half\n"
            "        bit += 1\n"
            "    return total\n"
        ),
    },
    {
        "task_id": "math_count_derangements",
        "category": "number_theory",
        "difficulty": "easy",
        "title": "Subfactorial Derangements Modulo 10^9 + 7",
        "prompt": (
            "Given non-negative integer `n`, return the number of permutations of `0..n-1` with NO fixed points "
            "(`p[i] != i` for all `i`) modulo `10**9 + 7` in O(n) time and O(1) space."
        ),
        "entrypoint": "count_derangements",
        "reference_complexity": "O(n) time, O(1) space",
        "tags": ["combinatorics", "derangements", "dp"],
        "tests": [
            "assert count_derangements(0) == 1",
            "assert count_derangements(1) == 0",
            "assert count_derangements(2) == 1",
            "assert count_derangements(4) == 9",
            "assert count_derangements(10) == 1334961",
        ],
        "reasoning": (
            "1. Recurrence: `D(0) = 1, D(1) = 0, D(n) = (n - 1) * (D(n - 1) + D(n - 2))`.\n"
            "2. Rolling two variables `(prev2, prev1)` runs in O(n) time and O(1) space.\n"
            "3. Complexity: O(n) time and O(1) space."
        ),
        "code": (
            "def count_derangements(n: int) -> int:\n"
            '    """Compute !n (derangement count) mod 1e9+7 in O(n) time, O(1) space."""\n'
            "    if n == 0:\n"
            "        return 1\n"
            "    if n == 1:\n"
            "        return 0\n"
            "    mod = 1_000_000_007\n"
            "    d0, d1 = 1, 0\n"
            "    for i in range(2, n + 1):\n"
            "        d0, d1 = d1, ((i - 1) * (d0 + d1)) % mod\n"
            "    return d1\n"
        ),
    },
]
