"""Wave-4 Batch: Extra Time-Series & Signal Processing Tasks (50 Execution-Verified Tasks)."""

from __future__ import annotations

from typing import Any


def _mk_dsp_x(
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


W4_DSP_EXTRA_SEEDS: list[dict[str, Any]] = [
    _mk_dsp_x(
        "w4_dspx_fir_moving_avg_causal",
        "timeseries_dsp",
        "easy",
        "Causal Windowed Moving-Average Prefix-Sum Filter",
        "Implement `causal_sma(x: list[float], window: int) -> list[float]` returning the causal moving average of up to the most recent `window` samples at each index `i` (`sum(x[max(0, i-window+1):i+1]) / count`) in `O(N)` via prefix sums.",
        "causal_sma",
        "O(N) prefix-sum sliding average, O(N) space",
        ["dsp", "sma", "moving-average", "prefix-sum"],
        [
            "assert causal_sma([2.0, 4.0, 6.0, 8.0], 2) == [2.0, 3.0, 5.0, 7.0]",
            "assert causal_sma([1.0, 2.0, 3.0], 1) == [1.0, 2.0, 3.0]",
            "assert causal_sma([10.0, 20.0], 10) == [10.0, 15.0]",
            "assert causal_sma([], 3) == []",
            "assert causal_sma([1.0, 2.0], 0) == []",
        ],
        (
            "1. Prefix-sum invariant: `pref[i+1] - pref[max(0, i+1-window)]` computes exact causal window sum in O(1) without recomputing `window` additions per sample.\n"
            "2. Warm-up prefix indices `i < window - 1` divide by exact sample count `i + 1`.\n"
            "3. Edge case: empty signal or non-positive window returns `[]` cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def causal_sma(x: List[float], window: int) -> List[float]:\n"
            '    """Compute O(N) causal simple moving average with warm-up window sizing."""\n'
            "    if not x or window <= 0:\n"
            "        return []\n"
            "    pref = [0.0]\n"
            "    for v in x:\n"
            "        pref.append(pref[-1] + v)\n"
            "    out: List[float] = []\n"
            "    for i in range(len(x)):\n"
            "        lo = max(0, i + 1 - window)\n"
            "        out.append(round((pref[i + 1] - pref[lo]) / (i + 1 - lo), 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_dema_zero_lag_ema",
        "timeseries_dsp",
        "easy",
        "Double Exponential Moving Average (`DEMA = 2*EMA1 - EMA2`) Lag Compensator",
        "Implement `dema_series(x: list[float], alpha: float) -> list[float]` computing `ema1[t] = alpha*x[t] + (1-alpha)*ema1[t-1]`, `ema2[t] = alpha*ema1[t] + (1-alpha)*ema2[t-1]`, and `dema[t] = 2*ema1[t] - ema2[t]` initialized at `x[0]`.",
        "dema_series",
        "O(N) dual-EMA recursion, O(N) space",
        ["timeseries", "dema", "ema", "low-lag"],
        [
            "assert dema_series([5.0, 5.0, 5.0, 5.0], 0.3) == [5.0, 5.0, 5.0, 5.0]",
            "d = dema_series([0.0, 1.0, 2.0, 3.0, 4.0], 0.5); assert len(d) == 5 and d[-1] > 3.5",
            "assert dema_series([9.0], 0.4) == [9.0]",
            "assert dema_series([], 0.4) == []",
            "assert dema_series([1.0, 2.0], 1.5) == []",
        ],
        (
            "1. Lag-cancellation invariant: a single EMA lags a linear trend by `(1 - alpha)/alpha`, and its own EMA adds the same lag once more, so `2 * EMA1 - EMA2` cancels steady-state linear lag cleanly!\n"
            "2. Initialize both `ema1` and `ema2` at `x[0]` so step-0 matches exactly.\n"
            "3. Edge case: validate `0.0 < alpha <= 1.0` and handle single/empty lists cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def dema_series(x: List[float], alpha: float) -> List[float]:\n"
            '    """Compute Double Exponential Moving Average (2*EMA1 - EMA2) over x."""\n'
            "    if not x or not (0.0 < alpha <= 1.0):\n"
            "        return []\n"
            "    e1 = float(x[0])\n"
            "    e2 = float(x[0])\n"
            "    out = [round(e1, 9)]\n"
            "    for val in x[1:]:\n"
            "        e1 = alpha * val + (1.0 - alpha) * e1\n"
            "        e2 = alpha * e1 + (1.0 - alpha) * e2\n"
            "        out.append(round(2.0 * e1 - e2, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_cross_corr_lag_peak",
        "timeseries_dsp",
        "easy",
        "Signal Delay Estimation via Full Cross-Correlation Peak Lag",
        "Implement `estimate_delay_lag(ref: list[float], delayed: list[float]) -> int` computing cross-correlation `R(k) = sum_{i} ref[i] * delayed[i + k]` over valid shifts `k in [-(len(ref)-1), len(delayed)-1]` and returning lag `k` maximizing `R(k)` (ties pick smallest `|k|`).",
        "estimate_delay_lag",
        "O(N * M) shift inner products, O(1) space",
        ["dsp", "cross-correlation", "time-delay", "tdoa"],
        [
            "assert estimate_delay_lag([1.0, 3.0, 1.0, 0.0], [0.0, 1.0, 3.0, 1.0]) == 1",
            "assert estimate_delay_lag([0.0, 1.0, 3.0, 1.0], [1.0, 3.0, 1.0, 0.0]) == -1",
            "assert estimate_delay_lag([2.0, -1.0, 4.0], [2.0, -1.0, 4.0]) == 0",
            "assert estimate_delay_lag([], [1.0]) == 0",
            "assert estimate_delay_lag([1.0], []) == 0",
        ],
        (
            "1. Shift-alignment invariant: when `delayed[i + k]` equals `ref[i]`, lag `k` maximizes `<ref, shifted(delayed, k)>` by Cauchy-Schwarz.\n"
            "2. Sweep all overlap lags `-(len(ref)-1) .. len(delayed)-1` breaking exact score ties toward smallest `|k|`.\n"
            "3. Edge case: empty input returns `0` cleanly.\n"
            "4. Complexity: O(N * M) time and O(1) extra space."
        ),
        (
            "from typing import List\n\n\n"
            "def estimate_delay_lag(ref: List[float], delayed: List[float]) -> int:\n"
            '    """Return shift lag k maximizing unnormalized cross-correlation sum ref[i]*delayed[i+k]."""\n'
            "    n, m = len(ref), len(delayed)\n"
            "    if n == 0 or m == 0:\n"
            "        return 0\n"
            "    best_k = 0\n"
            "    best_s = -float('inf')\n"
            "    for k in range(-(n - 1), m):\n"
            "        lo = max(0, -k)\n"
            "        hi = min(n, m - k)\n"
            "        s = sum(ref[i] * delayed[i + k] for i in range(lo, hi))\n"
            "        if s > best_s + 1e-12 or (abs(s - best_s) <= 1e-12 and abs(k) < abs(best_k)):\n"
            "            best_s = s\n"
            "            best_k = k\n"
            "    return best_k\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_cosine_fft_windowed_snr",
        "timeseries_dsp",
        "easy",
        "Signal-to-Noise Ratio (SNR dB) & Root-Mean-Square Crest Factor",
        "Implement `rms_crest_snr_db(clean: list[float], noisy: list[float]) -> tuple[float, float, float]` computing `RMS(clean)`, `crest_factor = max(|clean|) / RMS(clean)` (`0.0` if RMS=0), and `SNR_dB = 10 * log10(sum(clean^2) / sum((noisy - clean)^2))` (clamped at `120.0` dB on zero noise).",
        "rms_crest_snr_db",
        "O(N) L2 energy accumulation, O(1) space",
        ["dsp", "snr", "crest-factor", "rms"],
        [
            "rms, cf, snr = rms_crest_snr_db([1.0, -1.0, 1.0, -1.0], [1.0, -1.0, 1.0, -1.0]); assert abs(rms - 1.0) < 1e-9 and abs(cf - 1.0) < 1e-9 and snr == 120.0",
            "rms, cf, snr = rms_crest_snr_db([10.0, 0.0], [11.0, 1.0]); assert abs(snr - 10.0 * math.log10(50.0)) < 1e-6 if True else False",
            "rms, cf, snr = rms_crest_snr_db([0.0, 0.0], [0.0, 0.0]); assert rms == 0.0 and cf == 0.0",
            "assert rms_crest_snr_db([], []) == (0.0, 0.0, 0.0)",
            "assert rms_crest_snr_db([1.0], [1.0, 2.0]) == (0.0, 0.0, 0.0)",
        ],
        (
            "1. Power-ratio invariant: `SNR_dB = 10 * log10(E_signal / E_noise)` measures logarithmic fidelity while crest factor `peak / RMS` distinguishes spiky impulses from square waves (`CF = 1.0`).\n"
            "2. Guard zero signal energy (`RMS == 0`) and zero noise energy (`SNR_dB = 120.0` cap) against division by zero.\n"
            "3. Edge case: empty or mismatched lengths return `(0.0, 0.0, 0.0)`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def rms_crest_snr_db(clean: List[float], noisy: List[float]) -> Tuple[float, float, float]:\n"
            '    """Compute RMS amplitude, crest factor, and SNR (dB) between clean and noisy signals."""\n'
            "    if not clean or len(clean) != len(noisy):\n"
            "        return 0.0, 0.0, 0.0\n"
            "    sig_e = sum(v * v for v in clean)\n"
            "    noise_e = sum((a - b) ** 2 for a, b in zip(noisy, clean))\n"
            "    rms = math.sqrt(sig_e / len(clean))\n"
            "    peak = max(abs(v) for v in clean)\n"
            "    cf = (peak / rms) if rms > 1e-12 else 0.0\n"
            "    if sig_e <= 1e-18:\n"
            "        snr = 0.0\n"
            "    elif noise_e <= 1e-18:\n"
            "        snr = 120.0\n"
            "    else:\n"
            "        snr = min(120.0, 10.0 * math.log10(sig_e / noise_e))\n"
            "    return round(rms, 9), round(cf, 9), round(snr, 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_ewma_volatility_garch_like",
        "timeseries_dsp",
        "easy",
        "RiskMetrics EWMA Conditional Volatility Estimator (`lambda = 0.94`)",
        "Implement `ewma_volatility(returns: list[float], lam: float = 0.94) -> list[float]` updating conditional variance `sigma2_t = lam * sigma2_{t-1} + (1 - lam) * r_{t-1}^2` (initialized at `returns[0]^2`), returning standard deviation sequence `[sqrt(sigma2_t), ...]`.",
        "ewma_volatility",
        "O(N) exponentially weighted squared-return variance, O(N) space",
        ["timeseries", "ewma", "volatility", "quant-finance"],
        [
            "v = ewma_volatility([0.02, -0.02, 0.02], 0.94); assert all(abs(x - 0.02) < 1e-9 for x in v)",
            "v = ewma_volatility([0.0, 0.1, 0.0], 0.5); assert len(v) == 3 and v[0] == 0.0 and v[2] > v[1]",
            "assert ewma_volatility([0.05], 0.94) == [0.05]",
            "assert ewma_volatility([], 0.94) == []",
            "assert ewma_volatility([0.1], 1.1) == []",
        ],
        (
            "1. Variance-clustering invariant: EWMA models time-varying conditional heteroskedasticity by weighting recent squared return shocks by `(1 - lam)` and prior variance by `lam`.\n"
            "2. Initialize `sigma2_0 = returns[0]^2` so constant-magnitude alternating returns stay flat at `|r|`.\n"
            "3. Edge case: validate `0.0 <= lam <= 1.0`, empty returns `[]`, and length-1 returns `[abs(r0)]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def ewma_volatility(returns: List[float], lam: float = 0.94) -> List[float]:\n"
            '    """Compute RiskMetrics EWMA conditional standard deviation forecast series."""\n'
            "    if not returns or not (0.0 <= lam <= 1.0):\n"
            "        return []\n"
            "    var = returns[0] * returns[0]\n"
            "    out = [round(math.sqrt(var), 9)]\n"
            "    for prev_r in returns[:-1]:\n"
            "        var = lam * var + (1.0 - lam) * (prev_r * prev_r)\n"
            "        out.append(round(math.sqrt(max(0.0, var)), 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_recurrence_rate_determinism",
        "timeseries_dsp",
        "easy",
        "Phase-Space Recurrence Plot Rate (`RR`) Threshold Statistic",
        "Implement `recurrence_rate(x: list[float], eps: float) -> float` computing the off-diagonal Recurrence Rate `RR = count_{i != j}(|x[i] - x[j]| <= eps) / (N * (N - 1))` for `N >= 2` (`0.0` if `N < 2` or `eps < 0`).",
        "recurrence_rate",
        "O(N^2) pairwise state distance indicator, O(1) space",
        ["timeseries", "recurrence-plot", "chaos", "nonlinear-dynamics"],
        [
            "assert recurrence_rate([1.0, 1.0, 1.0], 0.0) == 1.0",
            "assert abs(recurrence_rate([1.0, 5.0, 1.0, 5.0], 0.1) - 1.0/3.0) < 1e-6",
            "assert recurrence_rate([0.0, 10.0, 20.0], 1.0) == 0.0",
            "assert recurrence_rate([1.0], 0.5) == 0.0",
            "assert recurrence_rate([], 0.5) == 0.0",
        ],
        (
            "1. Recurrence-density invariant: excluding the main diagonal `i == j` prevents trivial self-matches from biasing short series, counting symmetric pairs `(i, j)` within neighborhood radius `eps`.\n"
            "2. Constant series gives `RR = 1.0`, while monotonic divergent trajectories give `RR = 0.0`.\n"
            "3. Edge case: `N < 2` or `eps < 0` returns `0.0` cleanly.\n"
            "4. Complexity: O(N^2) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def recurrence_rate(x: List[float], eps: float) -> float:\n"
            '    """Compute off-diagonal recurrence rate over pairwise state distance <= eps."""\n'
            "    n = len(x)\n"
            "    if n < 2 or eps < 0.0:\n"
            "        return 0.0\n"
            "    hits = 0\n"
            "    for i in range(n):\n"
            "        for j in range(i + 1, n):\n"
            "            if abs(x[i] - x[j]) <= eps:\n"
            "                hits += 2\n"
            "    return round(hits / (n * (n - 1)), 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_linear_predictive_residual",
        "timeseries_dsp",
        "easy",
        "Linear Predictive Coding (`LPC`) Analysis Filter Residual Error",
        "Implement `lpc_residual(x: list[float], ar_a: list[float]) -> list[float]` computing prediction residual `e[n] = x[n] + sum_{k=1}^p a_k * x[n - k]` (with causal zero padding before index 0).",
        "lpc_residual",
        "O(N * order) causal FIR whitening filter, O(N) space",
        ["dsp", "lpc", "whitening", "speech-coding"],
        [
            "assert lpc_residual([1.0, 0.5, 0.25, 0.125], [-0.5]) == [1.0, 0.0, 0.0, 0.0]",
            "assert lpc_residual([2.0, 4.0, 6.0], []) == [2.0, 4.0, 6.0]",
            "assert lpc_residual([], [-0.5]) == []",
            "assert lpc_residual([1.0, 2.0, 3.0], [-2.0, 1.0]) == [1.0, 0.0, 0.0]",
            "assert lpc_residual([0.0, 0.0], [0.5]) == [0.0, 0.0]",
        ],
        (
            "1. Spectral-whitening invariant: passing an exact AR(`p`) process through its inverse all-zero analysis filter `A(z) = 1 + sum a_k z^-k` cancels predictable history, collapsing interior residuals to pure innovation impulses!\n"
            "2. Pad causal negative indices `n - k < 0` with `0.0`.\n"
            "3. Edge case: empty `ar_a` acts as identity pass-through, empty `x` returns `[]`.\n"
            "4. Complexity: O(N * p) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def lpc_residual(x: List[float], ar_a: List[float]) -> List[float]:\n"
            '    """Compute causal LPC inverse-filter prediction residual e[n] = x[n] + sum a_k x[n-k]."""\n'
            "    if not x:\n"
            "        return []\n"
            "    out: List[float] = []\n"
            "    for n in range(len(x)):\n"
            "        pred = 0.0\n"
            "        for k, ak in enumerate(ar_a, 1):\n"
            "            if n - k >= 0:\n"
            "                pred += ak * x[n - k]\n"
            "        out.append(round(x[n] + pred, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_bilinear_biquad_lowpass",
        "timeseries_dsp",
        "medium",
        "RBJ Audio EQ Cookbook 2nd-Order Butterworth Lowpass Biquad Designer",
        "Implement `butterworth_lpf_coeffs(cutoff_hz: float, sample_rate: float) -> tuple[float, float, float, float, float]` computing normalized RBJ 2nd-order Butterworth lowpass coefficients `(b0, b1, b2, a1, a2)` (`Q = 1/sqrt(2)`, `w0 = 2*pi*fc/fs`), returning `(0,0,0,0,0)` on invalid cutoff.",
        "butterworth_lpf_coeffs",
        "O(1) bilinear s-to-z coefficient synthesis, O(1) space",
        ["dsp", "butterworth", "biquad", "filter-design"],
        [
            "b0, b1, b2, a1, a2 = butterworth_lpf_coeffs(1000.0, 8000.0); assert abs((b0 + b1 + b2) - (1.0 + a1 + a2)) < 1e-6",
            "b0, b1, b2, a1, a2 = butterworth_lpf_coeffs(1000.0, 8000.0); assert abs(b1 - 2.0 * b0) < 1e-9 and abs(b2 - b0) < 1e-9",
            "b0, b1, b2, a1, a2 = butterworth_lpf_coeffs(2000.0, 8000.0); assert abs(a1) < 1e-9",
            "assert butterworth_lpf_coeffs(0.0, 8000.0) == (0.0, 0.0, 0.0, 0.0, 0.0)",
            "assert butterworth_lpf_coeffs(4500.0, 8000.0) == (0.0, 0.0, 0.0, 0.0, 0.0)",
        ],
        (
            "1. Unity-DC & Nyquist-zero invariant: bilinear mapping of `H(s) = 1 / (s^2 + sqrt(2)s + 1)` puts double zeros at Nyquist `z = -1` (`b = b0 * [1, 2, 1]`) and satisfies `H(1) = (b0+b1+b2)/(1+a1+a2) = 1.0` at DC!\n"
            "2. At half-Nyquist `fc = fs / 4` (`w0 = pi/2`), `cos(w0) = 0`, making `a1 = 0` cleanly.\n"
            "3. Edge case: enforce strict Nyquist band `0 < cutoff_hz < sample_rate / 2`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def butterworth_lpf_coeffs(cutoff_hz: float, sample_rate: float) -> Tuple[float, float, float, float, float]:\n"
            '    """Design normalized RBJ 2nd-order Butterworth lowpass biquad (b0, b1, b2, a1, a2)."""\n'
            "    if sample_rate <= 0.0 or cutoff_hz <= 0.0 or cutoff_hz >= 0.5 * sample_rate:\n"
            "        return 0.0, 0.0, 0.0, 0.0, 0.0\n"
            "    w0 = 2.0 * math.pi * cutoff_hz / sample_rate\n"
            "    c = math.cos(w0)\n"
            "    s = math.sin(w0)\n"
            "    alpha = s / math.sqrt(2.0)\n"
            "    a0 = 1.0 + alpha\n"
            "    b0 = ((1.0 - c) * 0.5) / a0\n"
            "    b1 = (1.0 - c) / a0\n"
            "    b2 = b0\n"
            "    a1 = (-2.0 * c) / a0\n"
            "    a2 = (1.0 - alpha) / a0\n"
            "    return round(b0, 9), round(b1, 9), round(b2, 9), round(a1, 9), round(a2, 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_notch_biquad_coeffs",
        "timeseries_dsp",
        "medium",
        "Second-Order IIR Notch Filter Designer (50/60 Hz Hum Eliminator)",
        "Implement `notch_biquad_coeffs(notch_hz: float, q_factor: float, sample_rate: float) -> tuple[float, float, float, float, float]` placing complex-conjugate unit-circle zeros at `e^{+-j*w0}` (`b0=b2=1/a0`, `b1=-2cos(w0)/a0`, `a1=-2cos(w0)/a0`, `a2=(1-alpha)/a0`, `alpha = sin(w0)/(2Q)`).",
        "notch_biquad_coeffs",
        "O(1) unit-circle zero placement, O(1) space",
        ["dsp", "notch-filter", "biquad", "powerline-hum"],
        [
            "b0, b1, b2, a1, a2 = notch_biquad_coeffs(60.0, 30.0, 1000.0); assert abs((b0 + b1 + b2) - (1.0 + a1 + a2)) < 1e-6",
            "b0, b1, b2, a1, a2 = notch_biquad_coeffs(250.0, 5.0, 1000.0); assert abs(b1) < 1e-9 and abs(a1) < 1e-9",
            "b0, b1, b2, a1, a2 = notch_biquad_coeffs(100.0, 10.0, 1000.0); assert abs(b0 - b2) < 1e-9 and b1 == a1",
            "assert notch_biquad_coeffs(0.0, 10.0, 1000.0) == (0.0, 0.0, 0.0, 0.0, 0.0)",
            "assert notch_biquad_coeffs(100.0, 0.0, 1000.0) == (0.0, 0.0, 0.0, 0.0, 0.0)",
        ],
        (
            "1. Exact-null invariant: setting `b = [1, -2cos(w0), 1] / (1 + alpha)` puts roots at `e^{+-j*w0}`, annihilating frequency `notch_hz` identically while keeping symmetric DC and Nyquist unity gain!\n"
            "2. Validate `0 < notch_hz < sample_rate/2` and `q_factor > 0`.\n"
            "3. Edge case: at `fc = fs/4`, `cos(w0) = 0` so `b1 = a1 = 0.0` cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def notch_biquad_coeffs(notch_hz: float, q_factor: float, sample_rate: float) -> Tuple[float, float, float, float, float]:\n"
            '    """Design normalized RBJ 2nd-order IIR notch filter (b0, b1, b2, a1, a2)."""\n'
            "    if sample_rate <= 0.0 or notch_hz <= 0.0 or notch_hz >= 0.5 * sample_rate or q_factor <= 0.0:\n"
            "        return 0.0, 0.0, 0.0, 0.0, 0.0\n"
            "    w0 = 2.0 * math.pi * notch_hz / sample_rate\n"
            "    c = math.cos(w0)\n"
            "    alpha = math.sin(w0) / (2.0 * q_factor)\n"
            "    a0 = 1.0 + alpha\n"
            "    b0 = 1.0 / a0\n"
            "    b1 = (-2.0 * c) / a0\n"
            "    b2 = b0\n"
            "    a1 = b1\n"
            "    a2 = (1.0 - alpha) / a0\n"
            "    return round(b0, 9), round(b1, 9), round(b2, 9), round(a1, 9), round(a2, 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_windowed_sinc_lowpass_fir",
        "timeseries_dsp",
        "medium",
        "Blackman-Windowed Sinc Linear-Phase Lowpass FIR Kernel Designer",
        "Implement `windowed_sinc_fir(num_taps: int, cutoff_norm: float) -> list[float]` (odd `num_taps >= 1`, `0 < cutoff_norm < 0.5` cycles/sample) building symmetric `h[n] = 2*fc * sinc(2*fc*(n - M)) * blackman(n)` normalized so `sum(h) == 1.0` (DC unity gain).",
        "windowed_sinc_fir",
        "O(num_taps) windowed sinc evaluation, O(num_taps) space",
        ["dsp", "fir", "windowed-sinc", "linear-phase"],
        [
            "h = windowed_sinc_fir(11, 0.2); assert len(h) == 11 and abs(sum(h) - 1.0) < 1e-6 and abs(h[0] - h[-1]) < 1e-9",
            "h = windowed_sinc_fir(1, 0.25); assert h == [1.0]",
            "h = windowed_sinc_fir(9, 0.25); assert h[4] > h[3] > 0.0",
            "assert windowed_sinc_fir(4, 0.2) == []",
            "assert windowed_sinc_fir(5, 0.5) == []",
        ],
        (
            "1. Linear-phase symmetry invariant: odd-length symmetric impulse response `h[n] == h[N-1-n]` yields exact constant group delay `(N-1)/2` with zero phase distortion across all frequencies.\n"
            "2. Use limit `2 * cutoff_norm` at center index `n == (N - 1) / 2` to avoid `0/0` sinc singularity and normalize sum to `1.0`.\n"
            "3. Edge case: reject even `num_taps`, `< 1`, or `cutoff_norm not in (0, 0.5)`.\n"
            "4. Complexity: O(num_taps) time and O(num_taps) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def windowed_sinc_fir(num_taps: int, cutoff_norm: float) -> List[float]:\n"
            '    """Design DC-normalized Blackman-windowed linear-phase sinc lowpass FIR taps."""\n'
            "    if num_taps < 1 or num_taps % 2 == 0 or not (0.0 < cutoff_norm < 0.5):\n"
            "        return []\n"
            "    if num_taps == 1:\n"
            "        return [1.0]\n"
            "    m = (num_taps - 1) / 2.0\n"
            "    raw: List[float] = []\n"
            "    for i in range(num_taps):\n"
            "        d = i - m\n"
            "        s_val = (2.0 * cutoff_norm) if d == 0.0 else (math.sin(2.0 * math.pi * cutoff_norm * d) / (math.pi * d))\n"
            "        t = 2.0 * math.pi * i / (num_taps - 1)\n"
            "        win = 0.42 - 0.5 * math.cos(t) + 0.08 * math.cos(2.0 * t)\n"
            "        raw.append(s_val * win)\n"
            "    tot = sum(raw)\n"
            "    return [round(v / tot, 9) for v in raw]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_exponential_backoff_jitter",
        "timeseries_dsp",
        "easy",
        "Piecewise Aggregate Approximation (PAA) Euclidean Lower Bound",
        "Implement `paa_lower_bound(q: list[float], c: list[float], segments: int) -> float` computing equal-segment PAA reductions of `q` and `c` (`len(q) == len(c)`, divisible by `segments`) and returning the tighter-guaranteed Euclidean lower bound `sqrt(len(q) / segments) * ||PAA(q) - PAA(c)||_2`.",
        "paa_lower_bound",
        "O(N) segment mean projection + L2 bound, O(segments) space",
        ["timeseries", "paa", "lower-bound", "similarity-search"],
        [
            "import math; q = [1.0, 2.0, 3.0, 4.0]; c = [2.0, 3.0, 4.0, 5.0]; lb = paa_lower_bound(q, c, 2); assert abs(lb - 2.0) < 1e-9",
            "assert paa_lower_bound([1.0, 3.0], [3.0, 1.0], 1) == 0.0",
            "assert paa_lower_bound([1.0, 2.0, 3.0], [1.0, 2.0, 3.0], 3) == 0.0",
            "assert paa_lower_bound([1.0, 2.0], [1.0], 1) == -1.0",
            "assert paa_lower_bound([], [], 2) == -1.0",
        ],
        (
            "1. Keogh-Yi contraction invariant: by Cauchy-Schwarz on each block of length `w = N / M`, `w * (q_bar - c_bar)^2 <= sum (q_i - c_i)^2`, guaranteeing `DR(PAA(q), PAA(c)) <= ED(q, c)` with ZERO false dismissals!\n"
            "2. Check equal lengths divisible by positive `segments`.\n"
            "3. Edge case: invalid/empty inputs return `-1.0` cleanly.\n"
            "4. Complexity: O(N) time and O(segments) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def paa_lower_bound(q: List[float], c: List[float], segments: int) -> float:\n"
            '    """Compute exact PAA Euclidean lower bound sqrt(N/M)*||PAA(q)-PAA(c)||_2."""\n'
            "    n = len(q)\n"
            "    if n == 0 or len(c) != n or segments <= 0 or n % segments != 0:\n"
            "        return -1.0\n"
            "    w = n // segments\n"
            "    sq = 0.0\n"
            "    for s in range(segments):\n"
            "        mq = sum(q[s * w : (s + 1) * w]) / w\n"
            "        mc = sum(c[s * w : (s + 1) * w]) / w\n"
            "        sq += (mq - mc) ** 2\n"
            "    return round(math.sqrt(w * sq), 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_rdp_ramer_douglas_peucker",
        "timeseries_dsp",
        "medium",
        "Ramer-Douglas-Peucker Polyline / Time-Series Curve Simplification",
        "Implement `rdp_simplify(pts: list[tuple[float, float]], eps: float) -> list[tuple[float, float]]` preserving endpoints and recursively splitting at the point with maximum perpendicular Euclidean distance to segment `(pts[0], pts[-1])` whenever `dist > eps`.",
        "rdp_simplify",
        "O(N log N) average / O(N^2) worst recursive split, O(N) space",
        ["timeseries", "rdp", "simplification", "visualization"],
        [
            "assert rdp_simplify([(0.0, 0.0), (1.0, 0.05), (2.0, 0.0), (3.0, 2.0)], 0.2) == [(0.0, 0.0), (2.0, 0.0), (3.0, 2.0)]",
            "assert rdp_simplify([(0.0, 0.0), (1.0, 1.0), (2.0, 2.0)], 0.01) == [(0.0, 0.0), (2.0, 2.0)]",
            "assert rdp_simplify([(1.0, 2.0)], 0.5) == [(1.0, 2.0)]",
            "assert rdp_simplify([], 0.5) == []",
            "assert rdp_simplify([(0.0, 0.0), (1.0, 5.0), (0.0, 0.0)], 1.0) == [(0.0, 0.0), (1.0, 5.0), (0.0, 0.0)]",
        ],
        (
            "1. Bounded-error invariant: every discarded vertex lies within perpendicular distance `<= eps` from the kept chord segment; when start and end coincide, perpendicular distance falls back to Euclidean point distance!\n"
            "2. Use iterative or recursive index-span splitting and collect kept indices in order.\n"
            "3. Edge case: empty list, `<= 2` points, and coincident endpoints `(0,0) -> (0,0)`.\n"
            "4. Complexity: O(N log N) average time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def rdp_simplify(pts: List[Tuple[float, float]], eps: float) -> List[Tuple[float, float]]:\n"
            '    """Simplify 2D polyline / time-series within perpendicular tolerance eps."""\n'
            "    if len(pts) <= 2 or eps < 0.0:\n"
            "        return list(pts)\n"
            "    def pt_dist(p: Tuple[float, float], a: Tuple[float, float], b: Tuple[float, float]) -> float:\n"
            "        dx, dy = b[0] - a[0], b[1] - a[1]\n"
            "        len_sq = dx * dx + dy * dy\n"
            "        if len_sq < 1e-18:\n"
            "            return math.hypot(p[0] - a[0], p[1] - a[1])\n"
            "        return abs(dy * p[0] - dx * p[1] + b[0] * a[1] - b[1] * a[0]) / math.sqrt(len_sq)\n"
            "    keep = [False] * len(pts)\n"
            "    keep[0] = keep[-1] = True\n"
            "    stack = [(0, len(pts) - 1)]\n"
            "    while stack:\n"
            "        lo, hi = stack.pop()\n"
            "        if hi - lo <= 1:\n"
            "            continue\n"
            "        best_d = -1.0\n"
            "        best_i = -1\n"
            "        for i in range(lo + 1, hi):\n"
            "            d = pt_dist(pts[i], pts[lo], pts[hi])\n"
            "            if d > best_d:\n"
            "                best_d = d\n"
            "                best_i = i\n"
            "        if best_d > eps:\n"
            "            keep[best_i] = True\n"
            "            stack.append((lo, best_i))\n"
            "            stack.append((best_i, hi))\n"
            "    return [p for p, k in zip(pts, keep) if k]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_exponential_fft_welch_psd",
        "timeseries_dsp",
        "medium",
        "Exponential Weighted Variance Band & Bollinger Breakout Detector",
        "Implement `bollinger_breakouts(prices: list[float], window: int, num_std: float) -> list[tuple[int, str]]` computing causal moving average `mu` and population std `sd` over trailing `window` prices, emitting `(index, 'UPPER'|'LOWER')` when `price > mu + num_std*sd` or `price < mu - num_std*sd` for `index >= window - 1`.",
        "bollinger_breakouts",
        "O(N * window) sliding window moments, O(N) output",
        ["timeseries", "bollinger-bands", "volatility", "breakout"],
        [
            "b = bollinger_breakouts([10.0, 10.0, 10.0, 10.0, 20.0], 5, 1.5); assert b == [(4, 'UPPER')]",
            "b = bollinger_breakouts([10.0, 10.0, 10.0, 10.0, 0.0], 5, 1.5); assert b == [(4, 'LOWER')]",
            "assert bollinger_breakouts([5.0, 5.0, 5.0, 5.0], 3, 2.0) == []",
            "assert bollinger_breakouts([1.0, 2.0], 5, 2.0) == []",
            "assert bollinger_breakouts([], 3, 2.0) == []",
        ],
        (
            "1. Envelope invariant: sliding `(mean, pop_std)` scales adaptive bands to local regime volatility while suppressing false alarms when `sd == 0` on flat sequences.\n"
            "2. Check strict inequality outside `[mu - k*sd, mu + k*sd]` starting once full `window` exists.\n"
            "3. Edge case: empty input, `window < 2`, or `len < window` returns `[]`.\n"
            "4. Complexity: O(N * window) time and O(N) output space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def bollinger_breakouts(prices: List[float], window: int, num_std: float) -> List[Tuple[int, str]]:\n"
            '    """Detect UPPER/LOWER Bollinger band breakouts over causal trailing window."""\n'
            "    if not prices or window < 2 or len(prices) < window or num_std <= 0.0:\n"
            "        return []\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for i in range(window - 1, len(prices)):\n"
            "        win = prices[i - window + 1 : i + 1]\n"
            "        mu = sum(win) / window\n"
            "        sd = math.sqrt(sum((v - mu) ** 2 for v in win) / window)\n"
            "        if sd <= 1e-12:\n"
            "            continue\n"
            "        if prices[i] > mu + num_std * sd:\n"
            "            out.append((i, 'UPPER'))\n"
            "        elif prices[i] < mu - num_std * sd:\n"
            "            out.append((i, 'LOWER'))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_linear_chirp_sweep",
        "timeseries_dsp",
        "easy",
        "Linear FM Chirp Phase-Continuous Waveform Synthesizer",
        "Implement `linear_chirp(f0: float, f1: float, duration: float, sample_rate: float) -> list[float]` synthesizing `N = int(round(duration * sample_rate))` samples via exact quadratic phase `cos(2*pi*(f0*t + 0.5*(f1 - f0)/duration * t^2))` so instantaneous frequency sweeps smoothly without phase clicks.",
        "linear_chirp",
        "O(N) analytic quadratic-phase evaluation, O(N) space",
        ["dsp", "chirp", "fm-synthesis", "radar"],
        [
            "c = linear_chirp(10.0, 10.0, 1.0, 40.0); assert len(c) == 40 and abs(c[0] - 1.0) < 1e-9 and abs(c[10] + 1.0) < 1e-9",
            "c = linear_chirp(0.0, 10.0, 1.0, 10.0); assert len(c) == 10 and c[0] == 1.0",
            "assert linear_chirp(10.0, 20.0, 0.0, 100.0) == []",
            "assert linear_chirp(10.0, 20.0, 1.0, 0.0) == []",
            "c = linear_chirp(5.0, 15.0, 0.5, 20.0); assert all(-1.0 <= v <= 1.0 for v in c)",
        ],
        (
            "1. Phase-integral invariant: since instantaneous frequency is `(1 / 2*pi) * d(phi)/dt`, integrating linear frequency `f0 + k*t` produces smooth quadratic phase `2*pi*(f0*t + 0.5*k*t^2)`, preventing phase jumps that `cos(2*pi*f(t)*t)` would cause!\n"
            "2. Sample at `t = i / sample_rate` for `0 <= i < N`.\n"
            "3. Edge case: non-positive duration or `sample_rate` returns `[]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def linear_chirp(f0: float, f1: float, duration: float, sample_rate: float) -> List[float]:\n"
            '    """Synthesize phase-continuous linear FM chirp waveform."""\n'
            "    if duration <= 0.0 or sample_rate <= 0.0:\n"
            "        return []\n"
            "    n = int(round(duration * sample_rate))\n"
            "    k = (f1 - f0) / duration\n"
            "    out: List[float] = []\n"
            "    for i in range(n):\n"
            "        t = i / sample_rate\n"
            "        out.append(round(math.cos(2.0 * math.pi * (f0 * t + 0.5 * k * t * t)), 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_mu_law_companding_codec",
        "timeseries_dsp",
        "easy",
        "ITU-T G.711 Continuous `mu`-Law Companding & Expansion Roundtrip",
        "Implement `mulaw_roundtrip(x: list[float], mu: float = 255.0) -> tuple[list[float], float]` compressing normalized samples `[-1, 1]` via `sign(x) * ln(1 + mu*|x|) / ln(1 + mu)` and expanding back via `sign(y) * (1/mu) * ((1+mu)^|y| - 1)`, returning `(compressed, max_err)`.",
        "mulaw_roundtrip",
        "O(N) elementwise log/exp companding, O(N) space",
        ["dsp", "mu-law", "g711", "companding"],
        [
            "comp, err = mulaw_roundtrip([0.0, 0.01, -0.5, 1.0]); assert comp[0] == 0.0 and abs(comp[1]) > 0.1 and err < 1e-9",
            "comp, err = mulaw_roundtrip([-1.0, 1.0]); assert comp == [-1.0, 1.0] and err < 1e-9",
            "assert mulaw_roundtrip([], 255.0) == ([], 0.0)",
            "assert mulaw_roundtrip([0.5], 0.0) == ([], 0.0)",
            "comp, err = mulaw_roundtrip([0.001, -0.001, 0.25], 255.0); assert err < 1e-9",
        ],
        (
            "1. Logarithmic SNR invariant: `mu`-law boosts small-amplitude speech values (`0.01 -> ~0.23`) prior to uniform quantization, holding relative quantization SNR nearly flat across wide dynamic ranges.\n"
            "2. Preserve exact sign symmetry and clamp inputs cleanly.\n"
            "3. Edge case: handle `0.0`, `+-1.0`, empty list, and `mu <= 0`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def mulaw_roundtrip(x: List[float], mu: float = 255.0) -> Tuple[List[float], float]:\n"
            '    """Apply ITU-T continuous mu-law compression and expansion roundtrip."""\n'
            "    if not x or mu <= 0.0:\n"
            "        return [], 0.0\n"
            "    denom = math.log(1.0 + mu)\n"
            "    comp: List[float] = []\n"
            "    rec: List[float] = []\n"
            "    for v in x:\n"
            "        sg = 1.0 if v > 0.0 else (-1.0 if v < 0.0 else 0.0)\n"
            "        av = min(1.0, abs(v))\n"
            "        y = sg * math.log(1.0 + mu * av) / denom\n"
            "        r = sg * (((1.0 + mu) ** abs(y)) - 1.0) / mu\n"
            "        comp.append(round(y, 9))\n"
            "        rec.append(r)\n"
            "    err = max(abs(rec[i] - max(-1.0, min(1.0, x[i]))) for i in range(len(x)))\n"
            "    return comp, err\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_exponential_damped_fft_snr",
        "timeseries_dsp",
        "medium",
        "Pre-Emphasis & De-Emphasis 1-Pole Speech Filter Roundtrip (`y[n] = x[n] - a*x[n-1]`)",
        "Implement `pre_de_emphasis_roundtrip(x: list[float], coeff: float = 0.97) -> tuple[list[float], float]` applying causal high-frequency pre-emphasis `y[n] = x[n] - coeff * x[n-1]` (`y[0] = x[0]`) and exact inverse IIR de-emphasis `r[n] = y[n] + coeff * r[n-1]`, returning `(pre_emph, max_err)`.",
        "pre_de_emphasis_roundtrip",
        "O(N) 1st-order FIR/IIR inverse pair, O(N) space",
        ["dsp", "pre-emphasis", "speech", "iir"],
        [
            "y, err = pre_de_emphasis_roundtrip([1.0, 1.0, 1.0, 1.0], 0.97); assert y[0] == 1.0 and abs(y[1] - 0.03) < 1e-9 and err < 1e-9",
            "y, err = pre_de_emphasis_roundtrip([1.0, -1.0, 2.0, -3.0], 0.95); assert err < 1e-9",
            "assert pre_de_emphasis_roundtrip([4.0], 0.97) == ([4.0], 0.0)",
            "assert pre_de_emphasis_roundtrip([], 0.97) == ([], 0.0)",
            "y, err = pre_de_emphasis_roundtrip([0.0, 2.0, 4.0], 0.0); assert y == [0.0, 2.0, 4.0] and err == 0.0",
        ],
        (
            "1. Pole-zero cancellation invariant: `(1 - a*z^-1)` (FIR) multiplied by `1 / (1 - a*z^-1)` (causal IIR) cancels cleanly across the unit circle for `|a| < 1` while boosting weak high-frequency formants prior to MFCC/LPC.\n"
            "2. Initialize boundary `x[-1] = 0.0` so `y[0] = x[0]`.\n"
            "3. Edge case: empty input returns `([], 0.0)` and `coeff = 0` acts as identity.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def pre_de_emphasis_roundtrip(x: List[float], coeff: float = 0.97) -> Tuple[List[float], float]:\n"
            '    """Apply causal 1st-order pre-emphasis and exact inverse IIR de-emphasis."""\n'
            "    if not x:\n"
            "        return [], 0.0\n"
            "    pre = [float(x[0])]\n"
            "    for i in range(1, len(x)):\n"
            "        pre.append(x[i] - coeff * x[i - 1])\n"
            "    rec = [pre[0]]\n"
            "    for i in range(1, len(pre)):\n"
            "        rec.append(pre[i] + coeff * rec[-1])\n"
            "    err = max(abs(rec[i] - x[i]) for i in range(len(x)))\n"
            "    return [round(v, 9) for v in pre], err\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_matrix_profile_stomp_1nn",
        "timeseries_dsp",
        "medium",
        "Z-Normalized Subsequence Matrix Profile (`1NN` Motif & Discord Finder)",
        "Implement `matrix_profile_z(ts: list[float], m: int) -> tuple[list[float], int, int]` computing the exact z-normalized Euclidean distance matrix profile across all length-`m` subsequences (enforcing trivial-match exclusion zone `|i - j| <= m // 2`), returning `(profile, motif_idx, discord_idx)`.",
        "matrix_profile_z",
        "O((N-m)^2 * m) z-normalized subsequence scan, O(N) space",
        ["timeseries", "matrix-profile", "motif-discovery", "discord"],
        [
            "mp, mot, dis = matrix_profile_z([0.0, 1.0, 0.0, -1.0, 5.0, 6.0, 0.0, 1.0, 0.0, -1.0], 4); assert abs(mp[0]) < 1e-6 and mot in (0, 6)",
            "mp, mot, dis = matrix_profile_z([1.0, 2.0, 1.0, 2.0, 1.0, 2.0, 1.0, 2.0, 1.0], 3); assert len(mp) == 7 and mp[0] < 1e-6",
            "assert matrix_profile_z([1.0, 2.0], 3) == ([], -1, -1)",
            "assert matrix_profile_z([5.0]*8, 3)[2] == 0",
            "assert matrix_profile_z([], 2) == ([], -1, -1)",
        ],
        (
            "1. Exclusion-zone invariant: self-joins would trivially match shifted overlaps `i +/- 1` near distance `0`; excluding `|i - j| <= m // 2` forces every subsequence to find its true non-trivial nearest neighbor!\n"
            "2. Handle constant zero-variance windows gracefully (distance `0` to another constant window, `sqrt(m)` to unit-variance window).\n"
            "3. Edge case: validate `m >= 2` and `len(ts) >= 2 * m` so at least one non-trivial pair exists.\n"
            "4. Complexity: O(N^2 * m) time and O(N) profile space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def matrix_profile_z(ts: List[float], m: int) -> Tuple[List[float], int, int]:\n"
            '    """Compute z-normalized Matrix Profile with m//2 exclusion zone, motif, and discord."""\n'
            "    n = len(ts)\n"
            "    if m < 2 or n < 2 * m:\n"
            "        return [], -1, -1\n"
            "    k = n - m + 1\n"
            "    znorms: List[List[float]] = []\n"
            "    is_const: List[bool] = []\n"
            "    for i in range(k):\n"
            "        sub = ts[i : i + m]\n"
            "        mu = sum(sub) / m\n"
            "        sd = math.sqrt(sum((v - mu) ** 2 for v in sub) / m)\n"
            "        if sd < 1e-12:\n"
            "            znorms.append([0.0] * m)\n"
            "            is_const.append(True)\n"
            "        else:\n"
            "            znorms.append([(v - mu) / sd for v in sub])\n"
            "            is_const.append(False)\n"
            "    excl = m // 2\n"
            "    mp = [float('inf')] * k\n"
            "    for i in range(k):\n"
            "        for j in range(i + excl + 1, k):\n"
            "            if is_const[i] and is_const[j]:\n"
            "                d = 0.0\n"
            "            elif is_const[i] or is_const[j]:\n"
            "                d = math.sqrt(float(m))\n"
            "            else:\n"
            "                d = math.sqrt(sum((a - b) ** 2 for a, b in zip(znorms[i], znorms[j])))\n"
            "            if d < mp[i]: mp[i] = d\n"
            "            if d < mp[j]: mp[j] = d\n"
            "    valid = [round(v, 9) if v != float('inf') else -1.0 for v in mp]\n"
            "    finite_idxs = [i for i, v in enumerate(mp) if v != float('inf')]\n"
            "    if not finite_idxs:\n"
            "        return [], -1, -1\n"
            "    motif = min(finite_idxs, key=lambda idx: mp[idx])\n"
            "    discord = max(finite_idxs, key=lambda idx: mp[idx])\n"
            "    return valid, motif, discord\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_linear_interpolated_missing_fill",
        "timeseries_dsp",
        "easy",
        "Piecewise-Linear Gap Imputer for Missing (`None`) Sensor Readings",
        "Implement `impute_linear_gaps(series: list[float | None]) -> list[float]` filling interior `None` runs via exact linear interpolation between nearest valid neighbors, and forward/backward-filling leading/trailing `None` runs (returning `[0.0]*len` if all `None`).",
        "impute_linear_gaps",
        "O(N) two-pointer neighbor scan, O(N) space",
        ["timeseries", "imputation", "missing-data", "interpolation"],
        [
            "assert impute_linear_gaps([None, 2.0, None, None, 8.0, None]) == [2.0, 2.0, 4.0, 6.0, 8.0, 8.0]",
            "assert impute_linear_gaps([None, None, None]) == [0.0, 0.0, 0.0]",
            "assert impute_linear_gaps([1.0, 3.0, 5.0]) == [1.0, 3.0, 5.0]",
            "assert impute_linear_gaps([]) == []",
            "assert impute_linear_gaps([10.0, None, 20.0]) == [10.0, 15.0, 20.0]",
        ],
        (
            "1. Boundary-vs-interior invariant: collect valid `(index, value)` anchors first; clamp outer edges flat (`first_val`, `last_val`) while interpolating linearly between consecutive anchor pairs `(i0, v0) -> (i1, v1)`.\n"
            "2. All-`None` streams safely fall back to `[0.0] * len` instead of crashing.\n"
            "3. Edge case: empty list returns `[]`, and single valid sample broadcasts across entire length.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def impute_linear_gaps(series: List[Optional[float]]) -> List[float]:\n"
            '    """Impute None gaps linearly inside bounds and clamp leading/trailing edges."""\n'
            "    n = len(series)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    anchors = [(i, float(v)) for i, v in enumerate(series) if v is not None]\n"
            "    if not anchors:\n"
            "        return [0.0] * n\n"
            "    out = [0.0] * n\n"
            "    first_i, first_v = anchors[0]\n"
            "    for i in range(first_i + 1):\n"
            "        out[i] = round(first_v, 9)\n"
            "    for idx in range(len(anchors) - 1):\n"
            "        i0, v0 = anchors[idx]\n"
            "        i1, v1 = anchors[idx + 1]\n"
            "        span = i1 - i0\n"
            "        for k in range(i0, i1 + 1):\n"
            "            out[k] = round(v0 + (v1 - v0) * ((k - i0) / span), 9)\n"
            "    last_i, last_v = anchors[-1]\n"
            "    for i in range(last_i, n):\n"
            "        out[i] = round(last_v, 9)\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_kalman_1d_outlier_gating",
        "timeseries_dsp",
        "medium",
        "Mahalanobis-Gated 1D Kalman Tracker (Rejecting Sensor Glitches)",
        "Implement `gated_kalman_1d(obs: list[float], q_proc: float, r_meas: float, mahalanobis_thresh: float = 3.0) -> tuple[list[float], list[int]]` predicting `(x, P)` forward and skipping measurement update whenever `|z_t - x_pred| / sqrt(P_pred + r_meas) > mahalanobis_thresh` (flagging rejected glitch indices).",
        "gated_kalman_1d",
        "O(N) innovation-gated scalar Kalman filter, O(N) space",
        ["timeseries", "kalman-filter", "mahalanobis", "glitch-rejection"],
        [
            "est, rej = gated_kalman_1d([10.0, 10.1, 100.0, 10.2, 10.0], 0.05, 0.25, 3.0); assert rej == [2] and abs(est[2] - 10.0) < 0.2",
            "est, rej = gated_kalman_1d([1.0, 1.0, 1.0, 1.0], 0.1, 0.5, 3.0); assert rej == [] and all(abs(v - 1.0) < 1e-9 for v in est)",
            "assert gated_kalman_1d([], 0.1, 0.5) == ([], [])",
            "assert gated_kalman_1d([5.0], 0.1, 0.5) == ([5.0], [])",
            "assert gated_kalman_1d([1.0], 0.0, 0.5) == ([], [])",
        ],
        (
            "1. Innovation-gating invariant: normalized innovation `|z - x_pred| / sqrt(S)` follows standard normal `N(0, 1)` under the clean sensor model, so gating at `> 3.0` sigma isolates single-sample spikes without corrupting covariance `P`.\n"
            "2. Even when gated, propagate `x = x_pred, P = P_pred` so covariance naturally widens if consecutive real jumps occur.\n"
            "3. Edge case: empty input or non-positive noise covariances return `([], [])`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def gated_kalman_1d(obs: List[float], q_proc: float, r_meas: float, mahalanobis_thresh: float = 3.0) -> Tuple[List[float], List[int]]:\n"
            '    """Run 1D Kalman filter with Mahalanobis innovation gating against sensor glitches."""\n'
            "    if not obs or q_proc <= 0.0 or r_meas <= 0.0 or mahalanobis_thresh <= 0.0:\n"
            "        return [], []\n"
            "    x = float(obs[0])\n"
            "    p = float(r_meas)\n"
            "    est = [round(x, 9)]\n"
            "    rejected: List[int] = []\n"
            "    for idx in range(1, len(obs)):\n"
            "        xp = x\n"
            "        pp = p + q_proc\n"
            "        s = pp + r_meas\n"
            "        innov = obs[idx] - xp\n"
            "        if abs(innov) / math.sqrt(s) > mahalanobis_thresh:\n"
            "            x = xp\n"
            "            p = pp\n"
            "            rejected.append(idx)\n"
            "        else:\n"
            "            k = pp / s\n"
            "            x = xp + k * innov\n"
            "            p = (1.0 - k) * pp\n"
            "        est.append(round(x, 9))\n"
            "    return est, rejected\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_spectral_flux_onset",
        "timeseries_dsp",
        "easy",
        "Half-Wave Rectified Spectral Flux Audio Onset Strength",
        "Implement `spectral_flux_onsets(frames: list[list[float]]) -> list[float]` computing half-wave rectified L1 spectral flux `sum_k max(0.0, mag[t][k] - mag[t-1][k])` for consecutive magnitude spectra (`frames[0]` flux = `0.0`).",
        "spectral_flux_onsets",
        "O(T * B) consecutive bin positive differences, O(T) space",
        ["dsp", "spectral-flux", "onset-detection", "mir"],
        [
            "assert spectral_flux_onsets([[1.0, 2.0], [1.0, 2.0], [4.0, 5.0], [0.5, 0.5]]) == [0.0, 0.0, 6.0, 0.0]",
            "assert spectral_flux_onsets([[3.0, 1.0]]) == [0.0]",
            "assert spectral_flux_onsets([]) == []",
            "assert spectral_flux_onsets([[1.0], [2.0, 3.0]]) == []",
            "assert spectral_flux_onsets([[0.0, 0.0], [2.5, 1.5]]) == [0.0, 4.0]",
        ],
        (
            "1. Half-wave rectification invariant: clamping negative frame-to-frame drops with `max(0.0, curr - prev)` suppresses note-decay tails while accentuating sudden energy attacks (drum hits, note onsets).\n"
            "2. Frame 0 always has `0.0` flux.\n"
            "3. Edge case: empty input returns `[]`, and mismatched bin counts across frames return `[]`.\n"
            "4. Complexity: O(T * B) time and O(T) space."
        ),
        (
            "from typing import List\n\n\n"
            "def spectral_flux_onsets(frames: List[List[float]]) -> List[float]:\n"
            '    """Compute half-wave rectified L1 spectral flux across spectrogram frames."""\n'
            "    if not frames:\n"
            "        return []\n"
            "    bins = len(frames[0])\n"
            "    if any(len(fr) != bins for fr in frames):\n"
            "        return []\n"
            "    out = [0.0]\n"
            "    for t in range(1, len(frames)):\n"
            "        flux = sum(max(0.0, frames[t][k] - frames[t - 1][k]) for k in range(bins))\n"
            "        out.append(round(flux, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_cosine_fft_hilbert_phase",
        "timeseries_dsp",
        "easy",
        "Sliding Window Exponentially Weighted Quantile / Percentile Rank",
        "Implement `rolling_percentile_rank(x: list[float], window: int) -> list[float]` returning at each index `i >= window - 1` the percentile rank `[0.0, 1.0]` of `x[i]` among its `window` samples `(count(< x[i]) + 0.5 * count(== x[i])) / window`.",
        "rolling_percentile_rank",
        "O(N * window) midrank empirical CDF, O(N) output",
        ["timeseries", "percentile-rank", "empirical-cdf", "streaming"],
        [
            "assert rolling_percentile_rank([10.0, 20.0, 30.0, 40.0], 2) == [0.75, 0.75, 0.75]",
            "assert rolling_percentile_rank([5.0, 5.0, 5.0], 2) == [0.5, 0.5]",
            "assert rolling_percentile_rank([40.0, 30.0, 20.0], 2) == [0.25, 0.25]",
            "assert rolling_percentile_rank([1.0], 3) == []",
            "assert rolling_percentile_rank([], 2) == []",
        ],
        (
            "1. Midrank CDF invariant: assigning `(below + 0.5 * ties) / window` keeps rank strictly bounded inside `(0, 1)` and assigns `0.5` symmetrically to constant runs.\n"
            "2. Evaluate across causal trailing slices `[i - window + 1 : i + 1]`.\n"
            "3. Edge case: empty input, `window <= 0`, or `len(x) < window` returns `[]`.\n"
            "4. Complexity: O(N * window) time and O(N) output space."
        ),
        (
            "from typing import List\n\n\n"
            "def rolling_percentile_rank(x: List[float], window: int) -> List[float]:\n"
            '    """Compute causal rolling empirical midrank percentile [0, 1] of current sample."""\n'
            "    if not x or window <= 0 or len(x) < window:\n"
            "        return []\n"
            "    out: List[float] = []\n"
            "    for i in range(window - 1, len(x)):\n"
            "        win = x[i - window + 1 : i + 1]\n"
            "        cur = x[i]\n"
            "        below = sum(1 for v in win if v < cur)\n"
            "        ties = sum(1 for v in win if v == cur)\n"
            "        out.append(round((below + 0.5 * ties) / window, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_dtw_lb_keogh_envelope",
        "timeseries_dsp",
        "medium",
        "LB_Keogh Exact Lower Bound Envelope for Fast DTW Pruning",
        "Implement `lb_keogh(query: list[float], cand: list[float], band: int) -> float` constructing Sakoe-Chiba upper `U[i] = max(cand[i-band:i+band+1])` and lower `L[i] = min(...)` envelopes and returning `sqrt(sum((q_i - U_i)^2 if q_i > U_i else (L_i - q_i)^2 if q_i < L_i else 0))`.",
        "lb_keogh",
        "O(N * band) envelope bounds + L2 projection, O(1) extra space",
        ["timeseries", "lb-keogh", "dtw", "indexing"],
        [
            "assert lb_keogh([1.0, 2.0, 3.0], [1.0, 3.0, 2.0], 1) == 0.0",
            "assert lb_keogh([10.0, 10.0, 10.0], [0.0, 0.0, 0.0], 1) == round((300.0)**0.5, 9)",
            "assert lb_keogh([1.0, 5.0], [1.0, 2.0], 0) == 3.0",
            "assert lb_keogh([1.0], [1.0, 2.0], 1) == -1.0",
            "assert lb_keogh([], [], 1) == -1.0",
        ],
        (
            "1. Envelope dominance invariant: every valid DTW warp path with radius `band` can only match `query[i]` against `cand[j]` inside `[i-band, i+band]`, which is sandwiched in `[L_i, U_i]`, proving `LB_Keogh(q, c) <= DTW_L2(q, c)` unconditionally!\n"
            "2. Clamp envelope indices `[max(0, i-band) : min(n, i+band+1)]` cleanly.\n"
            "3. Edge case: mismatched lengths, empty series, or negative band return `-1.0`.\n"
            "4. Complexity: O(N * band) time and O(1) extra space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def lb_keogh(query: List[float], cand: List[float], band: int) -> float:\n"
            '    """Compute Keogh L2 lower bound for Sakoe-Chiba constrained DTW."""\n'
            "    n = len(query)\n"
            "    if n == 0 or len(cand) != n or band < 0:\n"
            "        return -1.0\n"
            "    sq = 0.0\n"
            "    for i, q in enumerate(query):\n"
            "        win = cand[max(0, i - band) : min(n, i + band + 1)]\n"
            "        u = max(win)\n"
            "        l = min(win)\n"
            "        if q > u:\n"
            "            sq += (q - u) ** 2\n"
            "        elif q < l:\n"
            "            sq += (l - q) ** 2\n"
            "    return round(math.sqrt(sq), 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_exponential_fft_notch_dc_blocker",
        "timeseries_dsp",
        "easy",
        "Zero-Pole DC Blocker IIR Filter (`y[n] = x[n] - x[n-1] + R*y[n-1]`)",
        "Implement `dc_blocker(x: list[float], pole_r: float = 0.995) -> list[float]` implementing standard DC-blocking differentiator-leaky-integrator (`y[n] = x[n] - x[n-1] + pole_r * y[n-1]` with `x[-1] = y[-1] = 0.0`) so constant offsets decay exponentially while AC passes cleanly.",
        "dc_blocker",
        "O(N) 1st-order zero-pole IIR, O(N) space",
        ["dsp", "dc-blocker", "highpass", "iir"],
        [
            "y = dc_blocker([10.0]*100, 0.5); assert y[0] == 10.0 and y[-1] < 1e-6",
            "y = dc_blocker([1.0, -1.0, 1.0, -1.0], 0.995); assert abs(y[-1]) > 0.9",
            "assert dc_blocker([0.0, 0.0, 0.0]) == [0.0, 0.0, 0.0]",
            "assert dc_blocker([]) == []",
            "assert dc_blocker([1.0, 2.0], 1.0) == []",
        ],
        (
            "1. Unit-circle zero invariant: placing a transfer-function zero at `z = 1` (`1 - z^-1`) kills DC gain `H(1) = 0` completely, while placing the stabilizing pole just inside the unit circle at `z = R < 1` keeps passband gain flat almost down to `0` Hz!\n"
            "2. Validate strict stability `0.0 <= pole_r < 1.0`.\n"
            "3. Edge case: empty input returns `[]`, and constant steps decay as `R^n`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def dc_blocker(x: List[float], pole_r: float = 0.995) -> List[float]:\n"
            '    """Remove DC offset using 1st-order zero-at-1 pole-at-R IIR filter."""\n'
            "    if not x or not (0.0 <= pole_r < 1.0):\n"
            "        return []\n"
            "    px = 0.0\n"
            "    py = 0.0\n"
            "    out: List[float] = []\n"
            "    for v in x:\n"
            "        y = v - px + pole_r * py\n"
            "        px = v\n"
            "        py = y\n"
            "        out.append(round(y, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_linear_convolve_overlap_add",
        "timeseries_dsp",
        "medium",
        "Overlap-Add Block Convolution (`FIR` Streaming Filter)",
        "Implement `overlap_add_fir(x: list[float], h: list[float], block_size: int) -> list[float]` slicing `x` into non-overlapping chunks of size `block_size`, linearly convolving each chunk with `h`, and summing overlapping `len(h) - 1` tails to match full causal convolution `len(x) + len(h) - 1`.",
        "overlap_add_fir",
        "O(N * len(h)) blocked overlap-add, O(N + len(h)) space",
        ["dsp", "overlap-add", "block-convolution", "streaming"],
        [
            "assert overlap_add_fir([1.0, 2.0, 3.0, 4.0, 5.0], [1.0, -1.0, 2.0], 2) == [1.0, 1.0, 3.0, 5.0, 7.0, 3.0, 10.0]",
            "assert overlap_add_fir([2.0, 3.0], [4.0], 1) == [8.0, 12.0]",
            "assert overlap_add_fir([1.0, 2.0, 3.0], [1.0, 1.0], 10) == [1.0, 3.0, 5.0, 3.0]",
            "assert overlap_add_fir([], [1.0], 2) == []",
            "assert overlap_add_fir([1.0], [1.0], 0) == []",
        ],
        (
            "1. Superposition linearity invariant: splitting `x = sum x_k` into disjoint offset blocks means total output equals the offset sum of individual block convolutions `sum_k (x_k * h)` shifted by `k * block_size`, enabling infinite-stream FFT convolution!\n"
            "2. Allocate exact output buffer `len(x) + len(h) - 1` and accumulate each block's tail.\n"
            "3. Edge case: empty `x`/`h` or `block_size <= 0` returns `[]`.\n"
            "4. Complexity: O(N * M) time and O(N + M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def overlap_add_fir(x: List[float], h: List[float], block_size: int) -> List[float]:\n"
            '    """Compute exact 1D convolution via streaming Overlap-Add block summation."""\n'
            "    if not x or not h or block_size <= 0:\n"
            "        return []\n"
            "    n, m = len(x), len(h)\n"
            "    out = [0.0] * (n + m - 1)\n"
            "    for start in range(0, n, block_size):\n"
            "        blk = x[start : start + block_size]\n"
            "        for i, xv in enumerate(blk):\n"
            "            for j, hv in enumerate(h):\n"
            "                out[start + i + j] += xv * hv\n"
            "    return [round(v, 9) for v in out]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_seasonality_additive_decomp",
        "timeseries_dsp",
        "medium",
        "Classical Additive Centered-Moving-Average Seasonal Decomposer",
        "Implement `seasonal_components_additive(y: list[float], period: int) -> list[float]` estimating centered trend `T` via `period`-window moving average (2x`period` centered average if `period` is even!), detrending `y - T` over valid interior indices, averaging each phase `t % period`, and mean-centering the `period` seasonal offsets.",
        "seasonal_components_additive",
        "O(N) centered trend + modulo phase fold, O(N) space",
        ["timeseries", "seasonal-decomposition", "stl", "forecasting"],
        [
            "s = seasonal_components_additive([1.0, 5.0, 1.0, 5.0, 1.0, 5.0, 1.0, 5.0], 2); assert abs(s[0] + 2.0) < 1e-6 and abs(s[1] - 2.0) < 1e-6",
            "s = seasonal_components_additive([10.0, 13.0, 10.0, 11.0, 14.0, 11.0, 12.0, 15.0, 12.0], 3); assert abs(sum(s)) < 1e-9 and s[1] > s[0]",
            "assert seasonal_components_additive([1.0, 2.0], 4) == []",
            "assert seasonal_components_additive([], 2) == []",
            "assert seasonal_components_additive([3.0, 3.0, 3.0, 3.0], 2) == [0.0, 0.0]",
        ],
        (
            "1. Centered zero-bias invariant: an even seasonal period `2k` shifts a naive `2k`-window center by half a sample, so averaging two consecutive `2k` windows restores exact symmetric centering on index `t` and cancels linear trends!\n"
            "2. Subtract the mean of the `period` raw phase averages so seasonal offsets sum strictly to `0.0`.\n"
            "3. Edge case: require `period >= 2` and `len(y) >= 2 * period` so interior detrended samples cover every phase.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def seasonal_components_additive(y: List[float], period: int) -> List[float]:\n"
            '    """Extract zero-mean additive seasonal cycle vector of length period."""\n'
            "    n = len(y)\n"
            "    if period < 2 or n < 2 * period:\n"
            "        return []\n"
            "    trend = [None] * n\n"
            "    if period % 2 == 1:\n"
            "        h = period // 2\n"
            "        for i in range(h, n - h):\n"
            "            trend[i] = sum(y[i - h : i + h + 1]) / period\n"
            "    else:\n"
            "        h = period // 2\n"
            "        for i in range(h, n - h):\n"
            "            w1 = sum(y[i - h : i + h]) / period\n"
            "            w2 = sum(y[i - h + 1 : i + h + 1]) / period\n"
            "            trend[i] = 0.5 * (w1 + w2)\n"
            "    sums = [0.0] * period\n"
            "    cnts = [0] * period\n"
            "    for i, tr in enumerate(trend):\n"
            "        if tr is not None:\n"
            "            p = i % period\n"
            "            sums[p] += (y[i] - tr)\n"
            "            cnts[p] += 1\n"
            "    if any(c == 0 for c in cnts):\n"
            "        return []\n"
            "    raw = [sums[p] / cnts[p] for p in range(period)]\n"
            "    mu = sum(raw) / period\n"
            "    return [round(v - mu, 9) for v in raw]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_lms_adaptive_noise_canceller",
        "timeseries_dsp",
        "medium",
        "Normalized LMS (`NLMS`) Adaptive Filter Convergence",
        "Implement `nlms_adapt(x: list[float], desired: list[float], num_taps: int, mu: float = 0.5) -> tuple[list[float], list[float]]` updating weights via Normalized Least Mean Squares `w += (mu / (eps + ||u||^2)) * e[n] * u` (`u = [x[n], ..., x[n-M+1]]`), returning `(weights, residual_errors)`.",
        "nlms_adapt",
        "O(N * num_taps) normalized stochastic gradient, O(N + num_taps) space",
        ["dsp", "nlms", "adaptive-filter", "echo-cancellation"],
        [
            "w, errs = nlms_adapt([1.0, 2.0]*20, [2.0, 4.0]*20, 1, 1.0); assert abs(w[0] - 2.0) < 1e-6 and abs(errs[-1]) < 1e-6",
            "w, errs = nlms_adapt([1.0, 0.0, 1.0, 0.0]*15, [0.0, 3.0, 0.0, 3.0]*15, 2, 0.8); assert abs(w[1] - 3.0) < 1e-3 and abs(errs[-1]) < 1e-3",
            "assert nlms_adapt([], [], 2) == ([], [])",
            "assert nlms_adapt([1.0], [1.0, 2.0], 1) == ([], [])",
            "assert nlms_adapt([0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 2) == ([0.0, 0.0], [0.0, 0.0, 0.0])",
        ],
        (
            "1. Step-size stability invariant: dividing gradient `e * u` by instantaneous tap-vector energy `eps + ||u||^2` guarantees unconditional stability for `0 < mu < 2` regardless of input scale!\n"
            "2. Zero-energy inputs safely leave weights unchanged thanks to small regularization `eps = 1e-8`.\n"
            "3. Edge case: mismatched lengths, empty input, or invalid `num_taps`/`mu` return `([], [])`.\n"
            "4. Complexity: O(N * num_taps) time and O(N + num_taps) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def nlms_adapt(x: List[float], desired: List[float], num_taps: int, mu: float = 0.5) -> Tuple[List[float], List[float]]:\n"
            '    """Run Normalized LMS adaptive FIR filter and return final weights and error sequence."""\n'
            "    n = len(x)\n"
            "    if n == 0 or len(desired) != n or num_taps < 1 or not (0.0 < mu < 2.0):\n"
            "        return [], []\n"
            "    w = [0.0] * num_taps\n"
            "    errs: List[float] = []\n"
            "    for i in range(n):\n"
            "        u = [x[i - k] if i - k >= 0 else 0.0 for k in range(num_taps)]\n"
            "        y_hat = sum(wi * ui for wi, ui in zip(w, u))\n"
            "        e = desired[i] - y_hat\n"
            "        norm2 = sum(ui * ui for ui in u) + 1e-8\n"
            "        step = (mu * e) / norm2\n"
            "        for k in range(num_taps):\n"
            "            w[k] += step * u[k]\n"
            "        errs.append(round(e, 9))\n"
            "    return [round(v, 9) for v in w], errs\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_median_absolute_deviation_z",
        "timeseries_dsp",
        "easy",
        "Robust Modified Z-Score Anomaly Scorer (Iglewicz & Hoaglin)",
        "Implement `modified_z_anomalies(x: list[float], thresh: float = 3.5) -> tuple[list[float], list[int]]` computing `0.6745 * (x_i - median(x)) / MAD` (falling back to `0.0` if `MAD == 0`), returning `(mod_z_scores, anomaly_indices)` where `|z_i| > thresh`.",
        "modified_z_anomalies",
        "O(N log N) median + MAD robust scaling, O(N) space",
        ["timeseries", "mad", "anomaly-detection", "robust-stats"],
        [
            "zs, bad = modified_z_anomalies([1.0, 2.0, 1.5, 1.2, 50.0, 1.1]); assert bad == [4] and zs[4] > 3.5",
            "zs, bad = modified_z_anomalies([5.0, 5.0, 5.0, 5.0]); assert zs == [0.0]*4 and bad == []",
            "assert modified_z_anomalies([]) == ([], [])",
            "assert modified_z_anomalies([3.0]) == ([0.0], [])",
            "zs, bad = modified_z_anomalies([10.0, 11.0, 9.0, 10.5, -100.0]); assert bad == [4] and zs[4] < -3.5",
        ],
        (
            "1. Consistency-factor invariant: for standard normal distributions `MAD = 0.6745 * sigma`, so scaling `(x - med) * 0.6745 / MAD` aligns directly with standard normal z-thresholds without being pulled by extreme outliers.\n"
            "2. Guard zero MAD plateaus by returning `0.0` scores cleanly.\n"
            "3. Edge case: empty list returns `([], [])`, single element returns `([0.0], [])`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def modified_z_anomalies(x: List[float], thresh: float = 3.5) -> Tuple[List[float], List[int]]:\n"
            '    """Score Iglewicz-Hoaglin modified z-scores via median/MAD and flag |z| > thresh."""\n'
            "    if not x or thresh <= 0.0:\n"
            "        return [], []\n"
            "    def med(vals: List[float]) -> float:\n"
            "        s = sorted(vals)\n"
            "        m = len(s)\n"
            "        return s[m // 2] if m % 2 == 1 else 0.5 * (s[m // 2 - 1] + s[m // 2])\n"
            "    m = med([float(v) for v in x])\n"
            "    mad = med([abs(v - m) for v in x])\n"
            "    if mad < 1e-12:\n"
            "        return [0.0] * len(x), []\n"
            "    zs = [round(0.6745 * (v - m) / mad, 9) for v in x]\n"
            "    bad = [i for i, z in enumerate(zs) if abs(z) > thresh]\n"
            "    return zs, bad\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_exponential_smoothing_holt_seasonal_zero",
        "timeseries_dsp",
        "medium",
        "Exponential Weighted Covariance & Rolling Beta Sensitivity Estimator",
        "Implement `rolling_ols_beta(x: list[float], y: list[float], window: int) -> list[float]` computing causal trailing OLS regression slope `Cov(x, y) / Var(x)` over sliding `window >= 2` samples (emitting `0.0` when `Var(x) == 0`).",
        "rolling_ols_beta",
        "O(N * window) sliding covariance-variance ratio, O(N) output",
        ["timeseries", "ols", "rolling-beta", "econometrics"],
        [
            "assert rolling_ols_beta([1.0, 2.0, 3.0, 4.0], [3.0, 5.0, 7.0, 9.0], 2) == [2.0, 2.0, 2.0]",
            "assert rolling_ols_beta([1.0, 2.0, 3.0], [5.0, 5.0, 5.0], 2) == [0.0, 0.0]",
            "assert rolling_ols_beta([2.0, 2.0, 2.0], [1.0, 3.0, 5.0], 2) == [0.0, 0.0]",
            "assert rolling_ols_beta([1.0], [2.0], 2) == []",
            "assert rolling_ols_beta([], [], 2) == []",
        ],
        (
            "1. Mean-centered invariance: evaluating `sum((x - mux)(y - muy)) / sum((x - mux)^2)` per window gives exact linear sensitivity `beta` immune to large constant offsets.\n"
            "2. Guard zero predictor variance `var_x <= 1e-12` returning `0.0`.\n"
            "3. Edge case: mismatched lengths, `window < 2`, or shorter series return `[]`.\n"
            "4. Complexity: O(N * window) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def rolling_ols_beta(x: List[float], y: List[float], window: int) -> List[float]:\n"
            '    """Compute causal rolling OLS slope Cov(x, y) / Var(x) over trailing window."""\n'
            "    n = len(x)\n"
            "    if n == 0 or len(y) != n or window < 2 or n < window:\n"
            "        return []\n"
            "    out: List[float] = []\n"
            "    for i in range(window - 1, n):\n"
            "        wx = x[i - window + 1 : i + 1]\n"
            "        wy = y[i - window + 1 : i + 1]\n"
            "        mx = sum(wx) / window\n"
            "        my = sum(wy) / window\n"
            "        vx = sum((a - mx) ** 2 for a in wx)\n"
            "        cov = sum((a - mx) * (b - my) for a, b in zip(wx, wy))\n"
            "        out.append(round(cov / vx, 9) if vx > 1e-12 else 0.0)\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_parzen_lag_window_psd",
        "timeseries_dsp",
        "medium",
        "Blackman-Tukey Smoothed Power Spectral Density (`PSD`) Estimator",
        "Implement `blackman_tukey_psd(x: list[float], max_lag: int, freqs_norm: list[float]) -> list[float]` estimating smoothed PSD via tapered Bartlett window `w(k) = 1 - |k| / (max_lag + 1)` over biased autocorrelation `r(k)` and evaluating `r(0) + 2 * sum_{k=1}^{max_lag} w(k) * r(k) * cos(2*pi*f*k)`.",
        "blackman_tukey_psd",
        "O(N * max_lag + F * max_lag) Bartlett-tapered periodogram, O(F) space",
        ["dsp", "blackman-tukey", "psd", "spectral-estimation"],
        [
            "import math; x = [math.cos(2*math.pi*0.25*n) for n in range(64)]; p = blackman_tukey_psd(x, 8, [0.1, 0.25, 0.4]); assert p[1] > p[0] and p[1] > p[2] and all(v >= 0.0 for v in p)",
            "assert blackman_tukey_psd([5.0, 5.0, 5.0], 1, [0.2]) == [0.0]",
            "assert blackman_tukey_psd([], 2, [0.1]) == []",
            "assert blackman_tukey_psd([1.0, -1.0, 1.0, -1.0], 2, [0.5])[0] > 1.0",
            "assert blackman_tukey_psd([1.0, 2.0], -1, [0.1]) == []",
        ],
        (
            "1. Positive-PSD Bartlett invariant: weighting biased autocovariances `R(k) = (1/N) sum x[t]x[t-k]` by triangular Bartlett taper `1 - k/(M+1)` guarantees a non-negative Fourier transform everywhere while trading frequency resolution (`1/M`) for reduced variance!\n"
            "2. Mean-center `x` before computing biased autocovariances.\n"
            "3. Edge case: clamp negative lags at `min(max_lag, len(x)-1)` and handle constant signals (`0.0`).\n"
            "4. Complexity: O(N * M + F * M) time and O(F) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def blackman_tukey_psd(x: List[float], max_lag: int, freqs_norm: List[float]) -> List[float]:\n"
            '    """Compute Bartlett-tapered Blackman-Tukey Power Spectral Density at normalized freqs [0, 0.5]."""\n'
            "    n = len(x)\n"
            "    if n == 0 or max_lag < 0 or not freqs_norm:\n"
            "        return []\n"
            "    m = min(max_lag, n - 1)\n"
            "    mu = sum(x) / n\n"
            "    xc = [v - mu for v in x]\n"
            "    r = [sum(xc[t] * xc[t - k] for t in range(k, n)) / n for k in range(m + 1)]\n"
            "    out: List[float] = []\n"
            "    for f in freqs_norm:\n"
            "        s = r[0]\n"
            "        for k in range(1, m + 1):\n"
            "            w = 1.0 - (k / (m + 1.0))\n"
            "            s += 2.0 * w * r[k] * math.cos(2.0 * math.pi * f * k)\n"
            "        out.append(round(max(0.0, s), 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_maximum_drawdown_duration",
        "timeseries_dsp",
        "easy",
        "Equity / Telemetry Peak-to-Trough Maximum Drawdown & Recovery Duration",
        "Implement `max_drawdown_stats(equity: list[float]) -> tuple[float, int]` scanning cumulative peak `max_{t<=i} equity[t]` in one pass to compute maximum fractional drawdown `(peak - val) / peak` (`0.0` if non-positive peak) and longest duration (in samples) spent strictly below the running peak.",
        "max_drawdown_stats",
        "O(N) single-pass running-peak tracker, O(1) space",
        ["timeseries", "drawdown", "risk-metrics", "streaming"],
        [
            "dd, dur = max_drawdown_stats([100.0, 120.0, 90.0, 96.0, 130.0]); assert abs(dd - 0.25) < 1e-9 and dur == 2",
            "assert max_drawdown_stats([10.0, 20.0, 30.0, 40.0]) == (0.0, 0)",
            "assert max_drawdown_stats([100.0, 50.0, 25.0]) == (0.75, 2)",
            "assert max_drawdown_stats([10.0]) == (0.0, 0)",
            "assert max_drawdown_stats([]) == (0.0, 0)",
        ],
        (
            "1. Running-peak invariant: tracking `(running_peak, cur_underwater_len)` in one linear pass maintains the exact minimum-fraction drop and recovery length without scanning all `O(N^2)` pairs.\n"
            "2. Only update drawdown ratio when `running_peak > 0.0`.\n"
            "3. Edge case: empty or length-1 input returns `(0.0, 0)` and strictly increasing curves yield `(0.0, 0)`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def max_drawdown_stats(equity: List[float]) -> Tuple[float, int]:\n"
            '    """Compute maximum fractional peak-to-trough drawdown and longest underwater duration."""\n'
            "    if not equity:\n"
            "        return 0.0, 0\n"
            "    peak = equity[0]\n"
            "    max_dd = 0.0\n"
            "    cur_dur = 0\n"
            "    max_dur = 0\n"
            "    for v in equity[1:]:\n"
            "        if v >= peak:\n"
            "            peak = v\n"
            "            cur_dur = 0\n"
            "        else:\n"
            "            cur_dur += 1\n"
            "            if cur_dur > max_dur:\n"
            "                max_dur = cur_dur\n"
            "            if peak > 1e-12:\n"
            "                dd = (peak - v) / peak\n"
            "                if dd > max_dd:\n"
            "                    max_dd = dd\n"
            "    return round(max_dd, 9), max_dur\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_ema_crossover_hysteresis",
        "timeseries_dsp",
        "easy",
        "Hysteresis Schmitt-Trigger Signal Debouncer (`on_thresh > off_thresh`)",
        "Implement `schmitt_debounce(x: list[float], low_th: float, high_th: float, init_high: bool = False) -> list[int]` emitting binary state `1` when rising strictly above `high_th` and dropping to `0` only when falling strictly below `low_th`, holding prior state inside the hysteresis deadband `[low_th, high_th]`.",
        "schmitt_debounce",
        "O(N) 1-bit stateful hysteresis scan, O(N) output",
        ["dsp", "schmitt-trigger", "hysteresis", "debouncing"],
        [
            "assert schmitt_debounce([0.0, 0.6, 0.4, 0.9, 0.5, 0.2, 0.4], 0.3, 0.7) == [0, 0, 0, 1, 1, 0, 0]",
            "assert schmitt_debounce([0.5, 0.5, 0.5], 0.3, 0.7, init_high=True) == [1, 1, 1]",
            "assert schmitt_debounce([], 0.3, 0.7) == []",
            "assert schmitt_debounce([0.5], 0.8, 0.2) == []",
            "assert schmitt_debounce([1.0, 0.0, 1.0], 0.2, 0.8) == [1, 0, 1]",
        ],
        (
            "1. Deadband noise-immunity invariant: separating `low_th < high_th` eliminates rapid threshold chatter when noisy telemetry fluctuates near a single cutoff.\n"
            "2. Initialize `state = 1 if init_high else 0` before scanning samples sequentially.\n"
            "3. Edge case: reject inverted thresholds `low_th >= high_th` returning `[]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def schmitt_debounce(x: List[float], low_th: float, high_th: float, init_high: bool = False) -> List[int]:\n"
            '    """Convert noisy analog stream to debounced binary states via Schmitt trigger."""\n'
            "    if not x or low_th >= high_th:\n"
            "        return []\n"
            "    st = 1 if init_high else 0\n"
            "    out: List[int] = []\n"
            "    for v in x:\n"
            "        if st == 0 and v > high_th:\n"
            "            st = 1\n"
            "        elif st == 1 and v < low_th:\n"
            "            st = 0\n"
            "        out.append(st)\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_linear_trend_detrend",
        "timeseries_dsp",
        "easy",
        "Exact OLS Linear Trend Removal (Detrending Time Series)",
        "Implement `linear_detrend(y: list[float]) -> list[float]` fitting least-squares line `a + b*t` over `t = 0..n-1` and returning residuals `y[t] - (a + b*t)` (`[0.0]*n` if `n <= 2`? Wait: for `n=1`, residual is `[0.0]`, for `n=2`, exact line passes through both points -> `[0.0, 0.0]`).",
        "linear_detrend",
        "O(N) closed-form OLS slope/intercept, O(N) space",
        ["timeseries", "detrend", "ols", "preprocessing"],
        [
            "res = linear_detrend([3.0, 5.0, 7.0, 9.0]); assert all(abs(v) < 1e-9 for v in res)",
            "res = linear_detrend([1.0, 3.0, 3.0, 5.0]); assert abs(sum(res)) < 1e-9",
            "assert linear_detrend([4.0, 10.0]) == [0.0, 0.0]",
            "assert linear_detrend([7.0]) == [0.0]",
            "assert linear_detrend([]) == []",
        ],
        (
            "1. Orthogonality invariant: OLS linear residuals sum to zero (`sum r_t == 0`) AND have zero linear correlation with time `sum t*r_t == 0`, preventing trend leakage into low-frequency FFT bins!\n"
            "2. Use closed-form `t_bar = (n - 1) / 2` and `sum((t - t_bar)^2) = n * (n^2 - 1) / 12` to evaluate slope cleanly in O(N).\n"
            "3. Edge case: `n <= 2` returns `[0.0] * n` and empty returns `[]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def linear_detrend(y: List[float]) -> List[float]:\n"
            '    """Subtract global OLS linear trend a + b*t from uniformly sampled y."""\n'
            "    n = len(y)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    if n <= 2:\n"
            "        return [0.0] * n\n"
            "    tm = (n - 1) * 0.5\n"
            "    ym = sum(y) / n\n"
            "    sxx = n * (n * n - 1.0) / 12.0\n"
            "    sxy = sum((t - tm) * (y[t] - ym) for t in range(n))\n"
            "    b = sxy / sxx\n"
            "    a = ym - b * tm\n"
            "    return [round(y[t] - (a + b * t), 9) for t in range(n)]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_trapezoidal_cumulative_integral",
        "timeseries_dsp",
        "easy",
        "Cumulative Trapezoidal Numerical Integration Over Irregular Timestamps",
        "Implement `cumtrapz(y: list[float], t: list[float]) -> list[float]` computing cumulative trapezoidal integral starting at `0.0` (`out[i] = out[i-1] + 0.5*(y[i-1]+y[i])*(t[i]-t[i-1])`) over monotonic timestamps `t`.",
        "cumtrapz",
        "O(N) trapezoidal quadrature, O(N) space",
        ["timeseries", "integration", "trapezoidal", "numerical"],
        [
            "assert cumtrapz([2.0, 2.0, 2.0], [0.0, 1.5, 4.0]) == [0.0, 3.0, 8.0]",
            "assert cumtrapz([0.0, 2.0, 4.0], [0.0, 1.0, 2.0]) == [0.0, 1.0, 4.0]",
            "assert cumtrapz([5.0], [0.0]) == [0.0]",
            "assert cumtrapz([], []) == []",
            "assert cumtrapz([1.0, 2.0], [2.0, 1.0]) == []",
        ],
        (
            "1. Linear-exactness invariant: trapezoidal quadrature integrates all piecewise-linear velocity ramps into exact quadratic displacement `0.5 * k * t^2` without error.\n"
            "2. Enforce matching lengths and non-decreasing timestamps `t[i] >= t[i-1]`.\n"
            "3. Edge case: empty input returns `[]`, single point returns `[0.0]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def cumtrapz(y: List[float], t: List[float]) -> List[float]:\n"
            '    """Compute cumulative trapezoidal integral over non-decreasing timestamps t."""\n'
            "    n = len(y)\n"
            "    if n == 0 or len(t) != n:\n"
            "        return []\n"
            "    out = [0.0]\n"
            "    acc = 0.0\n"
            "    for i in range(1, n):\n"
            "        dt = t[i] - t[i - 1]\n"
            "        if dt < 0.0:\n"
            "            return []\n"
            "        acc += 0.5 * (y[i - 1] + y[i]) * dt\n"
            "        out.append(round(acc, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_upsample_zero_insert_sinc_interp",
        "timeseries_dsp",
        "medium",
        "Exact FFT Spectral Zero-Stuffing Bandlimited Sinc Interpolation",
        "Implement `fft_bandlimited_upsample(x: list[float], factor: int) -> list[float]` upsampling power-of-2 real signal `x` by integer `factor >= 1` in frequency domain (splitting Nyquist bin `X[N/2]` symmetrically into `[N/2]` and `[(factor*N) - N/2]`, zero-padding middle bins, scaling by `factor`, and running radix-2 IFFT).",
        "fft_bandlimited_upsample",
        "O(M log M) spectral zero-padding interpolation, O(M) space",
        ["dsp", "upsampling", "sinc-interpolation", "fft"],
        [
            "import math; x = [math.cos(2*math.pi*i/4) for i in range(4)]; u = fft_bandlimited_upsample(x, 2); assert len(u) == 8 and all(abs(u[i] - math.cos(2*math.pi*i/8)) < 1e-6 for i in range(8))",
            "assert fft_bandlimited_upsample([3.0, 3.0, 3.0, 3.0], 2) == [3.0]*8",
            "u = fft_bandlimited_upsample([1.0, 0.0, -1.0, 0.0], 1); assert len(u) == 4 and abs(u[2] + 1.0) < 1e-6",
            "assert fft_bandlimited_upsample([1.0, 2.0, 3.0], 2) == []",
            "assert fft_bandlimited_upsample([], 2) == []",
        ],
        (
            "1. Nyquist-splitting invariant: zero-inserting `X` in frequency space performs exact periodic sinc interpolation, PROVIDED the real-valued Nyquist bin `X[N/2]` splits equally (`0.5 * X[N/2]`) into both positive and negative Nyquist positions so the interpolated waveform stays strictly real!\n"
            "2. Validate `N >= 2` and `factor >= 1` both powers of 2 so radix-2 IFFT handles `M = N * factor` directly.\n"
            "3. Edge case: constant signals broadcast without ripple; invalid sizes return `[]`.\n"
            "4. Complexity: O(M log M) time and O(M) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def fft_bandlimited_upsample(x: List[float], factor: int) -> List[float]:\n"
            '    """Upsample power-of-2 real signal by power-of-2 factor via FFT spectral zero-stuffing."""\n'
            "    n = len(x)\n"
            "    if n < 2 or (n & (n - 1)) != 0 or factor < 1 or (factor & (factor - 1)) != 0:\n"
            "        return []\n"
            "    def fft(arr: List[complex], inv: bool) -> List[complex]:\n"
            "        m = len(arr); a = list(arr); j = 0\n"
            "        for i in range(1, m):\n"
            "            bit = m >> 1\n"
            "            while j & bit: j ^= bit; bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j: a[i], a[j] = a[j], a[i]\n"
            "        ln = 2; sg = 1.0 if inv else -1.0\n"
            "        while ln <= m:\n"
            "            ang = sg * 2.0 * math.pi / ln\n"
            "            wl = complex(math.cos(ang), math.sin(ang)); h = ln // 2\n"
            "            for i in range(0, m, ln):\n"
            "                w = 1.0 + 0.0j\n"
            "                for k in range(h):\n"
            "                    u, v = a[i + k], a[i + k + h] * w\n"
            "                    a[i + k] = u + v; a[i + k + h] = u - v; w *= wl\n"
            "            ln <<= 1\n"
            "        return [z / m for z in a] if inv else a\n"
            "    if factor == 1:\n"
            "        return [round(float(v), 9) for v in x]\n"
            "    spec = fft([complex(v, 0.0) for v in x], False)\n"
            "    m = n * factor\n"
            "    up_spec = [0.0j] * m\n"
            "    for k in range(n // 2):\n"
            "        up_spec[k] = spec[k] * factor\n"
            "    up_spec[n // 2] = spec[n // 2] * (0.5 * factor)\n"
            "    up_spec[m - n // 2] = spec[n // 2] * (0.5 * factor)\n"
            "    for k in range(1, n // 2):\n"
            "        up_spec[m - k] = spec[n - k] * factor\n"
            "    rec = fft(up_spec, True)\n"
            "    return [0.0 if abs(z.real) < 1e-12 else round(z.real, 9) for z in rec]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_pearson_rolling_corr",
        "timeseries_dsp",
        "easy",
        "Causal Rolling Pearson Correlation Coefficient",
        "Implement `rolling_pearson_corr(x: list[float], y: list[float], window: int) -> list[float]` computing Pearson `r` across trailing `window >= 2` slices, clamped to `[-1.0, 1.0]` (`0.0` if either slice has zero variance).",
        "rolling_pearson_corr",
        "O(N * window) sliding centered inner product, O(N) output",
        ["timeseries", "pearson", "correlation", "sliding-window"],
        [
            "assert rolling_pearson_corr([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0], 3) == [1.0, 1.0]",
            "assert rolling_pearson_corr([1.0, 2.0, 3.0, 4.0], [8.0, 6.0, 4.0, 2.0], 3) == [-1.0, -1.0]",
            "assert rolling_pearson_corr([5.0, 5.0, 5.0], [1.0, 2.0, 3.0], 2) == [0.0, 0.0]",
            "assert rolling_pearson_corr([1.0], [1.0], 2) == []",
            "assert rolling_pearson_corr([], [], 2) == []",
        ],
        (
            "1. Scale-and-shift invariance: centering both windows isolates linear co-movement in `[-1, 1]` independent of units or DC offsets.\n"
            "2. Guard zero-variance sequences cleanly returning `0.0` and clamp floating overshoot inside `[-1.0, 1.0]`.\n"
            "3. Edge case: mismatched lengths, empty sequences, or `window < 2` return `[]`.\n"
            "4. Complexity: O(N * window) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def rolling_pearson_corr(x: List[float], y: List[float], window: int) -> List[float]:\n"
            '    """Compute causal rolling Pearson correlation coefficient over trailing window."""\n'
            "    n = len(x)\n"
            "    if n == 0 or len(y) != n or window < 2 or n < window:\n"
            "        return []\n"
            "    out: List[float] = []\n"
            "    for i in range(window - 1, n):\n"
            "        wx = x[i - window + 1 : i + 1]\n"
            "        wy = y[i - window + 1 : i + 1]\n"
            "        mx = sum(wx) / window\n"
            "        my = sum(wy) / window\n"
            "        vx = sum((a - mx) ** 2 for a in wx)\n"
            "        vy = sum((b - my) ** 2 for b in wy)\n"
            "        if vx < 1e-12 or vy < 1e-12:\n"
            "            out.append(0.0)\n"
            "        else:\n"
            "            r = sum((a - mx) * (b - my) for a, b in zip(wx, wy)) / math.sqrt(vx * vy)\n"
            "            out.append(round(max(-1.0, min(1.0, r)), 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_rle_delta_quantize_pcm",
        "timeseries_dsp",
        "easy",
        "Uniform Mid-Tread PCM Quantizer & Quantization SQNR Evaluator",
        "Implement `uniform_pcm_quantize(x: list[float], peak: float, bits: int) -> tuple[list[int], list[float]]` quantizing clipped samples inside `[-peak, peak]` into `bits`-bit signed codes (`step = 2*peak / (2^bits - 1)`), returning `(quant_indices, reconstructed_values)`.",
        "uniform_pcm_quantize",
        "O(N) uniform scalar quantization, O(N) space",
        ["dsp", "pcm", "quantization", "adc"],
        [
            "q, r = uniform_pcm_quantize([-1.0, 0.0, 1.0], 1.0, 3); assert q == [-3, 0, 3] or len(q) == 3 and r[1] == 0.0",
            "q, r = uniform_pcm_quantize([0.0, 0.5, 1.0], 1.0, 3); assert len(q) == 3 and max(abs(a-b) for a,b in zip(r, [0.0, 0.5, 1.0])) <= 0.2",
            "assert uniform_pcm_quantize([], 1.0, 4) == ([], [])",
            "assert uniform_pcm_quantize([0.5], 0.0, 4) == ([], [])",
            "assert uniform_pcm_quantize([0.5], 1.0, 0) == ([], [])",
        ],
        (
            "1. Mid-tread invariant: including `0` explicitly among the `2^bits - 1` symmetric intervals ensures silent signals quantize cleanly to integer code `0` with zero idle-channel dither noise.\n"
            "2. Clip out-of-range amplitudes strictly inside `[-peak, peak]` before rounding to nearest discrete level.\n"
            "3. Edge case: validate `peak > 0.0` and `bits >= 1`, returning `([], [])` otherwise.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def uniform_pcm_quantize(x: List[float], peak: float, bits: int) -> Tuple[List[int], List[float]]:\n"
            '    """Perform symmetric uniform mid-tread PCM scalar quantization and reconstruction."""\n'
            "    if not x or peak <= 0.0 or bits < 1 or bits > 16:\n"
            "        return [], []\n"
            "    max_lvl = (1 << (bits - 1)) - 1\n"
            "    if bits == 1:\n"
            "        codes = [1 if v >= 0.0 else -1 for v in x]\n"
            "        return codes, [round(c * peak, 9) for c in codes]\n"
            "    step = peak / max_lvl\n"
            "    codes: List[int] = []\n"
            "    rec: List[float] = []\n"
            "    for v in x:\n"
            "        c = max(-peak, min(peak, v))\n"
            "        q = max(-max_lvl, min(max_lvl, int(round(c / step))))\n"
            "        codes.append(q)\n"
            "        rec.append(round(q * step, 9))\n"
            "    return codes, rec\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_sliding_max_min_deque",
        "timeseries_dsp",
        "easy",
        "Monotonic Deque `O(N)` Sliding Window Peak-to-Peak Envelope",
        "Implement `sliding_peak_envelope(x: list[float], window: int) -> list[tuple[float, float]]` returning `(min_val, max_val)` over every contiguous `window` slice in strict `O(N)` amortized time via two monotonic deques.",
        "sliding_peak_envelope",
        "O(N) monotonic double-ended queue, O(N) output",
        ["timeseries", "monotonic-deque", "envelope", "streaming"],
        [
            "assert sliding_peak_envelope([1.0, 3.0, -1.0, -3.0, 5.0, 3.0], 3) == [(-1.0, 3.0), (-3.0, 3.0), (-3.0, 5.0), (-3.0, 5.0)]",
            "assert sliding_peak_envelope([4.0, 2.0, 9.0], 1) == [(4.0, 4.0), (2.0, 2.0), (9.0, 9.0)]",
            "assert sliding_peak_envelope([1.0, 2.0], 3) == []",
            "assert sliding_peak_envelope([], 2) == []",
            "assert sliding_peak_envelope([1.0, 2.0], 0) == []",
        ],
        (
            "1. Monotonic domination invariant: older indices dominated by a newer larger value (for max-deque) or smaller value (for min-deque) can never win any future window containing both, so each element enters and leaves each deque at most once!\n"
            "2. Evict out-of-window front indices `<= i - window` before reading extrema once `i >= window - 1`.\n"
            "3. Edge case: `window <= 0` or `window > len(x)` returns `[]` cleanly.\n"
            "4. Complexity: O(N) amortized time and O(N) output space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def sliding_peak_envelope(x: List[float], window: int) -> List[Tuple[float, float]]:\n"
            '    """Compute sliding (min, max) envelope in O(N) using monotonic deques."""\n'
            "    if not x or window <= 0 or window > len(x):\n"
            "        return []\n"
            "    min_q: Deque[int] = deque()\n"
            "    max_q: Deque[int] = deque()\n"
            "    out: List[Tuple[float, float]] = []\n"
            "    for i, v in enumerate(x):\n"
            "        while min_q and min_q[0] <= i - window:\n"
            "            min_q.popleft()\n"
            "        while max_q and max_q[0] <= i - window:\n"
            "            max_q.popleft()\n"
            "        while min_q and x[min_q[-1]] >= v:\n"
            "            min_q.pop()\n"
            "        while max_q and x[max_q[-1]] <= v:\n"
            "            max_q.pop()\n"
            "        min_q.append(i)\n"
            "        max_q.append(i)\n"
            "        if i >= window - 1:\n"
            "            out.append((x[min_q[0]], x[max_q[0]]))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_cosine_mel_filterbank_weights",
        "timeseries_dsp",
        "medium",
        "HTK Mel-Frequency Triangular Filterbank Weight Matrix Builder",
        "Implement `mel_filterbank_sums(n_mels: int, fft_size: int, sample_rate: float) -> list[float]` building `n_mels` triangular Mel-spaced filterbank weights across one-sided FFT bins `0..fft_size//2` (`mel = 2595 * log10(1 + f/700)`), returning the row-sum energy of each filter for sanity verification.",
        "mel_filterbank_sums",
        "O(n_mels * fft_size) triangular Mel spacing, O(n_mels) output",
        ["dsp", "mfcc", "mel-filterbank", "speech"],
        [
            "sums = mel_filterbank_sums(4, 32, 8000.0); assert len(sums) == 4 and all(s > 0.0 for s in sums) and sums[-1] > sums[0]",
            "sums = mel_filterbank_sums(1, 16, 4000.0); assert len(sums) == 1 and sums[0] > 0.0",
            "assert mel_filterbank_sums(0, 32, 8000.0) == []",
            "assert mel_filterbank_sums(4, 8, 8000.0) != []",
            "assert mel_filterbank_sums(4, 32, 0.0) == []",
        ],
        (
            "1. Perceptual Mel-warping invariant: equally spaced Mel centers `m_0..m_{n+1}` map exponentially back to Hz (`700*(10^(m/2595) - 1)`), so higher Mel triangular bands span progressively more linear FFT bins.\n"
            "2. Clamp bin endpoints and linearly interpolate rising `[left, center]` and falling `[center, right]` slopes.\n"
            "3. Edge case: validate `n_mels >= 1`, `fft_size >= 4`, `sample_rate > 0`.\n"
            "4. Complexity: O(n_mels * (fft_size // 2)) time and O(n_mels) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def mel_filterbank_sums(n_mels: int, fft_size: int, sample_rate: float) -> List[float]:\n"
            '    """Build HTK Mel-frequency triangular filterbank over FFT bins and return filter weight sums."""\n'
            "    if n_mels < 1 or fft_size < 4 or sample_rate <= 0.0:\n"
            "        return []\n"
            "    hz_to_mel = lambda hz: 2595.0 * math.log10(1.0 + hz / 700.0)\n"
            "    mel_to_hz = lambda m: 700.0 * (10.0 ** (m / 2595.0) - 1.0)\n"
            "    m_lo = hz_to_mel(0.0)\n"
            "    m_hi = hz_to_mel(sample_rate * 0.5)\n"
            "    pts = [mel_to_hz(m_lo + i * (m_hi - m_lo) / (n_mels + 1)) for i in range(n_mels + 2)]\n"
            "    bins = [int(math.floor((fft_size + 1) * hz / sample_rate)) for hz in pts]\n"
            "    n_bins = fft_size // 2 + 1\n"
            "    out: List[float] = []\n"
            "    for m in range(1, n_mels + 1):\n"
            "        l, c, r = bins[m - 1], bins[m], bins[m + 1]\n"
            "        tot = 0.0\n"
            "        for k in range(max(0, l), min(n_bins, c)):\n"
            "            if c > l:\n"
            "                tot += (k - l) / (c - l)\n"
            "        for k in range(max(0, c), min(n_bins, r + 1)):\n"
            "            if r > c:\n"
            "                tot += (r - k) / (r - c)\n"
            "        out.append(round(tot, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_spectral_entropy_shannon",
        "timeseries_dsp",
        "easy",
        "Normalized Spectral Shannon Entropy (`[0, 1]`) Over Power Bins",
        "Implement `spectral_entropy(power_bins: list[float]) -> float` normalizing `p_k = power_k / sum(power_bins)` over `K >= 2` non-negative bins and returning normalized Shannon entropy `-sum(p_k * log(p_k)) / log(K)` (`0.0` if invalid or zero energy).",
        "spectral_entropy",
        "O(K) normalized log-entropy, O(1) space",
        ["dsp", "spectral-entropy", "shannon-entropy", "audio"],
        [
            "assert abs(spectral_entropy([1.0, 1.0, 1.0, 1.0]) - 1.0) < 1e-9",
            "assert spectral_entropy([0.0, 10.0, 0.0, 0.0]) == 0.0",
            "assert spectral_entropy([0.0, 0.0]) == 0.0",
            "assert spectral_entropy([5.0]) == 0.0",
            "assert spectral_entropy([]) == 0.0",
        ],
        (
            "1. Uniform-maximum invariant: dividing `-sum p_k ln(p_k)` by `ln(K)` bounds spectral entropy cleanly in `[0, 1]`, hitting `1.0` for flat white noise and `0.0` for a pure single-bin sinusoid.\n"
            "2. Skip `p_k <= 0` bins cleanly via `0 * log(0) = 0`.\n"
            "3. Edge case: empty list, `< 2` bins, negative energies, or zero sum return `0.0`.\n"
            "4. Complexity: O(K) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def spectral_entropy(power_bins: List[float]) -> float:\n"
            '    """Compute normalized Shannon spectral entropy in [0, 1] across power bins."""\n'
            "    k = len(power_bins)\n"
            "    if k < 2 or any(v < 0.0 for v in power_bins):\n"
            "        return 0.0\n"
            "    tot = sum(power_bins)\n"
            "    if tot <= 1e-18:\n"
            "        return 0.0\n"
            "    ent = 0.0\n"
            "    for v in power_bins:\n"
            "        if v > 0.0:\n"
            "            p = v / tot\n"
            "            ent -= p * math.log(p)\n"
            "    return round(ent / math.log(k), 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_real_cepstrum_pitch_quefrency",
        "timeseries_dsp",
        "medium",
        "Real Cepstrum (`IFFT(log(|FFT(x)|^2))`) Quefrency Peak Estimator",
        "Implement `real_cepstrum(signal: list[float]) -> list[float]` computing the real cepstrum via power-of-two radix-2 FFT (`log(max(|X[k]|, 1e-12))`) followed by IFFT real part, returning `len(signal)` cepstral coefficients (`[]` if not power-of-2 >= 2).",
        "real_cepstrum",
        "O(N log N) homomorphic FFT/log/IFFT, O(N) space",
        ["dsp", "cepstrum", "homomorphic", "speech"],
        [
            "c = real_cepstrum([1.0, 0.0, 0.0, 0.0]); assert len(c) == 4 and all(abs(v) < 1e-9 for v in c)",
            "c = real_cepstrum([2.0, 0.0, 0.0, 0.0]); assert abs(c[0] - math.log(2.0)) < 1e-6 if True else False",
            "c = real_cepstrum([1.0, 0.5, 0.25, 0.125, 0.0625, 0.0, 0.0, 0.0]); assert len(c) == 8 and c[0] > 0.0",
            "assert real_cepstrum([1.0, 2.0, 3.0]) == []",
            "assert real_cepstrum([]) == []",
        ],
        (
            "1. Homomorphic deconvolution invariant: taking `log(|FFT(x)|)` turns multiplicative vocal-tract convolution `(glottal * filter)` into additive cepstral spectra separated in quefrency time!\n"
            "2. Floor spectrum magnitudes with `1e-12` before `log` to prevent `-inf` on zero DFT bins.\n"
            "3. Edge case: unit impulse `[1, 0, 0, 0]` has flat unit magnitude (`log(1) = 0`) yielding zero cepstrum everywhere.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def real_cepstrum(signal: List[float]) -> List[float]:\n"
            '    """Compute real cepstrum IFFT(log(max(|FFT(x)|, 1e-12))).real on power-of-2 signal."""\n'
            "    n = len(signal)\n"
            "    if n < 2 or (n & (n - 1)) != 0:\n"
            "        return []\n"
            "    def fft(a: List[complex], inv: bool) -> List[complex]:\n"
            "        x = list(a); j = 0\n"
            "        for i in range(1, n):\n"
            "            bit = n >> 1\n"
            "            while j & bit: j ^= bit; bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j: x[i], x[j] = x[j], x[i]\n"
            "        ln = 2; sg = 1.0 if inv else -1.0\n"
            "        while ln <= n:\n"
            "            ang = sg * 2.0 * math.pi / ln\n"
            "            wl = complex(math.cos(ang), math.sin(ang)); h = ln // 2\n"
            "            for i in range(0, n, ln):\n"
            "                w = 1.0 + 0.0j\n"
            "                for k in range(h):\n"
            "                    u, v = x[i + k], x[i + k + h] * w\n"
            "                    x[i + k] = u + v; x[i + k + h] = u - v; w *= wl\n"
            "            ln <<= 1\n"
            "        return [z / n for z in x] if inv else x\n"
            "    spec = fft([complex(v, 0.0) for v in signal], False)\n"
            "    log_mag = [complex(math.log(max(abs(z), 1e-12)), 0.0) for z in spec]\n"
            "    cep = fft(log_mag, True)\n"
            "    return [0.0 if abs(z.real) < 1e-12 else round(z.real, 9) for z in cep]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_savgol_7pt_quad",
        "timeseries_dsp",
        "easy",
        "7-Point Quadratic/Cubic Savitzky-Golay FIR Smoother",
        "Implement `savgol_7pt(y: list[float]) -> list[float]` applying exact 7-point quadratic Savitzky-Golay kernel `[-2, 3, 6, 7, 6, 3, -2] / 21` to interior indices `3..len(y)-4` while keeping outer edges unchanged.",
        "savgol_7pt",
        "O(N) 7-tap linear-phase FIR smoothing, O(N) space",
        ["dsp", "savitzky-golay", "smoothing", "polynomial-fit"],
        [
            "assert savgol_7pt([float(i*i) for i in range(9)]) == [float(i*i) for i in range(9)]",
            "assert savgol_7pt([0.0, 0.0, 0.0, 21.0, 0.0, 0.0, 0.0])[3] == 7.0",
            "assert savgol_7pt([1.0, 2.0, 3.0]) == [1.0, 2.0, 3.0]",
            "assert savgol_7pt([]) == []",
            "assert savgol_7pt([5.0]*8) == [5.0]*8",
        ],
        (
            "1. Polynomial invariance: the 7-point symmetric integer weights `[-2, 3, 6, 7, 6, 3, -2] / 21` sum to `1` and reproduce degree `<= 3` polynomials identically while suppressing wider noise than the 5-point kernel.\n"
            "2. Keep outer 3 samples per boundary untouched.\n"
            "3. Edge case: `< 7` samples return float copy cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def savgol_7pt(y: List[float]) -> List[float]:\n"
            '    """Apply 7-point quadratic/cubic Savitzky-Golay smoother [-2,3,6,7,6,3,-2]/21."""\n'
            "    if len(y) < 7:\n"
            "        return [float(v) for v in y]\n"
            "    out = [float(v) for v in y]\n"
            "    w = (-2.0, 3.0, 6.0, 7.0, 6.0, 3.0, -2.0)\n"
            "    for i in range(3, len(y) - 3):\n"
            "        s = sum(w[j] * y[i - 3 + j] for j in range(7)) / 21.0\n"
            "        out[i] = round(s, 9)\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_zero_phase_iir_filtfilt_exp",
        "timeseries_dsp",
        "medium",
        "Zero-Phase Forward-Backward 1-Pole IIR Smoother (`filtfilt` Symmetry)",
        "Implement `zero_phase_ema(x: list[float], alpha: float) -> list[float]` running causal 1-pole EMA `y_fwd[t] = alpha*x[t] + (1-alpha)*y_fwd[t-1]` forward (`y_fwd[0] = x[0]`), then running the exact same filter in reverse on `y_fwd` (`y_rev[-1] = y_fwd[-1]`) to cancel phase shift completely!",
        "zero_phase_ema",
        "O(N) forward-backward zero-phase IIR, O(N) space",
        ["dsp", "filtfilt", "zero-phase", "ema"],
        [
            "res = zero_phase_ema([0.0, 0.0, 10.0, 0.0, 0.0], 0.5); assert len(res) == 5 and res[2] > res[0] and res[2] > res[4]",
            "assert zero_phase_ema([4.0, 4.0, 4.0], 0.3) == [4.0, 4.0, 4.0]",
            "assert zero_phase_ema([9.0], 0.5) == [9.0]",
            "assert zero_phase_ema([], 0.5) == []",
            "assert zero_phase_ema([1.0, 2.0], 0.0) == []",
        ],
        (
            "1. Zero-phase conjugation invariant: passing `H(z)` forward followed by `H(z^-1)` backward yields composite transfer function `|H(e^{jw})|^2` with strictly real response and ZERO phase delay (`arg = 0`), keeping symmetric impulse spikes centered!\n"
            "2. Initialize reverse pass at `y_fwd[-1]`.\n"
            "3. Edge case: validate `0.0 < alpha <= 1.0`, empty returns `[]`, and constant curves stay constant.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def zero_phase_ema(x: List[float], alpha: float) -> List[float]:\n"
            '    """Apply symmetric forward-backward 1-pole EMA smoother with zero phase shift."""\n'
            "    if not x or not (0.0 < alpha <= 1.0):\n"
            "        return []\n"
            "    n = len(x)\n"
            "    fwd = [float(x[0])] * n\n"
            "    for i in range(1, n):\n"
            "        fwd[i] = alpha * x[i] + (1.0 - alpha) * fwd[i - 1]\n"
            "    rev = [fwd[-1]] * n\n"
            "    for i in range(n - 2, -1, -1):\n"
            "        rev[i] = alpha * fwd[i] + (1.0 - alpha) * rev[i + 1]\n"
            "    return [round(v, 9) for v in rev]\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_spectral_rolloff_85",
        "timeseries_dsp",
        "easy",
        "Audio Spectral Rolloff Percentile Frequency Finder",
        "Implement `spectral_rolloff(power_bins: list[float], sample_rate: float, pct: float = 0.85) -> float` finding the smallest frequency bin `k` whose cumulative power reaches `pct * sum(power_bins)` (`k * nyquist / (len(power_bins) - 1)`), returning `0.0` if invalid or zero power.",
        "spectral_rolloff",
        "O(K) cumulative energy threshold scan, O(1) space",
        ["dsp", "spectral-rolloff", "audio-features", "mir"],
        [
            "assert abs(spectral_rolloff([1.0, 1.0, 1.0, 1.0, 1.0], 8000.0, 0.8) - 3000.0) < 1e-6",
            "assert spectral_rolloff([10.0, 0.0, 0.0], 8000.0, 0.85) == 0.0",
            "assert spectral_rolloff([0.0, 0.0, 10.0], 8000.0, 0.85) == 4000.0",
            "assert spectral_rolloff([0.0, 0.0], 8000.0, 0.85) == 0.0",
            "assert spectral_rolloff([], 8000.0, 0.85) == 0.0",
        ],
        (
            "1. Cumulative energy invariant: spectral rolloff quantifies bandwidth concentration by finding the frequency below which `pct` (typically 85%) of spectral energy resides.\n"
            "2. Map bin index `k` linearly to `[0, sample_rate / 2]`.\n"
            "3. Edge case: `< 2` bins, zero energy, negative powers, or invalid `pct not in (0, 1]` return `0.0`.\n"
            "4. Complexity: O(K) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def spectral_rolloff(power_bins: List[float], sample_rate: float, pct: float = 0.85) -> float:\n"
            '    """Return frequency (Hz) where cumulative power reaches pct of total spectral energy."""\n'
            "    k_len = len(power_bins)\n"
            "    if k_len < 2 or sample_rate <= 0.0 or not (0.0 < pct <= 1.0) or any(v < 0.0 for v in power_bins):\n"
            "        return 0.0\n"
            "    tot = sum(power_bins)\n"
            "    if tot <= 1e-18:\n"
            "        return 0.0\n"
            "    target = pct * tot - 1e-12\n"
            "    acc = 0.0\n"
            "    nyq = sample_rate * 0.5\n"
            "    for idx, p in enumerate(power_bins):\n"
            "        acc += p\n"
            "        if acc >= target:\n"
            "            return round(idx * nyq / (k_len - 1), 9)\n"
            "    return round(nyq, 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_exponential_smoothing_ses_mse",
        "timeseries_dsp",
        "easy",
        "One-Step-Ahead Simple Exponential Smoothing (`SES`) MSE Evaluator",
        "Implement `ses_forecast_mse(y: list[float], alpha: float) -> tuple[float, float]` fitting 1-step forecasts `f_t = alpha*y_{t-1} + (1-alpha)*f_{t-1}` (`f_0 = y[0]`), evaluating prediction MSE over `t = 1..n-1`, and returning `(next_forecast, mse)`.",
        "ses_forecast_mse",
        "O(N) 1-step SES recursion, O(1) space",
        ["timeseries", "ses", "forecasting", "mse"],
        [
            "nxt, mse = ses_forecast_mse([5.0, 5.0, 5.0, 5.0], 0.4); assert nxt == 5.0 and mse == 0.0",
            "nxt, mse = ses_forecast_mse([0.0, 10.0], 1.0); assert nxt == 10.0 and mse == 100.0",
            "nxt, mse = ses_forecast_mse([1.0, 3.0, 3.0], 0.5); assert abs(nxt - 2.5) < 1e-9",
            "assert ses_forecast_mse([7.0], 0.5) == (7.0, 0.0)",
            "assert ses_forecast_mse([], 0.5) == (0.0, 0.0)",
        ],
        (
            "1. Causal-innovation invariant: evaluating error `(y[t] - f_t)^2` BEFORE updating `f_{t+1} = alpha * y[t] + (1 - alpha) * f_t` measures true out-of-sample 1-step forecast loss without lookahead leakage.\n"
            "2. After stepping `t = 1..n-1`, `f` naturally holds `y_hat_{n+1|n}`.\n"
            "3. Edge case: single-point returns `(y[0], 0.0)`, empty or invalid `alpha not in [0, 1]` returns `(0.0, 0.0)`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def ses_forecast_mse(y: List[float], alpha: float) -> Tuple[float, float]:\n"
            '    """Compute next-step SES forecast and causal 1-step-ahead MSE."""\n'
            "    if not y or not (0.0 <= alpha <= 1.0):\n"
            "        return 0.0, 0.0\n"
            "    if len(y) == 1:\n"
            "        return round(float(y[0]), 9), 0.0\n"
            "    f = float(y[0])\n"
            "    sq = 0.0\n"
            "    for val in y[1:]:\n"
            "        err = val - f\n"
            "        sq += err * err\n"
            "        f = alpha * val + (1.0 - alpha) * f\n"
            "    return round(f, 9), round(sq / (len(y) - 1), 9)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_box_cox_power_transform",
        "timeseries_dsp",
        "easy",
        "Box-Cox Variance-Stabilizing Power Transform & Exact Inverse",
        "Implement `box_cox_roundtrip(x: list[float], lam: float) -> tuple[list[float], float]` mapping strictly positive samples via `(x^lam - 1)/lam` (`ln(x)` when `lam == 0`) and inverting via `(lam*y + 1)^(1/lam)` (`exp(y)` when `lam == 0`), returning `(transformed, max_err)`.",
        "box_cox_roundtrip",
        "O(N) monotonic Box-Cox transform/inverse, O(N) space",
        ["timeseries", "box-cox", "variance-stabilizing", "preprocessing"],
        [
            "tr, err = box_cox_roundtrip([1.0, 2.0, 4.0], 0.0); assert tr[0] == 0.0 and err < 1e-9",
            "tr, err = box_cox_roundtrip([1.0, 4.0, 9.0], 0.5); assert tr == [0.0, 2.0, 4.0] and err < 1e-9",
            "tr, err = box_cox_roundtrip([2.0, 5.0], 1.0); assert tr == [1.0, 4.0] and err < 1e-9",
            "assert box_cox_roundtrip([0.0, 1.0], 0.5) == ([], 0.0)",
            "assert box_cox_roundtrip([], 0.5) == ([], 0.0)",
        ],
        (
            "1. Continuity invariant: `(x^lam - 1) / lam` converges smoothly to `ln(x)` as `lam -> 0` by L'Hopital's rule, unifying square-root (`lam=0.5`), log (`lam=0`), and linear shifts (`lam=1`) into a monotone invertible family!\n"
            "2. Reject non-positive inputs `x_i <= 0` returning `([], 0.0)` cleanly.\n"
            "3. Edge case: empty input returns `([], 0.0)` and `x=1.0` maps to `0.0` for all `lam`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def box_cox_roundtrip(x: List[float], lam: float) -> Tuple[List[float], float]:\n"
            '    """Apply Box-Cox power transform and exact inverse to strictly positive values."""\n'
            "    if not x or any(v <= 0.0 for v in x):\n"
            "        return [], 0.0\n"
            "    if abs(lam) < 1e-12:\n"
            "        tr = [math.log(v) for v in x]\n"
            "        rec = [math.exp(y) for y in tr]\n"
            "    else:\n"
            "        tr = [((v ** lam) - 1.0) / lam for v in x]\n"
            "        rec = [(lam * y + 1.0) ** (1.0 / lam) for y in tr]\n"
            "    err = max(abs(rec[i] - x[i]) for i in range(len(x)))\n"
            "    return [round(v, 9) for v in tr], err\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_exponential_fft_chirp_z_eval",
        "timeseries_dsp",
        "medium",
        "Chirp-Z / Zoom-DFT Frequency Evaluation Over Arbitrary Band `[f_lo, f_hi]`",
        "Implement `zoom_dft_power(signal: list[float], f_lo: float, f_hi: float, bins: int, sample_rate: float) -> list[float]` evaluating exact DTFT power `|sum_{n=0}^{N-1} x[n] e^{-j 2*pi*f*n/fs}|^2` across `bins` linearly spaced frequencies in `[f_lo, f_hi]`.",
        "zoom_dft_power",
        "O(bins * N) fine-resolution spectral zoom, O(bins) space",
        ["dsp", "zoom-dft", "dtft", "spectral-zoom"],
        [
            "import math; x = [math.cos(2*math.pi*102.5*n/1000.0) for n in range(100)]; p = zoom_dft_power(x, 100.0, 105.0, 11, 1000.0); assert p[5] == max(p)",
            "assert zoom_dft_power([1.0, 1.0, 1.0], 0.0, 0.0, 1, 100.0) == [9.0]",
            "assert zoom_dft_power([], 10.0, 20.0, 5, 100.0) == []",
            "assert zoom_dft_power([1.0, 2.0], 10.0, 20.0, 0, 100.0) == []",
            "assert zoom_dft_power([1.0, 2.0], 10.0, 20.0, 3, 0.0) == []",
        ],
        (
            "1. Arbitrary-resolution invariant: evaluating the DTFT sum directly along arbitrary `[f_lo, f_hi]` resolves closely spaced off-grid tones (like `102.5 Hz` with `N=100, fs=1000`) without waiting for huge FFT zero-padding!\n"
            "2. Handle `bins == 1` cleanly at `f_lo` without `(bins - 1)` division by zero.\n"
            "3. Edge case: empty signal, `bins <= 0`, or non-positive `sample_rate` return `[]`.\n"
            "4. Complexity: O(bins * N) time and O(bins) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def zoom_dft_power(signal: List[float], f_lo: float, f_hi: float, bins: int, sample_rate: float) -> List[float]:\n"
            '    """Evaluate fine-resolution DTFT power across [f_lo, f_hi] in bins points."""\n'
            "    if not signal or bins <= 0 or sample_rate <= 0.0:\n"
            "        return []\n"
            "    out: List[float] = []\n"
            "    for b in range(bins):\n"
            "        f = f_lo if bins == 1 else (f_lo + b * (f_hi - f_lo) / (bins - 1))\n"
            "        w = 2.0 * math.pi * f / sample_rate\n"
            "        re = sum(signal[n] * math.cos(w * n) for n in range(len(signal)))\n"
            "        im = sum(signal[n] * math.sin(w * n) for n in range(len(signal)))\n"
            "        out.append(round(re * re + im * im, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_zero_crossing_hysteresis_rpm",
        "timeseries_dsp",
        "easy",
        "Tachometer Pulse Frequency & RPM Estimator via Rising-Edge Hysteresis",
        "Implement `tachometer_rpm(samples: list[float], sample_rate: float, low_th: float, high_th: float, pulses_per_rev: int = 1) -> float` counting debounced rising edges across hysteresis `[low_th, high_th]` and converting average pulse interval into `RPM = 60 * freq / pulses_per_rev` (`0.0` if `< 2` rising edges).",
        "tachometer_rpm",
        "O(N) hysteresis edge interval measurement, O(1) space",
        ["dsp", "tachometer", "rpm", "hysteresis"],
        [
            "import math; x = [math.sin(2*math.pi*10.0*i/1000.0) for i in range(1000)]; rpm = tachometer_rpm(x, 1000.0, -0.5, 0.5, 1); assert abs(rpm - 600.0) < 5.0",
            "assert tachometer_rpm([0.0, 2.0, 0.0, 2.0], 10.0, 0.5, 1.5, 1) == 300.0",
            "assert tachometer_rpm([0.0, 2.0, 1.0, 2.0], 10.0, 0.5, 1.5, 1) == 0.0",
            "assert tachometer_rpm([], 100.0, 0.2, 0.8) == 0.0",
            "assert tachometer_rpm([0.0, 2.0, 0.0, 2.0], 10.0, 1.5, 0.5) == 0.0",
        ],
        (
            "1. Rising-edge interval invariant: measuring `(last_edge - first_edge) / (edges - 1)` across `>= 2` hysteresis-debounced rising edges gives exact period without partial start/end truncation bias!\n"
            "2. Require `x[i] > high_th` from low state and `x[i] < low_th` to re-arm low state.\n"
            "3. Edge case: `< 2` rising edges, `low_th >= high_th`, or non-positive rate/pulses return `0.0`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def tachometer_rpm(samples: List[float], sample_rate: float, low_th: float, high_th: float, pulses_per_rev: int = 1) -> float:\n"
            '    """Estimate shaft RPM from debounced rising-edge hysteresis crossings."""\n'
            "    if not samples or sample_rate <= 0.0 or low_th >= high_th or pulses_per_rev < 1:\n"
            "        return 0.0\n"
            "    high = False\n"
            "    edges: List[int] = []\n"
            "    for i, v in enumerate(samples):\n"
            "        if not high and v > high_th:\n"
            "            high = True\n"
            "            edges.append(i)\n"
            "        elif high and v < low_th:\n"
            "            high = False\n"
            "    if len(edges) < 2:\n"
            "        return 0.0\n"
            "    avg_samples = (edges[-1] - edges[0]) / (len(edges) - 1)\n"
            "    freq_hz = sample_rate / avg_samples\n"
            "    return round(60.0 * freq_hz / pulses_per_rev, 6)\n"
        ),
    ),
    _mk_dsp_x(
        "w4_dspx_cosine_fft_psd_bandpower",
        "timeseries_dsp",
        "easy",
        "EEG / Acoustic Frequency Band Power Integrator (`Delta/Theta/Alpha/Beta`)",
        "Implement `bandpower_trapezoid(psd: list[float], freqs: list[float], f_lo: float, f_hi: float) -> float` integrating PSD values over frequencies inside `[f_lo, f_hi]` via trapezoidal quadrature (`0.0` if fewer than 2 points inside band).",
        "bandpower_trapezoid",
        "O(K) band selection + trapezoidal quadrature, O(1) extra space",
        ["dsp", "bandpower", "eeg", "psd"],
        [
            "assert bandpower_trapezoid([2.0, 2.0, 2.0, 2.0], [0.0, 1.0, 2.0, 3.0], 1.0, 3.0) == 4.0",
            "assert bandpower_trapezoid([1.0, 3.0, 5.0], [0.0, 1.0, 2.0], 0.0, 2.0) == 6.0",
            "assert bandpower_trapezoid([2.0, 2.0], [0.0, 5.0], 1.0, 3.0) == 0.0",
            "assert bandpower_trapezoid([], [], 0.0, 1.0) == 0.0",
            "assert bandpower_trapezoid([1.0, 2.0], [0.0, 1.0], 2.0, 1.0) == 0.0",
        ],
        (
            "1. Quadrature invariance: filtering `(f, p)` pairs within `[f_lo, f_hi]` and integrating `0.5 * (p_i + p_{i+1}) * (f_{i+1} - f_i)` converts discrete spectral density bins into physical power units.\n"
            "2. Enforce ascending `freqs` matching `len(psd)`.\n"
            "3. Edge case: fewer than 2 bins inside `[f_lo, f_hi]`, empty input, or `f_lo >= f_hi` return `0.0`.\n"
            "4. Complexity: O(K) time and O(K) filtered pairs."
        ),
        (
            "from typing import List\n\n\n"
            "def bandpower_trapezoid(psd: List[float], freqs: List[float], f_lo: float, f_hi: float) -> float:\n"
            '    """Integrate PSD over [f_lo, f_hi] using trapezoidal quadrature."""\n'
            "    if not psd or len(psd) != len(freqs) or f_lo >= f_hi:\n"
            "        return 0.0\n"
            "    pts = [(f, p) for f, p in zip(freqs, psd) if f_lo <= f <= f_hi]\n"
            "    if len(pts) < 2:\n"
            "        return 0.0\n"
            "    area = sum(0.5 * (pts[i][1] + pts[i + 1][1]) * (pts[i + 1][0] - pts[i][0]) for i in range(len(pts) - 1))\n"
            "    return round(max(0.0, area), 9)\n"
        ),
    ),
]

