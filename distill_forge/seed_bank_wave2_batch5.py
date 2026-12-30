"""Wave-2 Deep Expansion Batch 5: Distributed Systems, Storage Engines & SQLite3, Compilers & Parsers (56 unique tasks)."""

from __future__ import annotations

from typing import Any


def _mk_b5(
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


WAVE2_BATCH5_SEEDS: list[dict[str, Any]] = [
    # ==================== DISTRIBUTED SYSTEMS (19) ====================
    _mk_b5(
        "dist_hlc_hybrid_logical_clock",
        "distributed_systems",
        "medium",
        "Hybrid Logical Clock (HLC) Monotonic Send/Receive Timestamp Advancer",
        "Implement `HybridLogicalClock` with `now(phys_ms)` (local send/event) and `receive(phys_ms, remote_pt, remote_c)` returning `(pt, c)` preserving `pt >= max(local_pt, phys_ms, remote_pt)` and monotonic `(pt, c)` causal ordering.",
        "HybridLogicalClock",
        "O(1) per event and O(1) space",
        ["distributed", "hlc", "clocks", "causality"],
        [
            "c = HybridLogicalClock(); t1 = c.now(100); t2 = c.now(100); t3 = c.now(90); assert t1 == (100, 0) and t2 == (100, 1) and t3 == (100, 2)",
            "c = HybridLogicalClock(); c.now(100); r = c.receive(105, 120, 4); assert r == (120, 5)",
            "c = HybridLogicalClock(); c.now(150); r = c.receive(120, 150, 3); assert r == (150, 4)",
            "c = HybridLogicalClock(); c.now(100); r = c.receive(200, 180, 9); assert r == (200, 0)",
            "c = HybridLogicalClock(); assert c.receive(50, 50, 0) == (50, 1)",
        ],
        (
            "1. Track `(pt, c)` where `pt` captures max physical clock observed and `c` breaks ties at identical `pt`.\n"
            "2. HLC causality invariant: on `now(phys)` if `phys > pt`, reset `(pt, c) = (phys, 0)` else increment `c`; on `receive(phys, rpt, rc)`, pick `new_pt = max(pt, rpt, phys)` and set `c` to `max(c, rc)+1` when tied with both, `c+1` if tied with `pt`, `rc+1` if tied with `rpt`, else `0`!\n"
            "3. Guard backward physical clock drift smoothly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class HybridLogicalClock:\n"
            '    """Hybrid Logical Clock combining wall clock tracking with Lamport counter."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.pt = 0\n"
            "        self.c = 0\n\n"
            "    def now(self, phys_ms: int) -> Tuple[int, int]:\n"
            "        if phys_ms > self.pt:\n"
            "            self.pt = phys_ms\n"
            "            self.c = 0\n"
            "        else:\n"
            "            self.c += 1\n"
            "        return self.pt, self.c\n\n"
            "    def receive(self, phys_ms: int, remote_pt: int, remote_c: int) -> Tuple[int, int]:\n"
            "        prev_pt = self.pt\n"
            "        new_pt = max(prev_pt, remote_pt, phys_ms)\n"
            "        if new_pt == prev_pt == remote_pt:\n"
            "            self.c = max(self.c, remote_c) + 1\n"
            "        elif new_pt == prev_pt:\n"
            "            self.c += 1\n"
            "        elif new_pt == remote_pt:\n"
            "            self.c = remote_c + 1\n"
            "        else:\n"
            "            self.c = 0\n"
            "        self.pt = new_pt\n"
            "        return self.pt, self.c\n"
        ),
    ),
    _mk_b5(
        "dist_lamport_bakery_mutex_sim",
        "distributed_systems",
        "medium",
        "Lamport Bakery Algorithm Ticket Tie-Break & Critical-Section Admission Checker",
        "Given `N` nodes with `(choosing: bool, ticket: int)` tuples, implement `can_enter_bakery(pid: int, state: list[tuple[bool, int]]) -> bool` verifying whether node `pid` holds the strictly smallest non-zero `(ticket, pid)` lexicographic pair among all unblocked peers (`ticket > 0`).",
        "can_enter_bakery",
        "O(N) scan time and O(1) space",
        ["distributed", "bakery", "mutual-exclusion", "lamport"],
        [
            "assert can_enter_bakery(0, [(False, 1), (False, 2), (False, 0)]) is True",
            "assert can_enter_bakery(1, [(False, 2), (False, 2)]) is False",
            "assert can_enter_bakery(0, [(False, 2), (False, 2)]) is True",
            "assert can_enter_bakery(0, [(False, 1), (True, 2)]) is False",
            "assert can_enter_bakery(0, [(False, 0), (False, 1)]) is False",
        ],
        (
            "1. Reject entering if `state[pid]` has `ticket <= 0` or `choosing == True`.\n"
            "2. Lamport Bakery safety invariant: node `pid` must wait while ANY peer `j != pid` has `choosing[j] == True` (mid-ticket read!) OR `(ticket[j] != 0 and (ticket[j], j) < (ticket[pid], pid))`!\n"
            "3. Handle deterministic PID tie-breaking when two concurrent reads drew equal tickets.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def can_enter_bakery(pid: int, state: List[Tuple[bool, int]]) -> bool:\n"
            '    """Check Lamport Bakery mutual exclusion entry predicate for process pid."""\n'
            "    if pid < 0 or pid >= len(state):\n"
            "        return False\n"
            "    choosing, my_t = state[pid]\n"
            "    if choosing or my_t <= 0:\n"
            "        return False\n"
            "    for j, (ch_j, t_j) in enumerate(state):\n"
            "        if j == pid:\n"
            "            continue\n"
            "        if ch_j:\n"
            "            return False\n"
            "        if t_j > 0 and (t_j, j) < (my_t, pid):\n"
            "            return False\n"
            "    return True\n"
        ),
    ),
    _mk_b5(
        "dist_raft_readindex_linearizable",
        "distributed_systems",
        "medium",
        "Raft ReadIndex Linearizable Read Admission via Leader Heartbeat Quorum",
        "Implement `can_serve_readindex(leader_term: int, commit_idx: int, log_terms: list[int], ack_terms: dict[str, int], quorum: int) -> tuple[bool, int]` confirming leader has committed at least one entry from `leader_term` (`log_terms[commit_idx] == leader_term` in 0-indexed `log_terms` or any entry <= commit_idx in `leader_term`) AND received heartbeat acks at `term == leader_term` from `>= quorum` distinct nodes, returning `(ok, read_idx)`.",
        "can_serve_readindex",
        "O(N) ack scan and O(1) space",
        ["distributed", "raft", "readindex", "linearizability"],
        [
            "assert can_serve_readindex(3, 2, [1, 2, 3], {'n1': 3, 'n2': 3, 'n3': 2}, 2) == (True, 2)",
            "assert can_serve_readindex(3, 1, [1, 2, 3], {'n1': 3, 'n2': 3}, 2) == (False, 1)",
            "assert can_serve_readindex(3, 2, [1, 2, 3], {'n1': 3, 'n2': 2}, 2) == (False, 2)",
            "assert can_serve_readindex(3, -1, [], {'n1': 3, 'n2': 3}, 2) == (False, -1)",
            "assert can_serve_readindex(2, 0, [2], {'n1': 2}, 1) == (True, 0)",
        ],
        (
            "1. Verify `0 <= commit_idx < len(log_terms)` and confirm the current leader has committed an entry from `leader_term` (specifically `log_terms[commit_idx] == leader_term` or earlier committed entry in `leader_term`!).\n"
            "2. ReadIndex safety invariant (Ongaro §6.4): before answering a linearizable read without writing to disk, leader MUST confirm `>= quorum` heartbeat acks at `leader_term` (proving no newer leader was elected) AND must have committed an entry in its own term so `commit_idx` reflects all prior committed writes!\n"
            "3. Return `(False, commit_idx)` on stale leadership or insufficient acks.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def can_serve_readindex(\n"
            "    leader_term: int,\n"
            "    commit_idx: int,\n"
            "    log_terms: List[int],\n"
            "    ack_terms: Dict[str, int],\n"
            "    quorum: int,\n"
            ") -> Tuple[bool, int]:\n"
            '    """Validate Raft ReadIndex prerequisites: current-term commit and heartbeat quorum."""\n'
            "    if commit_idx < 0 or commit_idx >= len(log_terms):\n"
            "        return False, commit_idx\n"
            "    has_curr_commit = any(t == leader_term for t in log_terms[: commit_idx + 1])\n"
            "    if not has_curr_commit:\n"
            "        return False, commit_idx\n"
            "    fresh_acks = sum(1 for t in ack_terms.values() if t == leader_term)\n"
            "    return (fresh_acks >= quorum), commit_idx\n"
        ),
    ),
    _mk_b5(
        "dist_pbft_view_change_quorum",
        "distributed_systems",
        "medium",
        "PBFT Prepare / Commit Quorum Thresholds (`3f + 1` Byzantine Fault Tolerance)",
        "Given replica count `n >= 4`, maximum tolerated Byzantine faults `f = (n - 1) // 3`, and prepare/commit votes `(replica_id, digest)` for view `v`, implement `pbft_quorum_status(n: int, votes: list[tuple[str, str]]) -> tuple[int, str | None, bool]` returning `(quorum_size, winner_digest, committed)` where `quorum_size = 2*f + 1`.",
        "pbft_quorum_status",
        "O(V) vote deduplication and O(V) space",
        ["distributed", "pbft", "bft", "consensus"],
        [
            "assert pbft_quorum_status(4, [('r0', 'd1'), ('r1', 'd1'), ('r2', 'd1'), ('r3', 'bad')]) == (3, 'd1', True)",
            "assert pbft_quorum_status(4, [('r0', 'd1'), ('r0', 'd1'), ('r0', 'd1')]) == (3, None, False)",
            "assert pbft_quorum_status(7, [('r'+str(i), 'x') for i in range(5)]) == (5, 'x', True)",
            "assert pbft_quorum_status(7, [('r'+str(i), 'x') for i in range(4)]) == (5, None, False)",
            "assert pbft_quorum_status(3, [('r0', 'x'), ('r1', 'x')]) == (1, 'x', True)",
        ],
        (
            "1. Compute `f = max(0, (n - 1) // 3)` and required BFT quorum `q = 2 * f + 1`.\n"
            "2. Equivocation/Sybil resistance invariant: deduplicate votes per `(replica_id, digest)` and reject replicas that equivocated on two conflicting digests within the same phase!\n"
            "3. Select any digest reaching `>= q` distinct honest replicas.\n"
            "4. Complexity: O(V) time and O(V) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def pbft_quorum_status(\n"
            "    n: int, votes: List[Tuple[str, str]]\n"
            ") -> Tuple[int, Optional[str], bool]:\n"
            '    """Compute 2f+1 PBFT quorum status while filtering equivocating replica votes."""\n'
            "    f = max(0, (n - 1) // 3)\n"
            "    quorum = 2 * f + 1\n"
            "    seen_by_rep: Dict[str, Set[str]] = defaultdict(set)\n"
            "    for rep, dig in votes:\n"
            "        seen_by_rep[rep].add(dig)\n"
            "    counts: Dict[str, int] = defaultdict(int)\n"
            "    for digs in seen_by_rep.values():\n"
            "        if len(digs) == 1:\n"
            "            d = next(iter(digs))\n"
            "            counts[d] += 1\n"
            "            if counts[d] >= quorum:\n"
            "                return quorum, d, True\n"
            "    return quorum, None, False\n"
        ),
    ),
    _mk_b5(
        "dist_redlock_quorum_validity",
        "distributed_systems",
        "easy",
        "Redlock Multi-Instance Distributed Lock Validity & Drift Subtraction",
        "Implement `redlock_valid_ttl(n_instances: int, ack_count: int, ttl_ms: int, elapsed_ms: int, drift_factor: float = 0.01) -> int` returning remaining valid lease `ms` (`> 0`) ONLY when `ack_count >= n_instances // 2 + 1` and `validity = ttl_ms - elapsed_ms - int(ttl_ms * drift_factor) - 2 > 0`, else `0`.",
        "redlock_valid_ttl",
        "O(1) time and O(1) space",
        ["distributed", "redlock", "locking", "clock-drift"],
        [
            "assert redlock_valid_ttl(5, 3, 10000, 100) == 9798",
            "assert redlock_valid_ttl(5, 2, 10000, 10) == 0",
            "assert redlock_valid_ttl(3, 2, 100, 98) == 0",
            "assert redlock_valid_ttl(1, 1, 5000, 0) == 4948",
            "assert redlock_valid_ttl(5, 5, 1000, 988) == 0",
        ],
        (
            "1. Compute majority threshold `quorum = n_instances // 2 + 1`.\n"
            "2. Redlock timing invariant: even with majority acks, subtract both acquisition network `elapsed_ms` AND conservative clock drift `int(ttl_ms * drift_factor) + 2` so the caller never acts on an already-expired lock!\n"
            "3. Clamp failed acquisitions or non-positive remaining validity to `0`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "def redlock_valid_ttl(\n"
            "    n_instances: int,\n"
            "    ack_count: int,\n"
            "    ttl_ms: int,\n"
            "    elapsed_ms: int,\n"
            "    drift_factor: float = 0.01,\n"
            ") -> int:\n"
            '    """Compute net remaining Redlock lease after quorum and clock-drift deductions."""\n'
            "    quorum = n_instances // 2 + 1\n"
            "    if n_instances <= 0 or ack_count < quorum:\n"
            "        return 0\n"
            "    drift = int(ttl_ms * drift_factor) + 2\n"
            "    rem = ttl_ms - elapsed_ms - drift\n"
            "    return rem if rem > 0 else 0\n"
        ),
    ),
    _mk_b5(
        "dist_maglev_consistent_hash_lut",
        "distributed_systems",
        "hard",
        "Google Maglev Minimal-Disruption Consistent Hashing Lookup Table Builder",
        "Build a Maglev lookup table of prime size `M` across sorted `backends: list[str]` by generating deterministic permutation streams via SHA-256 offsets/skips (`offset = h1 % M`, `skip = 1 + (h2 % (M - 1))`) and round-robin claiming empty slots until all `M` slots are populated.",
        "build_maglev_table",
        "O(M log M) expected time and O(M) space",
        ["distributed", "maglev", "load-balancing", "consistent-hashing"],
        [
            "t1 = build_maglev_table(['b0', 'b1', 'b2', 'b3'], 101); assert len(t1) == 101 and set(t1) == {'b0', 'b1', 'b2', 'b3'}",
            "t2 = build_maglev_table(['b0', 'b1', 'b3'], 101); same = sum(a == b for a, b in zip(t1, t2)); assert same >= 55",
            "t_one = build_maglev_table(['only'], 7); assert t_one == ['only'] * 7",
            "assert build_maglev_table([], 7) == []",
            "c0 = t1.count('b0'); c1 = t1.count('b1'); assert abs(c0 - c1) <= 2",
        ],
        (
            "1. Guard empty backend lists and prime table `M`.\n"
            "2. Maglev permutation invariant: for each backend `b`, derive independent `offset = h1 % M` and coprime `skip = 1 + (h2 % (M - 1))` (with prime `M`, `gcd(skip, M) == 1` guarantees visiting all `M` entries!), then alternate backends advancing cursors to claim the next free slot for near-uniform load AND minimal disruption!\n"
            "3. Handle single-backend trivial fill cleanly.\n"
            "4. Complexity: O(M log M) expected fill time and O(M) space."
        ),
        (
            "import hashlib\n"
            "import struct\n"
            "from typing import List\n\n\n"
            "def build_maglev_table(backends: List[str], table_size: int = 65537) -> List[str]:\n"
            '    """Build Maglev consistent-hashing lookup table with prime table_size."""\n'
            "    if not backends or table_size <= 0:\n"
            "        return []\n"
            "    names = sorted(backends)\n"
            "    n = len(names)\n"
            "    if n == 1:\n"
            "        return [names[0]] * table_size\n"
            "    perms: List[List[int]] = []\n"
            "    for name in names:\n"
            "        dig = hashlib.sha256(name.encode('utf-8')).digest()\n"
            "        h1, h2 = struct.unpack('>QQ', dig[:16])\n"
            "        off = h1 % table_size\n"
            "        skip = 1 + (h2 % max(1, table_size - 1))\n"
            "        perms.append([(off + j * skip) % table_size for j in range(table_size)])\n"
            "    entry = [-1] * table_size\n"
            "    next_idx = [0] * n\n"
            "    filled = 0\n"
            "    while filled < table_size:\n"
            "        for i in range(n):\n"
            "            c = perms[i][next_idx[i]]\n"
            "            while entry[c] >= 0:\n"
            "                next_idx[i] += 1\n"
            "                c = perms[i][next_idx[i]]\n"
            "            entry[c] = i\n"
            "            next_idx[i] += 1\n"
            "            filled += 1\n"
            "            if filled == table_size:\n"
            "                break\n"
            "    return [names[idx] for idx in entry]\n"
        ),
    ),
    _mk_b5(
        "dist_crdt_rga_replicated_list",
        "distributed_systems",
        "medium",
        "Replicated Growable Array (RGA) Collaborative Text CRDT Insert & Tombstone Delete",
        "Implement `RGADocument` assigning deterministic total-order element IDs `(lamport_ts, site_id, seq)` with `insert_after(parent_id, elem_id, ch)`, `delete(elem_id)` (tombstone), and `render() -> str` ordering concurrent inserts after the same parent in descending `elem_id` so all replicas converge identically regardless of delivery order.",
        "RGADocument",
        "O(N) per insert and O(N) tombstone array",
        ["distributed", "crdt", "rga", "collaborative-editing"],
        [
            "a = RGADocument(); b = RGADocument()\na.insert_after(None, (1, 'A', 0), 'x'); a.insert_after(None, (1, 'B', 0), 'y')\nb.insert_after(None, (1, 'B', 0), 'y'); b.insert_after(None, (1, 'A', 0), 'x')\nassert a.render() == b.render() == 'yx'",
            "d = RGADocument(); d.insert_after(None, (1, 'A', 0), 'a'); d.insert_after((1, 'A', 0), (2, 'A', 1), 'b'); d.delete((1, 'A', 0)); assert d.render() == 'b'",
            "d = RGADocument(); assert d.render() == ''",
            "d = RGADocument(); d.insert_after(None, (1, 'A', 0), 'a'); d.insert_after(None, (1, 'A', 0), 'a'); assert d.render() == 'a'",
            "d = RGADocument(); d.insert_after(None, (1, 'A', 0), 'h'); d.insert_after((1, 'A', 0), (2, 'B', 0), 'i'); d.insert_after((1, 'A', 0), (3, 'A', 1), '!'); assert d.render() == 'h!i'",
        ],
        (
            "1. Locate `parent_id` anchor position (`-1` for virtual head `None`), ignoring duplicate idempotent `elem_id` deliveries.\n"
            "2. RGA convergence invariant: scan rightward from `anchor + 1` skipping any existing siblings whose ID exceeds `elem_id`, then insert so higher IDs reliably precede lower IDs across all commutative permutations!\n"
            "3. Keep deleted characters as tombstones so late arrivals referencing deleted anchors still find their insertion point.\n"
            "4. Complexity: O(N) per operation and O(N) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n"
            "RgaId = Tuple[int, str, int]\n\n\n"
            "class RGADocument:\n"
            '    """Replicated Growable Array text CRDT converging deterministically under concurrent edits."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._nodes: List[Tuple[RgaId, str, bool]] = []\n"
            "        self._ids: Dict[RgaId, int] = {}\n\n"
            "    def insert_after(self, parent_id: Optional[RgaId], elem_id: RgaId, ch: str) -> None:\n"
            "        if elem_id in self._ids:\n"
            "            return\n"
            "        pos = 0\n"
            "        if parent_id is not None:\n"
            "            pos = next((i + 1 for i, (nid, _, _) in enumerate(self._nodes) if nid == parent_id), len(self._nodes))\n"
            "        while pos < len(self._nodes) and self._nodes[pos][0] > elem_id:\n"
            "            pos += 1\n"
            "        self._nodes.insert(pos, (elem_id, ch, False))\n"
            "        self._ids[elem_id] = 1\n\n"
            "    def delete(self, elem_id: RgaId) -> None:\n"
            "        for i, (nid, ch, dead) in enumerate(self._nodes):\n"
            "            if nid == elem_id and not dead:\n"
            "                self._nodes[i] = (nid, ch, True)\n"
            "                break\n\n"
            "    def render(self) -> str:\n"
            "        return ''.join(ch for _, ch, dead in self._nodes if not dead)\n"
        ),
    ),
    _mk_b5(
        "dist_raft_follower_log_truncation",
        "distributed_systems",
        "medium",
        "Raft AppendEntries Conflict Prefix Check & Divergent Suffix Truncation",
        "Implement `apply_append_entries(log: list[tuple[int, str]], prev_idx: int, prev_term: int, entries: list[tuple[int, str]]) -> tuple[bool, list[tuple[int, str]]]` (0-indexed log where `prev_idx == -1` matches trivially), returning `(False, log)` if `prev_idx` mismatches or truncating ONLY at the first conflicting `(term != entry_term)` index before appending new entries!",
        "apply_append_entries",
        "O(E) suffix scan and O(L) space",
        ["distributed", "raft", "append-entries", "log-matching"],
        [
            "ok, log = apply_append_entries([(1, 'a'), (2, 'b'), (2, 'old')], 0, 1, [(2, 'b'), (3, 'new')]); assert ok and log == [(1, 'a'), (2, 'b'), (3, 'new')]",
            "ok, log = apply_append_entries([(1, 'a'), (3, 'keep')], 0, 1, [(3, 'keep')]); assert ok and log == [(1, 'a'), (3, 'keep')]",
            "ok, log = apply_append_entries([(1, 'a')], 2, 1, [(2, 'x')]); assert not ok and log == [(1, 'a')]",
            "ok, log = apply_append_entries([(1, 'a')], 0, 2, [(2, 'x')]); assert not ok",
            "ok, log = apply_append_entries([], -1, 0, [(1, 'x')]); assert ok and log == [(1, 'x')]",
        ],
        (
            "1. Validate `prev_idx`: if `prev_idx >= 0`, reject unless `prev_idx < len(log)` and `log[prev_idx][0] == prev_term`.\n"
            "2. Raft Figure 2 Step 3 & 4 invariant: walk incoming `entries` starting at `idx = prev_idx + 1`; NEVER truncate already-matching `(term == existing_term)` suffixes! Only truncate `out[:idx]` at the first conflicting term, then extend with remaining `entries`!\n"
            "3. Handle empty logs (`prev_idx == -1`) and idempotent duplicate AppendEntries cleanly.\n"
            "4. Complexity: O(|entries|) time and O(|log|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def apply_append_entries(\n"
            "    log: List[Tuple[int, str]],\n"
            "    prev_idx: int,\n"
            "    prev_term: int,\n"
            "    entries: List[Tuple[int, str]],\n"
            ") -> Tuple[bool, List[Tuple[int, str]]]:\n"
            '    """Validate prevLogIndex/Term and safely merge AppendEntries without clobbering matching suffixes."""\n'
            "    if prev_idx >= 0:\n"
            "        if prev_idx >= len(log) or log[prev_idx][0] != prev_term:\n"
            "            return False, list(log)\n"
            "    out = list(log)\n"
            "    pos = prev_idx + 1\n"
            "    for k, ent in enumerate(entries):\n"
            "        if pos < len(out):\n"
            "            if out[pos][0] != ent[0]:\n"
            "                out = out[:pos] + list(entries[k:])\n"
            "                return True, out\n"
            "            pos += 1\n"
            "        else:\n"
            "            out.extend(entries[k:])\n"
            "            return True, out\n"
            "    return True, out\n"
        ),
    ),
    _mk_b5(
        "dist_consistent_hash_jump_algorithm",
        "distributed_systems",
        "easy",
        "Lamping & Veach Jump Consistent Hashing (`O(ln N)` Zero-Memory Sharder)",
        "Implement Google's `jump_consistent_hash(key: int, num_buckets: int) -> int` using 64-bit LCG (`key = (key * 2862933555777941757 + 1) & 0xFFFFFFFFFFFFFFFF`) returning deterministic bucket `0 <= b < num_buckets`, raising `ValueError` for `num_buckets <= 0`.",
        "jump_consistent_hash",
        "O(ln N) expected time and O(1) space",
        ["distributed", "jump-hash", "consistent-hashing"],
        [
            "b = jump_consistent_hash(123456789, 100); assert 0 <= b < 100 and b == jump_consistent_hash(123456789, 100)",
            "moved = sum(jump_consistent_hash(k, 10) != jump_consistent_hash(k, 11) for k in range(2000)); assert 100 <= moved <= 280",
            "assert jump_consistent_hash(999, 1) == 0",
            "assert {jump_consistent_hash(k, 5) for k in range(200)} == {0, 1, 2, 3, 4}",
            "ok = False\ntry:\n    jump_consistent_hash(1, 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `num_buckets > 0` and mask `key` to unsigned 64 bits.\n"
            "2. Jump-hash recurrence invariant: maintain `b = -1, j = 0`; while `j < num_buckets`, assign `b = j`, step the 64-bit LCG, and jump `j = int((b + 1) * (1 << 31) / ((key >> 33) + 1))`, ensuring exact `1/(j+1)` jump probability and ~1/N key movement!\n"
            "3. Handle `num_buckets == 1` in one iteration.\n"
            "4. Complexity: O(ln N) expected time and O(1) space."
        ),
        (
            "def jump_consistent_hash(key: int, num_buckets: int) -> int:\n"
            '    """Assign 64-bit key to [0, num_buckets) via Lamping-Veach Jump Consistent Hash."""\n'
            "    if num_buckets <= 0:\n"
            "        raise ValueError('num_buckets must be positive')\n"
            "    k = key & 0xFFFFFFFFFFFFFFFF\n"
            "    b = -1\n"
            "    j = 0\n"
            "    while j < num_buckets:\n"
            "        b = j\n"
            "        k = (k * 2862933555777941757 + 1) & 0xFFFFFFFFFFFFFFFF\n"
            "        j = int((b + 1) * (2147483648.0 / ((k >> 33) + 1)))\n"
            "    return b\n"
        ),
    ),
    _mk_b5(
        "dist_circuit_breaker_sliding_pct",
        "distributed_systems",
        "medium",
        "Ring-Window Percentage Circuit Breaker with Half-Open Probe Gate",
        "Implement `PctCircuitBreaker(window_size, min_calls, fail_pct_threshold, open_cooldown_ms)` supporting `allow(now_ms)`, `record(now_ms, ok)` with sliding boolean outcomes in `CLOSED` state, transitioning to `OPEN` when `len >= min_calls` and `failures / len >= fail_pct_threshold`, then `HALF_OPEN` after cooldown requiring a single successful probe to reset.",
        "PctCircuitBreaker",
        "O(W) window count or O(1) incremental and O(W) space",
        ["distributed", "circuit-breaker", "resilience"],
        [
            "cb = PctCircuitBreaker(4, 4, 0.5, 100); assert [cb.record(10, ok) or cb.state for ok in [True, True, False, False]][-1] == 'OPEN'",
            "cb = PctCircuitBreaker(4, 4, 0.5, 100); [cb.record(10, False) for _ in range(4)]; assert cb.allow(50) is False and cb.allow(110) is True and cb.state == 'HALF_OPEN'",
            "cb = PctCircuitBreaker(4, 4, 0.5, 100); [cb.record(10, False) for _ in range(4)]; cb.allow(110); cb.record(111, True); assert cb.state == 'CLOSED'",
            "cb = PctCircuitBreaker(4, 4, 0.5, 100); [cb.record(10, False) for _ in range(4)]; cb.allow(110); cb.record(111, False); assert cb.state == 'OPEN' and cb.allow(150) is False",
            "cb = PctCircuitBreaker(4, 4, 0.5, 100); [cb.record(10, False) for _ in range(3)]; assert cb.state == 'CLOSED'",
        ],
        (
            "1. Maintain `state` in `{'CLOSED', 'OPEN', 'HALF_OPEN'}`, bounded outcome deque of size `window_size`, and `open_until` timestamp.\n"
            "2. Minimum-sample & transition invariant: avoid tripping before `len(window) >= min_calls`; in `OPEN`, reject requests until `now_ms >= open_until` when `allow()` admits a single `HALF_OPEN` probe (locking `probe_in_flight`); probe pass -> `CLOSED` with cleared window, probe fail -> `OPEN` extending cooldown!\n"
            "3. Handle boundary equality on `fail_pct_threshold` and cooldown expiry cleanly.\n"
            "4. Complexity: O(1) per call and O(window_size) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque\n\n\n"
            "class PctCircuitBreaker:\n"
            '    """Sliding-percentage circuit breaker with single-flight half-open recovery probe."""\n\n'
            "    def __init__(\n"
            "        self,\n"
            "        window_size: int,\n"
            "        min_calls: int,\n"
            "        fail_pct_threshold: float,\n"
            "        open_cooldown_ms: int,\n"
            "    ) -> None:\n"
            "        self.window: Deque[bool] = deque(maxlen=max(1, window_size))\n"
            "        self.min_calls = min_calls\n"
            "        self.fail_pct = fail_pct_threshold\n"
            "        self.cooldown = open_cooldown_ms\n"
            "        self.state = 'CLOSED'\n"
            "        self.open_until = 0\n"
            "        self.fail_cnt = 0\n"
            "        self.probe_busy = False\n\n"
            "    def allow(self, now_ms: int) -> bool:\n"
            "        if self.state == 'CLOSED':\n"
            "            return True\n"
            "        if self.state == 'OPEN':\n"
            "            if now_ms >= self.open_until:\n"
            "                self.state = 'HALF_OPEN'\n"
            "                self.probe_busy = True\n"
            "                return True\n"
            "            return False\n"
            "        if not self.probe_busy:\n"
            "            self.probe_busy = True\n"
            "            return True\n"
            "        return False\n\n"
            "    def record(self, now_ms: int, ok: bool) -> None:\n"
            "        if self.state == 'HALF_OPEN':\n"
            "            self.probe_busy = False\n"
            "            if ok:\n"
            "                self.state = 'CLOSED'\n"
            "                self.window.clear()\n"
            "                self.fail_cnt = 0\n"
            "            else:\n"
            "                self.state = 'OPEN'\n"
            "                self.open_until = now_ms + self.cooldown\n"
            "            return\n"
            "        if len(self.window) == self.window.maxlen:\n"
            "            if not self.window.popleft():\n"
            "                self.fail_cnt -= 1\n"
            "        self.window.append(ok)\n"
            "        if not ok:\n"
            "            self.fail_cnt += 1\n"
            "        if len(self.window) >= self.min_calls and (self.fail_cnt / len(self.window)) >= self.fail_pct:\n"
            "            self.state = 'OPEN'\n"
            "            self.open_until = now_ms + self.cooldown\n"
        ),
    ),
    _mk_b5(
        "dist_raft_heartbeat_pipeline_inflight",
        "distributed_systems",
        "medium",
        "Raft Follower Pipeline Replication In-Flight Window & `match_index` Advancer",
        "Simulate a pipelined Raft leader tracking `next_index`, `match_index`, and outstanding unacked batches `[(start_idx, end_idx)]` for one follower: on `send_next(last_log_idx, max_batch, max_inflight)` emit the next contiguous batch, and on `ack(end_idx, ok)` advance `match_index` on success or decrement `next_index` and clear stale inflight windows on log conflict.",
        "FollowerReplicator",
        "O(W) inflight queue and O(W) space",
        ["distributed", "raft", "replication", "pipelining"],
        [
            "r = FollowerReplicator(next_index=1, match_index=0)\nb1 = r.send_next(5, 2, 2); b2 = r.send_next(5, 2, 2); b3 = r.send_next(5, 2, 2)\nassert b1 == (1, 2) and b2 == (3, 4) and b3 is None",
            "r = FollowerReplicator(1, 0); r.send_next(4, 2, 3); r.send_next(4, 2, 3); r.ack(2, True); r.ack(4, True); assert r.match_index == 4 and r.next_index == 5",
            "r = FollowerReplicator(5, 0); r.send_next(6, 2, 2); r.ack(6, False, conflict_idx=3); assert r.next_index == 3 and r.send_next(6, 2, 2) == (3, 4)",
            "r = FollowerReplicator(5, 4); assert r.send_next(4, 2, 2) is None",
            "r = FollowerReplicator(1, 0); r.send_next(3, 1, 5); r.send_next(3, 1, 5); r.ack(2, True); assert r.match_index == 2",
        ],
        (
            "1. Bound concurrent inflight batches by `max_inflight` while advancing `next_index` optimistically on each `send_next`.\n"
            "2. Pipelined ack invariant: positive `ack(end_idx, True)` monotonically advances `match_index = max(match_index, end_idx)` and prunes covered inflight ranges; negative conflict `ack(..., False, conflict_idx)` resets `next_index = max(match_index + 1, conflict_idx or next_index - 1)` and invalidates all inflight batches!\n"
            "3. Handle caught-up followers (`next_index > last_log_idx`) cleanly.\n"
            "4. Complexity: O(max_inflight) per call and O(max_inflight) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "class FollowerReplicator:\n"
            '    """Pipelined Raft leader-to-follower replication window and conflict backoff tracker."""\n\n'
            "    def __init__(self, next_index: int, match_index: int = 0) -> None:\n"
            "        self.next_index = next_index\n"
            "        self.match_index = match_index\n"
            "        self.inflight: List[Tuple[int, int]] = []\n\n"
            "    def send_next(self, last_log_idx: int, max_batch: int, max_inflight: int) -> Optional[Tuple[int, int]]:\n"
            "        if len(self.inflight) >= max_inflight or self.next_index > last_log_idx:\n"
            "            return None\n"
            "        s = self.next_index\n"
            "        e = min(last_log_idx, s + max_batch - 1)\n"
            "        self.inflight.append((s, e))\n"
            "        self.next_index = e + 1\n"
            "        return s, e\n\n"
            "    def ack(self, end_idx: int, ok: bool, conflict_idx: Optional[int] = None) -> None:\n"
            "        if ok:\n"
            "            self.match_index = max(self.match_index, end_idx)\n"
            "            self.inflight = [b for b in self.inflight if b[1] > end_idx]\n"
            "        else:\n"
            "            self.inflight.clear()\n"
            "            target = conflict_idx if conflict_idx is not None else self.next_index - 1\n"
            "            self.next_index = max(self.match_index + 1, target)\n"
        ),
    ),
    _mk_b5(
        "dist_consistent_hash_bounded_ring_rebalance",
        "distributed_systems",
        "medium",
        "Virtual-Node Ring Key Placement & Minimal-Move Diff Calculator",
        "Given `old_nodes: list[str]`, `new_nodes: list[str]`, `keys: list[str]`, and `vnodes: int = 16`, compute deterministic SHA-256 ring ownership for all `keys` under both topologies and return `(moved_count, pct_moved_rounded_4dp, migrated_keys_sorted)`.",
        "measure_vnode_rebalance",
        "O((N + K) log(N * V)) time and O(N * V + K) space",
        ["distributed", "consistent-hashing", "vnodes", "rebalancing"],
        [
            "moved, pct, ks = measure_vnode_rebalance(['a', 'b', 'c'], ['a', 'b', 'c', 'd'], [f'k{i}' for i in range(400)], 32); assert 0.12 <= pct <= 0.40 and len(ks) == moved",
            "assert measure_vnode_rebalance(['a', 'b'], ['a', 'b'], ['k1', 'k2'], 8) == (0, 0.0, [])",
            "assert measure_vnode_rebalance(['a'], ['a', 'b'], [], 8) == (0, 0.0, [])",
            "moved, pct, ks = measure_vnode_rebalance([], ['a'], ['k1', 'k2'], 8); assert moved == 2 and pct == 1.0",
            "moved, pct, _ = measure_vnode_rebalance(['a', 'b'], ['b'], ['x', 'y', 'z'], 8); assert moved <= 3",
        ],
        (
            "1. Build sorted `(hash_pos, node)` vnode rings via SHA-256 digest truncation for both `old_nodes` and `new_nodes`.\n"
            "2. Binary-search placement invariant: for each key hash `kh`, `bisect_left` finds the clockwise successor vnode (wrapping to ring index `0`); adding a 4th node migrates ~`1/4` of keys rather than reshuffling all keys!\n"
            "3. Handle empty rings (`owner = None`) and empty key lists cleanly.\n"
            "4. Complexity: O((N*V + K) log(N*V)) time and O(N*V + K) space."
        ),
        (
            "from bisect import bisect_left\n"
            "import hashlib\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def measure_vnode_rebalance(\n"
            "    old_nodes: List[str],\n"
            "    new_nodes: List[str],\n"
            "    keys: List[str],\n"
            "    vnodes: int = 16,\n"
            ") -> Tuple[int, float, List[str]]:\n"
            '    """Measure exact key movement ratio across vnode consistent-hash topology changes."""\n'
            "    def h64(s: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest()[:8], 'big')\n"
            "    def build(nodes: List[str]) -> Tuple[List[int], List[str]]:\n"
            "        pts = sorted((h64(f'{n}#{i}'), n) for n in nodes for i in range(vnodes))\n"
            "        return [p[0] for p in pts], [p[1] for p in pts]\n"
            "    def owner(ring: Tuple[List[int], List[str]], key: str) -> Optional[str]:\n"
            "        hs, ns = ring\n"
            "        if not hs:\n"
            "            return None\n"
            "        idx = bisect_left(hs, h64(key))\n"
            "        return ns[0 if idx == len(hs) else idx]\n"
            "    if not keys:\n"
            "        return 0, 0.0, []\n"
            "    r1, r2 = build(old_nodes), build(new_nodes)\n"
            "    moved = sorted(k for k in keys if owner(r1, k) != owner(r2, k))\n"
            "    return len(moved), round(len(moved) / len(keys), 4), moved\n"
        ),
    ),
    _mk_b5(
        "dist_write_quorum_sloppy_hinted_handoff",
        "distributed_systems",
        "medium",
        "Dynamo Sloppy Quorum & Hinted Handoff Re-Replay Tracker",
        "Simulate Dynamo sloppy quorum writes across preference list `pref_list: list[str]`, `down_nodes: set[str]`, quorum `W`, and fallback nodes: when primary replicas are down, write hinted replicas (`hint_for=missing_primary`) to healthy standbys until `W` acks succeed, then `deliver_hints(recovered_node)` drains stored `(key, val)` hints for that recovered node.",
        "SloppyQuorumStore",
        "O(P + H) per write/recovery and O(H) space",
        ["distributed", "dynamo", "sloppy-quorum", "hinted-handoff"],
        [
            "s = SloppyQuorumStore(['n1', 'n2', 'n3', 'n4'], 3, 2); assert s.write('k1', 'v1', {'n1'}) == (True, [('n2', None), ('n3', None)])",
            "s = SloppyQuorumStore(['n1', 'n2', 'n3', 'n4'], 3, 3); assert s.write('k1', 'v1', {'n2'}) == (True, [('n1', None), ('n3', None), ('n4', 'n2')]); assert s.deliver_hints('n2') == [('k1', 'v1')] and s.deliver_hints('n2') == []",
            "s = SloppyQuorumStore(['n1', 'n2', 'n3'], 3, 3); assert s.write('k1', 'v1', {'n2'}) == (False, [('n1', None), ('n3', None)])",
            "s = SloppyQuorumStore(['n1', 'n2'], 2, 1); assert s.write('k', 'v', {'n1', 'n2'}) == (False, [])",
            "s = SloppyQuorumStore(['n1', 'n2', 'n3'], 2, 2); s.write('a', '1', {'n1'}); assert s.deliver_hints('n1') == [('a', '1')]",
        ],
        (
            "1. Partition preference list into top `N` primary replicas and remaining standby nodes.\n"
            "2. Sloppy-quorum invariant: route writes to healthy primaries first (`hint=None`), and ONLY for missing primaries route hinted writes to healthy standbys tagged `(standby, missing_primary)` so `W` durability is preserved during transient outages without silently dropping hints!\n"
            "3. On node recovery, `deliver_hints` returns and removes accumulated `(key, val)` tuples.\n"
            "4. Complexity: O(|pref_list|) per write and O(hints) recovery."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "class SloppyQuorumStore:\n"
            '    """Dynamo sloppy quorum write router with hinted handoff storage and recovery drain."""\n\n'
            "    def __init__(self, pref_list: List[str], replication_n: int, write_w: int) -> None:\n"
            "        self.pref = list(pref_list)\n"
            "        self.n = replication_n\n"
            "        self.w = write_w\n"
            "        self.hints: Dict[str, List[Tuple[str, str]]] = defaultdict(list)\n\n"
            "    def write(self, key: str, val: str, down_nodes: Set[str]) -> Tuple[bool, List[Tuple[str, Optional[str]]]]:\n"
            "        primaries = self.pref[: self.n]\n"
            "        standbys = [node for node in self.pref[self.n :] if node not in down_nodes]\n"
            "        acks: List[Tuple[str, Optional[str]]] = []\n"
            "        missing: List[str] = []\n"
            "        for p in primaries:\n"
            "            if p not in down_nodes:\n"
            "                acks.append((p, None))\n"
            "            else:\n"
            "                missing.append(p)\n"
            "        if len(acks) < self.w:\n"
            "            for sb, target in zip(standbys, missing):\n"
            "                acks.append((sb, target))\n"
            "                self.hints[target].append((key, val))\n"
            "                if len(acks) >= self.w:\n"
            "                    break\n"
            "        ok = len(acks) >= self.w\n"
            "        return ok, acks[: self.w] if ok else acks\n\n"
            "    def deliver_hints(self, recovered_node: str) -> List[Tuple[str, str]]:\n"
            "        out = list(self.hints.pop(recovered_node, []))\n"
            "        return out\n"
        ),
    ),
    _mk_b5(
        "dist_crdt_aworset_add_wins",
        "distributed_systems",
        "medium",
        "Add-Wins Observed-Remove Set (AWORSet) Dot-Context CRDT",
        "Implement `AWORSet` storing active `(element -> set[dot])` pairs plus `observed_dots` causal context: `add(elem, dot)` records `dot`, `remove(elem)` deletes ONLY locally observed dots of `elem`, and `merge(other)` retains any `elem` dot still present on one replica and NOT already observed/removed in the other's causal context!",
        "AWORSet",
        "O(|dots|) merge and O(|dots|) space",
        ["distributed", "crdt", "aworset", "delta-crdt"],
        [
            "a = AWORSet(); b = AWORSet(); a.add('x', ('A', 1)); b.merge(a); a.remove('x'); b.add('x', ('B', 1)); a.merge(b); assert a.elements() == {'x'}",
            "a = AWORSet(); b = AWORSet(); a.add('x', ('A', 1)); b.merge(a); a.remove('x'); b.merge(a); assert b.elements() == set()",
            "a = AWORSet(); a.add('k', ('A', 1)); a.remove('k'); assert a.elements() == set()",
            "a = AWORSet(); b = AWORSet(); a.add('m', ('A', 1)); b.add('n', ('B', 1)); a.merge(b); assert a.elements() == {'m', 'n'}",
            "a = AWORSet(); a.remove('missing'); assert a.elements() == set()",
        ],
        (
            "1. Track `entries[elem] -> set[dot]` and `context -> set[dot]` across all seen dots.\n"
            "2. Add-Wins causal-context invariant: on `merge(other)`, a dot `d` survives iff `(d in self.entries[e] and d in other.entries[e])` OR `(d in self.entries[e] and d not in other.ctx)` OR `(d in other.entries[e] and d not in self.ctx)`! Concurrent `add` beats `remove` because the new dot is absent from the remover's context!\n"
            "3. Prune keys with zero surviving dots and union contexts.\n"
            "4. Complexity: O(|total_dots|) merge time and space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, Set, Tuple\n\n"
            "Dot = Tuple[str, int]\n\n\n"
            "class AWORSet:\n"
            '    """Add-Wins Observed-Remove Set CRDT using explicit dot causal contexts."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.entries: Dict[str, Set[Dot]] = defaultdict(set)\n"
            "        self.ctx: Set[Dot] = set()\n\n"
            "    def add(self, elem: str, dot: Dot) -> None:\n"
            "        self.entries[elem].add(dot)\n"
            "        self.ctx.add(dot)\n\n"
            "    def remove(self, elem: str) -> None:\n"
            "        self.entries.pop(elem, None)\n\n"
            "    def merge(self, other: 'AWORSet') -> None:\n"
            "        keys = set(self.entries.keys()) | set(other.entries.keys())\n"
            "        new_entries: Dict[str, Set[Dot]] = defaultdict(set)\n"
            "        for k in keys:\n"
            "            da = self.entries.get(k, set())\n"
            "            db = other.entries.get(k, set())\n"
            "            kept = (da & db) | (da - other.ctx) | (db - self.ctx)\n"
            "            if kept:\n"
            "                new_entries[k] = kept\n"
            "        self.entries = new_entries\n"
            "        self.ctx |= other.ctx\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return {k for k, ds in self.entries.items() if ds}\n"
        ),
    ),
    _mk_b5(
        "dist_raft_leader_lease_read",
        "distributed_systems",
        "easy",
        "Time-Bounded Leader Lease Read Window Guard Under Clock Skew Bound",
        "Implement `can_serve_lease_read(now_ms: int, quorum_hb_sent_ms: list[int], quorum: int, election_timeout_ms: int, max_clock_drift_ratio: float = 1.05) -> bool` verifying whether the `quorum`-th most recent successful heartbeat send timestamp `t_q` still guarantees follower election timers cannot expire before `now_ms * max_clock_drift_ratio` relative to `t_q` (`(now_ms - t_q) * max_clock_drift_ratio < election_timeout_ms`).",
        "can_serve_lease_read",
        "O(N log N) time and O(N) space",
        ["distributed", "raft", "leader-lease", "clock-drift"],
        [
            "assert can_serve_lease_read(1000, [950, 940, 800], 2, 200) is True",
            "assert can_serve_lease_read(1200, [1100, 950, 900], 2, 200) is False",
            "assert can_serve_lease_read(1000, [990], 2, 200) is False",
            "assert can_serve_lease_read(1191, [1000, 1000], 2, 200, 1.05) is False",
            "assert can_serve_lease_read(1100, [1000, 1000], 2, 200, 1.05) is True",
        ],
        (
            "1. Reject immediately if fewer than `quorum` followers acknowledged heartbeats.\n"
            "2. Lease safety invariant: sort acknowledgements descending and take the `quorum`-th latest start time `t_q`; only while `(now_ms - t_q) * max_clock_drift_ratio < election_timeout_ms` are at least `quorum` followers guaranteed NOT to have started an election (assuming bounded clock-rate drift)!\n"
            "3. Handle negative elapsed differences or exact boundary equality safely.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def can_serve_lease_read(\n"
            "    now_ms: int,\n"
            "    quorum_hb_sent_ms: List[int],\n"
            "    quorum: int,\n"
            "    election_timeout_ms: int,\n"
            "    max_clock_drift_ratio: float = 1.05,\n"
            ") -> bool:\n"
            '    """Check whether leader lease remains safe under bounded follower clock drift."""\n'
            "    if quorum <= 0 or len(quorum_hb_sent_ms) < quorum:\n"
            "        return False\n"
            "    t_q = sorted(quorum_hb_sent_ms, reverse=True)[quorum - 1]\n"
            "    elapsed = max(0, now_ms - t_q)\n"
            "    return (elapsed * max_clock_drift_ratio) < float(election_timeout_ms)\n"
        ),
    ),
    _mk_b5(
        "dist_consistent_shard_split_balance",
        "distributed_systems",
        "medium",
        "Hot-Key Range Shard Split Point Finder by Cumulative Traffic Weight",
        "Given sorted `(key, load)` samples inside a hot tablet and `target_parts >= 2`, find `(split_keys, part_loads)` splitting the sorted key sequence into `target_parts` non-empty ranges balancing load via greedy closest-to-`total/target_parts` prefix cuts (returning exact split boundary keys).",
        "find_shard_split_keys",
        "O(K) linear scan and O(P) space",
        ["distributed", "sharding", "range-split", "load-balancing"],
        [
            "splits, loads = find_shard_split_keys([('a', 10), ('b', 10), ('c', 80)], 2); assert splits == ['c'] and loads == [20, 80]",
            "splits, loads = find_shard_split_keys([('k1', 25), ('k2', 25), ('k3', 25), ('k4', 25)], 2); assert splits == ['k3'] and loads == [50, 50]",
            "assert find_shard_split_keys([('a', 10)], 2) == ([], [10])",
            "splits, loads = find_shard_split_keys([('a', 10), ('b', 20), ('c', 30), ('d', 40)], 3); assert len(splits) == 2 and sum(loads) == 100",
            "assert find_shard_split_keys([], 2) == ([], [])",
        ],
        (
            "1. Guard `len(samples) < target_parts` or `target_parts < 2` returning unsplit total load.\n"
            "2. Balanced-cut invariant: for cut `j = 1 .. target_parts - 1`, seek the index leaving at least `target_parts - j` keys on the right whose cumulative prefix sum minimizes `abs(cum - j * total / target_parts)`!\n"
            "3. Record `samples[cut][0]` as each split boundary key and accumulate exact `part_loads`.\n"
            "4. Complexity: O(K) time and O(P) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_shard_split_keys(\n"
            "    samples: List[Tuple[str, int]], target_parts: int\n"
            ") -> Tuple[List[str], List[int]]:\n"
            '    """Pick split boundary keys partitioning a hot tablet into balanced-load subranges."""\n'
            "    if not samples:\n"
            "        return [], []\n"
            "    n = len(samples)\n"
            "    if target_parts < 2 or n < target_parts:\n"
            "        return [], [sum(w for _, w in samples)]\n"
            "    pref = [0]\n"
            "    for _, w in samples:\n"
            "        pref.append(pref[-1] + w)\n"
            "    total = pref[-1]\n"
            "    splits: List[str] = []\n"
            "    loads: List[int] = []\n"
            "    prev = 0\n"
            "    for p in range(1, target_parts):\n"
            "        ideal = (total * p) / target_parts\n"
            "        hi = n - (target_parts - p)\n"
            "        best_i = prev + 1\n"
            "        best_err = abs(pref[best_i] - ideal)\n"
            "        for i in range(prev + 1, hi + 1):\n"
            "            err = abs(pref[i] - ideal)\n"
            "            if err < best_err:\n"
            "                best_err = err\n"
            "                best_i = i\n"
            "        splits.append(samples[best_i][0])\n"
            "        loads.append(pref[best_i] - pref[prev])\n"
            "        prev = best_i\n"
            "    loads.append(pref[n] - pref[prev])\n"
            "    return splits, loads\n"
        ),
    ),
    _mk_b5(
        "dist_raft_preemptive_snapshot_lag",
        "distributed_systems",
        "easy",
        "Raft Leader Log GC Safe Floor & Slow-Follower Snapshot Trigger Policy",
        "Given `leader_last_applied: int`, `compacted_idx: int`, `follower_match: dict[str, int]`, and `max_log_lag: int`, return `{'safe_gc_idx': int, 'need_snapshot': sorted_follower_ids, 'retained_entries': int}` where followers with `match_idx < compacted_idx` require `InstallSnapshot`, `safe_gc_idx = max(compacted_idx, leader_last_applied - max_log_lag)`, and `retained_entries = max(0, leader_last_applied - safe_gc_idx)`.",
        "plan_raft_log_gc",
        "O(F log F) time and O(F) space",
        ["distributed", "raft", "snapshot", "log-compaction"],
        [
            "res = plan_raft_log_gc(1000, 200, {'f1': 950, 'f2': 150, 'f3': 990}, 300); assert res == {'safe_gc_idx': 700, 'need_snapshot': ['f2'], 'retained_entries': 300}",
            "res = plan_raft_log_gc(100, 100, {'f1': 100}, 50); assert res == {'safe_gc_idx': 100, 'need_snapshot': [], 'retained_entries': 0}",
            "res = plan_raft_log_gc(500, 0, {'f1': 0, 'f2': 450}, 100); assert res['safe_gc_idx'] == 400 and res['need_snapshot'] == []",
            "assert plan_raft_log_gc(10, 0, {}, 50) == {'safe_gc_idx': 0, 'need_snapshot': [], 'retained_entries': 10}",
            "res = plan_raft_log_gc(50, 20, {'b': 19, 'a': 5}, 10); assert res['need_snapshot'] == ['a', 'b'] and res['safe_gc_idx'] == 40",
        ],
        (
            "1. Compute `safe_gc_idx = max(compacted_idx, leader_last_applied - max_log_lag)` preserving a trailing window of `max_log_lag` entries for fast transient-disconnect catchup.\n"
            "2. Snapshot-fallback invariant: any follower whose confirmed `match_idx < compacted_idx` has fallen behind the already-discarded prefix and MUST be dispatched an `InstallSnapshot` RPC rather than `AppendEntries`!\n"
            "3. Sort `need_snapshot` follower IDs deterministically.\n"
            "4. Complexity: O(F log F) time and O(F) space."
        ),
        (
            "from typing import Any, Dict\n\n\n"
            "def plan_raft_log_gc(\n"
            "    leader_last_applied: int,\n"
            "    compacted_idx: int,\n"
            "    follower_match: Dict[str, int],\n"
            "    max_log_lag: int,\n"
            ") -> Dict[str, Any]:\n"
            '    """Plan Raft log compaction floor and identify followers needing InstallSnapshot."""\n'
            "    safe_gc = max(compacted_idx, leader_last_applied - max(0, max_log_lag))\n"
            "    need_snap = sorted(fid for fid, m in follower_match.items() if m < compacted_idx)\n"
            "    retained = max(0, leader_last_applied - safe_gc)\n"
            "    return {'safe_gc_idx': safe_gc, 'need_snapshot': need_snap, 'retained_entries': retained}\n"
        ),
    ),
    _mk_b5(
        "dist_consistent_replication_rack_spread",
        "distributed_systems",
        "medium",
        "Rack-Aware Consistent Replica Placement Minimizing Correlated Failure Blast Radius",
        "Given `ring_candidates: list[tuple[str, str]]` of `(node_id, rack_id)` in consistent-hash clockwise order and replication factor `rf`, select `rf` distinct `node_id`s prioritizing distinct `rack_id`s first, falling back to remaining nodes in ring order ONLY if fewer than `rf` distinct racks exist.",
        "select_rack_aware_replicas",
        "O(C) single pass and O(C) space",
        ["distributed", "replication", "rack-awareness", "fault-domains"],
        [
            "assert select_rack_aware_replicas([('n1', 'r1'), ('n2', 'r1'), ('n3', 'r2'), ('n4', 'r3')], 3) == ['n1', 'n3', 'n4']",
            "assert select_rack_aware_replicas([('n1', 'r1'), ('n2', 'r1'), ('n3', 'r2')], 3) == ['n1', 'n3', 'n2']",
            "assert select_rack_aware_replicas([('n1', 'r1'), ('n1', 'r1'), ('n2', 'r1')], 2) == ['n1', 'n2']",
            "assert select_rack_aware_replicas([], 3) == []",
            "assert select_rack_aware_replicas([('n1', 'r1'), ('n2', 'r2')], 5) == ['n1', 'n2']",
        ],
        (
            "1. Pass 1 iterates `ring_candidates` adding the first unseen `node_id` from each unseen `rack_id` until `len == rf`.\n"
            "2. Failure-domain isolation invariant: deduplicate both `node_id` (across vnodes!) and `rack_id` in Pass 1 so correlated rack/AZ power failures cannot drop multiple replicas simultaneously, only tapping same-rack spares in Pass 2 if fewer than `rf` racks exist!\n"
            "3. Handle empty or oversized `rf` gracefully.\n"
            "4. Complexity: O(C) time and O(C) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def select_rack_aware_replicas(\n"
            "    ring_candidates: List[Tuple[str, str]], rf: int\n"
            ") -> List[str]:\n"
            '    """Pick up to rf distinct physical nodes maximizing distinct rack failure domains."""\n'
            "    if rf <= 0 or not ring_candidates:\n"
            "        return []\n"
            "    chosen: List[str] = []\n"
            "    used_nodes: Set[str] = set()\n"
            "    used_racks: Set[str] = set()\n"
            "    for node, rack in ring_candidates:\n"
            "        if node not in used_nodes and rack not in used_racks:\n"
            "            chosen.append(node)\n"
            "            used_nodes.add(node)\n"
            "            used_racks.add(rack)\n"
            "            if len(chosen) == rf:\n"
            "                return chosen\n"
            "    for node, _rack in ring_candidates:\n"
            "        if node not in used_nodes:\n"
            "            chosen.append(node)\n"
            "            used_nodes.add(node)\n"
            "            if len(chosen) == rf:\n"
            "                return chosen\n"
            "    return chosen\n"
        ),
    ),
    _mk_b5(
        "dist_adaptive_concurrency_vegas",
        "distributed_systems",
        "medium",
        "TCP-Vegas / Gradient2 Adaptive Concurrency Limit Controller",
        "Implement `adaptive_concurrency_step(limit: int, rtt_ms: float, min_rtt_ms: float, queue_low: float = 2.0, queue_high: float = 4.0, min_limit: int = 1, max_limit: int = 256) -> int` estimating queued requests `q = limit * (1.0 - min_rtt_ms / rtt_ms)` and stepping `limit + 1` if `q < queue_low`, `limit - 1` if `q > queue_high`, else unchanged, clamped to `[min_limit, max_limit]`.",
        "adaptive_concurrency_step",
        "O(1) time and O(1) space",
        ["distributed", "concurrency-limit", "tcp-vegas", "littles-law"],
        [
            "assert adaptive_concurrency_step(20, 10.0, 10.0) == 21",
            "assert adaptive_concurrency_step(20, 20.0, 10.0) == 19",
            "assert adaptive_concurrency_step(20, 11.5, 10.0) == 20",
            "assert adaptive_concurrency_step(1, 50.0, 5.0, queue_low=0.2, queue_high=0.5, min_limit=1) == 1",
            "assert adaptive_concurrency_step(256, 10.0, 10.0, max_limit=256) == 256",
        ],
        (
            "1. Guard `rtt_ms <= 0` or `min_rtt_ms <= 0` avoiding zero-division.\n"
            "2. Little's Law queue estimation invariant: `queue_size = limit * (1 - min_rtt / rtt)` measures excess inflight work backing up in server queues rather than raw latency spikes, incrementing slowly under light load (`q < queue_low`) and shedding gently when queued (`q > queue_high`)!\n"
            "3. Clamp adjusted limit to `[min_limit, max_limit]`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "def adaptive_concurrency_step(\n"
            "    limit: int,\n"
            "    rtt_ms: float,\n"
            "    min_rtt_ms: float,\n"
            "    queue_low: float = 2.0,\n"
            "    queue_high: float = 4.0,\n"
            "    min_limit: int = 1,\n"
            "    max_limit: int = 256,\n"
            ") -> int:\n"
            '    """Update Vegas-style concurrency limit via Little\'s Law queue depth estimate."""\n'
            "    if rtt_ms <= 0.0 or min_rtt_ms <= 0.0:\n"
            "        return max(min_limit, min(max_limit, limit))\n"
            "    ratio = min(1.0, min_rtt_ms / rtt_ms)\n"
            "    queued = limit * (1.0 - ratio)\n"
            "    if queued < queue_low:\n"
            "        nxt = limit + 1\n"
            "    elif queued > queue_high:\n"
            "        nxt = limit - 1\n"
            "    else:\n"
            "        nxt = limit\n"
            "    return max(min_limit, min(max_limit, nxt))\n"
        ),
    ),
    _mk_b5(
        "dist_outbox_cdc_idempotent_relay",
        "distributed_systems",
        "medium",
        "Transactional Outbox CDC Partition-Ordered Relay with Watermark Checkpoint",
        "Given outbox events `[(seq_id, partition_key, payload)]` and per-partition committed watermarks `acked: dict[str, int]`, implement `plan_outbox_relay(events, acked, max_per_partition=2)` skipping already-acked `seq_id <= acked.get(pk, 0)`, emitting up to `max_per_partition` strictly ascending events per partition, and returning `(dispatch_batch, updated_acked)`.",
        "plan_outbox_relay",
        "O(E log E) sort and O(E) space",
        ["distributed", "outbox", "cdc", "idempotency"],
        [
            "b, ack = plan_outbox_relay([(3, 'p1', 'c'), (1, 'p1', 'a'), (2, 'p1', 'b'), (1, 'p2', 'x')], {'p1': 1}, 2); assert b == [(2, 'p1', 'b'), (3, 'p1', 'c'), (1, 'p2', 'x')] and ack == {'p1': 3, 'p2': 1}",
            "b, ack = plan_outbox_relay([(5, 'p1', 'z')], {'p1': 5}, 2); assert b == [] and ack == {'p1': 5}",
            "assert plan_outbox_relay([], {'p1': 2}) == ([], {'p1': 2})",
            "b, ack = plan_outbox_relay([(10, 'u1', 'e1'), (11, 'u1', 'e2'), (12, 'u1', 'e3')], {}, 2); assert len(b) == 2 and ack['u1'] == 11",
            "b, ack = plan_outbox_relay([(2, 'b', 'y'), (1, 'a', 'x')], {}, 1); assert [x[1] for x in b] == ['a', 'b']",
        ],
        (
            "1. Group unacknowledged events `seq_id > acked.get(pk, 0)` by `partition_key` and sort each partition's stream ascending by `seq_id`.\n"
            "2. Per-partition causal ordering invariant: deduplicating already-acked sequences and capping each partition batch to `max_per_partition` preserves strict FIFO delivery per aggregate key while advancing watermarks monotonically!\n"
            "3. Emit batches in deterministic sorted partition order.\n"
            "4. Complexity: O(E log E) time and O(E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def plan_outbox_relay(\n"
            "    events: List[Tuple[int, str, str]],\n"
            "    acked: Dict[str, int],\n"
            "    max_per_partition: int = 2,\n"
            ") -> Tuple[List[Tuple[int, str, str]], Dict[str, int]]:\n"
            '    """Deduplicate and order transactional outbox CDC events per partition key."""\n'
            "    new_acked = dict(acked)\n"
            "    grouped: Dict[str, List[Tuple[int, str, str]]] = defaultdict(list)\n"
            "    for seq_id, pk, payload in events:\n"
            "        if seq_id > new_acked.get(pk, 0):\n"
            "            grouped[pk].append((seq_id, pk, payload))\n"
            "    batch: List[Tuple[int, str, str]] = []\n"
            "    for pk in sorted(grouped.keys()):\n"
            "        part_ev = sorted(grouped[pk], key=lambda x: x[0])[:max_per_partition]\n"
            "        batch.extend(part_ev)\n"
            "        if part_ev:\n"
            "            new_acked[pk] = part_ev[-1][0]\n"
            "    return batch, new_acked\n"
        ),
    ),
    _mk_b5(
        "dist_crdt_pn_counter_per_node",
        "distributed_systems",
        "easy",
        "State-Based PN-Counter CRDT with Elementwise-Max Merge",
        "Implement `PNCounter` tracking positive vector `P: dict[str, int]` and negative vector `N: dict[str, int]`: support `inc(node, delta)`, `dec(node, delta)`, `value() -> int` (`sum(P) - sum(N)`), and commutative/associative/idempotent `merge(other)` taking elementwise max over both maps.",
        "PNCounter",
        "O(R) replicas merge and O(R) space",
        ["distributed", "crdt", "pn-counter", "lattice"],
        [
            "a = PNCounter(); b = PNCounter(); a.inc('n1', 5); a.dec('n1', 2); b.inc('n2', 4); b.dec('n1', 3); a.merge(b); assert a.value() == 6",
            "a = PNCounter(); b = PNCounter(); a.inc('x', 7); b.merge(a); b.merge(a); assert b.value() == 7",
            "c = PNCounter(); assert c.value() == 0",
            "a = PNCounter(); b = PNCounter(); a.dec('n1', 10); b.inc('n1', 3); a.merge(b); assert a.value() == -7",
            "ok = False\ntry:\n    PNCounter().inc('n1', -1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Reject negative deltas in `inc`/`dec` (preserve grow-only monotonicity of `P` and `N`).\n"
            "2. Join-semilattice invariant: taking `max(self.P[r], other.P[r])` and `max(self.N[r], other.N[r])` makes `merge` commutative, associative, and idempotent across arbitrary duplicate gossip deliveries!\n"
            "3. Compute `sum(P.values()) - sum(N.values())` cleanly.\n"
            "4. Complexity: O(R) replicas time and O(R) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict\n\n\n"
            "class PNCounter:\n"
            '    """State-based Positive-Negative Counter CRDT with lattice elementwise-max merge."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.pos: Dict[str, int] = defaultdict(int)\n"
            "        self.neg: Dict[str, int] = defaultdict(int)\n\n"
            "    def inc(self, node: str, delta: int = 1) -> None:\n"
            "        if delta < 0:\n"
            "            raise ValueError('delta must be non-negative')\n"
            "        self.pos[node] += delta\n\n"
            "    def dec(self, node: str, delta: int = 1) -> None:\n"
            "        if delta < 0:\n"
            "            raise ValueError('delta must be non-negative')\n"
            "        self.neg[node] += delta\n\n"
            "    def merge(self, other: 'PNCounter') -> None:\n"
            "        for r, v in other.pos.items():\n"
            "            if v > self.pos[r]:\n"
            "                self.pos[r] = v\n"
            "        for r, v in other.neg.items():\n"
            "            if v > self.neg[r]:\n"
            "                self.neg[r] = v\n\n"
            "    def value(self) -> int:\n"
            "        return sum(self.pos.values()) - sum(self.neg.values())\n"
        ),
    ),
    _mk_b5(
        "dist_consistent_write_repair_digest",
        "distributed_systems",
        "medium",
        "Cassandra Digest-Read Mismatch Detector & Full-Data Read-Repair Selector",
        "Given coordinator full-read `(val, ts)` and peer digest replies `[(node_id, ts, sha256_hex)]`, verify whether all peers match the coordinator's digest; on mismatch or stale timestamp, return `(needs_full_repair, stale_or_divergent_nodes_sorted)`.",
        "check_digest_read_repair",
        "O(R) peer check and O(R) space",
        ["distributed", "cassandra", "read-repair", "digest"],
        [
            "import hashlib\nd = hashlib.sha256(b'hello').hexdigest()\nassert check_digest_read_repair('hello', 10, [('n2', 10, d), ('n3', 9, 'old')]) == (True, ['n3'])",
            "import hashlib\nd = hashlib.sha256(b'hello').hexdigest()\nassert check_digest_read_repair('hello', 10, [('n2', 10, d)]) == (False, [])",
            "import hashlib\nd = hashlib.sha256(b'hello').hexdigest()\nassert check_digest_read_repair('hello', 10, [('n2', 12, 'newer')]) == (True, ['n2'])",
            "assert check_digest_read_repair('', 0, []) == (False, [])",
            "import hashlib\nd = hashlib.sha256(b'v').hexdigest()\nassert check_digest_read_repair('v', 5, [('b', 5, 'bad'), ('a', 4, d)]) == (True, ['a', 'b'])",
        ],
        (
            "1. Compute authoritative coordinator SHA-256 hex digest of `val.encode('utf-8')`.\n"
            "2. Digest-read invariant: a peer requires full read-repair iff `peer_ts != coord_ts` OR `peer_digest != coord_digest` (covering both stale timestamps and silent data corruption / split-brain tie hashes)!\n"
            "3. Sort offending peer IDs deterministically.\n"
            "4. Complexity: O(|peers|) time and O(|peers|) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def check_digest_read_repair(\n"
            "    coord_val: str,\n"
            "    coord_ts: int,\n"
            "    peer_digests: List[Tuple[str, int, str]],\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Detect stale or divergent replica digests needing full-data read repair."""\n'
            "    coord_dig = hashlib.sha256(coord_val.encode('utf-8')).hexdigest()\n"
            "    bad = sorted(nid for nid, ts, dig in peer_digests if ts != coord_ts or dig != coord_dig)\n"
            "    return (len(bad) > 0), bad\n"
        ),
    ),
    _mk_b5(
        "dist_raft_heartbeat_adaptive_batch",
        "distributed_systems",
        "easy",
        "Pipelined Log-Batch Byte-Cap & Entry-Cap Framer for Network MTU Limits",
        "Given pending WAL entries `[(idx, term, payload_bytes_len)]`, `max_entries`, and `max_bytes`, slice the next contiguous batch from index `0` respecting BOTH caps while always admitting at least 1 oversized entry if `entries` is non-empty so replication never stalls.",
        "frame_replication_batch",
        "O(B) prefix scan and O(B) space",
        ["distributed", "raft", "batching", "mtu"],
        [
            "assert frame_replication_batch([(1, 1, 40), (2, 1, 40), (3, 1, 40)], 5, 90) == ([(1, 1, 40), (2, 1, 40)], 80)",
            "assert frame_replication_batch([(1, 1, 500), (2, 1, 10)], 5, 100) == ([(1, 1, 500)], 500)",
            "assert frame_replication_batch([], 5, 100) == ([], 0)",
            "assert frame_replication_batch([(1, 1, 10), (2, 1, 10), (3, 1, 10)], 2, 1000) == ([(1, 1, 10), (2, 1, 10)], 20)",
            "assert frame_replication_batch([(1, 1, 10)], 0, 100) == ([], 0)",
        ],
        (
            "1. Guard empty input or non-positive `max_entries` returning `([], 0)`.\n"
            "2. Head-of-line progress invariant: stop before adding an entry that would exceed `max_entries` or `max_bytes` ONLY when `batch` already holds at least one entry, guaranteeing single jumbo entries still make forward progress!\n"
            "3. Accumulate exact total payload bytes.\n"
            "4. Complexity: O(|batch|) time and O(|batch|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def frame_replication_batch(\n"
            "    pending: List[Tuple[int, int, int]],\n"
            "    max_entries: int,\n"
            "    max_bytes: int,\n"
            ") -> Tuple[List[Tuple[int, int, int]], int]:\n"
            '    """Frame bounded WAL replication batch without stalling on single oversized entries."""\n'
            "    if not pending or max_entries <= 0:\n"
            "        return [], 0\n"
            "    batch: List[Tuple[int, int, int]] = []\n"
            "    total_bytes = 0\n"
            "    for item in pending:\n"
            "        if len(batch) >= max_entries:\n"
            "            break\n"
            "        if batch and total_bytes + item[2] > max_bytes:\n"
            "            break\n"
            "        batch.append(item)\n"
            "        total_bytes += item[2]\n"
            "    return batch, total_bytes\n"
        ),
    ),

    # ==================== STORAGE ENGINES & SQLITE3 (19) ====================
    _mk_b5(
        "sql_sqlite_trigger_state_guard",
        "sqlite_data",
        "medium",
        "SQLite3 BEFORE UPDATE Trigger Enforcing Monotonic Order-Status Transitions",
        "In an in-memory SQLite3 DB, create table `orders(id INT PRIMARY KEY, status TEXT)` and a `BEFORE UPDATE OF status ON orders` trigger permitting ONLY `'pending'->'paid'`, `'paid'->'shipped'`, `'pending'->'cancelled'`, and `'paid'->'cancelled'`, raising `ABORT` (`sqlite3.IntegrityError`) on backward/illegal jumps (e.g. `'shipped'->'paid'`). Return `(ok_status, rejected_flag)` after running transition probes.",
        "run_sqlite_order_fsm",
        "O(T) SQLite statements and O(1) space",
        ["sqlite3", "trigger", "state-machine", "constraints"],
        [
            "assert run_sqlite_order_fsm('pending', ['paid', 'shipped'], 'paid') == ('shipped', True)",
            "assert run_sqlite_order_fsm('pending', ['cancelled'], 'shipped') == ('cancelled', True)",
            "assert run_sqlite_order_fsm('paid', ['shipped'], 'cancelled') == ('shipped', True)",
            "assert run_sqlite_order_fsm('pending', ['paid', 'cancelled'], 'shipped') == ('cancelled', True)",
            "assert run_sqlite_order_fsm('pending', [], 'shipped') == ('pending', True)",
        ],
        (
            "1. Create `orders` table and attach `BEFORE UPDATE OF status ON orders WHEN NOT (...)` firing `RAISE(ABORT, 'invalid state transition')`.\n"
            "2. Database-enforced invariant: encapsulating FSM rules inside SQLite triggers prevents out-of-band scripts or concurrent updates from forging invalid transitions like `'shipped' -> 'cancelled'`!\n"
            "3. Execute valid `transitions` sequence, then attempt `illegal_next` expecting `sqlite3.IntegrityError`.\n"
            "4. Complexity: O(|transitions|) time and O(1) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def run_sqlite_order_fsm(\n"
            "    initial_status: str, valid_steps: List[str], illegal_next: str\n"
            ") -> Tuple[str, bool]:\n"
            '    """Enforce monotonic order state transitions via SQLite3 BEFORE UPDATE RAISE(ABORT) trigger."""\n'
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute('CREATE TABLE orders (id INTEGER PRIMARY KEY, status TEXT NOT NULL)')\n"
            "    con.execute(\n"
            "        '''CREATE TRIGGER trg_order_fsm BEFORE UPDATE OF status ON orders\n"
            "        WHEN OLD.status != NEW.status AND NOT (\n"
            "            (OLD.status = 'pending' AND NEW.status IN ('paid', 'cancelled'))\n"
            "            OR (OLD.status = 'paid' AND NEW.status IN ('shipped', 'cancelled'))\n"
            "        )\n"
            "        BEGIN\n"
            "            SELECT RAISE(ABORT, 'illegal status transition');\n"
            "        END;'''\n"
            "    )\n"
            "    con.execute('INSERT INTO orders VALUES (1, ?)', (initial_status,))\n"
            "    for st in valid_steps:\n"
            "        con.execute('UPDATE orders SET status = ? WHERE id = 1', (st,))\n"
            "    rejected = False\n"
            "    try:\n"
            "        con.execute('UPDATE orders SET status = ? WHERE id = 1', (illegal_next,))\n"
            "    except sqlite3.IntegrityError:\n"
            "        rejected = True\n"
            "    cur = con.execute('SELECT status FROM orders WHERE id = 1').fetchone()[0]\n"
            "    con.close()\n"
            "    return str(cur), rejected\n"
        ),
    ),
    _mk_b5(
        "sql_sqlite_fts5_boolean_not_rank",
        "sqlite_data",
        "medium",
        "SQLite3 FTS5 Porter-Stemmed Search with Prefix & `NOT` Exclusion Ranking",
        "Load `docs(doc_id UNINDEXED, title, body)` into a SQLite3 FTS5 virtual table using `tokenize='porter unicode61'`, run boolean query `fts_query` (supporting `AND`, `OR`, `NOT`, `prefix*`), and return `[(doc_id, round(bm25(docs), 4))]` sorted by ascending FTS5 `bm25(docs)` (best match first) then `doc_id`.",
        "search_fts5_ranked",
        "O(M log M) FTS5 inverted-index probe",
        ["sqlite3", "fts5", "bm25", "porter"],
        [
            "rows = search_fts5_ranked([(1, 'Raft Consensus', 'leader election quorum'), (2, 'Paxos Notes', 'quorum agreement no leader'), (3, 'Raft Snapshots', 'compaction and quorum')], 'raft* NOT snapshot*'); assert [r[0] for r in rows] == [1]",
            "rows = search_fts5_ranked([(1, 'Python Async', 'running tasks'), (2, 'Rust Async', 'runs futures')], 'run'); assert {r[0] for r in rows} == {1, 2}",
            "assert search_fts5_ranked([(1, 'Hello', 'world')], 'missing') == []",
            "assert search_fts5_ranked([], 'raft') == []",
            "rows = search_fts5_ranked([(2, 'B', 'raft raft'), (1, 'A', 'raft')], 'raft'); assert len(rows) == 2 and rows[0][1] <= rows[1][1]",
        ],
        (
            "1. Create FTS5 virtual table with `doc_id UNINDEXED` and `tokenize='porter unicode61'` so inflections like `running`/`runs` match `run`!\n"
            "2. BM25 ordering invariant: SQLite FTS5 `bm25()` returns negative relevance scores (more negative = stronger match), so `ORDER BY rank, CAST(doc_id AS INTEGER)` ranks best matches first deterministically!\n"
            "3. Guard empty query strings cleanly.\n"
            "4. Complexity: O(postings + M log M) time."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def search_fts5_ranked(\n"
            "    docs: List[Tuple[int, str, str]], fts_query: str\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Index documents in FTS5 with Porter stemming and return BM25-ranked (doc_id, score)."""\n'
            "    if not docs or not fts_query.strip():\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute(\"CREATE VIRTUAL TABLE docs USING fts5(doc_id UNINDEXED, title, body, tokenize='porter unicode61')\")\n"
            "    con.executemany('INSERT INTO docs(doc_id, title, body) VALUES (?, ?, ?)', docs)\n"
            "    rows = con.execute(\n"
            "        'SELECT CAST(doc_id AS INTEGER), ROUND(bm25(docs), 4) FROM docs WHERE docs MATCH ? ORDER BY bm25(docs), CAST(doc_id AS INTEGER)',\n"
            "        (fts_query,),\n"
            "    ).fetchall()\n"
            "    con.close()\n"
            "    return [(int(r[0]), float(r[1])) for r in rows]\n"
        ),
    ),
    _mk_b5(
        "sql_sqlite_json_each_nested_metrics",
        "sqlite_data",
        "medium",
        "SQLite3 JSON1 `json_each` Nested Event Payload Aggregation & Type Audit",
        "Insert JSON event strings `records: list[str]` (each `{'user': str, 'tags': list[str], 'cost': float}`) into SQLite3 `events(id INT, payload TEXT)` and execute a single SQL query using `json_extract` + `json_each(payload, '$.tags')` returning `[(tag, event_count, round(total_cost, 2))]` ordered by `(-event_count, tag)`.",
        "aggregate_sqlite_json_tags",
        "O(T log T) SQLite JSON1 aggregation",
        ["sqlite3", "json1", "json_each", "analytics"],
        [
            "recs = ['{\"user\":\"a\",\"tags\":[\"ml\",\"gpu\"],\"cost\":1.5}', '{\"user\":\"b\",\"tags\":[\"ml\"],\"cost\":2.5}']; assert aggregate_sqlite_json_tags(recs) == [('ml', 2, 4.0), ('gpu', 1, 1.5)]",
            "recs = ['{\"user\":\"a\",\"tags\":[],\"cost\":9.0}']; assert aggregate_sqlite_json_tags(recs) == []",
            "assert aggregate_sqlite_json_tags([]) == []",
            "recs = ['{\"user\":\"a\",\"tags\":[\"b\",\"a\"],\"cost\":1.0}']; assert aggregate_sqlite_json_tags(recs) == [('a', 1, 1.0), ('b', 1, 1.0)]",
            "recs = ['{\"user\":\"a\",\"tags\":[\"x\",\"x\"],\"cost\":2.0}']; assert aggregate_sqlite_json_tags(recs) == [('x', 1, 2.0)]",
        ],
        (
            "1. Store JSON payloads in `events` and unnest `$.tags` via `CROSS JOIN json_each(events.payload, '$.tags')`.\n"
            "2. Duplicate-tag safety invariant: using `COUNT(DISTINCT events.id)` and deduplicating `(events.id, tag)` in a CTE ensures an event repeating tag `'x'` twice is counted once rather than double-charging `cost`!\n"
            "3. Sort by descending count then ascending tag name.\n"
            "4. Complexity: O(total_tags log total_tags) time."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def aggregate_sqlite_json_tags(records: List[str]) -> List[Tuple[str, int, float]]:\n"
            '    """Unnest JSON arrays via SQLite json_each and roll up distinct event counts and costs."""\n'
            "    if not records:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute('CREATE TABLE events (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)')\n"
            "    con.executemany('INSERT INTO events(id, payload) VALUES (?, ?)', [(i + 1, r) for i, r in enumerate(records)])\n"
            "    rows = con.execute(\n"
            "        '''WITH dedup AS (\n"
            "            SELECT DISTINCT e.id AS eid,\n"
            "                   CAST(j.value AS TEXT) AS tag,\n"
            "                   CAST(json_extract(e.payload, '$.cost') AS REAL) AS cost\n"
            "            FROM events e, json_each(e.payload, '$.tags') j\n"
            "        )\n"
            "        SELECT tag, COUNT(*), ROUND(SUM(cost), 2)\n"
            "        FROM dedup\n"
            "        GROUP BY tag\n"
            "        ORDER BY COUNT(*) DESC, tag ASC;'''\n"
            "    ).fetchall()\n"
            "    con.close()\n"
            "    return [(str(t), int(c), float(s)) for t, c, s in rows]\n"
        ),
    ),
    _mk_b5(
        "sql_sqlite_explain_covering_vs_scan",
        "sqlite_data",
        "medium",
        "SQLite3 EXPLAIN QUERY PLAN Covering-Index vs Table-Scan Auditor",
        "Create SQLite3 table `metrics(tenant TEXT, ts INT, latency REAL)` with `CREATE INDEX idx_tenant_ts_lat ON metrics(tenant, ts, latency)` (populate synthetic rows and run `ANALYZE`), then run `EXPLAIN QUERY PLAN` for a covering range query AND an unindexed `latency > ?` scan returning `(covering_detail, fullscan_detail, has_covering_idx)`.",
        "audit_sqlite_covering_plan",
        "O(N) setup + O(1) query-plan check",
        ["sqlite3", "explain-query-plan", "covering-index", "tuning"],
        [
            "cov, scan, ok = audit_sqlite_covering_plan(50); assert ok is True and 'COVERING INDEX' in cov.upper() and 'SCAN' in scan.upper()",
            "cov, scan, ok = audit_sqlite_covering_plan(0); assert ok is True and 'IDX_TENANT_TS_LAT' in cov.upper()",
            "cov, scan, ok = audit_sqlite_covering_plan(10); assert 'USING INDEX' not in scan.upper() or 'COVERING' not in scan.upper()",
            "cov, scan, ok = audit_sqlite_covering_plan(25); assert isinstance(cov, str) and isinstance(scan, str) and ok",
            "cov, scan, ok = audit_sqlite_covering_plan(5); assert 'METRICS' in scan.upper()",
        ],
        (
            "1. Create `metrics(tenant, ts, latency)` and composite covering index `(tenant, ts, latency)` containing every column touched by `SELECT SUM(latency) FROM metrics WHERE tenant = ? AND ts >= ?`.\n"
            "2. Covering-index invariant: when all `WHERE` + `SELECT` columns reside in `(tenant, ts, latency)` with equality on leading column `tenant`, SQLite skips heap table lookups entirely and reports `SEARCH metrics USING COVERING INDEX idx_tenant_ts_lat`!\n"
            "3. Compare against unindexed `WHERE latency > ?` yielding `SCAN metrics`.\n"
            "4. Complexity: O(N) setup and O(1) planner inspection."
        ),
        (
            "import sqlite3\n"
            "from typing import Tuple\n\n\n"
            "def audit_sqlite_covering_plan(n_rows: int) -> Tuple[str, str, bool]:\n"
            '    """Verify SQLite EXPLAIN QUERY PLAN covering index usage vs full table scan."""\n'
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute('CREATE TABLE metrics (tenant TEXT, ts INTEGER, latency REAL)')\n"
            "    con.execute('CREATE INDEX idx_tenant_ts_lat ON metrics(tenant, ts, latency)')\n"
            "    if n_rows > 0:\n"
            "        con.executemany(\n"
            "            'INSERT INTO metrics VALUES (?, ?, ?)',\n"
            "            [(f't{i % 3}', i * 10, float(i)) for i in range(n_rows)],\n"
            "        )\n"
            "    con.execute('ANALYZE')\n"
            "    cov_rows = con.execute(\n"
            "        'EXPLAIN QUERY PLAN SELECT SUM(latency) FROM metrics WHERE tenant = ? AND ts >= ?',\n"
            "        ('t0', 10),\n"
            "    ).fetchall()\n"
            "    scan_rows = con.execute(\n"
            "        'EXPLAIN QUERY PLAN SELECT tenant, ts FROM metrics WHERE latency > ?',\n"
            "        (5.0,),\n"
            "    ).fetchall()\n"
            "    con.close()\n"
            "    cov_txt = ' | '.join(str(r[-1]) for r in cov_rows)\n"
            "    scan_txt = ' | '.join(str(r[-1]) for r in scan_rows)\n"
            "    has_cov = 'COVERING INDEX' in cov_txt.upper() and 'IDX_TENANT_TS_LAT' in cov_txt.upper()\n"
            "    return cov_txt, scan_txt, has_cov\n"
        ),
    ),
    _mk_b5(
        "sql_sqlite_recursive_bom_parts",
        "sqlite_data",
        "medium",
        "SQLite3 Recursive CTE Bill-of-Materials (BOM) Multi-Level Quantity Explosion",
        "Given BOM edges `[(parent, child, qty)]` and `root_part: str`, load into SQLite3 and compute total required quantity of every descendant leaf/sub-part via `WITH RECURSIVE`, summing across diamond paths (`ORDER BY part`). Return `[(part, total_qty)]` excluding `root_part` itself.",
        "explode_bom_sqlite",
        "O(E * depth) CTE expansion",
        ["sqlite3", "recursive-cte", "bom", "dag"],
        [
            "assert explode_bom_sqlite([('bike', 'wheel', 2), ('wheel', 'spoke', 20), ('bike', 'frame', 1), ('frame', 'bolt', 4), ('wheel', 'bolt', 2)], 'bike') == [('bolt', 8), ('frame', 1), ('spoke', 40), ('wheel', 2)]",
            "assert explode_bom_sqlite([('a', 'b', 3)], 'z') == []",
            "assert explode_bom_sqlite([], 'bike') == []",
            "assert explode_bom_sqlite([('a', 'b', 2), ('a', 'c', 5)], 'a') == [('b', 2), ('c', 5)]",
            "assert explode_bom_sqlite([('r', 'x', 2), ('r', 'y', 3), ('x', 'z', 4), ('y', 'z', 5)], 'r') == [('x', 2), ('y', 3), ('z', 23)]",
        ],
        (
            "1. Seed recursive CTE from `SELECT child, qty FROM bom WHERE parent = ?`.\n"
            "2. Diamond-DAG multiplication invariant: recursive term multiplies `parent_total * edge.qty` along EVERY distinct assembly path, and the outer `GROUP BY part` sums parallel path contributions cleanly without double-counting in `UNION ALL`!\n"
            "3. Guard missing root parts cleanly.\n"
            "4. Complexity: O(paths) CTE expansion time."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def explode_bom_sqlite(\n"
            "    edges: List[Tuple[str, str, int]], root_part: str\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Explode Bill-of-Materials DAG quantities across diamond paths via SQLite recursive CTE."""\n'
            "    if not edges:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute('CREATE TABLE bom (parent TEXT, child TEXT, qty INTEGER)')\n"
            "    con.executemany('INSERT INTO bom VALUES (?, ?, ?)', edges)\n"
            "    rows = con.execute(\n"
            "        '''WITH RECURSIVE tree(part, mul) AS (\n"
            "            SELECT child, qty FROM bom WHERE parent = ?\n"
            "            UNION ALL\n"
            "            SELECT b.child, t.mul * b.qty\n"
            "            FROM tree t JOIN bom b ON b.parent = t.part\n"
            "        )\n"
            "        SELECT part, SUM(mul) FROM tree GROUP BY part ORDER BY part ASC;''',\n"
            "        (root_part,),\n"
            "    ).fetchall()\n"
            "    con.close()\n"
            "    return [(str(p), int(q)) for p, q in rows]\n"
        ),
    ),
    _mk_b5(
        "sql_sqlite_upsert_rate_quota_ledger",
        "sqlite_data",
        "easy",
        "SQLite3 Atomic UPSERT (`ON CONFLICT DO UPDATE`) Quota & Remaining Credit Ledger",
        "In SQLite3 table `quotas(user TEXT PRIMARY KEY, used INT, cap INT)`, apply batch `requests: list[tuple[str, int, int]]` of `(user, req_units, default_cap)` via `INSERT ... ON CONFLICT(user) DO UPDATE SET used = CASE WHEN quotas.used + excluded.used <= quotas.cap THEN quotas.used + excluded.used ELSE quotas.used END`, returning sorted `[(user, used, cap)]`.",
        "apply_sqlite_upsert_quotas",
        "O(R log U) SQLite UPSERT batch",
        ["sqlite3", "upsert", "on-conflict", "quota"],
        [
            "assert apply_sqlite_upsert_quotas([('u1', 4, 10), ('u1', 5, 10), ('u1', 3, 10), ('u2', 12, 10)]) == [('u1', 9, 10), ('u2', 0, 10)]",
            "assert apply_sqlite_upsert_quotas([('a', 10, 10)]) == [('a', 10, 10)]",
            "assert apply_sqlite_upsert_quotas([]) == []",
            "assert apply_sqlite_upsert_quotas([('b', 2, 5), ('a', 3, 5), ('b', 3, 5)]) == [('a', 3, 5), ('b', 5, 5)]",
            "assert apply_sqlite_upsert_quotas([('x', 0, 5)]) == [('x', 0, 5)]",
        ],
        (
            "1. Guard first-insert overdraft using `CASE WHEN ? <= ? THEN ? ELSE 0 END` so a single initial oversized request records `used=0` rather than breaching `cap`.\n"
            "2. Atomic UPSERT invariant: `ON CONFLICT(user) DO UPDATE` inspects `quotas.used + excluded.used <= quotas.cap` (where `excluded.used` carries the raw `req_units`!) inside one statement, avoiding read-modify-write races!\n"
            "3. Return rows ordered by `user`.\n"
            "4. Complexity: O(R log U) time."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def apply_sqlite_upsert_quotas(\n"
            "    requests: List[Tuple[str, int, int]]\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Enforce per-user quota caps atomically in SQLite3 via ON CONFLICT DO UPDATE."""\n'
            "    if not requests:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute('CREATE TABLE quotas (user TEXT PRIMARY KEY, used INTEGER NOT NULL, cap INTEGER NOT NULL)')\n"
            "    for user, amt, cap in requests:\n"
            "        init_used = amt if amt <= cap else 0\n"
            "        con.execute(\n"
            "            '''INSERT INTO quotas(user, used, cap) VALUES (?, ?, ?)\n"
            "            ON CONFLICT(user) DO UPDATE SET\n"
            "                used = CASE WHEN quotas.used + ? <= quotas.cap THEN quotas.used + ? ELSE quotas.used END;''',\n"
            "            (user, init_used, cap, amt, amt),\n"
            "        )\n"
            "    rows = con.execute('SELECT user, used, cap FROM quotas ORDER BY user ASC').fetchall()\n"
            "    con.close()\n"
            "    return [(str(u), int(us), int(c)) for u, us, c in rows]\n"
        ),
    ),
    _mk_b5(
        "sql_sqlite_window_session_islands",
        "sqlite_data",
        "medium",
        "SQLite3 Window `LAG` + Running `SUM` User Sessionization (30-Min Inactivity Gap)",
        "Load `(user_id, ts_sec)` clicks into SQLite3 and group per-user events into sessions splitting whenever `ts_sec - prev_ts > gap_sec`, returning `[(user_id, session_idx, start_ts, end_ts, event_count)]` sorted by `(user_id, session_idx)`.",
        "sessionize_clicks_sqlite",
        "O(N log N) SQLite window sort",
        ["sqlite3", "window-functions", "lag", "sessionization"],
        [
            "assert sessionize_clicks_sqlite([('u1', 0), ('u1', 100), ('u1', 2000), ('u1', 2100)], 1800) == [('u1', 1, 0, 100, 2), ('u1', 2, 2000, 2100, 2)]",
            "assert sessionize_clicks_sqlite([('a', 10)], 60) == [('a', 1, 10, 10, 1)]",
            "assert sessionize_clicks_sqlite([], 60) == []",
            "assert sessionize_clicks_sqlite([('u', 0), ('u', 60), ('u', 120)], 60) == [('u', 1, 0, 120, 3)]",
            "assert sessionize_clicks_sqlite([('b', 5), ('a', 10), ('a', 200)], 50) == [('a', 1, 10, 10, 1), ('a', 2, 200, 200, 1), ('b', 1, 5, 5, 1)]",
        ],
        (
            "1. Compute `prev_ts = LAG(ts) OVER (PARTITION BY uid ORDER BY ts)` in CTE 1.\n"
            "2. Gap-to-session-ID invariant: flag `is_new = CASE WHEN prev_ts IS NULL OR ts - prev_ts > ? THEN 1 ELSE 0 END`, then take cumulative `SUM(is_new) OVER (PARTITION BY uid ORDER BY ts ROWS UNBOUNDED PRECEDING)` as 1-indexed `session_idx` before aggregating `MIN(ts)`, `MAX(ts)`, `COUNT(*)`!\n"
            "3. Handle exact `gap_sec` boundary (`>` splits, `<=` merges).\n"
            "4. Complexity: O(N log N) time."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sessionize_clicks_sqlite(\n"
            "    clicks: List[Tuple[str, int]], gap_sec: int\n"
            ") -> List[Tuple[str, int, int, int, int]]:\n"
            '    """Assign 1-based user session IDs via LAG + cumulative SUM window in SQLite3."""\n'
            "    if not clicks:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute('CREATE TABLE clicks (uid TEXT, ts INTEGER)')\n"
            "    con.executemany('INSERT INTO clicks VALUES (?, ?)', clicks)\n"
            "    rows = con.execute(\n"
            "        '''WITH lagged AS (\n"
            "            SELECT uid, ts,\n"
            "                   LAG(ts) OVER (PARTITION BY uid ORDER BY ts) AS prev_ts\n"
            "            FROM clicks\n"
            "        ),\n"
            "        flagged AS (\n"
            "            SELECT uid, ts,\n"
            "                   SUM(CASE WHEN prev_ts IS NULL OR ts - prev_ts > ? THEN 1 ELSE 0 END)\n"
            "                   OVER (PARTITION BY uid ORDER BY ts ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS sid\n"
            "            FROM lagged\n"
            "        )\n"
            "        SELECT uid, sid, MIN(ts), MAX(ts), COUNT(*)\n"
            "        FROM flagged\n"
            "        GROUP BY uid, sid\n"
            "        ORDER BY uid ASC, sid ASC;''',\n"
            "        (gap_sec,),\n"
            "    ).fetchall()\n"
            "    con.close()\n"
            "    return [(str(u), int(s), int(st), int(en), int(c)) for u, s, st, en, c in rows]\n"
        ),
    ),
    _mk_b5(
        "db_bptree_delete_redistribute",
        "storage_engines",
        "hard",
        "B+Tree Leaf Node Deletion with Right-Sibling Borrow & Coalesce Merge",
        "Given sorted leaf key lists `leaves: list[list[int]]`, minimum fill `min_keys`, and target key `del_k`, remove `del_k` from its leaf: if that leaf drops below `min_keys`, borrow the first key from its right sibling if the right sibling has `> min_keys`, else borrow the last from left sibling if `> min_keys`, else coalesce with right (or left) sibling! Return `(found, updated_leaves)`.",
        "bptree_leaf_delete",
        "O(L * B) leaf search/shift and O(L * B) space",
        ["storage", "bplustree", "deletion", "merge-borrow"],
        [
            "assert bptree_leaf_delete([[1, 2], [4, 5, 6]], 2, 1) == (True, [[2, 4], [5, 6]])",
            "assert bptree_leaf_delete([[1, 2], [4, 5]], 2, 1) == (True, [[2, 4, 5]])",
            "assert bptree_leaf_delete([[1, 2, 3], [5, 6]], 2, 5) == (True, [[1, 2], [3, 6]])",
            "assert bptree_leaf_delete([[1, 2], [4, 5]], 2, 99) == (False, [[1, 2], [4, 5]])",
            "assert bptree_leaf_delete([[1]], 2, 1) == (True, [])",
        ],
        (
            "1. Locate the leaf containing `del_k`; if absent return `(False, deep copy)`.\n"
            "2. B+Tree underflow invariant: only rebalance when `len(leaves) > 1` and `len(leaf) < min_keys`; check right sibling spare (`> min_keys`) -> move `right[0]`, else left sibling spare -> move `left[-1]`, else merge `leaf` into its right (or left) neighbor to restore `>= min_keys` occupancy!\n"
            "3. Prune empty single-leaf root cleanly.\n"
            "4. Complexity: O(total keys) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bptree_leaf_delete(\n"
            "    leaves: List[List[int]], min_keys: int, del_k: int\n"
            ") -> Tuple[bool, List[List[int]]]:\n"
            '    """Delete key from B+Tree leaves with borrow-or-coalesce underflow rebalancing."""\n'
            "    out = [list(lf) for lf in leaves]\n"
            "    idx = next((i for i, lf in enumerate(out) if del_k in lf), -1)\n"
            "    if idx < 0:\n"
            "        return False, out\n"
            "    out[idx].remove(del_k)\n"
            "    if len(out) == 1:\n"
            "        return True, (out if out[0] else [])\n"
            "    if len(out[idx]) < min_keys:\n"
            "        if idx + 1 < len(out) and len(out[idx + 1]) > min_keys:\n"
            "            out[idx].append(out[idx + 1].pop(0))\n"
            "        elif idx - 1 >= 0 and len(out[idx - 1]) > min_keys:\n"
            "            out[idx].insert(0, out[idx - 1].pop())\n"
            "        elif idx + 1 < len(out):\n"
            "            out[idx].extend(out[idx + 1])\n"
            "            out.pop(idx + 1)\n"
            "        elif idx - 1 >= 0:\n"
            "            out[idx - 1].extend(out[idx])\n"
            "            out.pop(idx)\n"
            "    return True, out\n"
        ),
    ),
    _mk_b5(
        "db_lsm_leveled_compaction_picker",
        "storage_engines",
        "medium",
        "RocksDB Leveled LSM-Tree Overlap SSTable Compaction Set Selector",
        "Given Level-L SSTables `[(sst_id, min_k, max_k, size_mb)]`, Level-(L+1) SSTables `[(sst_id, min_k, max_k, size_mb)]`, and `level_l_budget_mb`, if total Level-L size `> budget`, pick the smallest-key Level-L SSTable `s` AND all Level-(L+1) SSTables whose `[min_k, max_k]` overlaps `[s.min_k, s.max_k]`, returning `(trigger_needed, l_picked_ids, l1_overlap_ids)`.",
        "pick_leveled_compaction",
        "O(N) overlap scan and O(N) space",
        ["storage", "lsm-tree", "rocksdb", "compaction"],
        [
            "assert pick_leveled_compaction([('L1', 'a', 'd', 60), ('L2', 'e', 'h', 50)], [('B1', 'b', 'c', 80), ('B2', 'd', 'f', 80), ('B3', 'x', 'z', 80)], 100) == (True, ['L1'], ['B1', 'B2'])",
            "assert pick_leveled_compaction([('L1', 'a', 'c', 40)], [('B1', 'a', 'c', 80)], 100) == (False, [], [])",
            "assert pick_leveled_compaction([], [], 10) == (False, [], [])",
            "assert pick_leveled_compaction([('L1', 'm', 'z', 120)], [('B1', 'a', 'l', 50)], 100) == (True, ['L1'], [])",
            "assert pick_leveled_compaction([('L2', 'e', 'g', 70), ('L1', 'a', 'c', 60)], [('B1', 'c', 'd', 50)], 100) == (True, ['L1'], ['B1'])",
        ],
        (
            "1. Sum Level-L bytes and exit early if `total <= budget_mb`.\n"
            "2. Key-range overlap invariant: select the minimum-range Level-L SSTable `s` (`min(level_l, key=lambda x: (x[1], x[2], x[0]))`), then collect EVERY Level-(L+1) SSTable satisfying `not (b_max < s_min or b_min > s_max)` sorted deterministically so sortedness invariants across L+1 remain disjoint after merge!\n"
            "3. Handle zero-overlap trivial moves (`l1_overlap_ids == []`) cleanly.\n"
            "4. Complexity: O(|L| + |L+1|) time and O(|L+1|) space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "SstMeta = Tuple[str, str, str, int]\n\n\n"
            "def pick_leveled_compaction(\n"
            "    level_l: List[SstMeta], level_l1: List[SstMeta], budget_mb: int\n"
            ") -> Tuple[bool, List[str], List[str]]:\n"
            '    """Select Level-L victim SSTable and overlapping Level-(L+1) SSTables for compaction."""\n'
            "    if not level_l or sum(x[3] for x in level_l) <= budget_mb:\n"
            "        return False, [], []\n"
            "    victim = min(level_l, key=lambda x: (x[1], x[2], x[0]))\n"
            "    vmin, vmax = victim[1], victim[2]\n"
            "    overlaps = sorted(x[0] for x in level_l1 if not (x[2] < vmin or x[1] > vmax))\n"
            "    return True, [victim[0]], overlaps\n"
        ),
    ),
    _mk_b5(
        "db_wal_crc32_torn_write_recovery",
        "storage_engines",
        "medium",
        "Write-Ahead Log (WAL) Binary Frame Codec & Torn-Tail CRC32 Recovery",
        "Encode WAL records `[(lsn: int, payload: bytes)]` as frames `<I I I` (`lsn`, `len(payload)`, `zlib.crc32(lsn_be + payload)`) + `payload`, and implement `recover_wal_frames(raw: bytes) -> tuple[list[tuple[int, bytes]], int]` decoding valid frames until EOF or the FIRST torn/corrupt frame (returning valid records and safe truncation offset).",
        "recover_wal_frames",
        "O(B) linear scan and O(B) space",
        ["storage", "wal", "crc32", "crash-recovery"],
        [
            "raw = encode_wal_frames([(1, b'abc'), (2, b'defg')])\nrecs, trunc = recover_wal_frames(raw + b'\\x00\\x01\\x02')\nassert recs == [(1, b'abc'), (2, b'defg')] and trunc == len(raw)",
            "raw = encode_wal_frames([(10, b'hi')])\nrecs, trunc = recover_wal_frames(raw[:-1])\nassert recs == [] and trunc == 0",
            "raw = bytearray(encode_wal_frames([(1, b'aa'), (2, b'bb')])); raw[15] ^= 0xFF\nrecs, trunc = recover_wal_frames(bytes(raw))\nassert recs == [(1, b'aa')] and trunc < len(raw)",
            "assert recover_wal_frames(b'') == ([], 0)",
            "raw = encode_wal_frames([(5, b'')]); assert recover_wal_frames(raw) == ([(5, b'')], len(raw))",
        ],
        (
            "1. Pack each frame as `struct.pack('>III', lsn, len(payload), crc32(lsn_bytes + payload)) + payload`.\n"
            "2. Crash-recovery truncation invariant: scan sequentially from offset `0`; on incomplete header (`< 12` bytes), incomplete payload (`offset + 12 + length > len(raw)`), or CRC32 mismatch, halt immediately and return `(valid_records, last_good_offset)` to prevent replaying torn writes!\n"
            "3. Support empty payloads cleanly.\n"
            "4. Complexity: O(|raw|) time and space."
        ),
        (
            "import struct\n"
            "from typing import List, Tuple\n"
            "import zlib\n\n\n"
            "def encode_wal_frames(records: List[Tuple[int, bytes]]) -> bytes:\n"
            '    """Encode (lsn, payload) records into big-endian CRC32-protected WAL binary frames."""\n'
            "    out = bytearray()\n"
            "    for lsn, payload in records:\n"
            "        crc = zlib.crc32(struct.pack('>I', lsn) + payload) & 0xFFFFFFFF\n"
            "        out.extend(struct.pack('>III', lsn, len(payload), crc))\n"
            "        out.extend(payload)\n"
            "    return bytes(out)\n\n\n"
            "def recover_wal_frames(raw: bytes) -> Tuple[List[Tuple[int, bytes]], int]:\n"
            '    """Recover all valid prefix WAL frames and return safe truncation byte offset."""\n'
            "    recs: List[Tuple[int, bytes]] = []\n"
            "    pos = 0\n"
            "    n = len(raw)\n"
            "    while pos + 12 <= n:\n"
            "        lsn, length, crc = struct.unpack('>III', raw[pos : pos + 12])\n"
            "        end = pos + 12 + length\n"
            "        if end > n:\n"
            "            break\n"
            "        payload = raw[pos + 12 : end]\n"
            "        calc = zlib.crc32(struct.pack('>I', lsn) + payload) & 0xFFFFFFFF\n"
            "        if calc != crc:\n"
            "            break\n"
            "        recs.append((lsn, payload))\n"
            "        pos = end\n"
            "    return recs, pos\n"
        ),
    ),
    _mk_b5(
        "db_radix_art_adaptive_node",
        "storage_engines",
        "hard",
        "Adaptive Radix Tree (ART) Path-Compressed Prefix Lookup & Split Insert",
        "Implement `ARTIndex` supporting compressed path prefixes on string/byte keys with `insert(key: str, val: int)` and `get(key: str) -> int | None`, splitting compressed node prefixes at the longest common prefix (LCP) when diverging keys arrive.",
        "ARTIndex",
        "O(L) key lookup/insert and O(keys * avg_len) space",
        ["storage", "art", "radix-tree", "indexing"],
        [
            "t = ARTIndex(); t.insert('apple', 1); t.insert('application', 2); t.insert('apricot', 3); assert t.get('apple') == 1 and t.get('application') == 2 and t.get('apricot') == 3 and t.get('app') is None",
            "t = ARTIndex(); t.insert('k', 10); t.insert('k', 20); assert t.get('k') == 20",
            "t = ARTIndex(); assert t.get('missing') is None",
            "t = ARTIndex(); t.insert('', 99); t.insert('a', 1); assert t.get('') == 99 and t.get('a') == 1",
            "t = ARTIndex(); t.insert('abcdef', 5); t.insert('abc', 2); assert t.get('abcdef') == 5 and t.get('abc') == 2",
        ],
        (
            "1. Store `(prefix: str, value: Optional[int], children: dict[str, _ARTNode])` per node.\n"
            "2. Prefix-compression split invariant: while descending `rem`, compute LCP length `k` against `node.prefix`; if `k < len(node.prefix)`, split `node` into a branch with `prefix[:k]`, push the old subtree under `node.prefix[k]`, and insert the new remainder cleanly!\n"
            "3. Handle exact prefix overlap (one key is prefix of another) and empty string keys cleanly.\n"
            "4. Complexity: O(|key|) lookup and insert time."
        ),
        (
            "from typing import Dict, Optional\n\n\n"
            "class _ARTNode:\n"
            "    def __init__(self, prefix: str = '', val: Optional[int] = None) -> None:\n"
            "        self.prefix = prefix\n"
            "        self.val = val\n"
            "        self.children: Dict[str, '_ARTNode'] = {}\n\n\n"
            "class ARTIndex:\n"
            '    """Path-compressed Adaptive Radix Tree index supporting prefix splits."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.root = _ARTNode()\n\n"
            "    def insert(self, key: str, val: int) -> None:\n"
            "        node = self.root\n"
            "        rem = key\n"
            "        while True:\n"
            "            k = 0\n"
            "            lim = min(len(rem), len(node.prefix))\n"
            "            while k < lim and rem[k] == node.prefix[k]:\n"
            "                k += 1\n"
            "            if k < len(node.prefix):\n"
            "                child = _ARTNode(node.prefix[k + 1 :], node.val)\n"
            "                child.children = node.children\n"
            "                node.children = {node.prefix[k]: child}\n"
            "                node.prefix = node.prefix[:k]\n"
            "                node.val = None\n"
            "            rem = rem[k:]\n"
            "            if not rem:\n"
            "                node.val = val\n"
            "                return\n"
            "            ch = rem[0]\n"
            "            if ch not in node.children:\n"
            "                node.children[ch] = _ARTNode(rem[1:], val)\n"
            "                return\n"
            "            node = node.children[ch]\n"
            "            rem = rem[1:]\n\n"
            "    def get(self, key: str) -> Optional[int]:\n"
            "        node = self.root\n"
            "        rem = key\n"
            "        while True:\n"
            "            if not rem.startswith(node.prefix):\n"
            "                return None\n"
            "            rem = rem[len(node.prefix) :]\n"
            "            if not rem:\n"
            "                return node.val\n"
            "            nxt = node.children.get(rem[0])\n"
            "            if nxt is None:\n"
            "                return None\n"
            "            node = nxt\n"
            "            rem = rem[1:]\n"
        ),
    ),
    _mk_b5(
        "db_cuckoo_filter_insert_lookup",
        "storage_engines",
        "medium",
        "Cuckoo Filter 2-Bucket Fingerprint Table with Relocation Eviction",
        "Implement `CuckooFilter(num_buckets, bucket_cap=4, max_kicks=64)` storing 16-bit non-zero fingerprints `fp = (h % 65535) + 1` in `i1 = h1 % B` or alternate `i2 = (i1 ^ (fp * 0x5bd1e995)) % B`, supporting `insert(key) -> bool`, `contains(key) -> bool`, and `delete(key) -> bool`.",
        "CuckooFilter",
        "O(1) lookup/delete and O(max_kicks) bounded insert",
        ["storage", "cuckoo-filter", "probabilistic", "membership"],
        [
            "cf = CuckooFilter(32, bucket_cap=4); items = [f'key-{i}' for i in range(60)]; assert all(cf.insert(x) for x in items) and all(cf.contains(x) for x in items)",
            "cf = CuckooFilter(32); cf.insert('alpha'); assert cf.contains('alpha') and cf.delete('alpha') and not cf.contains('alpha')",
            "cf = CuckooFilter(16); assert cf.delete('never-inserted') is False",
            "cf = CuckooFilter(2, bucket_cap=1, max_kicks=8); assert cf.insert('a') and cf.insert('b') and not cf.insert('c')",
            "cf = CuckooFilter(64); cf.insert('dup'); cf.insert('dup'); assert cf.delete('dup') and cf.contains('dup')",
        ],
        (
            "1. Derive non-zero 16-bit fingerprint `fp` and primary bucket `i1` from SHA-256, computing partial-key cuckoo partner `i2 = (i1 ^ ((fp * 0x5BD1E995) & 0xFFFFFFFF)) % B`.\n"
            "2. Symmetric involution invariant: because `i2 = i1 ^ hash(fp)` and `i1 = i2 ^ hash(fp)`, XOR-ing with `hash(fp)` toggles cleanly between a key's two candidate buckets during cuckoo kicks WITHOUT storing the raw key!\n"
            "3. Bound kick chains with `max_kicks` returning `False` on table saturation.\n"
            "4. Complexity: O(1) lookup/delete and O(max_kicks) insert."
        ),
        (
            "import hashlib\n"
            "import struct\n"
            "from typing import List\n\n\n"
            "class CuckooFilter:\n"
            '    """Cuckoo filter supporting fast membership and deletion via partial-key XOR buckets."""\n\n'
            "    def __init__(self, num_buckets: int, bucket_cap: int = 4, max_kicks: int = 64) -> None:\n"
            "        self.b = max(1, num_buckets)\n"
            "        self.cap = max(1, bucket_cap)\n"
            "        self.max_kicks = max_kicks\n"
            "        self.buckets: List[List[int]] = [[] for _ in range(self.b)]\n\n"
            "    def _fp_and_idx(self, key: str) -> tuple[int, int]:\n"
            "        dig = hashlib.sha256(key.encode('utf-8')).digest()\n"
            "        h1, h2 = struct.unpack('>QQ', dig[:16])\n"
            "        fp = (h2 % 65535) + 1\n"
            "        return fp, h1 % self.b\n\n"
            "    def _alt(self, idx: int, fp: int) -> int:\n"
            "        return (idx ^ ((fp * 0x5BD1E995) & 0xFFFFFFFF)) % self.b\n\n"
            "    def insert(self, key: str) -> bool:\n"
            "        fp, i1 = self._fp_and_idx(key)\n"
            "        i2 = self._alt(i1, fp)\n"
            "        for idx in (i1, i2):\n"
            "            if len(self.buckets[idx]) < self.cap:\n"
            "                self.buckets[idx].append(fp)\n"
            "                return True\n"
            "        cur = i1\n"
            "        for k in range(self.max_kicks):\n"
            "            slot = k % self.cap\n"
            "            self.buckets[cur][slot], fp = fp, self.buckets[cur][slot]\n"
            "            cur = self._alt(cur, fp)\n"
            "            if len(self.buckets[cur]) < self.cap:\n"
            "                self.buckets[cur].append(fp)\n"
            "                return True\n"
            "        return False\n\n"
            "    def contains(self, key: str) -> bool:\n"
            "        fp, i1 = self._fp_and_idx(key)\n"
            "        return fp in self.buckets[i1] or fp in self.buckets[self._alt(i1, fp)]\n\n"
            "    def delete(self, key: str) -> bool:\n"
            "        fp, i1 = self._fp_and_idx(key)\n"
            "        for idx in (i1, self._alt(i1, fp)):\n"
            "            if fp in self.buckets[idx]:\n"
            "                self.buckets[idx].remove(fp)\n"
            "                return True\n"
            "        return False\n"
        ),
    ),
    _mk_b5(
        "db_geohash_zorder_quad_box",
        "storage_engines",
        "medium",
        "2D Spatial Z-Order Morton Code Interleaver & Bit-Prefix Decoder",
        "Implement `morton_encode(x: int, y: int) -> int` and `morton_decode(z: int) -> tuple[int, int]` interleaving 16-bit unsigned integer coordinates `(x, y)` into a 32-bit Z-order Morton curve index (`x` in even bits, `y` in odd bits) for spatial database indexing.",
        "morton_encode",
        "O(1) bit-mask dilation time and O(1) space",
        ["storage", "spatial-index", "morton", "z-order"],
        [
            "z = morton_encode(5, 9); assert z == 0b10010011 and morton_decode(z) == (5, 9)",
            "assert morton_encode(0, 0) == 0 and morton_decode(0) == (0, 0)",
            "assert morton_decode(morton_encode(65535, 65535)) == (65535, 65535)",
            "assert morton_encode(1, 0) == 1 and morton_encode(0, 1) == 2",
            "assert all(morton_decode(morton_encode(x, y)) == (x, y) for x in [0, 17, 1024, 54321] for y in [0, 31, 4095, 12345])",
        ],
        (
            "1. Mask each 16-bit coordinate via parallel bit-dilation (`part1by1`) using shifts `8, 4, 2, 1` and magic masks `0x00FF00FF`, `0x0F0F0F0F`, `0x33333333`, `0x55555555`.\n"
            "2. Locality-preserving bijection invariant: placing `x` on even bits (`2k`) and `y` on odd bits (`2k+1`) maps nearby 2D quadrants onto contiguous Z-curve B-Tree ranges while remaining strictly invertible via reverse compaction!\n"
            "3. Guard 16-bit range bounds with `ValueError` if negative or `>= 65536`.\n"
            "4. Complexity: O(1) bit ops time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def _dilate16(n: int) -> int:\n"
            "    n &= 0xFFFF\n"
            "    n = (n | (n << 8)) & 0x00FF00FF\n"
            "    n = (n | (n << 4)) & 0x0F0F0F0F\n"
            "    n = (n | (n << 2)) & 0x33333333\n"
            "    n = (n | (n << 1)) & 0x55555555\n"
            "    return n\n\n\n"
            "def _compact16(n: int) -> int:\n"
            "    n &= 0x55555555\n"
            "    n = (n | (n >> 1)) & 0x33333333\n"
            "    n = (n | (n >> 2)) & 0x0F0F0F0F\n"
            "    n = (n | (n >> 4)) & 0x00FF00FF\n"
            "    n = (n | (n >> 8)) & 0x0000FFFF\n"
            "    return n\n\n\n"
            "def morton_encode(x: int, y: int) -> int:\n"
            '    """Interleave 16-bit (x, y) coordinates into a 32-bit Z-order Morton curve index."""\n'
            "    if not (0 <= x <= 0xFFFF and 0 <= y <= 0xFFFF):\n"
            "        raise ValueError('coordinates must fit in uint16')\n"
            "    return _dilate16(x) | (_dilate16(y) << 1)\n\n\n"
            "def morton_decode(z: int) -> Tuple[int, int]:\n"
            '    """Invert a 32-bit Z-order Morton index back into (x, y) uint16 coordinates."""\n'
            "    return _compact16(z), _compact16(z >> 1)\n"
        ),
    ),
    _mk_b5(
        "db_lruk_history_evictor_2k",
        "storage_engines",
        "medium",
        "LRU-K (K=2) Database Buffer-Pool Evictor Immune to Sequential Scans",
        "Implement `LRUKPool(capacity, k=2)` tracking access timestamps per page: `access(page_id, ts)` inserts or updates history; on eviction when full, pick the page with the SMALLEST backward K-distance timestamp (`0` / `-inf` for cold pages with `< k` accesses, breaking ties among cold pages or equal K-distances by OLDEST most-recent access!).",
        "LRUKPool",
        "O(C) eviction scan and O(C * K) space",
        ["storage", "buffer-pool", "lru-k", "scan-resistance"],
        [
            "p = LRUKPool(2, k=2); p.access('hot', 1); p.access('hot', 2); p.access('scan', 3); p.access('new', 4); assert p.pages() == {'hot', 'new'}",
            "p = LRUKPool(2, k=2); p.access('a', 1); p.access('b', 2); p.access('c', 3); assert p.pages() == {'b', 'c'}",
            "p = LRUKPool(2, k=2); p.access('h1', 12); p.access('h1', 20); p.access('h2', 10); p.access('h2', 18); p.access('new', 30); assert 'h1' in p.pages() and 'h2' not in p.pages()",
            "p = LRUKPool(1, k=2); p.access('x', 1); p.access('y', 2); assert p.pages() == {'y'}",
            "p = LRUKPool(2, k=1); p.access('a', 1); p.access('b', 2); p.access('c', 3); assert p.pages() == {'b', 'c'}",
        ],
        (
            "1. Keep last `k` timestamps in a bounded deque per cached page.\n"
            "2. Scan-resistance invariant: compute victim priority key `(has_k_hits, kth_oldest_ts, last_ts)` where `< k` hits get `(0, last_ts, last_ts)` and `>= k` hits get `(1, hist[0], hist[-1])`! Single-touch sequential-scan pages stay at `has_k_hits=0` so they are evicted BEFORE hot multi-hit index pages even if accessed more recently!\n"
            "3. Guard `capacity <= 0` and handle `k=1` identically to LRU.\n"
            "4. Complexity: O(capacity) eviction scan and O(capacity * k) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, Set, Tuple\n\n\n"
            "class LRUKPool:\n"
            '    """Scan-resistant LRU-K database buffer pool replacement tracker."""\n\n'
            "    def __init__(self, capacity: int, k: int = 2) -> None:\n"
            "        self.cap = max(1, capacity)\n"
            "        self.k = max(1, k)\n"
            "        self.hist: Dict[str, Deque[int]] = {}\n\n"
            "    def _evict_key(self, dq: Deque[int]) -> Tuple[int, int, int]:\n"
            "        if len(dq) < self.k:\n"
            "            return (0, dq[-1], dq[-1])\n"
            "        return (1, dq[0], dq[-1])\n\n"
            "    def access(self, page_id: str, ts: int) -> None:\n"
            "        if page_id in self.hist:\n"
            "            self.hist[page_id].append(ts)\n"
            "            return\n"
            "        if len(self.hist) >= self.cap:\n"
            "            victim = min(self.hist.keys(), key=lambda pid: self._evict_key(self.hist[pid]))\n"
            "            del self.hist[victim]\n"
            "        self.hist[page_id] = deque([ts], maxlen=self.k)\n\n"
            "    def pages(self) -> Set[str]:\n"
            "        return set(self.hist.keys())\n"
        ),
    ),
    _mk_b5(
        "db_bitmap_roaring_rle_ops",
        "storage_engines",
        "medium",
        "Run-Length Encoded Bitmap Index Intersection & Popcount Cardinality",
        "Represent sparse sorted integer sets as sorted inclusive closed interval runs `[(lo, hi)]` (`lo <= hi`, non-overlapping, non-adjacent) and implement `intersect_rle_runs(a, b) -> tuple[list[tuple[int, int]], int]` returning the merged intersected run list and exact integer cardinality.",
        "intersect_rle_runs",
        "O(|A| + |B|) two-pointer merge and O(min(|A|, |B|)) space",
        ["storage", "bitmap-index", "rle", "intersection"],
        [
            "assert intersect_rle_runs([(1, 5), (10, 20)], [(3, 12), (18, 25)]) == ([(3, 5), (10, 12), (18, 20)], 9)",
            "assert intersect_rle_runs([(1, 3)], [(4, 6)]) == ([], 0)",
            "assert intersect_rle_runs([], [(1, 10)]) == ([], 0)",
            "assert intersect_rle_runs([(0, 100)], [(50, 50)]) == ([(50, 50)], 1)",
            "assert intersect_rle_runs([(1, 10), (15, 20)], [(1, 20)]) == ([(1, 10), (15, 20)], 16)",
        ],
        (
            "1. Advance two pointers `i` over `a` and `j` over `b`.\n"
            "2. Interval-sweep invariant: overlap is `[max(lo1, lo2), min(hi1, hi2)]` whenever non-empty (`lo <= hi`), advancing whichever interval finishes first (`hi1 < hi2` -> `i += 1`, else `j += 1`) so zero overlapping pairs are ever missed!\n"
            "3. Sum `(hi - lo + 1)` across output runs for exact cardinality in O(runs).\n"
            "4. Complexity: O(|a| + |b|) time and O(|a| + |b|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def intersect_rle_runs(\n"
            "    a: List[Tuple[int, int]], b: List[Tuple[int, int]]\n"
            ") -> Tuple[List[Tuple[int, int]], int]:\n"
            '    """Intersect two sorted disjoint RLE interval bitmaps in linear two-pointer scan."""\n'
            "    out: List[Tuple[int, int]] = []\n"
            "    i, j = 0, 0\n"
            "    card = 0\n"
            "    while i < len(a) and j < len(b):\n"
            "        lo = max(a[i][0], b[j][0])\n"
            "        hi = min(a[i][1], b[j][1])\n"
            "        if lo <= hi:\n"
            "            out.append((lo, hi))\n"
            "            card += hi - lo + 1\n"
            "        if a[i][1] < b[j][1]:\n"
            "            i += 1\n"
            "        else:\n"
            "            j += 1\n"
            "    return out, card\n"
        ),
    ),
    _mk_b5(
        "db_slotted_page_compact_gc",
        "storage_engines",
        "medium",
        "PostgreSQL-Style Slotted Heap Page Fragmented Free-Space Compactor",
        "Given a heap page of `page_size` bytes where slot directory grows upward (`slot_count * 4` bytes from offset `0`), live tuples reside at `slots: list[tuple[int, int] | None]` (`(offset, length)` or `None` for dead tombstones), compact live tuples contiguously against the end of the page (`page_size`) preserving slot IDs, and return `(new_slots, contiguous_free_bytes)`.",
        "compact_slotted_page",
        "O(S log S) slot ordering and O(S) space",
        ["storage", "slotted-page", "heap-page", "compaction"],
        [
            "ns, free = compact_slotted_page([(90, 10), None, (60, 20)], 100); assert ns == [(90, 10), None, (70, 20)] and free == 58",
            "ns, free = compact_slotted_page([None, None], 64); assert ns == [None, None] and free == 56",
            "ns, free = compact_slotted_page([], 128); assert ns == [] and free == 128",
            "ns, free = compact_slotted_page([(80, 20), (50, 15)], 100); assert ns == [(80, 20), (65, 15)] and free == 57",
            "ok = False\ntry:\n    compact_slotted_page([(10, 50), (20, 50)], 64)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Keep every slot's index stable (including `None` tombstones) so external Index/TID pointers remain valid!\n"
            "2. High-water compaction invariant: iterate live slots sorted descending by old `offset`, packing them downward from `cursor = page_size`; verify `cursor >= len(slots) * 4` (slot directory footprint) so tuples never collide with slot metadata!\n"
            "3. Return updated `(offset, length)` table plus contiguous `cursor - dir_bytes`.\n"
            "4. Complexity: O(S log S) time and O(S) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def compact_slotted_page(\n"
            "    slots: List[Optional[Tuple[int, int]]], page_size: int\n"
            ") -> Tuple[List[Optional[Tuple[int, int]]], int]:\n"
            '    """Defragment slotted heap page downward from page_size while keeping slot IDs stable."""\n'
            "    dir_bytes = len(slots) * 4\n"
            "    out: List[Optional[Tuple[int, int]]] = list(slots)\n"
            "    live = sorted(((i, s[0], s[1]) for i, s in enumerate(slots) if s is not None), key=lambda x: x[1], reverse=True)\n"
            "    cursor = page_size\n"
            "    for idx, _old_off, length in live:\n"
            "        cursor -= length\n"
            "        if cursor < dir_bytes:\n"
            "            raise ValueError('page overflow during compaction')\n"
            "        out[idx] = (cursor, length)\n"
            "    return out, cursor - dir_bytes\n"
        ),
    ),
    _mk_b5(
        "db_external_grace_hash_partition",
        "storage_engines",
        "medium",
        "Grace Hash Join Partition Skew Fallback & Bucket-Pair Spill Planner",
        "Partition `R` and `S` key-value tuples into `B` hash buckets; for each bucket `b`, if `min(len(R_b), len(S_b)) <= mem_cap` emit an in-memory probe join pair; if BOTH exceed `mem_cap` mark bucket `b` for recursive re-hashing, else join normally and return `(joined_pairs_sorted, recursive_buckets)`.",
        "grace_hash_join_plan",
        "O(|R| + |S| + |out|) time and O(|R| + |S|) space",
        ["storage", "grace-hash-join", "query-execution"],
        [
            "rows, rec = grace_hash_join_plan([('k1', 1), ('k2', 2)], [('k1', 10), ('k3', 30)], 4, 10); assert rows == [('k1', 1, 10)] and rec == []",
            "rows, rec = grace_hash_join_plan([('a', i) for i in range(5)], [('a', i) for i in range(5)], 1, 2); assert rows == [] and rec == [0]",
            "rows, rec = grace_hash_join_plan([('a', 1)], [], 4, 4); assert rows == [] and rec == []",
            "rows, rec = grace_hash_join_plan([('x', 1), ('x', 2)], [('x', 9)], 2, 1); assert rows == [('x', 1, 9), ('x', 2, 9)] and rec == []",
            "rows, rec = grace_hash_join_plan([], [], 4, 2); assert rows == [] and rec == []",
        ],
        (
            "1. Partition `R` and `S` symmetrically into `B` deterministic hash buckets (`zlib.crc32(k) % B`).\n"
            "2. Grace-join memory invariant: only the SMALLER relation bucket needs to fit in `mem_cap` to build an in-memory hash table; if BOTH sides exceed `mem_cap`, record bucket `b` in `recursive_buckets` instead of OOM-ing!\n"
            "3. Sort matched `(key, r_val, s_val)` triples deterministically.\n"
            "4. Complexity: O(|R| + |S| + |matches|) time and space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Tuple\n"
            "import zlib\n\n\n"
            "def grace_hash_join_plan(\n"
            "    rel_r: List[Tuple[str, Any]],\n"
            "    rel_s: List[Tuple[str, Any]],\n"
            "    num_buckets: int,\n"
            "    mem_cap: int,\n"
            ") -> Tuple[List[Tuple[str, Any, Any]], List[int]]:\n"
            '    """Partition R and S for Grace Hash Join, joining fitting buckets and flagging double-overflow buckets."""\n'
            "    b = max(1, num_buckets)\n"
            "    rb: List[List[Tuple[str, Any]]] = [[] for _ in range(b)]\n"
            "    sb: List[List[Tuple[str, Any]]] = [[] for _ in range(b)]\n"
            "    for k, v in rel_r:\n"
            "        rb[zlib.crc32(k.encode('utf-8')) % b].append((k, v))\n"
            "    for k, v in rel_s:\n"
            "        sb[zlib.crc32(k.encode('utf-8')) % b].append((k, v))\n"
            "    out: List[Tuple[str, Any, Any]] = []\n"
            "    rec: List[int] = []\n"
            "    for i in range(b):\n"
            "        if not rb[i] or not sb[i]:\n"
            "            continue\n"
            "        if len(rb[i]) > mem_cap and len(sb[i]) > mem_cap:\n"
            "            rec.append(i)\n"
            "            continue\n"
            "        idx: Dict[str, List[Any]] = defaultdict(list)\n"
            "        for k, v in rb[i]:\n"
            "            idx[k].append(v)\n"
            "        for k, sv in sb[i]:\n"
            "            for rv in idx.get(k, ()):\n"
            "                out.append((k, rv, sv))\n"
            "    out.sort()\n"
            "    return out, rec\n"
        ),
    ),
    _mk_b5(
        "db_zone_map_min_max_pruning",
        "storage_engines",
        "easy",
        "Columnar Parquet Zone-Map Min/Max & Null-Count Row-Group Pruner",
        "Given Parquet row-group column statistics `[(rg_id, min_v, max_v, null_cnt, row_cnt)]` and predicate `(op, val)` in `{'==', '!=', '<', '<=', '>', '>=', 'IS NULL'}`, return sorted `rg_id`s that CANNOT be pruned (`may match`) without scanning data pages.",
        "prune_parquet_row_groups",
        "O(G) metadata scan and O(G) space",
        ["storage", "parquet", "zone-map", "predicate-pushdown"],
        [
            "rgs = [(0, 1, 10, 0, 5), (1, 11, 20, 1, 5), (2, 21, 30, 0, 5)]\nassert prune_parquet_row_groups(rgs, '==', 15) == [1]",
            "rgs = [(0, 1, 10, 0, 5), (1, 11, 20, 1, 5)]\nassert prune_parquet_row_groups(rgs, 'IS NULL', None) == [1]",
            "rgs = [(0, 5, 5, 0, 4), (1, 5, 10, 0, 4)]\nassert prune_parquet_row_groups(rgs, '!=', 5) == [1]",
            "rgs = [(0, None, None, 3, 3), (1, 1, 5, 0, 3)]\nassert prune_parquet_row_groups(rgs, '>', 2) == [1]",
            "assert prune_parquet_row_groups([], '<', 5) == []",
        ],
        (
            "1. Skip all-null row groups (`null_cnt == row_cnt` or `min_v is None`) for comparison ops.\n"
            "2. Soundness pruning invariant: keep a row group ONLY if `[min_v, max_v]` intersects the predicate range (`val < min_v` prunes `==` and `<=`! and `!= val` can ONLY prune when `min_v == max_v == val` AND `null_cnt == 0` or ignoring nulls in SQL three-valued logic)!\n"
            "3. Handle `IS NULL` via `null_cnt > 0`.\n"
            "4. Complexity: O(G) metadata scan and O(G) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n"
            "RowGroupStat = Tuple[int, Optional[int], Optional[int], int, int]\n\n\n"
            "def prune_parquet_row_groups(\n"
            "    row_groups: List[RowGroupStat], op: str, val: Any\n"
            ") -> List[int]:\n"
            '    """Prune Parquet row groups soundly via min/max zone-map and null_count stats."""\n'
            "    kept: List[int] = []\n"
            "    for rg_id, lo, hi, nulls, rows in row_groups:\n"
            "        if op == 'IS NULL':\n"
            "            if nulls > 0:\n"
            "                kept.append(rg_id)\n"
            "            continue\n"
            "        if lo is None or hi is None or nulls >= rows:\n"
            "            continue\n"
            "        if op == '==' and lo <= val <= hi:\n"
            "            kept.append(rg_id)\n"
            "        elif op == '!=' and not (lo == hi == val):\n"
            "            kept.append(rg_id)\n"
            "        elif op == '<' and lo < val:\n"
            "            kept.append(rg_id)\n"
            "        elif op == '<=' and lo <= val:\n"
            "            kept.append(rg_id)\n"
            "        elif op == '>' and hi > val:\n"
            "            kept.append(rg_id)\n"
            "        elif op == '>=' and hi >= val:\n"
            "            kept.append(rg_id)\n"
            "    return sorted(kept)\n"
        ),
    ),
    _mk_b5(
        "db_bloom_filter_false_positive_math",
        "storage_engines",
        "easy",
        "Bloom Filter Optimal Bit-Budget & Hash-Count Sizing Under Target FPR",
        "Implement `optimal_bloom_params(n_keys: int, target_fpr: float) -> tuple[int, int, float]` computing minimum total bits `m = ceil(-n * ln(p) / (ln(2)^2))`, optimal hash functions `k = max(1, round((m / n) * ln(2)))`, and theoretical achieved FPR `(1 - exp(-k * n / m)) ** k` rounded to 6 decimal places.",
        "optimal_bloom_params",
        "O(1) closed-form calculation",
        ["storage", "bloom-filter", "sizing", "probability"],
        [
            "m, k, p = optimal_bloom_params(10000, 0.01); assert 95000 <= m <= 96500 and k == 7 and p <= 0.011",
            "m, k, p = optimal_bloom_params(1000, 0.001); assert 14000 <= m <= 14500 and k == 10",
            "assert optimal_bloom_params(0, 0.01) == (0, 0, 0.0)",
            "ok = False\ntry:\n    optimal_bloom_params(100, 1.5)\nexcept ValueError:\n    ok = True\nassert ok",
            "m, k, p = optimal_bloom_params(100, 0.5); assert m >= 100 and k >= 1 and p < 0.6",
        ],
        (
            "1. Validate `n_keys >= 0` and `0 < target_fpr < 1`.\n"
            "2. Information-theoretic sizing invariant: `m = ceil(-n * ln(p) / ln(2)^2)` bits (~`1.44 * log2(1/p)` bits/key) and `k = max(1, round((m / n) * ln(2)))` minimizes `(1 - e^(-kn/m))^k`!\n"
            "3. Handle `n_keys == 0` gracefully returning `(0, 0, 0.0)`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def optimal_bloom_params(n_keys: int, target_fpr: float) -> Tuple[int, int, float]:\n"
            '    """Calculate optimal Bloom filter bit count, hash count, and realized FPR."""\n'
            "    if n_keys < 0 or not (0.0 < target_fpr < 1.0):\n"
            "        raise ValueError('invalid Bloom parameters')\n"
            "    if n_keys == 0:\n"
            "        return 0, 0, 0.0\n"
            "    ln2 = math.log(2.0)\n"
            "    m = max(1, math.ceil(-n_keys * math.log(target_fpr) / (ln2 * ln2)))\n"
            "    k = max(1, round((m / n_keys) * ln2))\n"
            "    realized = (1.0 - math.exp(-k * n_keys / m)) ** k\n"
            "    return m, k, round(realized, 6)\n"
        ),
    ),

    # ==================== COMPILERS & PARSERS (18) ====================
    _mk_b5(
        "comp_pratt_prefix_postfix_ast",
        "parsing_compilers",
        "medium",
        "Pratt Precedence Parser Building Canonical S-Expression AST with Ternary `?:`",
        "Parse arithmetic/comparison/ternary expressions supporting `+`, `-`, `*`, `/`, `<`, `>`, unary `-`, parentheses, and right-associative C-style `cond ? a : b` into canonical S-expression strings (e.g. `(? (< x y) (+ x 1) (* y 2))`), raising `ValueError` on malformed input.",
        "parse_pratt_sexpr",
        "O(N) Pratt parse time and O(N) AST stack space",
        ["compilers", "pratt", "ternary", "ast"],
        [
            "assert parse_pratt_sexpr('x < y ? x + 1 : y * 2') == '(? (< x y) (+ x 1) (* y 2))'",
            "assert parse_pratt_sexpr('a ? b : c ? d : e') == '(? a b (? c d e))'",
            "assert parse_pratt_sexpr('-a + b * c') == '(+ (- a) (* b c))'",
            "assert parse_pratt_sexpr('((42))') == '42'",
            "ok = False\ntry:\n    parse_pratt_sexpr('a ? b')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Tokenize identifiers, numbers, and single-char operators.\n"
            "2. Binding-power invariant: assign left/right binding powers `(l_bp, r_bp)` where `?:` has lowest right-assoc `(2, 1)`, `<`>` `(10, 11)`, `+`-` `(20, 21)`, `*`/` `(30, 31)`, and prefix `-` uses `r_bp = 40` (`-a * b` parses as `(* (- a) b)`)!\n"
            "3. Consume matching `':'` inside `?` led handler or raise `ValueError`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def parse_pratt_sexpr(expr: str) -> str:\n"
            '    """Parse infix+ternary expressions into S-expression AST via Pratt binding powers."""\n'
            "    toks = re.findall(r'[A-Za-z_][A-Za-z0-9_]*|[0-9]+|[+\\-*/<>?:()]|\\S', expr)\n"
            "    pos = 0\n"
            "    def peek() -> str:\n"
            "        return toks[pos] if pos < len(toks) else ''\n"
            "    def eat(exp: str = '') -> str:\n"
            "        nonlocal pos\n"
            "        if pos >= len(toks):\n"
            "            raise ValueError('unexpected EOF')\n"
            "        t = toks[pos]\n"
            "        if exp and t != exp:\n"
            "            raise ValueError(f'expected {exp}, got {t}')\n"
            "        pos += 1\n"
            "        return t\n"
            "    bp: dict[str, Tuple[int, int]] = {\n"
            "        '?': (2, 1), '<': (10, 11), '>': (10, 11),\n"
            "        '+': (20, 21), '-': (20, 21), '*': (30, 31), '/': (30, 31),\n"
            "    }\n"
            "    def nud() -> str:\n"
            "        t = eat()\n"
            "        if t == '(':\n"
            "            inner = parse_bp(0)\n"
            "            eat(')')\n"
            "            return inner\n"
            "        if t == '-':\n"
            "            return f'(- {parse_bp(40)})'\n"
            "        if t[0].isalnum() or t[0] == '_':\n"
            "            return t\n"
            "        raise ValueError(f'unexpected token {t}')\n"
            "    def parse_bp(min_bp: int) -> str:\n"
            "        left = nud()\n"
            "        while peek() in bp:\n"
            "            op = peek()\n"
            "            lbp, rbp = bp[op]\n"
            "            if lbp < min_bp:\n"
            "                break\n"
            "            eat()\n"
            "            if op == '?':\n"
            "                mid = parse_bp(0)\n"
            "                eat(':')\n"
            "                right = parse_bp(rbp)\n"
            "                left = f'(? {left} {mid} {right})'\n"
            "            else:\n"
            "                right = parse_bp(rbp)\n"
            "                left = f'({op} {left} {right})'\n"
            "        return left\n"
            "    res = parse_bp(0)\n"
            "    if pos != len(toks):\n"
            "        raise ValueError('trailing tokens')\n"
            "    return res\n"
        ),
    ),
    _mk_b5(
        "comp_ssa_phi_copy_propagation",
        "parsing_compilers",
        "medium",
        "SSA Single-Source Phi Simplification & Copy-Propagation Pass",
        "Given SSA statements `[(dst, op, args)]` where `op == 'phi'` has `args` of incoming values (excluding self-references `arg == dst`), eliminate trivial phis (all non-self args identical to one value `v` -> `('copy', [v])`), propagate transitive copies (`dst = copy(v)`), and drop pure copy instructions returning simplified SSA list.",
        "simplify_ssa_phis",
        "O(N * K) fixed-point pass and O(N) space",
        ["compilers", "ssa", "phi-elimination", "copy-propagation"],
        [
            "stmts = [('x1', 'const', ['5']), ('x2', 'phi', ['x1', 'x2']), ('y', 'add', ['x2', 'x1'])]; assert simplify_ssa_phis(stmts) == [('x1', 'const', ['5']), ('y', 'add', ['x1', 'x1'])]",
            "stmts = [('a', 'phi', ['b', 'c']), ('d', 'add', ['a', 'b'])]; assert simplify_ssa_phis(stmts) == [('a', 'phi', ['b', 'c']), ('d', 'add', ['a', 'b'])]",
            "stmts = [('x', 'const', ['1']), ('y', 'phi', ['x']), ('z', 'phi', ['y', 'z']), ('r', 'ret', ['z'])]; assert simplify_ssa_phis(stmts) == [('x', 'const', ['1']), ('r', 'ret', ['x'])]",
            "assert simplify_ssa_phis([]) == []",
            "stmts = [('x', 'copy', ['p']), ('y', 'mul', ['x', 'x'])]; assert simplify_ssa_phis(stmts) == [('y', 'mul', ['p', 'p'])]",
        ],
        (
            "1. Iteratively scan instructions until reaching fixed point (`changed == False`).\n"
            "2. Braun et al. trivial-phi invariant: any `phi` whose unique non-self operand set `{a for a in args if a != dst}` has cardinality `1` collapses unconditionally to that sole operand `v` (`copy` alias), cascading simplifications downstream!\n"
            "3. Substitute aliases across all remaining operands.\n"
            "4. Complexity: O(N * passes) time and O(N) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n"
            "SsaStmt = Tuple[str, str, List[str]]\n\n\n"
            "def simplify_ssa_phis(stmts: List[SsaStmt]) -> List[SsaStmt]:\n"
            '    """Eliminate trivial single-source SSA phis and propagate copies to fixed point."""\n'
            "    cur = [(d, op, list(args)) for d, op, args in stmts]\n"
            "    aliases: Dict[str, str] = {}\n"
            "    def resolve(v: str) -> str:\n"
            "        while v in aliases:\n"
            "            v = aliases[v]\n"
            "        return v\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        nxt: List[SsaStmt] = []\n"
            "        for d, op, args in cur:\n"
            "            rargs = [resolve(a) for a in args]\n"
            "            if op == 'copy' and len(rargs) == 1:\n"
            "                aliases[d] = rargs[0]\n"
            "                changed = True\n"
            "                continue\n"
            "            if op == 'phi':\n"
            "                uniq = {a for a in rargs if a != d}\n"
            "                if len(uniq) == 1:\n"
            "                    aliases[d] = next(iter(uniq))\n"
            "                    changed = True\n"
            "                    continue\n"
            "            if rargs != args:\n"
            "                changed = True\n"
            "            nxt.append((d, op, rargs))\n"
            "        cur = nxt\n"
            "    return [(d, op, [resolve(a) for a in args]) for d, op, args in cur]\n"
        ),
    ),
    _mk_b5(
        "comp_ll1_follow_sets",
        "parsing_compilers",
        "hard",
        "Context-Free Grammar `FIRST` & `FOLLOW` Sets Iterative Fixed-Point Solver",
        "Given CFG productions `grammar: dict[str, list[list[str]]]` (uppercase or `<...>` keys as nonterminals, `''` as epsilon, everything else as terminals) and `start_symbol`, compute `(first_sets, follow_sets)` via iterative fixed-point propagation (`'$'` included in `FOLLOW[start_symbol]`).",
        "compute_first_follow",
        "O(G^2) fixed-point convergence and O(G * T) space",
        ["compilers", "ll1", "first-follow", "cfg"],
        [
            "g = {'E': [['T', 'Ep']], 'Ep': [['+', 'T', 'Ep'], ['']], 'T': [['id']]}\nfst, flw = compute_first_follow(g, 'E')\nassert fst['E'] == {'id'} and fst['Ep'] == {'+', ''} and flw['T'] == {'+', '$'} and flw['Ep'] == {'$'}",
            "g = {'S': [['A', 'B']], 'A': [['a'], ['']], 'B': [['b'], ['']]}\nfst, flw = compute_first_follow(g, 'S')\nassert fst['S'] == {'a', 'b', ''} and flw['A'] == {'b', '$'}",
            "g = {'S': [['x']]}; fst, flw = compute_first_follow(g, 'S'); assert fst['S'] == {'x'} and flw['S'] == {'$'}",
            "g = {'S': [['A', 'a']], 'A': [['']]}; fst, flw = compute_first_follow(g, 'S'); assert fst['S'] == {'a'} and flw['A'] == {'a'}",
            "assert compute_first_follow({}, 'S') == ({}, {'S': {'$'}})",
        ],
        (
            "1. Compute `FIRST[X]` to fixed point: for production `A -> Y1 Y2 ... Yk`, propagate `FIRST[Yi] - {''}` sequentially and add `''` iff every `Yi` derives epsilon!\n"
            "2. FOLLOW propagation invariant: seed `FOLLOW[start].add('$')`; for `A -> ... B beta ...`, add `FIRST(beta) - {''}` to `FOLLOW[B]`, and if `beta` is empty or nullable, propagate `FOLLOW[A]` into `FOLLOW[B]` until unchanged!\n"
            "3. Handle epsilon-only rules and empty grammars cleanly.\n"
            "4. Complexity: O(G^2) time and O(G * |terminals|) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_first_follow(\n"
            "    grammar: Dict[str, List[List[str]]], start: str\n"
            ") -> Tuple[Dict[str, Set[str]], Dict[str, Set[str]]]:\n"
            '    """Compute exact FIRST and FOLLOW sets for a context-free grammar."""\n'
            "    nts = set(grammar.keys())\n"
            "    first: Dict[str, Set[str]] = {nt: set() for nt in nts}\n"
            "    def first_seq(seq: List[str]) -> Set[str]:\n"
            "        if not seq or seq == ['']:\n"
            "            return {''}\n"
            "        out: Set[str] = set()\n"
            "        for sym in seq:\n"
            "            if sym == '':\n"
            "                continue\n"
            "            if sym not in nts:\n"
            "                out.add(sym)\n"
            "                return out\n"
            "            out |= (first[sym] - {''})\n"
            "            if '' not in first[sym]:\n"
            "                return out\n"
            "        out.add('')\n"
            "        return out\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for nt, prods in grammar.items():\n"
            "            for rhs in prods:\n"
            "                add = first_seq(rhs)\n"
            "                if not add.issubset(first[nt]):\n"
            "                    first[nt] |= add\n"
            "                    changed = True\n"
            "    follow: Dict[str, Set[str]] = {nt: set() for nt in nts}\n"
            "    follow.setdefault(start, set()).add('$')\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for nt, prods in grammar.items():\n"
            "            for rhs in prods:\n"
            "                for idx, sym in enumerate(rhs):\n"
            "                    if sym not in nts:\n"
            "                        continue\n"
            "                    tail = first_seq(rhs[idx + 1 :])\n"
            "                    add = tail - {''}\n"
            "                    if '' in tail:\n"
            "                        add |= follow[nt]\n"
            "                    if not add.issubset(follow[sym]):\n"
            "                        follow[sym] |= add\n"
            "                        changed = True\n"
            "    return first, follow\n"
        ),
    ),
    _mk_b5(
        "comp_liveness_register_coalesce",
        "parsing_compilers",
        "medium",
        "Loop-Invariant Code Motion (LICM) Candidate Detector on Loop Basic Block",
        "Given pre-loop live-in variables `defined_outside: set[str]` and loop-body pure instructions `[(dst, op, args)]` (no side effects or memory writes), iteratively identify loop-invariant instructions whose operands are all constants/numbers or already invariant/outside-defined, and return `(invariant_dsts_order, loop_variant_stmts)`.",
        "detect_loop_invariants",
        "O(N^2) worklist and O(N) space",
        ["compilers", "licm", "loop-optimization", "dataflow"],
        [
            "inv, rem = detect_loop_invariants({'a', 'b', 'i'}, [('t1', 'add', ['a', 'b']), ('t2', 'mul', ['t1', '2']), ('k', 'add', ['i', 't2']), ('i', 'add', ['i', '1'])]); assert inv == ['t1', 't2'] and len(rem) == 2",
            "inv, rem = detect_loop_invariants({'n'}, [('x', 'const', ['10']), ('x', 'add', ['n', '1'])]); assert inv == []",
            "assert detect_loop_invariants(set(), []) == ([], [])",
            "inv, rem = detect_loop_invariants({'k'}, [('c', 'mul', ['k', '3'])]); assert inv == ['c'] and rem == []",
            "inv, rem = detect_loop_invariants({'x'}, [('a', 'load', ['x']), ('b', 'add', ['x', '1'])]); assert inv == ['b']",
        ],
        (
            "1. Count how many times each variable is assigned inside the loop; exclude multi-assigned destinations (`def_count[dst] > 1`) and impure ops (`'load'`, `'store'`, `'call'`).\n"
            "2. Fixed-point invariance invariant: an instruction is loop-invariant iff `def_count[dst] == 1`, `op` is pure, and every argument is a literal, defined purely outside the loop (`arg not in loop_defs`), or produced by an already-marked invariant instruction!\n"
            "3. Partition loop statements cleanly preserving order.\n"
            "4. Complexity: O(N^2) worst-case time and O(N) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List, Set, Tuple\n\n"
            "IrOp = Tuple[str, str, List[str]]\n\n\n"
            "def detect_loop_invariants(\n"
            "    defined_outside: Set[str], body: List[IrOp]\n"
            ") -> Tuple[List[str], List[IrOp]]:\n"
            '    """Identify pure single-def loop-invariant instructions safe to hoist out of a loop."""\n'
            "    def_counts = Counter(dst for dst, _, _ in body)\n"
            "    loop_defs = set(def_counts.keys())\n"
            "    impure = {'load', 'store', 'call'}\n"
            "    inv_set: Set[str] = set()\n"
            "    inv_order: List[str] = []\n"
            "    def is_const_or_out(a: str) -> bool:\n"
            "        if a.lstrip('-').isdigit():\n"
            "            return True\n"
            "        return (a in defined_outside and a not in loop_defs) or (a in inv_set)\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for dst, op, args in body:\n"
            "            if dst in inv_set or op in impure or def_counts[dst] != 1:\n"
            "                continue\n"
            "            if all(is_const_or_out(a) for a in args):\n"
            "                inv_set.add(dst)\n"
            "                inv_order.append(dst)\n"
            "                changed = True\n"
            "    rem = [st for st in body if st[0] not in inv_set]\n"
            "    return inv_order, rem\n"
        ),
    ),
    _mk_b5(
        "comp_earley_tiny_cfg_recognize",
        "parsing_compilers",
        "hard",
        "Earley Chart Parser Recognizer for Left-Recursive & Ambiguous CFGs",
        "Implement `earley_accepts(grammar: dict[str, list[list[str]]], start: str, tokens: list[str]) -> bool` using predictor/scanner/completer chart sets `chart[0..N]` (handling nullable/epsilon `[]` rules and left recursion without infinite loops!) returning whether `(start -> ... . , 0)` completes in `chart[len(tokens)]`.",
        "earley_accepts",
        "O(N^3) Earley chart worst-case and O(N^2) space",
        ["compilers", "earley", "left-recursion", "cfg"],
        [
            "g = {'E': [['E', '+', 'n'], ['n']]}\nassert earley_accepts(g, 'E', ['n', '+', 'n', '+', 'n']) is True",
            "g = {'S': [['A', 'B']], 'A': [['a'], []], 'B': [['b'], []]}\nassert earley_accepts(g, 'S', []) is True and earley_accepts(g, 'S', ['b']) is True",
            "g = {'E': [['E', '+', 'E'], ['(', 'E', ')'], ['x']]}\nassert earley_accepts(g, 'E', ['(', 'x', '+', 'x', ')']) is True",
            "g = {'S': [['a', 'S', 'b'], []]}\nassert earley_accepts(g, 'S', ['a', 'a', 'b']) is False",
            "assert earley_accepts({'S': [['a']]}, 'S', ['a']) is True",
        ],
        (
            "1. Represent each chart item as `(lhs, tuple(rhs), dot_pos, origin)` inside `chart[k]` using deduplicating sets + index lists.\n"
            "2. Aycock-Horspool nullable-completion invariant: on Predictor (`next_sym` nonterminal), in addition to seeding `(next_sym, prod, 0, k)`, immediately advance `dot_pos + 1` in `chart[k]` if `next_sym` has already been seen nullable so epsilon derivations (`A ->`) never stall!\n"
            "3. Scan terminal matches into `chart[k+1]` and complete completed items back into `chart[origin]`.\n"
            "4. Complexity: O(N^3) worst-case time and O(N^2) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n"
            "Item = Tuple[str, Tuple[str, ...], int, int]\n\n\n"
            "def earley_accepts(\n"
            "    grammar: Dict[str, List[List[str]]], start: str, tokens: List[str]\n"
            ") -> bool:\n"
            '    """Recognize tokens under arbitrary (even left-recursive/nullable) CFGs via Earley chart."""\n'
            "    n = len(tokens)\n"
            "    charts: List[List[Item]] = [[] for _ in range(n + 1)]\n"
            "    seen: List[Set[Item]] = [set() for _ in range(n + 1)]\n"
            "    def add_item(k: int, it: Item) -> None:\n"
            "        if it not in seen[k]:\n"
            "            seen[k].add(it)\n"
            "            charts[k].append(it)\n"
            "    for rhs in grammar.get(start, []):\n"
            "        add_item(0, (start, tuple(rhs), 0, 0))\n"
            "    for k in range(n + 1):\n"
            "        idx = 0\n"
            "        nullable: Set[str] = set()\n"
            "        while idx < len(charts[k]):\n"
            "            lhs, rhs, dot, orig = charts[k][idx]\n"
            "            idx += 1\n"
            "            if dot == len(rhs):\n"
            "                if orig == k:\n"
            "                    nullable.add(lhs)\n"
            "                for p_lhs, p_rhs, p_dot, p_orig in list(charts[orig]):\n"
            "                    if p_dot < len(p_rhs) and p_rhs[p_dot] == lhs:\n"
            "                        add_item(k, (p_lhs, p_rhs, p_dot + 1, p_orig))\n"
            "            else:\n"
            "                sym = rhs[dot]\n"
            "                if sym in grammar:\n"
            "                    for p_rhs in grammar[sym]:\n"
            "                        add_item(k, (sym, tuple(p_rhs), 0, k))\n"
            "                    if sym in nullable:\n"
            "                        add_item(k, (lhs, rhs, dot + 1, orig))\n"
            "                elif k < n and tokens[k] == sym:\n"
            "                    add_item(k + 1, (lhs, rhs, dot + 1, orig))\n"
            "    return any(lhs == start and dot == len(rhs) and orig == 0 for lhs, rhs, dot, orig in charts[n])\n"
        ),
    ),
    _mk_b5(
        "comp_nfa_to_dfa_minimize_hopcroft",
        "parsing_compilers",
        "medium",
        "DFA State Minimization via Iterative Partition Refinement",
        "Given alphabet `alpha: list[str]`, `states: list[int]`, transition table `delta: dict[tuple[int, str], int]`, `start: int`, and `accepting: set[int]`, compute minimal equivalent DFA state count and minimized acceptance check on sample strings `(min_state_count, is_accepted(s))` via partition refinement.",
        "minimize_dfa_count_and_run",
        "O(|alpha| * S^2) refinement time and O(S) space",
        ["compilers", "dfa", "minimization", "automata"],
        [
            "delta = {(0, 'a'): 1, (0, 'b'): 2, (1, 'a'): 1, (1, 'b'): 2, (2, 'a'): 2, (2, 'b'): 1}\ncnt, ok = minimize_dfa_count_and_run(['a', 'b'], [0, 1, 2], delta, 0, {1, 2}, 'aba')\nassert cnt == 2 and ok is True",
            "delta = {(0, '0'): 0, (0, '1'): 1, (1, '0'): 2, (1, '1'): 1, (2, '0'): 2, (2, '1'): 2}\ncnt, ok = minimize_dfa_count_and_run(['0', '1'], [0, 1, 2], delta, 0, {1}, '01')\nassert cnt == 3 and ok is True",
            "cnt, ok = minimize_dfa_count_and_run(['a'], [0], {(0, 'a'): 0}, 0, set(), 'aa'); assert cnt == 1 and ok is False",
            "delta = {(0, 'x'): 1, (1, 'x'): 1, (2, 'x'): 1}\ncnt, ok = minimize_dfa_count_and_run(['x'], [0, 1, 2], delta, 0, {1}, 'x'); assert cnt == 2 and ok is True",
            "assert minimize_dfa_count_and_run(['a'], [0], {(0, 'a'): 0}, 0, {0}, '') == (1, True)",
        ],
        (
            "1. First trim unreachable states via BFS from `start` so dead disconnected states never bloat minimal state count!\n"
            "2. Myhill-Nerode partition refinement invariant: initialize `[accepting, non-accepting]` groups and refine whenever two states in the same group transition on some symbol `c` into different current equivalence classes until fixed point!\n"
            "3. Simulate `word` cleanly on the minimized transition graph.\n"
            "4. Complexity: O(|alpha| * S^2) time and O(S) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def minimize_dfa_count_and_run(\n"
            "    alpha: List[str],\n"
            "    states: List[int],\n"
            "    delta: Dict[Tuple[int, str], int],\n"
            "    start: int,\n"
            "    accepting: Set[int],\n"
            "    word: str,\n"
            ") -> Tuple[int, bool]:\n"
            '    """Minimize reachable DFA states by Myhill-Nerode partition refinement and run word."""\n'
            "    reach: Set[int] = {start}\n"
            "    q = deque([start])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for c in alpha:\n"
            "            v = delta.get((u, c))\n"
            "            if v is not None and v not in reach:\n"
            "                reach.add(v)\n"
            "                q.append(v)\n"
            "    acc = {s for s in reach if s in accepting}\n"
            "    non = {s for s in reach if s not in accepting}\n"
            "    parts: List[Set[int]] = [p for p in (acc, non) if p]\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        cls_of = {s: idx for idx, p in enumerate(parts) for s in p}\n"
            "        new_parts: List[Set[int]] = []\n"
            "        for p in parts:\n"
            "            buckets: Dict[Tuple[int, ...], Set[int]] = {}\n"
            "            for s in p:\n"
            "                sig = tuple(cls_of.get(delta.get((s, c), -1), -1) for c in alpha)\n"
            "                buckets.setdefault(sig, set()).add(s)\n"
            "            if len(buckets) > 1:\n"
            "                changed = True\n"
            "            new_parts.extend(buckets.values())\n"
            "        parts = new_parts\n"
            "    cls_of = {s: idx for idx, p in enumerate(parts) for s in p}\n"
            "    cur = cls_of[start]\n"
            "    min_delta = {(cls_of[s], c): cls_of[delta[(s, c)]] for s in reach for c in alpha if (s, c) in delta}\n"
            "    min_acc = {cls_of[s] for s in acc}\n"
            "    for ch in word:\n"
            "        if (cur, ch) not in min_delta:\n"
            "            return len(parts), False\n"
            "        cur = min_delta[(cur, ch)]\n"
            "    return len(parts), cur in min_acc\n"
        ),
    ),
    _mk_b5(
        "comp_glob_to_regex_safe",
        "parsing_compilers",
        "easy",
        "Shell Glob (`*`, `?`, `[abc]`, `**`) to Anchored Python `re` Translator",
        "Convert a POSIX/gitignore-lite glob pattern (`**` matches any path across `/`, `*` matches `[^/]*`, `?` matches `[^/]`, `[abc]`/`[!abc]` matches char class, escaping regex metacharacters `.^$+(){}|\\`) into an anchored regex and return `match_glob_path(pattern: str, path: str) -> bool`.",
        "match_glob_path",
        "O(|pattern| + |path|) compile & match",
        ["compilers", "glob", "regex", "path-matching"],
        [
            "assert match_glob_path('src/**/*.py', 'src/a/b/main.py') is True and match_glob_path('src/*.py', 'src/a/main.py') is False",
            "assert match_glob_path('file_[0-9].txt', 'file_7.txt') is True and match_glob_path('file_[!0-9].txt', 'file_7.txt') is False",
            "assert match_glob_path('v1.0+rc?', 'v1.0+rc1') is True and match_glob_path('v1.0+rc?', 'v1X0+rc1') is False",
            "assert match_glob_path('**/test.py', 'test.py') is True",
            "assert match_glob_path('', '') is True and match_glob_path('', 'a') is False",
        ],
        (
            "1. Scan glob pattern character by character distinguishing `**/` (zero or more directory segments `(?:.+/)?`), `**` (`.*`), `*` (`[^/]*`), and `?` (`[^/]`).\n"
            "2. Regex-safety invariant: escape literal dots/parens/pluses via `re.escape` while carefully translating negated `[!...] -> [^...]` character classes so special characters never corrupt the compiled pattern!\n"
            "3. Anchor full string with `\\A...\\Z`.\n"
            "4. Complexity: O(|pattern| + |path|) time."
        ),
        (
            "import re\n\n\n"
            "def match_glob_path(pattern: str, path: str) -> bool:\n"
            '    """Compile POSIX/gitignore glob (** / * / ? / [!..]) to anchored regex and match path."""\n'
            "    out = [r'\\A']\n"
            "    i, n = 0, len(pattern)\n"
            "    while i < n:\n"
            "        if pattern[i : i + 3] == '**/':\n"
            "            out.append('(?:.+/)?')\n"
            "            i += 3\n"
            "        elif pattern[i : i + 2] == '**':\n"
            "            out.append('.*')\n"
            "            i += 2\n"
            "        elif pattern[i] == '*':\n"
            "            out.append('[^/]*')\n"
            "            i += 1\n"
            "        elif pattern[i] == '?':\n"
            "            out.append('[^/]')\n"
            "            i += 1\n"
            "        elif pattern[i] == '[':\n"
            "            j = i + 1\n"
            "            if j < n and pattern[j] == '!':\n"
            "                j += 1\n"
            "            if j < n and pattern[j] == ']':\n"
            "                j += 1\n"
            "            while j < n and pattern[j] != ']':\n"
            "                j += 1\n"
            "            if j >= n:\n"
            "                out.append(re.escape('['))\n"
            "                i += 1\n"
            "            else:\n"
            "                body = pattern[i + 1 : j]\n"
            "                if body.startswith('!'):\n"
            "                    body = '^' + body[1:]\n"
            "                out.append('[' + body + ']')\n"
            "                i = j + 1\n"
            "        else:\n"
            "            out.append(re.escape(pattern[i]))\n"
            "            i += 1\n"
            "    out.append(r'\\Z')\n"
            "    return re.match(''.join(out), path) is not None\n"
        ),
    ),
    _mk_b5(
        "comp_toml_inline_table_parser",
        "parsing_compilers",
        "medium",
        "TOML-Subset Flat & Dotted-Section Config Parser with Inline Arrays",
        "Parse a TOML subset supporting `#` comments, `[section]` / `[a.b]` nested headers, `key = value` (double/single quoted strings, ints, floats, booleans `true`/`false`, flat arrays `[1, 2, 'x']`) into nested Python `dict[str, Any]`.",
        "parse_toml_subset",
        "O(N) line parser and O(N) AST dict space",
        ["compilers", "toml", "config-parser"],
        [
            "res = parse_toml_subset('[server]\\nport = 8080\\ntls = true\\n[server.db]\\nhosts = [\"a\", \"b\"] # comment'); assert res == {'server': {'port': 8080, 'tls': True, 'db': {'hosts': ['a', 'b']}}}",
            "res = parse_toml_subset('pi = 3.14\\nname = \"forge\"'); assert res == {'pi': 3.14, 'name': 'forge'}",
            "assert parse_toml_subset('# empty\\n   ') == {}",
            "res = parse_toml_subset('[a]\\narr = []\\nflag = false'); assert res == {'a': {'arr': [], 'flag': False}}",
            "ok = False\ntry:\n    parse_toml_subset('bad_line_without_eq')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Strip unquoted `#` trailing comments safely using a quote-aware scanner.\n"
            "2. Dotted-path invariant: walk `[a.b]` section headers by creating nested dicts along `path.split('.')` cleanly without clobbering existing sibling keys!\n"
            "3. Parse scalars (`true`/`false`, `int`, `float`, quoted strings) and bracketed comma-separated arrays.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def _strip_comment(line: str) -> str:\n"
            "    q = ''\n"
            "    for i, ch in enumerate(line):\n"
            "        if q:\n"
            "            if ch == q and (i == 0 or line[i - 1] != '\\\\'):\n"
            "                q = ''\n"
            "        elif ch in ('\"', \"'\"):\n"
            "            q = ch\n"
            "        elif ch == '#':\n"
            "            return line[:i]\n"
            "    return line\n\n\n"
            "def _parse_val(raw: str) -> Any:\n"
            "    s = raw.strip()\n"
            "    if s == 'true':\n"
            "        return True\n"
            "    if s == 'false':\n"
            "        return False\n"
            "    if (s.startswith('\"') and s.endswith('\"')) or (s.startswith(\"'\") and s.endswith(\"'\")):\n"
            "        return s[1:-1]\n"
            "    if s.startswith('[') and s.endswith(']'):\n"
            "        inner = s[1:-1].strip()\n"
            "        return [] if not inner else [_parse_val(x) for x in inner.split(',')]\n"
            "    if '.' in s:\n"
            "        return float(s)\n"
            "    return int(s)\n\n\n"
            "def parse_toml_subset(text: str) -> Dict[str, Any]:\n"
            '    """Parse TOML subset with dotted section headers, comments, scalars, and arrays."""\n'
            "    root: Dict[str, Any] = {}\n"
            "    cur = root\n"
            "    for raw_line in text.splitlines():\n"
            "        line = _strip_comment(raw_line).strip()\n"
            "        if not line:\n"
            "            continue\n"
            "        if line.startswith('[') and line.endswith(']'):\n"
            "            cur = root\n"
            "            for seg in [p.strip() for p in line[1:-1].split('.')]:\n"
            "                cur = cur.setdefault(seg, {})\n"
            "            continue\n"
            "        if '=' not in line:\n"
            "            raise ValueError(f'invalid TOML line: {line}')\n"
            "        k, v = line.split('=', 1)\n"
            "        cur[k.strip()] = _parse_val(v)\n"
            "    return root\n"
        ),
    ),
    _mk_b5(
        "comp_bytecode_register_vm",
        "parsing_compilers",
        "medium",
        "Three-Address Register-Based Bytecode VM (`LOADK`, `ADD`, `MUL`, `CMP`, `JMP`, `JZ`, `RET`)",
        "Execute a 3-address register bytecode program `prog: list[tuple]` (`('LOADK', rd, val)`, `('ADD', rd, r1, r2)`, `('SUB', rd, r1, r2)`, `('MUL', rd, r1, r2)`, `('LT', rd, r1, r2)`, `('JMP', pc)`, `('JZ', r, pc)`, `('RET', r)`) over `16` zero-initialized registers with `max_steps` gas limit, raising `RuntimeError` if gas runs out.",
        "run_register_vm",
        "O(steps) fetch-execute time and O(16) register space",
        ["compilers", "bytecode-vm", "register-machine"],
        [
            "prog = [('LOADK', 0, 5), ('LOADK', 1, 1), ('LOADK', 2, 1), ('LT', 3, 2, 0), ('JZ', 3, 8), ('MUL', 1, 1, 0), ('SUB', 0, 0, 2), ('JMP', 3), ('RET', 1)]\nassert run_register_vm(prog) == 120",
            "assert run_register_vm([('LOADK', 3, 42), ('RET', 3)]) == 42",
            "assert run_register_vm([('LOADK', 0, 10), ('LOADK', 1, 3), ('ADD', 2, 0, 1), ('RET', 2)]) == 13",
            "ok = False\ntry:\n    run_register_vm([('JMP', 0)], max_steps=10)\nexcept RuntimeError:\n    ok = True\nassert ok",
            "assert run_register_vm([('RET', 0)]) == 0",
        ],
        (
            "1. Pre-allocate `regs = [0] * 16` and program counter `pc = 0`.\n"
            "2. Gas-bounded fetch-decode-execute invariant: decrement `gas` per dispatched instruction to halt infinite loops with `RuntimeError`, jumping cleanly on `JMP`/`JZ` or advancing `pc += 1` sequentially!\n"
            "3. Handle `RET` returning `regs[rd]` immediately.\n"
            "4. Complexity: O(steps) time and O(1) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_register_vm(prog: List[Tuple[Any, ...]], max_steps: int = 10000) -> int:\n"
            '    """Execute three-address register bytecode with bounded instruction gas."""\n'
            "    regs = [0] * 16\n"
            "    pc = 0\n"
            "    steps = 0\n"
            "    while 0 <= pc < len(prog):\n"
            "        steps += 1\n"
            "        if steps > max_steps:\n"
            "            raise RuntimeError('VM gas exhausted')\n"
            "        ins = prog[pc]\n"
            "        op = ins[0]\n"
            "        if op == 'LOADK':\n"
            "            regs[ins[1]] = int(ins[2])\n"
            "        elif op == 'ADD':\n"
            "            regs[ins[1]] = regs[ins[2]] + regs[ins[3]]\n"
            "        elif op == 'SUB':\n"
            "            regs[ins[1]] = regs[ins[2]] - regs[ins[3]]\n"
            "        elif op == 'MUL':\n"
            "            regs[ins[1]] = regs[ins[2]] * regs[ins[3]]\n"
            "        elif op == 'LT':\n"
            "            regs[ins[1]] = 1 if regs[ins[2]] < regs[ins[3]] else 0\n"
            "        elif op == 'JMP':\n"
            "            pc = int(ins[1])\n"
            "            continue\n"
            "        elif op == 'JZ':\n"
            "            if regs[ins[1]] == 0:\n"
            "                pc = int(ins[2])\n"
            "                continue\n"
            "        elif op == 'RET':\n"
            "            return regs[ins[1]]\n"
            "        else:\n"
            "            raise ValueError(f'unknown opcode {op}')\n"
            "        pc += 1\n"
            "    return regs[0]\n"
        ),
    ),
    _mk_b5(
        "comp_aho_corasick_lex_longest",
        "parsing_compilers",
        "medium",
        "Lexer Maximal-Munch Rule Tokenizer (`IDENT`, `FLOAT`, `INT`, `OP`, `STR`)",
        "Implement `lex_tiny_lang(src: str) -> list[tuple[str, str]]` skipping whitespace and `//...` line comments while emitting exact longest-match tokens across `FLOAT` (`3.14`), `INT` (`42`), `IDENT`, `STR` (`\"...\"` with `\\\"`), and multi-char operators (`==`, `!=`, `<=`, `>=`, `->`, `+`, `-`, `*`, `/`, `(`, `)`), raising `ValueError` on unknown chars.",
        "lex_tiny_lang",
        "O(N) single-pass scanner and O(T) token list",
        ["compilers", "lexer", "maximal-munch", "tokenization"],
        [
            "assert lex_tiny_lang('fn foo -> 3.14 // skip\\n\"hi\" + 7') == [('IDENT', 'fn'), ('IDENT', 'foo'), ('OP', '->'), ('FLOAT', '3.14'), ('STR', '\"hi\"'), ('OP', '+'), ('INT', '7')]",
            "assert lex_tiny_lang('x <= 10 == 1') == [('IDENT', 'x'), ('OP', '<='), ('INT', '10'), ('OP', '=='), ('INT', '1')]",
            "assert lex_tiny_lang('') == [] and lex_tiny_lang('  // only comment') == []",
            "assert lex_tiny_lang('\"a\\\\\"b\"') == [('STR', '\"a\\\\\"b\"')]",
            "ok = False\ntry:\n    lex_tiny_lang('x @ y')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Pre-compile ordered regex alternatives placing `FLOAT` before `INT` and 2-char ops (`==`, `!=`, `<=`, `>=`, `->`) before 1-char ops.\n"
            "2. Full-coverage lexer invariant: advance a cursor with `master_re.match(src, pos)` rather than `findall` so any unrecognized byte immediately raises `ValueError` instead of being silently skipped!\n"
            "3. Filter whitespace and `//` comments out after advancing `pos`.\n"
            "4. Complexity: O(N) time and O(T) space."
        ),
        (
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "_LEX_RE = re.compile(\n"
            "    r'(?P<WS>\\s+)'\n"
            "    r'|(?P<CMT>//[^\\n]*)'\n"
            "    r'|(?P<STR>\"(?:\\\\.|[^\"\\\\])*\")'\n"
            "    r'|(?P<FLOAT>\\d+\\.\\d+)'\n"
            "    r'|(?P<INT>\\d+)'\n"
            "    r'|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)'\n"
            "    r'|(?P<OP>==|!=|<=|>=|->|[+\\-*/()<>])'\n"
            ")\n\n\n"
            "def lex_tiny_lang(src: str) -> List[Tuple[str, str]]:\n"
            '    """Tokenize source via maximal-munch regex scanner rejecting invalid characters."""\n'
            "    tokens: List[Tuple[str, str]] = []\n"
            "    pos = 0\n"
            "    while pos < len(src):\n"
            "        m = _LEX_RE.match(src, pos)\n"
            "        if m is None:\n"
            "            raise ValueError(f'illegal char at {pos}: {src[pos]!r}')\n"
            "        kind = m.lastgroup\n"
            "        if kind not in ('WS', 'CMT'):\n"
            "            tokens.append((str(kind), m.group()))\n"
            "        pos = m.end()\n"
            "    return tokens\n"
        ),
    ),
    _mk_b5(
        "comp_uri_template_rfc6570_expand",
        "parsing_compilers",
        "easy",
        "RFC 6570 Level-2 URI Template Expander (`{var}`, `{+var}`, `{?a,b}`)",
        "Implement `expand_uri_template(tmpl: str, vars_map: dict[str, str]) -> str` supporting simple percent-encoded expansion `{var}`, reserved pass-through `{+var}`, and query expansion `{?a,b}` omitting undefined keys and joining defined ones with `?k=v&...`.",
        "expand_uri_template",
        "O(L) template scan and O(L) space",
        ["compilers", "uri-template", "rfc6570", "encoding"],
        [
            "assert expand_uri_template('/users/{id}/files/{+path}{?fmt,q}', {'id': 'a b', 'path': 'dir/f.txt', 'q': '1+2'}) == '/users/a%20b/files/dir/f.txt?q=1%2B2'",
            "assert expand_uri_template('/search{?a,b}', {}) == '/search'",
            "assert expand_uri_template('/v1/{missing}/x', {}) == '/v1//x'",
            "assert expand_uri_template('/plain/path', {'x': '1'}) == '/plain/path'",
            "assert expand_uri_template('/items{?a,b}', {'a': '1', 'b': '2'}) == '/items?a=1&b=2'",
        ],
        (
            "1. Implement RFC 3986 unreserved percent-encoding (`A-Za-z0-9-._~`) plus reserved pass-through (`+` mode keeps `/`, `:`, `?`, `#`, `&`, `=`).\n"
            "2. Query-join invariant: in `{?k1,k2}`, skip keys absent from `vars_map` completely so `?` is emitted ONLY when at least one key exists, joining valid `k=enc(v)` pairs with `&`!\n"
            "3. Handle literal segments verbatim.\n"
            "4. Complexity: O(|output|) time and space."
        ),
        (
            "import re\n"
            "from typing import Dict\n\n\n"
            "def _pct(s: str, keep_reserved: bool = False) -> str:\n"
            "    safe = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~')\n"
            "    if keep_reserved:\n"
            "        safe |= set(':/?#[]@!$&\\'()*+,;=')\n"
            "    out = []\n"
            "    for ch in s:\n"
            "        if ch in safe:\n"
            "            out.append(ch)\n"
            "        else:\n"
            "            for b in ch.encode('utf-8'):\n"
            "                out.append(f'%{b:02X}')\n"
            "    return ''.join(out)\n\n\n"
            "def expand_uri_template(tmpl: str, vars_map: Dict[str, str]) -> str:\n"
            '    """Expand RFC 6570 Level-2 URI templates ({var}, {+var}, {?a,b}) cleanly."""\n'
            "    def repl(m: re.Match[str]) -> str:\n"
            "        expr = m.group(1)\n"
            "        if expr.startswith('?'):\n"
            "            pairs = [f'{k}={_pct(vars_map[k])}' for k in expr[1:].split(',') if k in vars_map]\n"
            "            return ('?' + '&'.join(pairs)) if pairs else ''\n"
            "        if expr.startswith('+'):\n"
            "            vals = [_pct(vars_map[k], True) for k in expr[1:].split(',') if k in vars_map]\n"
            "            return ','.join(vals)\n"
            "        vals = [_pct(vars_map[k], False) for k in expr.split(',') if k in vars_map]\n"
            "        return ','.join(vals)\n"
            "    return re.sub(r'\\{([^}]+)\\}', repl, tmpl)\n"
        ),
    ),
    _mk_b5(
        "comp_peg_csv_escape_dialect",
        "parsing_compilers",
        "easy",
        "RFC-4180 CSV Writer & Formula-Injection Spreadsheet Safe Escaper",
        "Serialize `rows: list[list[str]]` into RFC-4180 CSV lines (`\\n` joined), quoting fields containing `,`, `\"`, `\\n`, or `\\r` by doubling quotes, AND optionally neutralizing spreadsheet DDE formula injection (`=`, `+`, `-`, `@`, `\\t`, `\\r`) by prefixing a single quote `'` when `neutralize_formulas=True`.",
        "serialize_safe_csv",
        "O(N) cell scan and O(N) output string",
        ["compilers", "csv", "formula-injection", "serialization"],
        [
            "assert serialize_safe_csv([['name', 'val'], ['a,b', '\"hi\"'], ['x', '=CMD()']], True) == 'name,val\\n\"a,b\",\"\"\"hi\"\"\"\\nx,\\'=CMD()'",
            "assert serialize_safe_csv([['x', '=1+1']], False) == 'x,=1+1'",
            "assert serialize_safe_csv([], True) == ''",
            "assert serialize_safe_csv([['line1\\nline2']], True) == '\"line1\\nline2\"'",
            "assert serialize_safe_csv([['ok', '-5']], True) == \"ok,'-5\"",
        ],
        (
            "1. Pre-sanitize leading formula trigger characters `=`, `+`, `-`, `@`, `\\t`, `\\r` BEFORE CSV quoting when `neutralize_formulas=True`.\n"
            "2. CSV escaping invariant: any cell containing `,`, `\"`, `\\n`, or `\\r` (after optional formula prefixing) gets wrapped in `\"...\"` with internal `\"` doubled to `\"\"` so Excel/LibreOffice parse both harmlessly and accurately!\n"
            "3. Handle empty tables cleanly.\n"
            "4. Complexity: O(total_chars) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def serialize_safe_csv(rows: List[List[str]], neutralize_formulas: bool = True) -> str:\n"
            '    """Serialize rows to RFC-4180 CSV while optionally neutralizing spreadsheet formula triggers."""\n'
            "    if not rows:\n"
            "        return ''\n"
            "    triggers = ('=', '+', '-', '@', '\\t', '\\r')\n"
            "    lines: List[str] = []\n"
            "    for row in rows:\n"
            "        cells: List[str] = []\n"
            "        for raw in row:\n"
            "            s = str(raw)\n"
            "            if neutralize_formulas and s and s[0] in triggers:\n"
            "                s = \"'\" + s\n"
            "            if any(c in s for c in (',', '\"', '\\n', '\\r')):\n"
            "                s = '\"' + s.replace('\"', '\"\"') + '\"'\n"
            "            cells.append(s)\n"
            "        lines.append(','.join(cells))\n"
            "    return '\\n'.join(lines)\n"
        ),
    ),
    _mk_b5(
        "comp_yaml_mini_indent_loader",
        "parsing_compilers",
        "medium",
        "Indentation-Based YAML-Subset Parser (Nested Mappings, Lists & Scalars)",
        "Parse an indentation-driven YAML subset (`key: val`, nested `key:\\n  sub: ...`, `- item` sequences, `#` comments, ints/floats/booleans/strings) into nested Python `dict`/`list` objects, raising `ValueError` on inconsistent dedent indentation.",
        "parse_yaml_subset",
        "O(N) stack-based parser and O(N) AST space",
        ["compilers", "yaml", "offside-rule", "parser"],
        [
            "txt = 'app:\\n  name: forge\\n  ports:\\n    - 80\\n    - 443\\n  debug: true'\nassert parse_yaml_subset(txt) == {'app': {'name': 'forge', 'ports': [80, 443], 'debug': True}}",
            "assert parse_yaml_subset('# only comment\\n') == {}",
            "assert parse_yaml_subset('- alpha\\n- 42\\n- false') == ['alpha', 42, False]",
            "assert parse_yaml_subset('a: 1.5\\nb: \"hello\"') == {'a': 1.5, 'b': 'hello'}",
            "ok = False\ntry:\n    parse_yaml_subset('a:\\n    b: 1\\n  c: 2')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Pre-tokenize non-empty, non-comment lines as `(indent, body)` tuples.\n"
            "2. Offside-rule invariant: recursively parse blocks anchored at `base_indent = lines[pos][0]`, building either a `list` when lines start with `'- '` or a `dict` on `key: val`, raising `ValueError` if an unexpected dedent falls between active stack levels!\n"
            "3. Parse scalars (`true`/`false`, ints, floats, quoted strings) cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def _yaml_scalar(s: str) -> Any:\n"
            "    v = s.strip()\n"
            "    if v in ('true', 'True'):\n"
            "        return True\n"
            "    if v in ('false', 'False'):\n"
            "        return False\n"
            "    if (v.startswith('\"') and v.endswith('\"')) or (v.startswith(\"'\") and v.endswith(\"'\")):\n"
            "        return v[1:-1]\n"
            "    if v.lstrip('-').isdigit():\n"
            "        return int(v)\n"
            "    try:\n"
            "        return float(v)\n"
            "    except ValueError:\n"
            "        return v\n\n\n"
            "def parse_yaml_subset(text: str) -> Any:\n"
            '    """Parse indentation-based YAML subset supporting nested mappings, sequences, and scalars."""\n'
            "    lines: List[Tuple[int, str]] = []\n"
            "    for raw in text.splitlines():\n"
            "        stripped = raw.split('#', 1)[0].rstrip()\n"
            "        if not stripped:\n"
            "            continue\n"
            "        indent = len(stripped) - len(stripped.lstrip(' '))\n"
            "        lines.append((indent, stripped.lstrip(' ')))\n"
            "    if not lines:\n"
            "        return {}\n"
            "    pos = 0\n"
            "    def parse_block(min_ind: int) -> Any:\n"
            "        nonlocal pos\n"
            "        base = lines[pos][0]\n"
            "        if base < min_ind:\n"
            "            raise ValueError('bad indent')\n"
            "        if lines[pos][1].startswith('- '):\n"
            "            arr: List[Any] = []\n"
            "            while pos < len(lines) and lines[pos][0] == base and lines[pos][1].startswith('- '):\n"
            "                item = lines[pos][1][2:].strip()\n"
            "                pos += 1\n"
            "                arr.append(_yaml_scalar(item) if item else parse_block(base + 1))\n"
            "            if pos < len(lines) and lines[pos][0] > min_ind and lines[pos][0] < base:\n"
            "                raise ValueError('misaligned dedent')\n"
            "            return arr\n"
            "        obj: dict[str, Any] = {}\n"
            "        while pos < len(lines) and lines[pos][0] == base:\n"
            "            body = lines[pos][1]\n"
            "            if ':' not in body:\n"
            "                raise ValueError(f'missing colon: {body}')\n"
            "            k, rest = body.split(':', 1)\n"
            "            pos += 1\n"
            "            rest = rest.strip()\n"
            "            if rest:\n"
            "                obj[k.strip()] = _yaml_scalar(rest)\n"
            "            elif pos < len(lines) and lines[pos][0] > base:\n"
            "                obj[k.strip()] = parse_block(base + 1)\n"
            "            else:\n"
            "                obj[k.strip()] = None\n"
            "        if pos < len(lines) and lines[pos][0] >= min_ind and lines[pos][0] != base:\n"
            "            raise ValueError('inconsistent indentation')\n"
            "        return obj\n"
            "    out = parse_block(0)\n"
            "    if pos != len(lines):\n"
            "        raise ValueError('trailing unparsed block')\n"
            "    return out\n"
        ),
    ),
    _mk_b5(
        "comp_wasm_leb128_signed_varint",
        "parsing_compilers",
        "medium",
        "WebAssembly Signed SLEB128 Variable-Length Integer Encoder & Decoder",
        "Implement `encode_sleb128(n: int) -> bytes` and `decode_sleb128(buf: bytes) -> tuple[int, int]` (returning `(value, bytes_consumed)`) supporting arbitrary negative and positive signed integers with proper sign-bit (`0x40`) termination checks.",
        "decode_sleb128",
        "O(bits / 7) encoding/decoding time and space",
        ["compilers", "wasm", "leb128", "binary-codec"],
        [
            "b = encode_sleb128(-624485); assert b == bytes.fromhex('9bf159') and decode_sleb128(b) == (-624485, 3)",
            "assert encode_sleb128(0) == b'\\x00' and decode_sleb128(b'\\x00\\xff') == (0, 1)",
            "assert encode_sleb128(-1) == b'\\x7f' and decode_sleb128(b'\\x7f') == (-1, 1)",
            "assert encode_sleb128(64) == bytes.fromhex('c000') and decode_sleb128(bytes.fromhex('c000')) == (64, 2)",
            "ok = False\ntry:\n    decode_sleb128(b'\\x80')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. In `encode_sleb128`, emit 7-bit chunks `(n & 0x7F)` shifting arithmetically `n >>= 7`.\n"
            "2. Sign-extension termination invariant: terminate when `(n == 0 and (byte & 0x40) == 0)` OR `(n == -1 and (byte & 0x40) != 0)` so positive numbers with bit-6 set (like `64`) get a `0x00` sign byte and `-1` collapses cleanly to `0x7F`!\n"
            "3. On decode, sign-extend remaining bits if final chunk's `0x40` bit is set, raising `ValueError` on truncated input.\n"
            "4. Complexity: O(bits / 7) time and space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def encode_sleb128(n: int) -> bytes:\n"
            '    """Encode signed integer using WebAssembly/DWARF SLEB128 variable-length format."""\n'
            "    out = bytearray()\n"
            "    more = True\n"
            "    while more:\n"
            "        byte = n & 0x7F\n"
            "        n >>= 7\n"
            "        sign_set = (byte & 0x40) != 0\n"
            "        if (n == 0 and not sign_set) or (n == -1 and sign_set):\n"
            "            more = False\n"
            "        else:\n"
            "            byte |= 0x80\n"
            "        out.append(byte)\n"
            "    return bytes(out)\n\n\n"
            "def decode_sleb128(buf: bytes) -> Tuple[int, int]:\n"
            '    """Decode SLEB128 signed integer returning (value, bytes_consumed)."""\n'
            "    res = 0\n"
            "    shift = 0\n"
            "    for idx, b in enumerate(buf):\n"
            "        res |= (b & 0x7F) << shift\n"
            "        shift += 7\n"
            "        if (b & 0x80) == 0:\n"
            "            if b & 0x40:\n"
            "                res -= 1 << shift\n"
            "            return res, idx + 1\n"
            "    raise ValueError('truncated SLEB128')\n"
        ),
    ),
    _mk_b5(
        "comp_source_map_vlq_encoder",
        "parsing_compilers",
        "medium",
        "JavaScript SourceMap Base64-VLQ Signed Tuple Encoder & Decoder",
        "Implement `encode_vlq(nums: list[int]) -> str` and `decode_vlq(s: str) -> list[int]` implementing the Source Map v3 Base64-VLQ format (sign bit in LSB `0`, 4 value bits + continuation bit `0x20` on the first 6-bit Base64 digit, 5 value bits + continuation bit on subsequent digits).",
        "decode_vlq",
        "O(digits) encode/decode time and space",
        ["compilers", "source-map", "vlq", "base64"],
        [
            "assert encode_vlq([0, 0, 0, 0]) == 'AAAA' and decode_vlq('AAAA') == [0, 0, 0, 0]",
            "assert encode_vlq([-1, 1, 16, -16]) == 'DCgBhB' and decode_vlq('DCgBhB') == [-1, 1, 16, -16]",
            "assert decode_vlq(encode_vlq([1234, -5678, 0, 42])) == [1234, -5678, 0, 42]",
            "assert encode_vlq([]) == '' and decode_vlq('') == []",
            "ok = False\ntry:\n    decode_vlq('g')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Map signed integer `v` into sign-LSB unsigned form `u = ((-v) << 1) | 1 if v < 0 else (v << 1)`.\n"
            "2. Base64-VLQ invariant: emit 5-bit chunks `u & 0x1F`, setting continuation bit `0x20` while `(u >> 5) > 0`, and map each 6-bit group through `ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/`!\n"
            "3. On decode, reconstruct each integer until encountering a digit without `0x20`, raising `ValueError` on trailing unfinished continuation.\n"
            "4. Complexity: O(digits) time and space."
        ),
        (
            "from typing import List\n\n"
            "_B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'\n"
            "_INV = {c: i for i, c in enumerate(_B64)}\n\n\n"
            "def encode_vlq(nums: List[int]) -> str:\n"
            '    """Encode signed integers into Source Map v3 Base64-VLQ string."""\n'
            "    out: List[str] = []\n"
            "    for v in nums:\n"
            "        u = ((-v) << 1) | 1 if v < 0 else (v << 1)\n"
            "        while True:\n"
            "            digit = u & 0x1F\n"
            "            u >>= 5\n"
            "            if u > 0:\n"
            "                digit |= 0x20\n"
            "            out.append(_B64[digit])\n"
            "            if u == 0:\n"
            "                break\n"
            "    return ''.join(out)\n\n\n"
            "def decode_vlq(s: str) -> List[int]:\n"
            '    """Decode Source Map v3 Base64-VLQ string back into signed integer list."""\n'
            "    out: List[int] = []\n"
            "    acc = 0\n"
            "    shift = 0\n"
            "    in_num = False\n"
            "    for ch in s:\n"
            "        if ch not in _INV:\n"
            "            raise ValueError(f'bad base64 char {ch!r}')\n"
            "        in_num = True\n"
            "        val = _INV[ch]\n"
            "        cont = (val & 0x20) != 0\n"
            "        acc += (val & 0x1F) << shift\n"
            "        shift += 5\n"
            "        if not cont:\n"
            "            neg = (acc & 1) == 1\n"
            "            mag = acc >> 1\n"
            "            out.append(-mag if neg else mag)\n"
            "            acc = 0\n"
            "            shift = 0\n"
            "            in_num = False\n"
            "    if in_num:\n"
            "        raise ValueError('truncated VLQ sequence')\n"
            "    return out\n"
        ),
    ),
    _mk_b5(
        "comp_semver_npm_caret_tilde",
        "parsing_compilers",
        "easy",
        "npm/Cargo SemVer Caret (`^`) & Tilde (`~`) Constraint Satisfier",
        "Given `versions: list[str]` (`MAJOR.MINOR.PATCH`) and a constraint string (`^1.2.3`, `~1.2.3`, `>=1.2.0`, or exact `1.2.3`; `^0.2.3` locks minor `[0.2.3, 0.3.0)` and `^0.0.3` locks patch `[0.0.3, 0.0.4)` per npm/Cargo rules!), return the highest matching version string or `None`.",
        "pick_highest_semver",
        "O(V log V) parse & compare",
        ["compilers", "semver", "package-manager", "constraints"],
        [
            "assert pick_highest_semver(['1.2.2', '1.2.3', '1.9.0', '2.0.0'], '^1.2.3') == '1.9.0'",
            "assert pick_highest_semver(['0.2.3', '0.2.9', '0.3.0'], '^0.2.3') == '0.2.9'",
            "assert pick_highest_semver(['0.0.3', '0.0.4'], '^0.0.3') == '0.0.3'",
            "assert pick_highest_semver(['1.2.3', '1.2.9', '1.3.0'], '~1.2.3') == '1.2.9'",
            "assert pick_highest_semver(['1.0.0'], '>=2.0.0') is None",
        ],
        (
            "1. Parse `MAJOR.MINOR.PATCH` tuples cleanly.\n"
            "2. Leftmost non-zero caret invariant: `^M.m.p` requires `>= (M, m, p)` and `< (M+1, 0, 0)` when `M > 0`, `< (0, m+1, 0)` when `M == 0 and m > 0`, and `< (0, 0, p+1)` when `M == m == 0`; `~M.m.p` fixes `(M, m)` up to `< (M, m+1, 0)`!\n"
            "3. Return `max` matching tuple formatted back to string or `None`.\n"
            "4. Complexity: O(V) single-pass max scan."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def _pv(s: str) -> Tuple[int, int, int]:\n"
            "    a, b, c = s.strip().split('.')\n"
            "    return int(a), int(b), int(c)\n\n\n"
            "def pick_highest_semver(versions: List[str], spec: str) -> Optional[str]:\n"
            '    """Return highest SemVer string satisfying npm/Cargo ^, ~, >=, or exact spec."""\n'
            "    sp = spec.strip()\n"
            "    if sp.startswith('^'):\n"
            "        M, m, p = _pv(sp[1:])\n"
            "        lo = (M, m, p)\n"
            "        hi = (M + 1, 0, 0) if M > 0 else ((0, m + 1, 0) if m > 0 else (0, 0, p + 1))\n"
            "    elif sp.startswith('~'):\n"
            "        M, m, p = _pv(sp[1:])\n"
            "        lo, hi = (M, m, p), (M, m + 1, 0)\n"
            "    elif sp.startswith('>='):\n"
            "        lo, hi = _pv(sp[2:]), (10**9, 0, 0)\n"
            "    else:\n"
            "        t = _pv(sp)\n"
            "        lo, hi = t, (t[0], t[1], t[2] + 1)\n"
            "    matches = [v for v in versions if lo <= _pv(v) < hi]\n"
            "    return max(matches, key=_pv) if matches else None\n"
        ),
    ),
    _mk_b5(
        "comp_css_selector_parser_ast",
        "parsing_compilers",
        "medium",
        "Compound CSS Selector Tokenizer & Combinator Specificity Tuple `(a, b, c)`",
        "Parse a CSS selector (handling `#id`, `.class`, `tag`, `[attr=val]`, `:hover` pseudo-class, `::before` pseudo-element, combinators ` `, `>`, `+`, `~`, and `:not(...)` whose inner selector adds specificity WITHOUT `:not` itself counting!) into `(id_cnt, class_attr_pseudo_cnt, type_pseudoelem_cnt)`.",
        "css_selector_specificity",
        "O(L) single-pass scanner and O(1) space",
        ["compilers", "css", "specificity", "parser"],
        [
            "assert css_selector_specificity('div#main.card > a.btn:hover::before') == (1, 3, 3)",
            "assert css_selector_specificity('ul li:not(.active, #x) *') == (1, 1, 2)",
            "assert css_selector_specificity('*') == (0, 0, 0)",
            "assert css_selector_specificity('input[type=\"text\"][required]') == (0, 2, 1)",
            "assert css_selector_specificity('') == (0, 0, 0)",
        ],
        (
            "1. Scan left-to-right handling bracketed `[...]` attribute predicates, `::` pseudo-elements, `:` pseudo-classes, `#id`, `.class`, `*` universal, and tag identifiers.\n"
            "2. CSS Selectors Level 4 invariant: `:not(...)` contributes zero weight of its own while recursively summing the specificity of its highest/inner compound selectors (and `*` + combinators contribute `(0, 0, 0)`)!\n"
            "3. Handle quoted bracket attributes safely so `[data-x='#notanid']` isn't miscounted.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def css_selector_specificity(sel: str) -> Tuple[int, int, int]:\n"
            '    """Compute CSS specificity (IDs, classes/attrs/pseudo-classes, elements/pseudo-elements)."""\n'
            "    a = b = c = 0\n"
            "    i, n = 0, len(sel)\n"
            "    def read_ident(k: int) -> int:\n"
            "        while k < n and (sel[k].isalnum() or sel[k] in '-_'):\n"
            "            k += 1\n"
            "        return k\n"
            "    while i < n:\n"
            "        ch = sel[i]\n"
            "        if ch in ' \\t\\n>+~,*':\n"
            "            i += 1\n"
            "        elif ch == '#':\n"
            "            a += 1\n"
            "            i = read_ident(i + 1)\n"
            "        elif ch == '.':\n"
            "            b += 1\n"
            "            i = read_ident(i + 1)\n"
            "        elif ch == '[':\n"
            "            b += 1\n"
            "            while i < n and sel[i] != ']':\n"
            "                i += 1\n"
            "            i += 1\n"
            "        elif ch == ':':\n"
            "            if i + 1 < n and sel[i + 1] == ':':\n"
            "                c += 1\n"
            "                i = read_ident(i + 2)\n"
            "            else:\n"
            "                j = read_ident(i + 1)\n"
            "                name = sel[i + 1 : j].lower()\n"
            "                if name == 'not' and j < n and sel[j] == '(':\n"
            "                    depth, k = 1, j + 1\n"
            "                    while k < n and depth > 0:\n"
            "                        if sel[k] == '(':\n"
            "                            depth += 1\n"
            "                        elif sel[k] == ')':\n"
            "                            depth -= 1\n"
            "                        k += 1\n"
            "                    sa, sb, sc = css_selector_specificity(sel[j + 1 : k - 1])\n"
            "                    a, b, c = a + sa, b + sb, c + sc\n"
            "                    i = k\n"
            "                else:\n"
            "                    b += 1\n"
            "                    i = j\n"
            "        else:\n"
            "            j = read_ident(i)\n"
            "            if j > i:\n"
            "                c += 1\n"
            "                i = j\n"
            "            else:\n"
            "                i += 1\n"
            "    return a, b, c\n"
        ),
    ),
    _mk_b5(
        "comp_ini_interpolated_vars",
        "parsing_compilers",
        "easy",
        "INI Config Parser with Cycle-Checked `%(var)s` Placeholder Interpolation",
        "Parse `[section]` INI text with `key = val` pairs and `%(other_key)s` interpolations resolving keys first from the same section then `[DEFAULT]`, detecting interpolation cycles with `ValueError`.",
        "parse_ini_interpolated",
        "O(K * depth) resolution and O(K) space",
        ["compilers", "ini", "interpolation", "cycle-detection"],
        [
            "txt = '[DEFAULT]\\nhost = localhost\\n[api]\\nport = 8080\\nurl = http://%(host)s:%(port)s/v1'\nassert parse_ini_interpolated(txt)['api']['url'] == 'http://localhost:8080/v1'",
            "txt = '[s]\\na = %(b)s\\nb = %(a)s'\nok = False\ntry:\n    parse_ini_interpolated(txt)\nexcept ValueError:\n    ok = True\nassert ok",
            "assert parse_ini_interpolated('# blank') == {}",
            "txt = '[s]\\nx = hi'\nassert parse_ini_interpolated(txt) == {'s': {'x': 'hi'}}",
            "ok = False\ntry:\n    parse_ini_interpolated('[s]\\nx = %(missing)s')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Parse raw sections (`DEFAULT` fallback + named sections) stripping `;` / `#` full-line comments.\n"
            "2. Cycle-safe recursive expansion invariant: pass `visiting: set[str]` during recursive `re.sub(r'%\\(([^)]+)\\)s', ...)` resolution so mutual references (`a -> b -> a`) abort cleanly with `ValueError` instead of hitting Python recursion limits!\n"
            "3. Omit `[DEFAULT]` wrapper from output unless empty or populated explicitly as fallback.\n"
            "4. Complexity: O(total_chars * expansion_depth) time."
        ),
        (
            "import re\n"
            "from typing import Dict, Set\n\n\n"
            "def parse_ini_interpolated(text: str) -> Dict[str, Dict[str, str]]:\n"
            '    """Parse INI config with DEFAULT fallback and cycle-checked %(var)s interpolation."""\n'
            "    raw: Dict[str, Dict[str, str]] = {}\n"
            "    defaults: Dict[str, str] = {}\n"
            "    cur = defaults\n"
            "    for line in text.splitlines():\n"
            "        s = line.strip()\n"
            "        if not s or s.startswith(('#', ';')):\n"
            "            continue\n"
            "        if s.startswith('[') and s.endswith(']'):\n"
            "            sec = s[1:-1].strip()\n"
            "            cur = defaults if sec == 'DEFAULT' else raw.setdefault(sec, {})\n"
            "            continue\n"
            "        if '=' not in s:\n"
            "            raise ValueError(f'bad INI line: {s}')\n"
            "        k, v = s.split('=', 1)\n"
            "        cur[k.strip()] = v.strip()\n"
            "    def resolve(sec: Dict[str, str], key: str, seen: Set[str]) -> str:\n"
            "        if key in seen:\n"
            "            raise ValueError(f'interpolation cycle on {key}')\n"
            "        val = sec.get(key, defaults.get(key))\n"
            "        if val is None:\n"
            "            raise ValueError(f'missing key {key}')\n"
            "        seen2 = seen | {key}\n"
            "        return re.sub(r'%\\(([^)]+)\\)s', lambda m: resolve(sec, m.group(1), seen2), val)\n"
            "    out: Dict[str, Dict[str, str]] = {}\n"
            "    for sname, sdict in raw.items():\n"
            "        out[sname] = {k: resolve(sdict, k, set()) for k in sdict}\n"
            "    return out\n"
        ),
    ),
    _mk_b5(
        "comp_regex_nfa_dot_star_plus",
        "parsing_compilers",
        "medium",
        "Linear-Time Thompson NFA Regex Engine (`literal`, `.`, `*`, `+`, `?`, `|`)",
        "Compile a regular expression supporting concatenation, `.` wildcard, `*`, `+`, `?`, `|` alternation, and `(...)` grouping into a Glushkov/Thompson NFA and return `nfa_fullmatch(pattern: str, text: str) -> bool` in guaranteed `O(|pattern| * |text|)` worst-case time (zero ReDoS backtracking!).",
        "nfa_fullmatch",
        "O(|P| * |T|) worst-case ReDoS-free simulation",
        ["compilers", "regex", "thompson-nfa", "redos-free"],
        [
            "assert nfa_fullmatch('(a+)+b', 'aaaaaaaaaaaaaac') is False",
            "assert nfa_fullmatch('(ab|cd)+e?', 'abcdabe') is True",
            "assert nfa_fullmatch('a.c*', 'ax') is True and nfa_fullmatch('a.c*', 'accc') is True",
            "assert nfa_fullmatch('a|b', 'a') is True and nfa_fullmatch('a|b', 'c') is False",
            "assert nfa_fullmatch('a*', '') is True and nfa_fullmatch('a+', '') is False",
        ],
        (
            "1. Parse regex with recursive descent (`alt -> seq -> rep -> atom`) constructing Thompson NFA fragments with explicit `None`-epsilon edges and character/wildcard transitions.\n"
            "2. Zero-ReDoS bitset/set invariant: advance the ENTIRE set of active NFA states across `epsilon_closure` after each input character of `text`, bounding work strictly by `O(|states|)` per character so `(a+)+b` on non-matching input never blows up exponentially!\n"
            "3. Check if `accept_state` belongs to the final closure.\n"
            "4. Complexity: O(|P| * |T|) worst-case time and O(|P|) space."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def nfa_fullmatch(pattern: str, text: str) -> bool:\n"
            '    """Compile regex to Thompson NFA and simulate fullmatch in O(|P|*|T|) ReDoS-free time."""\n'
            "    edges: List[Tuple[Optional[str], int]] = []\n"
            "    eps: Dict[int, List[int]] = {}\n"
            "    trans: Dict[int, Tuple[Optional[str], int]] = {}\n"
            "    nxt_id = 0\n"
            "    def new_state() -> int:\n"
            "        nonlocal nxt_id\n"
            "        s = nxt_id\n"
            "        nxt_id += 1\n"
            "        return s\n"
            "    def add_eps(u: int, v: int) -> None:\n"
            "        eps.setdefault(u, []).append(v)\n"
            "    pos = 0\n"
            "    def parse_alt() -> Tuple[int, int]:\n"
            "        s, e = parse_seq()\n"
            "        while pos < len(pattern) and pattern[pos] == '|':\n"
            "            pos_inc()\n"
            "            s2, e2 = parse_seq()\n"
            "            ns, ne = new_state(), new_state()\n"
            "            add_eps(ns, s); add_eps(ns, s2)\n"
            "            add_eps(e, ne); add_eps(e2, ne)\n"
            "            s, e = ns, ne\n"
            "        return s, e\n"
            "    def pos_inc() -> None:\n"
            "        nonlocal pos\n"
            "        pos += 1\n"
            "    def parse_seq() -> Tuple[int, int]:\n"
            "        if pos >= len(pattern) or pattern[pos] in '|)':\n"
            "            s, e = new_state(), new_state()\n"
            "            add_eps(s, e)\n"
            "            return s, e\n"
            "        s, e = parse_rep()\n"
            "        while pos < len(pattern) and pattern[pos] not in '|)':\n"
            "            s2, e2 = parse_rep()\n"
            "            add_eps(e, s2)\n"
            "            e = e2\n"
            "        return s, e\n"
            "    def parse_rep() -> Tuple[int, int]:\n"
            "        s, e = parse_atom()\n"
            "        while pos < len(pattern) and pattern[pos] in '*+?':\n"
            "            q = pattern[pos]\n"
            "            pos_inc()\n"
            "            ns, ne = new_state(), new_state()\n"
            "            add_eps(ns, s); add_eps(e, ne)\n"
            "            if q in '*?':\n"
            "                add_eps(ns, ne)\n"
            "            if q in '*+':\n"
            "                add_eps(e, s)\n"
            "            s, e = ns, ne\n"
            "        return s, e\n"
            "    def parse_atom() -> Tuple[int, int]:\n"
            "        nonlocal pos\n"
            "        if pattern[pos] == '(':\n"
            "            pos += 1\n"
            "            s, e = parse_alt()\n"
            "            pos += 1\n"
            "            return s, e\n"
            "        ch: Optional[str] = None if pattern[pos] == '.' else pattern[pos]\n"
            "        pos += 1\n"
            "        s, e = new_state(), new_state()\n"
            "        trans[s] = (ch, e)\n"
            "        return s, e\n"
            "    start, accept = parse_alt()\n"
            "    def closure(states: Set[int]) -> Set[int]:\n"
            "        stack = list(states)\n"
            "        seen = set(states)\n"
            "        while stack:\n"
            "            u = stack.pop()\n"
            "            for v in eps.get(u, ()):\n"
            "                if v not in seen:\n"
            "                    seen.add(v)\n"
            "                    stack.append(v)\n"
            "        return seen\n"
            "    cur = closure({start})\n"
            "    for ch in text:\n"
            "        nxt: Set[int] = set()\n"
            "        for u in cur:\n"
            "            if u in trans:\n"
            "                want, v = trans[u]\n"
            "                if want is None or want == ch:\n"
            "                    nxt.add(v)\n"
            "        cur = closure(nxt)\n"
            "    return accept in cur\n"
        ),
    ),
    _mk_b5(
        "comp_dead_store_elim_backward",
        "parsing_compilers",
        "medium",
        "Backward Dead-Store Elimination (DCE) on Linear Three-Address IR",
        "Given basic-block instructions `[(dst, op, args)]` (`op` in `{'const', 'add', 'mul', 'call', 'ret'}`) and live-out variables `live_out: set[str]`, walk backward keeping all `'ret'`/`'call'` instructions (side effects!) and any pure instruction whose `dst` is currently live, updating `live = (live - {dst}) | used_vars`, and returning pruned instructions in original order.",
        "dead_store_elim",
        "O(N * A) backward pass and O(N) space",
        ["compilers", "dce", "liveness", "ir-optimization"],
        [
            "ir = [('a', 'const', ['1']), ('b', 'const', ['2']), ('c', 'add', ['a', 'b']), ('d', 'const', ['9']), ('r', 'ret', ['c'])]\nassert dead_store_elim(ir, set()) == [('a', 'const', ['1']), ('b', 'const', ['2']), ('c', 'add', ['a', 'b']), ('r', 'ret', ['c'])]",
            "ir = [('x', 'const', ['1']), ('y', 'call', ['log', 'x']), ('z', 'const', ['5'])]; assert dead_store_elim(ir, set()) == [('x', 'const', ['1']), ('y', 'call', ['log', 'x'])]",
            "assert dead_store_elim([('a', 'const', ['1'])], {'a'}) == [('a', 'const', ['1'])]",
            "assert dead_store_elim([], {'x'}) == []",
            "ir = [('a', 'const', ['1']), ('a', 'const', ['2']), ('r', 'ret', ['a'])]; assert dead_store_elim(ir, set()) == [('a', 'const', ['2']), ('r', 'ret', ['a'])]",
        ],
        (
            "1. Initialize `live = set(live_out)` and iterate `body` in reverse order.\n"
            "2. Backward liveness invariant: an instruction `(dst, op, args)` is kept iff `op in ('ret', 'call')` OR `dst in live`; whenever kept, kill `dst` from `live` FIRST (so overwritten earlier dead stores like `a=1; a=2; ret a` get eliminated!) and then union non-numeric variable operands from `args` into `live`!\n"
            "3. Reverse collected kept instructions back to forward order.\n"
            "4. Complexity: O(N * A) time and O(N) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n"
            "IrInst = Tuple[str, str, List[str]]\n\n\n"
            "def dead_store_elim(body: List[IrInst], live_out: Set[str]) -> List[IrInst]:\n"
            '    """Eliminate dead pure stores via backward liveness scan while keeping calls and rets."""\n'
            "    live = set(live_out)\n"
            "    kept_rev: List[IrInst] = []\n"
            "    for dst, op, args in reversed(body):\n"
            "        has_effect = op in ('ret', 'call')\n"
            "        if has_effect or dst in live:\n"
            "            kept_rev.append((dst, op, list(args)))\n"
            "            if op != 'ret':\n"
            "                live.discard(dst)\n"
            "            for a in args:\n"
            "                if not a.lstrip('-').isdigit():\n"
            "                    live.add(a)\n"
            "    kept_rev.reverse()\n"
            "    return kept_rev\n"
        ),
    ),
    _mk_b5(
        "comp_peg_csv_json_ndjson_split",
        "parsing_compilers",
        "easy",
        "Streaming NDJSON Validator & Schema-Normalized Key Projector",
        "Parse `ndjson_text: str` line by line skipping blank lines, validating each JSON object is a `dict`, projecting ONLY `required_fields` + `optional_fields` (`None` default if missing), raising `ValueError` with 1-based line number on invalid JSON, non-object row, or missing `required_fields`.",
        "parse_ndjson_projected",
        "O(N) line parse and O(R * F) projection",
        ["compilers", "ndjson", "json", "schema-projection"],
        [
            "rows = parse_ndjson_projected('{\"id\":1,\"name\":\"a\",\"extra\":9}\\n\\n{\"id\":2,\"name\":\"b\"}', ['id', 'name'], ['tag']); assert rows == [{'id': 1, 'name': 'a', 'tag': None}, {'id': 2, 'name': 'b', 'tag': None}]",
            "assert parse_ndjson_projected('   \\n  ', ['id'], []) == []",
            "ok = False\ntry:\n    parse_ndjson_projected('{\"id\":1}\\n[1,2]', ['id'], [])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    parse_ndjson_projected('{\"name\":\"a\"}', ['id'], [])\nexcept ValueError:\n    ok = True\nassert ok",
            "rows = parse_ndjson_projected('{\"id\":5,\"tag\":\"ok\"}', ['id'], ['tag']); assert rows == [{'id': 5, 'tag': 'ok'}]",
        ],
        (
            "1. Iterate lines tracking 1-based line index and skip whitespace-only lines.\n"
            "2. Strict projection invariant: parse JSON with `json.loads`, assert `isinstance(obj, dict)`, verify every key in `required_fields` exists, and construct a clean dict containing only `required_fields + optional_fields` so extra unexpected payload fields are dropped!\n"
            "3. Wrap `JSONDecodeError` cleanly into `ValueError` citing the offending line.\n"
            "4. Complexity: O(|text|) time and O(|rows|) space."
        ),
        (
            "import json\n"
            "from typing import Any, Dict, List\n\n\n"
            "def parse_ndjson_projected(\n"
            "    ndjson_text: str, required_fields: List[str], optional_fields: List[str]\n"
            ") -> List[Dict[str, Any]]:\n"
            '    """Validate NDJSON object stream and project required/optional schema fields."""\n'
            "    out: List[Dict[str, Any]] = []\n"
            "    for lineno, raw in enumerate(ndjson_text.splitlines(), 1):\n"
            "        s = raw.strip()\n"
            "        if not s:\n"
            "            continue\n"
            "        try:\n"
            "            obj = json.loads(s)\n"
            "        except json.JSONDecodeError as exc:\n"
            "            raise ValueError(f'line {lineno}: invalid JSON') from exc\n"
            "        if not isinstance(obj, dict):\n"
            "            raise ValueError(f'line {lineno}: expected JSON object')\n"
            "        for req in required_fields:\n"
            "            if req not in obj:\n"
            "                raise ValueError(f'line {lineno}: missing required field {req}')\n"
            "        row = {k: obj[k] for k in required_fields}\n"
            "        for opt in optional_fields:\n"
            "            row[opt] = obj.get(opt, None)\n"
            "        out.append(row)\n"
            "    return out\n"
        ),
    ),
    _mk_b5(
        "comp_regex_ast_redos_star_height",
        "parsing_compilers",
        "medium",
        "Regex Star-Height & Nested-Quantifier ReDoS Static Analyzer",
        "Compute exact Kleene star-height (maximum nesting depth of `*`/`+`/`{m,n}` quantifiers enclosing another `*`/`+`/`{m,n}` group!) of a regex string (ignoring escaped `\\*` or `[...]` char classes) returning `(max_star_height, is_redos_risk)` where `is_redos_risk = max_star_height >= 2`.",
        "regex_star_height",
        "O(L) stack pass and O(depth) space",
        ["compilers", "regex", "star-height", "redos"],
        [
            "assert regex_star_height('(a+)+b') == (2, True)",
            "assert regex_star_height('([a-z]+)*\\\\d+') == (2, True)",
            "assert regex_star_height('^[a-z0-9_]+$') == (1, False)",
            "assert regex_star_height('\\\\*+abc') == (1, False)",
            "assert regex_star_height('abc') == (0, False)",
        ],
        (
            "1. Parse parentheses nesting via a stack storing `[child_max_star_height]` per open group.\n"
            "2. Star-height composition invariant: a bare atom has height `0`; applying `*`/`+`/`{...}` to an atom/group yields `base_height + 1`; concatenations and alternations take `max` across branches! Nested quantifiers like `(a+)+` reach `height >= 2`, immediately flagging exponential backtracking risk!\n"
            "3. Skip escaped pairs `\\x` and bracket classes `[...]` cleanly.\n"
            "4. Complexity: O(L) time and O(paren_depth) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def regex_star_height(pattern: str) -> Tuple[int, bool]:\n"
            '    """Compute regex quantifier nesting depth (star height) to detect nested-quantifier ReDoS."""\n'
            "    stack: List[Tuple[int, int]] = [(0, 0)]  # (seq_max, last_atom_height)\n"
            "    i, n = 0, len(pattern)\n"
            "    while i < n:\n"
            "        ch = pattern[i]\n"
            "        if ch == '\\\\':\n"
            "            stack[-1] = (stack[-1][0], 0)\n"
            "            i += 2\n"
            "        elif ch == '[':\n"
            "            i += 1\n"
            "            while i < n and pattern[i] != ']':\n"
            "                i += 2 if pattern[i] == '\\\\' else 1\n"
            "            i += 1\n"
            "            stack[-1] = (stack[-1][0], 0)\n"
            "        elif ch == '(':\n"
            "            if pattern[i : i + 3] in ('(?:', '(?!', '(?='):\n"
            "                i += 3\n"
            "            else:\n"
            "                i += 1\n"
            "            stack.append((0, 0))\n"
            "        elif ch == ')':\n"
            "            grp_max, _ = stack.pop() if len(stack) > 1 else (0, 0)\n"
            "            cur_max, _ = stack[-1]\n"
            "            stack[-1] = (max(cur_max, grp_max), grp_max)\n"
            "            i += 1\n"
            "        elif ch in '*+':\n"
            "            cur_max, atom_h = stack[-1]\n"
            "            new_h = atom_h + 1\n"
            "            stack[-1] = (max(cur_max, new_h), new_h)\n"
            "            i += 1\n"
            "        elif ch == '{':\n"
            "            j = pattern.find('}', i + 1)\n"
            "            if j != -1 and ',' in pattern[i + 1 : j]:\n"
            "                cur_max, atom_h = stack[-1]\n"
            "                new_h = atom_h + 1\n"
            "                stack[-1] = (max(cur_max, new_h), new_h)\n"
            "                i = j + 1\n"
            "            else:\n"
            "                stack[-1] = (stack[-1][0], 0)\n"
            "                i += 1\n"
            "        else:\n"
            "            stack[-1] = (stack[-1][0], 0)\n"
            "            i += 1\n"
            "    h = stack[0][0]\n"
            "    return h, h >= 2\n"
        ),
    ),
    _mk_b5(
        "comp_dns_wire_name_decompress",
        "parsing_compilers",
        "medium",
        "RFC 1035 DNS Wire-Format Domain Name Decompressor with Compression Pointer Loop Guard",
        "Implement `decode_dns_name(packet: bytes, offset: int) -> tuple[str, int]` parsing RFC 1035 length-prefixed labels and `0xC0`-tagged 14-bit backward compression pointers, returning `(domain_str, next_offset_after_original_field)` while raising `ValueError` on pointer loops or out-of-bounds reads.",
        "decode_dns_name",
        "O(L) bounded wire read and O(L) space",
        ["compilers", "dns", "rfc1035", "binary-protocol"],
        [
            "pkt = b'\\x03www\\x07example\\x03com\\x00\\x03api\\xc0\\x04'\nassert decode_dns_name(pkt, 0) == ('www.example.com', 17)\nassert decode_dns_name(pkt, 17) == ('api.example.com', 23)",
            "pkt = b'\\x00'\nassert decode_dns_name(pkt, 0) == ('', 1)",
            "ok = False\ntry:\n    decode_dns_name(b'\\xc0\\x00', 0)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    decode_dns_name(b'\\x05abc', 0)\nexcept ValueError:\n    ok = True\nassert ok",
            "pkt = b'\\x01a\\x01b\\x00\\xc0\\x02'\nassert decode_dns_name(pkt, 5) == ('b', 7)",
        ],
        (
            "1. Walk `cur = offset`, tracking `visited_offsets: set[int]` and `next_offset` (captured ONLY on the very first jump or at the terminating `0x00` root label!).\n"
            "2. Pointer-cycle & bounds invariant: whenever `(b & 0xC0) == 0xC0`, follow the 14-bit big-endian pointer target and reject if `target in visited` or `target >= len(packet)` to thwart malicious DNS decompression loops!\n"
            "3. Reject malformed intermediate tag bits `(0x40/0x80)` or truncated label bytes with `ValueError`.\n"
            "4. Complexity: O(name_bytes) time and space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def decode_dns_name(packet: bytes, offset: int) -> Tuple[str, int]:\n"
            '    """Decode RFC 1035 DNS wire name with 0xC0 pointer compression and loop protection."""\n'
            "    labels: List[str] = []\n"
            "    seen: Set[int] = set()\n"
            "    cur = offset\n"
            "    jumped = False\n"
            "    next_off = offset\n"
            "    n = len(packet)\n"
            "    while True:\n"
            "        if cur < 0 or cur >= n or cur in seen:\n"
            "            raise ValueError('corrupt or cyclic DNS name')\n"
            "        seen.add(cur)\n"
            "        length = packet[cur]\n"
            "        if length == 0:\n"
            "            if not jumped:\n"
            "                next_off = cur + 1\n"
            "            break\n"
            "        if (length & 0xC0) == 0xC0:\n"
            "            if cur + 1 >= n:\n"
            "                raise ValueError('truncated DNS pointer')\n"
            "            ptr = ((length & 0x3F) << 8) | packet[cur + 1]\n"
            "            if not jumped:\n"
            "                next_off = cur + 2\n"
            "                jumped = True\n"
            "            cur = ptr\n"
            "            continue\n"
            "        if (length & 0xC0) != 0 or cur + 1 + length > n:\n"
            "            raise ValueError('invalid DNS label length')\n"
            "        labels.append(packet[cur + 1 : cur + 1 + length].decode('ascii'))\n"
            "        cur += 1 + length\n"
            "    return '.'.join(labels), next_off\n"
        ),
    ),
]
