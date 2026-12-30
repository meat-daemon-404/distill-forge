"""Wave-2 Python CoT Expansion Batch 3: Distributed, ML/Numerical, Storage & SQLite3."""

from __future__ import annotations

from typing import Any


def _mk_b3(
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


WAVE2_BATCH3_SEEDS: list[dict[str, Any]] = [
    # ==================== DISTRIBUTED SYSTEMS ====================
    _mk_b3(
        "dist_aimd_congestion_window",
        "distributed_systems",
        "medium",
        "TCP-Style AIMD Congestion Window & Slow-Start Controller",
        "Implement `AIMDController(cwnd=1.0, ssthresh=16.0, min_cwnd=1.0)` processing feedback events `'ACK'` (slow-start `+1.0` while `cwnd < ssthresh`, else congestion avoidance `+1.0 / cwnd`), `'LOSS'` (`ssthresh = max(2.0, cwnd / 2.0)`, `cwnd = ssthresh`), and `'TIMEOUT'` (`ssthresh = max(2.0, cwnd / 2.0)`, `cwnd = min_cwnd`), returning rounded `cwnd` series.",
        "simulate_aimd",
        "O(E) time and O(E) space",
        ["distributed", "congestion-control", "aimd"],
        [
            "assert simulate_aimd(['ACK','ACK','LOSS','ACK'], 1.0, 4.0) == [2.0, 3.0, 2.0, 2.5]",
            "assert simulate_aimd(['ACK']*4 + ['TIMEOUT'], 1.0, 4.0)[-1] == 1.0",
            "assert simulate_aimd([], 1.0, 8.0) == []",
            "assert simulate_aimd(['LOSS'], 1.0, 8.0) == [2.0]",
            "assert simulate_aimd(['ACK','ACK','ACK','ACK'], 1.0, 8.0) == [2.0, 3.0, 4.0, 5.0]",
        ],
        (
            "1. Track `(cwnd, ssthresh)` initialized at `(init_cwnd, init_ssthresh)`.\n"
            "2. AIMD stability invariant: double exponentially during slow-start (`cwnd < ssthresh -> +1`), grow linearly `+1 / cwnd` above threshold, halve `ssthresh` cleanly on multiplicative backoff (`LOSS` halves `cwnd`, `TIMEOUT` resets to `min_cwnd`)!\n"
            "3. Guard floor `min_cwnd = 1.0` and `ssthresh >= 2.0` against collapse.\n"
            "4. Complexity: O(E) time and O(E) space."
        ),
        (
            "from typing import List\n\n\n"
            "def simulate_aimd(\n"
            "    events: List[str], cwnd: float = 1.0, ssthresh: float = 16.0\n"
            ") -> List[float]:\n"
            '    """Simulate TCP Reno slow-start and AIMD congestion window progression."""\n'
            "    out: List[float] = []\n"
            "    for ev in events:\n"
            "        if ev == 'ACK':\n"
            "            cwnd += 1.0 if cwnd < ssthresh else (1.0 / cwnd)\n"
            "        elif ev == 'LOSS':\n"
            "            ssthresh = max(2.0, cwnd / 2.0)\n"
            "            cwnd = ssthresh\n"
            "        elif ev == 'TIMEOUT':\n"
            "            ssthresh = max(2.0, cwnd / 2.0)\n"
            "            cwnd = 1.0\n"
            "        out.append(round(cwnd, 6))\n"
            "    return out\n"
        ),
    ),
    _mk_b3(
        "dist_w3c_traceparent_propagator",
        "distributed_systems",
        "easy",
        "OpenTelemetry W3C `traceparent` Header Validator & Child Span Builder",
        "Parse W3C `traceparent` header `'00-<32-hex-trace_id>-<16-hex-parent_id>-<2-hex-flags>'` rejecting version `'ff'`, all-zero `trace_id`, all-zero `parent_id`, or malformed lengths, and derive deterministic child header replacing `parent_id` with `sha256(f'{trace_id}:{parent_id}:{span_seq}')[:16]`.",
        "derive_child_traceparent",
        "O(1) time and O(1) space",
        ["distributed", "tracing", "opentelemetry", "w3c"],
        [
            "tp = '00-' + 'a'*32 + '-' + 'b'*16 + '-01'; ch = derive_child_traceparent(tp, 1); assert ch is not None and ch.startswith('00-' + 'a'*32 + '-') and ch.endswith('-01') and ch != tp",
            "assert derive_child_traceparent('00-' + '0'*32 + '-' + 'b'*16 + '-01', 1) is None",
            "assert derive_child_traceparent('ff-' + 'a'*32 + '-' + 'b'*16 + '-01', 1) is None",
            "assert derive_child_traceparent('bad-header', 1) is None",
            "assert derive_child_traceparent('00-' + 'a'*32 + '-' + '0'*16 + '-00', 1) is None",
        ],
        (
            "1. Split header on `'-'` verifying 4 fields of exact widths `(2, 32, 16, 2)` and valid lowercase hex characters.\n"
            "2. W3C Trace Context invariant: reject invalid version `'ff'`, all-zero `trace_id`, and all-zero `parent_id` up front!\n"
            "3. Preserve `trace_id` and `flags` verbatim while minting a non-zero 16-hex child `span_id`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import hashlib\nimport re\nfrom typing import Optional\n\n\n"
            "def derive_child_traceparent(header: str, span_seq: int) -> Optional[str]:\n"
            '    """Validate W3C traceparent header and mint deterministic child span traceparent."""\n'
            "    m = re.fullmatch(r'([0-9a-f]{2})-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})', header.strip().lower())\n"
            "    if not m:\n"
            "        return None\n"
            "    ver, tid, pid, flags = m.groups()\n"
            "    if ver == 'ff' or tid == '0' * 32 or pid == '0' * 16:\n"
            "        return None\n"
            "    child_id = hashlib.sha256(f'{tid}:{pid}:{span_seq}'.encode('ascii')).hexdigest()[:16]\n"
            "    if child_id == '0' * 16:\n"
            "        child_id = '0000000000000001'\n"
            "    return f'{ver}-{tid}-{child_id}-{flags}'\n"
        ),
    ),
    _mk_b3(
        "dist_snowflake_id_codec",
        "distributed_systems",
        "easy",
        "64-Bit Twitter Snowflake Distributed ID Pack/Unpack & Monotonic Generator",
        "Implement `SnowflakeGen(epoch_ms: int, worker_id: int)` (`0 <= worker_id < 1024`) packing `(ts - epoch) << 22 | worker_id << 12 | seq` (`seq` 12-bit `0..4095`), advancing `seq` on same-ms bursts and waiting/bumping or failing cleanly on clock regression (`now_ms < last_ms`). Also provide `decode(sid)` returning `(ts_ms, worker_id, seq)`.",
        "SnowflakeGen",
        "O(1) time and O(1) space",
        ["distributed", "snowflake", "id-generator"],
        [
            "sf = SnowflakeGen(1700000000000, 7); id1 = sf.next_id(1700000001000); id2 = sf.next_id(1700000001000); assert id2 == id1 + 1 and sf.decode(id2) == (1700000001000, 7, 1)",
            "sf = SnowflakeGen(1000, 42); id1 = sf.next_id(2000); id2 = sf.next_id(2005); assert sf.decode(id2) == (2005, 42, 0) and id2 > id1",
            "sf = SnowflakeGen(1000, 1); sf.next_id(2000); ok = False\ntry:\n    sf.next_id(1999)\nexcept ValueError:\n    ok = True\nassert ok",
            "sf = SnowflakeGen(0, 1023); sid = sf.next_id(500); assert sf.decode(sid) == (500, 1023, 0)",
            "sf = SnowflakeGen(100, 0); ids = [sf.next_id(200) for _ in range(5)]; assert ids == sorted(set(ids))",
        ],
        (
            "1. Bit layout invariant: 41-bit delta timestamp (`<< 22`), 10-bit `worker_id` (`<< 12`), and 12-bit `seq` (`0..4095`) fit cleanly inside non-negative signed 63 bits!\n"
            "2. Monotonicity guard: reject backward clock jump `now_ms < last_ms` with `ValueError` and overflow when `seq >= 4096` within a single millisecond.\n"
            "3. Bitwise `decode` unpacks exact `(epoch + (sid >> 22), (sid >> 12) & 0x3FF, sid & 0xFFF)`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class SnowflakeGen:\n"
            '    """64-bit monotonic Snowflake distributed ID pack/unpack generator."""\n\n'
            "    def __init__(self, epoch_ms: int, worker_id: int) -> None:\n"
            "        if not (0 <= worker_id < 1024):\n"
            "            raise ValueError('worker_id must be 0..1023')\n"
            "        self.epoch = epoch_ms\n"
            "        self.worker_id = worker_id\n"
            "        self.last_ms = -1\n"
            "        self.seq = 0\n\n"
            "    def next_id(self, now_ms: int) -> int:\n"
            "        if now_ms < self.last_ms:\n"
            "            raise ValueError('clock moved backwards')\n"
            "        if now_ms == self.last_ms:\n"
            "            self.seq += 1\n"
            "            if self.seq >= 4096:\n"
            "                raise RuntimeError('sequence overflow in ms')\n"
            "        else:\n"
            "            self.seq = 0\n"
            "            self.last_ms = now_ms\n"
            "        return ((now_ms - self.epoch) << 22) | (self.worker_id << 12) | self.seq\n\n"
            "    def decode(self, sid: int) -> Tuple[int, int, int]:\n"
            "        return self.epoch + (sid >> 22), (sid >> 12) & 0x3FF, sid & 0xFFF\n"
        ),
    ),
    _mk_b3(
        "dist_raft_prevote_disruption_shield",
        "distributed_systems",
        "medium",
        "Raft Pre-Vote Phase Guard Preventing Partitioned Node Term Inflation",
        "Implement `raft_pre_vote(term, election_elapsed, election_timeout, cand_last_term, cand_last_idx, my_last_term, my_last_idx) -> bool` granting Pre-Vote ONLY if candidate's term `>= term` AND candidate log is at least as up-to-date AND local node itself has NOT recently heard from a valid leader (`election_elapsed >= election_timeout`).",
        "raft_pre_vote",
        "O(1) time and O(1) space",
        ["distributed", "raft", "pre-vote", "availability"],
        [
            "assert raft_pre_vote(3, 500, 300, 3, 10, 3, 8) is True",
            "assert raft_pre_vote(3, 100, 300, 3, 10, 3, 8) is False",
            "assert raft_pre_vote(3, 500, 300, 2, 10, 3, 8) is False",
            "assert raft_pre_vote(4, 500, 300, 3, 10, 3, 8, 3) is False",
            "assert raft_pre_vote(3, 300, 300, 3, 8, 3, 8) is True",
        ],
        (
            "1. Pre-Vote disruption-shield invariant (Ongaro thesis §9.6): even if a partitioned node rejoins with stale isolation, followers with active leaders (`election_elapsed < election_timeout`) reject Pre-Vote WITHOUT incrementing terms!\n"
            "2. Additionally check `cand_next_term >= my_term` and tuple freshness `(cand_last_term, cand_last_idx) >= (my_last_term, my_last_idx)`.\n"
            "3. Handle exact boundary `election_elapsed == election_timeout` cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "def raft_pre_vote(\n"
            "    my_term: int,\n"
            "    election_elapsed: int,\n"
            "    election_timeout: int,\n"
            "    cand_last_term: int,\n"
            "    cand_last_idx: int,\n"
            "    my_last_term: int,\n"
            "    my_last_idx: int,\n"
            "    cand_term: int = -1,\n"
            ") -> bool:\n"
            '    """Evaluate Raft Pre-Vote RPC avoiding unnecessary term disruptions from partitioned peers."""\n'
            "    cterm = my_term if cand_term == -1 else cand_term\n"
            "    if cterm < my_term:\n"
            "        return False\n"
            "    if election_elapsed < election_timeout:\n"
            "        return False\n"
            "    return (cand_last_term, cand_last_idx) >= (my_last_term, my_last_idx)\n"
        ),
    ),
    _mk_b3(
        "dist_paxos_multipaxos_slot_compactor",
        "distributed_systems",
        "medium",
        "Multi-Paxos Contiguous Prefix Commit & Watermark Compaction",
        "Given chosen slot values `chosen: dict[int, str]` (1-indexed slots) and current `committed_watermark: int`, advance contiguous committed prefix `[committed_watermark + 1 ... new_wm]` (stopping before the first unchosen gap!), returning `(newly_committed_list, new_watermark)`.",
        "advance_multipaxos_watermark",
        "O(K) contiguous scan and O(K) space",
        ["distributed", "multi-paxos", "state-machine"],
        [
            "assert advance_multipaxos_watermark({1: 'a', 2: 'b', 4: 'd'}, 0) == (['a', 'b'], 2)",
            "assert advance_multipaxos_watermark({1: 'a', 2: 'b', 3: 'c', 4: 'd'}, 2) == (['c', 'd'], 4)",
            "assert advance_multipaxos_watermark({3: 'x'}, 0) == ([], 0)",
            "assert advance_multipaxos_watermark({}, 5) == ([], 5)",
            "assert advance_multipaxos_watermark({1: 'a'}, 1) == ([], 1)",
        ],
        (
            "1. Start probing slot `s = committed_watermark + 1` upward sequentially.\n"
            "2. Linearizability invariant: Multi-Paxos may choose out-of-order slots (`slot 4` before `slot 3`), so the replicated state machine MUST halt strictly at the first gap (`s not in chosen`) and advance `watermark` only across the contiguous prefix!\n"
            "3. Handle empty maps and already-committed watermarks cleanly.\n"
            "4. Complexity: O(newly committed slots) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def advance_multipaxos_watermark(\n"
            "    chosen: Dict[int, str], watermark: int\n"
            ") -> Tuple[List[str], int]:\n"
            '    """Apply only contiguous chosen Multi-Paxos slots beyond watermark in strict log order."""\n'
            "    applied: List[str] = []\n"
            "    cur = watermark + 1\n"
            "    while cur in chosen:\n"
            "        applied.append(chosen[cur])\n"
            "        cur += 1\n"
            "    return applied, cur - 1\n"
        ),
    ),
    _mk_b3(
        "dist_scatter_gather_sla_aggregator",
        "distributed_systems",
        "easy",
        "Scatter-Gather Partial-Result Aggregator Under Fanout Timeout & Quorum SLA",
        "Given shard RPC outcomes `[(shard_id, latency_ms, ok, items)]`, timeout budget `deadline_ms`, and `min_shards_ok`, collect results from shards with `ok and latency_ms <= deadline_ms`, returning `{'sla_met': bool, 'ok_shards': int, 'items': sorted_merged_items, 'effective_ms': int}`.",
        "aggregate_scatter_gather",
        "O(S + M log M) time and O(M) space",
        ["distributed", "scatter-gather", "sla"],
        [
            "res = aggregate_scatter_gather([('s1', 20, True, [3, 1]), ('s2', 120, True, [9]), ('s3', 40, False, [])], 50, 1); assert res == {'sla_met': True, 'ok_shards': 1, 'items': [1, 3], 'effective_ms': 50}",
            "res = aggregate_scatter_gather([('s1', 20, True, [1]), ('s2', 80, True, [2])], 50, 2); assert res['sla_met'] is False and res['items'] == [1]",
            "assert aggregate_scatter_gather([], 50, 1) == {'sla_met': False, 'ok_shards': 0, 'items': [], 'effective_ms': 0}",
            "res = aggregate_scatter_gather([('s1', 50, True, [5])], 50, 1); assert res['sla_met'] is True and res['effective_ms'] == 50",
            "res = aggregate_scatter_gather([('s1', 100, True, [1])], 50, 0); assert res['sla_met'] is True and res['effective_ms'] == 50",
        ],
        (
            "1. Filter shards finishing on or before `deadline_ms` with `ok == True`, merging their payloads.\n"
            "2. Straggler cutoff invariant: effective request latency is bounded by `min(deadline_ms, max_observed_latency)` (or max latency among in-deadline responders when all finish or deadline hits if any straggler timed out!).\n"
            "3. Check `ok_shards >= min_shards_ok` for `sla_met`.\n"
            "4. Complexity: O(S + M log M) time and O(M) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def aggregate_scatter_gather(\n"
            "    outcomes: List[Tuple[str, int, bool, List[int]]],\n"
            "    deadline_ms: int,\n"
            "    min_shards_ok: int,\n"
            ") -> Dict[str, Any]:\n"
            '    """Aggregate partial scatter-gather results within deadline_ms enforcing quorum SLA."""\n'
            "    if not outcomes:\n"
            "        return {'sla_met': min_shards_ok <= 0, 'ok_shards': 0, 'items': [], 'effective_ms': 0}\n"
            "    merged: List[int] = []\n"
            "    ok_cnt = 0\n"
            "    eff = 0\n"
            "    for _sid, lat, ok, items in outcomes:\n"
            "        eff = max(eff, min(lat, deadline_ms))\n"
            "        if ok and lat <= deadline_ms:\n"
            "            ok_cnt += 1\n"
            "            merged.extend(items)\n"
            "    merged.sort()\n"
            "    return {'sla_met': ok_cnt >= min_shards_ok, 'ok_shards': ok_cnt, 'items': merged, 'effective_ms': eff}\n"
        ),
    ),

    # ==================== ML & NUMERICAL COMPUTING ====================
    _mk_b3(
        "ml_multihead_attention_split_concat",
        "ml_numerical",
        "hard",
        "Multi-Head Self-Attention Head-Split, Per-Head Scaled Dot-Product & Concatenation",
        "Given projected `Q, K, V: [T, D]` (`D % num_heads == 0`) and `num_heads`, split last dimension into `num_heads` heads of size `d_h = D // num_heads`, run Scaled Dot-Product Attention independently per head (`causal=True` optional), and concatenate outputs back to `[T, D]`.",
        "multihead_attention_forward",
        "O(T^2 * D) time and O(H * T^2 + T * D) space",
        ["ml", "multi-head-attention", "transformer"],
        [
            "q = [[1.0, 0.0, 0.0, 1.0], [0.0, 1.0, 1.0, 0.0]]; out = multihead_attention_forward(q, q, q, 2, causal=True); assert len(out) == 2 and len(out[0]) == 4 and out[0] == q[0]",
            "q = [[1.0, 1.0]]; out = multihead_attention_forward(q, q, [[2.0, 5.0]], 2); assert out == [[2.0, 5.0]]",
            "assert multihead_attention_forward([], [], [], 2) == []",
            "q = [[1.0, 0.0], [0.0, 1.0]]; out1 = multihead_attention_forward(q, q, q, 1); assert len(out1[1]) == 2 and out1[1][1] > out1[1][0]",
            "ok = False\ntry:\n    multihead_attention_forward([[1.0, 2.0, 3.0]], [[1.0, 2.0, 3.0]], [[1.0, 2.0, 3.0]], 2)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `D % num_heads == 0` and compute head dimension `dh = D // num_heads`.\n"
            "2. Head-isolation invariant: each head `h` attends independently over slice `[h*dh : (h+1)*dh]` scaled by `1 / sqrt(dh)` (with optional `j > i -> -inf` causal mask) before concatenating columns back into `[T, D]`!\n"
            "3. Guard empty sequence inputs cleanly returning `[]`.\n"
            "4. Complexity: O(T^2 * D) time and O(H * T^2 + T * D) space."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def multihead_attention_forward(\n"
            "    q: List[List[float]],\n"
            "    k: List[List[float]],\n"
            "    v: List[List[float]],\n"
            "    num_heads: int,\n"
            "    causal: bool = False,\n"
            ") -> List[List[float]]:\n"
            '    """Compute Multi-Head Scaled Dot-Product Attention with head split and concatenation."""\n'
            "    if not q or not k:\n"
            "        return []\n"
            "    d_model = len(q[0])\n"
            "    if num_heads <= 0 or d_model % num_heads != 0:\n"
            "        raise ValueError('d_model must be divisible by num_heads')\n"
            "    dh = d_model // num_heads\n"
            "    scale = 1.0 / math.sqrt(dh)\n"
            "    tq, tk = len(q), len(k)\n"
            "    out = [[0.0] * d_model for _ in range(tq)]\n"
            "    for h in range(num_heads):\n"
            "        s0 = h * dh\n"
            "        for i in range(tq):\n"
            "            logits = [\n"
            "                float('-inf') if (causal and j > i)\n"
            "                else sum(q[i][s0 + d] * k[j][s0 + d] for d in range(dh)) * scale\n"
            "                for j in range(tk)\n"
            "            ]\n"
            "            m = max(logits)\n"
            "            exps = [0.0 if x == float('-inf') else math.exp(x - m) for x in logits]\n"
            "            denom = sum(exps)\n"
            "            for d in range(dh):\n"
            "                out[i][s0 + d] = sum((exps[j] / denom) * v[j][s0 + d] for j in range(tk))\n"
            "    return out\n"
        ),
    ),
    _mk_b3(
        "ml_ndcg_and_mrr_ranking",
        "ml_numerical",
        "medium",
        "Information Retrieval Ranking Evaluator: `NDCG@K` & `MRR`",
        "Given predicted doc ranking `ranked_ids: list[str]`, graded relevance `rel_map: dict[str, float]`, and cutoff `k`, compute `NDCG@K` (`sum((2^rel - 1)/log2(rank + 1))` divided by ideal DCG sorted descending) and `MRR` (`1 / first_relevant_rank` for `rel > 0`, else `0.0`).",
        "evaluate_ir_ranking",
        "O(N log N) time and O(N) space",
        ["ml", "ndcg", "mrr", "ir-eval"],
        [
            "res = evaluate_ir_ranking(['d1', 'd2', 'd3'], {'d1': 3.0, 'd2': 1.0}, 3); assert res['ndcg'] == 1.0 and res['mrr'] == 1.0",
            "res = evaluate_ir_ranking(['d3', 'd1'], {'d1': 2.0}, 2); assert abs(res['mrr'] - 0.5) < 1e-9 and 0.5 < res['ndcg'] < 0.7",
            "assert evaluate_ir_ranking([], {'d1': 1.0}, 5) == {'ndcg': 0.0, 'mrr': 0.0}",
            "assert evaluate_ir_ranking(['x', 'y'], {'z': 2.0}, 2) == {'ndcg': 0.0, 'mrr': 0.0}",
            "res = evaluate_ir_ranking(['a', 'b'], {'a': 1.0, 'b': 3.0}, 1); assert res['ndcg'] < 0.3",
        ],
        (
            "1. Compute DCG@k over top `min(k, len(ranked_ids))` positions using `gain(rel) = 2**rel - 1` discounted by `log2(rank + 1)` (1-based rank).\n"
            "2. Ideal-DCG invariant: compute IDCG@k over the top `k` largest positive relevances in `rel_map` (`0.0` IDCG -> `ndcg = 0.0`) so unretrieved relevant items are properly penalized!\n"
            "3. Compute MRR from the earliest 1-based position with `rel_map.get(doc, 0) > 0`.\n"
            "4. Complexity: O(R log R + k) time and O(R) space."
        ),
        (
            "import math\nfrom typing import Dict, List\n\n\n"
            "def evaluate_ir_ranking(\n"
            "    ranked_ids: List[str], rel_map: Dict[str, float], k: int\n"
            ") -> Dict[str, float]:\n"
            '    """Compute NDCG@k (2^rel - 1 gains) and Mean Reciprocal Rank (MRR)."""\n'
            "    if not ranked_ids or k <= 0:\n"
            "        return {'ndcg': 0.0, 'mrr': 0.0}\n"
            "    def dcg(rels: List[float]) -> float:\n"
            "        return sum(((2.0 ** r) - 1.0) / math.log2(i + 2) for i, r in enumerate(rels) if r > 0)\n"
            "    pred_rels = [float(rel_map.get(d, 0.0)) for d in ranked_ids[:k]]\n"
            "    ideal_rels = sorted((float(v) for v in rel_map.values() if v > 0), reverse=True)[:k]\n"
            "    idcg = dcg(ideal_rels)\n"
            "    ndcg = (dcg(pred_rels) / idcg) if idcg > 0.0 else 0.0\n"
            "    mrr = 0.0\n"
            "    for idx, d in enumerate(ranked_ids, start=1):\n"
            "        if rel_map.get(d, 0.0) > 0:\n"
            "            mrr = 1.0 / idx\n"
            "            break\n"
            "    return {'ndcg': round(ndcg, 8), 'mrr': round(mrr, 8)}\n"
        ),
    ),
    _mk_b3(
        "ml_kl_divergence_and_entropy",
        "ml_numerical",
        "easy",
        "Discrete Shannon Entropy `H(P)`, Cross-Entropy & KL Divergence `KL(P || Q)`",
        "Given discrete distributions `p: list[float]` and `q: list[float]` (`sum == 1`, `>= 0`), compute `H(P) = -sum(p_i * ln(p_i))` and `KL(P || Q) = sum(p_i * ln(p_i / q_i))` (handling `0 * ln(0) = 0` cleanly, returning `float('inf')` if `p_i > 0 and q_i <= 0`).",
        "kl_and_entropy",
        "O(V) time and O(1) space",
        ["ml", "kl-divergence", "entropy", "information-theory"],
        [
            "res = kl_and_entropy([0.5, 0.5], [0.5, 0.5]); assert abs(res['entropy'] - 0.693147) < 1e-4 and res['kl'] == 0.0",
            "res = kl_and_entropy([1.0, 0.0], [0.5, 0.5]); assert res['entropy'] == 0.0 and abs(res['kl'] - 0.693147) < 1e-4",
            "res = kl_and_entropy([0.5, 0.5], [1.0, 0.0]); assert res['kl'] == float('inf')",
            "assert kl_and_entropy([], []) == {'entropy': 0.0, 'kl': 0.0}",
            "res = kl_and_entropy([0.25]*4, [0.25]*4); assert abs(res['entropy'] - 1.386294) < 1e-4",
        ],
        (
            "1. Skip indices where `p[i] == 0.0` since `lim_{x->0+} x ln(x) = 0` by continuity.\n"
            "2. Support-containment invariant: if any `p[i] > 0.0` has `q[i] <= 0.0`, `KL(P || Q)` diverges immediately to `+inf`!\n"
            "3. Clamp tiny negative rounding (`max(0.0, kl)`) when distributions match.\n"
            "4. Complexity: O(V) time and O(1) space."
        ),
        (
            "import math\nfrom typing import Dict, List\n\n\n"
            "def kl_and_entropy(p: List[float], q: List[float]) -> Dict[str, float]:\n"
            '    """Compute Shannon entropy H(P) and KL(P || Q) handling zero-mass support cleanly."""\n'
            "    if not p:\n"
            "        return {'entropy': 0.0, 'kl': 0.0}\n"
            "    ent = 0.0\n"
            "    kl = 0.0\n"
            "    for pi, qi in zip(p, q):\n"
            "        if pi > 0.0:\n"
            "            ent -= pi * math.log(pi)\n"
            "            if qi <= 0.0:\n"
            "                kl = float('inf')\n"
            "            elif kl != float('inf'):\n"
            "                kl += pi * math.log(pi / qi)\n"
            "    return {'entropy': round(ent, 8), 'kl': kl if kl == float('inf') else round(max(0.0, kl), 8)}\n"
        ),
    ),
    _mk_b3(
        "ml_dtw_sequence_distance",
        "ml_numerical",
        "medium",
        "Dynamic Time Warping (DTW) Sequence Alignment Cost with Sakoe-Chiba Option",
        "Compute exact DTW L1 alignment distance `min_path sum(|a[i] - b[j]|)` between two time series `a: list[float]` and `b: list[float]` allowing `(i-1, j)`, `(i, j-1)`, and `(i-1, j-1)` transitions.",
        "dtw_distance",
        "O(N * M) time and O(M) space",
        ["ml", "dtw", "time-series", "dp"],
        [
            "assert dtw_distance([1.0, 2.0, 3.0], [1.0, 1.0, 2.0, 3.0]) == 0.0",
            "assert dtw_distance([1.0, 4.0], [2.0, 5.0]) == 2.0",
            "assert dtw_distance([], []) == 0.0",
            "assert dtw_distance([1.0], []) == float('inf')",
            "assert dtw_distance([0.0, 10.0, 0.0], [0.0, 0.0, 10.0, 0.0]) == 0.0",
        ],
        (
            "1. Guard empty sequences (`both empty -> 0.0`, `exactly one empty -> +inf`).\n"
            "2. Warping recurrence: `dp[i][j] = |a[i-1] - b[j-1]| + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])` compressed into two 1D rolling rows of length `len(b) + 1`!\n"
            "3. Verify time-stretched plateau matches yield `0.0` exact alignment distance.\n"
            "4. Complexity: O(N * M) time and O(M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def dtw_distance(a: List[float], b: List[float]) -> float:\n"
            '    """Compute L1 Dynamic Time Warping distance using O(M) rolling DP memory."""\n'
            "    n, m = len(a), len(b)\n"
            "    if n == 0 and m == 0:\n"
            "        return 0.0\n"
            "    if n == 0 or m == 0:\n"
            "        return float('inf')\n"
            "    prev = [float('inf')] * (m + 1)\n"
            "    prev[0] = 0.0\n"
            "    for i in range(1, n + 1):\n"
            "        cur = [float('inf')] * (m + 1)\n"
            "        ai = a[i - 1]\n"
            "        for j in range(1, m + 1):\n"
            "            cur[j] = abs(ai - b[j - 1]) + min(prev[j], cur[j - 1], prev[j - 1])\n"
            "        prev = cur\n"
            "    return round(prev[m], 8)\n"
        ),
    ),
    _mk_b3(
        "ml_huber_loss_and_grad",
        "ml_numerical",
        "easy",
        "Smooth L1 / Huber Loss & Exact Gradient for Robust Regression",
        "Given predictions `y_hat: list[float]`, targets `y: list[float]`, and `delta > 0`, compute mean Huber loss (`0.5 * r^2` if `|r| <= delta` else `delta * (|r| - 0.5 * delta)`) and per-sample gradient w.r.t. `y_hat` (`r / N` inside quadratic region, `sign(r) * delta / N` outside).",
        "huber_loss_and_grad",
        "O(N) time and O(N) space",
        ["ml", "huber-loss", "robust-regression"],
        [
            "l, g = huber_loss_and_grad([1.5, 10.0], [1.0, 0.0], delta=1.0); assert abs(l - (0.125 + 9.5)/2) < 1e-6 and abs(g[0] - 0.25) < 1e-6 and abs(g[1] - 0.5) < 1e-6",
            "l, g = huber_loss_and_grad([2.0], [2.0], delta=1.0); assert l == 0.0 and g == [0.0]",
            "assert huber_loss_and_grad([], [], 1.0) == (0.0, [])",
            "l, g = huber_loss_and_grad([-5.0], [0.0], delta=1.0); assert abs(l - 4.5) < 1e-9 and g == [-1.0]",
            "l, g = huber_loss_and_grad([0.5], [0.0], delta=2.0); assert abs(l - 0.125) < 1e-9 and abs(g[0] - 0.5) < 1e-9",
        ],
        (
            "1. Compute residuals `r_i = y_hat[i] - y[i]`.\n"
            "2. C1-smoothness invariant: quadratic `0.5 * r^2` smoothly meets linear `delta * (|r| - 0.5 * delta)` with matching value AND matching derivative `+-delta` at `|r| == delta`, bounding outlier gradients cleanly!\n"
            "3. Normalize both average loss and per-sample gradient by `N`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def huber_loss_and_grad(\n"
            "    y_hat: List[float], y: List[float], delta: float = 1.0\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Compute mean Huber loss and per-prediction gradients for robust regression."""\n'
            "    n = len(y_hat)\n"
            "    if n == 0:\n"
            "        return 0.0, []\n"
            "    total = 0.0\n"
            "    grads: List[float] = []\n"
            "    for p, t in zip(y_hat, y):\n"
            "        r = p - t\n"
            "        ar = abs(r)\n"
            "        if ar <= delta:\n"
            "            total += 0.5 * r * r\n"
            "            grads.append(r / n)\n"
            "        else:\n"
            "            total += delta * (ar - 0.5 * delta)\n"
            "            grads.append((delta if r > 0 else -delta) / n)\n"
            "    return round(total / n, 8), grads\n"
        ),
    ),
    _mk_b3(
        "ml_knn_distance_weighted_vote",
        "ml_numerical",
        "medium",
        "Distance-Weighted K-Nearest Neighbors Classifier (Handling Exact Zero-Distance Matches)",
        "Given training `(point, label)` pairs and query `q`, find `k` closest neighbors by Euclidean distance (`sqrt(sum((a-b)^2))`): if any neighbor sits at exact distance `0.0`, return the majority label among zero-distance points directly; else weight votes by `1 / dist`, breaking ties by smaller label.",
        "knn_predict_weighted",
        "O(N * D + N log N) time and O(N) space",
        ["ml", "knn", "classification"],
        [
            "pts = [([0.0,0.0], 0), ([0.1,0.0], 0), ([5.0,5.0], 1)]; assert knn_predict_weighted(pts, [0.05, 0.0], 3) == 0",
            "pts = [([1.0,1.0], 7), ([1.01,1.0], 2), ([1.02,1.0], 2)]; assert knn_predict_weighted(pts, [1.0, 1.0], 3) == 7",
            "pts = [([0.0], 1), ([10.0], 2)]; assert knn_predict_weighted(pts, [5.0], 2) == 1",
            "assert knn_predict_weighted([], [0.0], 3) is None",
            "pts = [([0.0], 0), ([1.0], 1), ([2.0], 1)]; assert knn_predict_weighted(pts, [1.5], 3) == 1",
        ],
        (
            "1. Compute Euclidean distances `(dist, label)` for every training point and sort ascending `(dist, label)`.\n"
            "2. Zero-distance singularity invariant: if the closest neighbor(s) have `dist <= 1e-12`, tally ONLY zero-distance ties rather than dividing `1 / 0.0`!\n"
            "3. Otherwise accumulate `1.0 / dist` weights across the top `k` neighbors, breaking weight ties by smallest `label`.\n"
            "4. Complexity: O(N * D + N log N) time and O(N) space."
        ),
        (
            "from collections import defaultdict\nimport math\nfrom typing import DefaultDict, List, Optional, Tuple\n\n\n"
            "def knn_predict_weighted(\n"
            "    train: List[Tuple[List[float], int]], query: List[float], k: int\n"
            ") -> Optional[int]:\n"
            '    """Predict label via distance-weighted k-NN with exact-match singularity guard."""\n'
            "    if not train or k <= 0:\n"
            "        return None\n"
            "    dists = [\n"
            "        (math.sqrt(sum((a - b) ** 2 for a, b in zip(pt, query))), lbl)\n"
            "        for pt, lbl in train\n"
            "    ]\n"
            "    dists.sort(key=lambda x: (x[0], x[1]))\n"
            "    top = dists[:k]\n"
            "    zeros = [lbl for d, lbl in top if d <= 1e-12]\n"
            "    if zeros:\n"
            "        cnt: DefaultDict[int, int] = defaultdict(int)\n"
            "        for lbl in zeros:\n"
            "            cnt[lbl] += 1\n"
            "        return min(cnt, key=lambda l: (-cnt[l], l))\n"
            "    w: DefaultDict[int, float] = defaultdict(float)\n"
            "    for d, lbl in top:\n"
            "        w[lbl] += 1.0 / d\n"
            "    return min(w, key=lambda l: (-round(w[l], 12), l))\n"
        ),
    ),
    _mk_b3(
        "ml_ema_shadow_weights",
        "ml_numerical",
        "easy",
        "Exponential Moving Average (EMA) Model Weights Shadow Tracker with Warmup Decay",
        "Implement `ModelEMA(decay: float = 0.999)` updating shadow weights across step `t = 1, 2, ...` with warmup cap `eff_decay = min(decay, (1 + t) / (10 + t))`: `shadow = eff_decay * shadow + (1 - eff_decay) * param`.",
        "ModelEMA",
        "O(P) per update and O(P) shadow storage",
        ["ml", "ema", "model-averaging"],
        [
            "ema = ModelEMA([0.0, 0.0], 0.999); out = ema.update([10.0, 20.0]); assert ema.step == 1 and out == [8.18181818, 16.36363636]",
            "ema = ModelEMA([10.0], 0.5); out = ema.update([20.0]); assert ema.step == 1 and out == [18.18181818]",
            "ema = ModelEMA([], 0.9); assert ema.update([]) == []",
            "ema = ModelEMA([5.0], 0.0); assert ema.update([9.0]) == [9.0]",
            "ema = ModelEMA([1.0], 0.99); [ema.update([2.0]) for _ in range(5)]; assert 1.5 < ema.shadow[0] < 2.0",
        ],
        (
            "1. Copy initial parameter weights into `self.shadow` without aliasing caller's list.\n"
            "2. Warmup-decay invariant: `eff = min(self.decay, (1.0 + step) / (10.0 + step))` prevents early noisy initialization from lingering forever at high `decay=0.9999`!\n"
            "3. Update elementwise in-place returning rounded snapshot.\n"
            "4. Complexity: O(P) time and O(P) space."
        ),
        (
            "from typing import List\n\n\n"
            "class ModelEMA:\n"
            '    """Exponential Moving Average parameter shadow tracker with step warmup decay."""\n\n'
            "    def __init__(self, init_params: List[float], decay: float = 0.999) -> None:\n"
            "        self.shadow = list(map(float, init_params))\n"
            "        self.decay = decay\n"
            "        self.step = 0\n\n"
            "    def update(self, params: List[float]) -> List[float]:\n"
            "        if not self.shadow:\n"
            "            return []\n"
            "        self.step += 1\n"
            "        d = min(self.decay, (1.0 + self.step) / (10.0 + self.step))\n"
            "        self.shadow = [round(d * s + (1.0 - d) * p, 8) for s, p in zip(self.shadow, params)]\n"
            "        return list(self.shadow)\n"
        ),
    ),
    _mk_b3(
        "ml_softmax_ce_grad_check",
        "ml_numerical",
        "medium",
        "Fused Softmax-Cross-Entropy Analytic Gradient & Finite-Difference Verification",
        "Compute exact analytic gradient `probs - one_hot(target)` for single-example `logits` and cross-check maximum absolute error against central finite differences `(L(z + eps*e_i) - L(z - eps*e_i)) / (2*eps)` returning `(analytic_grad, max_fd_error)`.",
        "softmax_ce_grad_verify",
        "O(V^2) finite-diff check and O(V) space",
        ["ml", "backprop", "grad-check", "softmax"],
        [
            "g, err = softmax_ce_grad_verify([2.0, 0.5, -1.0], 0); assert err < 1e-6 and abs(sum(g)) < 1e-9 and g[0] < 0 and g[1] > 0",
            "g, err = softmax_ce_grad_verify([0.0, 0.0], 1); assert abs(g[0] - 0.5) < 1e-9 and abs(g[1] + 0.5) < 1e-9 and err < 1e-6",
            "g, err = softmax_ce_grad_verify([5.0], 0); assert g == [0.0] and err < 1e-9",
            "assert softmax_ce_grad_verify([], 0) == ([], 0.0)",
            "g, err = softmax_ce_grad_verify([100.0, 100.0], 0); assert err < 1e-6",
        ],
        (
            "1. Compute stabilized softmax probabilities `p` and exact analytic gradient `g[i] = p[i] - (1 if i == target else 0)` (`sum(g) == 0`!).\n"
            "2. Gradient-verification invariant: evaluate centered finite difference `(loss(z + h*e_i) - loss(z - h*e_i)) / (2*h)` (`h = 1e-5`) across every coordinate using stabilized LogSumExp loss!\n"
            "3. Guard empty inputs and extreme magnitudes cleanly.\n"
            "4. Complexity: O(V^2) gradient verification time and O(V) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def softmax_ce_grad_verify(\n"
            "    logits: List[float], target_idx: int\n"
            ") -> Tuple[List[float], float]:\n"
            '    """Compute exact Softmax-CE analytic gradient and central finite-difference max error."""\n'
            "    if not logits:\n"
            "        return [], 0.0\n"
            "    def loss_fn(zs: List[float]) -> float:\n"
            "        m = max(zs)\n"
            "        lse = m + math.log(sum(math.exp(x - m) for x in zs))\n"
            "        return lse - zs[target_idx]\n"
            "    m = max(logits)\n"
            "    exps = [math.exp(x - m) for x in logits]\n"
            "    s = sum(exps)\n"
            "    grad = [(e / s) - (1.0 if i == target_idx else 0.0) for i, e in enumerate(exps)]\n"
            "    h = 1e-5\n"
            "    max_err = 0.0\n"
            "    for i in range(len(logits)):\n"
            "        zp, zm = list(logits), list(logits)\n"
            "        zp[i] += h\n"
            "        zm[i] -= h\n"
            "        fd = (loss_fn(zp) - loss_fn(zm)) / (2.0 * h)\n"
            "        max_err = max(max_err, abs(grad[i] - fd))\n"
            "    return grad, max_err\n"
        ),
    ),

    # ==================== STORAGE ENGINES & SQLITE3 ====================
    _mk_b3(
        "db_mvcc_vacuum_safe_horizon",
        "storage_engines",
        "easy",
        "MVCC Dead-Tuple Vacuum Horizon & Version-Chain Pruner",
        "Given tuple versions `[(xmin, xmax_or_None, val)]` (`xmin < xmax`) and active reader snapshot xmins `active_xmins: list[int]` (`latest_xid` if empty), compute `horizon = min(active_xmins, default=latest_xid)` and retain ONLY versions still potentially visible to `horizon` or newer (`xmax is None or xmax > horizon`), returning `(kept_versions, reclaimed_count)`.",
        "vacuum_dead_versions",
        "O(V + A) time and O(V) space",
        ["storage", "mvcc", "vacuum"],
        [
            "kept, dead = vacuum_dead_versions([(1, 5, 'v1'), (5, 10, 'v2'), (10, None, 'v3')], [12], 15); assert kept == [(10, None, 'v3')] and dead == 2",
            "kept, dead = vacuum_dead_versions([(1, 5, 'v1'), (5, None, 'v2')], [4], 10); assert len(kept) == 2 and dead == 0",
            "assert vacuum_dead_versions([], [], 10) == ([], 0)",
            "kept, dead = vacuum_dead_versions([(1, 10, 'v1')], [10], 10); assert kept == [] and dead == 1",
            "kept, dead = vacuum_dead_versions([(1, None, 'live')], [], 20); assert kept == [(1, None, 'live')] and dead == 0",
        ],
        (
            "1. Compute oldest active transaction horizon `horizon = min(active_xmins) if active_xmins else latest_xid`.\n"
            "2. Vacuum safety invariant: any committed deletion `xmax <= horizon` is already dead to EVERY active and future reader, whereas `xmax is None or xmax > horizon` MUST be preserved!\n"
            "3. Count reclaimed tuples accurately.\n"
            "4. Complexity: O(|versions| + |active_xmins|) time and space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def vacuum_dead_versions(\n"
            "    versions: List[Tuple[int, Optional[int], Any]],\n"
            "    active_xmins: List[int],\n"
            "    latest_xid: int,\n"
            ") -> Tuple[List[Tuple[int, Optional[int], Any]], int]:\n"
            '    """Prune MVCC dead tuple versions superseded at or before oldest active horizon."""\n'
            "    horizon = min(active_xmins) if active_xmins else latest_xid\n"
            "    kept = [v for v in versions if v[1] is None or v[1] > horizon]\n"
            "    return kept, len(versions) - len(kept)\n"
        ),
    ),
    _mk_b3(
        "db_buffer_pool_dirty_flusher",
        "storage_engines",
        "medium",
        "WAL-Before-Data (`STEAL` / `pageLSN <= flushed_lsn`) Buffer Pool Dirty Page Flusher",
        "Given dirty buffer pages `[(page_id, page_lsn, pin_count)]` and `wal_flushed_lsn: int`, select dirty pages eligible to flush to disk under Write-Ahead Logging rule (`pin_count == 0 and page_lsn <= wal_flushed_lsn`) sorted by `(page_lsn, page_id)` (`checkpoint-friendly` order), returning `(flushable_page_ids, wal_blocked_page_ids)`.",
        "select_wal_safe_dirty_pages",
        "O(P log P) time and O(P) space",
        ["storage", "wal", "buffer-pool", "page-lsn"],
        [
            "assert select_wal_safe_dirty_pages([(1, 10, 0), (2, 25, 0), (3, 15, 1)], 20) == ([1], [2])",
            "assert select_wal_safe_dirty_pages([(5, 30, 0), (4, 10, 0)], 50) == ([4, 5], [])",
            "assert select_wal_safe_dirty_pages([], 10) == ([], [])",
            "assert select_wal_safe_dirty_pages([(1, 10, 2)], 100) == ([], [])",
            "assert select_wal_safe_dirty_pages([(1, 20, 0)], 20) == ([1], [])",
        ],
        (
            "1. Skip pinned pages (`pin_count > 0`) since another worker holds a buffer latch.\n"
            "2. WAL force-log invariant: unpinned dirty pages with `page_lsn <= wal_flushed_lsn` can flush immediately (sorted ascending by `(page_lsn, page_id)`); pages with `page_lsn > wal_flushed_lsn` MUST first trigger a WAL flush before writing heap pages!\n"
            "3. Handle empty dirty tables cleanly.\n"
            "4. Complexity: O(P log P) time and O(P) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def select_wal_safe_dirty_pages(\n"
            "    dirty: List[Tuple[int, int, int]], wal_flushed_lsn: int\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Partition unpinned dirty buffer pages into WAL-safe flushable vs WAL-blocked."""\n'
            "    safe: List[Tuple[int, int]] = []\n"
            "    blocked: List[int] = []\n"
            "    for pid, plsn, pins in dirty:\n"
            "        if pins > 0:\n"
            "            continue\n"
            "        if plsn <= wal_flushed_lsn:\n"
            "            safe.append((plsn, pid))\n"
            "        else:\n"
            "            blocked.append(pid)\n"
            "    safe.sort()\n"
            "    blocked.sort()\n"
            "    return [pid for _lsn, pid in safe], blocked\n"
        ),
    ),
    _mk_b3(
        "sql_fts5_snippet_prefix_bool",
        "sqlite_data",
        "medium",
        "SQLite FTS5 Prefix Wildcard (`term*`), `NEAR(...)` & Highlight `snippet()` Query",
        "Populate SQLite FTS5 `articles(id UNINDEXED, title, content)` and execute an FTS5 prefix/boolean query wrapping matched tokens with `[...]` via SQLite `snippet(articles, 2, '[', ']', '...', 8)`, returning `[(id, title, snippet_text)]` ordered by `bm25(articles)`.",
        "sqlite_fts5_snippets",
        "O(N + hits log hits) inside SQLite FTS5",
        ["sqlite3", "fts5", "snippet"],
        [
            "rows = [(1, 'KV', 'LSM trees optimize write amplification'), (2, 'BTree', 'B-trees optimize random point reads')]; res = sqlite_fts5_snippets(rows, 'optim*'); assert len(res) == 2 and '[optimize]' in res[0][2]",
            "rows = [(1, 'Doc', 'SQLite WAL mode speeds concurrent writes')]; res = sqlite_fts5_snippets(rows, 'WAL AND writes'); assert len(res) == 1 and '[WAL]' in res[0][2]",
            "assert sqlite_fts5_snippets([], 'wal') == []",
            "assert sqlite_fts5_snippets([(1, 'A', 'hello')], 'missing') == []",
            "rows = [(1, 'T', 'alpha beta gamma')]; res = sqlite_fts5_snippets(rows, 'beta'); assert '[beta]' in res[0][2]",
        ],
        (
            "1. Create `CREATE VIRTUAL TABLE articles USING fts5(id UNINDEXED, title, content)`.\n"
            "2. Highlight invariant: `snippet(articles, 2, '[', ']', '...', 8)` extracts a localized context window around matched FTS5 terms from column `2` (`content`) ordered by `bm25(articles) ASC, id ASC`!\n"
            "3. Guard empty queries and empty inputs cleanly.\n"
            "4. Complexity: O(N + hits log hits) inside SQLite C engine."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_fts5_snippets(\n"
            "    rows: List[Tuple[int, str, str]], fts_expr: str\n"
            ") -> List[Tuple[int, str, str]]:\n"
            '    """Run FTS5 boolean/prefix MATCH query returning highlighted content snippets."""\n'
            "    if not rows or not fts_expr.strip():\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE VIRTUAL TABLE articles USING fts5(id UNINDEXED, title, content)')\n"
            "        conn.executemany('INSERT INTO articles(id, title, content) VALUES (?, ?, ?)', rows)\n"
            "        q = '''\n"
            "            SELECT id, title, snippet(articles, 2, '[', ']', '...', 8)\n"
            "            FROM articles\n"
            "            WHERE articles MATCH ?\n"
            "            ORDER BY bm25(articles) ASC, id ASC\n"
            "        '''\n"
            "        return [(int(r[0]), str(r[1]), str(r[2])) for r in conn.execute(q, (fts_expr,)).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_b3(
        "sql_json_tree_keypath_flatten",
        "sqlite_data",
        "medium",
        "SQLite `json_tree()` Recursive Leaf Key-Path Flattener",
        "Given a JSON object string `doc_json`, execute SQLite `SELECT fullkey, atom, type FROM json_tree(?) WHERE type NOT IN ('object', 'array') ORDER BY fullkey ASC` returning flat `(json_path, scalar_val, json_type)` leaves.",
        "sqlite_flatten_json_paths",
        "O(nodes log nodes) inside SQLite JSON1",
        ["sqlite3", "json1", "json_tree"],
        [
            "res = sqlite_flatten_json_paths('{\"a\":{\"b\":2},\"c\":[10,20]}'); assert res == [('$.a.b', 2, 'integer'), ('$.c[0]', 10, 'integer'), ('$.c[1]', 20, 'integer')]",
            "assert sqlite_flatten_json_paths('{}') == []",
            "assert sqlite_flatten_json_paths('{\"ok\":true,\"s\":\"hi\"}') == [('$.ok', 1, 'true'), ('$.s', 'hi', 'text')]",
            "assert sqlite_flatten_json_paths('{\"n\":null}') == [('$.n', None, 'null')]",
            "assert sqlite_flatten_json_paths('[5]') == [('$[0]', 5, 'integer')]",
        ],
        (
            "1. Invoke SQLite's built-in table-valued `json_tree(?)` virtual table directly on `doc_json`.\n"
            "2. Leaf-projection invariant: filtering `type NOT IN ('object', 'array')` retains every scalar leaf alongside its canonical `fullkey` (`$.a.b`, `$.arr[0]`) and SQLite `atom` value!\n"
            "3. Handle empty objects/arrays cleanly.\n"
            "4. Complexity: O(JSON nodes log nodes) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import Any, List, Tuple\n\n\n"
            "def sqlite_flatten_json_paths(doc_json: str) -> List[Tuple[str, Any, str]]:\n"
            '    """Flatten nested JSON document into (fullkey, atom, type) leaves via SQLite json_tree."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        q = '''\n"
            "            SELECT fullkey, atom, type\n"
            "            FROM json_tree(?)\n"
            "            WHERE type NOT IN ('object', 'array')\n"
            "            ORDER BY fullkey ASC\n"
            "        '''\n"
            "        return [(str(r[0]), r[1], str(r[2])) for r in conn.execute(q, (doc_json,)).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_b3(
        "sql_recursive_date_series_gap_fill",
        "sqlite_data",
        "medium",
        "SQLite Recursive Integer/Date Series Zero-Fill Left Join Aggregation",
        "Given sparse daily `(day_idx: int, count: int)` events (`0 <= day_idx <= max_day`) and `max_day >= 0`, generate dense series `0..max_day` via `WITH RECURSIVE` CTE, `LEFT JOIN` sparse counts summing per day with `COALESCE(..., 0)`, and return dense `[(day_idx, total_cnt)]`.",
        "sqlite_dense_day_series",
        "O(max_day + E log E) inside SQLite",
        ["sqlite3", "recursive-cte", "gap-fill", "time-series"],
        [
            "assert sqlite_dense_day_series([(0, 3), (0, 2), (3, 5)], 4) == [(0, 5), (1, 0), (2, 0), (3, 5), (4, 0)]",
            "assert sqlite_dense_day_series([], 2) == [(0, 0), (1, 0), (2, 0)]",
            "assert sqlite_dense_day_series([(0, 9)], 0) == [(0, 9)]",
            "assert sqlite_dense_day_series([(1, 4), (2, 1)], 2) == [(0, 0), (1, 4), (2, 1)]",
            "assert sqlite_dense_day_series([], -1) == []",
        ],
        (
            "1. Pre-aggregate sparse counts or `LEFT JOIN` dense recursive CTE `days(d)` (`SELECT 0 UNION ALL SELECT d + 1 FROM days WHERE d < ?`) against `events`.\n"
            "2. Gap-fill invariant: `COALESCE(SUM(e.cnt), 0)` maps missing days deterministically to `0` while summing duplicate events on the same day!\n"
            "3. Guard `max_day < 0` returning `[]`.\n"
            "4. Complexity: O(max_day + E log E) in SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_dense_day_series(\n"
            "    events: List[Tuple[int, int]], max_day: int\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Generate dense 0..max_day series via WITH RECURSIVE and zero-fill sparse SQLite counts."""\n'
            "    if max_day < 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE ev (d INTEGER NOT NULL, c INTEGER NOT NULL)')\n"
            "        conn.executemany('INSERT INTO ev(d, c) VALUES (?, ?)', events)\n"
            "        q = '''\n"
            "            WITH RECURSIVE days(d) AS (\n"
            "                SELECT 0\n"
            "                UNION ALL\n"
            "                SELECT d + 1 FROM days WHERE d < ?\n"
            "            )\n"
            "            SELECT days.d, COALESCE(SUM(ev.c), 0)\n"
            "            FROM days\n"
            "            LEFT JOIN ev ON ev.d = days.d\n"
            "            GROUP BY days.d\n"
            "            ORDER BY days.d ASC\n"
            "        '''\n"
            "        return [(int(r[0]), int(r[1])) for r in conn.execute(q, (max_day,)).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_b3(
        "sql_explain_join_order_indexed",
        "sqlite_data",
        "medium",
        "SQLite `EXPLAIN QUERY PLAN` Multi-Table Index Join Strategy Inspector",
        "Create `users(id INTEGER PRIMARY KEY, tier TEXT)` and `orders(id INTEGER PRIMARY KEY, user_id INTEGER, amount INTEGER)` with index `idx_orders_uid ON orders(user_id, amount)`, load sample data, run `EXPLAIN QUERY PLAN` + inner join query for `tier == target_tier`, and verify the plan avoids full table scan on `orders`.",
        "sqlite_indexed_join_report",
        "O(U + K log O) indexed nested-loop join",
        ["sqlite3", "explain-query-plan", "join-optimization"],
        [
            "res = sqlite_indexed_join_report([(1,'pro'),(2,'free')], [(10,1,50),(11,2,99),(12,1,25)], 'pro'); assert res['total_cents'] == 75 and res['uses_orders_index'] is True",
            "res = sqlite_indexed_join_report([(1,'pro')], [], 'pro'); assert res['total_cents'] == 0 and res['uses_orders_index'] is True",
            "res = sqlite_indexed_join_report([], [], 'pro'); assert res['total_cents'] == 0 and res['uses_orders_index'] is True",
            "res = sqlite_indexed_join_report([(1,'vip')], [(1,1,100)], 'free'); assert res['total_cents'] == 0",
            "res = sqlite_indexed_join_report([(1,'a'),(2,'a')], [(1,1,10),(2,2,20)], 'a'); assert res['total_cents'] == 30",
        ],
        (
            "1. Create covering index `idx_orders_uid ON orders(user_id, amount)` so joining from `users` into `orders` probes via B-Tree `SEARCH` instead of `SCAN orders` or `AUTOINDEX`!\n"
            "2. Verification invariant: inspect `EXPLAIN QUERY PLAN` detail strings verifying `IDX_ORDERS_UID` appears in the execution plan!\n"
            "3. Return exact `COALESCE(SUM(o.amount), 0)` alongside plan trace.\n"
            "4. Complexity: O(|users| + |matched_orders| log |orders|) in SQLite."
        ),
        (
            "import sqlite3\nfrom typing import Any, Dict, List, Tuple\n\n\n"
            "def sqlite_indexed_join_report(\n"
            "    users: List[Tuple[int, str]], orders: List[Tuple[int, int, int]], target_tier: str\n"
            ") -> Dict[str, Any]:\n"
            '    """Verify covering index join plan via EXPLAIN QUERY PLAN and aggregate tier spend."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.executescript('''\n"
            "            CREATE TABLE users (id INTEGER PRIMARY KEY, tier TEXT NOT NULL);\n"
            "            CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, amount INTEGER NOT NULL);\n"
            "            CREATE INDEX idx_orders_uid ON orders(user_id, amount);\n"
            "        ''')\n"
            "        conn.executemany('INSERT INTO users(id, tier) VALUES (?, ?)', users)\n"
            "        conn.executemany('INSERT INTO orders(id, user_id, amount) VALUES (?, ?, ?)', orders)\n"
            "        sql = '''\n"
            "            SELECT COALESCE(SUM(o.amount), 0)\n"
            "            FROM users u\n"
            "            JOIN orders o ON o.user_id = u.id\n"
            "            WHERE u.tier = ?\n"
            "        '''\n"
            "        plan = [str(r[3]) for r in conn.execute('EXPLAIN QUERY PLAN ' + sql, (target_tier,)).fetchall()]\n"
            "        tot = int(conn.execute(sql, (target_tier,)).fetchone()[0])\n"
            "        return {'total_cents': tot, 'uses_orders_index': any('IDX_ORDERS_UID' in p.upper() for p in plan), 'plan': plan}\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_b3(
        "sql_trigger_immutable_append_only",
        "sqlite_data",
        "easy",
        "SQLite `BEFORE UPDATE` & `BEFORE DELETE` Triggers Enforcing Append-Only Ledger",
        "Protect an `events(id INTEGER PRIMARY KEY, payload TEXT)` table with SQLite `BEFORE UPDATE` and `BEFORE DELETE` triggers calling `RAISE(ABORT, 'append_only')`, then attempt `INSERT`, `UPDATE`, and `DELETE` operations returning `(rows, blocked_mutations_count)`.",
        "sqlite_append_only_ledger",
        "O(ops) inside SQLite",
        ["sqlite3", "triggers", "append-only", "immutability"],
        [
            "rows, blk = sqlite_append_only_ledger([('INSERT', 1, 'a'), ('UPDATE', 1, 'hack'), ('DELETE', 1, ''), ('INSERT', 2, 'b')]); assert rows == [(1,'a'),(2,'b')] and blk == 2",
            "assert sqlite_append_only_ledger([]) == ([], 0)",
            "rows, blk = sqlite_append_only_ledger([('INSERT', 1, 'x')]); assert rows == [(1, 'x')] and blk == 0",
            "rows, blk = sqlite_append_only_ledger([('UPDATE', 99, 'x')]); assert rows == [] and blk == 0",
            "rows, blk = sqlite_append_only_ledger([('INSERT', 1, 'x'), ('DELETE', 1, '')]); assert rows == [(1, 'x')] and blk == 1",
        ],
        (
            "1. Install SQLite `BEFORE UPDATE` and `BEFORE DELETE` triggers unconditionally raising `ABORT` whenever a row is touched!\n"
            "2. Immutability invariant: catch `sqlite3.DatabaseError` / `IntegrityError` around attempted mutations so valid inserts succeed untouched while `UPDATE`/`DELETE` attempts are counted as blocked!\n"
            "3. Notice updating/deleting a non-existent ID does not fire row-level `FOR EACH ROW` triggers (`blk == 0`).\n"
            "4. Complexity: O(ops) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_append_only_ledger(\n"
            "    ops: List[Tuple[str, int, str]]\n"
            ") -> Tuple[List[Tuple[int, str]], int]:\n"
            '    """Enforce append-only ledger immutability via SQLite BEFORE UPDATE/DELETE triggers."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.executescript('''\n"
            "            CREATE TABLE ledger (id INTEGER PRIMARY KEY, payload TEXT NOT NULL);\n"
            "            CREATE TRIGGER trg_no_upd BEFORE UPDATE ON ledger BEGIN\n"
            "                SELECT RAISE(ABORT, 'append_only');\n"
            "            END;\n"
            "            CREATE TRIGGER trg_no_del BEFORE DELETE ON ledger BEGIN\n"
            "                SELECT RAISE(ABORT, 'append_only');\n"
            "            END;\n"
            "        ''')\n"
            "        blocked = 0\n"
            "        for kind, eid, body in ops:\n"
            "            try:\n"
            "                if kind == 'INSERT':\n"
            "                    conn.execute('INSERT INTO ledger(id, payload) VALUES (?, ?)', (eid, body))\n"
            "                elif kind == 'UPDATE':\n"
            "                    conn.execute('UPDATE ledger SET payload = ? WHERE id = ?', (body, eid))\n"
            "                elif kind == 'DELETE':\n"
            "                    conn.execute('DELETE FROM ledger WHERE id = ?', (eid,))\n"
            "            except sqlite3.IntegrityError:\n"
            "                blocked += 1\n"
            "        rows = [(int(r[0]), str(r[1])) for r in conn.execute('SELECT id, payload FROM ledger ORDER BY id ASC').fetchall()]\n"
            "        return rows, blocked\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
]
