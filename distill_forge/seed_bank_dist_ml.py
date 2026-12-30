"""Curated Distributed Systems & ML/Numerical Computing CoT seed tasks (pure Python stdlib)."""

from __future__ import annotations

from typing import Any


def _mk_dm(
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


DIST_ML_SEEDS: list[dict[str, Any]] = [
    # ==================== DISTRIBUTED SYSTEMS ====================
    _mk_dm(
        "dist_consistent_hashing_vnodes",
        "distributed_systems",
        "hard",
        "Consistent Hashing Ring with Virtual Nodes & Minimal Key Movement",
        "Implement `ConsistentHashRing(nodes, vnodes=10)` supporting `add_node(node)`, `remove_node(node)`, and `get_node(key) -> str | None` using SHA-256 64-bit positions sorted on a ring and `bisect_right` wraparound.",
        "ConsistentHashRing",
        "O(V log(N*V)) add/remove, O(log(N*V)) lookup",
        ["distributed", "consistent-hashing", "sharding"],
        [
            "r = ConsistentHashRing(['n1', 'n2', 'n3'], vnodes=16); assert r.get_node('user:42') in {'n1','n2','n3'}",
            "r = ConsistentHashRing(['a', 'b'], vnodes=20); k = [r.get_node(f'k{i}') for i in range(40)]; r.add_node('c'); moved = sum(1 for i in range(40) if r.get_node(f'k{i}') != k[i]); assert 0 < moved < 40",
            "r = ConsistentHashRing(['a', 'b'], vnodes=8); r.remove_node('a'); assert all(r.get_node(f'x{i}') == 'b' for i in range(10))",
            "r = ConsistentHashRing([]); assert r.get_node('abc') is None",
        ],
        (
            "1. Invariant: map each physical node to `vnodes` distinct 64-bit SHA-256 hashes `(pos, node_id)` sorted lexicographically in parallel `positions` and `owners` lists.\n"
            "2. Route `key` via `bisect_left(positions, h(key)) % len(positions)` so wraparound at 2^64 seamlessly lands on the smallest ring point!\n"
            "3. Edge cases: empty ring returns `None`, duplicate `add_node` is idempotent, `remove_node` cleanly purges all vnodes of that host.\n"
            "4. Complexity: O(V log(NV)) add/remove and O(log(NV)) lookup time, O(NV) space."
        ),
        (
            "import bisect\nimport hashlib\nfrom typing import List, Optional, Sequence, Tuple\n\n\n"
            "class ConsistentHashRing:\n"
            '    """Consistent hash ring with virtual nodes backed by sorted SHA-256 64-bit keys."""\n\n'
            "    def __init__(self, nodes: Sequence[str] = (), vnodes: int = 16) -> None:\n"
            "        self.vnodes = max(1, vnodes)\n"
            "        self._ring: List[Tuple[int, str]] = []\n"
            "        self._positions: List[int] = []\n"
            "        self._nodes: set[str] = set()\n"
            "        for n in nodes:\n"
            "            self.add_node(n)\n\n"
            "    @staticmethod\n"
            "    def _hash(val: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(val.encode('utf-8')).digest()[:8], 'big')\n\n"
            "    def add_node(self, node: str) -> None:\n"
            "        if node in self._nodes:\n"
            "            return\n"
            "        self._nodes.add(node)\n"
            "        for v in range(self.vnodes):\n"
            "            self._ring.append((self._hash(f'{node}#{v}'), node))\n"
            "        self._ring.sort(key=lambda x: x[0])\n"
            "        self._positions = [p for p, _ in self._ring]\n\n"
            "    def remove_node(self, node: str) -> None:\n"
            "        if node not in self._nodes:\n"
            "            return\n"
            "        self._nodes.remove(node)\n"
            "        self._ring = [(p, n) for p, n in self._ring if n != node]\n"
            "        self._positions = [p for p, _ in self._ring]\n\n"
            "    def get_node(self, key: str) -> Optional[str]:\n"
            "        if not self._ring:\n"
            "            return None\n"
            "        idx = bisect.bisect_left(self._positions, self._hash(key))\n"
            "        if idx == len(self._ring):\n"
            "            idx = 0\n"
            "        return self._ring[idx][1]\n"
        ),
    ),
    _mk_dm(
        "dist_rendezvous_hrw_hashing",
        "distributed_systems",
        "medium",
        "Rendezvous (Highest Random Weight) Weighted Key Placement",
        "Implement `hrw_select(key: str, nodes: dict[str, float], k: int = 1) -> list[str]` computing deterministic weighted HRW scores `score = -weight / ln(u)` (where `u in (0, 1)` comes from SHA-256 of `key:node`) so removing/adding a node only moves keys proportional to capacity without a ring.",
        "hrw_select",
        "O(N log N) time and O(N) space",
        ["distributed", "hrw", "rendezvous-hashing"],
        [
            "res = hrw_select('obj-1', {'a': 1.0, 'b': 1.0, 'c': 1.0}, k=2); assert len(res) == 2 and len(set(res)) == 2",
            "assert hrw_select('obj-1', {}, k=2) == []",
            "a = hrw_select('obj-9', {'n1': 1.0, 'n2': 1.0, 'n3': 1.0}, k=1)[0]; b = hrw_select('obj-9', {'n1': 1.0, 'n2': 1.0, 'n3': 1.0}, k=1)[0]; assert a == b",
            "heavy = sum(1 for i in range(200) if hrw_select(f'k{i}', {'small': 1.0, 'big': 9.0})[0] == 'big'); assert heavy > 140",
        ],
        (
            "1. Map `(key, node)` to uniform `u in (0, 1)` via SHA-256 (`(int64 + 0.5) / 2^64` avoids `log(0)`).\n"
            "2. Weighted HRW invariant: `-weight / math.log(u)` (or equivalently `u ** (1/weight)`) yields selection probability strictly proportional to `weight` while preserving minimal disruption under node churn!\n"
            "3. Edge cases: zero/negative weights are skipped, empty `nodes` or `k <= 0` returns `[]`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import hashlib\nimport math\nfrom typing import Dict, List\n\n\n"
            "def hrw_select(key: str, nodes: Dict[str, float], k: int = 1) -> List[str]:\n"
            '    """Select top-k nodes via weighted Rendezvous (Highest Random Weight) hashing."""\n'
            "    if k <= 0 or not nodes:\n"
            "        return []\n"
            "    scored = []\n"
            "    denom = float(1 << 64)\n"
            "    for node, weight in nodes.items():\n"
            "        if weight <= 0:\n"
            "            continue\n"
            "        digest = hashlib.sha256(f'{key}:{node}'.encode('utf-8')).digest()[:8]\n"
            "        u = (int.from_bytes(digest, 'big') + 0.5) / denom\n"
            "        score = weight / (-math.log(u))\n"
            "        scored.append((score, node))\n"
            "    scored.sort(key=lambda x: (-x[0], x[1]))\n"
            "    return [n for _, n in scored[:k]]\n"
        ),
    ),
    _mk_dm(
        "dist_raft_log_append_entries",
        "distributed_systems",
        "hard",
        "Raft `AppendEntries` Log Consistency, Conflict Truncation & Commit Advance",
        "Implement Raft follower `raft_append_entries(state, term, prev_idx, prev_term, entries, leader_commit)` where `state = {'term': int, 'log': list[tuple[int, str]], 'commit_idx': int}` (1-indexed logs via 0-based list offset `idx - 1`). Reject stale terms, verify `prev_idx`/`prev_term`, truncate conflicting suffixes, append new entries, and advance `commit_idx` up to `min(leader_commit, len(log))`. Return `(updated_state, success)`.",
        "raft_append_entries",
        "O(M + K) time and O(N) space",
        ["distributed", "raft", "consensus"],
        [
            "st = {'term': 1, 'log': [(1, 'x=1')], 'commit_idx': 0}; ns, ok = raft_append_entries(st, 2, 1, 1, [(2, 'y=2')], 2); assert ok and ns['term'] == 2 and ns['commit_idx'] == 2 and len(ns['log']) == 2",
            "st = {'term': 3, 'log': [(1, 'a')], 'commit_idx': 1}; _, ok = raft_append_entries(st, 2, 1, 1, [], 1); assert not ok",
            "st = {'term': 2, 'log': [(1, 'a'), (1, 'bad')], 'commit_idx': 1}; ns, ok = raft_append_entries(st, 2, 1, 1, [(2, 'good')], 2); assert ok and ns['log'] == [(1, 'a'), (2, 'good')]",
            "st = {'term': 2, 'log': [(1, 'a')], 'commit_idx': 0}; _, ok = raft_append_entries(st, 2, 2, 1, [(2, 'b')], 0); assert not ok",
        ],
        (
            "1. Raft safety invariant: never mutate `state` in place; reject immediately if `term < state['term']`.\n"
            "2. Check `prev_idx`: if `prev_idx > 0`, follower MUST contain entry at `prev_idx - 1` with `log[prev_idx - 1][0] == prev_term`! Otherwise return `(updated_term_state, False)`.\n"
            "3. On conflict at offset `i`, slice off divergent suffix `log[:idx]` before appending remaining entries, then advance `commit_idx = max(commit_idx, min(leader_commit, len(log)))`.\n"
            "4. Edge cases: `prev_idx == 0` heartbeat, idempotent duplicate entries, leader commit beyond log end.\n"
            "5. Complexity: O(|entries|) time and O(|log|) copied state space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def raft_append_entries(\n"
            "    state: Dict[str, Any],\n"
            "    term: int,\n"
            "    prev_idx: int,\n"
            "    prev_term: int,\n"
            "    entries: List[Tuple[int, str]],\n"
            "    leader_commit: int,\n"
            ") -> Tuple[Dict[str, Any], bool]:\n"
            '    """Pure Raft AppendEntries follower handler enforcing log matching property."""\n'
            "    cur_term = int(state['term'])\n"
            "    log = list(state['log'])\n"
            "    commit_idx = int(state['commit_idx'])\n"
            "    if term < cur_term:\n"
            "        return {'term': cur_term, 'log': log, 'commit_idx': commit_idx}, False\n"
            "    cur_term = term\n"
            "    if prev_idx > 0:\n"
            "        if prev_idx > len(log) or log[prev_idx - 1][0] != prev_term:\n"
            "            return {'term': cur_term, 'log': log, 'commit_idx': commit_idx}, False\n"
            "    for i, ent in enumerate(entries):\n"
            "        pos = prev_idx + i\n"
            "        if pos < len(log):\n"
            "            if log[pos][0] != ent[0] or log[pos][1] != ent[1]:\n"
            "                log = log[:pos]\n"
            "                log.extend(entries[i:])\n"
            "                break\n"
            "        else:\n"
            "            log.extend(entries[i:])\n"
            "            break\n"
            "    if leader_commit > commit_idx:\n"
            "        commit_idx = min(leader_commit, len(log))\n"
            "    return {'term': cur_term, 'log': log, 'commit_idx': commit_idx}, True\n"
        ),
    ),
    _mk_dm(
        "dist_raft_request_vote_safety",
        "distributed_systems",
        "medium",
        "Raft `RequestVote` Up-to-Date Log & Single-Vote-Per-Term Gate",
        "Implement `raft_request_vote(voter_state, cand_term, cand_id, last_log_idx, last_log_term)` enforcing term update (`voted_for` reset on newer term), single vote per term, and Raft's log freshness rule `(last_log_term > my_last_term) or (same and last_log_idx >= my_last_idx)`.",
        "raft_request_vote",
        "O(1) time and O(1) space",
        ["distributed", "raft", "leader-election"],
        [
            "st = {'term': 1, 'voted_for': None, 'last_log_idx': 2, 'last_log_term': 1}; ns, g = raft_request_vote(st, 2, 'n2', 2, 1); assert g and ns['voted_for'] == 'n2' and ns['term'] == 2",
            "st = {'term': 2, 'voted_for': 'n1', 'last_log_idx': 2, 'last_log_term': 1}; _, g = raft_request_vote(st, 2, 'n2', 5, 2); assert not g",
            "st = {'term': 2, 'voted_for': None, 'last_log_idx': 3, 'last_log_term': 2}; _, g = raft_request_vote(st, 3, 'n2', 10, 1); assert not g",
            "st = {'term': 2, 'voted_for': 'n2', 'last_log_idx': 2, 'last_log_term': 1}; _, g = raft_request_vote(st, 2, 'n2', 2, 1); assert g",
        ],
        (
            "1. Invariant: if `cand_term < voter_term`, reject immediately; if `cand_term > voter_term`, step down (`term = cand_term`, `voted_for = None`).\n"
            "2. Grant vote ONLY if `(voted_for is None or voted_for == cand_id)` AND candidate log is at least as up-to-date as voter's `(last_log_term, last_log_idx)` tuple!\n"
            "3. Edge cases: idempotent retry by the same `cand_id` in the same term, stale higher-length log from lower term rejected.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def raft_request_vote(\n"
            "    voter_state: Dict[str, Any],\n"
            "    cand_term: int,\n"
            "    cand_id: str,\n"
            "    last_log_idx: int,\n"
            "    last_log_term: int,\n"
            ") -> Tuple[Dict[str, Any], bool]:\n"
            '    """Evaluate Raft RequestVote RPC enforcing term monotonicity and log freshness."""\n'
            "    term = int(voter_state['term'])\n"
            "    voted_for = voter_state['voted_for']\n"
            "    my_idx = int(voter_state['last_log_idx'])\n"
            "    my_term = int(voter_state['last_log_term'])\n"
            "    if cand_term < term:\n"
            "        return dict(voter_state), False\n"
            "    if cand_term > term:\n"
            "        term = cand_term\n"
            "        voted_for = None\n"
            "    up_to_date = (last_log_term, last_log_idx) >= (my_term, my_idx)\n"
            "    can_vote = voted_for is None or voted_for == cand_id\n"
            "    if can_vote and up_to_date:\n"
            "        voted_for = cand_id\n"
            "        granted = True\n"
            "    else:\n"
            "        granted = False\n"
            "    return {'term': term, 'voted_for': voted_for, 'last_log_idx': my_idx, 'last_log_term': my_term}, granted\n"
        ),
    ),
    _mk_dm(
        "dist_token_bucket_rate_limiter",
        "distributed_systems",
        "medium",
        "Token Bucket Rate Limiter with Fractional Refill & Burst Cap",
        "Implement `TokenBucket(capacity: float, refill_per_sec: float)` with `allow(now_sec: float, tokens: float = 1.0) -> bool`, lazily refilling elapsed tokens capped at `capacity` and rejecting backward timestamps cleanly.",
        "TokenBucket",
        "O(1) time and O(1) space",
        ["distributed", "rate-limiter", "token-bucket"],
        [
            "tb = TokenBucket(5.0, 2.0); assert all(tb.allow(0.0) for _ in range(5)) and not tb.allow(0.0)",
            "tb = TokenBucket(5.0, 2.0); assert all(tb.allow(0.0) for _ in range(5)); assert tb.allow(0.6) and not tb.allow(0.6)",
            "tb = TokenBucket(3.0, 1.0); assert tb.allow(10.0, 3.0) and not tb.allow(5.0, 1.0)",
            "tb = TokenBucket(4.0, 1.0); assert not tb.allow(0.0, 5.0)",
        ],
        (
            "1. State invariant: maintain `tokens = capacity` and `last_ts` initialized on first call or creation (`None`).\n"
            "2. On each `allow(now_sec, cost)`, compute `dt = max(0.0, now_sec - last_ts)`, replenish `min(capacity, tokens + dt * refill_per_sec)` when `now_sec >= last_ts`, then consume `cost` iff `tokens + 1e-12 >= cost`!\n"
            "3. Edge cases: zero/negative request > capacity fails without depleting tokens, monotonic clock clamping avoids clock skew inflation.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "class TokenBucket:\n"
            '    """Deterministic token-bucket rate limiter supporting burst capacity and fractional refill."""\n\n'
            "    def __init__(self, capacity: float, refill_per_sec: float) -> None:\n"
            "        self.capacity = float(capacity)\n"
            "        self.refill_per_sec = float(refill_per_sec)\n"
            "        self.tokens = float(capacity)\n"
            "        self._last_ts: Optional[float] = None\n\n"
            "    def allow(self, now_sec: float, tokens: float = 1.0) -> bool:\n"
            "        if tokens < 0 or tokens > self.capacity:\n"
            "            return False\n"
            "        if self._last_ts is None:\n"
            "            self._last_ts = now_sec\n"
            "        elif now_sec > self._last_ts:\n"
            "            self.tokens = min(self.capacity, self.tokens + (now_sec - self._last_ts) * self.refill_per_sec)\n"
            "            self._last_ts = now_sec\n"
            "        if self.tokens + 1e-12 >= tokens:\n"
            "            self.tokens = max(0.0, self.tokens - tokens)\n"
            "            return True\n"
            "        return False\n"
        ),
    ),
    _mk_dm(
        "dist_sliding_window_log_limiter",
        "distributed_systems",
        "medium",
        "Sliding Window Log Per-Tenant Rate Limiter",
        "Implement `SlidingWindowLimiter(limit: int, window_sec: float)` with `allow(key: str, now_sec: float) -> bool` keeping per-key timestamp deques, evicting entries `<= now_sec - window_sec` before enforcing `len(dq) < limit`.",
        "SlidingWindowLimiter",
        "O(1) amortized time and O(K * limit) space",
        ["distributed", "rate-limiter", "sliding-window"],
        [
            "sw = SlidingWindowLimiter(2, 10.0); assert sw.allow('u1', 1.0) and sw.allow('u1', 5.0) and not sw.allow('u1', 9.0)",
            "sw = SlidingWindowLimiter(2, 10.0); assert sw.allow('u1', 1.0) and sw.allow('u1', 5.0) and sw.allow('u1', 11.0)",
            "sw = SlidingWindowLimiter(1, 5.0); assert sw.allow('a', 0.0) and sw.allow('b', 0.0)",
            "sw = SlidingWindowLimiter(0, 5.0); assert not sw.allow('a', 1.0)",
        ],
        (
            "1. Maintain `collections.deque[float]` per tenant `key` storing exact accepted timestamps.\n"
            "2. Sliding invariant: on `allow(key, now_sec)`, pop timestamps from the left while `dq[0] <= now_sec - window_sec`, then admit and append iff `len(dq) < limit`!\n"
            "3. Edge cases: `limit <= 0` rejects all traffic, independent tenant isolation, exact boundary expiration `now_sec - window_sec`.\n"
            "4. Complexity: O(1) amortized time per call and O(tenants * limit) space."
        ),
        (
            "from collections import defaultdict, deque\nfrom typing import DefaultDict, Deque\n\n\n"
            "class SlidingWindowLimiter:\n"
            '    """Exact sliding-window-log rate limiter per key using FIFO timestamp deques."""\n\n'
            "    def __init__(self, limit: int, window_sec: float) -> None:\n"
            "        self.limit = int(limit)\n"
            "        self.window_sec = float(window_sec)\n"
            "        self._logs: DefaultDict[str, Deque[float]] = defaultdict(deque)\n\n"
            "    def allow(self, key: str, now_sec: float) -> bool:\n"
            "        if self.limit <= 0:\n"
            "            return False\n"
            "        dq = self._logs[key]\n"
            "        cutoff = now_sec - self.window_sec\n"
            "        while dq and dq[0] <= cutoff:\n"
            "            dq.popleft()\n"
            "        if len(dq) < self.limit:\n"
            "            dq.append(now_sec)\n"
            "            return True\n"
            "        return False\n"
        ),
    ),
    _mk_dm(
        "dist_leaky_bucket_shaper",
        "distributed_systems",
        "medium",
        "Leaky Bucket Traffic Shaper with Constant Drain & Queue Cap",
        "Implement `LeakyBucket(capacity: float, leak_per_sec: float)` with `admit(now_sec: float, units: float = 1.0) -> tuple[bool, float]` draining accumulated water since last timestamp and accepting new packets iff `water + units <= capacity`, returning `(accepted, current_water)`.",
        "LeakyBucket",
        "O(1) time and O(1) space",
        ["distributed", "rate-limiter", "leaky-bucket"],
        [
            "lb = LeakyBucket(5.0, 2.0); assert lb.admit(0.0, 3.0) == (True, 3.0) and lb.admit(0.0, 2.0) == (True, 5.0)",
            "lb = LeakyBucket(5.0, 2.0); lb.admit(0.0, 5.0); assert lb.admit(0.0, 0.1)[0] is False",
            "lb = LeakyBucket(5.0, 2.0); lb.admit(0.0, 4.0); assert lb.admit(1.0, 2.0) == (True, 4.0)",
            "lb = LeakyBucket(5.0, 2.0); lb.admit(0.0, 2.0); assert lb.admit(10.0, 1.0) == (True, 1.0)",
        ],
        (
            "1. Invariant: model queued backlog `water` draining continuously at `leak_per_sec`: `water = max(0.0, water - max(0.0, now - last) * leak_per_sec)`.\n"
            "2. Unlike token bucket (which starts full and allows bursts on idle), leaky bucket starts empty (`water = 0.0`) and bounds steady queue depth <= `capacity`!\n"
            "3. Edge cases: negative units rejected, clock regression does not un-leak water, empty bucket clamps at `0.0`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "class LeakyBucket:\n"
            '    """Constant-rate leaky-bucket traffic shaper returning admission status and queue depth."""\n\n'
            "    def __init__(self, capacity: float, leak_per_sec: float) -> None:\n"
            "        self.capacity = float(capacity)\n"
            "        self.leak_per_sec = float(leak_per_sec)\n"
            "        self.water = 0.0\n"
            "        self._last_ts: Optional[float] = None\n\n"
            "    def admit(self, now_sec: float, units: float = 1.0) -> Tuple[bool, float]:\n"
            "        if units < 0:\n"
            "            return False, self.water\n"
            "        if self._last_ts is None:\n"
            "            self._last_ts = now_sec\n"
            "        elif now_sec > self._last_ts:\n"
            "            self.water = max(0.0, self.water - (now_sec - self._last_ts) * self.leak_per_sec)\n"
            "            self._last_ts = now_sec\n"
            "        if self.water + units <= self.capacity + 1e-12:\n"
            "            self.water = min(self.capacity, self.water + units)\n"
            "            return True, round(self.water, 9)\n"
            "        return False, round(self.water, 9)\n"
        ),
    ),
    _mk_dm(
        "dist_bloom_filter_double_hash",
        "distributed_systems",
        "medium",
        "Bloom Filter with Optimal Sizing & Kirsch-Mitzenmacher Double Hashing",
        "Implement `BloomFilter(expected_items: int, fp_rate: float)` automatically computing `m` bits and `k` hash probes, using two 64-bit halves of SHA-256 `(h1 + i * h2) % m` for `add(item)` and `might_contain(item)`.",
        "BloomFilter",
        "O(k) per add/query and O(m/8) bitset space",
        ["distributed", "bloom-filter", "probabilistic"],
        [
            "bf = BloomFilter(100, 0.01); [bf.add(f'item-{i}') for i in range(100)]; assert all(bf.might_contain(f'item-{i}') for i in range(100))",
            "bf = BloomFilter(100, 0.01); [bf.add(f'k{i}') for i in range(100)]; fps = sum(1 for i in range(200) if bf.might_contain(f'miss-{i}')); assert fps < 10",
            "bf = BloomFilter(10, 0.05); assert not bf.might_contain('never-added')",
            "bf = BloomFilter(50, 0.01); assert bf.num_bits >= 50 and bf.num_hashes >= 1",
        ],
        (
            "1. Optimal sizing formulas: `m = ceil(-(n * ln(p)) / (ln(2)^2))` bits and `k = max(1, round((m / n) * ln(2)))` probes.\n"
            "2. Double-hashing invariant: extract `h1, h2` from 16 bytes of SHA-256 (forcing `h2 |= 1`) so probe `i` sets bit `(h1 + i * h2) % m` — zero false negatives guaranteed!\n"
            "3. Store compact bits inside a `bytearray((m + 7) // 8)`.\n"
            "4. Complexity: O(k) time per add/query and O(m) bit space."
        ),
        (
            "import hashlib\nimport math\nfrom typing import Tuple\n\n\n"
            "class BloomFilter:\n"
            '    """Space-efficient Bloom filter using double-hashing over SHA-256."""\n\n'
            "    def __init__(self, expected_items: int, fp_rate: float = 0.01) -> None:\n"
            "        n = max(1, expected_items)\n"
            "        p = min(max(fp_rate, 1e-6), 0.5)\n"
            "        m = max(8, math.ceil(-(n * math.log(p)) / (math.log(2.0) ** 2)))\n"
            "        k = max(1, round((m / n) * math.log(2.0)))\n"
            "        self.num_bits = m\n"
            "        self.num_hashes = k\n"
            "        self._buf = bytearray((m + 7) // 8)\n\n"
            "    def _hashes(self, item: str) -> Tuple[int, int]:\n"
            "        d = hashlib.sha256(item.encode('utf-8')).digest()\n"
            "        h1 = int.from_bytes(d[:8], 'big')\n"
            "        h2 = int.from_bytes(d[8:16], 'big') | 1\n"
            "        return h1, h2\n\n"
            "    def add(self, item: str) -> None:\n"
            "        h1, h2 = self._hashes(item)\n"
            "        for i in range(self.num_hashes):\n"
            "            bit = (h1 + i * h2) % self.num_bits\n"
            "            self._buf[bit >> 3] |= 1 << (bit & 7)\n\n"
            "    def might_contain(self, item: str) -> bool:\n"
            "        h1, h2 = self._hashes(item)\n"
            "        for i in range(self.num_hashes):\n"
            "            bit = (h1 + i * h2) % self.num_bits\n"
            "            if not (self._buf[bit >> 3] & (1 << (bit & 7))):\n"
            "                return False\n"
            "        return True\n"
        ),
    ),
    _mk_dm(
        "dist_hyperloglog_cardinality",
        "distributed_systems",
        "hard",
        "HyperLogLog Streaming Distinct-Count Estimator with Small-Range Correction",
        "Implement `HyperLogLog(p: int = 10)` (`m = 2^p` registers) with `add(item)`, `merge(other)`, and `estimate() -> float` using SHA-256 64-bit hashes, `p`-bit bucket index + leading-zeros rank of remaining `64-p` bits, and harmonic-mean linear-counting correction.",
        "HyperLogLog",
        "O(1) add, O(2^p) merge and estimate",
        ["distributed", "hyperloglog", "streaming", "cardinality"],
        [
            "h = HyperLogLog(10); [h.add(f'u{i}') for i in range(5000)]; est = h.estimate(); assert 4500 <= est <= 5500",
            "h = HyperLogLog(10); [h.add('same') for _ in range(1000)]; assert 0.5 <= h.estimate() <= 2.0",
            "h1, h2 = HyperLogLog(8), HyperLogLog(8); [h1.add(f'a{i}') for i in range(400)]; [h2.add(f'b{i}') for i in range(400)]; h1.merge(h2); assert 650 <= h1.estimate() <= 950",
            "h = HyperLogLog(8); assert h.estimate() == 0.0",
        ],
        (
            "1. Partition 64-bit SHA-256 digest into bucket `idx = x >> (64 - p)` and tail `w = x & ((1 << (64 - p)) - 1)`, recording `rho = (64 - p) - w.bit_length() + 1` in `regs[idx] = max(...)`.\n"
            "2. Estimate invariant: compute `raw = alpha_m * m^2 / sum(2^-regs[j])`, applying Linear Counting `m * ln(m / zeros)` when `raw <= 2.5 * m` and `zeros > 0`!\n"
            "3. `merge` takes elementwise `max` across registers — associative and idempotent.\n"
            "4. Complexity: O(1) per `add`, O(m) space and O(m) per `merge`/`estimate`."
        ),
        (
            "import hashlib\nimport math\nfrom typing import List\n\n\n"
            "class HyperLogLog:\n"
            '    """HyperLogLog distinct-element estimator with mergeability and LinearCounting small-range fix."""\n\n'
            "    def __init__(self, p: int = 10) -> None:\n"
            "        self.p = max(4, min(14, p))\n"
            "        self.m = 1 << self.p\n"
            "        self.regs: List[int] = [0] * self.m\n\n"
            "    def _alpha(self) -> float:\n"
            "        if self.m == 16:\n"
            "            return 0.673\n"
            "        if self.m == 32:\n"
            "            return 0.697\n"
            "        if self.m == 64:\n"
            "            return 0.709\n"
            "        return 0.7213 / (1.0 + 1.079 / self.m)\n\n"
            "    def add(self, item: str) -> None:\n"
            "        h = int.from_bytes(hashlib.sha256(item.encode('utf-8')).digest()[:8], 'big')\n"
            "        rem = 64 - self.p\n"
            "        idx = h >> rem\n"
            "        tail = h & ((1 << rem) - 1)\n"
            "        rho = (rem + 1) if tail == 0 else (rem - tail.bit_length() + 1)\n"
            "        if rho > self.regs[idx]:\n"
            "            self.regs[idx] = rho\n\n"
            "    def merge(self, other: 'HyperLogLog') -> None:\n"
            "        if other.p != self.p:\n"
            "            raise ValueError('precision mismatch')\n"
            "        for i in range(self.m):\n"
            "            if other.regs[i] > self.regs[i]:\n"
            "                self.regs[i] = other.regs[i]\n\n"
            "    def estimate(self) -> float:\n"
            "        z_sum = sum(2.0 ** (-r) for r in self.regs)\n"
            "        raw = self._alpha() * (self.m ** 2) / z_sum\n"
            "        zeros = self.regs.count(0)\n"
            "        if raw <= 2.5 * self.m and zeros > 0:\n"
            "            return self.m * math.log(self.m / zeros)\n"
            "        return raw\n"
        ),
    ),
    _mk_dm(
        "dist_count_min_sketch",
        "distributed_systems",
        "medium",
        "Count-Min Sketch Heavy-Hitter Frequency Estimator",
        "Implement `CountMinSketch(width: int, depth: int)` using `depth` independent SHA-256 salted row hashes supporting `update(key, count=1)`, `query(key) -> int` (min across rows), and `merge(other)`.",
        "CountMinSketch",
        "O(depth) per update/query and O(depth * width) space",
        ["distributed", "count-min-sketch", "streaming"],
        [
            "cm = CountMinSketch(128, 4); cm.update('hot', 15); cm.update('cold', 2); assert cm.query('hot') >= 15 and cm.query('cold') >= 2 and cm.query('absent') <= 15",
            "a, b = CountMinSketch(64, 3), CountMinSketch(64, 3); a.update('k', 4); b.update('k', 6); a.merge(b); assert a.query('k') >= 10",
            "cm = CountMinSketch(64, 3); assert cm.query('empty') == 0",
            "cm = CountMinSketch(64, 4); [cm.update(f'x{i}', 1) for i in range(40)]; cm.update('target', 100); assert 100 <= cm.query('target') <= 115",
        ],
        (
            "1. Maintain a `depth x width` table of non-negative counters initialized to 0.\n"
            "2. Never-underestimate invariant: `update` adds `count` to all `depth` hashed columns `h(row, key) % width`, and `query` returns `min` across rows (minimizing additive collision noise).\n"
            "3. Edge cases: `merge` requires matching `(width, depth)`, zero counts stay zero.\n"
            "4. Complexity: O(depth) time per update/query and O(width * depth) space."
        ),
        (
            "import hashlib\nfrom typing import List\n\n\n"
            "class CountMinSketch:\n"
            '    """Count-Min Sketch approximate frequency counter with linear mergeability."""\n\n'
            "    def __init__(self, width: int = 128, depth: int = 4) -> None:\n"
            "        self.width = max(1, width)\n"
            "        self.depth = max(1, depth)\n"
            "        self.table: List[List[int]] = [[0] * self.width for _ in range(self.depth)]\n\n"
            "    def _col(self, row: int, key: str) -> int:\n"
            "        d = hashlib.sha256(f'{row}:{key}'.encode('utf-8')).digest()[:8]\n"
            "        return int.from_bytes(d, 'big') % self.width\n\n"
            "    def update(self, key: str, count: int = 1) -> None:\n"
            "        for r in range(self.depth):\n"
            "            self.table[r][self._col(r, key)] += count\n\n"
            "    def query(self, key: str) -> int:\n"
            "        return min(self.table[r][self._col(r, key)] for r in range(self.depth))\n\n"
            "    def merge(self, other: 'CountMinSketch') -> None:\n"
            "        if other.width != self.width or other.depth != self.depth:\n"
            "            raise ValueError('shape mismatch')\n"
            "        for r in range(self.depth):\n"
            "            for c in range(self.width):\n"
            "                self.table[r][c] += other.table[r][c]\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_lww_element_set",
        "distributed_systems",
        "medium",
        "State-Based CRDT: LWW-Element-Set with Commutative Associative Merge",
        "Implement `LWWElementSet` storing `add_map[item] = (ts, replica)` and `rem_map[item] = (ts, replica)` supporting `add`, `remove`, `contains` (present iff `add_ts > rem_ts`, tie-breaking bias toward `add` or explicit tie rule: `add >= rem`), and `merge(other)` keeping pointwise max tuples.",
        "LWWElementSet",
        "O(1) add/remove/contains and O(N) merge",
        ["distributed", "crdt", "lww-set"],
        [
            "s = LWWElementSet(); s.add('a', 1, 'r1'); s.remove('a', 2, 'r1'); assert not s.contains('a')",
            "s = LWWElementSet(); s.remove('a', 2, 'r1'); s.add('a', 3, 'r2'); assert s.contains('a')",
            "s1, s2 = LWWElementSet(), LWWElementSet(); s1.add('x', 5, 'r1'); s2.remove('x', 6, 'r2'); m1 = s1.merge(s2); m2 = s2.merge(s1); assert m1.elements() == m2.elements() == set()",
            "s = LWWElementSet(); s.add('z', 4, 'r1'); s.remove('z', 4, 'r2'); assert s.contains('z')",
        ],
        (
            "1. Store tombstones separately in `add_map` and `rem_map` mapping each element to the maximum `(timestamp, replica_id)` seen.\n"
            "2. Join-semilattice invariant: `merge` takes elementwise `max` on both maps, guaranteeing commutativity, associativity, and idempotency under arbitrary out-of-order network delivery!\n"
            "3. Membership rule: `x` is present iff `x in add_map` and (`x not in rem_map` or `add_map[x][0] >= rem_map[x][0]` — add-wins on equal timestamps).\n"
            "4. Complexity: O(1) mutations/queries and O(|V1| + |V2|) merge space/time."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n\n"
            "class LWWElementSet:\n"
            '    """Last-Write-Wins Element-Set CRDT with add-bias on equal timestamps."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.add_map: Dict[str, Tuple[int, str]] = {}\n"
            "        self.rem_map: Dict[str, Tuple[int, str]] = {}\n\n"
            "    def add(self, elem: str, ts: int, replica: str = 'r0') -> None:\n"
            "        cur = self.add_map.get(elem)\n"
            "        if cur is None or (ts, replica) > cur:\n"
            "            self.add_map[elem] = (ts, replica)\n\n"
            "    def remove(self, elem: str, ts: int, replica: str = 'r0') -> None:\n"
            "        cur = self.rem_map.get(elem)\n"
            "        if cur is None or (ts, replica) > cur:\n"
            "            self.rem_map[elem] = (ts, replica)\n\n"
            "    def contains(self, elem: str) -> bool:\n"
            "        if elem not in self.add_map:\n"
            "            return False\n"
            "        if elem not in self.rem_map:\n"
            "            return True\n"
            "        return self.add_map[elem][0] >= self.rem_map[elem][0]\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return {e for e in self.add_map if self.contains(e)}\n\n"
            "    def merge(self, other: 'LWWElementSet') -> 'LWWElementSet':\n"
            "        out = LWWElementSet()\n"
            "        for src, dst in ((self.add_map, out.add_map), (other.add_map, out.add_map)):\n"
            "            for k, v in src.items():\n"
            "                if k not in dst or v > dst[k]:\n"
            "                    dst[k] = v\n"
            "        for src, dst in ((self.rem_map, out.rem_map), (other.rem_map, out.rem_map)):\n"
            "            for k, v in src.items():\n"
            "                if k not in dst or v > dst[k]:\n"
            "                    dst[k] = v\n"
            "        return out\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_pn_counter",
        "distributed_systems",
        "easy",
        "State-Based CRDT: PN-Counter (Increment/Decrement Split Vectors)",
        "Implement `PNCounter` supporting `inc(replica, delta=1)`, `dec(replica, delta=1)`, `value() -> int`, and `merge(other)` using two monotonic `P` and `N` per-replica vector maps.",
        "PNCounter",
        "O(1) inc/dec and O(R) value/merge",
        ["distributed", "crdt", "pn-counter"],
        [
            "c = PNCounter(); c.inc('r1', 5); c.dec('r2', 2); assert c.value() == 3",
            "a, b = PNCounter(), PNCounter(); a.inc('r1', 4); b.inc('r1', 4); b.dec('r2', 1); assert a.merge(b).value() == 3",
            "a, b = PNCounter(), PNCounter(); a.inc('r1', 10); b.dec('r1', 3); assert a.merge(b).value() == b.merge(a).value() == 7",
            "assert PNCounter().value() == 0",
        ],
        (
            "1. Decompose counter into positive vector `P[replica]` and negative vector `N[replica]` so increments only grow `P` and decrements only grow `N` monotonically.\n"
            "2. CRDT semilattice invariant: `merge` takes pointwise `max` across both `P` and `N`, making duplicate/out-of-order deliveries idempotent and commutative!\n"
            "3. `value()` computes `sum(P.values()) - sum(N.values())`.\n"
            "4. Complexity: O(1) updates, O(R) merge/value across R replicas."
        ),
        (
            "from typing import Dict\n\n\n"
            "class PNCounter:\n"
            '    """State-based PN-Counter CRDT over positive and negative replica vectors."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.pos: Dict[str, int] = {}\n"
            "        self.neg: Dict[str, int] = {}\n\n"
            "    def inc(self, replica: str, delta: int = 1) -> None:\n"
            "        if delta > 0:\n"
            "            self.pos[replica] = self.pos.get(replica, 0) + delta\n\n"
            "    def dec(self, replica: str, delta: int = 1) -> None:\n"
            "        if delta > 0:\n"
            "            self.neg[replica] = self.neg.get(replica, 0) + delta\n\n"
            "    def value(self) -> int:\n"
            "        return sum(self.pos.values()) - sum(self.neg.values())\n\n"
            "    def merge(self, other: 'PNCounter') -> 'PNCounter':\n"
            "        out = PNCounter()\n"
            "        for r in set(self.pos) | set(other.pos):\n"
            "            out.pos[r] = max(self.pos.get(r, 0), other.pos.get(r, 0))\n"
            "        for r in set(self.neg) | set(other.neg):\n"
            "            out.neg[r] = max(self.neg.get(r, 0), other.neg.get(r, 0))\n"
            "        return out\n"
        ),
    ),
    _mk_dm(
        "dist_vector_clock_causality",
        "distributed_systems",
        "medium",
        "Vector Clock Partial Order Comparator (`BEFORE`, `AFTER`, `EQUAL`, `CONCURRENT`)",
        "Implement `compare_vector_clocks(a: dict[str, int], b: dict[str, int]) -> str` normalizing missing replica keys to `0` and classifying whether `a` causally precedes `b` (`'BEFORE'`), follows `b` (`'AFTER'`), equals `b` (`'EQUAL'`), or conflicts concurrently (`'CONCURRENT'`).",
        "compare_vector_clocks",
        "O(|A| + |B|) time and space",
        ["distributed", "vector-clock", "causality"],
        [
            "assert compare_vector_clocks({'n1': 1, 'n2': 2}, {'n1': 1, 'n2': 3}) == 'BEFORE'",
            "assert compare_vector_clocks({'n1': 2, 'n2': 1}, {'n1': 1, 'n2': 2}) == 'CONCURRENT'",
            "assert compare_vector_clocks({'n1': 1}, {'n1': 1, 'n2': 0}) == 'EQUAL'",
            "assert compare_vector_clocks({'n1': 3}, {'n1': 2}) == 'AFTER'",
        ],
        (
            "1. Collect union of replica keys `K = set(a) | set(b)` treating absent keys as `0`.\n"
            "2. Check `has_lt = any(a[k] < b[k])` and `has_gt = any(a[k] > b[k])` across all `k in K`.\n"
            "3. Partial-order invariant: both False -> `'EQUAL'`; both True -> `'CONCURRENT'`; only `has_lt` -> `'BEFORE'`; only `has_gt` -> `'AFTER'`!\n"
            "4. Complexity: O(|A| + |B|) time and space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def compare_vector_clocks(a: Dict[str, int], b: Dict[str, int]) -> str:\n"
            '    """Classify causal partial order between two vector clocks."""\n'
            "    has_lt = False\n"
            "    has_gt = False\n"
            "    for k in set(a) | set(b):\n"
            "        va, vb = a.get(k, 0), b.get(k, 0)\n"
            "        if va < vb:\n"
            "            has_lt = True\n"
            "        elif va > vb:\n"
            "            has_gt = True\n"
            "    if has_lt and has_gt:\n"
            "        return 'CONCURRENT'\n"
            "    if has_lt:\n"
            "        return 'BEFORE'\n"
            "    if has_gt:\n"
            "        return 'AFTER'\n"
            "    return 'EQUAL'\n"
        ),
    ),
    _mk_dm(
        "dist_circuit_breaker_fsm",
        "distributed_systems",
        "medium",
        "Three-State Circuit Breaker (`CLOSED` / `OPEN` / `HALF_OPEN`)",
        "Implement `CircuitBreaker(failure_threshold: int, recovery_timeout: float, half_open_successes: int = 1)` with `allow(now_sec: float) -> bool`, `record_success()`, and `record_failure(now_sec: float)` managing state transitions cleanly.",
        "CircuitBreaker",
        "O(1) time and O(1) space",
        ["distributed", "circuit-breaker", "resilience"],
        [
            "cb = CircuitBreaker(2, 10.0); assert cb.allow(0.0); cb.record_failure(1.0); assert cb.allow(1.5); cb.record_failure(2.0); assert cb.state == 'OPEN' and not cb.allow(5.0)",
            "cb = CircuitBreaker(2, 10.0); cb.record_failure(1.0); cb.record_failure(2.0); assert cb.allow(12.0) and cb.state == 'HALF_OPEN'",
            "cb = CircuitBreaker(2, 10.0, 2); cb.record_failure(1.0); cb.record_failure(2.0); assert cb.allow(12.0); cb.record_success(); assert cb.state == 'HALF_OPEN'; cb.record_success(); assert cb.state == 'CLOSED'",
            "cb = CircuitBreaker(2, 10.0); cb.record_failure(1.0); cb.record_failure(2.0); assert cb.allow(12.0); cb.record_failure(12.1); assert cb.state == 'OPEN' and not cb.allow(15.0)",
        ],
        (
            "1. State machine invariant: start `CLOSED`; consecutive failures >= `failure_threshold` trip to `OPEN` recording `opened_at = now_sec`.\n"
            "2. In `OPEN`, `allow(now)` rejects until `now - opened_at >= recovery_timeout`, at which point it transitions to `HALF_OPEN` and permits probe traffic.\n"
            "3. In `HALF_OPEN`, `half_open_successes` consecutive successes close the breaker; ANY failure immediately re-opens it resetting `opened_at`!\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "class CircuitBreaker:\n"
            '    """Three-state circuit breaker preventing cascading upstream failures."""\n\n'
            "    def __init__(self, failure_threshold: int, recovery_timeout: float, half_open_successes: int = 1) -> None:\n"
            "        self.failure_threshold = max(1, failure_threshold)\n"
            "        self.recovery_timeout = float(recovery_timeout)\n"
            "        self.half_open_successes = max(1, half_open_successes)\n"
            "        self.state = 'CLOSED'\n"
            "        self.failures = 0\n"
            "        self.successes = 0\n"
            "        self.opened_at = 0.0\n\n"
            "    def allow(self, now_sec: float) -> bool:\n"
            "        if self.state == 'OPEN':\n"
            "            if now_sec - self.opened_at >= self.recovery_timeout:\n"
            "                self.state = 'HALF_OPEN'\n"
            "                self.successes = 0\n"
            "                return True\n"
            "            return False\n"
            "        return True\n\n"
            "    def record_success(self) -> None:\n"
            "        if self.state == 'HALF_OPEN':\n"
            "            self.successes += 1\n"
            "            if self.successes >= self.half_open_successes:\n"
            "                self.state = 'CLOSED'\n"
            "                self.failures = 0\n"
            "                self.successes = 0\n"
            "        elif self.state == 'CLOSED':\n"
            "            self.failures = 0\n\n"
            "    def record_failure(self, now_sec: float) -> None:\n"
            "        if self.state == 'HALF_OPEN':\n"
            "            self.state = 'OPEN'\n"
            "            self.opened_at = now_sec\n"
            "            self.successes = 0\n"
            "            return\n"
            "        self.failures += 1\n"
            "        if self.failures >= self.failure_threshold:\n"
            "            self.state = 'OPEN'\n"
            "            self.opened_at = now_sec\n"
        ),
    ),
    _mk_dm(
        "dist_quorum_intersection_validator",
        "distributed_systems",
        "easy",
        "Quorum Strict Consistency (`R + W > N` & `W > N/2`) Matrix Auditor",
        "Given `n` replicas, read quorum `r`, and write quorum `w`, return `{'strict_quorum': bool, 'write_exclusive': bool, 'read_tolerance': int, 'write_tolerance': int, 'stale_read_possible': bool}` handling invalid bounds cleanly.",
        "analyze_quorum",
        "O(1) time and O(1) space",
        ["distributed", "quorum", "dynamo"],
        [
            "assert analyze_quorum(5, 3, 3) == {'strict_quorum': True, 'write_exclusive': True, 'read_tolerance': 2, 'write_tolerance': 2, 'stale_read_possible': False}",
            "assert analyze_quorum(5, 2, 3)['strict_quorum'] is False and analyze_quorum(5, 2, 3)['stale_read_possible'] is True",
            "assert analyze_quorum(3, 1, 3)['strict_quorum'] is True and analyze_quorum(3, 1, 3)['write_tolerance'] == 0",
            "assert analyze_quorum(5, 6, 3)['strict_quorum'] is False",
        ],
        (
            "1. Validate `1 <= r <= n` and `1 <= w <= n`; out-of-range configurations fail immediately.\n"
            "2. Dynamo pigeonhole invariant: every read overlaps at least one latest write iff `r + w > n`, and concurrent writes cannot both succeed iff `2 * w > n`!\n"
            "3. Fault tolerances are `n - r` for reads and `n - w` for writes.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def analyze_quorum(n: int, r: int, w: int) -> Dict[str, int | bool]:\n"
            '    """Evaluate Dynamo R+W>N quorum overlap and failure tolerances."""\n'
            "    if n <= 0 or r <= 0 or w <= 0 or r > n or w > n:\n"
            "        return {'strict_quorum': False, 'write_exclusive': False, 'read_tolerance': 0, 'write_tolerance': 0, 'stale_read_possible': True}\n"
            "    strict = (r + w) > n\n"
            "    return {\n"
            "        'strict_quorum': strict,\n"
            "        'write_exclusive': (2 * w) > n,\n"
            "        'read_tolerance': n - r,\n"
            "        'write_tolerance': n - w,\n"
            "        'stale_read_possible': not strict,\n"
            "    }\n"
        ),
    ),
    _mk_dm(
        "dist_fencing_token_guard",
        "distributed_systems",
        "easy",
        "Monotonic Fencing Token Storage Guard Blocking Zombie Leaders",
        "Implement `FencingGuard` with `apply_write(token: int, key: str, value: str) -> bool` storing `max_token` globally (or per partition) and rejecting any stale zombie write whose `token < max_token` while accepting newer or equal-batch monotonic tokens when strictly increasing.",
        "FencingGuard",
        "O(1) time and O(K) space",
        ["distributed", "fencing-token", "split-brain"],
        [
            "fg = FencingGuard(); assert fg.apply_write(10, 'k', 'v1') and not fg.apply_write(9, 'k', 'stale') and fg.data['k'] == 'v1'",
            "fg = FencingGuard(); assert fg.apply_write(1, 'a', '1') and fg.apply_write(2, 'a', '2') and not fg.apply_write(2, 'a', 'dup')",
            "fg = FencingGuard(); assert not fg.apply_write(0, 'a', 'x')",
            "fg = FencingGuard(); assert fg.apply_write(5, 'x', 'ok') and fg.highest_token == 5",
        ],
        (
            "1. Distributed lock safety invariant: even if a GC-paused old leader holds an expired lease, the storage node strictly checks `token > self.highest_token` (with `token >= 1`).\n"
            "2. Rejecting `token <= highest_token` prevents both zombie old leaders and duplicate replayed batches!\n"
            "3. Update `highest_token` and commit `data[key] = value` atomically on acceptance.\n"
            "4. Complexity: O(1) time per write and O(keys) storage space."
        ),
        (
            "from typing import Dict\n\n\n"
            "class FencingGuard:\n"
            '    """Monotonic fencing-token validator rejecting zombie leader writes."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.highest_token = 0\n"
            "        self.data: Dict[str, str] = {}\n\n"
            "    def apply_write(self, token: int, key: str, value: str) -> bool:\n"
            "        if token <= self.highest_token:\n"
            "            return False\n"
            "        self.highest_token = token\n"
            "        self.data[key] = value\n"
            "        return True\n"
        ),
    ),
    _mk_dm(
        "dist_two_phase_commit_coordinator",
        "distributed_systems",
        "medium",
        "Two-Phase Commit (2PC) Coordinator Protocol & Recovery Decision",
        "Implement `run_two_phase_commit(votes: dict[str, bool], ack_commit: set[str], ack_abort: set[str]) -> dict` where participants vote `True/False` in Phase 1. Decision is `'COMMIT'` iff `votes` is non-empty and `all(votes.values())`, else `'ABORT'`; return decision, missing phase-2 acks, and whether transaction fully settled.",
        "run_two_phase_commit",
        "O(P) time and O(P) space",
        ["distributed", "2pc", "transactions"],
        [
            "res = run_two_phase_commit({'p1': True, 'p2': True}, {'p1', 'p2'}, set()); assert res['decision'] == 'COMMIT' and res['settled'] is True",
            "res = run_two_phase_commit({'p1': True, 'p2': False}, {'p1'}, {'p1'}); assert res['decision'] == 'ABORT' and res['pending_acks'] == ['p2'] and not res['settled']",
            "res = run_two_phase_commit({'p1': True}, set(), set()); assert res['decision'] == 'COMMIT' and res['pending_acks'] == ['p1']",
            "assert run_two_phase_commit({}, set(), set())['decision'] == 'ABORT'",
        ],
        (
            "1. Phase 1 prepare invariant: unanimous `True` votes across a non-empty cohort commit the coordinator decision to `'COMMIT'`; any `False` or empty cohort forces `'ABORT'`.\n"
            "2. Phase 2 selects the required acknowledgement set (`ack_commit` for `COMMIT`, `ack_abort` for `ABORT`) and lists missing participants sorted deterministically.\n"
            "3. `settled` is True iff every participant acknowledged the final Phase 2 outcome.\n"
            "4. Complexity: O(P log P) time and O(P) space."
        ),
        (
            "from typing import Any, Dict, Set\n\n\n"
            "def run_two_phase_commit(\n"
            "    votes: Dict[str, bool], ack_commit: Set[str], ack_abort: Set[str]\n"
            ") -> Dict[str, Any]:\n"
            '    """Evaluate 2PC prepare votes and compute pending Phase-2 participant acks."""\n'
            "    if not votes:\n"
            "        return {'decision': 'ABORT', 'pending_acks': [], 'settled': True}\n"
            "    decision = 'COMMIT' if all(votes.values()) else 'ABORT'\n"
            "    acked = ack_commit if decision == 'COMMIT' else ack_abort\n"
            "    pending = sorted(p for p in votes if p not in acked)\n"
            "    return {'decision': decision, 'pending_acks': pending, 'settled': len(pending) == 0}\n"
        ),
    ),
    _mk_dm(
        "dist_saga_compensating_rollback",
        "distributed_systems",
        "medium",
        "Saga Orchestrator with Reverse Compensating Action Rollback",
        "Given ordered Saga steps `[(name, do_succeeds: bool, comp_name: str)]`, execute forward steps sequentially while `do_succeeds` is True; on first failure, emit compensation actions in strict reverse order of previously completed steps. Return `{'status': 'COMMITTED'|'ROLLED_BACK', 'executed': [...], 'compensated': [...]}`.",
        "execute_saga",
        "O(S) time and O(S) space",
        ["distributed", "saga", "compensation"],
        [
            "assert execute_saga([('reserve', True, 'cancel_res'), ('charge', True, 'refund')]) == {'status': 'COMMITTED', 'executed': ['reserve', 'charge'], 'compensated': []}",
            "assert execute_saga([('reserve', True, 'cancel_res'), ('charge', True, 'refund'), ('ship', False, 'unship')]) == {'status': 'ROLLED_BACK', 'executed': ['reserve', 'charge'], 'compensated': ['refund', 'cancel_res']}",
            "assert execute_saga([('reserve', False, 'cancel_res')]) == {'status': 'ROLLED_BACK', 'executed': [], 'compensated': []}",
            "assert execute_saga([]) == {'status': 'COMMITTED', 'executed': [], 'compensated': []}",
        ],
        (
            "1. Walk steps in order appending each succeeded `(name, comp_name)` onto a completed stack.\n"
            "2. Saga backward-recovery invariant: on the first step with `do_succeeds == False`, stop immediately and pop the completed stack in LIFO order to emit compensations (the failed step itself is NOT compensated!).\n"
            "3. Handle empty Saga (`COMMITTED`) and first-step failure (empty `compensated`) cleanly.\n"
            "4. Complexity: O(S) time and O(S) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def execute_saga(steps: List[Tuple[str, bool, str]]) -> Dict[str, Any]:\n"
            '    """Run forward Saga steps and compensate succeeded steps in reverse order on failure."""\n'
            "    done: List[Tuple[str, str]] = []\n"
            "    for name, ok, comp in steps:\n"
            "        if not ok:\n"
            "            return {\n"
            "                'status': 'ROLLED_BACK',\n"
            "                'executed': [n for n, _ in done],\n"
            "                'compensated': [c for _, c in reversed(done)],\n"
            "            }\n"
            "        done.append((name, comp))\n"
            "    return {'status': 'COMMITTED', 'executed': [n for n, _ in done], 'compensated': []}\n"
        ),
    ),
    _mk_dm(
        "dist_gossip_rumor_rounds",
        "distributed_systems",
        "medium",
        "Deterministic Push-Gossip Dissemination Simulator (Rounds to Full Infection)",
        "Given `n` nodes (`0..n-1`), starting `seed_node`, `fanout`, and a deterministic peer selector `peer_fn(node, round_idx, n) -> list[int]` returning peers contacted in round `r`, compute `(rounds_needed, infected_count)` stopping when all nodes know the rumor or when a round makes zero progress.",
        "simulate_gossip_rounds",
        "O(R * N * fanout) time and O(N) space",
        ["distributed", "gossip", "epidemic-protocol"],
        [
            "fn = lambda u, r, n: [(u + 1) % n]; assert simulate_gossip_rounds(5, 0, fn) == (4, 5)",
            "fn = lambda u, r, n: [(u + (1 << r)) % n]; assert simulate_gossip_rounds(8, 0, fn) == (3, 8)",
            "fn = lambda u, r, n: [0]; assert simulate_gossip_rounds(4, 0, fn) == (0, 1)",
            "assert simulate_gossip_rounds(1, 0, lambda u, r, n: []) == (0, 1)",
        ],
        (
            "1. Synchronous round invariant: compute `newly_infected` ONLY from `infected` at the start of the round so newly infected nodes do not re-gossip within the same round!\n"
            "2. Terminate immediately when `len(infected) == n` or `not newly_infected` (stalled partition).\n"
            "3. Handle `n <= 1` (`(0, n)`) and stalled graphs (`(rounds_before_stall, infected_count)`).\n"
            "4. Complexity: O(rounds * N * fanout) time and O(N) space."
        ),
        (
            "from typing import Callable, List, Set, Tuple\n\n\n"
            "def simulate_gossip_rounds(\n"
            "    n: int, seed_node: int, peer_fn: Callable[[int, int, int], List[int]]\n"
            ") -> Tuple[int, int]:\n"
            '    """Simulate synchronous push-gossip rounds until full dissemination or stall."""\n'
            "    if n <= 0:\n"
            "        return 0, 0\n"
            "    infected: Set[int] = {seed_node}\n"
            "    rounds = 0\n"
            "    while len(infected) < n:\n"
            "        nxt: Set[int] = set()\n"
            "        for u in list(infected):\n"
            "            for v in peer_fn(u, rounds, n):\n"
            "                if 0 <= v < n and v not in infected:\n"
            "                    nxt.add(v)\n"
            "        if not nxt:\n"
            "            break\n"
            "        infected.update(nxt)\n"
            "        rounds += 1\n"
            "    return rounds, len(infected)\n"
        ),
    ),
    _mk_dm(
        "dist_idempotency_key_store",
        "distributed_systems",
        "medium",
        "API Idempotency Store with TTL Expiration & Payload Hash Conflict Check",
        "Implement `IdempotencyStore(ttl_sec: float)` with `check_or_commit(key: str, payload: str, result: str, now_sec: float) -> tuple[str, str]`. Purge expired keys; if `key` is live and `payload` SHA-256 matches, return `('REPLAY', cached_result)`; if payload differs, return `('CONFLICT', '')`; otherwise store and return `('COMMITTED', result)`.",
        "IdempotencyStore",
        "O(1) time per call and O(active_keys) space",
        ["distributed", "idempotency", "api-gateway"],
        [
            "st = IdempotencyStore(60.0); assert st.check_or_commit('k1', '{\"amt\":10}', 'ok1', 1.0) == ('COMMITTED', 'ok1')",
            "st = IdempotencyStore(60.0); st.check_or_commit('k1', 'p1', 'ok1', 1.0); assert st.check_or_commit('k1', 'p1', 'ok2', 10.0) == ('REPLAY', 'ok1')",
            "st = IdempotencyStore(60.0); st.check_or_commit('k1', 'p1', 'ok1', 1.0); assert st.check_or_commit('k1', 'p2', 'ok2', 10.0) == ('CONFLICT', '')",
            "st = IdempotencyStore(10.0); st.check_or_commit('k1', 'p1', 'ok1', 1.0); assert st.check_or_commit('k1', 'p2', 'ok2', 15.0) == ('COMMITTED', 'ok2')",
        ],
        (
            "1. Compute SHA-256 hex digest of `payload` so storing/comparing payloads does not retain giant request bodies.\n"
            "2. Check expiration first: if `now_sec >= expires_at`, delete stale entry and accept the fresh request.\n"
            "3. Conflict invariant: matching key + different payload hash MUST fail with `'CONFLICT'` rather than silently replaying or mutating!\n"
            "4. Complexity: O(|payload|) hashing time, O(active_keys) space."
        ),
        (
            "import hashlib\nfrom typing import Dict, Tuple\n\n\n"
            "class IdempotencyStore:\n"
            '    """TTL-backed idempotency store detecting duplicate retries vs payload mismatch conflicts."""\n\n'
            "    def __init__(self, ttl_sec: float = 300.0) -> None:\n"
            "        self.ttl_sec = float(ttl_sec)\n"
            "        self._entries: Dict[str, Tuple[str, str, float]] = {}\n\n"
            "    def check_or_commit(self, key: str, payload: str, result: str, now_sec: float) -> Tuple[str, str]:\n"
            "        phash = hashlib.sha256(payload.encode('utf-8')).hexdigest()\n"
            "        existing = self._entries.get(key)\n"
            "        if existing is not None:\n"
            "            old_hash, old_res, exp = existing\n"
            "            if now_sec < exp:\n"
            "                if old_hash == phash:\n"
            "                    return 'REPLAY', old_res\n"
            "                return 'CONFLICT', ''\n"
            "        self._entries[key] = (phash, result, now_sec + self.ttl_sec)\n"
            "        return 'COMMITTED', result\n"
        ),
    ),
    _mk_dm(
        "dist_causal_broadcast_deliverer",
        "distributed_systems",
        "hard",
        "Causal Broadcast Buffer Holding Out-of-Order Messages Until Dependencies Met",
        "Implement `CausalDeliverer(node_id: int, num_nodes: int)` with `receive(sender: int, vc: list[int], msg: str) -> list[str]` delivering `msg` iff `vc[sender] == local[sender] + 1` and `vc[k] <= local[k]` for all `k != sender`, holding back early messages and draining newly unblocked buffered messages in order.",
        "CausalDeliverer",
        "O(B^2 * N) worst-case drain and O(B * N) space",
        ["distributed", "causal-broadcast", "vector-clock"],
        [
            "cd = CausalDeliverer(1, 2); assert cd.receive(0, [1, 0], 'm1') == ['m1']",
            "cd = CausalDeliverer(2, 3); assert cd.receive(1, [1, 1, 0], 'm2') == [] and cd.receive(0, [1, 0, 0], 'm1') == ['m1', 'm2']",
            "cd = CausalDeliverer(0, 2); assert cd.receive(1, [0, 3], 'future') == [] and cd.receive(1, [0, 1], 'm1') == ['m1']",
            "cd = CausalDeliverer(0, 2); cd.receive(1, [0, 1], 'm1'); assert cd.receive(1, [0, 1], 'dup') == []",
        ],
        (
            "1. Causal delivery condition for message from `sender` carrying `vc`: `vc[sender] == local[sender] + 1` AND `all(vc[k] <= local[k] for k != sender)`.\n"
            "2. Fixpoint invariant: whenever a message is delivered (`local[sender] += 1`), scan the holdback buffer repeatedly until a full pass delivers nothing new!\n"
            "3. Ignore duplicate already-delivered messages (`vc[sender] <= local[sender]` and all other <=).\n"
            "4. Complexity: O(B^2 * N) bounded buffer drain time and O(B * N) buffer space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class CausalDeliverer:\n"
            '    """Vector-clock causal broadcast holdback buffer and in-order deliverer."""\n\n'
            "    def __init__(self, node_id: int, num_nodes: int) -> None:\n"
            "        self.node_id = node_id\n"
            "        self.local = [0] * num_nodes\n"
            "        self.buffer: List[Tuple[int, List[int], str]] = []\n\n"
            "    def _can_deliver(self, sender: int, vc: List[int]) -> bool:\n"
            "        if vc[sender] != self.local[sender] + 1:\n"
            "            return False\n"
            "        return all(vc[k] <= self.local[k] for k in range(len(self.local)) if k != sender)\n\n"
            "    def receive(self, sender: int, vc: List[int], msg: str) -> List[str]:\n"
            "        if vc[sender] <= self.local[sender] and all(vc[k] <= self.local[k] for k in range(len(self.local))):\n"
            "            return []\n"
            "        self.buffer.append((sender, list(vc), msg))\n"
            "        delivered: List[str] = []\n"
            "        progressed = True\n"
            "        while progressed:\n"
            "            progressed = False\n"
            "            rem: List[Tuple[int, List[int], str]] = []\n"
            "            for s, v, m in self.buffer:\n"
            "                if self._can_deliver(s, v):\n"
            "                    self.local[s] += 1\n"
            "                    delivered.append(m)\n"
            "                    progressed = True\n"
            "                else:\n"
            "                    rem.append((s, v, m))\n"
            "            self.buffer = rem\n"
            "        return delivered\n"
        ),
    ),
    _mk_dm(
        "dist_singleflight_coalescer",
        "distributed_systems",
        "medium",
        "Single-Flight In-Flight Request Coalescer Preventing Cache Stampede",
        "Given chronological request events `[(time, key, is_done)]` (where `(t, key, False)` starts/joins a query for `key` and `(t, key, True)` completes the in-flight origin fetch), count how many origin fetches are executed vs coalesced, returning `{'origin_calls': int, 'coalesced': int}`.",
        "simulate_singleflight",
        "O(E) time and O(K) space",
        ["distributed", "singleflight", "cache-stampede"],
        [
            "assert simulate_singleflight([(1, 'u:1', False), (2, 'u:1', False), (3, 'u:1', False), (4, 'u:1', True)]) == {'origin_calls': 1, 'coalesced': 2}",
            "assert simulate_singleflight([(1, 'u:1', False), (2, 'u:1', True), (3, 'u:1', False), (4, 'u:1', True)]) == {'origin_calls': 2, 'coalesced': 0}",
            "assert simulate_singleflight([(1, 'a', False), (2, 'b', False)]) == {'origin_calls': 2, 'coalesced': 0}",
            "assert simulate_singleflight([]) == {'origin_calls': 0, 'coalesced': 0}",
        ],
        (
            "1. Track `in_flight: set[str]` of currently running origin keys.\n"
            "2. Coalescing invariant: an incoming request (`is_done=False`) increments `coalesced` if `key in in_flight`; otherwise adds `key` to `in_flight` and increments `origin_calls`!\n"
            "3. A completion event (`is_done=True`) removes `key` from `in_flight` (`discard`), freeing subsequent arrivals to fetch fresh data.\n"
            "4. Complexity: O(E) time and O(distinct keys) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def simulate_singleflight(events: List[Tuple[int, str, bool]]) -> Dict[str, int]:\n"
            '    """Count origin calls vs coalesced stampede followers under single-flight deduplication."""\n'
            "    in_flight: Set[str] = set()\n"
            "    origin_calls = 0\n"
            "    coalesced = 0\n"
            "    for _t, key, is_done in events:\n"
            "        if is_done:\n"
            "            in_flight.discard(key)\n"
            "        elif key in in_flight:\n"
            "            coalesced += 1\n"
            "        else:\n"
            "            in_flight.add(key)\n"
            "            origin_calls += 1\n"
            "    return {'origin_calls': origin_calls, 'coalesced': coalesced}\n"
        ),
    ),
    _mk_dm(
        "dist_phi_accrual_failure_detector",
        "distributed_systems",
        "medium",
        "Phi Accrual Failure Detector (`phi = -log10(1 - CDF)` over Normal Heartbeats)",
        "Given historical heartbeat inter-arrival gaps `intervals: list[float]`, `last_hb: float`, and `now: float` (using sample mean `mu` and `std = max(min_std, stdev)` with `erfc`), compute `phi = -log10(0.5 * erfc(z / sqrt(2)))` clamped safely when probability approaches 0.",
        "compute_phi_accrual",
        "O(W) time and O(1) extra space",
        ["distributed", "failure-detector", "phi-accrual"],
        [
            "phi_ok = compute_phi_accrual([1.0, 1.0, 1.0, 1.0], 10.0, 10.5, min_std=0.1); phi_late = compute_phi_accrual([1.0, 1.0, 1.0, 1.0], 10.0, 12.0, min_std=0.1); assert phi_ok < 0.5 and phi_late > 5.0",
            "assert compute_phi_accrual([1.0, 1.0], 5.0, 5.0) == 0.0",
            "assert compute_phi_accrual([], 5.0, 8.0) == 0.0",
            "assert compute_phi_accrual([1.0, 1.2, 0.8], 10.0, 15.0, min_std=0.1) > 10.0",
        ],
        (
            "1. Compute sample mean `mu` and standard deviation `sigma` from `intervals` (clamped from below by `min_std` so identical intervals do not divide by zero).\n"
            "2. Normal survival function: `p_later = 0.5 * math.erfc((now - last_hb - mu) / (sigma * sqrt(2)))`.\n"
            "3. Guard `now <= last_hb` or empty window returning `0.0`, and clamp `p_later >= 1e-16` before `-math.log10(p_later)` so extreme outages stay finite.\n"
            "4. Complexity: O(W) time and O(1) extra space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def compute_phi_accrual(\n"
            "    intervals: List[float], last_hb: float, now: float, min_std: float = 0.1\n"
            ") -> float:\n"
            '    """Compute Akka/Cassandra Phi Accrual suspicion score from heartbeat gap history."""\n'
            "    if not intervals or now <= last_hb:\n"
            "        return 0.0\n"
            "    n = len(intervals)\n"
            "    mu = sum(intervals) / n\n"
            "    var = sum((x - mu) ** 2 for x in intervals) / n\n"
            "    sigma = max(min_std, math.sqrt(var))\n"
            "    elapsed = now - last_hb\n"
            "    p_later = 0.5 * math.erfc((elapsed - mu) / (sigma * math.sqrt(2.0)))\n"
            "    p_later = max(1e-16, min(1.0, p_later))\n"
            "    return round(-math.log10(p_later), 6)\n"
        ),
    ),
    _mk_dm(
        "dist_merkle_sync_diff",
        "distributed_systems",
        "medium",
        "Partitioned Merkle Bucket Tree Diff Identifying Out-of-Sync Key Ranges",
        "Given sorted `(key, value_hash)` maps `local` and `remote` partitioned into `num_buckets` key hashes (`sha256(key)[0] % num_buckets` or lexicographical chunking into `bucket_size` keys), build bucket SHA-256 hashes for both replicas and return sorted indices of divergent buckets + exact differing keys.",
        "merkle_bucket_diff",
        "O(N log N) time and O(N) space",
        ["distributed", "merkle-tree", "anti-entropy"],
        [
            "res = merkle_bucket_diff({'a': '1', 'b': '2', 'c': '3'}, {'a': '1', 'b': '9', 'c': '3'}, bucket_size=2); assert res['diff_keys'] == ['b'] and res['root_match'] is False",
            "res = merkle_bucket_diff({'a': '1', 'b': '2'}, {'a': '1', 'b': '2'}, bucket_size=2); assert res['root_match'] is True and res['diff_keys'] == []",
            "res = merkle_bucket_diff({'a': '1'}, {'a': '1', 'z': '2'}, bucket_size=1); assert res['diff_keys'] == ['z']",
            "assert merkle_bucket_diff({}, {}, bucket_size=2)['root_match'] is True",
        ],
        (
            "1. Partition the sorted union of keys (or per-bucket hash `sha256(k) % buckets` over aligned range buckets) into deterministic SHA-256 subtree digests.\n"
            "2. Anti-entropy invariant: compare root digests first (`O(1)`); when equal, return empty diffs immediately without scanning per-key pairs!\n"
            "3. Only inspect keys inside buckets whose local and remote hashes differ.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import hashlib\nfrom typing import Any, Dict, List\n\n\n"
            "def merkle_bucket_diff(\n"
            "    local: Dict[str, str], remote: Dict[str, str], bucket_size: int = 4\n"
            ") -> Dict[str, Any]:\n"
            '    """Detect anti-entropy replica divergence via fixed-size Merkle bucket digests."""\n'
            "    keys = sorted(set(local) | set(remote))\n"
            "    if not keys:\n"
            "        return {'root_match': True, 'diff_buckets': [], 'diff_keys': []}\n"
            "    bs = max(1, bucket_size)\n"
            "    def bucket_hash(data: Dict[str, str], chunk: List[str]) -> str:\n"
            "        h = hashlib.sha256()\n"
            "        for k in chunk:\n"
            "            h.update(f'{k}={data.get(k, \"<MISSING>\")}|'.encode('utf-8'))\n"
            "        return h.hexdigest()\n"
            "    diff_buckets: List[int] = []\n"
            "    diff_keys: List[str] = []\n"
            "    l_hashes, r_hashes = [], []\n"
            "    chunks = [keys[i:i + bs] for i in range(0, len(keys), bs)]\n"
            "    for idx, ch in enumerate(chunks):\n"
            "        lh, rh = bucket_hash(local, ch), bucket_hash(remote, ch)\n"
            "        l_hashes.append(lh)\n"
            "        r_hashes.append(rh)\n"
            "        if lh != rh:\n"
            "            diff_buckets.append(idx)\n"
            "            for k in ch:\n"
            "                if local.get(k) != remote.get(k):\n"
            "                    diff_keys.append(k)\n"
            "    root_match = hashlib.sha256(''.join(l_hashes).encode()).hexdigest() == hashlib.sha256(''.join(r_hashes).encode()).hexdigest()\n"
            "    return {'root_match': root_match, 'diff_buckets': diff_buckets, 'diff_keys': diff_keys}\n"
        ),
    ),
    _mk_dm(
        "dist_range_shard_split_planner",
        "distributed_systems",
        "medium",
        "Hot-Key Range Shard Splitter Choosing Median Split Key",
        "Given sorted `(key, byte_size)` items in a range shard and `max_shard_bytes`, greedily or recursively split any shard exceeding `max_shard_bytes` into balanced halves around cumulative-byte midpoint (provided the shard has `>= 2` keys), returning `[(start_key, end_key_incl, total_bytes)]`.",
        "plan_shard_splits",
        "O(N log N) time and O(N) space",
        ["distributed", "sharding", "range-split"],
        [
            "res = plan_shard_splits([('a', 40), ('b', 40), ('c', 40), ('d', 40)], 80); assert len(res) == 2 and all(b <= 80 for _, _, b in res)",
            "res = plan_shard_splits([('a', 200), ('b', 10)], 100); assert res == [('a', 'a', 200), ('b', 'b', 10)]",
            "assert plan_shard_splits([], 100) == []",
            "res = plan_shard_splits([('k1', 30), ('k2', 30)], 100); assert res == [('k1', 'k2', 60)]",
        ],
        (
            "1. Sort items by `key` and compute prefix byte sums so any slice `[l, r]` byte weight is O(1).\n"
            "2. Split invariant: if a range `[l, r]` has `l < r` and `bytes(l..r) > max_shard_bytes`, pick index `mid` in `[l, r - 1]` minimizing `|left_bytes - right_bytes|` and recurse on `[l, mid]` and `[mid + 1, r]`!\n"
            "3. Single huge keys (`l == r` > `max_shard_bytes`) stay unsplit to prevent infinite recursion.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def plan_shard_splits(\n"
            "    items: List[Tuple[str, int]], max_shard_bytes: int\n"
            ") -> List[Tuple[str, str, int]]:\n"
            '    """Recursively split oversized key ranges at balanced byte midpoints."""\n'
            "    if not items:\n"
            "        return []\n"
            "    sorted_items = sorted(items, key=lambda x: x[0])\n"
            "    n = len(sorted_items)\n"
            "    pref = [0] * (n + 1)\n"
            "    for i, (_k, sz) in enumerate(sorted_items):\n"
            "        pref[i + 1] = pref[i] + sz\n"
            "    out: List[Tuple[str, str, int]] = []\n"
            "    def split(l: int, r: int) -> None:\n"
            "        total = pref[r + 1] - pref[l]\n"
            "        if l == r or total <= max_shard_bytes:\n"
            "            out.append((sorted_items[l][0], sorted_items[r][0], total))\n"
            "            return\n"
            "        best_m = l\n"
            "        best_diff = 10**18\n"
            "        for m in range(l, r):\n"
            "            left_w = pref[m + 1] - pref[l]\n"
            "            right_w = pref[r + 1] - pref[m + 1]\n"
            "            d = abs(left_w - right_w)\n"
            "            if d < best_diff:\n"
            "                best_diff = d\n"
            "                best_m = m\n"
            "        split(l, best_m)\n"
            "        split(best_m + 1, r)\n"
            "    split(0, n - 1)\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "dist_paxos_single_decree",
        "distributed_systems",
        "hard",
        "Single-Decree Paxos Acceptor (`Prepare`/`Promise` + `Accept`/`Accepted`)",
        "Implement `PaxosAcceptor` with `prepare(n: int) -> tuple[bool, int | None, str | None]` and `accept(n: int, val: str) -> tuple[bool, int | None, str | None]` enforcing Paxos safety (`n > min_proposal` for prepare, `n >= min_proposal` for accept).",
        "PaxosAcceptor",
        "O(1) time and O(1) space",
        ["distributed", "paxos", "consensus"],
        [
            "acc = PaxosAcceptor(); assert acc.prepare(5) == (True, None, None) and acc.accept(5, 'v1')[0] is True",
            "acc = PaxosAcceptor(); acc.prepare(5); assert acc.prepare(4) == (False, 5, None) and acc.accept(4, 'v0')[0] is False",
            "acc = PaxosAcceptor(); acc.prepare(5); acc.accept(5, 'v1'); assert acc.prepare(8) == (True, 5, 'v1')",
            "acc = PaxosAcceptor(); acc.prepare(3); assert acc.accept(3, 'x')[0] and acc.accept(5, 'y') == (True, 5, 'y')",
        ],
        (
            "1. Maintain three durable acceptor fields: `min_proposal` (highest promised ballot), `accepted_n`, and `accepted_val`.\n"
            "2. Paxos safety invariant: `prepare(n)` promises iff `n > min_proposal` (returning prior `(accepted_n, accepted_val)`), while `accept(n, val)` accepts iff `n >= min_proposal`!\n"
            "3. Update `min_proposal = max(min_proposal, n)` on accepted ballots.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "class PaxosAcceptor:\n"
            '    """Single-decree Paxos acceptor state machine enforcing ballot monotonicity."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.min_proposal = 0\n"
            "        self.accepted_n: Optional[int] = None\n"
            "        self.accepted_val: Optional[str] = None\n\n"
            "    def prepare(self, n: int) -> Tuple[bool, Optional[int], Optional[str]]:\n"
            "        if n > self.min_proposal:\n"
            "            self.min_proposal = n\n"
            "            return True, self.accepted_n, self.accepted_val\n"
            "        return False, self.min_proposal, self.accepted_val\n\n"
            "    def accept(self, n: int, val: str) -> Tuple[bool, Optional[int], Optional[str]]:\n"
            "        if n >= self.min_proposal:\n"
            "            self.min_proposal = n\n"
            "            self.accepted_n = n\n"
            "            self.accepted_val = val\n"
            "            return True, self.accepted_n, self.accepted_val\n"
            "        return False, self.accepted_n, self.accepted_val\n"
        ),
    ),
    _mk_dm(
        "dist_chandy_lamport_snapshot",
        "distributed_systems",
        "medium",
        "Chandy-Lamport Global Snapshot Consistency & In-Flight Channel Checker",
        "Given directed channels `(u, v)`, per-node local balance at marker time `local_bal`, and in-flight messages `in_flight[(u, v)] = [amounts]` recorded between node `u`'s snapshot and marker arrival on `v`, verify conservation of total money vs expected `total_initial` and check every edge had a recorded marker state.",
        "verify_chandy_lamport",
        "O(V + E + M) time and O(1) space",
        ["distributed", "chandy-lamport", "snapshot"],
        [
            "res = verify_chandy_lamport([0, 1], [(0, 1)], {0: 40, 1: 50}, {(0, 1): [10]}, 100); assert res['consistent'] and res['observed_total'] == 100",
            "res = verify_chandy_lamport([0, 1], [(0, 1)], {0: 40, 1: 50}, {(0, 1): []}, 100); assert not res['consistent']",
            "res = verify_chandy_lamport([0, 1], [(0, 1), (1, 0)], {0: 50, 1: 50}, {(0, 1): []}, 100); assert not res['all_channels_recorded']",
            "res = verify_chandy_lamport([0], [], {0: 10}, {}, 10); assert res['consistent']",
        ],
        (
            "1. Sum node balances `sum(local_bal.get(u, 0))` across all `nodes` and sum all in-flight channel amounts across `(u, v)`.\n"
            "2. Conservation invariant: a global cut is consistent iff all nodes were captured (`set(nodes) <= set(local_bal)`), all directed channels have marker logs (`set(channels) <= set(in_flight)`), AND `observed_total == expected_total`!\n"
            "3. Handle single-node graphs with zero edges cleanly.\n"
            "4. Complexity: O(V + E + M) time and O(1) auxiliary space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def verify_chandy_lamport(\n"
            "    nodes: List[int],\n"
            "    channels: List[Tuple[int, int]],\n"
            "    local_bal: Dict[int, int],\n"
            "    in_flight: Dict[Tuple[int, int], List[int]],\n"
            "    expected_total: int,\n"
            ") -> Dict[str, Any]:\n"
            '    """Verify conservation invariant and channel completeness of a Chandy-Lamport snapshot."""\n'
            "    all_nodes = all(u in local_bal for u in nodes)\n"
            "    all_ch = all(ch in in_flight for ch in channels)\n"
            "    node_sum = sum(local_bal.get(u, 0) for u in nodes)\n"
            "    ch_sum = sum(sum(in_flight.get(ch, [])) for ch in channels)\n"
            "    obs = node_sum + ch_sum\n"
            "    return {\n"
            "        'observed_total': obs,\n"
            "        'all_nodes_recorded': all_nodes,\n"
            "        'all_channels_recorded': all_ch,\n"
            "        'consistent': all_nodes and all_ch and (obs == expected_total),\n"
            "    }\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_or_set_observed_remove",
        "distributed_systems",
        "medium",
        "Observed-Remove Set (OR-Set) CRDT Supporting Re-Addition After Concurrent Remove",
        "Implement `ORSet` where each `add(elem, tag)` inserts unique `tag` into `adds[elem]` and `remove(elem)` tombstones ONLY currently observed tags of `elem` into `tombstones[elem]`, supporting `contains(elem)` and commutative `merge(other)`.",
        "ORSet",
        "O(T) remove/contains and O(T1 + T2) merge",
        ["distributed", "crdt", "or-set"],
        [
            "s1, s2 = ORSet(), ORSet(); s1.add('a', 't1'); s2.add('a', 't1'); s1.remove('a'); s2.add('a', 't2'); m = s1.merge(s2); assert m.contains('a')",
            "s = ORSet(); s.add('x', 't1'); s.remove('x'); assert not s.contains('x')",
            "a, b = ORSet(), ORSet(); a.add('k', 't1'); b.add('k', 't1'); b.remove('k'); assert a.merge(b).contains('k') is False",
            "assert ORSet().elements() == set()",
        ],
        (
            "1. Store `adds[elem] -> set[tag]` and `tombstones[elem] -> set[tag]`.\n"
            "2. Observed-remove invariant: `remove(elem)` only adds `adds[elem]` tags known locally to `tombstones[elem]`, so a concurrent `add(elem, new_tag)` on another replica survives `merge`!\n"
            "3. `merge` takes set union on both `adds` and `tombstones`, guaranteeing commutativity and idempotency.\n"
            "4. Complexity: O(|tags|) per operation and O(total tags) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, Set\n\n\n"
            "class ORSet:\n"
            '    """Observed-Remove Set CRDT preserving concurrent re-additions."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.adds: DefaultDict[str, Set[str]] = defaultdict(set)\n"
            "        self.tombs: DefaultDict[str, Set[str]] = defaultdict(set)\n\n"
            "    def add(self, elem: str, tag: str) -> None:\n"
            "        self.adds[elem].add(tag)\n\n"
            "    def remove(self, elem: str) -> None:\n"
            "        self.tombs[elem].update(self.adds.get(elem, set()))\n\n"
            "    def contains(self, elem: str) -> bool:\n"
            "        return bool(self.adds.get(elem, set()) - self.tombs.get(elem, set()))\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return {e for e in self.adds if self.contains(e)}\n\n"
            "    def merge(self, other: 'ORSet') -> 'ORSet':\n"
            "        out = ORSet()\n"
            "        for e in set(self.adds) | set(other.adds):\n"
            "            out.adds[e] = set(self.adds.get(e, set())) | set(other.adds.get(e, set()))\n"
            "        for e in set(self.tombs) | set(other.tombs):\n"
            "            out.tombs[e] = set(self.tombs.get(e, set())) | set(other.tombs.get(e, set()))\n"
            "        return out\n"
        ),
    ),
    _mk_dm(
        "dist_lamport_clock_total_order",
        "distributed_systems",
        "easy",
        "Lamport Logical Clock Trace & Total-Order Tie-Breaking Key",
        "Given distributed events `[(node_id, kind, peer_ts)]` (`kind` in `'LOCAL' | 'SEND' | 'RECV'`, `peer_ts` ignored except on `'RECV'`), simulate per-node Lamport clocks (`max(clk, peer_ts) + 1` on `RECV`, `clk + 1` otherwise) and return list of `(timestamp, node_id)` sorted by total Lamport order `(ts, node_id)`.",
        "simulate_lamport_total_order",
        "O(E log E) time and O(N + E) space",
        ["distributed", "lamport-clock", "total-order"],
        [
            "assert simulate_lamport_total_order([(1, 'LOCAL', 0), (2, 'RECV', 5), (1, 'SEND', 0)]) == [(1, 1), (2, 1), (6, 2)]",
            "assert simulate_lamport_total_order([(2, 'LOCAL', 0), (1, 'LOCAL', 0)]) == [(1, 1), (1, 2)]",
            "assert simulate_lamport_total_order([]) == []",
            "assert simulate_lamport_total_order([(0, 'RECV', 10), (0, 'LOCAL', 0)]) == [(11, 0), (12, 0)]",
        ],
        (
            "1. Maintain per-node scalar clock `clk[node]` initialized to 0.\n"
            "2. Lamport causal invariant: `LOCAL`/`SEND` advances `clk[u] += 1`; `RECV(peer_ts)` sets `clk[u] = max(clk[u], peer_ts) + 1` so every causal dependency strictly precedes its effect!\n"
            "3. Break equal logical timestamps deterministically by ascending `node_id`.\n"
            "4. Complexity: O(E log E) time and O(N + E) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_lamport_total_order(events: List[Tuple[int, str, int]]) -> List[Tuple[int, int]]:\n"
            '    """Advance per-node Lamport logical clocks and return totally ordered (ts, node) keys."""\n'
            "    clocks: Dict[int, int] = {}\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    for node, kind, peer_ts in events:\n"
            "        cur = clocks.get(node, 0)\n"
            "        nxt = (max(cur, peer_ts) + 1) if kind == 'RECV' else (cur + 1)\n"
            "        clocks[node] = nxt\n"
            "        out.append((nxt, node))\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "dist_distributed_lease_manager",
        "distributed_systems",
        "medium",
        "Distributed Lease Manager with Exclusive Grant, Renew & Expiry Takeover",
        "Implement `LeaseManager()` with `acquire(key, owner, ttl, now) -> bool` (succeeds if unowned, expired `now >= exp`, or already owned by `owner`, extending expiry to `now + ttl`) and `release(key, owner, now) -> bool`.",
        "LeaseManager",
        "O(1) time per call and O(leases) space",
        ["distributed", "lease", "coordination"],
        [
            "lm = LeaseManager(); assert lm.acquire('lock', 'n1', 10.0, 1.0) and not lm.acquire('lock', 'n2', 10.0, 5.0)",
            "lm = LeaseManager(); lm.acquire('lock', 'n1', 10.0, 1.0); assert lm.acquire('lock', 'n1', 10.0, 8.0) and not lm.acquire('lock', 'n2', 5.0, 12.0)",
            "lm = LeaseManager(); lm.acquire('lock', 'n1', 10.0, 1.0); assert lm.acquire('lock', 'n2', 5.0, 11.0)",
            "lm = LeaseManager(); lm.acquire('lock', 'n1', 10.0, 1.0); assert not lm.release('lock', 'n2', 2.0) and lm.release('lock', 'n1', 2.0) and lm.acquire('lock', 'n2', 5.0, 2.5)",
        ],
        (
            "1. Store `leases[key] = (owner, expires_at)`.\n"
            "2. Lease exclusivity invariant: a new `owner` can only claim `key` if absent or `now >= expires_at`; existing `owner` can renew prior to expiration (`now + ttl`), preventing split-brain!\n"
            "3. `release` verifies both ownership and liveness (`now < expires_at`) before deleting.\n"
            "4. Complexity: O(1) time and O(active leases) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "class LeaseManager:\n"
            '    """Exclusive TTL lease manager supporting idempotent renewal and expiry handover."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._leases: Dict[str, Tuple[str, float]] = {}\n\n"
            "    def acquire(self, key: str, owner: str, ttl: float, now: float) -> bool:\n"
            "        if ttl <= 0:\n"
            "            return False\n"
            "        cur = self._leases.get(key)\n"
            "        if cur is None or now >= cur[1] or cur[0] == owner:\n"
            "            self._leases[key] = (owner, now + ttl)\n"
            "            return True\n"
            "        return False\n\n"
            "    def release(self, key: str, owner: str, now: float) -> bool:\n"
            "        cur = self._leases.get(key)\n"
            "        if cur is not None and cur[0] == owner and now < cur[1]:\n"
            "            del self._leases[key]\n"
            "            return True\n"
            "        return False\n"
        ),
    ),
    _mk_dm(
        "dist_jittered_exponential_backoff",
        "distributed_systems",
        "easy",
        "Deterministic Decorrelated / Full-Jitter Exponential Backoff Schedule",
        "Compute bounded backoff delays for retries `0..attempts-1` given `base_ms`, `cap_ms`, and deterministic jitter seed (`sha256(f'{key}:{attempt}') -> [0, 1]`): `raw = min(cap_ms, base_ms * 2**attempt)`, Full-Jitter returns `round(u * raw, 3)` cleanly avoiding retry thundering herds.",
        "compute_backoff_schedule",
        "O(attempts) time and space",
        ["distributed", "backoff", "jitter"],
        [
            "s = compute_backoff_schedule('job1', 5, 100.0, 1000.0); assert len(s) == 5 and all(0.0 <= s[i] <= min(1000.0, 100.0 * (2 ** i)) for i in range(5))",
            "assert compute_backoff_schedule('a', 4, 50.0, 500.0) != compute_backoff_schedule('b', 4, 50.0, 500.0)",
            "assert compute_backoff_schedule('x', 0, 100.0, 1000.0) == []",
            "s = compute_backoff_schedule('z', 3, 200.0, 300.0); assert all(x <= 300.0 for x in s)",
        ],
        (
            "1. Compute deterministic per-attempt uniform `u in [0, 1]` from SHA-256 of `f'{key}:{attempt}'` so tests and replays stay reproducible without global RNG state.\n"
            "2. Full-Jitter invariant: cap exponential window first (`min(cap_ms, base_ms * 2^attempt)`) to prevent integer/float overflow on high attempt counts, then scale by `u`!\n"
            "3. Handle `attempts <= 0` returning `[]`.\n"
            "4. Complexity: O(attempts) time and space."
        ),
        (
            "import hashlib\nfrom typing import List\n\n\n"
            "def compute_backoff_schedule(\n"
            "    key: str, attempts: int, base_ms: float, cap_ms: float\n"
            ") -> List[float]:\n"
            '    """Generate deterministic full-jitter exponential backoff delays capped at cap_ms."""\n'
            "    if attempts <= 0 or base_ms <= 0 or cap_ms <= 0:\n"
            "        return []\n"
            "    out: List[float] = []\n"
            "    for i in range(attempts):\n"
            "        ceiling = min(cap_ms, base_ms * (2.0 ** min(i, 30)))\n"
            "        h = int.from_bytes(hashlib.sha256(f'{key}:{i}'.encode('utf-8')).digest()[:8], 'big')\n"
            "        u = h / float((1 << 64) - 1)\n"
            "        out.append(round(u * ceiling, 3))\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "dist_raft_commit_index_majority",
        "distributed_systems",
        "medium",
        "Raft Leader `commitIndex` Advancement from `matchIndex` Quorum",
        "Given `current_term`, `commit_idx`, `log_terms: list[int]` (1-indexed via offset `idx - 1`), and `match_indices: list[int]` across all peers (including leader), return the highest `N > commit_idx` replicated on a strict majority (`> len(match_indices)//2`) where `log_terms[N - 1] == current_term` (Raft Figure 8 safety rule!).",
        "advance_raft_commit_index",
        "O(M log M + N) time and O(M) space",
        ["distributed", "raft", "figure-8-rule"],
        [
            "assert advance_raft_commit_index(3, 1, [1, 2, 3, 3], [4, 4, 3, 1, 2]) == 3",
            "assert advance_raft_commit_index(3, 1, [1, 2, 2, 3], [4, 3, 3, 1, 1]) == 1",
            "assert advance_raft_commit_index(2, 2, [1, 2, 2], [3, 3, 3]) == 3",
            "assert advance_raft_commit_index(1, 0, [], [0, 0, 0]) == 0",
        ],
        (
            "1. Sort `match_indices` descending and take element at index `len(match_indices) // 2` (`majority_idx`), which is the exact highest index held by a majority!\n"
            "2. Raft Figure 8 safety invariant: scan downward from `min(majority_idx, len(log_terms))` down to `commit_idx + 1` and accept the first `N` with `log_terms[N - 1] == current_term` — NEVER commit prior-term entries by counting replicas alone!\n"
            "3. Handle empty logs or stalled followers cleanly returning `commit_idx`.\n"
            "4. Complexity: O(M log M + L) time and O(M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def advance_raft_commit_index(\n"
            "    current_term: int, commit_idx: int, log_terms: List[int], match_indices: List[int]\n"
            ") -> int:\n"
            '    """Advance Raft leader commitIndex only for current-term majority-replicated entries."""\n'
            "    if not log_terms or not match_indices:\n"
            "        return commit_idx\n"
            "    ordered = sorted(match_indices, reverse=True)\n"
            "    quorum_reach = min(len(log_terms), ordered[len(ordered) // 2])\n"
            "    for n in range(quorum_reach, commit_idx, -1):\n"
            "        if log_terms[n - 1] == current_term:\n"
            "            return n\n"
            "    return commit_idx\n"
        ),
    ),
    _mk_dm(
        "dist_geohash_prefix_encode",
        "distributed_systems",
        "medium",
        "GeoHash Base-32 Spatial Shard Encoder (`lat`, `lon`, `precision`)",
        "Encode `(lat: float, lon: float)` (`lat in [-90, 90]`, `lon in [-180, 180]`) into a base-32 GeoHash string of length `precision` (`'0123456789bcdefghjkmnpqrstuvwxyz'`) interleaving longitude bits (even) and latitude bits (odd).",
        "encode_geohash",
        "O(precision) time and space",
        ["distributed", "geohash", "spatial-index"],
        [
            "assert encode_geohash(57.64911, 10.40744, 11) == 'u4pruydqqvj'",
            "assert encode_geohash(0.0, 0.0, 5) == 's0000'",
            "assert len(encode_geohash(37.7749, -122.4194, 6)) == 6",
            "assert encode_geohash(25.0, 102.7, 4).startswith(encode_geohash(25.0, 102.7, 2))",
        ],
        (
            "1. Maintain running intervals `lat_rng = [-90.0, 90.0]` and `lon_rng = [-180.0, 180.0]` with base-32 alphabet `'0123456789bcdefghjkmnpqrstuvwxyz'`.\n"
            "2. Interleaving invariant: alternate bisection starting with longitude on even bits (`>= mid` -> bit 1, update low; else bit 0, update high) and flush 5 accumulated bits per character!\n"
            "3. Handle `(0, 0)` and prefix nesting property cleanly.\n"
            "4. Complexity: O(precision) time and O(precision) space."
        ),
        (
            "def encode_geohash(lat: float, lon: float, precision: int = 8) -> str:\n"
            '    """Encode WGS84 (lat, lon) into a base-32 GeoHash string."""\n'
            "    alphabet = '0123456789bcdefghjkmnpqrstuvwxyz'\n"
            "    lat_lo, lat_hi = -90.0, 90.0\n"
            "    lon_lo, lon_hi = -180.0, 180.0\n"
            "    is_lon = True\n"
            "    bit = 0\n"
            "    ch = 0\n"
            "    out = []\n"
            "    while len(out) < precision:\n"
            "        if is_lon:\n"
            "            mid = (lon_lo + lon_hi) / 2.0\n"
            "            if lon >= mid:\n"
            "                ch = (ch << 1) | 1\n"
            "                lon_lo = mid\n"
            "            else:\n"
            "                ch <<= 1\n"
            "                lon_hi = mid\n"
            "        else:\n"
            "            mid = (lat_lo + lat_hi) / 2.0\n"
            "            if lat >= mid:\n"
            "                ch = (ch << 1) | 1\n"
            "                lat_lo = mid\n"
            "            else:\n"
            "                ch <<= 1\n"
            "                lat_hi = mid\n"
            "        is_lon = not is_lon\n"
            "        bit += 1\n"
            "        if bit == 5:\n"
            "            out.append(alphabet[ch])\n"
            "            bit = 0\n"
            "            ch = 0\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_dm(
        "dist_weighted_round_robin_smooth",
        "distributed_systems",
        "medium",
        "Nginx Smooth Weighted Round-Robin Load Balancer",
        "Implement `SmoothWRR(weights: dict[str, int])` with `next_backend() -> str | None`: each call adds `weight[b]` to `cur[b]`, picks backend `best` with max `cur` (tie-break alphabetically), and subtracts `sum(weights)` from `cur[best]` so selections distribute smoothly instead of clumping.",
        "SmoothWRR",
        "O(N) per selection and O(N) space",
        ["distributed", "load-balancer", "wrr"],
        [
            "lb = SmoothWRR({'a': 5, 'b': 1, 'c': 1}); seq = [lb.next_backend() for _ in range(7)]; assert seq == ['a', 'a', 'b', 'a', 'c', 'a', 'a']",
            "lb = SmoothWRR({'x': 2, 'y': 2}); seq = [lb.next_backend() for _ in range(4)]; assert seq == ['x', 'y', 'x', 'y']",
            "assert SmoothWRR({}).next_backend() is None",
            "assert SmoothWRR({'a': 0}).next_backend() is None",
        ],
        (
            "1. Maintain `cur[b] = 0` for each positive-weight backend and `total = sum(weights.values())`.\n"
            "2. Smoothness invariant: after adding `weight[b]` to every `cur[b]` and subtracting `total` from the chosen winner, `sum(cur.values()) == 0` holds at the end of every step, spreading heavy backends evenly!\n"
            "3. Edge cases: zero/empty weights return `None`, alphabetical tie-break ensures determinism.\n"
            "4. Complexity: O(N) per call and O(N) space."
        ),
        (
            "from typing import Dict, Optional\n\n\n"
            "class SmoothWRR:\n"
            '    """Nginx smooth weighted round-robin balancer maintaining zero-sum current weights."""\n\n'
            "    def __init__(self, weights: Dict[str, int]) -> None:\n"
            "        self.weights = {k: int(v) for k, v in sorted(weights.items()) if v > 0}\n"
            "        self.cur: Dict[str, int] = {k: 0 for k in self.weights}\n"
            "        self.total = sum(self.weights.values())\n\n"
            "    def next_backend(self) -> Optional[str]:\n"
            "        if not self.weights:\n"
            "            return None\n"
            "        best = ''\n"
            "        best_val = -10**18\n"
            "        for k, w in self.weights.items():\n"
            "            self.cur[k] += w\n"
            "            if self.cur[k] > best_val:\n"
            "                best_val = self.cur[k]\n"
            "                best = k\n"
            "        self.cur[best] -= self.total\n"
            "        return best\n"
        ),
    ),
    _mk_dm(
        "dist_raft_heartbeat_resync_state",
        "distributed_systems",
        "medium",
        "Raft Leader `nextIndex` Backtracking & Majority `matchIndex` Tracker",
        "Implement `update_follower_progress(next_idx: int, match_idx: int, success: bool, sent_prev_idx: int, sent_count: int) -> tuple[int, int]` advancing `match_idx = max(match_idx, sent_prev_idx + sent_count)` and `next_idx = match_idx + 1` on `success`, or decrementing `next_idx = max(1, next_idx - 1)` on failure.",
        "update_follower_progress",
        "O(1) time and O(1) space",
        ["distributed", "raft", "replication"],
        [
            "assert update_follower_progress(5, 4, True, 4, 3) == (8, 7)",
            "assert update_follower_progress(5, 2, False, 4, 1) == (4, 2)",
            "assert update_follower_progress(1, 0, False, 0, 0) == (1, 0)",
            "assert update_follower_progress(6, 5, True, 2, 1) == (6, 5)",
        ],
        (
            "1. On `success == True`, the follower confirmed prefix through `sent_prev_idx + sent_count`; take `max` with prior `match_idx` so stale out-of-order RPC responses never regress `match_idx`!\n"
            "2. Set `next_idx = match_idx + 1` so pipelined/retried heartbeats advance smoothly.\n"
            "3. On `success == False`, step `next_idx` backward bounded at `1` (`max(1, next_idx - 1)`).\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def update_follower_progress(\n"
            "    next_idx: int, match_idx: int, success: bool, sent_prev_idx: int, sent_count: int\n"
            ") -> Tuple[int, int]:\n"
            '    """Monotonically update Raft leader replication indices for a follower."""\n'
            "    if success:\n"
            "        new_match = max(match_idx, sent_prev_idx + sent_count)\n"
            "        return new_match + 1, new_match\n"
            "    return max(1, next_idx - 1), match_idx\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_g_counter",
        "distributed_systems",
        "easy",
        "State-Based CRDT: Grow-Only G-Counter Across Sharded Replicas",
        "Implement `GCounter` supporting `inc(replica, delta=1)`, `value() -> int`, `compare_leq(other) -> bool` (partial-order causality check `self <= other`), and `merge(other)` via pointwise `max`.",
        "GCounter",
        "O(1) inc and O(R) merge/value",
        ["distributed", "crdt", "g-counter"],
        [
            "a, b = GCounter(), GCounter(); a.inc('r1', 3); b.inc('r1', 5); b.inc('r2', 2); assert a.compare_leq(b) and not b.compare_leq(a) and a.merge(b).value() == 7",
            "a = GCounter(); a.inc('r1', 2); assert a.merge(a).value() == 2",
            "a = GCounter(); a.inc('r1', -5); assert a.value() == 0",
            "assert GCounter().value() == 0",
        ],
        (
            "1. Store strictly non-negative counts per replica in `counts: dict[str, int]` (ignoring non-positive increments to preserve monotonicity!).\n"
            "2. Semilattice partial-order invariant: `a <= b` iff `a.counts[r] <= b.counts.get(r, 0)` for every replica `r`.\n"
            "3. `merge` takes pointwise maximum across all replica keys.\n"
            "4. Complexity: O(1) update, O(R) compare/merge/value."
        ),
        (
            "from typing import Dict\n\n\n"
            "class GCounter:\n"
            '    """Monotonic Grow-Only Counter CRDT with partial-order check."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.counts: Dict[str, int] = {}\n\n"
            "    def inc(self, replica: str, delta: int = 1) -> None:\n"
            "        if delta > 0:\n"
            "            self.counts[replica] = self.counts.get(replica, 0) + delta\n\n"
            "    def value(self) -> int:\n"
            "        return sum(self.counts.values())\n\n"
            "    def compare_leq(self, other: 'GCounter') -> bool:\n"
            "        return all(v <= other.counts.get(k, 0) for k, v in self.counts.items())\n\n"
            "    def merge(self, other: 'GCounter') -> 'GCounter':\n"
            "        out = GCounter()\n"
            "        for r in set(self.counts) | set(other.counts):\n"
            "            out.counts[r] = max(self.counts.get(r, 0), other.counts.get(r, 0))\n"
            "        return out\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_lww_register",
        "distributed_systems",
        "easy",
        "Last-Write-Wins Register (LWW-Register) with Replica Tie-Break",
        "Implement `LWWRegister(value=None, ts=0, replica='')` supporting `write(value, ts, replica)` (overwrites iff `(ts, replica) > (self.ts, self.replica)`), `read()`, and `merge(other)`.",
        "LWWRegister",
        "O(1) time and O(1) space",
        ["distributed", "crdt", "lww-register"],
        [
            "r = LWWRegister(); r.write('a', 5, 'r1'); r.write('b', 4, 'r2'); assert r.read() == 'a'",
            "r1, r2 = LWWRegister(), LWWRegister(); r1.write('x', 5, 'a'); r2.write('y', 5, 'b'); assert r1.merge(r2).read() == r2.merge(r1).read() == 'y'",
            "r = LWWRegister('init', 1, 'r0'); assert r.read() == 'init'",
            "r = LWWRegister(); assert r.read() is None",
        ],
        (
            "1. Pair scalar timestamp `ts` with globally unique `replica` ID into total-order tuple `(ts, replica)` so concurrent equal-timestamp writes converge identically across all nodes!\n"
            "2. Convergence invariant: `merge` selects whichever state has the larger `(ts, replica)` tuple.\n"
            "3. Handle uninitialized `None` reads cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Any\n\n\n"
            "class LWWRegister:\n"
            '    """Last-Write-Wins Register CRDT with deterministic replica tie-breaking."""\n\n'
            "    def __init__(self, value: Any = None, ts: int = 0, replica: str = '') -> None:\n"
            "        self.value = value\n"
            "        self.ts = ts\n"
            "        self.replica = replica\n\n"
            "    def write(self, value: Any, ts: int, replica: str) -> None:\n"
            "        if (ts, replica) > (self.ts, self.replica):\n"
            "            self.value = value\n"
            "            self.ts = ts\n"
            "            self.replica = replica\n\n"
            "    def read(self) -> Any:\n"
            "        return self.value\n\n"
            "    def merge(self, other: 'LWWRegister') -> 'LWWRegister':\n"
            "        if (other.ts, other.replica) >= (self.ts, self.replica):\n"
            "            return LWWRegister(other.value, other.ts, other.replica)\n"
            "        return LWWRegister(self.value, self.ts, self.replica)\n"
        ),
    ),
    _mk_dm(
        "dist_write_ahead_log_segment_compactor",
        "distributed_systems",
        "medium",
        "Distributed Replicated Log Prefix Compactor & Snapshot Offset Manager",
        "Implement `compact_wal_segments(segments: list[tuple[int, int, int]], snapshot_up_to: int) -> list[tuple[int, int, int]]` where each segment is `(start_idx, end_idx, bytes)`. Drop segments strictly superseded (`end_idx <= snapshot_up_to`) and preserve active/straddling segments in order.",
        "compact_wal_segments",
        "O(S) time and O(S) space",
        ["distributed", "wal", "compaction"],
        [
            "assert compact_wal_segments([(1, 10, 100), (11, 20, 120), (21, 30, 90)], 20) == [(21, 30, 90)]",
            "assert compact_wal_segments([(1, 10, 100), (11, 20, 120)], 15) == [(11, 20, 120)]",
            "assert compact_wal_segments([(1, 5, 50)], 10) == []",
            "assert compact_wal_segments([], 10) == []",
        ],
        (
            "1. Snapshot compaction invariant: a segment `(start, end, size)` is safe to reclaim ONLY when `end <= snapshot_up_to` so every uncommitted/un-snapshotted index stays durable!\n"
            "2. Preserve segments straddling `snapshot_up_to` (`start <= snapshot_up_to < end`).\n"
            "3. Handle empty segment lists and full compaction cleanly.\n"
            "4. Complexity: O(S) time and O(S) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compact_wal_segments(\n"
            "    segments: List[Tuple[int, int, int]], snapshot_up_to: int\n"
            ") -> List[Tuple[int, int, int]]:\n"
            '    """Retain WAL segments still needed beyond snapshot_up_to."""\n'
            "    return [seg for seg in segments if seg[1] > snapshot_up_to]\n"
        ),
    ),
    _mk_dm(
        "dist_counting_bloom_filter",
        "distributed_systems",
        "medium",
        "Counting Bloom Filter Supporting Safe Deletion Without False Negatives",
        "Implement `CountingBloomFilter(num_counters: int, num_hashes: int)` with `add(item)`, `remove(item) -> bool` (decrements counters iff `might_contain(item)` is True), and `might_contain(item) -> bool`.",
        "CountingBloomFilter",
        "O(k) per operation and O(M) counter space",
        ["distributed", "bloom-filter", "counting-bloom"],
        [
            "cbf = CountingBloomFilter(64, 3); cbf.add('alpha'); cbf.add('beta'); assert cbf.might_contain('alpha') and cbf.remove('alpha') and not cbf.might_contain('alpha') and cbf.might_contain('beta')",
            "cbf = CountingBloomFilter(64, 3); assert not cbf.remove('missing')",
            "cbf = CountingBloomFilter(64, 3); cbf.add('dup'); cbf.add('dup'); cbf.remove('dup'); assert cbf.might_contain('dup')",
            "cbf = CountingBloomFilter(32, 2); assert not cbf.might_contain('x')",
        ],
        (
            "1. Replace single bits with integer counters in `self.counters` so insertions increment and deletions safely decrement without clearing shared bits used by colliding keys!\n"
            "2. Guard `remove`: decrement ONLY if all `k` hashed counters are currently `> 0` so deleting a never-inserted key cannot corrupt overlapping items.\n"
            "3. Use Kirsch-Mitzenmacher double-hashing `(h1 + i * h2) % m`.\n"
            "4. Complexity: O(k) per add/remove/query and O(m) space."
        ),
        (
            "import hashlib\nfrom typing import List\n\n\n"
            "class CountingBloomFilter:\n"
            '    """Deletion-capable Counting Bloom Filter over SHA-256 double-hashing."""\n\n'
            "    def __init__(self, num_counters: int = 128, num_hashes: int = 3) -> None:\n"
            "        self.m = max(8, num_counters)\n"
            "        self.k = max(1, num_hashes)\n"
            "        self.counters: List[int] = [0] * self.m\n\n"
            "    def _indices(self, item: str) -> List[int]:\n"
            "        d = hashlib.sha256(item.encode('utf-8')).digest()\n"
            "        h1 = int.from_bytes(d[:8], 'big')\n"
            "        h2 = int.from_bytes(d[8:16], 'big') | 1\n"
            "        return [(h1 + i * h2) % self.m for i in range(self.k)]\n\n"
            "    def add(self, item: str) -> None:\n"
            "        for idx in self._indices(item):\n"
            "            self.counters[idx] += 1\n\n"
            "    def might_contain(self, item: str) -> bool:\n"
            "        return all(self.counters[idx] > 0 for idx in self._indices(item))\n\n"
            "    def remove(self, item: str) -> bool:\n"
            "        idxs = self._indices(item)\n"
            "        if not all(self.counters[idx] > 0 for idx in idxs):\n"
            "            return False\n"
            "        for idx in idxs:\n"
            "            self.counters[idx] -= 1\n"
            "        return True\n"
        ),
    ),
    _mk_dm(
        "dist_consistent_hash_bounded_loads",
        "distributed_systems",
        "hard",
        "Consistent Hashing with Bounded Loads (`ceil(total_load * (1+eps) / N)`)",
        "Given sorted virtual ring `[(pos, node)]`, `loads: dict[str, int]`, `cap: int`, and key `k`, probe clockwise around the ring from `bisect_left` until finding the first node with `loads[node] < cap`, returning that `node` (or `None` if all nodes are saturated).",
        "route_bounded_load",
        "O(log R + R) worst-case probe and O(1) space",
        ["distributed", "consistent-hashing", "bounded-load"],
        [
            "ring = [(10, 'n1'), (50, 'n2'), (90, 'n3')]; assert route_bounded_load(ring, {'n1': 2, 'n2': 0, 'n3': 0}, cap=2, key_hash=5) == 'n2'",
            "ring = [(10, 'n1'), (50, 'n2')]; assert route_bounded_load(ring, {'n1': 2, 'n2': 2}, cap=2, key_hash=5) is None",
            "ring = [(10, 'n1'), (50, 'n2')]; assert route_bounded_load(ring, {'n1': 0, 'n2': 2}, cap=2, key_hash=80) == 'n1'",
            "assert route_bounded_load([], {}, cap=2, key_hash=1) is None",
        ],
        (
            "1. Locate initial ring slot `start = bisect_left(positions, key_hash) % len(ring)`.\n"
            "2. Bounded-load invariant: walk at most `len(ring)` clockwise slots `(start + step) % len(ring)` returning the first server whose `loads.get(node, 0) < cap`!\n"
            "3. Handle empty rings, wraparound past end of ring, and all-saturated fallback (`None`).\n"
            "4. Complexity: O(log R + R) time and O(1) extra space."
        ),
        (
            "import bisect\nfrom typing import Dict, List, Optional, Tuple\n\n\n"
            "def route_bounded_load(\n"
            "    ring: List[Tuple[int, str]], loads: Dict[str, int], cap: int, key_hash: int\n"
            ") -> Optional[str]:\n"
            '    """Probe clockwise on a consistent hash ring until finding a node under load cap."""\n'
            "    n = len(ring)\n"
            "    if n == 0 or cap <= 0:\n"
            "        return None\n"
            "    positions = [p for p, _ in ring]\n"
            "    start = bisect.bisect_left(positions, key_hash) % n\n"
            "    for step in range(n):\n"
            "        node = ring[(start + step) % n][1]\n"
            "        if loads.get(node, 0) < cap:\n"
            "            return node\n"
            "    return None\n"
        ),
    ),
    _mk_dm(
        "dist_sliding_window_counter_hybrid",
        "distributed_systems",
        "medium",
        "Sliding Window Counter Hybrid Rate Limiter (Weighted Previous Bucket)",
        "Implement `SlidingCounterLimiter(limit: int, window_sec: float)` keeping only two buckets (`prev_count`, `cur_count`) per key: estimate rolling load as `prev_count * (1 - elapsed_frac) + cur_count` and admit iff `est + 1 <= limit`.",
        "SlidingCounterLimiter",
        "O(1) time and O(keys) space",
        ["distributed", "rate-limiter", "sliding-counter"],
        [
            "sc = SlidingCounterLimiter(10, 10.0); [sc.allow('u', 1.0) for _ in range(10)]; assert not sc.allow('u', 5.0)",
            "sc = SlidingCounterLimiter(10, 10.0); [sc.allow('u', 1.0) for _ in range(10)]; assert not sc.allow('u', 10.5) and sc.allow('u', 12.0)",
            "sc = SlidingCounterLimiter(5, 10.0); assert sc.allow('a', 0.0) and sc.allow('b', 0.0)",
            "sc = SlidingCounterLimiter(10, 10.0); [sc.allow('u', 0.0) for _ in range(10)]; assert sc.allow('u', 25.0)",
        ],
        (
            "1. Map timestamp `now_sec` to fixed window index `win = int(now_sec // window_sec)` and fractional progress `frac = (now_sec - win * window_sec) / window_sec`.\n"
            "2. State transition invariant: advancing by `1` window rotates `prev_count = cur_count, cur_count = 0`; advancing `>= 2` windows clears both to `0`!\n"
            "3. Admit iff `prev_count * (1.0 - frac) + cur_count + 1 <= limit + 1e-9`.\n"
            "4. Complexity: O(1) time and O(keys) constant-per-user space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "class SlidingCounterLimiter:\n"
            '    """O(1)-memory sliding-window counter hybrid rate limiter."""\n\n'
            "    def __init__(self, limit: int, window_sec: float) -> None:\n"
            "        self.limit = int(limit)\n"
            "        self.window_sec = float(window_sec)\n"
            "        self._state: Dict[str, Tuple[int, int, int]] = {}\n\n"
            "    def allow(self, key: str, now_sec: float) -> bool:\n"
            "        if self.limit <= 0 or self.window_sec <= 0:\n"
            "            return False\n"
            "        win = int(now_sec // self.window_sec)\n"
            "        frac = (now_sec - win * self.window_sec) / self.window_sec\n"
            "        cur_win, prev_c, cur_c = self._state.get(key, (win, 0, 0))\n"
            "        if win == cur_win + 1:\n"
            "            prev_c, cur_c, cur_win = cur_c, 0, win\n"
            "        elif win > cur_win + 1:\n"
            "            prev_c, cur_c, cur_win = 0, 0, win\n"
            "        est = prev_c * (1.0 - frac) + cur_c\n"
            "        if est + 1.0 <= self.limit + 1e-9:\n"
            "            self._state[key] = (cur_win, prev_c, cur_c + 1)\n"
            "            return True\n"
            "        self._state[key] = (cur_win, prev_c, cur_c)\n"
            "        return False\n"
        ),
    ),
    _mk_dm(
        "dist_outbox_cdc_dispatcher",
        "distributed_systems",
        "medium",
        "Transactional Outbox Relay with Ordering Per Aggregate & Retry Cap",
        "Given outbox rows `[(seq, aggregate_id, attempts, status)]` (`status` in `'PENDING'|'SENT'|'FAILED'`), select dispatchable pending rows (`attempts < max_attempts`) preserving strict FIFO head-of-line order per `aggregate_id` (if an earlier seq for `aggregate_id` failed/exhausted, block later events of that same aggregate while permitting other aggregates!).",
        "select_outbox_batch",
        "O(N log N) time and O(N) space",
        ["distributed", "outbox", "cdc", "ordering"],
        [
            "rows = [(1, 'ord-1', 0, 'SENT'), (2, 'ord-1', 0, 'PENDING'), (3, 'ord-1', 3, 'PENDING'), (4, 'ord-1', 0, 'PENDING'), (5, 'ord-2', 0, 'PENDING')]; assert select_outbox_batch(rows, max_attempts=3) == [2, 5]",
            "assert select_outbox_batch([(1, 'a', 3, 'PENDING'), (2, 'a', 0, 'PENDING')], 3) == []",
            "assert select_outbox_batch([], 3) == []",
            "assert select_outbox_batch([(1, 'a', 0, 'FAILED'), (2, 'a', 0, 'PENDING'), (3, 'b', 0, 'PENDING')], 3) == [3]",
        ],
        (
            "1. Sort outbox rows by `seq` ascending and track `blocked_aggs: set[str]`.\n"
            "2. Per-aggregate causal invariant: once an aggregate hits a `FAILED` row or a `PENDING` row at `attempts >= max_attempts`, add `aggregate_id` to `blocked_aggs` — or after selecting a `PENDING` row? Wait: if an aggregate has multiple ready `PENDING` rows `(2, ord-1)` and `(3, ord-1)` without failure, check whether `(3)` is blocked by `(3 >= max_attempts)` so `(4)` is blocked!\n"
            "3. Wait: only an exhausted/failed row halts subsequent events of that `aggregate_id`; independent aggregates stay unblocked.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def select_outbox_batch(\n"
            "    rows: List[Tuple[int, str, int, str]], max_attempts: int = 3\n"
            ") -> List[int]:\n"
            '    """Select dispatchable outbox sequence IDs honoring per-aggregate head-of-line order."""\n'
            "    blocked: Set[str] = set()\n"
            "    ready: List[int] = []\n"
            "    for seq, agg, attempts, status in sorted(rows, key=lambda r: r[0]):\n"
            "        if agg in blocked:\n"
            "            continue\n"
            "        if status == 'SENT':\n"
            "            continue\n"
            "        if status == 'FAILED' or attempts >= max_attempts:\n"
            "            blocked.add(agg)\n"
            "            continue\n"
            "        if status == 'PENDING':\n"
            "            ready.append(seq)\n"
            "    return ready\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_lww_map_nested",
        "distributed_systems",
        "medium",
        "Replicated LWW-Map with Tombstones & Garbage-Collectable Cutoff",
        "Implement `LWWMap` supporting `set(key, val, ts, replica)`, `delete(key, ts, replica)`, `get(key)`, `merge(other)`, and `gc_tombstones(safe_ts)` purging deleted keys whose `(ts)` is `<= safe_ts`.",
        "LWWMap",
        "O(1) ops, O(K) merge and GC",
        ["distributed", "crdt", "tombstone-gc"],
        [
            "m = LWWMap(); m.set('k', 1, 10, 'r1'); m.delete('k', 12, 'r1'); assert m.get('k') is None; m.gc_tombstones(12); assert 'k' not in m.entries",
            "m1, m2 = LWWMap(), LWWMap(); m1.set('k', 'old', 5, 'a'); m2.delete('k', 7, 'b'); assert m1.merge(m2).get('k') is None",
            "m1, m2 = LWWMap(), LWWMap(); m1.delete('k', 7, 'a'); m2.set('k', 'new', 8, 'b'); assert m1.merge(m2).get('k') == 'new'",
            "m = LWWMap(); m.set('a', 1, 20, 'r1'); m.delete('b', 15, 'r1'); m.gc_tombstones(10); assert 'b' in m.entries",
        ],
        (
            "1. Represent every entry uniformly as `(is_deleted, value, ts, replica)` ordered by `(ts, replica, is_deleted)` (or strictly `(ts, replica)` with delete-bias on ties? Here distinct `ts` or delete wins on equal `(ts, replica)`!).\n"
            "2. Tombstone GC invariant: purge entries ONLY when `is_deleted` is True AND `ts <= safe_ts` so live keys are never deleted.\n"
            "3. Commutative `merge` retains whichever entry has the larger `(ts, replica, is_deleted)`.\n"
            "4. Complexity: O(1) get/set/delete and O(K) merge/GC."
        ),
        (
            "from typing import Any, Dict, Optional, Tuple\n\n\n"
            "class LWWMap:\n"
            '    """Last-Write-Wins key-value map CRDT with safe tombstone garbage collection."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.entries: Dict[str, Tuple[int, str, bool, Any]] = {}\n\n"
            "    def set(self, key: str, value: Any, ts: int, replica: str = 'r0') -> None:\n"
            "        cand = (ts, replica, False, value)\n"
            "        cur = self.entries.get(key)\n"
            "        if cur is None or (cand[0], cand[1], cand[2]) > (cur[0], cur[1], cur[2]):\n"
            "            self.entries[key] = cand\n\n"
            "    def delete(self, key: str, ts: int, replica: str = 'r0') -> None:\n"
            "        cand = (ts, replica, True, None)\n"
            "        cur = self.entries.get(key)\n"
            "        if cur is None or (cand[0], cand[1], cand[2]) > (cur[0], cur[1], cur[2]):\n"
            "            self.entries[key] = cand\n\n"
            "    def get(self, key: str) -> Optional[Any]:\n"
            "        cur = self.entries.get(key)\n"
            "        if cur is None or cur[2]:\n"
            "            return None\n"
            "        return cur[3]\n\n"
            "    def gc_tombstones(self, safe_ts: int) -> int:\n"
            "        dead = [k for k, (ts, _r, is_del, _v) in self.entries.items() if is_del and ts <= safe_ts]\n"
            "        for k in dead:\n"
            "            del self.entries[k]\n"
            "        return len(dead)\n\n"
            "    def merge(self, other: 'LWWMap') -> 'LWWMap':\n"
            "        out = LWWMap()\n"
            "        for src in (self.entries, other.entries):\n"
            "            for k, v in src.items():\n"
            "                cur = out.entries.get(k)\n"
            "                if cur is None or v[:3] > cur[:3]:\n"
            "                    out.entries[k] = v\n"
            "        return out\n"
        ),
    ),
    _mk_dm(
        "dist_raft_snapshot_install",
        "distributed_systems",
        "medium",
        "Raft `InstallSnapshot` Follower Truncation & Offset Alignment",
        "Given follower `log: list[tuple[int, str]]` with `base_idx: int` (1-indexed first entry offset = `base_idx + 1`), `last_included_idx`, `last_included_term`, discard log prefix up to `last_included_idx`: if follower contains matching `(idx, term)`, retain suffix after `last_included_idx`; otherwise wipe log and set `base_idx = last_included_idx`.",
        "apply_install_snapshot",
        "O(L) time and O(L) space",
        ["distributed", "raft", "snapshot"],
        [
            "b, lg = apply_install_snapshot(0, [(1, 'a'), (2, 'b'), (2, 'c')], 2, 2); assert b == 2 and lg == [(2, 'c')]",
            "b, lg = apply_install_snapshot(0, [(1, 'a'), (1, 'bad'), (1, 'c')], 2, 2); assert b == 2 and lg == []",
            "b, lg = apply_install_snapshot(5, [(2, 'x')], 3, 2); assert b == 5 and lg == [(2, 'x')]",
            "b, lg = apply_install_snapshot(0, [(1, 'a')], 5, 3); assert b == 5 and lg == []",
        ],
        (
            "1. Ignore stale snapshot if `last_included_idx <= base_idx`, preserving `(base_idx, log)` untouched.\n"
            "2. Check local offset `rel = last_included_idx - base_idx - 1`: if `0 <= rel < len(log)` and `log[rel][0] == last_included_term`, keep `log[rel + 1:]` advancing `base_idx = last_included_idx`!\n"
            "3. Otherwise the snapshot supersedes/conflicts with the entire tail -> clear `log = []` and set `base_idx = last_included_idx`.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def apply_install_snapshot(\n"
            "    base_idx: int,\n"
            "    log: List[Tuple[int, str]],\n"
            "    last_included_idx: int,\n"
            "    last_included_term: int,\n"
            ") -> Tuple[int, List[Tuple[int, str]]]:\n"
            '    """Compact or reset follower Raft log upon receiving InstallSnapshot."""\n'
            "    if last_included_idx <= base_idx:\n"
            "        return base_idx, list(log)\n"
            "    rel = last_included_idx - base_idx - 1\n"
            "    if 0 <= rel < len(log) and log[rel][0] == last_included_term:\n"
            "        return last_included_idx, list(log[rel + 1:])\n"
            "    return last_included_idx, []\n"
        ),
    ),
    _mk_dm(
        "dist_consistent_replication_placement",
        "distributed_systems",
        "medium",
        "Rack-Aware `N`-Way Replica Placement Selecting Distinct Failure Domains",
        "Given key `k`, sorted consistent ring `[(pos, node_id, rack_id)]`, and replication factor `rf`, scan clockwise from `bisect_left` collecting up to `rf` distinct `node_id`s from distinct `rack_id`s first, falling back to additional nodes on already-used racks ONLY if fewer than `rf` distinct racks exist.",
        "select_rack_aware_replicas",
        "O(log R + R) time and O(rf) space",
        ["distributed", "replication", "rack-aware"],
        [
            "ring = [(10, 'n1', 'rA'), (20, 'n2', 'rA'), (30, 'n3', 'rB'), (40, 'n4', 'rC')]; assert select_rack_aware_replicas(ring, 5, 3) == ['n1', 'n3', 'n4']",
            "ring = [(10, 'n1', 'rA'), (20, 'n2', 'rA'), (30, 'n3', 'rB')]; assert select_rack_aware_replicas(ring, 5, 3) == ['n1', 'n3', 'n2']",
            "assert select_rack_aware_replicas([], 10, 3) == []",
            "ring = [(10, 'n1', 'rA'), (20, 'n1', 'rA'), (30, 'n2', 'rB')]; assert select_rack_aware_replicas(ring, 15, 2) == ['n1', 'n2']",
        ],
        (
            "1. Pass 1 (strict rack diversity): walk clockwise from `bisect_left` picking nodes whose `rack` and `node_id` have not yet been selected, stopping at `rf`.\n"
            "2. Pass 2 (graceful degradation): if fewer than `rf` replicas were placed because fewer than `rf` distinct racks exist, do a second clockwise sweep accepting distinct `node_id`s regardless of rack!\n"
            "3. Handle virtual-node rings (duplicate `node_id` entries) cleanly.\n"
            "4. Complexity: O(log R + R) time and O(rf) space."
        ),
        (
            "import bisect\nfrom typing import List, Set, Tuple\n\n\n"
            "def select_rack_aware_replicas(\n"
            "    ring: List[Tuple[int, str, str]], key_hash: int, rf: int\n"
            ") -> List[str]:\n"
            '    """Pick rf replicas preferring distinct failure-domain racks before fallback."""\n'
            "    n = len(ring)\n"
            "    if n == 0 or rf <= 0:\n"
            "        return []\n"
            "    positions = [p for p, _, _ in ring]\n"
            "    start = bisect.bisect_left(positions, key_hash) % n\n"
            "    chosen: List[str] = []\n"
            "    seen_nodes: Set[str] = set()\n"
            "    seen_racks: Set[str] = set()\n"
            "    for step in range(n):\n"
            "        _, node, rack = ring[(start + step) % n]\n"
            "        if node not in seen_nodes and rack not in seen_racks:\n"
            "            chosen.append(node)\n"
            "            seen_nodes.add(node)\n"
            "            seen_racks.add(rack)\n"
            "            if len(chosen) == rf:\n"
            "                return chosen\n"
            "    for step in range(n):\n"
            "        _, node, _rack = ring[(start + step) % n]\n"
            "        if node not in seen_nodes:\n"
            "            chosen.append(node)\n"
            "            seen_nodes.add(node)\n"
            "            if len(chosen) == rf:\n"
            "                break\n"
            "    return chosen\n"
        ),
    ),
    _mk_dm(
        "dist_read_repair_lww_reconciler",
        "distributed_systems",
        "medium",
        "Dynamo Read-Repair Reconciler Computing Winning Value & Stale Replicas",
        "Given replica read responses `{node_id: (value, ts, node_tie)}` (`None` means missing key), select the winning `(value, ts, node_tie)` with maximum `(ts, node_tie)` and return `{'winner': value, 'ts': max_ts, 'repair_targets': sorted_stale_nodes}` for asynchronous read-repair.",
        "compute_read_repair",
        "O(R log R) time and O(R) space",
        ["distributed", "read-repair", "dynamo"],
        [
            "assert compute_read_repair({'n1': ('v1', 10, 'n1'), 'n2': ('v2', 12, 'n2'), 'n3': None}) == {'winner': 'v2', 'ts': 12, 'repair_targets': ['n1', 'n3']}",
            "assert compute_read_repair({'n1': ('a', 5, 'n1'), 'n2': ('a', 5, 'n1')}) == {'winner': 'a', 'ts': 5, 'repair_targets': []}",
            "assert compute_read_repair({'n1': None, 'n2': None}) == {'winner': None, 'ts': 0, 'repair_targets': []}",
            "assert compute_read_repair({'n1': ('x', 5, 'a'), 'n2': ('y', 5, 'b')}) == {'winner': 'y', 'ts': 5, 'repair_targets': ['n1']}",
        ],
        (
            "1. Filter present responses (`resp is not None`); if none exist, return `winner=None`, `ts=0`, and empty repairs.\n"
            "2. Winning version invariant: pick `best = max(present, key=lambda r: (r[1], r[2]))` so concurrent same-timestamp versions resolve identically via tie-breaker.\n"
            "3. Any replica returning `None` or `(val, ts, tie)` with `(ts, tie) != (best[1], best[2])` needs repair.\n"
            "4. Complexity: O(R log R) time and O(R) space."
        ),
        (
            "from typing import Any, Dict, Optional, Tuple\n\n\n"
            "def compute_read_repair(\n"
            "    responses: Dict[str, Optional[Tuple[Any, int, str]]]\n"
            ") -> Dict[str, Any]:\n"
            '    """Identify highest-version read-repair winner and stale target nodes."""\n'
            "    present = [v for v in responses.values() if v is not None]\n"
            "    if not present:\n"
            "        return {'winner': None, 'ts': 0, 'repair_targets': []}\n"
            "    best = max(present, key=lambda x: (x[1], x[2]))\n"
            "    targets = sorted(\n"
            "        node for node, v in responses.items()\n"
            "        if v is None or (v[1], v[2]) != (best[1], best[2])\n"
            "    )\n"
            "    return {'winner': best[0], 'ts': best[1], 'repair_targets': targets}\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_twop_set",
        "distributed_systems",
        "easy",
        "State-Based Two-Phase Set (2P-Set) CRDT Where Removals Are Permanent",
        "Implement `TwoPSet` tracking monotonic `adds: set[str]` and `removes: set[str]` (`contains` iff in `adds - removes`), with set-union `merge(other)` ensuring an item once removed can never return.",
        "TwoPSet",
        "O(1) add/remove/contains and O(N) merge",
        ["distributed", "crdt", "2p-set"],
        [
            "s = TwoPSet(); s.add('a'); s.remove('a'); s.add('a'); assert not s.contains('a')",
            "a, b = TwoPSet(), TwoPSet(); a.add('x'); b.add('x'); b.remove('x'); assert not a.merge(b).contains('x')",
            "s = TwoPSet(); s.add('a'); s.add('b'); assert s.elements() == {'a', 'b'}",
            "assert TwoPSet().elements() == set()",
        ],
        (
            "1. Represent state as two grow-only sets `adds` and `removes`.\n"
            "2. Permanent-tombstone invariant: `add` only updates `adds`, `remove` only updates `removes` (note: in standard 2P-Set removing before or after add permanently hides `elem` once `adds` includes it), and membership is `adds - removes`.\n"
            "3. `merge` takes pairwise set union, guaranteeing commutativity and idempotency.\n"
            "4. Complexity: O(1) mutation and O(N) merge space/time."
        ),
        (
            "from typing import Set\n\n\n"
            "class TwoPSet:\n"
            '    """Two-Phase Set CRDT with permanent tombstones."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.adds: Set[str] = set()\n"
            "        self.removes: Set[str] = set()\n\n"
            "    def add(self, elem: str) -> None:\n"
            "        self.adds.add(elem)\n\n"
            "    def remove(self, elem: str) -> None:\n"
            "        if elem in self.adds:\n"
            "            self.removes.add(elem)\n\n"
            "    def contains(self, elem: str) -> bool:\n"
            "        return elem in self.adds and elem not in self.removes\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return self.adds - self.removes\n\n"
            "    def merge(self, other: 'TwoPSet') -> 'TwoPSet':\n"
            "        out = TwoPSet()\n"
            "        out.adds = self.adds | other.adds\n"
            "        out.removes = self.removes | other.removes\n"
            "        return out\n"
        ),
    ),
    _mk_dm(
        "dist_backpressure_ring_queue",
        "distributed_systems",
        "easy",
        "Bounded Async Queue with `DROP_OLDEST` / `REJECT_NEW` Backpressure Policies",
        "Implement `BoundedDropQueue(capacity: int, policy: str = 'REJECT_NEW')` supporting `push(item) -> tuple[bool, int]` returning `(accepted, dropped_total)` and `pop() -> Any`.",
        "BoundedDropQueue",
        "O(1) per push/pop and O(capacity) space",
        ["distributed", "backpressure", "bounded-queue"],
        [
            "q = BoundedDropQueue(2, 'DROP_OLDEST'); q.push(1); q.push(2); ok, d = q.push(3); assert ok and d == 1 and q.pop() == 2 and q.pop() == 3",
            "q = BoundedDropQueue(2, 'REJECT_NEW'); q.push(1); q.push(2); ok, d = q.push(3); assert not ok and d == 1 and q.pop() == 1",
            "q = BoundedDropQueue(1, 'REJECT_NEW'); assert q.pop() is None",
            "q = BoundedDropQueue(0, 'REJECT_NEW'); assert q.push(1) == (False, 1)",
        ],
        (
            "1. Store queued elements in `collections.deque` so both left eviction and right insertion run in O(1).\n"
            "2. Backpressure invariant: when `len(dq) == capacity`, `'DROP_OLDEST'` evicts `dq.popleft()` before appending the fresh item, while `'REJECT_NEW'` drops the newcomer without disturbing queued work!\n"
            "3. Handle `capacity <= 0` and empty pops gracefully.\n"
            "4. Complexity: O(1) time and O(capacity) space."
        ),
        (
            "from collections import deque\nfrom typing import Any, Deque, Optional, Tuple\n\n\n"
            "class BoundedDropQueue:\n"
            '    """Fixed-capacity queue supporting DROP_OLDEST or REJECT_NEW backpressure."""\n\n'
            "    def __init__(self, capacity: int, policy: str = 'REJECT_NEW') -> None:\n"
            "        self.capacity = max(0, capacity)\n"
            "        self.policy = policy\n"
            "        self._dq: Deque[Any] = deque()\n"
            "        self.dropped = 0\n\n"
            "    def push(self, item: Any) -> Tuple[bool, int]:\n"
            "        if self.capacity == 0:\n"
            "            self.dropped += 1\n"
            "            return False, self.dropped\n"
            "        if len(self._dq) >= self.capacity:\n"
            "            self.dropped += 1\n"
            "            if self.policy == 'DROP_OLDEST':\n"
            "                self._dq.popleft()\n"
            "                self._dq.append(item)\n"
            "                return True, self.dropped\n"
            "            return False, self.dropped\n"
            "        self._dq.append(item)\n"
            "        return True, self.dropped\n\n"
            "    def pop(self) -> Optional[Any]:\n"
            "        return self._dq.popleft() if self._dq else None\n"
        ),
    ),
    _mk_dm(
        "dist_partition_heartbeat_quorum",
        "distributed_systems",
        "medium",
        "Majority-Partition Liveness Detector Step-Down on Minority Split",
        "Given `peers: list[str]`, `last_seen: dict[str, float]`, `now: float`, `lease_timeout: float`, and `self_id`, count reachable nodes (`now - last_seen[p] < lease_timeout`, always counting `self_id`) and return `{'reachable': int, 'quorum_needed': int, 'can_serve_leader': bool}` so minority partitions step down!",
        "check_leader_quorum",
        "O(P) time and O(1) space",
        ["distributed", "split-brain", "quorum"],
        [
            "assert check_leader_quorum(['n1','n2','n3'], {'n1':10.0,'n2':9.5,'n3':1.0}, 10.0, 2.0, 'n1')['can_serve_leader'] is True",
            "assert check_leader_quorum(['n1','n2','n3'], {'n1':10.0,'n2':1.0,'n3':1.0}, 10.0, 2.0, 'n1')['can_serve_leader'] is False",
            "assert check_leader_quorum(['n1'], {}, 5.0, 2.0, 'n1')['can_serve_leader'] is True",
            "assert check_leader_quorum(['n1','n2','n3','n4'], {'n1':10,'n2':9.5,'n3':1,'n4':1}, 10.0, 2.0, 'n1')['can_serve_leader'] is False",
        ],
        (
            "1. Compute `quorum_needed = len(peers) // 2 + 1` for strict majority.\n"
            "2. Split-brain invariant: count `self_id` plus every distinct peer whose `now - last_seen[p] < lease_timeout`; even-sized 4-node cluster needs `3` (2 is NOT a strict majority)!\n"
            "3. Handle single-node cluster cleanly.\n"
            "4. Complexity: O(P) time and O(1) extra space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def check_leader_quorum(\n"
            "    peers: List[str], last_seen: Dict[str, float], now: float, lease_timeout: float, self_id: str\n"
            ") -> Dict[str, Any]:\n"
            '    """Check whether leader maintains a strict majority lease quorum."""\n'
            "    quorum = len(peers) // 2 + 1\n"
            "    reachable = sum(\n"
            "        1 for p in peers\n"
            "        if p == self_id or (p in last_seen and (now - last_seen[p]) < lease_timeout)\n"
            "    )\n"
            "    return {'reachable': reachable, 'quorum_needed': quorum, 'can_serve_leader': reachable >= quorum}\n"
        ),
    ),
    _mk_dm(
        "dist_consistent_range_partition_router",
        "distributed_systems",
        "easy",
        "Sorted Range-Table Tablet Binary-Search Router (`[start, end)`)",
        "Given disjoint sorted tablet ranges `[(start_key, end_key_excl, shard_id)]` (`''` or `None` on `end_key_excl` represents `+inf`), find the owning `shard_id` for `key` in O(log T) using `bisect_right`.",
        "route_range_tablet",
        "O(log T) time and O(T) space",
        ["distributed", "range-sharding", "routing"],
        [
            "tabs = [('', 'm', 's1'), ('m', 'z', 's2'), ('z', None, 's3')]; assert route_range_tablet(tabs, 'apple') == 's1' and route_range_tablet(tabs, 'm') == 's2' and route_range_tablet(tabs, 'zz') == 's3'",
            "tabs = [('b', 'd', 's1')]; assert route_range_tablet(tabs, 'a') is None and route_range_tablet(tabs, 'd') is None",
            "assert route_range_tablet([], 'k') is None",
            "tabs = [('a', 'c', 's1'), ('c', 'f', 's2')]; assert route_range_tablet(tabs, 'c') == 's2'",
        ],
        (
            "1. Extract sorted `starts = [t[0] for t in tablets]` and probe `idx = bisect_right(starts, key) - 1`.\n"
            "2. Half-open range invariant: `idx >= 0` guarantees `start <= key`; verify `end is None or key < end` before returning `shard_id`!\n"
            "3. Handle gaps between ranges, empty tablet maps, and open-ended upper bounds (`None`).\n"
            "4. Complexity: O(log T) lookup time (given `starts`) and O(T) space."
        ),
        (
            "import bisect\nfrom typing import List, Optional, Tuple\n\n\n"
            "def route_range_tablet(\n"
            "    tablets: List[Tuple[str, Optional[str], str]], key: str\n"
            ") -> Optional[str]:\n"
            '    """Binary-search [start, end) range tablets to locate owning shard_id."""\n'
            "    if not tablets:\n"
            "        return None\n"
            "    starts = [t[0] for t in tablets]\n"
            "    idx = bisect.bisect_right(starts, key) - 1\n"
            "    if idx < 0:\n"
            "        return None\n"
            "    _s, end, shard = tablets[idx]\n"
            "    if end is None or key < end:\n"
            "        return shard\n"
            "    return None\n"
        ),
    ),
    _mk_dm(
        "dist_raft_heartbeat_batcher",
        "distributed_systems",
        "easy",
        "Micro-Batched WAL Group-Commit Partitioner (Size & Count Cap)",
        "Group ordered `(tx_id, payload_bytes)` write requests into flush batches such that each batch has at most `max_items` entries and total `<= max_bytes` (unless a single item exceeds `max_bytes`, which flushes alone as a singleton batch). Return list of `[tx_ids]`.",
        "group_commit_batches",
        "O(N) time and O(N) space",
        ["distributed", "group-commit", "wal"],
        [
            "assert group_commit_batches([('t1', 40), ('t2', 40), ('t3', 40)], 10, 90) == [['t1', 't2'], ['t3']]",
            "assert group_commit_batches([('t1', 10), ('t2', 10), ('t3', 10)], 2, 100) == [['t1', 't2'], ['t3']]",
            "assert group_commit_batches([('big', 200), ('small', 10)], 5, 100) == [['big'], ['small']]",
            "assert group_commit_batches([], 5, 100) == []",
        ],
        (
            "1. Maintain current batch `cur`, `cur_bytes`, flushing before appending whenever `len(cur) >= max_items` OR (`cur` non-empty and `cur_bytes + sz > max_bytes`).\n"
            "2. Single-oversize item invariant: allowing an empty `cur` to accept an item with `sz > max_bytes` prevents starvation or infinite splits!\n"
            "3. Flush trailing non-empty batch after loop termination.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def group_commit_batches(\n"
            "    writes: List[Tuple[str, int]], max_items: int, max_bytes: int\n"
            ") -> List[List[str]]:\n"
            '    """Pack ordered WAL writes into fsync group-commit batches."""\n'
            "    batches: List[List[str]] = []\n"
            "    cur: List[str] = []\n"
            "    cur_bytes = 0\n"
            "    for tid, sz in writes:\n"
            "        if cur and (len(cur) >= max_items or cur_bytes + sz > max_bytes):\n"
            "            batches.append(cur)\n"
            "            cur = []\n"
            "            cur_bytes = 0\n"
            "        cur.append(tid)\n"
            "        cur_bytes += sz\n"
            "    if cur:\n"
            "        batches.append(cur)\n"
            "    return batches\n"
        ),
    ),
    _mk_dm(
        "dist_sharded_hedged_request_router",
        "distributed_systems",
        "medium",
        "Hedged Request Latency Simulator Choosing Primary vs Backup Replica",
        "Given `(primary_ms, hedge_delay_ms, backup_ms)` per request in a list, compute `(p50_ms, p95_ms, extra_requests)` where a hedge fires ONLY if `primary_ms > hedge_delay_ms`, giving effective latency `min(primary_ms, hedge_delay_ms + backup_ms)` and incrementing `extra_requests`.",
        "simulate_hedged_requests",
        "O(N log N) time and O(N) space",
        ["distributed", "tail-latency", "hedged-requests"],
        [
            "res = simulate_hedged_requests([(10, 50, 12), (200, 50, 15)]); assert res['eff_latencies'] == [10, 65] and res['extra_requests'] == 1",
            "res = simulate_hedged_requests([(80, 50, 100)]); assert res['eff_latencies'] == [80] and res['extra_requests'] == 1",
            "res = simulate_hedged_requests([(50, 50, 5)]); assert res['eff_latencies'] == [50] and res['extra_requests'] == 0",
            "assert simulate_hedged_requests([]) == {'eff_latencies': [], 'extra_requests': 0, 'p95_ms': 0}",
        ],
        (
            "1. Tail-hedging invariant: fire backup request iff `primary_ms > hedge_delay_ms`; effective completion time is `min(primary_ms, hedge_delay_ms + backup_ms)`!\n"
            "2. Sort effective latencies to compute `p95_ms = sorted_lat[min(n-1, int(0.95 * (n - 1)))]` (or nearest-rank `ceil(0.95 * n) - 1`).\n"
            "3. Handle empty batches and exact `primary_ms == hedge_delay_ms` boundary cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\nfrom typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_hedged_requests(\n"
            "    requests: List[Tuple[int, int, int]]\n"
            ") -> Dict[str, Any]:\n"
            '    """Simulate hedged request tail-latency reduction and amplification cost."""\n'
            "    if not requests:\n"
            "        return {'eff_latencies': [], 'extra_requests': 0, 'p95_ms': 0}\n"
            "    eff: List[int] = []\n"
            "    extra = 0\n"
            "    for p_ms, hedge_ms, b_ms in requests:\n"
            "        if p_ms > hedge_ms:\n"
            "            extra += 1\n"
            "            eff.append(min(p_ms, hedge_ms + b_ms))\n"
            "        else:\n"
            "            eff.append(p_ms)\n"
            "    s = sorted(eff)\n"
            "    p95 = s[max(0, math.ceil(0.95 * len(s)) - 1)]\n"
            "    return {'eff_latencies': eff, 'extra_requests': extra, 'p95_ms': p95}\n"
        ),
    ),
    _mk_dm(
        "dist_consistent_hash_key_migration_cost",
        "distributed_systems",
        "medium",
        "Measure Consistent-Hash Migration Ratio Under Node Expansion",
        "Given `keys: list[str]`, `ring_before: ConsistentHashRing`-compatible or simple node lists `nodes_before`, `nodes_after`, and `vnodes`, place keys using `sha256` virtual ring and return `{'moved': int, 'total': int, 'ideal_max': float}` proving minimal key movement (`moved < total / len(nodes_after) * 2.5` for large samples).",
        "measure_ring_rebalance",
        "O((N*V + K) log(N*V)) time and O(N*V) space",
        ["distributed", "consistent-hashing", "rebalance"],
        [
            "res = measure_ring_rebalance([f'k{i}' for i in range(100)], ['a','b','c'], ['a','b','c','d'], vnodes=32); assert 10 <= res['moved'] <= 45 and res['total'] == 100",
            "res = measure_ring_rebalance(['k1','k2'], ['a','b'], ['a','b'], vnodes=8); assert res['moved'] == 0",
            "assert measure_ring_rebalance([], ['a'], ['a','b'])['total'] == 0",
            "assert measure_ring_rebalance(['k1'], ['a'], [], vnodes=8)['moved'] == 1",
        ],
        (
            "1. Build two sorted SHA-256 virtual-node rings (`before` and `after`) and lookup each key via `bisect_left` wraparound.\n"
            "2. Rebalance invariant: when adding 1 node to `K` nodes, consistent hashing moves ~`1/(K+1)` fraction of keys rather than reshuffling ~`100%` as modulo hashing does!\n"
            "3. Handle empty key list and empty target node list cleanly.\n"
            "4. Complexity: O((N*V + K) log(N*V)) time and O(N*V) space."
        ),
        (
            "import bisect\nimport hashlib\nfrom typing import Dict, List, Optional, Tuple\n\n\n"
            "def measure_ring_rebalance(\n"
            "    keys: List[str], nodes_before: List[str], nodes_after: List[str], vnodes: int = 16\n"
            ") -> Dict[str, float | int]:\n"
            '    """Measure exact key movement between two virtual-node consistent hash rings."""\n'
            "    def h64(s: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest()[:8], 'big')\n"
            "    def make_ring(nodes: List[str]) -> Tuple[List[int], List[str]]:\n"
            "        pts = sorted((h64(f'{n}#{v}'), n) for n in nodes for v in range(vnodes))\n"
            "        return [p for p, _ in pts], [n for _, n in pts]\n"
            "    def route(pos: List[int], owners: List[str], key: str) -> Optional[str]:\n"
            "        if not pos:\n"
            "            return None\n"
            "        i = bisect.bisect_left(pos, h64(key))\n"
            "        return owners[0 if i == len(pos) else i]\n"
            "    p1, o1 = make_ring(nodes_before)\n"
            "    p2, o2 = make_ring(nodes_after)\n"
            "    moved = sum(1 for k in keys if route(p1, o1, k) != route(p2, o2, k))\n"
            "    return {'moved': moved, 'total': len(keys), 'ratio': round(moved / len(keys), 4) if keys else 0.0}\n"
        ),
    ),
    _mk_dm(
        "dist_raft_heartbeat_timeout_jitter",
        "distributed_systems",
        "medium",
        "Heartbeat Watchdog & Election Timeout Partition Stability Checker",
        "Given `heartbeat_ms`, `election_min_ms`, `election_max_ms`, and `network_rtt_ms`, verify Raft's timing invariant `network_rtt_ms << heartbeat_ms * 2 < election_min_ms < election_max_ms` (specifically `election_min_ms >= 3 * heartbeat_ms` and `heartbeat_ms >= 2 * network_rtt_ms`), returning `{'healthy': bool, 'issues': list[str]}`.",
        "audit_raft_timings",
        "O(1) time and O(1) space",
        ["distributed", "raft", "timing-invariant"],
        [
            "assert audit_raft_timings(50, 200, 400, 10)['healthy'] is True",
            "assert audit_raft_timings(100, 150, 300, 10)['healthy'] is False",
            "assert audit_raft_timings(50, 300, 300, 10)['healthy'] is False",
            "assert audit_raft_timings(10, 100, 200, 20)['healthy'] is False",
        ],
        (
            "1. Raft liveness invariant requires: positive timings, `election_max_ms > election_min_ms` (randomized split-vote avoidance!), `election_min_ms >= 3 * heartbeat_ms`, and `heartbeat_ms >= 2 * network_rtt_ms`.\n"
            "2. Collect concrete failure diagnostics in `issues` rather than a bare boolean.\n"
            "3. Handle degenerate equal bounds or zero RTTs cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def audit_raft_timings(\n"
            "    heartbeat_ms: int, election_min_ms: int, election_max_ms: int, network_rtt_ms: int\n"
            ") -> Dict[str, Any]:\n"
            '    """Audit Raft broadcastTime << electionTimeout spread invariants."""\n'
            "    issues: List[str] = []\n"
            "    if heartbeat_ms <= 0 or election_min_ms <= 0 or network_rtt_ms < 0:\n"
            "        issues.append('non-positive interval')\n"
            "    if heartbeat_ms < 2 * network_rtt_ms:\n"
            "        issues.append('heartbeat < 2*RTT')\n"
            "    if election_min_ms < 3 * heartbeat_ms:\n"
            "        issues.append('election_min < 3*heartbeat')\n"
            "    if election_max_ms <= election_min_ms:\n"
            "        issues.append('zero election jitter range')\n"
            "    return {'healthy': len(issues) == 0, 'issues': issues}\n"
        ),
    ),
    _mk_dm(
        "dist_crdt_lseq_fractional_id",
        "distributed_systems",
        "medium",
        "Collaborative Text CRDT Fractional Position Allocator (`alloc_between`)",
        "Implement `alloc_fractional_id(left: list[int], right: list[int], replica: int) -> list[int]` generating a variable-length lexicographical path strictly satisfying `left < new_id < right` (without precision exhaustion!) using base-32 digits (`0..31`) plus `replica` tie-break suffix when needed.",
        "alloc_fractional_id",
        "O(L) time and O(L) space",
        ["distributed", "crdt", "fractional-indexing"],
        [
            "x = alloc_fractional_id([1], [5], 0); assert [1] < x < [5]",
            "x = alloc_fractional_id([1], [2], 3); assert [1] < x < [2]",
            "a = [1, 31]; b = [2]; x = alloc_fractional_id(a, b, 1); assert a < x < b",
            "cur = [1]; [cur := alloc_fractional_id(cur, [2], i) for i in range(1, 6)]; assert [1] < cur < [2]",
        ],
        (
            "1. Walk index `i = 0, 1, ...` comparing digit `ld = left[i] if i < len(left) else 0` and `rd = right[i] if i < len(right) else 32`.\n"
            "2. Prefix invariant: whenever `rd - ld > 1`, pick `mid = (ld + rd) // 2` and append `prefix + [mid, replica]` (or `[mid]`, choosing `[mid]` when `left < prefix+[mid] < right`!); when `rd - ld <= 1`, descend appending `ld` until a gap > 1 opens!\n"
            "3. Verify `left < candidate < right` directly before returning.\n"
            "4. Complexity: O(|left| + |right|) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def alloc_fractional_id(left: List[int], right: List[int], replica: int = 0) -> List[int]:\n"
            '    """Allocate a lexicographically ordered CRDT position strictly between left and right."""\n'
            "    if left >= right:\n"
            "        raise ValueError('left must be strictly less than right')\n"
            "    base = 32\n"
            "    prefix: List[int] = []\n"
            "    i = 0\n"
            "    while True:\n"
            "        ld = left[i] if i < len(left) else 0\n"
            "        rd = right[i] if i < len(right) else base\n"
            "        if rd - ld > 1:\n"
            "            mid = (ld + rd) // 2\n"
            "            cand = prefix + [mid]\n"
            "            if left < cand < right:\n"
            "                return cand\n"
            "            return prefix + [mid, replica]\n"
            "        prefix.append(ld)\n"
            "        i += 1\n"
        ),
    ),
    _mk_dm(
        "dist_consistent_hash_slot_migrator",
        "distributed_systems",
        "easy",
        "Redis-Cluster Style Hash-Slot Rebalance Planner (Balanced Transfers)",
        "Given `slot_owners: dict[int, str]` (slots `0..num_slots-1`) and `target_nodes: list[str]`, produce a minimal list of `(slot, old_owner, new_owner)` migrations so every target node owns `num_slots // K` or `+1` slots and removed nodes keep 0 slots.",
        "plan_hash_slot_rebalance",
        "O(S log S) time and O(S) space",
        ["distributed", "redis-cluster", "hash-slots"],
        [
            "m = plan_hash_slot_rebalance({0:'a',1:'a',2:'a',3:'b'}, ['a','b']); assert len(m) == 1 and m[0][1:] == ('a', 'b')",
            "m = plan_hash_slot_rebalance({0:'a',1:'a',2:'b',3:'b'}, ['a','b','c','d']); assert len(m) == 2",
            "assert plan_hash_slot_rebalance({0:'a',1:'b'}, ['a','b']) == []",
            "m = plan_hash_slot_rebalance({0:'old',1:'a'}, ['a','b']); assert all(dst in {'a','b'} for _, _, dst in m)",
        ],
        (
            "1. Compute exact target quotas `base = S // K`, giving `+1` to the first `S % K` sorted target nodes.\n"
            "2. Conservation invariant: collect surplus slots from nodes exceeding their target quota (including dead nodes whose quota is 0), and assign them deterministically to under-allocated nodes!\n"
            "3. Zero already-balanced slots are touched (`len(moves)` is strictly optimal).\n"
            "4. Complexity: O(S log S) time and O(S) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, Dict, List, Tuple\n\n\n"
            "def plan_hash_slot_rebalance(\n"
            "    slot_owners: Dict[int, str], target_nodes: List[str]\n"
            ") -> List[Tuple[int, str, str]]:\n"
            '    """Plan minimal hash-slot migrations to evenly balance slots across target_nodes."""\n'
            "    if not slot_owners or not target_nodes:\n"
            "        return []\n"
            "    targets = sorted(target_nodes)\n"
            "    s = len(slot_owners)\n"
            "    k = len(targets)\n"
            "    quotas = {n: s // k + (1 if i < s % k else 0) for i, n in enumerate(targets)}\n"
            "    by_node: DefaultDict[str, List[int]] = defaultdict(list)\n"
            "    for slot in sorted(slot_owners):\n"
            "        by_node[slot_owners[slot]].append(slot)\n"
            "    pool: List[Tuple[int, str]] = []\n"
            "    for node in sorted(by_node):\n"
            "        q = quotas.get(node, 0)\n"
            "        owned = by_node[node]\n"
            "        if len(owned) > q:\n"
            "            for sl in owned[q:]:\n"
            "                pool.append((sl, node))\n"
            "    moves: List[Tuple[int, str, str]] = []\n"
            "    p_idx = 0\n"
            "    for node in targets:\n"
            "        need = quotas[node] - len(by_node.get(node, []))\n"
            "        while need > 0 and p_idx < len(pool):\n"
            "            sl, old = pool[p_idx]\n"
            "            p_idx += 1\n"
            "            moves.append((sl, old, node))\n"
            "            need -= 1\n"
            "    return moves\n"
        ),
    ),
    _mk_dm(
        "dist_split_brain_epoch_log_merge",
        "distributed_systems",
        "medium",
        "Multi-Writer Epoch-Ordered Log Reconciliation (Deterministic LWW Replay)",
        "Given two diverged replicated append logs `log_a` and `log_b` containing `(epoch, seq, op_id, key, val)` entries, merge into a single deduplicated causally ordered log sorted by `(epoch, seq, op_id)` and materialize final key-value map.",
        "reconcile_epoch_logs",
        "O((A + B) log(A + B)) time and O(A + B) space",
        ["distributed", "reconciliation", "epoch-log"],
        [
            "res = reconcile_epoch_logs([(1,1,'op1','x',10),(2,1,'op2','x',20)], [(1,1,'op1','x',10),(2,2,'op3','y',30)]); assert res['state'] == {'x': 20, 'y': 30} and len(res['log']) == 3",
            "res = reconcile_epoch_logs([(1,1,'a','k',1)], [(1,1,'b','k',2)]); assert res['state']['k'] == 2",
            "assert reconcile_epoch_logs([], []) == {'log': [], 'state': {}}",
            "res = reconcile_epoch_logs([(2,1,'op','k',9)], [(1,5,'op0','k',1)]); assert res['state']['k'] == 9",
        ],
        (
            "1. Deduplicate identical operations across logs by `(epoch, seq, op_id)` key using a dictionary.\n"
            "2. Convergence invariant: sorting the unified operation set by `(epoch, seq, op_id)` produces the exact same sequence on every replica before deterministic fold!\n"
            "3. Higher epochs override lower epochs even if lower epoch had higher local seq.\n"
            "4. Complexity: O((A + B) log(A + B)) time and O(A + B) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def reconcile_epoch_logs(\n"
            "    log_a: List[Tuple[int, int, str, str, Any]],\n"
            "    log_b: List[Tuple[int, int, str, str, Any]],\n"
            ") -> Dict[str, Any]:\n"
            '    """Deterministically deduplicate and merge two diverged epoch-ordered logs."""\n'
            "    merged: Dict[Tuple[int, int, str], Tuple[int, int, str, str, Any]] = {}\n"
            "    for ent in log_a + log_b:\n"
            "        merged[(ent[0], ent[1], ent[2])] = ent\n"
            "    ordered = [merged[k] for k in sorted(merged)]\n"
            "    state: Dict[str, Any] = {}\n"
            "    for _ep, _sq, _op, key, val in ordered:\n"
            "        state[key] = val\n"
            "    return {'log': ordered, 'state': state}\n"
        ),
    ),
    _mk_dm(
        "dist_consistent_replication_ack_tracker",
        "distributed_systems",
        "medium",
        "Async ISR (In-Sync Replicas) Watermark & High-Watermark Tracker",
        "Implement `ISRTracker(isr_nodes: set[str], acks_required: int)` with `ack(node: str, offset: int) -> int` recording per-replica monotonic `acked[node]`, returning current High Watermark `hwm`: the highest offset replicated by at least `acks_required` ISR replicas (sorted `isr` offsets descending!).",
        "ISRTracker",
        "O(R log R) per ack and O(R) space",
        ["distributed", "kafka", "isr", "high-watermark"],
        [
            "isr = ISRTracker({'n1', 'n2', 'n3'}, 2); assert isr.ack('n1', 10) == 0 and isr.ack('n2', 7) == 7 and isr.ack('n3', 9) == 9",
            "isr = ISRTracker({'n1', 'n2'}, 2); isr.ack('n1', 5); isr.ack('n2', 5); assert isr.ack('n2', 2) == 5",
            "isr = ISRTracker({'n1', 'n2'}, 2); assert isr.ack('outsider', 99) == 0",
            "isr = ISRTracker({'n1'}, 1); assert isr.ack('n1', 4) == 4",
        ],
        (
            "1. Maintain monotonic `offsets[node]` initialized to `0` for every node in `isr_nodes` (ignoring non-ISR nodes!).\n"
            "2. Watermark invariant: sort all `offsets.values()` descending; the element at index `acks_required - 1` is the exact highest offset durably replicated on `>= acks_required` ISR members!\n"
            "3. Guard `new_offset <= old_offset` so out-of-order acks never shrink the High Watermark.\n"
            "4. Complexity: O(R log R) time per ack and O(R) space."
        ),
        (
            "from typing import Dict, Set\n\n\n"
            "class ISRTracker:\n"
            '    """Kafka-style In-Sync Replica High-Watermark calculator."""\n\n'
            "    def __init__(self, isr_nodes: Set[str], acks_required: int) -> None:\n"
            "        self.isr = set(isr_nodes)\n"
            "        self.acks_required = max(1, min(len(self.isr) or 1, acks_required))\n"
            "        self.offsets: Dict[str, int] = {n: 0 for n in self.isr}\n\n"
            "    def ack(self, node: str, offset: int) -> int:\n"
            "        if node in self.isr and offset > self.offsets[node]:\n"
            "            self.offsets[node] = offset\n"
            "        if not self.offsets:\n"
            "            return 0\n"
            "        vals = sorted(self.offsets.values(), reverse=True)\n"
            "        return vals[self.acks_required - 1]\n"
        ),
    ),
    _mk_dm(
        "dist_swim_suspicion_state_machine",
        "distributed_systems",
        "medium",
        "SWIM Membership Protocol (`ALIVE` -> `SUSPECT` -> `DEAD`) Incarnation Guard",
        "Implement `SWIMTable` tracking `{node: (status, incarnation)}` handling events `('PING_TIMEOUT', node, inc, now)`, `('REFUTE', node, new_inc, now)`, `('CONFIRM', node, inc, now)`, and `sweep_suspects(now, suspect_timeout)` transitioning expired `SUSPECT` entries to `DEAD`. Refuting requires `new_inc > inc` while stale incarnations are ignored.",
        "SWIMTable",
        "O(1) event and O(N) sweep",
        ["distributed", "swim", "membership"],
        [
            "sw = SWIMTable(['n1']); sw.on_event('PING_TIMEOUT', 'n1', 1, 10.0); assert sw.state['n1'][0] == 'SUSPECT'; sw.on_event('REFUTE', 'n1', 2, 11.0); assert sw.state['n1'] == ('ALIVE', 2)",
            "sw = SWIMTable(['n1']); sw.on_event('PING_TIMEOUT', 'n1', 1, 10.0); sw.sweep_suspects(15.5, 5.0); assert sw.state['n1'][0] == 'DEAD'",
            "sw = SWIMTable(['n1']); sw.on_event('REFUTE', 'n1', 3, 1.0); sw.on_event('PING_TIMEOUT', 'n1', 2, 2.0); assert sw.state['n1'][0] == 'ALIVE'",
            "sw = SWIMTable(['n1']); sw.on_event('CONFIRM', 'n1', 1, 5.0); sw.on_event('REFUTE', 'n1', 9, 6.0); assert sw.state['n1'][0] == 'DEAD'",
        ],
        (
            "1. Store `state[node] = (status, incarnation)` and `suspect_since[node]`.\n"
            "2. SWIM safety invariant: `DEAD` is terminal (cannot refute once `CONFIRM`ed); `PING_TIMEOUT` with `inc < cur_inc` is stale and ignored; `REFUTE` recovers from `SUSPECT` iff `new_inc > cur_inc`!\n"
            "3. `sweep_suspects` transitions any `SUSPECT` with `now - suspect_since[n] >= suspect_timeout` to `DEAD`.\n"
            "4. Complexity: O(1) per event, O(N) sweep."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "class SWIMTable:\n"
            '    """SWIM membership state machine enforcing incarnation ordering and suspicion timers."""\n\n'
            "    def __init__(self, nodes: List[str]) -> None:\n"
            "        self.state: Dict[str, Tuple[str, int]] = {n: ('ALIVE', 1) for n in nodes}\n"
            "        self._suspect_at: Dict[str, float] = {}\n\n"
            "    def on_event(self, kind: str, node: str, inc: int, now: float) -> None:\n"
            "        status, cur_inc = self.state.get(node, ('ALIVE', 1))\n"
            "        if status == 'DEAD':\n"
            "            return\n"
            "        if kind == 'CONFIRM':\n"
            "            if inc >= cur_inc:\n"
            "                self.state[node] = ('DEAD', inc)\n"
            "        elif kind == 'PING_TIMEOUT':\n"
            "            if status == 'ALIVE' and inc >= cur_inc:\n"
            "                self.state[node] = ('SUSPECT', inc)\n"
            "                self._suspect_at[node] = now\n"
            "        elif kind == 'REFUTE':\n"
            "            if inc > cur_inc:\n"
            "                self.state[node] = ('ALIVE', inc)\n"
            "                self._suspect_at.pop(node, None)\n\n"
            "    def sweep_suspects(self, now: float, suspect_timeout: float) -> List[str]:\n"
            "        newly_dead: List[str] = []\n"
            "        for node, (status, inc) in list(self.state.items()):\n"
            "            if status == 'SUSPECT' and (now - self._suspect_at.get(node, now)) >= suspect_timeout:\n"
            "                self.state[node] = ('DEAD', inc)\n"
            "                newly_dead.append(node)\n"
            "        return newly_dead\n"
        ),
    ),
    _mk_dm(
        "dist_consistent_hash_multi_probe",
        "distributed_systems",
        "medium",
        "Multi-Probe Consistent Hashing (No Virtual Nodes, K Probes per Lookup)",
        "Implement `multi_probe_lookup(key: str, nodes: list[str], probes: int = 8) -> str | None` storing ONE ring entry per physical node (no vnode bloat!) and probing `probes` SHA-256 hashes of `key`, picking the ring point with minimum clockwise distance on a 64-bit circle.",
        "multi_probe_lookup",
        "O(N log N + probes * log N) time and O(N) space",
        ["distributed", "multi-probe", "consistent-hashing"],
        [
            "assert multi_probe_lookup('user:1', ['n1', 'n2', 'n3', 'n4'], probes=8) in {'n1', 'n2', 'n3', 'n4'}",
            "assert multi_probe_lookup('user:1', []) is None",
            "k1 = multi_probe_lookup('x', ['n1','n2','n3'], 8); k2 = multi_probe_lookup('x', ['n1','n2','n3'], 8); assert k1 == k2",
            "s = [multi_probe_lookup(f'k{i}', ['a','b','c'], 16) for i in range(60)]; assert len(set(s)) == 3",
        ],
        (
            "1. Map each node ONCE to its 64-bit SHA-256 position sorted along `[0, 2^64)`.\n"
            "2. Multi-probe invariant: generate `probes` candidate 64-bit hashes `h_j` of `key`, locate each clockwise successor `s_j`, and return the owner minimizing clockwise wraparound distance `(pos[s_j] - h_j) mod 2^64`!\n"
            "3. Zero virtual-node memory explosion (`O(N)` vs `O(N*V)`).\n"
            "4. Complexity: O((N + probes) log N) time and O(N) space."
        ),
        (
            "import bisect\nimport hashlib\nfrom typing import List, Optional\n\n\n"
            "def multi_probe_lookup(key: str, nodes: List[str], probes: int = 8) -> Optional[str]:\n"
            '    """Route key with O(N) memory using multi-probe consistent hashing."""\n'
            "    if not nodes:\n"
            "        return None\n"
            "    mod = 1 << 64\n"
            "    def h64(s: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest()[:8], 'big')\n"
            "    ring = sorted((h64(n), n) for n in sorted(set(nodes)))\n"
            "    pos = [p for p, _ in ring]\n"
            "    best_dist = mod + 1\n"
            "    best_node = ring[0][1]\n"
            "    for p in range(max(1, probes)):\n"
            "        kh = h64(f'{key}:{p}')\n"
            "        idx = bisect.bisect_left(pos, kh)\n"
            "        if idx == len(pos):\n"
            "            idx = 0\n"
            "        dist = (pos[idx] - kh) % mod\n"
            "        if dist < best_dist:\n"
            "            best_dist = dist\n"
            "            best_node = ring[idx][1]\n"
            "    return best_node\n"
        ),
    ),
    _mk_dm(
        "dist_split_queue_weighted_fair",
        "distributed_systems",
        "medium",
        "Deficit Round-Robin (DRR) Multi-Tenant Fair Queue Scheduler",
        "Implement `drr_schedule(queues: dict[str, list[tuple[str, int]]], quanta: dict[str, int], rounds: int)` where each round adds `quanta[q]` to `deficit[q]` and dequeues packet `(pkt_id, size)` while `size <= deficit[q]` (zeroing `deficit[q]` once queue empties!). Return ordered dispatched `pkt_id`s.",
        "drr_schedule",
        "O(packets + rounds * Q) time and O(Q + packets) space",
        ["distributed", "drr", "fair-queuing"],
        [
            "assert drr_schedule({'a': [('a1', 50), ('a2', 50)], 'b': [('b1', 100)]}, {'a': 50, 'b': 100}, 2) == ['a1', 'b1', 'a2']",
            "assert drr_schedule({'a': [('big', 90)], 'b': [('sm', 20)]}, {'a': 50, 'b': 50}, 2) == ['sm', 'big']",
            "assert drr_schedule({'a': []}, {'a': 50}, 3) == []",
            "assert drr_schedule({'a': [('x', 10)], 'b': []}, {'a': 10, 'b': 10}, 5) == ['x']",
        ],
        (
            "1. Keep active per-tenant FIFO deques plus `deficit[q] = 0`.\n"
            "2. DRR fairness invariant: in each round over sorted tenant names with non-empty queues, add `quanta[q]` to `deficit[q]`, emit head packets while `size <= deficit[q]`, and reset `deficit[q] = 0` immediately when a queue becomes empty so idle tenants never hoard stale credit!\n"
            "3. Handle packets larger than 1 quantum accumulating credit across rounds.\n"
            "4. Complexity: O(rounds * Q + total_packets) time and O(total_packets) space."
        ),
        (
            "from collections import deque\nfrom typing import Deque, Dict, List, Tuple\n\n\n"
            "def drr_schedule(\n"
            "    queues: Dict[str, List[Tuple[str, int]]], quanta: Dict[str, int], rounds: int\n"
            ") -> List[str]:\n"
            '    """Schedule variable-sized multi-tenant packets using Deficit Round-Robin."""\n'
            "    active: Dict[str, Deque[Tuple[str, int]]] = {k: deque(v) for k, v in sorted(queues.items()) if v}\n"
            "    deficit: Dict[str, int] = {k: 0 for k in active}\n"
            "    out: List[str] = []\n"
            "    for _ in range(max(0, rounds)):\n"
            "        for k in list(active):\n"
            "            dq = active[k]\n"
            "            if not dq:\n"
            "                deficit[k] = 0\n"
            "                continue\n"
            "            deficit[k] += quanta.get(k, 0)\n"
            "            while dq and dq[0][1] <= deficit[k]:\n"
            "                pid, sz = dq.popleft()\n"
            "                deficit[k] -= sz\n"
            "                out.append(pid)\n"
            "            if not dq:\n"
            "                deficit[k] = 0\n"
            "    return out\n"
        ),
    ),

    # ==================== ML & NUMERICAL COMPUTING ====================
    _mk_dm(
        "ml_logsumexp_softmax_stable",
        "ml_numerical",
        "medium",
        "Numerically Stable `LogSumExp`, Softmax & Cross-Entropy Loss",
        "Implement `stable_softmax_ce(logits: list[float], target_idx: int, label_smoothing: float = 0.0) -> dict` shifting logits by `m = max(logits)` to prevent `exp()` overflow/underflow, returning `{'probs': list[float], 'logsumexp': float, 'loss': float}`.",
        "stable_softmax_ce",
        "O(V) time and O(V) space",
        ["ml", "softmax", "numerical-stability"],
        [
            "res = stable_softmax_ce([1000.0, 1001.0, 999.0], 1); assert abs(sum(res['probs']) - 1.0) < 1e-9 and res['probs'][1] > 0.6 and res['loss'] < 0.5",
            "res = stable_softmax_ce([-1000.0, -1000.0], 0); assert abs(res['probs'][0] - 0.5) < 1e-9 and abs(res['loss'] - 0.693147) < 1e-4",
            "res_ls = stable_softmax_ce([2.0, 0.0, 0.0], 0, label_smoothing=0.1); res_hard = stable_softmax_ce([2.0, 0.0, 0.0], 0, 0.0); assert res_ls['loss'] > res_hard['loss']",
            "res = stable_softmax_ce([5.0], 0); assert res['probs'] == [1.0] and abs(res['loss']) < 1e-9",
        ],
        (
            "1. Shift-invariance trick: subtract `m = max(logits)` before `exp(x - m)` so exponents lie in `(-inf, 0]` — zero overflow even at `logits = 1e4`!\n"
            "2. Compute `lse = m + math.log(sum(exps))` and exact `log_probs[i] = logits[i] - lse` without taking `log(softmax)` which loses precision near 0.\n"
            "3. For `label_smoothing = eps`, target distribution puts `1 - eps` on `target_idx` and `eps / V` uniformly (or `eps / V` plus `(1-eps)`).\n"
            "4. Complexity: O(V) time and O(V) space."
        ),
        (
            "import math\nfrom typing import Any, Dict, List\n\n\n"
            "def stable_softmax_ce(\n"
            "    logits: List[float], target_idx: int, label_smoothing: float = 0.0\n"
            ") -> Dict[str, Any]:\n"
            '    """Compute overflow-free logsumexp, softmax probabilities, and smoothed cross-entropy loss."""\n'
            "    v = len(logits)\n"
            "    m = max(logits)\n"
            "    exps = [math.exp(x - m) for x in logits]\n"
            "    s = sum(exps)\n"
            "    lse = m + math.log(s)\n"
            "    probs = [e / s for e in exps]\n"
            "    log_probs = [x - lse for x in logits]\n"
            "    eps = max(0.0, min(1.0, label_smoothing))\n"
            "    if eps == 0.0:\n"
            "        loss = -log_probs[target_idx]\n"
            "    else:\n"
            "        uniform = eps / v\n"
            "        loss = -sum(((1.0 - eps + uniform) if i == target_idx else uniform) * lp for i, lp in enumerate(log_probs))\n"
            "    return {'probs': probs, 'logsumexp': lse, 'loss': loss}\n"
        ),
    ),
    _mk_dm(
        "ml_bpe_tokenizer_train_encode",
        "ml_numerical",
        "hard",
        "Byte-Pair Encoding (BPE) Vocabulary Trainer & Greedy Merger",
        "Implement `train_bpe(corpus: list[str], num_merges: int)` splitting words into space-joined char lists with `'</w>'`, repeatedly counting adjacent pairs across unique word frequencies (breaking ties lexicographically), merging the best pair across all words, and returning `(merges: list[tuple[str,str]], encoded_corpus)`.",
        "train_bpe",
        "O(M * W * L) time and O(W * L) space",
        ["ml", "bpe", "tokenizer", "nlp"],
        [
            "merges, enc = train_bpe(['low low low lower newest newest widest'], 3); assert len(merges) == 3 and len(enc) == 7",
            "merges, enc = train_bpe(['aaab aaab'], 2); assert merges[0] == ('a', 'a')",
            "merges, enc = train_bpe(['hi'], 5); assert len(merges) == 1 and enc == [['hi</w>']]",
            "assert train_bpe([], 3) == ([], [])",
        ],
        (
            "1. Pre-tokenize corpus on whitespace into `word_seqs` appending `'</w>'` sentinel to every word.\n"
            "2. Recurrence invariant: in each merge round, count adjacent `(tok[i], tok[i+1])` frequencies over unique word types weighted by occurrence, pick highest count (tie-broken deterministically by `min` pair on `(-cnt, pair)`), and fuse all non-overlapping matches left-to-right!\n"
            "3. Stop early if no word has length >= 2; handle empty corpus cleanly.\n"
            "4. Complexity: O(M * U * L) time and O(U * L) space."
        ),
        (
            "from collections import Counter\nfrom typing import Dict, List, Tuple\n\n\n"
            "def train_bpe(\n"
            "    corpus: List[str], num_merges: int\n"
            ") -> Tuple[List[Tuple[str, str]], List[List[str]]]:\n"
            '    """Train greedy Byte-Pair Encoding merges and return merged token sequences."""\n'
            "    words = [w for line in corpus for w in line.split()]\n"
            "    if not words:\n"
            "        return [], []\n"
            "    seqs: List[List[str]] = [list(w[:-1]) + [w[-1] + '</w>'] if w else ['</w>'] for w in words]\n"
            "    merges: List[Tuple[str, str]] = []\n"
            "    for _ in range(num_merges):\n"
            "        pairs: Counter[Tuple[str, str]] = Counter()\n"
            "        for s in seqs:\n"
            "            for i in range(len(s) - 1):\n"
            "                pairs[(s[i], s[i + 1])] += 1\n"
            "        if not pairs:\n"
            "            break\n"
            "        best = min(pairs, key=lambda p: (-pairs[p], p))\n"
            "        merges.append(best)\n"
            "        merged_tok = best[0] + best[1]\n"
            "        new_seqs: List[List[str]] = []\n"
            "        for s in seqs:\n"
            "            nxt: List[str] = []\n"
            "            i = 0\n"
            "            while i < len(s):\n"
            "                if i + 1 < len(s) and s[i] == best[0] and s[i + 1] == best[1]:\n"
            "                    nxt.append(merged_tok)\n"
            "                    i += 2\n"
            "                else:\n"
            "                    nxt.append(s[i])\n"
            "                    i += 1\n"
            "            new_seqs.append(nxt)\n"
            "        seqs = new_seqs\n"
            "    return merges, seqs\n"
        ),
    ),
    _mk_dm(
        "ml_scaled_dot_product_attention",
        "ml_numerical",
        "hard",
        "Causal Scaled Dot-Product Attention (`Q, K, V`) in Pure Python",
        "Compute `softmax((Q @ K^T) / sqrt(d_k) + mask) @ V` for matrices `Q: [T_q, d_k]`, `K: [T_k, d_k]`, `V: [T_k, d_v]` with optional `causal: bool = False` (when `True` and `T_q == T_k`, positions `j > i` are masked with `-inf`), returning `(output, attn_weights)`.",
        "scaled_dot_product_attention",
        "O(T_q * T_k * (d_k + d_v)) time and O(T_q * T_k) space",
        ["ml", "attention", "transformer"],
        [
            "out, w = scaled_dot_product_attention([[1.0, 0.0], [0.0, 1.0]], [[1.0, 0.0], [0.0, 1.0]], [[10.0, 0.0], [0.0, 20.0]], causal=True); assert abs(w[0][1]) < 1e-12 and abs(w[0][0] - 1.0) < 1e-9 and w[1][1] > w[1][0]",
            "out, w = scaled_dot_product_attention([[1.0, 0.0]], [[1.0, 0.0], [1.0, 0.0]], [[2.0], [4.0]]); assert abs(out[0][0] - 3.0) < 1e-9",
            "out, w = scaled_dot_product_attention([], [[1.0]], [[1.0]]); assert out == [] and w == []",
            "out, w = scaled_dot_product_attention([[1.0, 2.0]], [[1.0, 2.0]], [[5.0, 6.0]]); assert out == [[5.0, 6.0]]",
        ],
        (
            "1. Scale dot product `Q[i] . K[j]` by `1 / sqrt(d_k)` so logit variance stays unit-bounded regardless of head dimension.\n"
            "2. Causal masking invariant: when `causal=True`, set `j > i` logits to `-inf` (zero probability after stabilized softmax) BEFORE normalizing rows so future tokens cannot leak!\n"
            "3. Multiply normalized `attn_weights[i]` against `V` columns.\n"
            "4. Complexity: O(T_q * T_k * (d_k + d_v)) time and O(T_q * T_k + T_q * d_v) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def scaled_dot_product_attention(\n"
            "    q: List[List[float]], k: List[List[float]], v: List[List[float]], causal: bool = False\n"
            ") -> Tuple[List[List[float]], List[List[float]]]:\n"
            '    """Pure-Python causal-capable Scaled Dot-Product Attention."""\n'
            "    if not q or not k:\n"
            "        return [], []\n"
            "    dk = len(q[0])\n"
            "    dv = len(v[0])\n"
            "    scale = 1.0 / math.sqrt(dk)\n"
            "    weights: List[List[float]] = []\n"
            "    out: List[List[float]] = []\n"
            "    for i, qi in enumerate(q):\n"
            "        logits = [\n"
            "            float('-inf') if (causal and j > i) else sum(qi[d] * kj[d] for d in range(dk)) * scale\n"
            "            for j, kj in enumerate(k)\n"
            "        ]\n"
            "        m = max(logits)\n"
            "        exps = [0.0 if x == float('-inf') else math.exp(x - m) for x in logits]\n"
            "        s = sum(exps)\n"
            "        w = [e / s for e in exps]\n"
            "        weights.append(w)\n"
            "        row_out = [sum(w[j] * v[j][d] for j in range(len(k))) for d in range(dv)]\n"
            "        out.append(row_out)\n"
            "    return out, weights\n"
        ),
    ),
    _mk_dm(
        "ml_rope_rotary_embedding",
        "ml_numerical",
        "medium",
        "Rotary Position Embedding (RoPE) Norm-Preserving Pairwise Rotation",
        "Apply RoPE to vector `x` of even dimension `d` at sequence position `pos` with `theta_base = 10000.0`: pair `(x[2i], x[2i+1])` rotates by angle `pos * theta_base ** (-2i / d)`. Verify L2 norm invariance and relative-dot-product property `dot(RoPE(q, m), RoPE(k, n)) == dot(RoPE(q, m-n), RoPE(k, 0))`.",
        "apply_rope",
        "O(d) time and O(d) space",
        ["ml", "rope", "positional-encoding"],
        [
            "x = [1.0, 2.0, -3.0, 0.5]; y = apply_rope(x, 7); assert abs(sum(a*a for a in x) - sum(b*b for b in y)) < 1e-9",
            "q, k = [1.2, -0.4, 0.7, 2.1], [0.3, 1.5, -0.9, 0.2]; d1 = sum(a*b for a, b in zip(apply_rope(q, 5), apply_rope(k, 2))); d2 = sum(a*b for a, b in zip(apply_rope(q, 3), apply_rope(k, 0))); assert abs(d1 - d2) < 1e-9",
            "assert apply_rope([3.0, -4.0], 0) == [3.0, -4.0]",
            "assert apply_rope([], 4) == []",
        ],
        (
            "1. Group adjacent coordinates `(x_{2i}, x_{2i+1})` for `i = 0..d//2 - 1` with inverse frequency `inv_freq = base ** (-2*i / d)`.\n"
            "2. Orthogonal rotation invariant: `(x0 * cos(a) - x1 * sin(a), x0 * sin(a) + x1 * cos(a))` strictly preserves vector L2 norm and encodes relative offset `m - n` inside inner products!\n"
            "3. Handle `pos == 0` and empty vectors cleanly.\n"
            "4. Complexity: O(d) time and O(d) space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def apply_rope(vec: List[float], pos: int, base: float = 10000.0) -> List[float]:\n"
            '    """Apply Rotary Position Embedding (RoPE) preserving L2 norm and relative offsets."""\n'
            "    d = len(vec)\n"
            "    if d % 2 != 0:\n"
            "        raise ValueError('head dimension must be even')\n"
            "    out = [0.0] * d\n"
            "    for i in range(0, d, 2):\n"
            "        angle = pos * (base ** (-i / d))\n"
            "        c, s = math.cos(angle), math.sin(angle)\n"
            "        x0, x1 = vec[i], vec[i + 1]\n"
            "        out[i] = x0 * c - x1 * s\n"
            "        out[i + 1] = x0 * s + x1 * c\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "ml_adamw_optimizer_step",
        "ml_numerical",
        "medium",
        "AdamW Optimizer Step with Bias Correction & Decoupled Weight Decay",
        "Implement `adamw_step(params, grads, m, v, step_idx, lr=1e-3, beta1=0.9, beta2=0.999, eps=1e-8, weight_decay=0.01)` returning `(new_params, new_m, new_v)` with decoupled weight decay `p * (1 - lr * weight_decay)` and bias-corrected `m_hat / (sqrt(v_hat) + eps)`.",
        "adamw_step",
        "O(P) time and O(P) space",
        ["ml", "adamw", "optimizer"],
        [
            "p, m, v = adamw_step([1.0, -2.0], [0.5, -0.5], [0.0, 0.0], [0.0, 0.0], 1, lr=0.1, weight_decay=0.0); assert abs(p[0] - 0.9) < 1e-6 and abs(p[1] - (-1.9)) < 1e-6",
            "p1, _, _ = adamw_step([10.0], [0.0], [0.0], [0.0], 1, lr=0.1, weight_decay=0.5); assert abs(p1[0] - 9.5) < 1e-9",
            "assert adamw_step([], [], [], [], 1) == ([], [], [])",
            "p, m, v = adamw_step([2.0], [1.0], [0.0], [0.0], 1, lr=0.01); assert abs(m[0] - 0.1) < 1e-9 and abs(v[0] - 0.001) < 1e-9 and p[0] < 2.0",
        ],
        (
            "1. Update biased 1st and 2nd moments: `m_t = beta1 * m + (1 - beta1) * g` and `v_t = beta2 * v + (1 - beta2) * g^2`.\n"
            "2. Decoupled AdamW invariant: apply weight decay `p * (1 - lr * weight_decay)` directly to weights BEFORE subtracting `lr * (m_t / (1 - beta1^t)) / (sqrt(v_t / (1 - beta2^t)) + eps)` so adaptive variance never scales down regularization!\n"
            "3. Handle `step_idx >= 1` bias correction and empty tensors cleanly.\n"
            "4. Complexity: O(P) time and O(P) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def adamw_step(\n"
            "    params: List[float],\n"
            "    grads: List[float],\n"
            "    m: List[float],\n"
            "    v: List[float],\n"
            "    step_idx: int,\n"
            "    lr: float = 1e-3,\n"
            "    beta1: float = 0.9,\n"
            "    beta2: float = 0.999,\n"
            "    eps: float = 1e-8,\n"
            "    weight_decay: float = 0.01,\n"
            ") -> Tuple[List[float], List[float], List[float]]:\n"
            '    """Perform one bias-corrected AdamW optimizer update with decoupled weight decay."""\n'
            "    if not params:\n"
            "        return [], [], []\n"
            "    bc1 = 1.0 - (beta1 ** step_idx)\n"
            "    bc2 = 1.0 - (beta2 ** step_idx)\n"
            "    np, nm, nv = [], [], []\n"
            "    for p, g, mi, vi in zip(params, grads, m, v):\n"
            "        m_new = beta1 * mi + (1.0 - beta1) * g\n"
            "        v_new = beta2 * vi + (1.0 - beta2) * (g * g)\n"
            "        m_hat = m_new / bc1\n"
            "        v_hat = v_new / bc2\n"
            "        p_decayed = p * (1.0 - lr * weight_decay)\n"
            "        np.append(p_decayed - lr * m_hat / (math.sqrt(v_hat) + eps))\n"
            "        nm.append(m_new)\n"
            "        nv.append(v_new)\n"
            "    return np, nm, nv\n"
        ),
    ),
    _mk_dm(
        "ml_okapi_bm25_ranker",
        "ml_numerical",
        "medium",
        "Okapi BM25 Lexical Search Ranker with IDF & Length Normalization",
        "Implement `bm25_score_docs(docs: list[list[str]], query: list[str], k1: float = 1.5, b: float = 0.75) -> list[tuple[int, float]]` using standard Robertson-Sparck Jones IDF `ln((N - df + 0.5)/(df + 0.5) + 1)` and return `(doc_idx, score)` sorted descending by score then ascending `doc_idx`.",
        "bm25_score_docs",
        "O(total_tokens + Q * N) time and O(V + N) space",
        ["ml", "bm25", "retrieval"],
        [
            "res = bm25_score_docs([['a','b','c'], ['a','a','x'], ['z']], ['a']); assert res[0][0] == 1 and res[2][1] == 0.0",
            "assert bm25_score_docs([], ['a']) == []",
            "res = bm25_score_docs([['hello','world'], ['hello']], ['hello', 'world']); assert res[0][0] == 0 and res[0][1] > res[1][1]",
            "res = bm25_score_docs([[], ['x']], ['x']); assert res[0][0] == 1 and res[1][1] == 0.0",
        ],
        (
            "1. Precompute `avgdl = sum(len(d)) / N`, per-doc term counters, and document frequencies `df[t]` over unique terms per doc.\n"
            "2. BM25 saturation invariant: `tf_norm = tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl))` prevents long documents or keyword-stuffed repeats from dominating linearly!\n"
            "3. Guard empty corpus, empty docs, and `avgdl == 0`.\n"
            "4. Complexity: O(total_tokens + N * |Q|) time and O(vocab + total_tokens) space."
        ),
        (
            "from collections import Counter\nimport math\nfrom typing import List, Tuple\n\n\n"
            "def bm25_score_docs(\n"
            "    docs: List[List[str]], query: List[str], k1: float = 1.5, b: float = 0.75\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Score and rank tokenized documents using Okapi BM25."""\n'
            "    n = len(docs)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    avgdl = sum(len(d) for d in docs) / n\n"
            "    tfs = [Counter(d) for d in docs]\n"
            "    df: Counter[str] = Counter()\n"
            "    for c in tfs:\n"
            "        for term in c:\n"
            "            df[term] += 1\n"
            "    scores: List[Tuple[int, float]] = []\n"
            "    for idx, c in enumerate(tfs):\n"
            "        dl = len(docs[idx])\n"
            "        s = 0.0\n"
            "        if dl > 0 and avgdl > 0:\n"
            "            denom_base = k1 * (1.0 - b + b * (dl / avgdl))\n"
            "            for q in query:\n"
            "                f = c.get(q, 0)\n"
            "                if f > 0:\n"
            "                    idf = math.log((n - df[q] + 0.5) / (df[q] + 0.5) + 1.0)\n"
            "                    s += idf * (f * (k1 + 1.0)) / (f + denom_base)\n"
            "        scores.append((idx, round(s, 6)))\n"
            "    scores.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return scores\n"
        ),
    ),
    _mk_dm(
        "ml_rmsnorm_swiglu_block",
        "ml_numerical",
        "medium",
        "Llama-Style `RMSNorm` + `SwiGLU` FFN Vector Block",
        "Implement `rmsnorm(x, weight, eps=1e-6)` (`x * weight / sqrt(mean(x^2) + eps)`) and `swiglu(x, w_gate, w_up)` (`silu(x @ w_gate) * (x @ w_up)`) where `silu(z) = z / (1 + exp(-z))`, returning `swiglu(rmsnorm(x, norm_w), w_gate, w_up)`.",
        "rmsnorm_swiglu_forward",
        "O(D * H) time and O(H) space",
        ["ml", "rmsnorm", "swiglu", "llama"],
        [
            "out = rmsnorm_swiglu_forward([3.0, 4.0], [1.0, 1.0], [[1.0, 0.0], [0.0, 1.0]], [[2.0, 0.0], [0.0, 2.0]]); assert len(out) == 2 and all(v > 0 for v in out)",
            "out = rmsnorm_swiglu_forward([0.0, 0.0], [1.0, 1.0], [[1.0], [1.0]], [[1.0], [1.0]]); assert out == [0.0]",
            "out = rmsnorm_swiglu_forward([10.0, 10.0], [1.0, 1.0], [[1.0], [1.0]], [[1.0], [1.0]]); assert abs(out[0] - 3.523188) < 1e-4",
            "assert rmsnorm_swiglu_forward([], [], [], []) == []",
        ],
        (
            "1. Compute RMS invariant: `inv_rms = 1.0 / sqrt(mean(x^2) + eps)`, normalizing scale without centering mean (saving one reduction vs LayerNorm).\n"
            "2. Multiply elementwise by `norm_w`, then compute `gate = x_norm @ W_gate` and `up = x_norm @ W_up`.\n"
            "3. Clamp sigmoid exponent safely inside `silu(g)` before multiplying `silu(g) * u`.\n"
            "4. Complexity: O(D * H) time and O(D + H) space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def rmsnorm_swiglu_forward(\n"
            "    x: List[float],\n"
            "    norm_w: List[float],\n"
            "    w_gate: List[List[float]],\n"
            "    w_up: List[List[float]],\n"
            "    eps: float = 1e-6,\n"
            ") -> List[float]:\n"
            '    """Compute RMSNorm followed by SiLU-gated SwiGLU linear projection."""\n'
            "    if not x or not w_gate:\n"
            "        return []\n"
            "    d = len(x)\n"
            "    rms = math.sqrt(sum(v * v for v in x) / d + eps)\n"
            "    xn = [(x[i] / rms) * norm_w[i] for i in range(d)]\n"
            "    h = len(w_gate[0])\n"
            "    out: List[float] = []\n"
            "    for j in range(h):\n"
            "        g = sum(xn[i] * w_gate[i][j] for i in range(d))\n"
            "        u = sum(xn[i] * w_up[i][j] for i in range(d))\n"
            "        sig = 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, g))))\n"
            "        out.append((g * sig) * u)\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "ml_cholesky_decomposition",
        "ml_numerical",
        "hard",
        "Cholesky Decomposition (`A = L @ L^T`) for Symmetric Positive-Definite Matrices",
        "Compute lower-triangular Cholesky factor `L` (`A = L @ L^T`) of a symmetric positive-definite `n x n` matrix `A`, raising `ValueError` if non-SPD (`diag <= 0` or asymmetry) and handling `n == 0` -> `[]`.",
        "cholesky_decompose",
        "O(N^3) time and O(N^2) space",
        ["ml", "cholesky", "linear-algebra"],
        [
            "L = cholesky_decompose([[4.0, 12.0, -16.0], [12.0, 37.0, -43.0], [-16.0, -43.0, 98.0]]); assert L == [[2.0, 0.0, 0.0], [6.0, 1.0, 0.0], [-8.0, 5.0, 3.0]]",
            "L = cholesky_decompose([[9.0]]); assert L == [[3.0]]",
            "assert cholesky_decompose([]) == []",
            "ok = False\ntry:\n    cholesky_decompose([[1.0, 2.0], [2.0, 1.0]])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate square symmetry `|A[i][j] - A[j][i]| <= 1e-9`.\n"
            "2. Row-by-row invariant: for `i = 0..n-1` and `j = 0..i`, subtract partial inner product `s = sum(L[i][k] * L[j][k] for k < j)`.\n"
            "3. On diagonal (`i == j`), assert `A[i][i] - s > 1e-12` before taking `sqrt` (otherwise matrix is NOT positive-definite -> raise `ValueError`); off-diagonal divides by `L[j][j]`!\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def cholesky_decompose(a: List[List[float]]) -> List[List[float]]:\n"
            '    """Compute lower-triangular Cholesky factor L such that L @ L^T == A."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    L = [[0.0] * n for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        if len(a[i]) != n:\n"
            "            raise ValueError('non-square matrix')\n"
            "        for j in range(i + 1):\n"
            "            if abs(a[i][j] - a[j][i]) > 1e-9:\n"
            "                raise ValueError('matrix is not symmetric')\n"
            "            s = sum(L[i][k] * L[j][k] for k in range(j))\n"
            "            if i == j:\n"
            "                diag = a[i][i] - s\n"
            "                if diag <= 1e-12:\n"
            "                    raise ValueError('matrix is not positive definite')\n"
            "                L[i][j] = math.sqrt(diag)\n"
            "            else:\n"
            "                L[i][j] = (a[i][j] - s) / L[j][j]\n"
            "    return L\n"
        ),
    ),
    _mk_dm(
        "ml_qr_gram_schmidt",
        "ml_numerical",
        "hard",
        "Modified Gram-Schmidt QR Factorization (`A = Q @ R`)",
        "Factorize an `m x n` (`m >= n`) full-column-rank matrix `A` into orthonormal `Q: [m, n]` (`Q^T Q = I`) and upper-triangular `R: [n, n]` (`R[j][j] > 0`) via Modified Gram-Schmidt for numerical orthogonality.",
        "qr_modified_gram_schmidt",
        "O(M * N^2) time and O(M * N + N^2) space",
        ["ml", "qr-decomposition", "linear-algebra"],
        [
            "A = [[1.0, 1.0], [1.0, 0.0], [0.0, 1.0]]; Q, R = qr_modified_gram_schmidt(A); dot01 = sum(Q[i][0]*Q[i][1] for i in range(3)); assert abs(dot01) < 1e-9 and abs(R[0][0]*R[1][1] - 3**0.5) < 1e-6",
            "A = [[12.0, -51.0, 4.0], [6.0, 167.0, -68.0], [-4.0, 24.0, -41.0]]; Q, R = qr_modified_gram_schmidt(A); err = max(abs(sum(Q[i][k]*R[k][j] for k in range(3)) - A[i][j]) for i in range(3) for j in range(3)); assert err < 1e-9",
            "Q, R = qr_modified_gram_schmidt([[3.0], [4.0]]); assert abs(Q[0][0] - 0.6) < 1e-9 and abs(R[0][0] - 5.0) < 1e-9",
            "assert qr_modified_gram_schmidt([]) == ([], [])",
        ],
        (
            "1. Extract columns `v_0..v_{n-1}` into working vectors so Modified Gram-Schmidt subtracts projections from ALL remaining columns immediately after normalizing `q_k` (preventing catastrophic loss of orthogonality vs Classical GS!).\n"
            "2. Orthogonality invariant: `R[k][k] = ||v_k||_2`, `q_k = v_k / R[k][k]`, and for `j > k`, `R[k][j] = dot(q_k, v_j)`, `v_j -= R[k][j] * q_k`.\n"
            "3. Guard rank-deficient zero norms.\n"
            "4. Complexity: O(M * N^2) time and O(M * N + N^2) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def qr_modified_gram_schmidt(\n"
            "    a: List[List[float]]\n"
            ") -> Tuple[List[List[float]], List[List[float]]]:\n"
            '    """Compute thin QR factorization A = Q @ R via Modified Gram-Schmidt."""\n'
            "    if not a or not a[0]:\n"
            "        return [], []\n"
            "    m, n = len(a), len(a[0])\n"
            "    cols = [[float(a[i][j]) for i in range(m)] for j in range(n)]\n"
            "    q_cols = [[0.0] * m for _ in range(n)]\n"
            "    R = [[0.0] * n for _ in range(n)]\n"
            "    for k in range(n):\n"
            "        norm = math.sqrt(sum(x * x for x in cols[k]))\n"
            "        R[k][k] = norm\n"
            "        if norm < 1e-12:\n"
            "            raise ValueError('rank-deficient column')\n"
            "        q_cols[k] = [x / norm for x in cols[k]]\n"
            "        for j in range(k + 1, n):\n"
            "            r_kj = sum(q_cols[k][i] * cols[j][i] for i in range(m))\n"
            "            R[k][j] = r_kj\n"
            "            for i in range(m):\n"
            "                cols[j][i] -= r_kj * q_cols[k][i]\n"
            "    Q = [[q_cols[j][i] for j in range(n)] for i in range(m)]\n"
            "    return Q, R\n"
        ),
    ),
    _mk_dm(
        "ml_kv_cache_paged_attention_allocator",
        "ml_numerical",
        "medium",
        "vLLM-Style PagedAttention KV-Cache Block Allocator",
        "Implement `PagedKVCache(num_blocks: int, block_size: int)` managing free physical blocks for variable-length sequence allocations: `append_tokens(seq_id, count) -> bool` (allocates ceiling new blocks atomically; fails & rolls back on OOM!), `free_seq(seq_id)`, and `seq_blocks(seq_id) -> list[int]`.",
        "PagedKVCache",
        "O(new_blocks) per append/free and O(num_blocks) space",
        ["ml", "paged-attention", "kv-cache", "llm-serving"],
        [
            "kv = PagedKVCache(4, 4); assert kv.append_tokens('s1', 5) and len(kv.seq_blocks('s1')) == 2 and kv.free_count() == 2",
            "kv = PagedKVCache(2, 4); assert kv.append_tokens('s1', 5) and not kv.append_tokens('s2', 4) and kv.free_count() == 0",
            "kv = PagedKVCache(2, 4); kv.append_tokens('s1', 6); kv.free_seq('s1'); assert kv.free_count() == 2 and kv.seq_blocks('s1') == []",
            "kv = PagedKVCache(3, 4); assert kv.append_tokens('s1', 1) and kv.append_tokens('s1', 3) and len(kv.seq_blocks('s1')) == 1",
        ],
        (
            "1. Maintain LIFO free physical block stack `free_blocks`, per-sequence physical block list `tables[seq_id]`, and `token_len[seq_id]`.\n"
            "2. Atomicity invariant: compute `blocks_needed = ceil((old_len + count) / block_size) - len(tables[seq_id])`; reject BEFORE popping if `blocks_needed > len(free_blocks)` so failed requests cause zero block leaks!\n"
            "3. Notice incremental token appends reuse spare slots in the tail block before requesting new blocks.\n"
            "4. Complexity: O(new_blocks) time and O(num_blocks) space."
        ),
        (
            "import math\nfrom typing import Dict, List\n\n\n"
            "class PagedKVCache:\n"
            '    """vLLM-style non-contiguous KV-cache physical block table allocator."""\n\n'
            "    def __init__(self, num_blocks: int, block_size: int) -> None:\n"
            "        self.block_size = max(1, block_size)\n"
            "        self._free: List[int] = list(range(num_blocks - 1, -1, -1))\n"
            "        self._tables: Dict[str, List[int]] = {}\n"
            "        self._lens: Dict[str, int] = {}\n\n"
            "    def free_count(self) -> int:\n"
            "        return len(self._free)\n\n"
            "    def append_tokens(self, seq_id: str, count: int) -> bool:\n"
            "        if count <= 0:\n"
            "            return True\n"
            "        cur_len = self._lens.get(seq_id, 0)\n"
            "        cur_blocks = self._tables.get(seq_id, [])\n"
            "        need_total = math.ceil((cur_len + count) / self.block_size)\n"
            "        need_new = max(0, need_total - len(cur_blocks))\n"
            "        if need_new > len(self._free):\n"
            "            return False\n"
            "        alloc = [self._free.pop() for _ in range(need_new)]\n"
            "        self._tables.setdefault(seq_id, []).extend(alloc)\n"
            "        self._lens[seq_id] = cur_len + count\n"
            "        return True\n\n"
            "    def free_seq(self, seq_id: str) -> None:\n"
            "        blocks = self._tables.pop(seq_id, [])\n"
            "        self._lens.pop(seq_id, None)\n"
            "        self._free.extend(blocks)\n\n"
            "    def seq_blocks(self, seq_id: str) -> List[int]:\n"
            "        return list(self._tables.get(seq_id, []))\n"
        ),
    ),
    _mk_dm(
        "ml_top_p_nucleus_filter",
        "ml_numerical",
        "medium",
        "Top-K & Top-P (Nucleus) Sampling Probability Filter & Renormalization",
        "Given unnormalized `logits: list[float]`, `top_k: int = 0`, `top_p: float = 1.0`, and `temperature: float = 1.0`, apply temperature scaling + stabilized softmax, restrict to `top_k` (if `> 0`), then keep minimal prefix in descending probability order whose cumulative probability reaches `>= top_p` (always keeping at least top-1!), and renormalize to sum to `1.0`.",
        "nucleus_filter_probs",
        "O(V log V) time and O(V) space",
        ["ml", "sampling", "top-p", "nucleus"],
        [
            "p = nucleus_filter_probs([10.0, 1.0, 0.0], top_p=0.9); assert p[0] == 1.0 and p[1] == 0.0",
            "p = nucleus_filter_probs([1.0, 1.0, 1.0, 1.0], top_k=2, top_p=1.0); assert sum(1 for x in p if x > 0) == 2 and abs(sum(p) - 1.0) < 1e-9",
            "p = nucleus_filter_probs([2.0, 2.0, 0.0], top_p=0.6); assert sum(1 for x in p if x > 0) == 2 and abs(sum(p) - 1.0) < 1e-9",
            "assert nucleus_filter_probs([]) == []",
        ],
        (
            "1. Scale logits by `1 / max(1e-6, temperature)` and compute stabilized softmax.\n"
            "2. Sort token indices descending by probability (tie-breaking by index) to apply `top_k` truncation first, then cumulative `top_p` nucleus cutoff.\n"
            "3. Nucleus invariant: include tokens sequentially until cumulative mass reaches `>= top_p`, ALWAYS retaining index 0 (the highest-probability token) even if `p_0 >= top_p`!\n"
            "4. Renormalize kept tokens into original vocabulary order so probabilities sum to `1.0`.\n"
            "5. Complexity: O(V log V) time and O(V) space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def nucleus_filter_probs(\n"
            "    logits: List[float], top_k: int = 0, top_p: float = 1.0, temperature: float = 1.0\n"
            ") -> List[float]:\n"
            '    """Apply temperature, top-k, and top-p nucleus filtering with exact renormalization."""\n'
            "    if not logits:\n"
            "        return []\n"
            "    temp = max(1e-6, temperature)\n"
            "    scaled = [x / temp for x in logits]\n"
            "    m = max(scaled)\n"
            "    exps = [math.exp(x - m) for x in scaled]\n"
            "    s = sum(exps)\n"
            "    probs = [e / s for e in exps]\n"
            "    order = sorted(range(len(probs)), key=lambda i: (-probs[i], i))\n"
            "    if top_k > 0:\n"
            "        order = order[:top_k]\n"
            "    kept: List[int] = []\n"
            "    cum = 0.0\n"
            "    for idx in order:\n"
            "        kept.append(idx)\n"
            "        cum += probs[idx]\n"
            "        if cum >= top_p - 1e-12:\n"
            "            break\n"
            "    mass = sum(probs[i] for i in kept)\n"
            "    out = [0.0] * len(probs)\n"
            "    for i in kept:\n"
            "        out[i] = probs[i] / mass\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "ml_int8_symmetric_asymmetric_quant",
        "ml_numerical",
        "medium",
        "Int8 Symmetric Tensor Quantization & Dequantization Error Metrics",
        "Implement `quantize_int8_symmetric(vals: list[float]) -> dict` mapping `vals` via `scale = max(abs(x)) / 127.0` (or `1.0` if all zeros) to clamped `[-127, 127]` rounded integers, dequantizing `q * scale`, and returning `{'q': list[int], 'scale': float, 'mae': float, 'max_err': float}`.",
        "quantize_int8_symmetric",
        "O(N) time and O(N) space",
        ["ml", "quantization", "int8"],
        [
            "res = quantize_int8_symmetric([-1.0, 0.0, 0.5, 1.0]); assert res['q'] == [-127, 0, 64, 127] and res['max_err'] < 0.01",
            "res = quantize_int8_symmetric([0.0, 0.0]); assert res['q'] == [0, 0] and res['scale'] == 1.0 and res['mae'] == 0.0",
            "assert quantize_int8_symmetric([]) == {'q': [], 'scale': 1.0, 'mae': 0.0, 'max_err': 0.0}",
            "res = quantize_int8_symmetric([12.7, -6.35]); assert res['q'] == [127, -64]",
        ],
        (
            "1. Compute `abs_max = max(abs(x))` across the tensor; guard `abs_max == 0.0` by setting `scale = 1.0` to avoid division by zero.\n"
            "2. Symmetric quantization invariant: `q = max(-127, min(127, round(x / scale)))` keeps `0.0` mapped strictly to integer `0` (zero zero-point offset!) and clips cleanly to `[-127, 127]`.\n"
            "3. Reconstruct `x_hat = q * scale` and report `mae` and `max_err`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def quantize_int8_symmetric(vals: List[float]) -> Dict[str, Any]:\n"
            '    """Quantize floats to symmetric [-127, 127] int8 with scale and error stats."""\n'
            "    if not vals:\n"
            "        return {'q': [], 'scale': 1.0, 'mae': 0.0, 'max_err': 0.0}\n"
            "    abs_max = max(abs(x) for x in vals)\n"
            "    scale = (abs_max / 127.0) if abs_max > 0.0 else 1.0\n"
            "    qs = [max(-127, min(127, int(round(x / scale)))) for x in vals]\n"
            "    errs = [abs(x - q * scale) for x, q in zip(vals, qs)]\n"
            "    return {\n"
            "        'q': qs,\n"
            "        'scale': scale,\n"
            "        'mae': round(sum(errs) / len(errs), 8),\n"
            "        'max_err': round(max(errs), 8),\n"
            "    }\n"
        ),
    ),
    _mk_dm(
        "ml_mmr_diversity_reranker",
        "ml_numerical",
        "medium",
        "Maximal Marginal Relevance (MMR) Rag Diversity Reranker",
        "Given candidate similarity vectors (or precomputed `rel: list[float]` query relevance and `sim_matrix: list[list[float]]` doc-doc similarity), greedily pick `k` indices maximizing `lam * rel[i] - (1 - lam) * max_{j in selected} sim_matrix[i][j]` (`lam * rel[i]` for first pick, breaking ties by smaller index).",
        "mmr_rerank",
        "O(K * N^2) time and O(K) space",
        ["ml", "rag", "mmr", "reranking"],
        [
            "assert mmr_rerank([0.9, 0.89, 0.7], [[1.0, 0.99, 0.1], [0.99, 1.0, 0.1], [0.1, 0.1, 1.0]], k=2, lam=0.5) == [0, 2]",
            "assert mmr_rerank([0.5, 0.9], [[1.0, 0.0], [0.0, 1.0]], k=2, lam=0.7) == [1, 0]",
            "assert mmr_rerank([], [], k=3) == []",
            "assert mmr_rerank([0.8, 0.6], [[1.0, 0.0], [0.0, 1.0]], k=5) == [0, 1]",
        ],
        (
            "1. Start by selecting the single candidate maximizing `rel[i]` (or `lam * rel[i]`).\n"
            "2. Greedy diversity invariant: maintain `max_sim[i]` = max similarity from candidate `i` to ANY already-selected doc (`O(N)` incremental update per step instead of `O(N*K)` inner scan!).\n"
            "3. At each round pick remaining `i` maximizing `lam * rel[i] - (1 - lam) * max_sim[i]`.\n"
            "4. Complexity: O(K * N) time after initial matrix and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def mmr_rerank(\n"
            "    rel: List[float], sim_matrix: List[List[float]], k: int, lam: float = 0.5\n"
            ") -> List[int]:\n"
            '    """Select up to k diverse, relevant documents using Maximal Marginal Relevance."""\n'
            "    n = len(rel)\n"
            "    if n == 0 or k <= 0:\n"
            "        return []\n"
            "    limit = min(k, n)\n"
            "    selected: List[int] = []\n"
            "    used = [False] * n\n"
            "    first = max(range(n), key=lambda i: (rel[i], -i))\n"
            "    selected.append(first)\n"
            "    used[first] = True\n"
            "    max_sim = [sim_matrix[i][first] for i in range(n)]\n"
            "    while len(selected) < limit:\n"
            "        best_i = -1\n"
            "        best_score = -1e18\n"
            "        for i in range(n):\n"
            "            if not used[i]:\n"
            "                score = lam * rel[i] - (1.0 - lam) * max_sim[i]\n"
            "                if score > best_score + 1e-12:\n"
            "                    best_score = score\n"
            "                    best_i = i\n"
            "        selected.append(best_i)\n"
            "        used[best_i] = True\n"
            "        for i in range(n):\n"
            "            if not used[i] and sim_matrix[i][best_i] > max_sim[i]:\n"
            "                max_sim[i] = sim_matrix[i][best_i]\n"
            "    return selected\n"
        ),
    ),
    _mk_dm(
        "ml_reciprocal_rank_fusion",
        "ml_numerical",
        "easy",
        "Reciprocal Rank Fusion (RRF) Hybrid Dense + Sparse Search Combiner",
        "Combine multiple ranked result lists `rankings: list[list[str]]` (1-indexed ranks `1, 2, ...`) using `score(doc) = sum(1.0 / (k + rank))` across all lists where `doc` appears, returning `[(doc_id, round(score, 8))]` sorted descending by score then ascending `doc_id`.",
        "reciprocal_rank_fusion",
        "O(M log M) time and O(M) space",
        ["ml", "rrf", "hybrid-search"],
        [
            "res = reciprocal_rank_fusion([['d1', 'd2'], ['d2', 'd3']], k=60); assert res[0][0] == 'd2' and abs(res[0][1] - (1/62 + 1/61)) < 1e-6",
            "assert reciprocal_rank_fusion([[], []]) == []",
            "res = reciprocal_rank_fusion([['a', 'b'], ['a', 'c']], k=10); assert res[0][0] == 'a'",
            "res = reciprocal_rank_fusion([['x']], k=60); assert res == [('x', round(1/61, 8))]",
        ],
        (
            "1. Accumulate `scores[doc_id] += 1.0 / (k + rank)` where `rank` is 1-based position inside each retriever list.\n"
            "2. Deduplicate if a retriever accidentally returns duplicate doc IDs within the same list (keep its best/earliest rank).\n"
            "3. Sort descending by fused RRF score, tie-breaking by `doc_id` ascending.\n"
            "4. Complexity: O(total_hits + D log D) time and O(D) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, List, Set, Tuple\n\n\n"
            "def reciprocal_rank_fusion(\n"
            "    rankings: List[List[str]], k: int = 60\n"
            ") -> List[Tuple[str, float]]:\n"
            '    """Fuse multiple ranked candidate lists via Reciprocal Rank Fusion."""\n'
            "    scores: DefaultDict[str, float] = defaultdict(float)\n"
            "    for rlist in rankings:\n"
            "        seen: Set[str] = set()\n"
            "        for rank, doc_id in enumerate(rlist, start=1):\n"
            "            if doc_id not in seen:\n"
            "                seen.add(doc_id)\n"
            "                scores[doc_id] += 1.0 / (k + rank)\n"
            "    out = [(d, round(s, 8)) for d, s in scores.items()]\n"
            "    out.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "ml_kmeans_pp_lloyd",
        "ml_numerical",
        "hard",
        "Deterministic Furthest-First / K-Means++ Clustering with Convergence Stop",
        "Implement `kmeans_fit(points: list[list[float]], k: int, max_iters: int = 50)` using deterministic max-min-distance seeding (starting at index 0, picking next centroid maximizing min squared distance to existing centroids) followed by Lloyd assignment & mean update until assignments stop changing.",
        "kmeans_fit",
        "O(iters * N * K * D) time and O((N + K) * D) space",
        ["ml", "kmeans", "clustering"],
        [
            "c, labels = kmeans_fit([[0.0, 0.0], [0.1, -0.1], [10.0, 10.0], [10.2, 9.9]], 2); assert labels[0] == labels[1] and labels[2] == labels[3] and labels[0] != labels[2]",
            "c, labels = kmeans_fit([[1.0], [2.0]], 5); assert len(c) == 2 and labels == [0, 1]",
            "assert kmeans_fit([], 2) == ([], [])",
            "c, labels = kmeans_fit([[5.0, 5.0], [5.0, 5.0]], 1); assert labels == [0, 0] and c == [[5.0, 5.0]]",
        ],
        (
            "1. Seed centroids deterministically via Gonzalez / furthest-first initialization: pick `points[0]`, then iteratively choose the point maximizing `min_{c} ||x - c||^2` so distant clusters start well-separated!\n"
            "2. Lloyd recurrence: assign every point to nearest centroid (smallest squared Euclidean distance), recompute each cluster mean (preserving previous centroid if empty), and break early once `assignments` stabilize.\n"
            "3. Clamp `k <= len(points)` cleanly and handle empty input `[]`.\n"
            "4. Complexity: O(iters * N * K * D) time and O((N + K) * D) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def kmeans_fit(\n"
            "    points: List[List[float]], k: int, max_iters: int = 50\n"
            ") -> Tuple[List[List[float]], List[int]]:\n"
            '    """Cluster points deterministically via furthest-first init + Lloyd iterations."""\n'
            "    n = len(points)\n"
            "    if n == 0 or k <= 0:\n"
            "        return [], []\n"
            "    k = min(k, n)\n"
            "    dim = len(points[0])\n"
            "    def dist2(a: List[float], b: List[float]) -> float:\n"
            "        return sum((a[d] - b[d]) ** 2 for d in range(dim))\n"
            "    centroids = [list(points[0])]\n"
            "    for _ in range(1, k):\n"
            "        nxt = max(range(n), key=lambda i: min(dist2(points[i], c) for c in centroids))\n"
            "        centroids.append(list(points[nxt]))\n"
            "    labels = [-1] * n\n"
            "    for _ in range(max_iters):\n"
            "        new_labels = [min(range(k), key=lambda j: dist2(p, centroids[j])) for p in points]\n"
            "        if new_labels == labels:\n"
            "            break\n"
            "        labels = new_labels\n"
            "        sums = [[0.0] * dim for _ in range(k)]\n"
            "        cnts = [0] * k\n"
            "        for p, lb in zip(points, labels):\n"
            "            cnts[lb] += 1\n"
            "            for d in range(dim):\n"
            "                sums[lb][d] += p[d]\n"
            "        for j in range(k):\n"
            "            if cnts[j] > 0:\n"
            "                centroids[j] = [sums[j][d] / cnts[j] for d in range(dim)]\n"
            "    return centroids, labels\n"
        ),
    ),
    _mk_dm(
        "ml_auroc_trapezoidal",
        "ml_numerical",
        "medium",
        "Exact ROC-AUC (AUROC) via Tied-Score Averaging & Trapezoidal Integration",
        "Compute exact ROC-AUC given `scores: list[float]` and binary `labels: list[int]` (`0` or `1`) handling tied scores properly via Mann-Whitney rank / grouped trapezoidal integration. Return `None` if all labels belong to one class.",
        "compute_auroc",
        "O(N log N) time and O(N) space",
        ["ml", "auroc", "evaluation"],
        [
            "assert abs(compute_auroc([0.9, 0.8, 0.3, 0.1], [1, 1, 0, 0]) - 1.0) < 1e-9",
            "assert abs(compute_auroc([0.5, 0.5, 0.5, 0.5], [1, 0, 1, 0]) - 0.5) < 1e-9",
            "assert abs(compute_auroc([0.1, 0.4, 0.35, 0.8], [0, 0, 1, 1]) - 0.75) < 1e-9",
            "assert compute_auroc([0.9, 0.8], [1, 1]) is None",
        ],
        (
            "1. Count total positives `P` and negatives `N`; if `P == 0` or `N == 0`, AUROC is undefined -> return `None`.\n"
            "2. Tie-handling invariant: sort pairs `(score, label)` descending, group identical `score` blocks together (`dp`, `dn`), and integrate trapezoid `(tp_prev + tp_curr) / 2 * dn` BEFORE normalizing by `P * N` (avoiding biased tie orderings!).\n"
            "3. Verify constant scores always yield `0.5` exactly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def compute_auroc(scores: List[float], labels: List[int]) -> Optional[float]:\n"
            '    """Compute tie-exact ROC-AUC via grouped trapezoidal integration."""\n'
            "    pos = sum(1 for y in labels if y == 1)\n"
            "    neg = sum(1 for y in labels if y == 0)\n"
            "    if pos == 0 or neg == 0:\n"
            "        return None\n"
            "    pairs = sorted(zip(scores, labels), key=lambda x: -x[0])\n"
            "    tp = fp = 0\n"
            "    area = 0.0\n"
            "    i = 0\n"
            "    n = len(pairs)\n"
            "    while i < n:\n"
            "        j = i\n"
            "        dp = dn = 0\n"
            "        while j < n and pairs[j][0] == pairs[i][0]:\n"
            "            if pairs[j][1] == 1:\n"
            "                dp += 1\n"
            "            else:\n"
            "                dn += 1\n"
            "            j += 1\n"
            "        prev_tp = tp\n"
            "        tp += dp\n"
            "        fp += dn\n"
            "        area += 0.5 * (prev_tp + tp) * dn\n"
            "        i = j\n"
            "    return round(area / (pos * neg), 8)\n"
        ),
    ),
    _mk_dm(
        "ml_ece_calibration_error",
        "ml_numerical",
        "easy",
        "Expected Calibration Error (ECE) over Uniform Confidence Bins",
        "Compute Expected Calibration Error `sum_b (|B_b| / N) * |acc(B_b) - conf(B_b)|` given `probs: list[float]` (`0..1`), `correct: list[int]` (`0` or `1`), and `num_bins: int = 10` (placing `p == 1.0` cleanly inside the last bin `num_bins - 1`).",
        "expected_calibration_error",
        "O(N + B) time and O(B) space",
        ["ml", "calibration", "ece"],
        [
            "assert abs(expected_calibration_error([0.9, 0.9, 0.1, 0.1], [1, 1, 0, 0], 10) - 0.1) < 1e-9",
            "assert abs(expected_calibration_error([1.0, 0.0], [1, 0], 5) - 0.0) < 1e-9",
            "assert expected_calibration_error([], [], 10) == 0.0",
            "assert expected_calibration_error([0.85, 0.85], [0, 0], 10) == 0.85",
        ],
        (
            "1. Map confidence `p in [0, 1]` to bin `min(num_bins - 1, int(p * num_bins))` so `p == 1.0` lands in the final bin.\n"
            "2. Calibration invariant: sum weighted bin discrepancies `(cnt / N) * |mean_acc - mean_conf|` over all non-empty bins.\n"
            "3. Guard empty inputs returning `0.0`.\n"
            "4. Complexity: O(N + B) time and O(B) space."
        ),
        (
            "from typing import List\n\n\n"
            "def expected_calibration_error(\n"
            "    probs: List[float], correct: List[int], num_bins: int = 10\n"
            ") -> float:\n"
            '    """Compute binned Expected Calibration Error (ECE)."""\n'
            "    n = len(probs)\n"
            "    if n == 0:\n"
            "        return 0.0\n"
            "    b = max(1, num_bins)\n"
            "    cnt = [0] * b\n"
            "    sum_p = [0.0] * b\n"
            "    sum_c = [0] * b\n"
            "    for p, c in zip(probs, correct):\n"
            "        idx = min(b - 1, max(0, int(p * b)))\n"
            "        cnt[idx] += 1\n"
            "        sum_p[idx] += p\n"
            "        sum_c[idx] += c\n"
            "    ece = 0.0\n"
            "    for i in range(b):\n"
            "        if cnt[i] > 0:\n"
            "            ece += (cnt[i] / n) * abs((sum_c[i] / cnt[i]) - (sum_p[i] / cnt[i]))\n"
            "    return round(ece, 8)\n"
        ),
    ),
    _mk_dm(
        "ml_cosine_warmup_lr_schedule",
        "ml_numerical",
        "easy",
        "Linear Warmup + Cosine Decay Learning Rate Schedule",
        "Compute learning rate at `step` (`0 <= step <= total_steps`) given `max_lr`, `min_lr`, `warmup_steps`, and `total_steps`: linear ramp `max_lr * (step + 1) / warmup_steps` during warmup (`step < warmup_steps`), then cosine decay between `max_lr` and `min_lr`.",
        "cosine_warmup_lr",
        "O(1) time and O(1) space",
        ["ml", "lr-schedule", "cosine-annealing"],
        [
            "assert abs(cosine_warmup_lr(0, 1e-3, 1e-5, 10, 100) - 1e-4) < 1e-9",
            "assert abs(cosine_warmup_lr(9, 1e-3, 1e-5, 10, 100) - 1e-3) < 1e-9",
            "assert abs(cosine_warmup_lr(100, 1e-3, 1e-5, 10, 100) - 1e-5) < 1e-9",
            "assert abs(cosine_warmup_lr(55, 1.0, 0.0, 10, 100) - 0.5) < 1e-9",
        ],
        (
            "1. During warmup (`step < warmup_steps`), linearly scale `max_lr * (step + 1) / warmup_steps`.\n"
            "2. Cosine decay invariant: compute normalized progress `t = min(1.0, (step - warmup_steps) / max(1, total_steps - warmup_steps))`, returning `min_lr + 0.5 * (max_lr - min_lr) * (1 + cos(pi * t))`!\n"
            "3. Clamp `step >= total_steps` smoothly at `min_lr` and handle `warmup_steps == 0` cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n\n\n"
            "def cosine_warmup_lr(\n"
            "    step: int, max_lr: float, min_lr: float, warmup_steps: int, total_steps: int\n"
            ") -> float:\n"
            '    """Compute learning rate with linear warmup followed by cosine decay."""\n'
            "    if warmup_steps > 0 and step < warmup_steps:\n"
            "        return max_lr * (step + 1) / warmup_steps\n"
            "    if step >= total_steps:\n"
            "        return min_lr\n"
            "    denom = max(1, total_steps - warmup_steps)\n"
            "    t = (step - warmup_steps) / denom\n"
            "    return min_lr + 0.5 * (max_lr - min_lr) * (1.0 + math.cos(math.pi * t))\n"
        ),
    ),
    _mk_dm(
        "ml_global_grad_norm_clipper",
        "ml_numerical",
        "easy",
        "Global L2 Gradient Norm Clipping (`torch.nn.utils.clip_grad_norm_` Semantics)",
        "Given gradient tensors (flattened lists `grads: list[list[float]]`) and `max_norm > 0`, compute global L2 norm `total_norm = sqrt(sum(g^2))`, and if `total_norm > max_norm` scale EVERY gradient uniformly by `max_norm / (total_norm + 1e-6)`, returning `(total_norm, clipped_grads)`.",
        "clip_grad_norm",
        "O(P) time and O(P) space",
        ["ml", "gradient-clipping", "training"],
        [
            "n, cg = clip_grad_norm([[3.0, 4.0]], 2.5); assert abs(n - 5.0) < 1e-9 and abs(cg[0][0] - 1.5) < 1e-5",
            "n, cg = clip_grad_norm([[0.3, 0.4]], 5.0); assert abs(n - 0.5) < 1e-9 and cg == [[0.3, 0.4]]",
            "n, cg = clip_grad_norm([[]], 1.0); assert n == 0.0 and cg == [[]]",
            "n, cg = clip_grad_norm([[0.0, 0.0]], 1.0); assert n == 0.0 and cg == [[0.0, 0.0]]",
        ],
        (
            "1. Compute total global L2 norm across ALL parameter groups before modifying any gradient so direction ratios between layers are strictly preserved!\n"
            "2. Clipping invariant: compute `coef = max_norm / (total_norm + 1e-6)` and multiply all entries ONLY when `coef < 1.0`.\n"
            "3. Handle empty tensors and zero-norm gradients without dividing by zero.\n"
            "4. Complexity: O(total_params) time and space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def clip_grad_norm(grads: List[List[float]], max_norm: float) -> Tuple[float, List[List[float]]]:\n"
            '    """Scale all parameter gradients uniformly when global L2 norm exceeds max_norm."""\n'
            "    total_norm = math.sqrt(sum(g * g for vec in grads for g in vec))\n"
            "    if total_norm > max_norm and max_norm > 0.0:\n"
            "        scale = max_norm / (total_norm + 1e-6)\n"
            "        return total_norm, [[g * scale for g in vec] for vec in grads]\n"
            "    return total_norm, [list(vec) for vec in grads]\n"
        ),
    ),
    _mk_dm(
        "ml_layernorm_forward",
        "ml_numerical",
        "easy",
        "Layer Normalization (`gamma * (x - mean) / sqrt(var + eps) + beta`)",
        "Implement `layer_norm(x: list[float], gamma: list[float], beta: list[float], eps: float = 1e-5) -> list[float]` normalizing across features to zero mean and unit variance before affine `(gamma, beta)` scaling.",
        "layer_norm",
        "O(D) time and O(D) space",
        ["ml", "layernorm", "transformer"],
        [
            "y = layer_norm([1.0, 3.0], [1.0, 1.0], [0.0, 0.0]); assert abs(y[0] + 1.0) < 1e-4 and abs(y[1] - 1.0) < 1e-4",
            "y = layer_norm([5.0, 5.0], [2.0, 2.0], [1.0, -1.0]); assert y == [1.0, -1.0]",
            "assert layer_norm([], [], []) == []",
            "y = layer_norm([2.0, 4.0, 6.0], [1.0]*3, [0.0]*3); assert abs(sum(y)) < 1e-9",
        ],
        (
            "1. Compute feature mean `mu = sum(x) / D` and population variance `var = sum((v - mu)^2) / D` (NOT `D - 1` sample variance, matching PyTorch `nn.LayerNorm`).\n"
            "2. Affine invariant: `inv_std = 1.0 / sqrt(var + eps)` stabilizes zero-variance inputs cleanly before applying `gamma * (v - mu) * inv_std + beta`!\n"
            "3. Handle empty feature vector cleanly.\n"
            "4. Complexity: O(D) time and O(D) space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def layer_norm(\n"
            "    x: List[float], gamma: List[float], beta: List[float], eps: float = 1e-5\n"
            ") -> List[float]:\n"
            '    """Compute LayerNorm with population variance and affine (gamma, beta) parameters."""\n'
            "    d = len(x)\n"
            "    if d == 0:\n"
            "        return []\n"
            "    mu = sum(x) / d\n"
            "    var = sum((v - mu) ** 2 for v in x) / d\n"
            "    inv = 1.0 / math.sqrt(var + eps)\n"
            "    return [gamma[i] * ((x[i] - mu) * inv) + beta[i] for i in range(d)]\n"
        ),
    ),
    _mk_dm(
        "ml_gaussian_elimination_linear_solve",
        "ml_numerical",
        "hard",
        "Gaussian Elimination with Partial Pivoting (`A x = b` Exact Solver)",
        "Solve `n x n` linear system `A x = b` via Gaussian elimination with scaled/absolute partial pivoting, raising `ValueError` on singular matrices (`|pivot| < 1e-12`) and handling `n == 0` -> `[]`.",
        "solve_linear_system",
        "O(N^3) time and O(N^2) space",
        ["ml", "linear-algebra", "gaussian-elimination"],
        [
            "x = solve_linear_system([[2.0, 1.0], [1.0, 3.0]], [1.0, 2.0]); assert abs(x[0] - 0.2) < 1e-9 and abs(x[1] - 0.6) < 1e-9",
            "x = solve_linear_system([[0.0, 1.0], [1.0, 1.0]], [2.0, 5.0]); assert abs(x[0] - 3.0) < 1e-9 and abs(x[1] - 2.0) < 1e-9",
            "assert solve_linear_system([], []) == []",
            "ok = False\ntry:\n    solve_linear_system([[1.0, 2.0], [2.0, 4.0]], [3.0, 6.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Copy `[A | b]` into an augmented `n x (n + 1)` matrix so caller inputs are never mutated.\n"
            "2. Pivot stability invariant: at column `col`, swap row `col` with `argmax_{r >= col} |M[r][col]|` (preventing division by zero even when `M[col][col] == 0` like permutation matrices!).\n"
            "3. Eliminate below diagonal, then back-substitute from row `n - 1` up to `0`.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def solve_linear_system(a: List[List[float]], b: List[float]) -> List[float]:\n"
            '    """Solve Ax = b using Gaussian elimination with partial pivoting."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    aug = [list(map(float, row)) + [float(b[i])] for i, row in enumerate(a)]\n"
            "    for col in range(n):\n"
            "        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))\n"
            "        if abs(aug[piv][col]) < 1e-12:\n"
            "            raise ValueError('singular matrix')\n"
            "        aug[col], aug[piv] = aug[piv], aug[col]\n"
            "        p = aug[col][col]\n"
            "        for r in range(col + 1, n):\n"
            "            factor = aug[r][col] / p\n"
            "            if factor != 0.0:\n"
            "                for c in range(col, n + 1):\n"
            "                    aug[r][c] -= factor * aug[col][c]\n"
            "    x = [0.0] * n\n"
            "    for r in range(n - 1, -1, -1):\n"
            "        s = aug[r][n] - sum(aug[r][c] * x[c] for c in range(r + 1, n))\n"
            "        x[r] = s / aug[r][r]\n"
            "    return x\n"
        ),
    ),
    _mk_dm(
        "ml_ridge_regression_closed_form",
        "ml_numerical",
        "hard",
        "L2-Regularized Ridge Regression Closed-Form Solver `(X^T X + lam I)^-1 X^T y`",
        "Given design matrix `X: [N, D]`, targets `y: [N]`, and `lam > 0`, compute exact weights `w = (X^T X + lam * I)^-1 X^T y` using Gaussian elimination with partial pivoting (handling collinear features safely via `lam * I` conditioning!).",
        "fit_ridge_regression",
        "O(N * D^2 + D^3) time and O(D^2) space",
        ["ml", "ridge-regression", "linear-algebra"],
        [
            "w = fit_ridge_regression([[1.0], [2.0], [3.0]], [2.0, 4.0, 6.0], lam=1e-6); assert abs(w[0] - 2.0) < 1e-4",
            "w = fit_ridge_regression([[1.0, 1.0], [2.0, 2.0]], [2.0, 4.0], lam=0.1); assert len(w) == 2 and abs(w[0] - w[1]) < 1e-6",
            "assert fit_ridge_regression([], [], lam=1.0) == []",
            "w_hi = fit_ridge_regression([[1.0], [2.0]], [2.0, 4.0], lam=10.0); w_lo = fit_ridge_regression([[1.0], [2.0]], [2.0, 4.0], lam=0.01); assert w_hi[0] < w_lo[0]",
        ],
        (
            "1. Form Gram matrix `G = X^T X + lam * I` (`D x D`) and right-hand side `rhs = X^T y` (`D`).\n"
            "2. Regularization invariant: adding `lam > 0` to every diagonal entry makes `G` strictly symmetric positive-definite even when features are linearly dependent or `N < D`!\n"
            "3. Solve `G w = rhs` with partial-pivoted Gaussian elimination.\n"
            "4. Complexity: O(N * D^2 + D^3) time and O(D^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def fit_ridge_regression(\n"
            "    x: List[List[float]], y: List[float], lam: float = 1.0\n"
            ") -> List[float]:\n"
            '    """Fit closed-form L2 Ridge Regression weights (X^T X + lam I)^-1 X^T y."""\n'
            "    if not x or not x[0]:\n"
            "        return []\n"
            "    n, d = len(x), len(x[0])\n"
            "    aug = [[0.0] * (d + 1) for _ in range(d)]\n"
            "    for i in range(d):\n"
            "        aug[i][i] = float(lam)\n"
            "        for j in range(d):\n"
            "            aug[i][j] += sum(x[r][i] * x[r][j] for r in range(n))\n"
            "        aug[i][d] = sum(x[r][i] * y[r] for r in range(n))\n"
            "    for col in range(d):\n"
            "        piv = max(range(col, d), key=lambda r: abs(aug[r][col]))\n"
            "        aug[col], aug[piv] = aug[piv], aug[col]\n"
            "        for r in range(col + 1, d):\n"
            "            f = aug[r][col] / aug[col][col]\n"
            "            for c in range(col, d + 1):\n"
            "                aug[r][c] -= f * aug[col][c]\n"
            "    w = [0.0] * d\n"
            "    for r in range(d - 1, -1, -1):\n"
            "        w[r] = (aug[r][d] - sum(aug[r][c] * w[c] for c in range(r + 1, d))) / aug[r][r]\n"
            "    return w\n"
        ),
    ),
    _mk_dm(
        "ml_beam_search_length_penalty",
        "ml_numerical",
        "medium",
        "Autoregressive Beam Search Decoder with Wu et al. Length Penalty",
        "Given step transition function `next_logprobs(seq: tuple[int, ...]) -> dict[int, float]`, `eos_id: int`, `beam_width: int`, `max_len: int`, and `alpha: float = 0.6` (`lp = ((5 + len) / 6) ** alpha`), find the highest length-normalized sequence ending in `eos_id` or reaching `max_len`.",
        "beam_search_decode",
        "O(T * B * V log(B * V)) time and O(B * T) space",
        ["ml", "beam-search", "decoding"],
        [
            "fn = lambda s: {2: -0.2, 3: -1.5} if not s else ({99: -0.1} if s[-1] == 2 else {99: -0.01}); seq, sc = beam_search_decode(fn, eos_id=99, beam_width=2, max_len=4); assert seq == (2, 99)",
            "fn = lambda s: {1: -1.0, 2: -0.5} if len(s) == 0 else ({3: -0.1} if s == (1,) else {3: -2.0}); seq, _ = beam_search_decode(fn, eos_id=99, beam_width=2, max_len=2); assert seq == (1, 3)",
            "fn = lambda s: {99: -0.5}; seq, _ = beam_search_decode(fn, eos_id=99, beam_width=2, max_len=3); assert seq == (99,)",
            "fn = lambda s: {}; seq, _ = beam_search_decode(fn, eos_id=99, beam_width=2, max_len=3); assert seq == ()",
        ],
        (
            "1. Maintain top `beam_width` active `(raw_logprob, seq)` prefixes alongside `completed` beams that emitted `eos_id`.\n"
            "2. Length-normalization invariant: divide raw sum of log-probs ONLY by `((5 + len(seq)) / 6.0) ** alpha` when ranking final/completed candidates so shorter hypotheses are not unfairly favored by raw negative sums!\n"
            "3. Handle `eos_id` early finish, dead-end dictionaries, and `max_len == 0` gracefully.\n"
            "4. Complexity: O(max_len * B * V log(B * V)) time and O(B * max_len) space."
        ),
        (
            "from typing import Callable, Dict, List, Tuple\n\n\n"
            "def beam_search_decode(\n"
            "    next_logprobs: Callable[[Tuple[int, ...]], Dict[int, float]],\n"
            "    eos_id: int,\n"
            "    beam_width: int,\n"
            "    max_len: int,\n"
            "    alpha: float = 0.6,\n"
            ") -> Tuple[Tuple[int, ...], float]:\n"
            '    """Run autoregressive beam search with Google NMT length penalty."""\n'
            "    def norm_score(raw: float, length: int) -> float:\n"
            "        lp = ((5.0 + max(1, length)) / 6.0) ** alpha\n"
            "        return raw / lp\n"
            "    active: List[Tuple[float, Tuple[int, ...]]] = [(0.0, ())]\n"
            "    completed: List[Tuple[float, Tuple[int, ...]]] = []\n"
            "    for _ in range(max_len):\n"
            "        if not active:\n"
            "            break\n"
            "        cands: List[Tuple[float, Tuple[int, ...]]] = []\n"
            "        for score, seq in active:\n"
            "            dist = next_logprobs(seq)\n"
            "            if not dist:\n"
            "                completed.append((score, seq))\n"
            "                continue\n"
            "            for tok, lp in dist.items():\n"
            "                nseq = seq + (tok,)\n"
            "                nscore = score + lp\n"
            "                if tok == eos_id:\n"
            "                    completed.append((nscore, nseq))\n"
            "                else:\n"
            "                    cands.append((nscore, nseq))\n"
            "        cands.sort(key=lambda x: (-x[0], x[1]))\n"
            "        active = cands[:beam_width]\n"
            "    pool = completed + active\n"
            "    best_raw, best_seq = max(pool, key=lambda x: (norm_score(x[0], len(x[1])), -len(x[1])))\n"
            "    return best_seq, round(norm_score(best_raw, len(best_seq)), 6)\n"
        ),
    ),
    _mk_dm(
        "ml_power_iteration_dominant_eigen",
        "ml_numerical",
        "medium",
        "Dominant Eigenvalue & Eigenvector via Power Iteration (PCA 1st Component)",
        "Given square matrix `A: [n, n]`, compute `(eigenvalue, unit_eigenvector)` using normalized power iteration initialized to `[1/sqrt(n), ...]` with sign canonicalization (first non-tiny entry positive) and convergence threshold `tol = 1e-9`.",
        "power_iteration_pca1",
        "O(iters * N^2) time and O(N) space",
        ["ml", "pca", "eigenvalue", "power-iteration"],
        [
            "lam, vec = power_iteration_pca1([[2.0, 0.0], [0.0, 5.0]]); assert abs(lam - 5.0) < 1e-6 and abs(vec[1] - 1.0) < 1e-6",
            "lam, vec = power_iteration_pca1([[3.0, 1.0], [1.0, 3.0]]); assert abs(lam - 4.0) < 1e-6 and abs(vec[0] - vec[1]) < 1e-5",
            "assert power_iteration_pca1([]) == (0.0, [])",
            "lam, vec = power_iteration_pca1([[7.0]]); assert abs(lam - 7.0) < 1e-9 and vec == [1.0]",
        ],
        (
            "1. Initialize unit vector `v = [1 / sqrt(n)] * n` (if `sum(A @ v) == 0`, fall back to `[1, 0, ...]` so antisymmetric cancellations do not collapse to zero!).\n"
            "2. Rayleigh quotient invariant: each step computes `w = A @ v`, `rayleigh = dot(v, w)`, normalizes `v_next = w / ||w||_2` with canonical sign, and checks `||v_next - v||_2 < tol`.\n"
            "3. Handle `n == 0` and `n == 1` cleanly.\n"
            "4. Complexity: O(iters * N^2) time and O(N) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def power_iteration_pca1(\n"
            "    a: List[List[float]], max_iters: int = 200, tol: float = 1e-9\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Estimate dominant eigenvalue and canonical unit eigenvector via power iteration."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return 0.0, []\n"
            "    v = [1.0 / math.sqrt(n)] * n\n"
            "    lam = 0.0\n"
            "    for _ in range(max_iters):\n"
            "        w = [sum(a[i][j] * v[j] for j in range(n)) for i in range(n)]\n"
            "        norm = math.sqrt(sum(x * x for x in w))\n"
            "        if norm < 1e-15:\n"
            "            return 0.0, v\n"
            "        nxt = [x / norm for x in w]\n"
            "        for val in nxt:\n"
            "            if abs(val) > 1e-9:\n"
            "                if val < 0:\n"
            "                    nxt = [-x for x in nxt]\n"
            "                break\n"
            "        lam = sum(v[i] * w[i] for i in range(n))\n"
            "        diff = math.sqrt(sum((nxt[i] - v[i]) ** 2 for i in range(n)))\n"
            "        v = nxt\n"
            "        if diff < tol:\n"
            "            break\n"
            "    return round(lam, 8), v\n"
        ),
    ),
    _mk_dm(
        "ml_kalman_filter_1d",
        "ml_numerical",
        "medium",
        "Discrete 1D Kalman Filter Predict-Update Loop Returning Filtered Estimates & Variances",
        "Implement `kalman_1d(measurements: list[float], x0: float, p0: float, q: float, r: float) -> list[tuple[float, float]]` predicting `p_pred = p + q`, computing Kalman gain `K = p_pred / (p_pred + r)`, updating `x = x + K * (z - x)` and `p = (1 - K) * p_pred` per step.",
        "kalman_1d",
        "O(T) time and O(T) space",
        ["ml", "kalman-filter", "state-estimation"],
        [
            "out = kalman_1d([10.0, 10.0, 10.0], 0.0, 10.0, 0.1, 1.0); assert out[-1][0] > 9.5 and out[-1][1] < out[0][1]",
            "out = kalman_1d([5.0], 5.0, 1.0, 0.0, 1.0); assert out == [(5.0, 0.5)]",
            "assert kalman_1d([], 0.0, 1.0, 0.1, 1.0) == []",
            "out = kalman_1d([10.0], 0.0, 1.0, 0.0, 1e9); assert out[0][0] < 0.01",
        ],
        (
            "1. Predict step increases state uncertainty by process noise variance: `p_pred = p + q` (`x_pred = x` for constant-state random walk).\n"
            "2. Gain invariant: `K = p_pred / (p_pred + r)` cleanly balances prior trust vs noisy sensor (`r -> inf => K -> 0`, `r -> 0 => K -> 1`).\n"
            "3. Update posterior state `x + K * (z - x)` and covariance `(1 - K) * p_pred` at every measurement.\n"
            "4. Complexity: O(T) time and O(T) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def kalman_1d(\n"
            "    measurements: List[float], x0: float, p0: float, q: float, r: float\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Run 1D predict-update Kalman filter returning (estimate, variance) per step."""\n'
            "    x, p = float(x0), float(p0)\n"
            "    out: List[Tuple[float, float]] = []\n"
            "    for z in measurements:\n"
            "        p_pred = p + q\n"
            "        k = p_pred / (p_pred + r)\n"
            "        x = x + k * (z - x)\n"
            "        p = (1.0 - k) * p_pred\n"
            "        out.append((round(x, 8), round(p, 8)))\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "ml_bleu4_clipped_precision",
        "ml_numerical",
        "medium",
        "Corpus / Sentence BLEU-4 Score with Clipped N-Gram Precision & Brevity Penalty",
        "Compute smoothed/exact BLEU-4 (`max_n = 4`) given `candidate: list[str]` and `references: list[list[str]]`: clip each n-gram count to `max_ref_count`, compute precision for orders `1..4`, apply geometric mean `exp(mean(log(p_n)))`, and multiply by brevity penalty `min(1, exp(1 - closest_ref_len / cand_len))` (return `0.0` if any n-gram precision is 0 or empty).",
        "compute_bleu4",
        "O(N * max_n) time and O(N) space",
        ["ml", "bleu", "nlp-eval"],
        [
            "assert abs(compute_bleu4(['the','cat','sat','on','the','mat'], [['the','cat','sat','on','the','mat']]) - 1.0) < 1e-9",
            "assert compute_bleu4(['the']*6, [['the','cat','sat','on','the','mat']]) < 0.2",
            "assert compute_bleu4([], [['a','b','c','d']]) == 0.0",
            "assert abs(compute_bleu4(['a','b','c','d'], [['a','b','c','d','e']]) - 0.77880078) < 1e-5",
        ],
        (
            "1. For each order `n = 1..4`, compute `max_ref_counts[ngram]` across all `references`, then sum clipped candidate counts `min(cand_c[ng], max_ref_c[ng])`.\n"
            "2. Clipped-precision invariant prevents degenerate repeated unigrams (`'the the the...'`) from inflating score!\n"
            "3. Choose reference length closest to `len(candidate)` (ties broken by shorter length) for brevity penalty `exp(1 - ref_len / cand_len)` when `cand_len < ref_len`.\n"
            "4. Complexity: O(L * R * 4) time and O(unique n-grams) space."
        ),
        (
            "from collections import Counter\nimport math\nfrom typing import List, Tuple\n\n\n"
            "def compute_bleu4(candidate: List[str], references: List[List[str]]) -> float:\n"
            '    """Compute exact sentence BLEU-4 with multi-reference clipped n-gram precision."""\n'
            "    c_len = len(candidate)\n"
            "    if c_len < 4 or not references:\n"
            "        return 0.0\n"
            "    log_sum = 0.0\n"
            "    for n in range(1, 5):\n"
            "        cand_ng: Counter[Tuple[str, ...]] = Counter(\n"
            "            tuple(candidate[i:i + n]) for i in range(c_len - n + 1)\n"
            "        )\n"
            "        max_ref: Counter[Tuple[str, ...]] = Counter()\n"
            "        for ref in references:\n"
            "            r_ng: Counter[Tuple[str, ...]] = Counter(\n"
            "                tuple(ref[i:i + n]) for i in range(max(0, len(ref) - n + 1))\n"
            "            )\n"
            "            for ng, cnt in r_ng.items():\n"
            "                if cnt > max_ref[ng]:\n"
            "                    max_ref[ng] = cnt\n"
            "        clipped = sum(min(cnt, max_ref[ng]) for ng, cnt in cand_ng.items())\n"
            "        total = sum(cand_ng.values())\n"
            "        if clipped == 0 or total == 0:\n"
            "            return 0.0\n"
            "        log_sum += math.log(clipped / total) / 4.0\n"
            "    best_r = min((len(r) for r in references), key=lambda rl: (abs(rl - c_len), rl))\n"
            "    bp = 1.0 if c_len >= best_r else math.exp(1.0 - best_r / c_len)\n"
            "    return round(bp * math.exp(log_sum), 8)\n"
        ),
    ),
    _mk_dm(
        "ml_tfidf_cosine_search",
        "ml_numerical",
        "medium",
        "TF-IDF Sparse Vectorizer & Cosine Similarity Retriever",
        "Given corpus `docs: list[list[str]]` and `query: list[str]`, compute smooth IDF `ln((1 + N) / (1 + df)) + 1` with L2-normalized TF vectors (`tf = count / len(doc)` or raw count; note normalized cosine is scale-invariant per doc!), returning `(doc_idx, round(cos, 6))` sorted descending by similarity then `doc_idx`.",
        "tfidf_cosine_search",
        "O(total_tokens + N * |Q|) time and O(V + total_tokens) space",
        ["ml", "tfidf", "cosine-similarity"],
        [
            "res = tfidf_cosine_search([['rust', 'systems'], ['python', 'ml'], ['rust', 'wasm']], ['rust', 'wasm']); assert res[0][0] == 2 and res[0][1] > res[1][1] and res[2][1] == 0.0",
            "assert tfidf_cosine_search([], ['a']) == []",
            "res = tfidf_cosine_search([['a', 'b'], ['a', 'b']], []); assert res == [(0, 0.0), (1, 0.0)]",
            "res = tfidf_cosine_search([['exact']], ['exact']); assert abs(res[0][1] - 1.0) < 1e-6",
        ],
        (
            "1. Compute document frequencies `df[t]` over unique terms in each document and smooth IDF `1 + ln((1 + N) / (1 + df[t]))`.\n"
            "2. Cosine invariant: weight both query and document vectors by `tf * idf`, divide inner product by `||q||_2 * ||d||_2` (returning `0.0` if either norm is zero!).\n"
            "3. Sort descending by similarity score then ascending `doc_idx`.\n"
            "4. Complexity: O(total_tokens + D * |Q|) time and O(vocab) space."
        ),
        (
            "from collections import Counter\nimport math\nfrom typing import Dict, List, Tuple\n\n\n"
            "def tfidf_cosine_search(\n"
            "    docs: List[List[str]], query: List[str]\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Rank documents by L2-normalized smooth TF-IDF cosine similarity."""\n'
            "    n = len(docs)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    df: Counter[str] = Counter()\n"
            "    for d in docs:\n"
            "        for tok in set(d):\n"
            "            df[tok] += 1\n"
            "    def idf(t: str) -> float:\n"
            "        return math.log((1.0 + n) / (1.0 + df.get(t, 0))) + 1.0\n"
            "    q_cnt = Counter(query)\n"
            "    q_vec: Dict[str, float] = {t: c * idf(t) for t, c in q_cnt.items()}\n"
            "    q_norm = math.sqrt(sum(v * v for v in q_vec.values()))\n"
            "    out: List[Tuple[int, float]] = []\n"
            "    for idx, d in enumerate(docs):\n"
            "        if q_norm == 0.0 or not d:\n"
            "            out.append((idx, 0.0))\n"
            "            continue\n"
            "        d_cnt = Counter(d)\n"
            "        d_norm = math.sqrt(sum((c * idf(t)) ** 2 for t, c in d_cnt.items()))\n"
            "        if d_norm == 0.0:\n"
            "            out.append((idx, 0.0))\n"
            "            continue\n"
            "        dot = sum((d_cnt[t] * idf(t)) * qv for t, qv in q_vec.items() if t in d_cnt)\n"
            "        out.append((idx, round(dot / (q_norm * d_norm), 6)))\n"
            "    out.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "ml_jacobi_2x2_eigen_symmetric",
        "ml_numerical",
        "hard",
        "Jacobi Cyclic Eigenvalue Solver for Symmetric `n x n` Matrices",
        "Compute all real eigenvalues (sorted descending) of an `n x n` symmetric matrix `A` via Jacobi rotations eliminating the largest off-diagonal `|A[p][q]|` until off-diagonal max `< 1e-10`.",
        "jacobi_eigenvalues",
        "O(sweeps * N^3) time and O(N^2) space",
        ["ml", "eigenvalues", "jacobi", "linear-algebra"],
        [
            "evals = jacobi_eigenvalues([[2.0, 1.0], [1.0, 2.0]]); assert abs(evals[0] - 3.0) < 1e-7 and abs(evals[1] - 1.0) < 1e-7",
            "evals = jacobi_eigenvalues([[5.0, 0.0, 0.0], [0.0, 2.0, 0.0], [0.0, 0.0, 9.0]]); assert evals == [9.0, 5.0, 2.0]",
            "assert jacobi_eigenvalues([]) == []",
            "evals = jacobi_eigenvalues([[4.0, 2.0, 2.0], [2.0, 4.0, 2.0], [2.0, 2.0, 4.0]]); assert abs(evals[0] - 8.0) < 1e-6 and abs(evals[1] - 2.0) < 1e-6",
        ],
        (
            "1. Copy symmetric matrix `A` so caller input is preserved; handle `n <= 1` immediately.\n"
            "2. Similarity invariance: at each step select largest off-diagonal `(p, q)` (`p < q`); compute Jacobi angle `tau = (A[q][q] - A[p][p]) / (2 * A[p][q])`, `t = sign(tau) / (|tau| + sqrt(1 + tau^2))`, `c = 1 / sqrt(1 + t^2)`, `s = t * c` to annihilate `A[p][q]` while strictly preserving trace and eigenvalues!\n"
            "3. Stop when `max |A[p][q]| < 1e-10` and sort diagonal descending.\n"
            "4. Complexity: O(iters * N^2) time and O(N^2) space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def jacobi_eigenvalues(a: List[List[float]], max_iters: int = 200) -> List[float]:\n"
            '    """Compute all eigenvalues of a symmetric matrix via classical Jacobi rotations."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    if n == 1:\n"
            "        return [float(a[0][0])]\n"
            "    m = [list(map(float, row)) for row in a]\n"
            "    for _ in range(max_iters * n):\n"
            "        p, q, mx = 0, 1, 0.0\n"
            "        for i in range(n):\n"
            "            for j in range(i + 1, n):\n"
            "                if abs(m[i][j]) > mx:\n"
            "                    mx = abs(m[i][j])\n"
            "                    p, q = i, j\n"
            "        if mx < 1e-10:\n"
            "            break\n"
            "        app, aqq, apq = m[p][p], m[q][q], m[p][q]\n"
            "        tau = (aqq - app) / (2.0 * apq)\n"
            "        t = (1.0 if tau >= 0 else -1.0) / (abs(tau) + math.sqrt(1.0 + tau * tau))\n"
            "        c = 1.0 / math.sqrt(1.0 + t * t)\n"
            "        s = t * c\n"
            "        m[p][p] = app - t * apq\n"
            "        m[q][q] = aqq + t * apq\n"
            "        m[p][q] = m[q][p] = 0.0\n"
            "        for k in range(n):\n"
            "            if k != p and k != q:\n"
            "                mkp, mkq = m[k][p], m[k][q]\n"
            "                m[k][p] = m[p][k] = c * mkp - s * mkq\n"
            "                m[k][q] = m[q][k] = s * mkp + c * mkq\n"
            "    return sorted((round(m[i][i], 8) for i in range(n)), reverse=True)\n"
        ),
    ),
    _mk_dm(
        "ml_gelu_silu_activations",
        "ml_numerical",
        "easy",
        "Exact `GELU` (via `erf`) & Clamped `Swish`/`SiLU` Elementwise Activations",
        "Compute exact Gaussian Error Linear Unit `0.5 * x * (1 + erf(x / sqrt(2)))` alongside `silu(x) = x * sigmoid(x)` over `vals: list[float]`, returning `(gelu_vals, silu_vals)` without overflow on large negative floats.",
        "compute_gelu_and_silu",
        "O(N) time and O(N) space",
        ["ml", "activations", "gelu", "silu"],
        [
            "g, s = compute_gelu_and_silu([0.0]); assert g == [0.0] and s == [0.0]",
            "g, s = compute_gelu_and_silu([10.0, -10.0]); assert abs(g[0] - 10.0) < 1e-6 and abs(g[1]) < 1e-6 and abs(s[0] - 10.0) < 1e-3",
            "g, s = compute_gelu_and_silu([-1000.0]); assert abs(g[0]) < 1e-12 and abs(s[0]) < 1e-12",
            "assert compute_gelu_and_silu([]) == ([], [])",
        ],
        (
            "1. Compute exact `GELU(x) = 0.5 * x * (1 + math.erf(x / sqrt(2)))` using Python's built-in `erf` (no tanh polynomial approximation error!).\n"
            "2. Numerical-overflow invariant: inside `sigmoid(x)`, branch `x >= 0` (`1 / (1 + exp(-x))`) vs `x < 0` (`exp(x) / (1 + exp(x))`) or clamp exponent `max(-60, x)` so `-1000.0` never triggers `OverflowError`!\n"
            "3. Handle empty inputs cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def compute_gelu_and_silu(vals: List[float]) -> Tuple[List[float], List[float]]:\n"
            '    """Compute exact erf-GELU and overflow-safe SiLU activations elementwise."""\n'
            "    inv_sqrt2 = 1.0 / math.sqrt(2.0)\n"
            "    gelus: List[float] = []\n"
            "    silus: List[float] = []\n"
            "    for x in vals:\n"
            "        gelus.append(0.5 * x * (1.0 + math.erf(x * inv_sqrt2)))\n"
            "        if x >= 0:\n"
            "            sig = 1.0 / (1.0 + math.exp(-x))\n"
            "        else:\n"
            "            ex = math.exp(max(-60.0, x))\n"
            "            sig = ex / (1.0 + ex)\n"
            "        silus.append(x * sig)\n"
            "    return gelus, silus\n"
        ),
    ),
    _mk_dm(
        "ml_logistic_regression_gd",
        "ml_numerical",
        "medium",
        "Binary Logistic Regression Gradient Descent Trainer (`BCE + L2`)",
        "Train linear classifier `(w, b)` over `X: [N, D]` and `y: [N]` (`0` or `1`) for `epochs` using full-batch gradient descent with learning rate `lr` and L2 weight decay `l2` (applied ONLY to `w`, not bias `b`!), returning `(w, b, final_bce_loss)`.",
        "train_logistic_regression",
        "O(epochs * N * D) time and O(D) space",
        ["ml", "logistic-regression", "gradient-descent"],
        [
            "w, b, loss = train_logistic_regression([[-2.0], [-1.0], [1.0], [2.0]], [0, 0, 1, 1], lr=0.5, epochs=100); assert w[0] > 1.0 and loss < 0.2",
            "w, b, loss = train_logistic_regression([], []); assert w == [] and b == 0.0 and loss == 0.0",
            "w, b, loss = train_logistic_regression([[0.0], [0.0]], [1, 1], lr=0.5, epochs=50); assert b > 0.5",
            "w, b, _ = train_logistic_regression([[1.0, 0.0], [0.0, 1.0]], [1, 0], lr=0.5, epochs=80); assert w[0] > 0 and w[1] < 0",
        ],
        (
            "1. Compute stabilized sigmoid predictions `p_i = sigmoid(w . x_i + b)` and residuals `err_i = p_i - y_i`.\n"
            "2. Gradient invariant: average gradients over `N`, adding `l2 * w[j]` ONLY to feature weights (leaving intercept `b` unregularized!).\n"
            "3. Clamp probabilities `min(1 - 1e-12, max(1e-12, p))` before computing final average binary cross-entropy loss.\n"
            "4. Complexity: O(epochs * N * D) time and O(D) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def train_logistic_regression(\n"
            "    x: List[List[float]], y: List[int], lr: float = 0.1, epochs: int = 100, l2: float = 0.0\n"
            ") -> Tuple[List[float], float, float]:\n"
            '    """Train L2-regularized binary logistic regression via full-batch gradient descent."""\n'
            "    if not x or not x[0]:\n"
            "        return [], 0.0, 0.0\n"
            "    n, d = len(x), len(x[0])\n"
            "    w = [0.0] * d\n"
            "    b = 0.0\n"
            "    def sig(z: float) -> float:\n"
            "        return 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, z))))\n"
            "    for _ in range(epochs):\n"
            "        gw = [0.0] * d\n"
            "        gb = 0.0\n"
            "        for xi, yi in zip(x, y):\n"
            "            p = sig(sum(w[j] * xi[j] for j in range(d)) + b)\n"
            "            err = p - yi\n"
            "            gb += err\n"
            "            for j in range(d):\n"
            "                gw[j] += err * xi[j]\n"
            "        for j in range(d):\n"
            "            w[j] -= lr * ((gw[j] / n) + l2 * w[j])\n"
            "        b -= lr * (gb / n)\n"
            "    loss = 0.0\n"
            "    for xi, yi in zip(x, y):\n"
            "        p = min(1.0 - 1e-12, max(1e-12, sig(sum(w[j] * xi[j] for j in range(d)) + b)))\n"
            "        loss -= yi * math.log(p) + (1 - yi) * math.log(1.0 - p)\n"
            "    return w, b, round(loss / n, 8)\n"
        ),
    ),
    _mk_dm(
        "ml_macro_f1_confusion",
        "ml_numerical",
        "easy",
        "Multi-Class Confusion Metrics: Macro-F1 & Micro-Precision",
        "Given `y_true: list[int]` and `y_pred: list[int]`, compute per-class TP/FP/FN across `sorted(set(y_true) | set(y_pred))` and return `{'macro_f1': float, 'accuracy': float}` (`0.0` F1 for any class where `2*TP + FP + FN == 0`).",
        "evaluate_classification",
        "O(N + C) time and O(C) space",
        ["ml", "f1-score", "classification-eval"],
        [
            "assert evaluate_classification([0, 1, 2, 0], [0, 1, 2, 0]) == {'macro_f1': 1.0, 'accuracy': 1.0}",
            "res = evaluate_classification([0, 0, 1, 1], [0, 1, 1, 1]); assert abs(res['accuracy'] - 0.75) < 1e-9 and abs(res['macro_f1'] - (2/3 + 4/5)/2) < 1e-5",
            "assert evaluate_classification([], []) == {'macro_f1': 0.0, 'accuracy': 0.0}",
            "assert evaluate_classification([0, 1], [1, 0]) == {'macro_f1': 0.0, 'accuracy': 0.0}",
        ],
        (
            "1. Accumulate `tp[c]`, `fp[c]`, `fn[c]` in a single linear pass over `(y_true, y_pred)` pairs.\n"
            "2. Division-by-zero invariant: compute class F1 directly as `(2 * tp) / (2 * tp + fp + fn)` returning `0.0` when denominator is 0, then average evenly across all observed classes!\n"
            "3. Handle empty inputs cleanly.\n"
            "4. Complexity: O(N + C) time and O(C) space."
        ),
        (
            "from collections import Counter\nfrom typing import Dict, List\n\n\n"
            "def evaluate_classification(y_true: List[int], y_pred: List[int]) -> Dict[str, float]:\n"
            '    """Compute exact Macro-F1 and Accuracy across multi-class predictions."""\n'
            "    if not y_true:\n"
            "        return {'macro_f1': 0.0, 'accuracy': 0.0}\n"
            "    tp: Counter[int] = Counter()\n"
            "    fp: Counter[int] = Counter()\n"
            "    fn: Counter[int] = Counter()\n"
            "    correct = 0\n"
            "    for yt, yp in zip(y_true, y_pred):\n"
            "        if yt == yp:\n"
            "            tp[yt] += 1\n"
            "            correct += 1\n"
            "        else:\n"
            "            fn[yt] += 1\n"
            "            fp[yp] += 1\n"
            "    classes = set(y_true) | set(y_pred)\n"
            "    f1s = [\n"
            "        (2.0 * tp[c]) / (2 * tp[c] + fp[c] + fn[c]) if (2 * tp[c] + fp[c] + fn[c]) > 0 else 0.0\n"
            "        for c in classes\n"
            "    ]\n"
            "    return {'macro_f1': round(sum(f1s) / len(f1s), 8), 'accuracy': round(correct / len(y_true), 8)}\n"
        ),
    ),
    _mk_dm(
        "ml_sliding_chunk_rag_splitter",
        "ml_numerical",
        "easy",
        "Overlapping Token-Window Document Chunker for RAG Indexing",
        "Split `tokens: list[str]` into overlapping chunks of length `chunk_size > 0` advancing by stride `chunk_size - overlap` (`0 <= overlap < chunk_size`), emitting full prefix chunks plus a single final tail chunk only if uncovered tokens remain after the last chunk.",
        "chunk_tokens_with_overlap",
        "O(T) time and O(T * chunk_size / stride) space",
        ["ml", "rag", "chunking"],
        [
            "assert chunk_tokens_with_overlap(['a','b','c','d','e'], 3, 1) == [['a','b','c'], ['c','d','e']]",
            "assert chunk_tokens_with_overlap(['a','b','c','d'], 3, 1) == [['a','b','c'], ['c','d']]",
            "assert chunk_tokens_with_overlap(['a','b'], 5, 2) == [['a','b']]",
            "assert chunk_tokens_with_overlap([], 4, 1) == []",
        ],
        (
            "1. Validate `chunk_size > 0` and compute positive `stride = max(1, chunk_size - overlap)`.\n"
            "2. Termination invariant: advance `start += stride`; whenever `start + chunk_size >= len(tokens)`, emit final slice `tokens[start:start + chunk_size]` and break immediately so a trailing sub-chunk is never duplicated!\n"
            "3. Handle `len(tokens) <= chunk_size` and empty inputs cleanly.\n"
            "4. Complexity: O(total emitted tokens) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def chunk_tokens_with_overlap(\n"
            "    tokens: List[str], chunk_size: int, overlap: int = 0\n"
            ") -> List[List[str]]:\n"
            '    """Partition token stream into fixed-size overlapping RAG chunks without trailing redundancy."""\n'
            "    if not tokens or chunk_size <= 0:\n"
            "        return []\n"
            "    stride = max(1, chunk_size - max(0, overlap))\n"
            "    out: List[List[str]] = []\n"
            "    i = 0\n"
            "    while i < len(tokens):\n"
            "        out.append(tokens[i:i + chunk_size])\n"
            "        if i + chunk_size >= len(tokens):\n"
            "            break\n"
            "        i += stride\n"
            "    return out\n"
        ),
    ),
    _mk_dm(
        "ml_hnsw_greedy_beam_layer",
        "ml_numerical",
        "hard",
        "HNSW Single-Layer Greedy `efSearch` Beam Graph Traversal",
        "Given `vectors: dict[int, list[float]]`, undirected neighbor graph `adj: dict[int, list[int]]`, `entry_id: int`, `query: list[float]`, and `ef: int`, perform HNSW beam search using L2 distance (`min-heap` candidates + `max-heap` bounded top-`ef` results) returning `(visited_id_list_sorted_by_dist[:ef])`.",
        "hnsw_search_layer",
        "O(visited * deg * D) time and O(V + ef) space",
        ["ml", "hnsw", "vector-search", "ann"],
        [
            "vecs = {0:[0.0,0.0], 1:[1.0,0.0], 2:[3.0,0.0], 3:[5.0,0.0]}; adj = {0:[1], 1:[0,2], 2:[1,3], 3:[2]}; assert hnsw_search_layer(vecs, adj, 0, [4.8, 0.0], ef=2) == [3, 2]",
            "vecs = {0:[0.0], 1:[10.0], 2:[1.0]}; adj = {0:[1], 1:[0,2], 2:[1]}; assert hnsw_search_layer(vecs, adj, 0, [1.1], ef=2) == [2, 0]",
            "assert hnsw_search_layer({}, {}, 0, [1.0], ef=2) == []",
            "vecs = {0:[1.0, 1.0]}; assert hnsw_search_layer(vecs, {0:[]}, 0, [0.0, 0.0], ef=3) == [0]",
        ],
        (
            "1. Maintain `candidates` min-heap `(dist, id)`, `results` max-heap `(-dist, id)` capped at `ef`, and `visited: set[int]`.\n"
            "2. HNSW stopping invariant: pop closest unexplored candidate `(c_d, u)`; if `len(results) >= ef` and `c_d > -results[0][0]`, no remaining frontier path can improve top-`ef` so terminate!\n"
            "3. Otherwise expand neighbors `nb`, pushing any closer than worst top-`ef` (or whenever `len(results) < ef`).\n"
            "4. Complexity: O(expanded * deg * D) time and O(visited + ef) space."
        ),
        (
            "import heapq\nfrom typing import Dict, List, Set, Tuple\n\n\n"
            "def hnsw_search_layer(\n"
            "    vectors: Dict[int, List[float]],\n"
            "    adj: Dict[int, List[int]],\n"
            "    entry_id: int,\n"
            "    query: List[float],\n"
            "    ef: int = 4,\n"
            ") -> List[int]:\n"
            '    """Run HNSW single-layer beam search returning top-ef nearest node IDs by L2 distance."""\n'
            "    if entry_id not in vectors or ef <= 0:\n"
            "        return []\n"
            "    def dist2(nid: int) -> float:\n"
            "        v = vectors[nid]\n"
            "        return sum((a - b) ** 2 for a, b in zip(v, query))\n"
            "    d0 = dist2(entry_id)\n"
            "    visited: Set[int] = {entry_id}\n"
            "    cands: List[Tuple[float, int]] = [(d0, entry_id)]\n"
            "    res_max: List[Tuple[float, int]] = [(-d0, entry_id)]\n"
            "    while cands:\n"
            "        cd, u = heapq.heappop(cands)\n"
            "        worst_d = -res_max[0][0]\n"
            "        if len(res_max) >= ef and cd > worst_d:\n"
            "            break\n"
            "        for nb in adj.get(u, []):\n"
            "            if nb in visited or nb not in vectors:\n"
            "                continue\n"
            "            visited.add(nb)\n"
            "            nd = dist2(nb)\n"
            "            if len(res_max) < ef or nd < -res_max[0][0]:\n"
            "                heapq.heappush(cands, (nd, nb))\n"
            "                heapq.heappush(res_max, (-nd, nb))\n"
            "                if len(res_max) > ef:\n"
            "                    heapq.heappop(res_max)\n"
            "    ordered = sorted((-nd, nid) for nd, nid in res_max)\n"
            "    return [nid for _, nid in ordered]\n"
        ),
    ),
    _mk_dm(
        "ml_lu_decomposition_partial_pivot",
        "ml_numerical",
        "hard",
        "PLU Decomposition (`P @ A = L @ U`) with Row Permutation Vector",
        "Factorize invertible `n x n` matrix `A` into permutation vector `perm` (`P[i] = row perm[i]`), unit lower-triangular `L`, and upper-triangular `U` such that `A[perm[i]] == (L @ U)[i]`, raising `ValueError` if singular.",
        "lu_decompose",
        "O(N^3) time and O(N^2) space",
        ["ml", "lu-decomposition", "linear-algebra"],
        [
            "P, L, U = lu_decompose([[0.0, 2.0], [1.0, 3.0]]); assert P == [1, 0] and abs(U[1][1] - 2.0) < 1e-9",
            "A = [[2.0, 3.0, 1.0], [4.0, 7.0, 5.0], [6.0, 18.0, 22.0]]; P, L, U = lu_decompose(A); err = max(abs(sum(L[i][k]*U[k][j] for k in range(3)) - A[P[i]][j]) for i in range(3) for j in range(3)); assert err < 1e-9",
            "assert lu_decompose([]) == ([], [], [])",
            "ok = False\ntry:\n    lu_decompose([[1.0, 1.0], [2.0, 2.0]])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Copy `U = copy(A)`, initialize `L = I_n` and `perm = [0..n-1]`.\n"
            "2. Pivoting invariant: at column `k`, find `piv = argmax_{r >= k} |U[r][k]|`, aborting if `~0` (singular); swap rows `k` and `piv` in `U`, `perm`, AND columns `0..k-1` of `L`!\n"
            "3. Record multipliers `L[r][k] = U[r][k] / U[k][k]` while zeroing subdiagonal entries of `U`.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def lu_decompose(a: List[List[float]]) -> Tuple[List[int], List[List[float]], List[List[float]]]:\n"
            '    """Compute partial-pivoted PA = LU factorization returning (perm, L, U)."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return [], [], []\n"
            "    U = [list(map(float, row)) for row in a]\n"
            "    L = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]\n"
            "    perm = list(range(n))\n"
            "    for k in range(n):\n"
            "        piv = max(range(k, n), key=lambda r: abs(U[r][k]))\n"
            "        if abs(U[piv][k]) < 1e-12:\n"
            "            raise ValueError('singular matrix')\n"
            "        if piv != k:\n"
            "            U[k], U[piv] = U[piv], U[k]\n"
            "            perm[k], perm[piv] = perm[piv], perm[k]\n"
            "            for c in range(k):\n"
            "                L[k][c], L[piv][c] = L[piv][c], L[k][c]\n"
            "        for r in range(k + 1, n):\n"
            "            factor = U[r][k] / U[k][k]\n"
            "            L[r][k] = factor\n"
            "            U[r][k] = 0.0\n"
            "            for c in range(k + 1, n):\n"
            "                U[r][c] -= factor * U[k][c]\n"
            "    return perm, L, U\n"
        ),
    ),
    _mk_dm(
        "ml_sgd_momentum_nesterov",
        "ml_numerical",
        "easy",
        "SGD Optimizer Step with Heavy-Ball Momentum & Nesterov Option",
        "Perform `sgd_step(params, grads, velocity, lr, momentum=0.9, nesterov=False)` updating `v_new = momentum * v + g` and returning `(new_params, new_velocity)` (`p - lr * (g + momentum * v_new)` when `nesterov=True`, else `p - lr * v_new`).",
        "sgd_momentum_step",
        "O(P) time and O(P) space",
        ["ml", "sgd", "momentum", "nesterov"],
        [
            "p, v = sgd_momentum_step([1.0], [2.0], [0.0], lr=0.1, momentum=0.9, nesterov=False); assert v == [2.0] and abs(p[0] - 0.8) < 1e-9",
            "p, v = sgd_momentum_step([1.0], [2.0], [0.0], lr=0.1, momentum=0.9, nesterov=True); assert v == [2.0] and abs(p[0] - (1.0 - 0.1*(2.0 + 1.8))) < 1e-9",
            "assert sgd_momentum_step([], [], [], 0.1) == ([], [])",
            "p, v = sgd_momentum_step([0.0], [0.0], [5.0], lr=0.1, momentum=0.5, nesterov=False); assert v == [2.5] and abs(p[0] + 0.25) < 1e-9",
        ],
        (
            "1. Compute updated velocity `v_new = momentum * v + g` (PyTorch SGD convention without `(1 - momentum)` dampening).\n"
            "2. Nesterov lookahead invariant: when `nesterov=True`, effective update uses `g + momentum * v_new`; otherwise `v_new` directly!\n"
            "3. Handle empty parameter vectors cleanly.\n"
            "4. Complexity: O(P) time and O(P) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def sgd_momentum_step(\n"
            "    params: List[float],\n"
            "    grads: List[float],\n"
            "    velocity: List[float],\n"
            "    lr: float,\n"
            "    momentum: float = 0.9,\n"
            "    nesterov: bool = False,\n"
            ") -> Tuple[List[float], List[float]]:\n"
            '    """Perform SGD step with heavy-ball or Nesterov momentum."""\n'
            "    if not params:\n"
            "        return [], []\n"
            "    nv = [momentum * v + g for v, g in zip(velocity, grads)]\n"
            "    if nesterov:\n"
            "        np = [p - lr * (g + momentum * v_n) for p, g, v_n in zip(params, grads, nv)]\n"
            "    else:\n"
            "        np = [p - lr * v_n for p, v_n in zip(params, nv)]\n"
            "    return np, nv\n"
        ),
    ),
    _mk_dm(
        "ml_minhash_jaccard_estimate",
        "ml_numerical",
        "medium",
        "MinHash Signature Generator & LSH Jaccard Similarity Estimator",
        "Compute `num_hashes`-element MinHash signature over `tokens: set[str]` (`min_{t in tokens} hash_i(t)`) using `sha256(f'{i}:{t}')` and estimate Jaccard similarity between two signatures `sum(a == b) / len(a)`.",
        "minhash_jaccard",
        "O(K * (|A| + |B|)) time and O(K) space",
        ["ml", "minhash", "lsh", "deduplication"],
        [
            "s1 = {f'w{i}' for i in range(50)}; s2 = {f'w{i}' for i in range(25, 75)}; est = minhash_jaccard(s1, s2, 64); assert 0.2 <= est <= 0.5",
            "assert minhash_jaccard({'a', 'b'}, {'a', 'b'}, 32) == 1.0",
            "assert minhash_jaccard(set(), {'a'}, 32) == 0.0",
            "assert minhash_jaccard({'a'}, {'b'}, 32) < 0.2",
        ],
        (
            "1. Guard empty sets (`both empty -> 1.0`, `one empty -> 0.0`).\n"
            "2. MinHash invariance: for each independent salted SHA-256 permutation `i = 0..K-1`, `P(min h_i(A) == min h_i(B)) == |A & B| / |A | B|`!\n"
            "3. Average indicator matches across all `K` hash functions to estimate Jaccard similarity.\n"
            "4. Complexity: O(K * (|A| + |B|)) time and O(K) signature space."
        ),
        (
            "import hashlib\nfrom typing import Set\n\n\n"
            "def minhash_jaccard(a: Set[str], b: Set[str], num_hashes: int = 64) -> float:\n"
            '    """Estimate Jaccard similarity of two token sets via MinHash signatures."""\n'
            "    if not a and not b:\n"
            "        return 1.0\n"
            "    if not a or not b:\n"
            "        return 0.0\n"
            "    k = max(1, num_hashes)\n"
            "    def sig(s: Set[str]) -> list[int]:\n"
            "        out = []\n"
            "        for i in range(k):\n"
            "            best = min(\n"
            "                int.from_bytes(hashlib.sha256(f'{i}:{tok}'.encode('utf-8')).digest()[:8], 'big')\n"
            "                for tok in s\n"
            "            )\n"
            "            out.append(best)\n"
            "        return out\n"
            "    sa, sb = sig(a), sig(b)\n"
            "    return round(sum(1 for x, y in zip(sa, sb) if x == y) / k, 6)\n"
        ),
    ),
    _mk_dm(
        "ml_perplexity_and_bpb",
        "ml_numerical",
        "easy",
        "Language Model Perplexity (PPL) & Bits-Per-Byte (BPB) Evaluator",
        "Given per-token natural-log probabilities `token_logprobs: list[float]` (`<= 0`) and `total_utf8_bytes: int > 0`, compute `nll = -mean(token_logprobs)`, `ppl = exp(nll)`, and `bpb = (-sum(token_logprobs) / ln(2)) / total_utf8_bytes`, safely clamping overflow.",
        "compute_lm_metrics",
        "O(T) time and O(1) space",
        ["ml", "perplexity", "bpb", "llm-eval"],
        [
            "import math; res = compute_lm_metrics([-math.log(2.0)] * 4, 4); assert abs(res['ppl'] - 2.0) < 1e-6 and abs(res['bpb'] - 1.0) < 1e-6",
            "res = compute_lm_metrics([0.0, 0.0], 2); assert res['ppl'] == 1.0 and res['bpb'] == 0.0",
            "assert compute_lm_metrics([], 10) == {'nll': 0.0, 'ppl': 1.0, 'bpb': 0.0}",
            "res = compute_lm_metrics([-1.0, -3.0], 4); assert abs(res['nll'] - 2.0) < 1e-9",
        ],
        (
            "1. Compute mean negative log-likelihood `nll = -sum(token_logprobs) / T` and clamp exponent at `<= 60` before `math.exp(nll)` to prevent float overflow.\n"
            "2. Tokenizer-invariant comparison: divide total NLL in base-2 bits `(-sum(logprobs) / ln(2))` by `total_utf8_bytes` to yield exact Bits-Per-Byte!\n"
            "3. Handle empty sequences cleanly (`ppl = 1.0`, `bpb = 0.0`).\n"
            "4. Complexity: O(T) time and O(1) space."
        ),
        (
            "import math\nfrom typing import Dict, List\n\n\n"
            "def compute_lm_metrics(token_logprobs: List[float], total_utf8_bytes: int) -> Dict[str, float]:\n"
            '    """Compute NLL, Perplexity (PPL), and tokenizer-agnostic Bits-Per-Byte (BPB)."""\n'
            "    if not token_logprobs:\n"
            "        return {'nll': 0.0, 'ppl': 1.0, 'bpb': 0.0}\n"
            "    total_nll = -sum(token_logprobs)\n"
            "    nll = total_nll / len(token_logprobs)\n"
            "    ppl = math.exp(min(60.0, nll))\n"
            "    bpb = (total_nll / math.log(2.0)) / max(1, total_utf8_bytes)\n"
            "    return {'nll': round(nll, 8), 'ppl': round(ppl, 8), 'bpb': round(bpb, 8)}\n"
        ),
    ),
]
