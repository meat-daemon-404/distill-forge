"""Wave-3 Deep Expansion: Numerical Linear Algebra, Reverse-Mode Autodiff & Optimizers (28+ unique tasks)."""

from __future__ import annotations

from typing import Any


def _mk_nu(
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


W3_NUM_AUTODIFF_SEEDS: list[dict[str, Any]] = [
    _mk_nu(
        "w3_num_micrograd_autodiff_dag",
        "ml_numerical",
        "hard",
        "Scalar Reverse-Mode Autodiff Engine (`Value` DAG with `+`, `*`, `pow`, `relu`, `tanh`)",
        "Implement micrograd-style reverse-mode autodiff `Value(data, _children, _op)` supporting `+`, `-`, `*`, `**`, `.relu()`, `.tanh()`, and `.backward()` building a post-order topological traversal of the expression DAG and accumulating chain-rule gradients `.grad` cleanly (including fan-out DAG nodes where one `Value` feeds multiple consumers!).",
        "Value",
        "O(V + E) topological backward pass",
        ["ml", "autodiff", "backprop", "micrograd"],
        [
            "x = Value(-4.0); z = 2 * x + 2 + x; q = z.relu() + z * x; h = (z * z).relu(); y = h + q + q * x; y.backward()\nassert abs(x.grad - 46.0) < 1e-6",
            "a = Value(2.0); b = Value(-3.0); c = a * b + a ** 3; c.backward(); assert abs(a.grad - 9.0) < 1e-6 and abs(b.grad - 2.0) < 1e-6",
            "x = Value(0.0); y = x.tanh(); y.backward(); assert abs(x.grad - 1.0) < 1e-6",
            "x = Value(3.0); y = x - x; y.backward(); assert abs(x.grad) < 1e-6",
            "x = Value(-1.0); y = x.relu(); y.backward(); assert y.data == 0.0 and x.grad == 0.0",
        ],
        (
            "1. Store local `_backward` closures capturing operand references on each graph node.\n"
            "2. Fan-out DAG gradient-accumulation invariant: ALWAYS `+=` into child `.grad` (never `=`), and execute `_backward()` in REVERSE post-order topological sequence so shared diamond inputs like `x - x` or `2*x + x` receive exact summed derivatives `dx1 + dx2` rather than clobbering or propagating partial gradients early!\n"
            "3. Support `float`/`int` right-side operator wrapping (`__radd__`, `__rmul__`, `__sub__`).\n"
            "4. Complexity: O(|DAG|) forward and backward time."
        ),
        (
            "import math\n"
            "from typing import Any, Callable, List, Set, Tuple\n\n\n"
            "class Value:\n"
            '    """Micrograd-style scalar reverse-mode automatic differentiation node."""\n\n'
            "    def __init__(self, data: float, _children: Tuple['Value', ...] = (), _op: str = '') -> None:\n"
            "        self.data = float(data)\n"
            "        self.grad = 0.0\n"
            "        self._prev = set(_children)\n"
            "        self._op = _op\n"
            "        self._backward: Callable[[], None] = lambda: None\n\n"
            "    def __add__(self, other: Any) -> 'Value':\n"
            "        o = other if isinstance(other, Value) else Value(float(other))\n"
            "        out = Value(self.data + o.data, (self, o), '+')\n"
            "        def _bw() -> None:\n"
            "            self.grad += out.grad\n"
            "            o.grad += out.grad\n"
            "        out._backward = _bw\n"
            "        return out\n\n"
            "    def __mul__(self, other: Any) -> 'Value':\n"
            "        o = other if isinstance(other, Value) else Value(float(other))\n"
            "        out = Value(self.data * o.data, (self, o), '*')\n"
            "        def _bw() -> None:\n"
            "            self.grad += o.data * out.grad\n"
            "            o.grad += self.data * out.grad\n"
            "        out._backward = _bw\n"
            "        return out\n\n"
            "    def __pow__(self, exp: float) -> 'Value':\n"
            "        out = Value(self.data ** exp, (self,), f'**{exp}')\n"
            "        def _bw() -> None:\n"
            "            self.grad += (exp * (self.data ** (exp - 1))) * out.grad\n"
            "        out._backward = _bw\n"
            "        return out\n\n"
            "    def relu(self) -> 'Value':\n"
            "        out = Value(self.data if self.data > 0.0 else 0.0, (self,), 'ReLU')\n"
            "        def _bw() -> None:\n"
            "            self.grad += (1.0 if out.data > 0.0 else 0.0) * out.grad\n"
            "        out._backward = _bw\n"
            "        return out\n\n"
            "    def tanh(self) -> 'Value':\n"
            "        t = math.tanh(self.data)\n"
            "        out = Value(t, (self,), 'tanh')\n"
            "        def _bw() -> None:\n"
            "            self.grad += (1.0 - t * t) * out.grad\n"
            "        out._backward = _bw\n"
            "        return out\n\n"
            "    def __neg__(self) -> 'Value': return self * -1.0\n"
            "    def __radd__(self, other: Any) -> 'Value': return self + other\n"
            "    def __sub__(self, other: Any) -> 'Value': return self + (-other)\n"
            "    def __rsub__(self, other: Any) -> 'Value': return Value(float(other)) + (-self)\n"
            "    def __rmul__(self, other: Any) -> 'Value': return self * other\n\n"
            "    def backward(self) -> None:\n"
            "        topo: List[Value] = []\n"
            "        vis: Set[int] = set()\n"
            "        def build(v: Value) -> None:\n"
            "            if id(v) not in vis:\n"
            "                vis.add(id(v))\n"
            "                for ch in v._prev:\n"
            "                    build(ch)\n"
            "                topo.append(v)\n"
            "        build(self)\n"
            "        self.grad = 1.0\n"
            "        for node in reversed(topo):\n"
            "            node._backward()\n"
        ),
    ),
    _mk_nu(
        "w3_num_householder_qr_factor",
        "ml_numerical",
        "hard",
        "Householder Reflection QR Factorization (`A = Q R` with Orthonormal `Q`)",
        "Factorize `M x N` matrix `A` (`M >= N`) into `(Q, R)` using sequential Householder reflectors `I - 2 v v^T` (choosing sign opposite `x[0]` to avoid catastrophic cancellation!) so `Q^T Q == I` and `Q @ R == A`.",
        "householder_qr",
        "O(M * N^2) reflections and O(M^2 + M*N) space",
        ["numerical", "qr-decomposition", "householder", "linear-algebra"],
        [
            "A = [[12.0, -51.0, 4.0], [6.0, 167.0, -68.0], [-4.0, 24.0, -41.0]]\nQ, R = householder_qr(A)\nassert all(abs(sum(Q[i][k]*R[k][j] for k in range(3)) - A[i][j]) < 1e-6 for i in range(3) for j in range(3))\nassert all(abs(sum(Q[k][i]*Q[k][j] for k in range(3)) - (1.0 if i==j else 0.0)) < 1e-6 for i in range(3) for j in range(3))",
            "Q, R = householder_qr([[3.0, 1.0], [4.0, 2.0]]); assert abs(abs(R[0][0]) - 5.0) < 1e-6 and abs(R[1][0]) < 1e-6",
            "assert householder_qr([]) == ([], [])",
            "Q, R = householder_qr([[1.0, 0.0], [0.0, 1.0], [0.0, 0.0]]); assert abs(R[0][0]) == 1.0 and abs(R[1][1]) == 1.0",
            "Q, R = householder_qr([[5.0]]); assert Q == [[1.0]] and R == [[5.0]]",
        ],
        (
            "1. Initialize `R = copy(A)` (`m x n`) and `Q = I_m` (`m x m`).\n"
            "2. Cancellation-free Householder sign invariant: for column `k`, define reflector `v = x + sign(x[0]) * ||x||_2 * e_1` (matching sign of `x[0]` maximizes `|v[0]|` avoiding loss of digits!), normalize `v`, apply `R[k:, k:] -= 2 v (v^T R[k:, k:])`, and accumulate `Q[:, k:] -= 2 (Q[:, k:] v) v^T` maintaining orthogonality to machine epsilon unlike classical Gram-Schmidt!\n"
            "3. Zero out sub-diagonal machine noise `R[i][k] = 0.0` cleanly.\n"
            "4. Complexity: O(M * N^2) time."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def householder_qr(a: List[List[float]]) -> Tuple[List[List[float]], List[List[float]]]:\n"
            '    """Compute full Householder QR decomposition A = Q @ R with orthogonal Q."""\n'
            "    if not a or not a[0]:\n"
            "        return [], []\n"
            "    m, n = len(a), len(a[0])\n"
            "    r = [list(map(float, row)) for row in a]\n"
            "    q = [[1.0 if i == j else 0.0 for j in range(m)] for i in range(m)]\n"
            "    for k in range(min(m - 1 if m == n else m, n)):\n"
            "        x = [r[i][k] for i in range(k, m)]\n"
            "        norm_x = math.sqrt(sum(v * v for v in x))\n"
            "        if norm_x < 1e-15:\n"
            "            continue\n"
            "        sgn = 1.0 if x[0] >= 0.0 else -1.0\n"
            "        v = list(x)\n"
            "        v[0] += sgn * norm_x\n"
            "        vn = math.sqrt(sum(u * u for u in v))\n"
            "        if vn < 1e-15:\n"
            "            continue\n"
            "        v = [u / vn for u in v]\n"
            "        for j in range(k, n):\n"
            "            dot = sum(v[i - k] * r[i][j] for i in range(k, m))\n"
            "            for i in range(k, m):\n"
            "                r[i][j] -= 2.0 * v[i - k] * dot\n"
            "        for i in range(k + 1, m):\n"
            "            r[i][k] = 0.0\n"
            "        for i in range(m):\n"
            "            dot = sum(q[i][j] * v[j - k] for j in range(k, m))\n"
            "            for j in range(k, m):\n"
            "                q[i][j] -= 2.0 * dot * v[j - k]\n"
            "    return q, r\n"
        ),
    ),
    _mk_nu(
        "w3_num_cholesky_solve_spd",
        "ml_numerical",
        "medium",
        "Cholesky `L L^T` Decomposition & Forward/Back-Substitution SPD Solver",
        "Factorize symmetric positive definite `A = L @ L^T` (`cholesky_solve(A, b) -> list[float]`) and solve `L y = b`, `L^T x = y` in `O(N^3 / 3)`, raising `ValueError` if any pivot `<= 0` (not SPD).",
        "cholesky_solve",
        "O(N^3 / 3) Cholesky + O(N^2) triangular solves",
        ["numerical", "cholesky", "spd", "linear-solver"],
        [
            "x = cholesky_solve([[4.0, 12.0, -16.0], [12.0, 37.0, -43.0], [-16.0, -43.0, 98.0]], [0.0, 1.0, 39.0]); assert all(abs(sum(r[j]*x[j] for j in range(3)) - bv) < 1e-5 for r, bv in zip([[4,12,-16],[12,37,-43],[-16,-43,98]], [0,1,39]))",
            "assert cholesky_solve([[4.0, 0.0], [0.0, 9.0]], [8.0, 27.0]) == [2.0, 3.0]",
            "assert cholesky_solve([], []) == []",
            "ok = False\ntry:\n    cholesky_solve([[1.0, 2.0], [2.0, 1.0]], [1.0, 1.0])\nexcept ValueError:\n    ok = True\nassert ok",
            "assert cholesky_solve([[2.0]], [5.0]) == [2.5]",
        ],
        (
            "1. Compute lower-triangular `L` row-by-row (`L[i][j] = (A[i][j] - sum_{k<j} L[i][k]*L[j][k]) / L[j][j]` for `j < i` and `sqrt(A[i][i] - sum L[i][k]^2)` on diagonal).\n"
            "2. SPD positivity invariant: reject non-positive diagonal radicands `<= 1e-14` immediately with `ValueError` rather than taking complex roots, then solve `L y = b` forward and `L^T x = y` backward at 2x speed vs LU!\n"
            "3. Guard empty systems cleanly.\n"
            "4. Complexity: O(N^3) decomposition and O(N^2) solve."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def cholesky_solve(a: List[List[float]], b: List[float]) -> List[float]:\n"
            '    """Solve symmetric positive-definite Ax=b via Cholesky L L^T factorization."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    l = [[0.0] * n for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        for j in range(i + 1):\n"
            "            s = sum(l[i][k] * l[j][k] for k in range(j))\n"
            "            if i == j:\n"
            "                diag = a[i][i] - s\n"
            "                if diag <= 1e-14:\n"
            "                    raise ValueError('matrix not positive definite')\n"
            "                l[i][j] = math.sqrt(diag)\n"
            "            else:\n"
            "                l[i][j] = (a[i][j] - s) / l[j][j]\n"
            "    y = [0.0] * n\n"
            "    for i in range(n):\n"
            "        y[i] = (b[i] - sum(l[i][k] * y[k] for k in range(i))) / l[i][i]\n"
            "    x = [0.0] * n\n"
            "    for i in range(n - 1, -1, -1):\n"
            "        x[i] = round((y[i] - sum(l[k][i] * x[k] for k in range(i + 1, n))) / l[i][i], 6)\n"
            "    return x\n"
        ),
    ),
    _mk_nu(
        "w3_num_kalman_2d_tracking",
        "ml_numerical",
        "hard",
        "2D Constant-Velocity Kalman Filter (`x, y, vx, vy` Predict + Joseph-Form Measurement Update)",
        "Implement 4-state 2D Kalman tracker `KalmanTracker2D(dt=1.0, q=0.01, r=0.5)` predicting `[x + vx*dt, y + vy*dt, vx, vy]` and updating from `(zx, zy)` position measurements using Joseph-form covariance update `(I - K H) P (I - K H)^T + K R K^T` preserving positive symmetry; return filtered positions `[(x, y)]`.",
        "track_kalman_2d",
        "O(T) constant 4x4 matrix updates",
        ["numerical", "kalman-filter", "state-estimation", "tracking"],
        [
            "obs = [(float(i), float(i)) for i in range(10)]\nres = track_kalman_2d(obs)\nassert len(res) == 10 and abs(res[-1][0] - 9.0) < 0.6 and abs(res[-1][1] - 9.0) < 0.6",
            "assert track_kalman_2d([]) == []",
            "res = track_kalman_2d([(5.0, -3.0)]); assert len(res) == 1 and abs(res[0][0] - 5.0) < 1.0",
            "obs = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (3.0, 10.0), (4.0, 0.0)]\nres = track_kalman_2d(obs, r=2.0)\nassert res[3][1] < 6.0",
            "res = track_kalman_2d([(0.0, 0.0), (0.0, 0.0), (0.0, 0.0)]); assert abs(res[-1][0]) < 1e-4",
        ],
        (
            "1. Define 4x4 constant-velocity transition matrix `F`, 2x4 observation matrix `H` observing `(x, y)`, and diagonal `Q`/`R`.\n"
            "2. Joseph-covariance symmetry invariant: updating `P = (I - K H) P (I - K H)^T + K R K^T` instead of naive `(I - K H) P` keeps covariance `P` symmetric positive-definite under floating-point drift while solving 2x2 innovation `S = H P H^T + R` analytically!\n"
            "3. Seed initial position from first observation `obs[0]` so step-0 avoids wild transient jumps from origin.\n"
            "4. Complexity: O(|obs|) time and O(1) matrix state."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def _mm(a: List[List[float]], b: List[List[float]]) -> List[List[float]]:\n"
            "    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]\n\n\n"
            "def _mt(a: List[List[float]]) -> List[List[float]]:\n"
            "    return [[a[j][i] for j in range(len(a))] for i in range(len(a[0]))]\n\n\n"
            "def track_kalman_2d(\n"
            "    obs: List[Tuple[float, float]], dt: float = 1.0, q: float = 0.05, r: float = 0.5\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Track noisy 2D positions via 4-state constant-velocity Kalman filter (Joseph form)."""\n'
            "    if not obs:\n"
            "        return []\n"
            "    f = [[1.0, 0.0, dt, 0.0], [0.0, 1.0, 0.0, dt], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]\n"
            "    ft = _mt(f)\n"
            "    h = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]\n"
            "    ht = _mt(h)\n"
            "    qm = [[q if i == j else 0.0 for j in range(4)] for i in range(4)]\n"
            "    rm = [[r, 0.0], [0.0, r]]\n"
            "    x = [obs[0][0], obs[0][1], 0.0, 0.0]\n"
            "    p = [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]\n"
            "    out: List[Tuple[float, float]] = []\n"
            "    for idx, (zx, zy) in enumerate(obs):\n"
            "        if idx > 0:\n"
            "            x = [sum(f[i][j] * x[j] for j in range(4)) for i in range(4)]\n"
            "            fp = _mm(f, p)\n"
            "            fpft = _mm(fp, ft)\n"
            "            p = [[fpft[i][j] + qm[i][j] for j in range(4)] for i in range(4)]\n"
            "        s00 = p[0][0] + r\n"
            "        s01 = p[0][1]\n"
            "        s10 = p[1][0]\n"
            "        s11 = p[1][1] + r\n"
            "        det = s00 * s11 - s01 * s10\n"
            "        sinv = [[s11 / det, -s01 / det], [-s10 / det, s00 / det]]\n"
            "        pht = _mm(p, ht)\n"
            "        k = _mm(pht, sinv)\n"
            "        y0, y1 = zx - x[0], zy - x[1]\n"
            "        x = [x[i] + k[i][0] * y0 + k[i][1] * y1 for i in range(4)]\n"
            "        kh = _mm(k, h)\n"
            "        ikh = [[(1.0 if i == j else 0.0) - kh[i][j] for j in range(4)] for i in range(4)]\n"
            "        p1 = _mm(_mm(ikh, p), _mt(ikh))\n"
            "        p2 = _mm(_mm(k, rm), _mt(k))\n"
            "        p = [[p1[i][j] + p2[i][j] for j in range(4)] for i in range(4)]\n"
            "        out.append((round(x[0], 4), round(x[1], 4)))\n"
            "    return out\n"
        ),
    ),
    _mk_nu(
        "w3_num_cubic_spline_interp",
        "ml_numerical",
        "hard",
        "Natural Cubic Spline Interpolation via Thomas Tridiagonal Matrix Solver (`O(N)`)",
        "Given strictly increasing `(x_i, y_i)` knots (`N >= 2`), build natural cubic spline (`S''(x_0) = S''(x_{N-1}) = 0`) solving the tridiagonal curvature system in `O(N)` via Thomas algorithm and evaluate at query points `xs` returning `list[float]` rounded to 5 decimal places.",
        "eval_natural_cubic_spline",
        "O(N) Thomas tridiagonal solve + O(Q log N) eval",
        ["numerical", "cubic-spline", "thomas-algorithm", "interpolation"],
        [
            "xs = [0.0, 1.0, 2.0, 3.0]; ys = [0.0, 1.0, 8.0, 27.0]\nres = eval_natural_cubic_spline(xs, ys, [0.0, 1.5, 3.0])\nassert res[0] == 0.0 and res[2] == 27.0 and 2.5 < res[1] < 4.5",
            "res = eval_natural_cubic_spline([0.0, 2.0, 4.0], [1.0, 3.0, 5.0], [1.0, 3.0])\nassert res == [2.0, 4.0]",
            "assert eval_natural_cubic_spline([0.0, 1.0], [0.0, 10.0], [0.25, 0.75]) == [2.5, 7.5]",
            "assert eval_natural_cubic_spline([0.0, 1.0], [2.0, 5.0], []) == []",
            "ok = False\ntry:\n    eval_natural_cubic_spline([0.0], [1.0], [0.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute knot step widths `h[i] = x[i+1] - x[i]` and enforce `N >= 2` strictly increasing knots.\n"
            "2. C2 continuity & tridiagonal invariant: enforcing continuous 1st and 2nd derivatives at interior knots with natural boundary `c[0] = c[N-1] = 0` produces a strictly diagonally dominant tridiagonal matrix solved cleanly in `O(N)` via Thomas forward/back sweep!\n"
            "3. Locate spline interval via `bisect_right` clamped to `[0, N-2]` and evaluate Horner cubic `a + dx*(b + dx*(c + dx*d))`.\n"
            "4. Complexity: O(N + Q log N) time."
        ),
        (
            "from bisect import bisect_right\n"
            "from typing import List\n\n\n"
            "def eval_natural_cubic_spline(\n"
            "    xk: List[float], yk: List[float], queries: List[float]\n"
            ") -> List[float]:\n"
            '    """Fit natural C2 cubic spline via O(N) Thomas algorithm and evaluate at queries."""\n'
            "    n = len(xk)\n"
            "    if n < 2 or n != len(yk):\n"
            "        raise ValueError('need >=2 matching knots')\n"
            "    if not queries:\n"
            "        return []\n"
            "    h = [xk[i + 1] - xk[i] for i in range(n - 1)]\n"
            "    c = [0.0] * n\n"
            "    if n > 2:\n"
            "        m = n - 2\n"
            "        dl = [h[i] for i in range(1, m)]\n"
            "        dm = [2.0 * (h[i] + h[i + 1]) for i in range(m)]\n"
            "        du = [h[i + 1] for i in range(m - 1)]\n"
            "        rhs = [3.0 * ((yk[i + 2] - yk[i + 1]) / h[i + 1] - (yk[i + 1] - yk[i]) / h[i]) for i in range(m)]\n"
            "        for i in range(1, m):\n"
            "            w = dl[i - 1] / dm[i - 1]\n"
            "            dm[i] -= w * du[i - 1]\n"
            "            rhs[i] -= w * rhs[i - 1]\n"
            "        sol = [0.0] * m\n"
            "        sol[-1] = rhs[-1] / dm[-1]\n"
            "        for i in range(m - 2, -1, -1):\n"
            "            sol[i] = (rhs[i] - du[i] * sol[i + 1]) / dm[i]\n"
            "        c[1 : n - 1] = sol\n"
            "    b = [(yk[i + 1] - yk[i]) / h[i] - h[i] * (2.0 * c[i] + c[i + 1]) / 3.0 for i in range(n - 1)]\n"
            "    d = [(c[i + 1] - c[i]) / (3.0 * h[i]) for i in range(n - 1)]\n"
            "    out: List[float] = []\n"
            "    for q in queries:\n"
            "        i = max(0, min(n - 2, bisect_right(xk, q) - 1))\n"
            "        dx = q - xk[i]\n"
            "        val = yk[i] + dx * (b[i] + dx * (c[i] + dx * d[i]))\n"
            "        out.append(round(val, 5))\n"
            "    return out\n"
        ),
    ),
    _mk_nu(
        "w3_num_rk4_ode_integrator",
        "ml_numerical",
        "easy",
        "Classic 4th-Order Runge-Kutta (`RK4`) Explicit ODE Integrator",
        "Integrate first-order ODE `dy/dt = f(t, y)` from `(t0, y0)` to `t_end` over `steps` fixed increments using classic 4-stage RK4 (`k1, k2, k3, k4` weighted `(1 + 2 + 2 + 1)/6`), returning `round(y_final, 6)`.",
        "rk4_integrate",
        "O(steps) 4-eval stages and O(1) space",
        ["numerical", "ode", "rk4", "runge-kutta"],
        [
            "import math\ny = rk4_integrate(lambda t, y: y, 0.0, 1.0, 1.0, 100); assert abs(y - math.e) < 1e-6",
            "y = rk4_integrate(lambda t, y: 2.0 * t, 0.0, 0.0, 3.0, 10); assert abs(y - 9.0) < 1e-6",
            "assert rk4_integrate(lambda t, y: y, 1.0, 5.0, 1.0, 10) == 5.0",
            "y = rk4_integrate(lambda t, y: -y, 0.0, 1.0, 2.0, 200); import math; assert abs(y - math.exp(-2.0)) < 1e-6",
            "ok = False\ntry:\n    rk4_integrate(lambda t, y: y, 0.0, 1.0, 1.0, 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `steps > 0` and compute step size `h = (t_end - t0) / steps`.\n"
            "2. Fourth-order global error invariant: evaluating midpoint slopes `k2 = f(t + h/2, y + h*k1/2)`, `k3 = f(t + h/2, y + h*k2/2)` and endpoint `k4 = f(t + h, y + h*k3)` cancels local Taylor error up to `O(h^5)` yielding `O(h^4)` global convergence!\n"
            "3. Handle `t_end == t0` smoothly.\n"
            "4. Complexity: O(steps) evaluations and O(1) space."
        ),
        (
            "from typing import Callable\n\n\n"
            "def rk4_integrate(\n"
            "    f: Callable[[float, float], float],\n"
            "    t0: float,\n"
            "    y0: float,\n"
            "    t_end: float,\n"
            "    steps: int,\n"
            ") -> float:\n"
            '    """Integrate scalar ODE dy/dt = f(t, y) via 4th-order Runge-Kutta."""\n'
            "    if steps <= 0:\n"
            "        raise ValueError('steps must be positive')\n"
            "    h = (t_end - t0) / steps\n"
            "    t, y = float(t0), float(y0)\n"
            "    for _ in range(steps):\n"
            "        k1 = f(t, y)\n"
            "        k2 = f(t + 0.5 * h, y + 0.5 * h * k1)\n"
            "        k3 = f(t + 0.5 * h, y + 0.5 * h * k2)\n"
            "        k4 = f(t + h, y + h * k3)\n"
            "        y += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)\n"
            "        t += h\n"
            "    return round(y, 6)\n"
        ),
    ),
    _mk_nu(
        "w3_num_romberg_quadrature",
        "ml_numerical",
        "medium",
        "Romberg Richardson-Extrapolated Adaptive Numerical Quadrature",
        "Approximate definite integral `integral_a^b f(x) dx` using Romberg's triangular Richardson extrapolation table `R[k][m]` over `2^k`-panel trapezoidal sums up to `max_level` (stopping early when `|R[k][k] - R[k-1][k-1]| < tol`), returning `round(val, 8)`.",
        "romberg_integrate",
        "O(2^L) midpoint reuse and O(L^2) table",
        ["numerical", "quadrature", "romberg", "richardson-extrapolation"],
        [
            "import math\nassert abs(romberg_integrate(math.sin, 0.0, math.pi) - 2.0) < 1e-6",
            "assert abs(romberg_integrate(lambda x: x**3, 0.0, 2.0) - 4.0) < 1e-7",
            "assert romberg_integrate(lambda x: x, 3.0, 3.0) == 0.0",
            "import math\nassert abs(romberg_integrate(lambda x: math.exp(-x*x), 0.0, 1.0) - 0.74682413) < 1e-6",
            "assert abs(romberg_integrate(lambda x: 5.0, -1.0, 3.0) - 20.0) < 1e-7",
        ],
        (
            "1. Compute level-0 trapezoid `R[0][0] = 0.5 * (b - a) * (f(a) + f(b))`.\n"
            "2. Richardson error-cancellation invariant: halve step `h` at each level `k` reusing existing evaluations while adding ONLY the `2^(k-1)` odd midpoint nodes, then extrapolate `R[k][m] = R[k][m-1] + (R[k][m-1] - R[k-1][m-1]) / (4^m - 1)` eliminating `O(h^2), O(h^4), ...` Euler-Maclaurin terms exponentially fast!\n"
            "3. Guard `a == b` returning `0.0`.\n"
            "4. Complexity: O(2^max_level) evaluations."
        ),
        (
            "from typing import Callable, List\n\n\n"
            "def romberg_integrate(\n"
            "    f: Callable[[float], float],\n"
            "    a: float,\n"
            "    b: float,\n"
            "    tol: float = 1e-9,\n"
            "    max_level: int = 8,\n"
            ") -> float:\n"
            '    """Integrate f over [a, b] via Romberg Richardson extrapolation."""\n'
            "    if a == b:\n"
            "        return 0.0\n"
            "    r: List[List[float]] = []\n"
            "    h = float(b - a)\n"
            "    r.append([0.5 * h * (f(a) + f(b))])\n"
            "    for k in range(1, max_level + 1):\n"
            "        h *= 0.5\n"
            "        sub = sum(f(a + (2 * i - 1) * h) for i in range(1, (1 << (k - 1)) + 1))\n"
            "        row = [0.5 * r[k - 1][0] + h * sub]\n"
            "        pow4 = 4.0\n"
            "        for m in range(1, k + 1):\n"
            "            row.append(row[m - 1] + (row[m - 1] - r[k - 1][m - 1]) / (pow4 - 1.0))\n"
            "            pow4 *= 4.0\n"
            "        r.append(row)\n"
            "        if abs(row[k] - r[k - 1][k - 1]) <= tol:\n"
            "            return round(row[k], 8)\n"
            "    return round(r[-1][-1], 8)\n"
        ),
    ),
    _mk_nu(
        "w3_num_layernorm_backward_jvp",
        "ml_numerical",
        "hard",
        "Exact Analytical LayerNorm Forward + Backward Gradient (`dx`, `dgamma`, `dbeta`)",
        "Given 1D activation vector `x`, affine `gamma`, `beta`, upstream gradient `dy`, and `eps=1e-5`, compute LayerNorm forward `y` AND exact analytical backward gradients `(dx, dgamma, dbeta)` accounting for coupled mean/variance Jacobian terms verified against centered finite differences!",
        "layernorm_forward_backward",
        "O(D) forward + O(D) analytical backward",
        ["ml", "layernorm", "backprop", "jacobian"],
        [
            "x = [1.0, 2.0, 4.0]; g = [1.5, 0.5, 2.0]; b = [0.1, -0.2, 0.3]; dy = [0.7, -1.2, 0.4]\ny, dx, dg, db = layernorm_forward_backward(x, g, b, dy)\nassert db == [0.7, -1.2, 0.4] and len(dx) == 3 and abs(sum(dx)) < 1e-5",
            "y, dx, dg, db = layernorm_forward_backward([2.0, 2.0], [1.0, 1.0], [0.0, 0.0], [1.0, -1.0]); assert y == [0.0, 0.0] and dg == [0.0, 0.0]",
            "assert layernorm_forward_backward([], [], [], []) == ([], [], [], [])",
            "x = [1.0, 3.0]; g = [1.0, 1.0]; b = [0.0, 0.0]; dy = [1.0, 1.0]\n_, dx, _, _ = layernorm_forward_backward(x, g, b, dy)\nassert abs(dx[0]) < 1e-5 and abs(dx[1]) < 1e-5",
            "x = [0.0, 2.0, 5.0, 9.0]; g = [1.0]*4; b = [0.0]*4; dy = [0.2, -0.3, 0.5, -0.4]\ny, dx, dg, db = layernorm_forward_backward(x, g, b, dy)\nassert abs(sum(dx)) < 1e-5 and len(y) == 4",
        ],
        (
            "1. Compute mean `mu`, variance `var`, inverse std `inv = 1 / sqrt(var + eps)`, normalized `xhat = (x - mu) * inv`, and `y = gamma * xhat + beta`.\n"
            "2. Coupled-variance chain-rule invariant: setting `dxhat[i] = dy[i] * gamma[i]`, exact LayerNorm input gradient simplifies to `(inv / D) * (D * dxhat[i] - sum(dxhat) - xhat[i] * sum(dxhat * xhat))` (note `sum(dx) == 0` and `dx . xhat == 0`!) while `dgamma = dy * xhat` and `dbeta = dy`!\n"
            "3. Guard empty tensors cleanly.\n"
            "4. Complexity: O(D) time and O(D) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def layernorm_forward_backward(\n"
            "    x: List[float],\n"
            "    gamma: List[float],\n"
            "    beta: List[float],\n"
            "    dy: List[float],\n"
            "    eps: float = 1e-5,\n"
            ") -> Tuple[List[float], List[float], List[float], List[float]]:\n"
            '    """Compute LayerNorm forward and exact analytical backward gradients (y, dx, dgamma, dbeta)."""\n'
            "    d = len(x)\n"
            "    if d == 0:\n"
            "        return [], [], [], []\n"
            "    mu = sum(x) / d\n"
            "    var = sum((v - mu) ** 2 for v in x) / d\n"
            "    inv = 1.0 / math.sqrt(var + eps)\n"
            "    xhat = [(v - mu) * inv for v in x]\n"
            "    y = [round(gamma[i] * xhat[i] + beta[i], 6) for i in range(d)]\n"
            "    dxhat = [dy[i] * gamma[i] for i in range(d)]\n"
            "    s1 = sum(dxhat)\n"
            "    s2 = sum(dxhat[i] * xhat[i] for i in range(d))\n"
            "    dx = [round((inv / d) * (d * dxhat[i] - s1 - xhat[i] * s2), 6) for i in range(d)]\n"
            "    dg = [round(dy[i] * xhat[i], 6) for i in range(d)]\n"
            "    db = [round(g, 6) for g in dy]\n"
            "    return y, dx, dg, db\n"
        ),
    ),
    _mk_nu(
        "w3_num_lion_optimizer_step",
        "ml_numerical",
        "easy",
        "Google Lion (`EvoLved Sign Momentum`) Parameter Update Step",
        "Implement Google's Lion optimizer step `lion_step(params, grads, m, lr, beta1=0.9, beta2=0.99, weight_decay=0.01)` computing `update = sign(beta1 * m + (1 - beta1) * grad)`, updating `param -= lr * (update + weight_decay * param)`, and updating `m = beta2 * m + (1 - beta2) * grad`, returning `(new_params, new_m)`.",
        "lion_step",
        "O(P) elementwise pass and O(P) state",
        ["ml", "optimizer", "lion", "sign-momentum"],
        [
            "p, m = lion_step([1.0, -2.0], [0.5, -0.5], [0.0, 0.0], lr=0.1, weight_decay=0.0)\nassert p == [0.9, -1.9] and m == [0.005, -0.005]",
            "p, m = lion_step([10.0], [0.0], [0.0], lr=0.1, weight_decay=0.1)\nassert p == [9.9]",
            "assert lion_step([], [], [], 0.1) == ([], [])",
            "p, m = lion_step([2.0], [-1.0], [1.0], lr=0.5, beta1=0.9, beta2=0.99, weight_decay=0.0)\nassert p == [1.5]",
            "p, m = lion_step([0.0], [0.0], [0.0], lr=0.1, weight_decay=0.0); assert p == [0.0] and m == [0.0]",
        ],
        (
            "1. Compute sign of interpolated momentum `c = beta1 * m_i + (1 - beta1) * g_i` (`+1`, `-1`, or `0`).\n"
            "2. Sign-magnitude decoupling invariant: unlike AdamW's second-moment division, Lion applies uniform-magnitude `+/- lr` updates (`sign(c)`) PLUS decoupled L2 decay `weight_decay * p_i` FIRST, then decays `m` using slower `beta2` so memory footprint drops by 50% (no `v` buffer!)!\n"
            "3. Return fresh rounded `(new_params, new_m)` lists.\n"
            "4. Complexity: O(P) time and O(P) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def lion_step(\n"
            "    params: List[float],\n"
            "    grads: List[float],\n"
            "    m: List[float],\n"
            "    lr: float = 1e-4,\n"
            "    beta1: float = 0.9,\n"
            "    beta2: float = 0.99,\n"
            "    weight_decay: float = 0.01,\n"
            ") -> Tuple[List[float], List[float]]:\n"
            '    """Execute one Lion (sign-momentum + decoupled weight decay) optimizer step."""\n'
            "    if not params:\n"
            "        return [], []\n"
            "    np_list: List[float] = []\n"
            "    nm_list: List[float] = []\n"
            "    for p, g, mi in zip(params, grads, m):\n"
            "        c = beta1 * mi + (1.0 - beta1) * g\n"
            "        sgn = 1.0 if c > 0.0 else (-1.0 if c < 0.0 else 0.0)\n"
            "        np_list.append(round(p - lr * (sgn + weight_decay * p), 6))\n"
            "        nm_list.append(round(beta2 * mi + (1.0 - beta2) * g, 6))\n"
            "    return np_list, nm_list\n"
        ),
    ),
    _mk_nu(
        "w3_num_sor_gauss_seidel_solve",
        "ml_numerical",
        "medium",
        "Successive Over-Relaxation (`SOR`) & Gauss-Seidel Iterative Linear Solver",
        "Solve strictly diagonally dominant system `A x = b` via Successive Over-Relaxation (`omega` in `(0, 2)`, `omega=1.0` equals Gauss-Seidel!) updating `x[i] = (1 - omega)*x[i] + (omega / A[i][i]) * (b[i] - sum_{j!=i} A[i][j]*x[j])` in-place until max residual `< tol`, returning `x` rounded to 6 decimal places.",
        "sor_linear_solve",
        "O(iters * N^2) in-place sweep and O(N) space",
        ["numerical", "sor", "gauss-seidel", "iterative-solver"],
        [
            "x = sor_linear_solve([[4.0, -1.0, 0.0], [-1.0, 4.0, -1.0], [0.0, -1.0, 4.0]], [15.0, 11.25, 10.0], omega=1.1)\nassert all(abs(a - b) < 1e-4 for a, b in zip(x, [5.0, 5.0, 3.75]))",
            "assert sor_linear_solve([[2.0, 0.0], [0.0, 5.0]], [6.0, 20.0], 1.0) == [3.0, 4.0]",
            "assert sor_linear_solve([], [], 1.0) == []",
            "ok = False\ntry:\n    sor_linear_solve([[1.0]], [1.0], 2.0)\nexcept ValueError:\n    ok = True\nassert ok",
            "x = sor_linear_solve([[10.0, 1.0], [1.0, 10.0]], [11.0, 11.0], 1.0); assert x == [1.0, 1.0]",
        ],
        (
            "1. Validate `0.0 < omega < 2.0` (Ostrowski theorem necessity bound for SOR convergence!) and non-zero diagonals.\n"
            "2. In-place Gauss-Seidel freshness invariant: updating `x[i]` immediately using newly computed `x[0..i-1]` and prior `x[i+1..n-1]` doubles convergence rate over Jacobi without extra buffer allocations!\n"
            "3. Stop early once `max_i |sum_j A[i][j]*x[j] - b[i]| <= tol`.\n"
            "4. Complexity: O(iters * N^2) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def sor_linear_solve(\n"
            "    a: List[List[float]],\n"
            "    b: List[float],\n"
            "    omega: float = 1.0,\n"
            "    tol: float = 1e-9,\n"
            "    max_iter: int = 500,\n"
            ") -> List[float]:\n"
            '    """Solve linear system Ax=b via Successive Over-Relaxation (0 < omega < 2)."""\n'
            "    if not (0.0 < omega < 2.0):\n"
            "        raise ValueError('omega must lie in (0, 2)')\n"
            "    n = len(b)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    x = [0.0] * n\n"
            "    for _ in range(max_iter):\n"
            "        for i in range(n):\n"
            "            if abs(a[i][i]) < 1e-14:\n"
            "                raise ValueError('zero diagonal')\n"
            "            sigma = sum(a[i][j] * x[j] for j in range(n) if j != i)\n"
            "            x[i] = (1.0 - omega) * x[i] + (omega / a[i][i]) * (b[i] - sigma)\n"
            "        res = max(abs(sum(a[i][j] * x[j] for j in range(n)) - b[i]) for i in range(n))\n"
            "        if res <= tol:\n"
            "            break\n"
            "    return [round(v, 6) for v in x]\n"
        ),
    ),
    _mk_nu(
        "w3_num_softmax_jvp_jacobian",
        "ml_numerical",
        "medium",
        "Exact Softmax Jacobian-Vector Product (`v^T J_softmax = p * (v - p . v)`) in `O(V)`",
        "Given logit vector `logits: list[float]` and upstream gradient `dy: list[float]`, compute `p = stable_softmax(logits)` and exact gradient `dx = dL/dlogits = J^T dy` in `O(V)` time WITHOUT materializing the `O(V^2)` Jacobian matrix (`dx[i] = p[i] * (dy[i] - dot(p, dy))`), verifying `sum(dx) == 0`!",
        "softmax_vjp",
        "O(V) linear VJP time and O(V) space",
        ["ml", "softmax", "backprop", "jacobian-vector-product"],
        [
            "p, dx = softmax_vjp([2.0, 1.0, 0.0], [1.0, 0.0, -1.0]); assert abs(sum(p) - 1.0) < 1e-5 and abs(sum(dx)) < 1e-5",
            "p, dx = softmax_vjp([1.0, 2.0, 3.0], [5.0, 5.0, 5.0]); assert all(abs(g) < 1e-6 for g in dx)",
            "p, dx = softmax_vjp([1000.0, 1000.0], [1.0, 0.0]); assert p == [0.5, 0.5] and dx == [0.25, -0.25]",
            "assert softmax_vjp([], []) == ([], [])",
            "p, dx = softmax_vjp([4.0], [7.0]); assert p == [1.0] and dx == [0.0]",
        ],
        (
            "1. Compute overflow-free stabilized `p = softmax(logits)` via max-shift.\n"
            "2. Rank-1 Jacobian projection invariant: since `d p_j / d z_i = p_i (delta_{ij} - p_j)`, `sum_j dy_j d p_j / d z_i` factors linearly as `p_i * (dy_i - sum_j (p_j * dy_j))` (notice adding any constant shift to `dy` vanishes identically because `sum(p) == 1`, and `sum(dx) == 0`!)!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(V) time and O(V) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def softmax_vjp(\n"
            "    logits: List[float], dy: List[float]\n"
            ") -> Tuple[List[float], List[float]]:\n"
            '    """Compute stabilized softmax and O(V) exact vector-Jacobian product dx."""\n'
            "    if not logits:\n"
            "        return [], []\n"
            "    mx = max(logits)\n"
            "    exps = [math.exp(z - mx) for z in logits]\n"
            "    tot = sum(exps)\n"
            "    p = [e / tot for e in exps]\n"
            "    dot = sum(pi * gi for pi, gi in zip(p, dy))\n"
            "    dx = [round(pi * (gi - dot), 6) for pi, gi in zip(p, dy)]\n"
            "    return [round(pi, 6) for pi in p], dx\n"
        ),
    ),
]
