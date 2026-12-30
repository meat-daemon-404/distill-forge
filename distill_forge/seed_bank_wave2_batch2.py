"""Wave-2 Python CoT Expansion Batch 2: Distributed, ML/Numerical, Security, Frontend, Type Systems, CLI & RCA."""

from __future__ import annotations

from typing import Any


def _mk_w2(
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


WAVE2_BATCH2_SEEDS: list[dict[str, Any]] = [
    _mk_w2(
        "dist_dynamo_sibling_reconciler",
        "distributed_systems",
        "hard",
        "Dynamo Vector-Clock Sibling Reconciler Pruning Causally Dominated Versions",
        "Given conflicting replica versions `[(value, vector_clock: dict[str, int])]`, discard strictly dominated ancestors (`a < b` where every `a[k] <= b[k]` and at least one `<`) and deduplicate identical `(value, norm_vc)` copies so ONLY true concurrent siblings survive!",
        "reconcile_dynamo_siblings",
        "O(V^2 * R) time and O(V * R) space",
        ["distributed", "dynamo", "vector-clock", "siblings"],
        [
            "res = reconcile_dynamo_siblings([('v1', {'a':1}), ('v2', {'a':2})]); assert res == [('v2', {'a':2})]",
            "res = reconcile_dynamo_siblings([('x', {'a':1,'b':0}), ('y', {'a':0,'b':1})]); assert len(res) == 2",
            "res = reconcile_dynamo_siblings([('x', {'a':1}), ('x', {'a':1,'b':0})]); assert len(res) == 1",
            "assert reconcile_dynamo_siblings([]) == []",
            "res = reconcile_dynamo_siblings([('a', {'n1':2,'n2':1}), ('b', {'n1':1,'n2':2}), ('c', {'n1':2,'n2':2})]); assert res == [('c', {'n1':2,'n2':2})]",
        ],
        (
            "1. Normalize every vector clock removing zero counts `{k: v for k, v in vc.items() if v > 0}` so `{a:1}` and `{a:1, b:0}` compare equal.\n"
            "2. Partial-order dominance invariant: version `i` is dominated by `j` iff `(vc_i != vc_j)` AND `all(vc_i.get(k, 0) <= vc_j.get(k, 0) for k in vc_i)` — keep ONLY maximal non-dominated siblings!\n"
            "3. Deduplicate surviving equal `(value, norm_vc)` siblings preserving deterministic sorted output.\n"
            "4. Complexity: O(V^2 * R) time and O(V * R) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def reconcile_dynamo_siblings(\n"
            "    versions: List[Tuple[Any, Dict[str, int]]]\n"
            ") -> List[Tuple[Any, Dict[str, int]]]:\n"
            '    """Prune causally dominated Dynamo object versions keeping only maximal siblings."""\n'
            "    normed: List[Tuple[Any, Dict[str, int]]] = []\n"
            "    seen = set()\n"
            "    for val, vc in versions:\n"
            "        nvc = {k: v for k, v in vc.items() if v > 0}\n"
            "        sig = (repr(val), tuple(sorted(nvc.items())))\n"
            "        if sig not in seen:\n"
            "            seen.add(sig)\n"
            "            normed.append((val, nvc))\n"
            "    def strictly_before(a: Dict[str, int], b: Dict[str, int]) -> bool:\n"
            "        return a != b and all(a.get(k, 0) <= b.get(k, 0) for k in a)\n"
            "    survivors = [\n"
            "        normed[i] for i in range(len(normed))\n"
            "        if not any(i != j and strictly_before(normed[i][1], normed[j][1]) for j in range(len(normed)))\n"
            "    ]\n"
            "    survivors.sort(key=lambda x: (str(x[0]), sorted(x[1].items())))\n"
            "    return survivors\n"
        ),
    ),
    _mk_w2(
        "dist_ewma_latency_router",
        "distributed_systems",
        "medium",
        "Linkerd-Style Peak-EWMA Load Balancer Routing to Lowest-Latency Backend",
        "Implement `EwmaRouter(backends: list[str], alpha: float = 0.3)` tracking `ewma_ms` and `inflight` counts per backend: `pick_backend() -> str | None` minimizes `(ewma_ms + 1.0) * (inflight + 1)` (breaking ties alphabetically), with `start_req(b)` and `finish_req(b, rtt_ms)`.",
        "EwmaRouter",
        "O(B) pick and O(1) finish",
        ["distributed", "ewma", "load-balancer", "linkerd"],
        [
            "er = EwmaRouter(['b1', 'b2'], 0.5); assert er.pick_backend() == 'b1'; er.start_req('b1'); assert er.pick_backend() == 'b2'",
            "er = EwmaRouter(['a', 'b'], 0.5); er.finish_req('a', 100.0); er.finish_req('b', 5.0); assert er.pick_backend() == 'b'",
            "assert EwmaRouter([]).pick_backend() is None",
            "er = EwmaRouter(['a'], 0.5); er.start_req('a'); er.finish_req('a', 10.0); assert er.inflight['a'] == 0 and er.ewma['a'] > 0",
            "er = EwmaRouter(['x', 'y'], 0.5); er.finish_req('x', 20.0); er.finish_req('y', 20.0); assert er.pick_backend() == 'x'",
        ],
        (
            "1. Initialize `ewma[b] = 0.0` and `inflight[b] = 0` so cold backends get fair initial probes.\n"
            "2. Congestion-aware invariant: cost `(ewma[b] + 1.0) * (inflight[b] + 1)` steers traffic away from BOTH slow responders AND saturated queues simultaneously!\n"
            "3. On `finish_req`, decrement `inflight` clamped `>= 0` and update `ewma = alpha * rtt + (1 - alpha) * ewma` (or direct initialization on first observation).\n"
            "4. Complexity: O(B) pick and O(1) finish."
        ),
        (
            "from typing import Dict, List, Optional\n\n\n"
            "class EwmaRouter:\n"
            '    """Peak-EWMA + inflight-weighted latency router for backend pools."""\n\n'
            "    def __init__(self, backends: List[str], alpha: float = 0.3) -> None:\n"
            "        self.backends = sorted(backends)\n"
            "        self.alpha = alpha\n"
            "        self.ewma: Dict[str, float] = {b: 0.0 for b in self.backends}\n"
            "        self.seen: Dict[str, bool] = {b: False for b in self.backends}\n"
            "        self.inflight: Dict[str, int] = {b: 0 for b in self.backends}\n\n"
            "    def pick_backend(self) -> Optional[str]:\n"
            "        if not self.backends:\n"
            "            return None\n"
            "        return min(self.backends, key=lambda b: ((self.ewma[b] + 1.0) * (self.inflight[b] + 1), b))\n\n"
            "    def start_req(self, backend: str) -> None:\n"
            "        if backend in self.inflight:\n"
            "            self.inflight[backend] += 1\n\n"
            "    def finish_req(self, backend: str, rtt_ms: float) -> None:\n"
            "        if backend not in self.ewma:\n"
            "            return\n"
            "        self.inflight[backend] = max(0, self.inflight[backend] - 1)\n"
            "        if not self.seen[backend]:\n"
            "            self.ewma[backend] = rtt_ms\n"
            "            self.seen[backend] = True\n"
            "        else:\n"
            "            self.ewma[backend] = self.alpha * rtt_ms + (1.0 - self.alpha) * self.ewma[backend]\n"
        ),
    ),
    _mk_w2(
        "dist_bitcask_keydir_compactor",
        "storage_engines",
        "medium",
        "Bitcask Log-Structured KeyDir Builder & Dead-Record Compaction",
        "Given chronological Bitcask log entries `[(seg_id, offset, key, val_or_None)]` (`None` = tombstone), build active in-memory `keydir` keeping ONLY the latest live offset per key, and return compacted active records + reclaimed dead-record byte count (`1` unit per superseded/tombstoned entry or explicit `size`). Use `(seg_id, offset, key, val_or_None, size)` returning `{'live_keys': dict[str, tuple[int, int]], 'reclaimed_bytes': int}`.",
        "compact_bitcask_log",
        "O(E) time and O(K) keydir space",
        ["storage", "bitcask", "compaction"],
        [
            "res = compact_bitcask_log([(0,0,'a','1',10),(0,10,'a','2',12),(0,22,'b','9',10),(0,32,'b',None,4)]); assert res['live_keys'] == {'a': (0, 10)} and res['reclaimed_bytes'] == 24",
            "assert compact_bitcask_log([]) == {'live_keys': {}, 'reclaimed_bytes': 0}",
            "res = compact_bitcask_log([(0,0,'k',None,5)]); assert res['live_keys'] == {} and res['reclaimed_bytes'] == 5",
            "res = compact_bitcask_log([(0,0,'x','1',15)]); assert res['live_keys'] == {'x': (0, 0)} and res['reclaimed_bytes'] == 0",
            "res = compact_bitcask_log([(0,0,'k','1',10),(1,0,'k','2',10)]); assert res['live_keys'] == {'k': (1, 0)} and res['reclaimed_bytes'] == 10",
        ],
        (
            "1. Replay log entries sequentially updating `latest[key] = (seg_id, offset, val, size)` and summing `total_bytes`.\n"
            "2. Bitcask keydir invariant: after the scan, ONLY keys whose final entry is NOT a `None` tombstone remain live; EVERY superseded entry and tombstone contributes to `reclaimed_bytes = total_bytes - live_bytes`!\n"
            "3. Handle empty logs and tombstone-only logs cleanly.\n"
            "4. Complexity: O(E) time and O(K) space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def compact_bitcask_log(\n"
            "    entries: List[Tuple[int, int, str, Optional[str], int]]\n"
            ") -> Dict[str, Any]:\n"
            '    """Build Bitcask in-memory keydir and compute reclaimed dead bytes after compaction."""\n'
            "    latest: Dict[str, Tuple[int, int, Optional[str], int]] = {}\n"
            "    total_bytes = 0\n"
            "    for seg, off, k, v, sz in entries:\n"
            "        total_bytes += sz\n"
            "        latest[k] = (seg, off, v, sz)\n"
            "    live = {k: (seg, off) for k, (seg, off, v, _sz) in latest.items() if v is not None}\n"
            "    live_bytes = sum(sz for _seg, _off, v, sz in latest.values() if v is not None)\n"
            "    return {'live_keys': live, 'reclaimed_bytes': total_bytes - live_bytes}\n"
        ),
    ),
    _mk_w2(
        "ml_viterbi_hmm_decoder",
        "ml_numerical",
        "hard",
        "Log-Space Viterbi HMM Most-Probable Hidden State Sequence Decoder",
        "Given states `0..S-1`, `init_logp: list[float]`, transition log-probs `trans_logp[i][j]`, emission log-probs `emit_logp[s][obs]`, and observation sequence `obs_seq: list[int]`, return `(best_logprob, best_state_path)` via log-space Viterbi dynamic programming.",
        "viterbi_decode",
        "O(T * S^2) time and O(T * S) space",
        ["ml", "hmm", "viterbi", "dp"],
        [
            "import math\ninp = [math.log(0.6), math.log(0.4)]\ntr = [[math.log(0.7), math.log(0.3)], [math.log(0.4), math.log(0.6)]]\nem = [[math.log(0.5), math.log(0.1)], [math.log(0.1), math.log(0.6)]]\nlp, path = viterbi_decode(inp, tr, em, [0, 1, 1]); assert path == [0, 1, 1] and lp < 0",
            "lp, path = viterbi_decode([0.0, -10.0], [[0.0, -10.0], [-10.0, 0.0]], [[0.0], [-10.0]], [0]); assert path == [0] and lp == 0.0",
            "assert viterbi_decode([0.0], [[0.0]], [[0.0]], []) == (0.0, [])",
            "lp, path = viterbi_decode([-1.0, -2.0], [[-1.0, -5.0], [-5.0, -1.0]], [[-1.0, -5.0], [-5.0, -1.0]], [0, 0]); assert path == [0, 0]",
            "lp, path = viterbi_decode([0.0, -10.0], [[-10.0, 0.0], [0.0, -10.0]], [[0.0, -10.0], [-10.0, 0.0]], [0, 1]); assert path == [0, 1]",
        ],
        (
            "1. Initialize `dp[0][s] = init_logp[s] + emit_logp[s][obs_seq[0]]`.\n"
            "2. Viterbi optimality invariant: operate purely in log-probability space (`+` instead of `*`, avoiding `exp` underflow on long sequences!), storing `backptr[t][s]` = argmax predecessor `prev_s` maximizing `dp[t-1][prev_s] + trans[prev_s][s]`!\n"
            "3. Backtrack from best final state `argmax_s dp[T-1][s]` to recover the exact state trajectory.\n"
            "4. Complexity: O(T * S^2) time and O(T * S) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def viterbi_decode(\n"
            "    init_logp: List[float],\n"
            "    trans_logp: List[List[float]],\n"
            "    emit_logp: List[List[float]],\n"
            "    obs_seq: List[int],\n"
            ") -> Tuple[float, List[int]]:\n"
            '    """Decode most-likely hidden state sequence in log space via Viterbi DP."""\n'
            "    if not obs_seq or not init_logp:\n"
            "        return 0.0, []\n"
            "    s_cnt = len(init_logp)\n"
            "    t_len = len(obs_seq)\n"
            "    dp = [init_logp[s] + emit_logp[s][obs_seq[0]] for s in range(s_cnt)]\n"
            "    back: List[List[int]] = []\n"
            "    for t in range(1, t_len):\n"
            "        obs = obs_seq[t]\n"
            "        nxt = [float('-inf')] * s_cnt\n"
            "        bp = [0] * s_cnt\n"
            "        for s in range(s_cnt):\n"
            "            best_p, best_prev = float('-inf'), 0\n"
            "            for ps in range(s_cnt):\n"
            "                cand = dp[ps] + trans_logp[ps][s]\n"
            "                if cand > best_p:\n"
            "                    best_p = cand\n"
            "                    best_prev = ps\n"
            "            nxt[s] = best_p + emit_logp[s][obs]\n"
            "            bp[s] = best_prev\n"
            "        dp = nxt\n"
            "        back.append(bp)\n"
            "    last_s = max(range(s_cnt), key=lambda s: dp[s])\n"
            "    path = [last_s]\n"
            "    for bp in reversed(back):\n"
            "        path.append(bp[path[-1]])\n"
            "    path.reverse()\n"
            "    return round(dp[last_s], 8), path\n"
        ),
    ),
    _mk_w2(
        "ml_decision_stump_mse_split",
        "ml_numerical",
        "medium",
        "Gradient-Boosted Decision Tree 1D Optimal MSE Regression Stump Splitter",
        "Given scalar features `x: list[float]` and residuals `y: list[float]`, find the threshold `thresh = (x_i + x_{i+1}) / 2` between distinct sorted feature values that minimizes total split SSE `SSE(left) + SSE(right)` in `O(N log N)` using prefix `sum(y)` and `sum(y^2)`!",
        "best_mse_stump_split",
        "O(N log N) time and O(N) space",
        ["ml", "gbdt", "decision-tree", "mse"],
        [
            "res = best_mse_stump_split([1.0, 2.0, 8.0, 9.0], [1.0, 1.0, 10.0, 10.0]); assert res['threshold'] == 5.0 and res['sse'] == 0.0",
            "res = best_mse_stump_split([1.0, 1.0, 5.0], [2.0, 4.0, 10.0]); assert res['threshold'] == 3.0 and abs(res['sse'] - 2.0) < 1e-9",
            "assert best_mse_stump_split([2.0, 2.0], [1.0, 3.0])['threshold'] is None",
            "assert best_mse_stump_split([], [])['threshold'] is None",
            "res = best_mse_stump_split([1.0, 2.0, 3.0], [0.0, 0.0, 6.0]); assert res['threshold'] == 2.5 and res['sse'] == 0.0",
        ],
        (
            "1. Sort `(x_i, y_i)` ascending by `x` and maintain running left/right `count`, `sum_y`, and `sum_y2`.\n"
            "2. Variance-identity invariant: `SSE = sum(y^2) - (sum(y)^2) / n` evaluates EVERY candidate threshold in `O(1)` without re-scanning leaves!\n"
            "3. Tied-feature guard: evaluate splits ONLY where `sorted_x[i] < sorted_x[i + 1]` so identical feature values stay on the same side!\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def best_mse_stump_split(x: List[float], y: List[float]) -> Dict[str, Any]:\n"
            '    """Find exact O(N log N) minimum-SSE threshold split for a regression stump."""\n'
            "    n = len(x)\n"
            "    if n < 2:\n"
            "        return {'threshold': None, 'sse': 0.0}\n"
            "    pairs = sorted(zip(x, y), key=lambda p: p[0])\n"
            "    tot_y = sum(p[1] for p in pairs)\n"
            "    tot_y2 = sum(p[1] * p[1] for p in pairs)\n"
            "    ly = ly2 = 0.0\n"
            "    best_sse = float('inf')\n"
            "    best_th = None\n"
            "    for i in range(n - 1):\n"
            "        yi = pairs[i][1]\n"
            "        ly += yi\n"
            "        ly2 += yi * yi\n"
            "        if pairs[i][0] == pairs[i + 1][0]:\n"
            "            continue\n"
            "        lc = i + 1\n"
            "        rc = n - lc\n"
            "        ry = tot_y - ly\n"
            "        ry2 = tot_y2 - ly2\n"
            "        sse = (ly2 - (ly * ly) / lc) + (ry2 - (ry * ry) / rc)\n"
            "        if sse < best_sse:\n"
            "            best_sse = sse\n"
            "            best_th = (pairs[i][0] + pairs[i + 1][0]) / 2.0\n"
            "    if best_th is None:\n"
            "        return {'threshold': None, 'sse': round(tot_y2 - (tot_y * tot_y) / n, 8)}\n"
            "    return {'threshold': best_th, 'sse': round(max(0.0, best_sse), 8)}\n"
        ),
    ),
    _mk_w2(
        "ml_bpe_encode_with_merges",
        "ml_numerical",
        "medium",
        "Apply Trained BPE Merge Ranks to Encode New Text Tokens Deterministically",
        "Given `word: str` and ordered `merges: list[tuple[str, str]]` (rank = index `0, 1, ...`), encode `word` into subwords (splitting chars with `</w>` on final char, repeatedly fusing whichever adjacent pair currently has the SMALLEST merge rank until no pair exists in `merges`).",
        "encode_bpe_word",
        "O(L^2) word merge loop and O(M) rank table",
        ["ml", "bpe", "tokenizer", "inference"],
        [
            "assert encode_bpe_word('lowest', [('e','s'), ('es','t</w>'), ('l','o')]) == ['lo', 'w', 'est</w>']",
            "assert encode_bpe_word('hi', []) == ['h', 'i</w>']",
            "assert encode_bpe_word('', [('a','b')]) == []",
            "assert encode_bpe_word('aaa', [('a','a')]) == ['aa', 'a</w>']",
            "assert encode_bpe_word('a', [('a','b')]) == ['a</w>']",
        ],
        (
            "1. Map `ranks[pair] = idx` from ordered merge priority list.\n"
            "2. Priority-order invariant: at each step inspect all adjacent pairs in `tokens`, pick the pair with MINIMUM `ranks[pair]`, and fuse all occurrences left-to-right!\n"
            "3. Stop as soon as no adjacent pair appears in `ranks` (or `len(tokens) == 1`).\n"
            "4. Complexity: O(|merges| + L^2) time and O(|merges| + L) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def encode_bpe_word(word: str, merges: List[Tuple[str, str]]) -> List[str]:\n"
            '    """Encode a single word using priority-ranked trained BPE merge pairs."""\n'
            "    if not word:\n"
            "        return []\n"
            "    ranks: Dict[Tuple[str, str], int] = {p: i for i, p in enumerate(merges)}\n"
            "    toks: List[str] = list(word[:-1]) + [word[-1] + '</w>']\n"
            "    while len(toks) > 1:\n"
            "        cands = [(ranks[(toks[i], toks[i + 1])], (toks[i], toks[i + 1])) for i in range(len(toks) - 1) if (toks[i], toks[i + 1]) in ranks]\n"
            "        if not cands:\n"
            "            break\n"
            "        _, best = min(cands, key=lambda x: x[0])\n"
            "        nxt: List[str] = []\n"
            "        i = 0\n"
            "        while i < len(toks):\n"
            "            if i + 1 < len(toks) and (toks[i], toks[i + 1]) == best:\n"
            "                nxt.append(best[0] + best[1])\n"
            "                i += 2\n"
            "            else:\n"
            "                nxt.append(toks[i])\n"
            "                i += 1\n"
            "        toks = nxt\n"
            "    return toks\n"
        ),
    ),
    _mk_w2(
        "type_json_schema_validator",
        "type_systems",
        "hard",
        "Recursive JSON Schema Draft Subset Validator (`type`, `required`, `properties`, `enum`, `minLength`, `minimum`)",
        "Implement `validate_json_schema(data: Any, schema: dict) -> list[str]` collecting deterministic validation error strings across `'object'` (`properties`, `required`, `additionalProperties`), `'array'` (`items`, `minItems`), `'string'` (`minLength`, `pattern`), `'integer'`/`'number'` (`minimum`, `maximum`, distinguishing `bool` from `int` in Python!), and `'enum'`.",
        "validate_json_schema",
        "O(nodes * schema_size) time",
        ["type-systems", "json-schema", "validation"],
        [
            "sc = {'type': 'object', 'required': ['id', 'tags'], 'additionalProperties': False, 'properties': {'id': {'type': 'integer', 'minimum': 1}, 'tags': {'type': 'array', 'minItems': 1, 'items': {'type': 'string'}}}}; assert validate_json_schema({'id': 5, 'tags': ['a']}, sc) == []",
            "sc = {'type': 'integer'}; assert len(validate_json_schema(True, sc)) == 1",
            "sc = {'type': 'object', 'required': ['a'], 'additionalProperties': False, 'properties': {'a': {'type': 'string'}}}; errs = validate_json_schema({'extra': 1}, sc); assert len(errs) == 2",
            "sc = {'enum': ['red', 'blue']}; assert validate_json_schema('green', sc) != [] and validate_json_schema('red', sc) == []",
            "sc = {'type': 'string', 'minLength': 3, 'pattern': '^[a-z]+$'}; assert validate_json_schema('ab', sc) != [] and validate_json_schema('abc', sc) == []",
        ],
        (
            "1. Python-bool pitfall invariant: remember `isinstance(True, int)` is `True` in Python — explicitly reject `isinstance(val, bool)` when checking `'integer'` or `'number'`!\n"
            "2. Recurse with JSON-pointer path prefix (`$`, `$.field`, `$.arr[0]`) reporting exact failing paths.\n"
            "3. Enforce `'required'`, `'additionalProperties': False`, `'enum'`, `'minLength'`, `'pattern'`, `'minimum'`, `'maximum'`, and `'minItems'`.\n"
            "4. Complexity: O(payload_nodes + schema_nodes) time and O(depth) stack space."
        ),
        (
            "import re\nfrom typing import Any, Dict, List\n\n\n"
            "def validate_json_schema(data: Any, schema: Dict[str, Any], path: str = '$') -> List[str]:\n"
            '    """Validate JSON-like payload against JSON Schema subset returning pointer-tagged errors."""\n'
            "    errs: List[str] = []\n"
            "    if 'enum' in schema and data not in schema['enum']:\n"
            "        errs.append(f'{path}: not in enum')\n"
            "    t = schema.get('type')\n"
            "    if t == 'string':\n"
            "        if not isinstance(data, str):\n"
            "            return errs + [f'{path}: expected string']\n"
            "        if 'minLength' in schema and len(data) < schema['minLength']:\n"
            "            errs.append(f'{path}: minLength')\n"
            "        if 'pattern' in schema and not re.search(schema['pattern'], data):\n"
            "            errs.append(f'{path}: pattern')\n"
            "    elif t == 'integer':\n"
            "        if isinstance(data, bool) or not isinstance(data, int):\n"
            "            return errs + [f'{path}: expected integer']\n"
            "        if 'minimum' in schema and data < schema['minimum']:\n"
            "            errs.append(f'{path}: minimum')\n"
            "        if 'maximum' in schema and data > schema['maximum']:\n"
            "            errs.append(f'{path}: maximum')\n"
            "    elif t == 'number':\n"
            "        if isinstance(data, bool) or not isinstance(data, (int, float)):\n"
            "            return errs + [f'{path}: expected number']\n"
            "        if 'minimum' in schema and data < schema['minimum']:\n"
            "            errs.append(f'{path}: minimum')\n"
            "        if 'maximum' in schema and data > schema['maximum']:\n"
            "            errs.append(f'{path}: maximum')\n"
            "    elif t == 'boolean':\n"
            "        if not isinstance(data, bool):\n"
            "            errs.append(f'{path}: expected boolean')\n"
            "    elif t == 'array':\n"
            "        if not isinstance(data, list):\n"
            "            return errs + [f'{path}: expected array']\n"
            "        if 'minItems' in schema and len(data) < schema['minItems']:\n"
            "            errs.append(f'{path}: minItems')\n"
            "        if 'items' in schema:\n"
            "            for i, item in enumerate(data):\n"
            "                errs.extend(validate_json_schema(item, schema['items'], f'{path}[{i}]'))\n"
            "    elif t == 'object':\n"
            "        if not isinstance(data, dict):\n"
            "            return errs + [f'{path}: expected object']\n"
            "        props = schema.get('properties', {})\n"
            "        for req in schema.get('required', []):\n"
            "            if req not in data:\n"
            "                errs.append(f'{path}.{req}: required')\n"
            "        if schema.get('additionalProperties') is False:\n"
            "            for k in sorted(data):\n"
            "                if k not in props:\n"
            "                    errs.append(f'{path}.{k}: additionalProperty')\n"
            "        for k, sub in props.items():\n"
            "            if k in data:\n"
            "                errs.extend(validate_json_schema(data[k], sub, f'{path}.{k}'))\n"
            "    return errs\n"
        ),
    ),
    _mk_w2(
        "cli_unified_diff_strict_context_applier",
        "cli_automation",
        "hard",
        "Strict Unified-Diff Hunk Applier Checking Line-Context Invariants",
        "Given `orig_lines: list[str]` and parsed single-file unified diff lines (lines starting with `'@@ -a,b +c,d @@'`, `' '`, `'-'`, `'+'`), verify every `' '` context and `'-'` removal line matches `orig_lines` verbatim (raising `ValueError` on context drift!) and apply insertions returning patched `list[str]`.",
        "apply_unified_hunks",
        "O(N + D) time and O(N) space",
        ["cli", "unified-diff", "patch-applier"],
        [
            "assert apply_unified_hunks(['a','b','c'], ['@@ -1,3 +1,3 @@', ' a', '-b', '+B', ' c']) == ['a','B','c']",
            "assert apply_unified_hunks(['x','y'], ['@@ -2,1 +2,2 @@', ' y', '+z']) == ['x','y','z']",
            "assert apply_unified_hunks(['a'], []) == ['a']",
            "ok = False\ntry:\n    apply_unified_hunks(['a','X'], ['@@ -1,2 +1,2 @@', ' a', '-b', '+c'])\nexcept ValueError:\n    ok = True\nassert ok",
            "assert apply_unified_hunks([], ['@@ -0,0 +1,2 @@', '+hello', '+world']) == ['hello', 'world']",
        ],
        (
            "1. Parse `'@@ -old_start...'` header converting 1-based `old_start` (`0` when `old_count == 0`) to 0-based `idx`.\n"
            "2. Patch safety invariant: copy untouched prefix `orig_lines[cursor:idx]`, then verify EVERY `' '` context and `'-'` delete line matches `orig_lines[cursor]` verbatim before advancing `cursor`!\n"
            "3. Append remaining tail `orig_lines[cursor:]` after the final hunk.\n"
            "4. Complexity: O(N + D) time and O(N) space."
        ),
        (
            "import re\nfrom typing import List\n\n\n"
            "def apply_unified_hunks(orig_lines: List[str], diff_lines: List[str]) -> List[str]:\n"
            '    """Apply unified diff hunks strictly verifying every context and deletion line."""\n'
            "    if not diff_lines:\n"
            "        return list(orig_lines)\n"
            "    out: List[str] = []\n"
            "    cursor = 0\n"
            "    i = 0\n"
            "    hdr_re = re.compile(r'^@@ -(\\d+)(?:,(\\d+))? \\+(\\d+)(?:,(\\d+))? @@')\n"
            "    while i < len(diff_lines):\n"
            "        m = hdr_re.match(diff_lines[i])\n"
            "        if not m:\n"
            "            i += 1\n"
            "            continue\n"
            "        old_start = int(m.group(1))\n"
            "        old_cnt = int(m.group(2)) if m.group(2) is not None else 1\n"
            "        target = 0 if old_cnt == 0 else max(0, old_start - 1)\n"
            "        if target < cursor:\n"
            "            raise ValueError('overlapping hunk')\n"
            "        out.extend(orig_lines[cursor:target])\n"
            "        cursor = target\n"
            "        i += 1\n"
            "        while i < len(diff_lines) and not diff_lines[i].startswith('@@ '):\n"
            "            line = diff_lines[i]\n"
            "            tag, body = line[0], line[1:]\n"
            "            if tag == ' ':\n"
            "                if cursor >= len(orig_lines) or orig_lines[cursor] != body:\n"
            "                    raise ValueError(f'context mismatch at {cursor}')\n"
            "                out.append(body)\n"
            "                cursor += 1\n"
            "            elif tag == '-':\n"
            "                if cursor >= len(orig_lines) or orig_lines[cursor] != body:\n"
            "                    raise ValueError(f'delete mismatch at {cursor}')\n"
            "                cursor += 1\n"
            "            elif tag == '+':\n"
            "                out.append(body)\n"
            "            i += 1\n"
            "    out.extend(orig_lines[cursor:])\n"
            "    return out\n"
        ),
    ),
    _mk_w2(
        "cli_shell_quote_pipeline_tokenizer",
        "cli_automation",
        "medium",
        "POSIX Shell Lexer Preserving Quotes, Escapes, Pipes (`|`) & Redirections (`>`, `>>`)",
        "Tokenize shell command line supporting single quotes (literal), double quotes (supporting `\\\"` / `\\\\`), unquoted `\\x` escapes, and operators `|`, `>>`, `>`, `<`, `;`, `&&`, raising `ValueError` on unclosed quotes.",
        "tokenize_shell_cmd",
        "O(L) single-pass state machine",
        ["cli", "shell-lexer", "quotes"],
        [
            "assert tokenize_shell_cmd(\"grep 'foo bar' file.txt | wc -l >> out.log\") == ['grep', 'foo bar', 'file.txt', '|', 'wc', '-l', '>>', 'out.log']",
            "assert tokenize_shell_cmd('echo \"a\\\\\"b\"') == ['echo', 'a\"b']",
            "assert tokenize_shell_cmd('   ') == []",
            "assert tokenize_shell_cmd('a&&b;c') == ['a', '&&', 'b', ';', 'c']",
            "ok = False\ntry:\n    tokenize_shell_cmd(\"echo 'unterminated\")\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Track `in_sq`, `in_dq`, current token buffer `cur`, and `has_tok` boolean (so explicit empty quotes `''` still emit an empty string token `''`!).\n"
            "2. Quote-mode invariant: single quotes treat every char including `'\\\\'` literally; double quotes interpret `'\\\\\"'` and `'\\\\\\\\'` escapes; outside quotes whitespace and operators (`>>`, `&&`, `|`, `>`, `<`, `;`) flush current token!\n"
            "3. Fail loudly if `in_sq` or `in_dq` remains open at EOF.\n"
            "4. Complexity: O(L) single pass and O(L) output space."
        ),
        (
            "from typing import List\n\n\n"
            "def tokenize_shell_cmd(cmd: str) -> List[str]:\n"
            '    """Tokenize POSIX shell line handling single/double quotes, escapes, and operators."""\n'
            "    tokens: List[str] = []\n"
            "    cur: List[str] = []\n"
            "    has_tok = False\n"
            "    in_sq = in_dq = False\n"
            "    i, n = 0, len(cmd)\n"
            "    def flush() -> None:\n"
            "        nonlocal has_tok\n"
            "        if has_tok:\n"
            "            tokens.append(''.join(cur))\n"
            "            cur.clear()\n"
            "            has_tok = False\n"
            "    while i < n:\n"
            "        c = cmd[i]\n"
            "        if in_sq:\n"
            "            if c == \"'\":\n"
            "                in_sq = False\n"
            "            else:\n"
            "                cur.append(c)\n"
            "            i += 1\n"
            "        elif in_dq:\n"
            "            if c == '\"':\n"
            "                in_dq = False\n"
            "                i += 1\n"
            "            elif c == '\\\\' and i + 1 < n and cmd[i + 1] in ('\"', '\\\\', '$', '`'):\n"
            "                cur.append(cmd[i + 1])\n"
            "                i += 2\n"
            "            else:\n"
            "                cur.append(c)\n"
            "                i += 1\n"
            "        elif c.isspace():\n"
            "            flush()\n"
            "            i += 1\n"
            "        elif c == \"'\":\n"
            "            in_sq = True\n"
            "            has_tok = True\n"
            "            i += 1\n"
            "        elif c == '\"':\n"
            "            in_dq = True\n"
            "            has_tok = True\n"
            "            i += 1\n"
            "        elif c == '\\\\' and i + 1 < n:\n"
            "            cur.append(cmd[i + 1])\n"
            "            has_tok = True\n"
            "            i += 2\n"
            "        elif cmd[i:i + 2] in ('>>', '&&', '||'):\n"
            "            flush()\n"
            "            tokens.append(cmd[i:i + 2])\n"
            "            i += 2\n"
            "        elif c in '|><;':\n"
            "            flush()\n"
            "            tokens.append(c)\n"
            "            i += 1\n"
            "        else:\n"
            "            cur.append(c)\n"
            "            has_tok = True\n"
            "            i += 1\n"
            "    if in_sq or in_dq:\n"
            "        raise ValueError('unclosed quote')\n"
            "    flush()\n"
            "    return tokens\n"
        ),
    ),
    _mk_w2(
        "rca_percentile_latency_summary",
        "performance_rca",
        "easy",
        "Exact Nearest-Rank Latency Percentiles (`P50`, `P90`, `P95`, `P99`, `Max`) & Outlier Rate",
        "Given latency samples `latencies_ms: list[float]` and SLA threshold `slo_ms: float`, compute `{'count', 'p50', 'p90', 'p95', 'p99', 'max', 'slo_breach_rate'}` using nearest-rank indexing `sorted_vals[ceil(p * N) - 1]`.",
        "summarize_latencies",
        "O(N log N) time and O(N) space",
        ["performance", "rca", "percentiles", "slo"],
        [
            "res = summarize_latencies([float(i) for i in range(1, 101)], 95.0); assert res == {'count': 100, 'p50': 50.0, 'p90': 90.0, 'p95': 95.0, 'p99': 99.0, 'max': 100.0, 'slo_breach_rate': 0.05}",
            "res = summarize_latencies([12.5], 10.0); assert res['p50'] == 12.5 and res['p99'] == 12.5 and res['slo_breach_rate'] == 1.0",
            "assert summarize_latencies([], 50.0) == {'count': 0, 'p50': 0.0, 'p90': 0.0, 'p95': 0.0, 'p99': 0.0, 'max': 0.0, 'slo_breach_rate': 0.0}",
            "res = summarize_latencies([10.0, 20.0], 20.0); assert res['slo_breach_rate'] == 0.0",
            "res = summarize_latencies([5.0, 100.0, 10.0, 20.0], 50.0); assert res['p50'] == 10.0 and res['max'] == 100.0",
        ],
        (
            "1. Sort samples once ascending (`s = sorted(latencies_ms)`).\n"
            "2. Nearest-rank invariant: `pct(p)` picks `s[min(n - 1, max(0, math.ceil(p * n) - 1))]`, guaranteeing percentiles always correspond to real observed sample values without linear interpolation artifacts!\n"
            "3. Count breaches strictly `> slo_ms` divided by `len(s)`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\nfrom typing import Dict, List\n\n\n"
            "def summarize_latencies(latencies_ms: List[float], slo_ms: float) -> Dict[str, float | int]:\n"
            '    """Compute nearest-rank P50/P90/P95/P99 latency summary and SLA breach rate."""\n'
            "    n = len(latencies_ms)\n"
            "    if n == 0:\n"
            "        return {'count': 0, 'p50': 0.0, 'p90': 0.0, 'p95': 0.0, 'p99': 0.0, 'max': 0.0, 'slo_breach_rate': 0.0}\n"
            "    s = sorted(latencies_ms)\n"
            "    def q(p: float) -> float:\n"
            "        return float(s[min(n - 1, max(0, math.ceil(p * n) - 1))])\n"
            "    breaches = sum(1 for x in s if x > slo_ms)\n"
            "    return {\n"
            "        'count': n,\n"
            "        'p50': q(0.50),\n"
            "        'p90': q(0.90),\n"
            "        'p95': q(0.95),\n"
            "        'p99': q(0.99),\n"
            "        'max': float(s[-1]),\n"
            "        'slo_breach_rate': round(breaches / n, 6),\n"
            "    }\n"
        ),
    ),
]
