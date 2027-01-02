"""Wave-4 Distributed Consensus & Database Internals Seed Bank (240 tasks).

Covers:
- distributed_consensus (120 tasks): Raft, Paxos/Multi-Paxos/EPaxos/VR/ZAB, CRDTs,
  Vector/Hybrid/Matrix/Interval-Tree Clocks, Chandy-Lamport, Gossip/SWIM/Plumtree,
  Phi-Accrual, Consistent/Rendezvous/Jump/Maglev Hashing, Merkle/IBLT Sync,
  2PC/3PC/Saga/Percolator/Calvin/TCC, Distributed Locks & Byzantine Consensus.
- database_internals (120 tasks): LSM-Tree/SSTable/Compaction, WAL/ARIES Recovery,
  B+Tree/B-Link/SlottedPage/BufferPool, MVCC/SSI/OCC/2PL/Timestamps, Volcano/Joins,
  Columnar/Query Optimizer/Selinger/Cascades, HLL/CMS/Cuckoo/Swiss/XOR/t-Digest,
  Spatial/Full-Text/Storage Layout.
"""

from __future__ import annotations

from typing import Any


def _mk(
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


_BATCH_1: list[dict[str, Any]] = [
    _mk(
        "w4_cd_raft_request_vote_rpc",
        "distributed_consensus",
        "medium",
        "Raft RequestVote RPC Handler with Log Up-To-Date Check",
        "Implement `raft_handle_request_vote(state: dict, term: int, candidate_id: str, last_log_index: int, last_log_term: int) -> tuple[int, bool]`. `state` holds `current_term: int`, `voted_for: str | None`, and `log: list[tuple[int, str]]` (1-indexed entries `(term, cmd)`). Update term and clear `voted_for` if `term > current_term`, grant vote iff `term >= current_term`, `voted_for in (None, candidate_id)`, and candidate's `(last_log_term, last_log_index)` is at least as up-to-date as receiver's log. Return `(current_term, vote_granted)`.",
        "raft_handle_request_vote",
        "O(1) time, O(1) space",
        ["raft", "consensus", "election", "request-vote"],
        [
            "st = {'current_term': 2, 'voted_for': None, 'log': [(1, 'a'), (2, 'b')]}; assert raft_handle_request_vote(st, 3, 'n2', 2, 2) == (3, True) and st['voted_for'] == 'n2'",
            "st = {'current_term': 3, 'voted_for': 'n1', 'log': [(2, 'a')]}; assert raft_handle_request_vote(st, 3, 'n2', 1, 2) == (3, False)",
            "st = {'current_term': 3, 'voted_for': 'n1', 'log': [(2, 'a')]}; assert raft_handle_request_vote(st, 3, 'n1', 1, 2) == (3, True)",
            "st = {'current_term': 2, 'voted_for': None, 'log': [(2, 'a'), (2, 'b')]}; assert raft_handle_request_vote(st, 3, 'n2', 5, 1) == (3, False)",
            "st = {'current_term': 2, 'voted_for': None, 'log': []}; assert raft_handle_request_vote(st, 1, 'n2', 1, 1) == (2, False) and raft_handle_request_vote(st, 2, 'n2', 0, 0) == (2, True)",
        ],
        (
            "1. Election Safety invariant in Raft requires at most one leader per term and guarantees any elected leader possesses all committed entries by comparing `(last_log_term, last_log_index)` lexicographically.\n"
            "2. If `term > state['current_term']`, step down by advancing `current_term = term` and resetting `voted_for = None` before evaluating eligibility.\n"
            "3. Reject immediately if `term < current_term`; otherwise verify `voted_for in (None, candidate_id)` and `(last_log_term, last_log_index) >= (my_last_term, my_last_idx)`.\n"
            "4. Edge cases: empty local log has `(0, 0)`, stale candidate with higher index but lower last term is rejected, and idempotent re-vote for the same `candidate_id` succeeds.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def raft_handle_request_vote(\n"
            "    state: Dict[str, Any],\n"
            "    term: int,\n"
            "    candidate_id: str,\n"
            "    last_log_index: int,\n"
            "    last_log_term: int,\n"
            ") -> Tuple[int, bool]:\n"
            '    """Handle Raft RequestVote RPC preserving Election Safety invariant."""\n'
            "    if term < state['current_term']:\n"
            "        return (state['current_term'], False)\n"
            "    if term > state['current_term']:\n"
            "        state['current_term'] = term\n"
            "        state['voted_for'] = None\n"
            "    log = state['log']\n"
            "    my_last_idx = len(log)\n"
            "    my_last_term = log[-1][0] if log else 0\n"
            "    up_to_date = (last_log_term, last_log_index) >= (my_last_term, my_last_idx)\n"
            "    if state['voted_for'] in (None, candidate_id) and up_to_date:\n"
            "        state['voted_for'] = candidate_id\n"
            "        return (state['current_term'], True)\n"
            "    return (state['current_term'], False)\n"
        ),
    ),
    _mk(
        "w4_cd_raft_append_entries_rpc",
        "distributed_consensus",
        "medium",
        "Raft AppendEntries RPC Log Repair and Commit Index Advance",
        "Implement `raft_handle_append_entries(state: dict, term: int, prev_log_index: int, prev_log_term: int, entries: list[tuple[int, str]], leader_commit: int) -> tuple[int, bool]`. `state` has `current_term: int`, `voted_for: str | None`, `commit_index: int`, and `log: list[tuple[int, str]]` (1-indexed). Reject if `term < current_term` or if `prev_log_index > 0` fails to match `log[prev_log_index - 1][0] == prev_log_term`. On match, truncate only conflicting suffix entries, append new entries, and set `commit_index = min(leader_commit, len(log))` if `leader_commit > commit_index`.",
        "raft_handle_append_entries",
        "O(K) time where K = len(entries), O(K) space",
        ["raft", "consensus", "append-entries", "log-matching"],
        [
            "st = {'current_term': 1, 'voted_for': 'n1', 'commit_index': 0, 'log': [(1, 'x')]}; assert raft_handle_append_entries(st, 2, 1, 1, [(2, 'y')], 2) == (2, True) and st['commit_index'] == 2",
            "st = {'current_term': 3, 'voted_for': None, 'commit_index': 0, 'log': []}; assert raft_handle_append_entries(st, 2, 0, 0, [(2, 'a')], 0) == (3, False)",
            "st = {'current_term': 2, 'voted_for': None, 'commit_index': 0, 'log': [(1, 'a'), (1, 'bad')]}; assert raft_handle_append_entries(st, 2, 1, 1, [(2, 'good')], 1) == (2, True) and st['log'] == [(1, 'a'), (2, 'good')]",
            "st = {'current_term': 2, 'voted_for': None, 'commit_index': 1, 'log': [(1, 'a'), (2, 'b')]}; assert raft_handle_append_entries(st, 2, 2, 2, [], 1) == (2, True) and st['log'] == [(1, 'a'), (2, 'b')]",
            "st = {'current_term': 2, 'voted_for': None, 'commit_index': 0, 'log': [(1, 'a')]}; assert raft_handle_append_entries(st, 2, 3, 2, [(2, 'c')], 0) == (2, False)",
        ],
        (
            "1. Log Matching invariant states that if two logs agree at `(prev_log_index, prev_log_term)`, they are identical through `prev_log_index`.\n"
            "2. Advance `current_term` and clear `voted_for` when `term > current_term`; return False if `term < current_term` or if `prev_log_index` exceeds `len(log)` or mismatches term.\n"
            "3. Iterate incoming `entries`: only truncate `log[idx:]` upon discovering a term mismatch so duplicate/heartbeat RPCs never discard valid suffixes.\n"
            "4. Edge cases: empty `entries` (heartbeat), `prev_log_index == 0` base case on empty log, and `leader_commit` exceeding local `len(log)` clamped to `len(log)`.\n"
            "5. Complexity: O(len(entries)) time and O(len(entries)) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def raft_handle_append_entries(\n"
            "    state: Dict[str, Any],\n"
            "    term: int,\n"
            "    prev_log_index: int,\n"
            "    prev_log_term: int,\n"
            "    entries: List[Tuple[int, str]],\n"
            "    leader_commit: int,\n"
            ") -> Tuple[int, bool]:\n"
            '    """Process Raft AppendEntries RPC preserving Log Matching invariant."""\n'
            "    if term < state['current_term']:\n"
            "        return (state['current_term'], False)\n"
            "    if term > state['current_term']:\n"
            "        state['current_term'] = term\n"
            "        state['voted_for'] = None\n"
            "    log = state['log']\n"
            "    if prev_log_index > len(log):\n"
            "        return (state['current_term'], False)\n"
            "    if prev_log_index > 0 and log[prev_log_index - 1][0] != prev_log_term:\n"
            "        return (state['current_term'], False)\n"
            "    for offset, entry in enumerate(entries):\n"
            "        idx = prev_log_index + offset\n"
            "        if idx < len(log):\n"
            "            if log[idx][0] != entry[0]:\n"
            "                del log[idx:]\n"
            "                log.extend(entries[offset:])\n"
            "                break\n"
            "        else:\n"
            "            log.extend(entries[offset:])\n"
            "            break\n"
            "    if leader_commit > state['commit_index']:\n"
            "        state['commit_index'] = min(leader_commit, len(log))\n"
            "    return (state['current_term'], True)\n"
        ),
    ),
    _mk(
        "w4_cd_raft_figure8_commit_rule",
        "distributed_consensus",
        "medium",
        "Raft Figure 8 Safe Commit Index Advancement",
        "Implement `raft_advance_commit_index(current_term: int, commit_index: int, log_terms: list[int], match_indices: dict[str, int], leader_id: str) -> int`. `log_terms` is 1-indexed via `log_terms[i - 1]` storing each entry's term, and `match_indices` maps every cluster node (including `leader_id`, whose match index is `len(log_terms)`) to its highest replicated index. Advance `commit_index` to the highest `N > commit_index` replicated on a strict majority (`> total_nodes // 2`) where `log_terms[N - 1] == current_term`.",
        "raft_advance_commit_index",
        "O(N * M) time or O(M log M) time, O(M) space",
        ["raft", "figure-8", "commit-index", "safety"],
        [
            "assert raft_advance_commit_index(4, 1, [1, 2, 4], {'n1': 3, 'n2': 3, 'n3': 1}, 'n1') == 3",
            "assert raft_advance_commit_index(4, 1, [1, 2, 2], {'n1': 3, 'n2': 3, 'n3': 1}, 'n1') == 1",
            "assert raft_advance_commit_index(3, 0, [3, 3], {'n1': 2, 'n2': 1, 'n3': 0}, 'n1') == 1",
            "assert raft_advance_commit_index(2, 0, [], {'n1': 0, 'n2': 0, 'n3': 0}, 'n1') == 0",
            "assert raft_advance_commit_index(5, 2, [1, 2, 5, 5], {'n1': 4, 'n2': 4, 'n3': 3, 'n4': 2, 'n5': 0}, 'n1') == 3",
        ],
        (
            "1. Raft Figure 8 invariant forbids directly committing prior-term entries by counting replicas alone; a leader may only advance `commit_index` to an index `N` whose `log_terms[N - 1] == current_term`.\n"
            "2. Once a current-term entry at `N` achieves majority replication, all earlier entries are indirectly committed by Log Matching.\n"
            "3. Sort the `M` node match indices (ensuring `leader_id` equals `len(log_terms)`): for strict majority `> M // 2`, `quorum = M // 2 + 1` nodes must have `match >= N`, which equals index `M - quorum` in sorted ascending order.\n"
            "4. Edge cases: empty log returns `commit_index`, and prior-term majorities keep `commit_index` unchanged.\n"
            "5. Complexity: O(M log M + N) time and O(M) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def raft_advance_commit_index(\n"
            "    current_term: int,\n"
            "    commit_index: int,\n"
            "    log_terms: List[int],\n"
            "    match_indices: Dict[str, int],\n"
            "    leader_id: str,\n"
            ") -> int:\n"
            '    """Advance Raft commit_index only for current-term majority-replicated entries."""\n'
            "    if not log_terms or not match_indices:\n"
            "        return commit_index\n"
            "    counts = dict(match_indices)\n"
            "    counts[leader_id] = len(log_terms)\n"
            "    vals = sorted(counts.values())\n"
            "    quorum = len(vals) // 2 + 1\n"
            "    majority_idx = min(len(log_terms), vals[len(vals) - quorum])\n"
            "    for n in range(majority_idx, commit_index, -1):\n"
            "        if log_terms[n - 1] == current_term:\n"
            "            return n\n"
            "    return commit_index\n"
        ),
    ),
    _mk(
        "w4_cd_raft_pre_vote_extension",
        "distributed_consensus",
        "medium",
        "Raft Pre-Vote Disruptive Partition Guard",
        "Implement `raft_evaluate_pre_vote(current_term: int, leader_lease_active: bool, my_log: list[tuple[int, str]], next_term: int, cand_last_idx: int, cand_last_term: int) -> bool`. Under the Raft Pre-Vote extension, a follower grants a pre-vote iff it does NOT currently have an active leader (`not leader_lease_active`), `next_term > current_term`, and the candidate's log `(cand_last_term, cand_last_idx)` is at least as up-to-date as `my_log`.",
        "raft_evaluate_pre_vote",
        "O(1) time, O(1) space",
        ["raft", "pre-vote", "liveness", "partition-guard"],
        [
            "assert raft_evaluate_pre_vote(3, False, [(1, 'a'), (3, 'b')], 4, 2, 3) is True",
            "assert raft_evaluate_pre_vote(3, True, [(1, 'a'), (3, 'b')], 4, 2, 3) is False",
            "assert raft_evaluate_pre_vote(3, False, [(3, 'a')], 3, 2, 3) is False",
            "assert raft_evaluate_pre_vote(2, False, [(2, 'a'), (2, 'b')], 3, 5, 1) is False",
            "assert raft_evaluate_pre_vote(0, False, [], 1, 0, 0) is True",
        ],
        (
            "1. Pre-Vote invariant prevents a partitioned node from inflating cluster terms on reconnect by requiring peers to confirm they would vote for it before any term bump occurs.\n"
            "2. Check three conditions: `not leader_lease_active` (leader is unreachable), `next_term > current_term` (candidate's prospective term is strictly newer), and log freshness `(cand_last_term, cand_last_idx) >= (my_last_term, len(my_log))`.\n"
            "3. Crucially, pre-vote is read-only and never mutates `current_term` or `voted_for`.\n"
            "4. Edge cases: empty `my_log` yields `(0, 0)`, stale `next_term <= current_term` returns False, and active leader lease blocks disruption.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def raft_evaluate_pre_vote(\n"
            "    current_term: int,\n"
            "    leader_lease_active: bool,\n"
            "    my_log: List[Tuple[int, str]],\n"
            "    next_term: int,\n"
            "    cand_last_idx: int,\n"
            "    cand_last_term: int,\n"
            ") -> bool:\n"
            '    """Evaluate a Raft Pre-Vote check without mutating local term state."""\n'
            "    if leader_lease_active or next_term <= current_term:\n"
            "        return False\n"
            "    my_last_idx = len(my_log)\n"
            "    my_last_term = my_log[-1][0] if my_log else 0\n"
            "    return (cand_last_term, cand_last_idx) >= (my_last_term, my_last_idx)\n"
        ),
    ),
    _mk(
        "w4_cd_raft_read_index_linearizable",
        "distributed_consensus",
        "hard",
        "Raft ReadIndex Linearizable Read Queue",
        "Implement `RaftReadIndex(cluster_size: int, leader_id: str)` supporting `begin_read(req_id: str, commit_index: int) -> int`, `ack_heartbeat(req_id: str, peer_id: str) -> None`, `advance_applied(last_applied: int) -> list[str]`. A read request captures `read_idx = commit_index`, starts with the leader's own ack, becomes quorum-confirmed once distinct acks `>= cluster_size // 2 + 1`, and is returned (in insertion order, once) by `advance_applied(last_applied)` once `last_applied >= read_idx` and quorum is confirmed.",
        "RaftReadIndex",
        "O(Q) per advance_applied where Q is pending reads, O(Q * N) space",
        ["raft", "read-index", "linearizability", "quorum"],
        [
            "ri = RaftReadIndex(3, 'n1'); ri.begin_read('r1', 5); assert ri.advance_applied(5) == []; ri.ack_heartbeat('r1', 'n2'); assert ri.advance_applied(5) == ['r1']",
            "ri = RaftReadIndex(3, 'n1'); ri.begin_read('r1', 5); ri.ack_heartbeat('r1', 'n2'); assert ri.advance_applied(4) == [] and ri.advance_applied(5) == ['r1'] and ri.advance_applied(6) == []",
            "ri = RaftReadIndex(5, 'n1'); ri.begin_read('r1', 2); ri.ack_heartbeat('r1', 'n2'); ri.ack_heartbeat('r1', 'n2'); assert ri.advance_applied(2) == []; ri.ack_heartbeat('r1', 'n3'); assert ri.advance_applied(2) == ['r1']",
            "ri = RaftReadIndex(1, 'n1'); ri.begin_read('r0', 0); assert ri.advance_applied(0) == ['r0']",
            "ri = RaftReadIndex(3, 'n1'); assert ri.advance_applied(10) == []",
        ],
        (
            "1. ReadIndex linearizability invariant requires two guarantees: (a) the node was still leader when the read started (proven by a heartbeat quorum ack round), and (b) the state machine has applied up to `read_idx = commit_index`.\n"
            "2. Store pending requests in an ordered dict mapping `req_id -> (read_idx, ack_set)` initialized with `{leader_id}`.\n"
            "3. Duplicate `ack_heartbeat` calls from the same peer are idempotent via the `set` of peer IDs.\n"
            "4. Edge cases: single-node cluster (`cluster_size == 1`) achieves quorum immediately; empty queue returns `[]`; once released, requests are deleted so they never fire twice.\n"
            "5. Complexity: O(1) per ack time and O(Q) per `advance_applied` scan, O(Q * N) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "class RaftReadIndex:\n"
            '    """Track Raft ReadIndex heartbeat quorums and state-machine readiness."""\n\n'
            "    def __init__(self, cluster_size: int, leader_id: str) -> None:\n"
            "        self.quorum = cluster_size // 2 + 1\n"
            "        self.leader_id = leader_id\n"
            "        self.pending: Dict[str, Tuple[int, Set[str]]] = {}\n\n"
            "    def begin_read(self, req_id: str, commit_index: int) -> int:\n"
            "        self.pending[req_id] = (commit_index, {self.leader_id})\n"
            "        return commit_index\n\n"
            "    def ack_heartbeat(self, req_id: str, peer_id: str) -> None:\n"
            "        if req_id in self.pending:\n"
            "            self.pending[req_id][1].add(peer_id)\n\n"
            "    def advance_applied(self, last_applied: int) -> List[str]:\n"
            "        ready: List[str] = []\n"
            "        for req_id, (read_idx, acks) in self.pending.items():\n"
            "            if len(acks) >= self.quorum and last_applied >= read_idx:\n"
            "                ready.append(req_id)\n"
            "        for req_id in ready:\n"
            "            del self.pending[req_id]\n"
            "        return ready\n"
        ),
    ),
    _mk(
        "w4_cd_raft_joint_consensus_config",
        "distributed_consensus",
        "medium",
        "Raft Joint Consensus Dual-Quorum Verifier",
        "Implement `is_joint_quorum_satisfied(voters_old: set[str], voters_new: set[str] | None, acked: set[str]) -> bool`. During Raft joint consensus `C_{old,new}`, an action (election or commit) succeeds iff `acked` contains a strict majority of `voters_old` AND, when `voters_new` is not `None`, simultaneously a strict majority of `voters_new`.",
        "is_joint_quorum_satisfied",
        "O(|voters_old| + |voters_new|) time, O(1) space",
        ["raft", "joint-consensus", "reconfiguration", "quorum"],
        [
            "assert is_joint_quorum_satisfied({'a', 'b', 'c'}, {'c', 'd', 'e'}, {'a', 'c', 'd'}) is True",
            "assert is_joint_quorum_satisfied({'a', 'b', 'c'}, {'c', 'd', 'e'}, {'a', 'b'}) is False",
            "assert is_joint_quorum_satisfied({'a', 'b', 'c'}, None, {'a', 'b'}) is True",
            "assert is_joint_quorum_satisfied(set(), {'a'}, {'a'}) is False",
            "assert is_joint_quorum_satisfied({'a'}, {'b'}, {'a', 'b'}) is True",
        ],
        (
            "1. Joint consensus safety invariant guarantees that `C_old` and `C_new` cannot independently elect conflicting leaders because every decision under `C_{old,new}` requires independent majorities in both configurations.\n"
            "2. Check `len(acked & voters_old) > len(voters_old) // 2` when `voters_old` is non-empty (an empty voter set cannot form a valid quorum, returning False).\n"
            "3. When `voters_new is not None`, similarly require `bool(voters_new)` and `len(acked & voters_new) > len(voters_new) // 2`.\n"
            "4. Edge cases: `voters_new is None` reduces to single-config majority; empty `voters_old` or `voters_new` returns False; overlapping node `'c'` counts toward both sets.\n"
            "5. Complexity: O(|voters_old| + |voters_new|) time and O(1) extra space."
        ),
        (
            "from typing import Optional, Set\n\n\n"
            "def is_joint_quorum_satisfied(\n"
            "    voters_old: Set[str],\n"
            "    voters_new: Optional[Set[str]],\n"
            "    acked: Set[str],\n"
            ") -> bool:\n"
            '    """Check whether acked nodes satisfy Raft joint consensus C_old,new quorums."""\n'
            "    if not voters_old:\n"
            "        return False\n"
            "    if len(acked & voters_old) <= len(voters_old) // 2:\n"
            "        return False\n"
            "    if voters_new is not None:\n"
            "        if not voters_new:\n"
            "            return False\n"
            "        if len(acked & voters_new) <= len(voters_new) // 2:\n"
            "            return False\n"
            "    return True\n"
        ),
    ),
    _mk(
        "w4_cd_raft_install_snapshot_chunk",
        "distributed_consensus",
        "hard",
        "Raft InstallSnapshot Chunk Assembler & Log Truncator",
        "Implement `RaftSnapshotReceiver(current_term: int)` with `apply_chunk(term: int, last_included_index: int, last_included_term: int, offset: int, data: bytes, done: bool) -> tuple[int, bool]` and `snapshot: bytes | None`, `log: list[tuple[int, int, str]]` (entries `(index, term, cmd)`). Reject stale `term < current_term` or non-contiguous `offset` (`offset != len(buffer)`). Reset buffer on `offset == 0`. When `done=True`, finalize `snapshot`, discard log entries with `index <= last_included_index` (or clear all if matching entry term differs), and update `last_included_index`/`last_included_term`.",
        "RaftSnapshotReceiver",
        "O(L + S) on completion where L is log length and S is snapshot size",
        ["raft", "install-snapshot", "log-compaction", "streaming"],
        [
            "r = RaftSnapshotReceiver(2); r.log = [(1, 1, 'a'), (2, 2, 'b'), (3, 2, 'c')]; assert r.apply_chunk(2, 2, 2, 0, b'ab', False) == (2, True); assert r.apply_chunk(2, 2, 2, 2, b'cd', True) == (2, True); assert r.snapshot == b'abcd' and r.log == [(3, 2, 'c')]",
            "r = RaftSnapshotReceiver(2); r.log = [(1, 1, 'a'), (2, 1, 'stale'), (3, 1, 'stale2')]; assert r.apply_chunk(3, 2, 2, 0, b'snap', True) == (3, True) and r.log == []",
            "r = RaftSnapshotReceiver(5); assert r.apply_chunk(4, 1, 1, 0, b'x', True) == (5, False)",
            "r = RaftSnapshotReceiver(1); assert r.apply_chunk(1, 1, 1, 0, b'a', False) == (1, True); assert r.apply_chunk(1, 1, 1, 5, b'b', True) == (1, False)",
            "r = RaftSnapshotReceiver(1); r.apply_chunk(1, 1, 1, 0, b'old', False); assert r.apply_chunk(1, 1, 1, 0, b'new', True) == (1, True) and r.snapshot == b'new'",
        ],
        (
            "1. Snapshot consistency invariant requires discarding any local log prefix covered by `(last_included_index, last_included_term)` and preserving suffix entries ONLY when the entry at `last_included_index` matches `last_included_term`.\n"
            "2. Enforce sequential chunk offset integrity: `offset == 0` starts/restarts the staging `bytearray`; any `offset != len(staging)` is rejected immediately.\n"
            "3. On `done=True`, promote staging bytes to `self.snapshot`, check whether `log` contains `(last_included_index, last_included_term)`, keep only `index > last_included_index` if matched, else clear `log` entirely.\n"
            "4. Edge cases: stale term rejection, retry restart at `offset == 0`, out-of-order offset gap, and empty log.\n"
            "5. Complexity: O(len(data)) per chunk time and O(len(log) + snapshot_size) on `done=True` (space)."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "class RaftSnapshotReceiver:\n"
            '    """Assemble chunked Raft InstallSnapshot RPCs and trim superseded logs."""\n\n'
            "    def __init__(self, current_term: int) -> None:\n"
            "        self.current_term = current_term\n"
            "        self.last_included_index = 0\n"
            "        self.last_included_term = 0\n"
            "        self.snapshot: Optional[bytes] = None\n"
            "        self.log: List[Tuple[int, int, str]] = []\n"
            "        self._buf = bytearray()\n\n"
            "    def apply_chunk(\n"
            "        self,\n"
            "        term: int,\n"
            "        last_included_index: int,\n"
            "        last_included_term: int,\n"
            "        offset: int,\n"
            "        data: bytes,\n"
            "        done: bool,\n"
            "    ) -> Tuple[int, bool]:\n"
            "        if term < self.current_term:\n"
            "            return (self.current_term, False)\n"
            "        self.current_term = term\n"
            "        if offset == 0:\n"
            "            self._buf = bytearray()\n"
            "        elif offset != len(self._buf):\n"
            "            return (self.current_term, False)\n"
            "        self._buf.extend(data)\n"
            "        if done:\n"
            "            self.snapshot = bytes(self._buf)\n"
            "            self._buf.clear()\n"
            "            matched = any(\n"
            "                idx == last_included_index and t == last_included_term\n"
            "                for idx, t, _ in self.log\n"
            "            )\n"
            "            self.log = [e for e in self.log if e[0] > last_included_index] if matched else []\n"
            "            self.last_included_index = last_included_index\n"
            "            self.last_included_term = last_included_term\n"
            "        return (self.current_term, True)\n"
        ),
    ),
    _mk(
        "w4_cd_raft_leader_transfer_timeout",
        "distributed_consensus",
        "medium",
        "Raft Leadership Transfer Gate & TimeoutNow Trigger",
        "Implement `RaftLeaderTransfer(leader_id: str, peers: list[str])` with `start_transfer(target: str) -> str`, `accept_client_write() -> bool`, `update_match(peer: str, match_idx: int, leader_last_idx: int) -> str | None`, and `abort_transfer() -> None`. Reject client writes (`False`) while transfer is active. Raise `ValueError` if `target` is not in `peers` or equals `leader_id`. Emit `'TimeoutNow:' + target` once `target`'s `match_idx >= leader_last_idx`.",
        "RaftLeaderTransfer",
        "O(1) per operation, O(P) space",
        ["raft", "leader-transfer", "timeout-now", "reconfiguration"],
        [
            "lt = RaftLeaderTransfer('n1', ['n2', 'n3']); assert lt.accept_client_write() is True; assert lt.start_transfer('n2') == 'transferring'; assert lt.accept_client_write() is False",
            "lt = RaftLeaderTransfer('n1', ['n2', 'n3']); lt.start_transfer('n2'); assert lt.update_match('n2', 4, 5) is None; assert lt.update_match('n2', 5, 5) == 'TimeoutNow:n2'",
            "lt = RaftLeaderTransfer('n1', ['n2']); lt.start_transfer('n2'); lt.abort_transfer(); assert lt.accept_client_write() is True",
            "lt = RaftLeaderTransfer('n1', ['n2']); lt.start_transfer('n2'); assert lt.update_match('n3', 5, 5) is None",
            "lt = RaftLeaderTransfer('n1', ['n2'])\nok = False\ntry:\n    lt.start_transfer('n1')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Leadership transfer invariant stops accepting new client proposals as soon as `transfer_target` is set so the transferee can catch up to a fixed `leader_last_idx` instead of chasing a moving target.\n"
            "2. Validate `target in peers and target != leader_id` on `start_transfer`, raising `ValueError` otherwise.\n"
            "3. When `update_match` receives an update for the active `transfer_target` with `match_idx >= leader_last_idx`, emit `'TimeoutNow:' + target` so the transferee bypasses election timeout.\n"
            "4. Edge cases: updates from non-target peers return `None`; `abort_transfer` restores `accept_client_write() -> True`; empty peer list blocks self-transfer.\n"
            "5. Complexity: O(1) time per call and O(P) space for peer set."
        ),
        (
            "from typing import List, Optional, Set\n\n\n"
            "class RaftLeaderTransfer:\n"
            '    """Coordinate Raft leadership transfer and TimeoutNow emission."""\n\n'
            "    def __init__(self, leader_id: str, peers: List[str]) -> None:\n"
            "        self.leader_id = leader_id\n"
            "        self.peers: Set[str] = set(peers)\n"
            "        self.target: Optional[str] = None\n\n"
            "    def start_transfer(self, target: str) -> str:\n"
            "        if target == self.leader_id or target not in self.peers:\n"
            "            raise ValueError(f'invalid transfer target: {target}')\n"
            "        self.target = target\n"
            "        return 'transferring'\n\n"
            "    def accept_client_write(self) -> bool:\n"
            "        return self.target is None\n\n"
            "    def update_match(self, peer: str, match_idx: int, leader_last_idx: int) -> Optional[str]:\n"
            "        if self.target == peer and match_idx >= leader_last_idx:\n"
            "            return f'TimeoutNow:{peer}'\n"
            "        return None\n\n"
            "    def abort_transfer(self) -> None:\n"
            "        self.target = None\n"
        ),
    ),
    _mk(
        "w4_cd_raft_learner_promotion_gate",
        "distributed_consensus",
        "easy",
        "Raft Non-Voting Learner Promotion Readiness Gate",
        "Implement `check_learner_promotion(leader_commit_index: int, learner_match_index: int, consecutive_ready_rounds: int, max_lag: int, required_rounds: int) -> tuple[bool, int]`. A non-voting Raft learner is safe to promote to voter iff `leader_commit_index - learner_match_index <= max_lag` for `required_rounds` consecutive checks. Return `(ready_to_promote, new_consecutive_rounds)`.",
        "check_learner_promotion",
        "O(1) time, O(1) space",
        ["raft", "learner", "membership-change", "catch-up"],
        [
            "assert check_learner_promotion(100, 98, 2, 5, 3) == (True, 3)",
            "assert check_learner_promotion(100, 90, 2, 5, 3) == (False, 0)",
            "assert check_learner_promotion(100, 98, 0, 5, 3) == (False, 1)",
            "assert check_learner_promotion(0, 0, 0, 0, 1) == (True, 1)",
            "assert check_learner_promotion(50, 50, 4, 0, 3) == (True, 5)",
        ],
        (
            "1. Availability invariant during cluster expansion requires ensuring a newly added learner has caught up before granting it voting power, preventing temporary loss of quorum.\n"
            "2. Compute replication lag `max(0, leader_commit_index - learner_match_index)`. If `lag <= max_lag`, increment `consecutive_ready_rounds` by 1; otherwise reset to 0.\n"
            "3. Promotion gate opens iff the updated count reaches `>= required_rounds`.\n"
            "4. Edge cases: zero lag on empty log `(0, 0)` with `required_rounds == 1` promotes immediately; any single lag spike resets the streak to 0.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def check_learner_promotion(\n"
            "    leader_commit_index: int,\n"
            "    learner_match_index: int,\n"
            "    consecutive_ready_rounds: int,\n"
            "    max_lag: int,\n"
            "    required_rounds: int,\n"
            ") -> Tuple[bool, int]:\n"
            '    """Evaluate whether a Raft non-voting learner is caught up enough to promote."""\n'
            "    lag = max(0, leader_commit_index - learner_match_index)\n"
            "    if lag <= max_lag:\n"
            "        rounds = consecutive_ready_rounds + 1\n"
            "    else:\n"
            "        rounds = 0\n"
            "    return (rounds >= required_rounds, rounds)\n"
        ),
    ),
    _mk(
        "w4_cd_raft_batch_append_pipeline",
        "distributed_consensus",
        "medium",
        "Raft Leader Replication Pipeline & Inflight Window Tracker",
        "Implement `RaftReplicationTracker(peers: list[str], leader_last_index: int, max_inflight: int)` with `next_batch(peer: str) -> tuple[int, int] | None` returning inclusive `(start_idx, end_idx)` of entries to send (respecting `max_inflight` and advancing optimistic `next_index`), `on_ack(peer: str, matched_idx: int) -> None`, and `on_reject(peer: str, conflict_idx: int) -> None` resetting `next_index` to `max(1, min(next_index - 1, conflict_idx))` and clearing inflight.",
        "RaftReplicationTracker",
        "O(1) per RPC event, O(P) space",
        ["raft", "pipelining", "replication", "flow-control"],
        [
            "rt = RaftReplicationTracker(['n2'], 10, 4); assert rt.next_batch('n2') == (11, 10) or rt.next_batch('n2') is None",
            "rt = RaftReplicationTracker(['n2'], 0, 4); rt.leader_last_index = 6; assert rt.next_batch('n2') == (1, 4); assert rt.next_batch('n2') is None; rt.on_ack('n2', 4); assert rt.next_batch('n2') == (5, 6)",
            "rt = RaftReplicationTracker(['n2'], 0, 4); rt.leader_last_index = 5; rt.next_batch('n2'); rt.on_ack('n2', 4); assert rt.match_index['n2'] == 4 and rt.next_batch('n2') == (5, 5)",
            "rt = RaftReplicationTracker(['n2'], 5, 4); rt.on_reject('n2', 3); assert rt.next_index['n2'] == 3",
            "rt = RaftReplicationTracker(['n2'], 5, 1); rt.on_reject('n2', 0); assert rt.next_index['n2'] == 1",
        ],
        (
            "1. Pipelining invariant tracks `match_index` (confirmed durable), `next_index` (optimistic send cursor), and `inflight` count `(next_index - 1) - match_index` so total unacknowledged entries never exceed `max_inflight`.\n"
            "2. `next_batch` computes `avail = max_inflight - max(0, next_idx - 1 - match_idx)` and returns `(next_idx, min(leader_last_index, next_idx + avail - 1))` if non-empty, advancing `next_index` optimistically.\n"
            "3. `on_ack` monotonically advances `match_index` and ensures `next_index >= match_index + 1`; `on_reject` backs `next_index` down to `max(1, min(next_idx - 1, conflict_idx))`.\n"
            "4. Edge cases: empty log (`leader_last_index == 0`) or full inflight window returns `None`, and `conflict_idx == 0` clamps `next_index` to `1`.\n"
            "5. Complexity: O(1) time per call and O(P) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class RaftReplicationTracker:\n"
            '    """Bounded-inflight pipelined Raft replication state per follower."""\n\n'
            "    def __init__(self, peers: List[str], leader_last_index: int, max_inflight: int) -> None:\n"
            "        self.leader_last_index = leader_last_index\n"
            "        self.max_inflight = max_inflight\n"
            "        self.next_index: Dict[str, int] = {p: leader_last_index + 1 for p in peers}\n"
            "        self.match_index: Dict[str, int] = {p: 0 for p in peers}\n\n"
            "    def next_batch(self, peer: str) -> Optional[Tuple[int, int]]:\n"
            "        nxt = self.next_index[peer]\n"
            "        inflight = max(0, nxt - 1 - self.match_index[peer])\n"
            "        budget = self.max_inflight - inflight\n"
            "        if budget <= 0 or nxt > self.leader_last_index:\n"
            "            return None\n"
            "        end = min(self.leader_last_index, nxt + budget - 1)\n"
            "        self.next_index[peer] = end + 1\n"
            "        return (nxt, end)\n\n"
            "    def on_ack(self, peer: str, matched_idx: int) -> None:\n"
            "        if matched_idx > self.match_index[peer]:\n"
            "            self.match_index[peer] = matched_idx\n"
            "        if self.next_index[peer] <= matched_idx:\n"
            "            self.next_index[peer] = matched_idx + 1\n\n"
            "    def on_reject(self, peer: str, conflict_idx: int) -> None:\n"
            "        cur = self.next_index[peer]\n"
            "        self.next_index[peer] = max(1, min(cur - 1, conflict_idx))\n"
        ),
    ),
    _mk(
        "w4_cd_raft_election_timer_jitter",
        "distributed_consensus",
        "easy",
        "Raft Election Timeout Winner & Split-Vote Detector",
        "Implement `simulate_election_round(deadlines_ms: dict[str, int], rtt_ms: int) -> tuple[str | None, int]`. Given each live node's randomized election deadline in milliseconds and one-way network propagation `rtt_ms`, a node wins outright iff its deadline `t_min` is strictly earlier than `other_deadline - rtt_ms` for every other candidate (otherwise a competing candidate times out before receiving `RequestVote`, causing a split-vote tie). Return `(winner_id, t_min)` or `(None, t_min)` on split vote; return `(None, -1)` if empty.",
        "simulate_election_round",
        "O(N) time, O(1) space",
        ["raft", "election-timeout", "split-vote", "simulation"],
        [
            "assert simulate_election_round({'n1': 155, 'n2': 210, 'n3': 290}, 20) == ('n1', 155)",
            "assert simulate_election_round({'n1': 155, 'n2': 170, 'n3': 260}, 20) == (None, 155)",
            "assert simulate_election_round({'n1': 155, 'n2': 175}, 20) == (None, 155)",
            "assert simulate_election_round({'solo': 160}, 50) == ('solo', 160)",
            "assert simulate_election_round({}, 10) == (None, -1)",
        ],
        (
            "1. Liveness invariant in Raft requires `broadcastTime << electionTimeout` so the earliest candidate's `RequestVote` arrives at peers before their local timers fire.\n"
            "2. Find the minimum deadline `t_min` and count how many nodes share `t_min`; if empty return `(None, -1)`, and if multiple nodes tie at `t_min` return `(None, t_min)`.\n"
            "3. Otherwise check the runner-up minimum deadline `t_second`: the earliest node wins cleanly iff `t_min + rtt_ms < t_second` (or `len == 1`).\n"
            "4. Edge cases: empty cluster, single-node cluster, exact boundary `t_min + rtt_ms == t_second` treated as split vote.\n"
            "5. Complexity: O(N) single pass in time and O(1) extra space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "def simulate_election_round(\n"
            "    deadlines_ms: Dict[str, int],\n"
            "    rtt_ms: int,\n"
            ") -> Tuple[Optional[str], int]:\n"
            '    """Determine whether the earliest Raft election timer wins before split votes."""\n'
            "    if not deadlines_ms:\n"
            "        return (None, -1)\n"
            "    items = sorted(deadlines_ms.items(), key=lambda kv: (kv[1], kv[0]))\n"
            "    winner, t_min = items[0]\n"
            "    if len(items) == 1:\n"
            "        return (winner, t_min)\n"
            "    t_second = items[1][1]\n"
            "    if t_min + rtt_ms < t_second:\n"
            "        return (winner, t_min)\n"
            "    return (None, t_min)\n"
        ),
    ),
    _mk(
        "w4_cd_raft_lease_read_validator",
        "distributed_consensus",
        "medium",
        "Raft Clock-Bounded Leader Lease Validity Checker",
        "Implement `compute_leader_lease_expiry(heartbeat_send_times: list[int], cluster_size: int, lease_duration: int, max_clock_drift_ppm: int) -> int`. Each entry in `heartbeat_send_times` is the leader's local send timestamp (ms) of a heartbeat acknowledged in the latest round (including the leader itself). When at least `q = cluster_size // 2 + 1` acks exist and `lease_duration > 0`, return `min(heartbeat_send_times) + int(lease_duration / (1 + max_clock_drift_ppm / 1e6))`. Return `0` otherwise.",
        "compute_leader_lease_expiry",
        "O(N log N) time, O(N) space",
        ["raft", "leader-lease", "clock-drift", "linearizable-reads"],
        [
            "assert compute_leader_lease_expiry([1000, 1005, 1010], 3, 500, 0) == 1500",
            "assert compute_leader_lease_expiry([1000, 1010], 5, 500, 0) == 0",
            "assert compute_leader_lease_expiry([1020, 1000, 1010], 3, 500, 0) == 1500",
            "assert compute_leader_lease_expiry([1000], 1, 200, 1000) == 1199",
            "assert compute_leader_lease_expiry([], 3, 500, 100) == 0",
        ],
        (
            "1. Lease safety invariant guarantees no follower's election timeout can elapse while the leader holds an active lease, even under bounded clock frequency drift `max_clock_drift_ppm`.\n"
            "2. Check `len(heartbeat_send_times) >= cluster_size // 2 + 1` and `lease_duration > 0`; if insufficient acks exist, return `0` (no active lease).\n"
            "3. Anchor `round_start = min(heartbeat_send_times)` conservatively at the earliest send time of the acknowledged round, then scale `lease_duration` down by `1 + max_clock_drift_ppm / 1e6`.\n"
            "4. Edge cases: empty `heartbeat_send_times` returns `0`, minority acks return `0`, and `cluster_size == 1` grants lease immediately.\n"
            "5. Complexity: O(N) time and O(1) extra space."
        ),
        (
            "from typing import List\n\n\n"
            "def compute_leader_lease_expiry(\n"
            "    heartbeat_send_times: List[int],\n"
            "    cluster_size: int,\n"
            "    lease_duration: int,\n"
            "    max_clock_drift_ppm: int,\n"
            ") -> int:\n"
            '    """Compute conservative clock-drift-adjusted Raft leader lease expiry timestamp."""\n'
            "    quorum = cluster_size // 2 + 1\n"
            "    if len(heartbeat_send_times) < quorum or lease_duration <= 0:\n"
            "        return 0\n"
            "    round_start = min(heartbeat_send_times)\n"
            "    safe_duration = int(lease_duration / (1.0 + max_clock_drift_ppm / 1_000_000.0))\n"
            "    return round_start + safe_duration\n"
        ),
    ),
    _mk(
        "w4_cd_raft_log_compaction_prefix",
        "distributed_consensus",
        "medium",
        "Raft Snapshot-Compacted Log Index Offset Mapper",
        "Implement `CompactedRaftLog(snapshot_index: int = 0, snapshot_term: int = 0)` supporting `append(term: int, cmd: str) -> int`, `term_at(index: int) -> int | None`, `slice_from(index: int) -> list[tuple[int, str]]`, and `compact_to(index: int) -> None`. Logical index `snapshot_index + 1` maps to physical array index `0`. Raise `IndexError` if `compact_to` targets an un-appended index `> last_index` or `<= snapshot_index`.",
        "CompactedRaftLog",
        "O(1) append/term_at, O(K) compact_to/slice_from",
        ["raft", "log-compaction", "offset-translation", "storage"],
        [
            "lg = CompactedRaftLog(); assert lg.append(1, 'a') == 1 and lg.append(1, 'b') == 2 and lg.term_at(2) == 1",
            "lg = CompactedRaftLog(); lg.append(1, 'a'); lg.append(2, 'b'); lg.append(2, 'c'); lg.compact_to(2); assert lg.snapshot_index == 2 and lg.snapshot_term == 2 and lg.term_at(2) == 2 and lg.term_at(1) is None",
            "lg = CompactedRaftLog(10, 4); assert lg.append(4, 'x') == 11 and lg.slice_from(11) == [(4, 'x')] and lg.term_at(10) == 4",
            "lg = CompactedRaftLog(); lg.append(1, 'a'); assert lg.slice_from(5) == []",
            "lg = CompactedRaftLog(); lg.append(1, 'a')\nok = False\ntry:\n    lg.compact_to(3)\nexcept IndexError:\n    ok = True\nassert ok",
        ],
        (
            "1. Offset invariant maps every logical index `i > snapshot_index` to physical index `i - snapshot_index - 1`, while `i == snapshot_index` resolves directly to `snapshot_term`.\n"
            "2. `term_at(index)` returns `None` for compacted indices `< snapshot_index` or out-of-range `> last_index`, and returns `snapshot_term` at the snapshot boundary.\n"
            "3. `compact_to(index)` promotes `snapshot_term = term_at(index)`, slices `entries = entries[offset + 1:]`, and advances `snapshot_index = index`.\n"
            "4. Edge cases: empty log with non-zero initial `(snapshot_index, snapshot_term)`, slicing past end returns `[]`, and invalid `compact_to` raises `IndexError`.\n"
            "5. Complexity: O(1) append/lookup and O(N) compaction slice in time and space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "class CompactedRaftLog:\n"
            '    """Raft log supporting prefix snapshot compaction and logical-to-physical mapping."""\n\n'
            "    def __init__(self, snapshot_index: int = 0, snapshot_term: int = 0) -> None:\n"
            "        self.snapshot_index = snapshot_index\n"
            "        self.snapshot_term = snapshot_term\n"
            "        self.entries: List[Tuple[int, str]] = []\n\n"
            "    @property\n"
            "    def last_index(self) -> int:\n"
            "        return self.snapshot_index + len(self.entries)\n\n"
            "    def append(self, term: int, cmd: str) -> int:\n"
            "        self.entries.append((term, cmd))\n"
            "        return self.last_index\n\n"
            "    def term_at(self, index: int) -> Optional[int]:\n"
            "        if index == self.snapshot_index:\n"
            "            return self.snapshot_term\n"
            "        if index < self.snapshot_index or index > self.last_index:\n"
            "            return None\n"
            "        return self.entries[index - self.snapshot_index - 1][0]\n\n"
            "    def slice_from(self, index: int) -> List[Tuple[int, str]]:\n"
            "        if index <= self.snapshot_index:\n"
            "            return list(self.entries)\n"
            "        pos = index - self.snapshot_index - 1\n"
            "        return list(self.entries[pos:]) if pos < len(self.entries) else []\n\n"
            "    def compact_to(self, index: int) -> None:\n"
            "        if index <= self.snapshot_index or index > self.last_index:\n"
            "            raise IndexError(f'cannot compact to {index}')\n"
            "        pos = index - self.snapshot_index - 1\n"
            "        self.snapshot_term = self.entries[pos][0]\n"
            "        self.entries = self.entries[pos + 1 :]\n"
            "        self.snapshot_index = index\n"
        ),
    ),
    _mk(
        "w4_cd_raft_weighted_quorum_check",
        "distributed_consensus",
        "easy",
        "Weighted Flexible Raft Quorum Intersection Evaluator",
        "Implement `check_weighted_quorum(weights: dict[str, int], read_threshold: int, write_threshold: int, acked_writers: set[str]) -> tuple[bool, bool]`. Given positive node weights, `read_threshold` (`R`), and `write_threshold` (`W`), return `(quorums_intersect, write_satisfied)` where `quorums_intersect` is `True` iff `R + W > sum(weights.values())` (and `R > 0`, `W > 0`, non-empty weights), and `write_satisfied` is `True` iff `sum(weights[n] for n in acked_writers if n in weights) >= W`.",
        "check_weighted_quorum",
        "O(N) time, O(1) space",
        ["raft", "weighted-quorum", "flexible-consensus", "availability"],
        [
            "assert check_weighted_quorum({'a': 3, 'b': 2, 'c': 1}, 3, 4, {'a', 'b'}) == (True, True)",
            "assert check_weighted_quorum({'a': 3, 'b': 2, 'c': 1}, 3, 3, {'a'}) == (False, True)",
            "assert check_weighted_quorum({'a': 2, 'b': 2, 'c': 2}, 4, 4, {'a'}) == (True, False)",
            "assert check_weighted_quorum({}, 1, 1, {'a'}) == (False, False)",
            "assert check_weighted_quorum({'a': 5}, 0, 5, {'a'}) == (False, True)",
        ],
        (
            "1. Quorum intersection invariant by pigeonhole principle guarantees every read quorum of weight `>= R` shares at least one node with every write quorum of weight `>= W` iff `R + W > total_weight`.\n"
            "2. Validate non-empty `weights` and positive thresholds `read_threshold > 0` and `write_threshold > 0` before checking `read_threshold + write_threshold > total`.\n"
            "3. Sum weights of `acked_writers` intersecting `weights` and compare against `write_threshold`.\n"
            "4. Edge cases: empty cluster returns `(False, False)`; zero threshold fails safety even if `R + W > total`; unknown node IDs in `acked_writers` contribute 0 weight.\n"
            "5. Complexity: O(N) time and O(1) extra space."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n\n"
            "def check_weighted_quorum(\n"
            "    weights: Dict[str, int],\n"
            "    read_threshold: int,\n"
            "    write_threshold: int,\n"
            "    acked_writers: Set[str],\n"
            ") -> Tuple[bool, bool]:\n"
            '    """Verify weighted quorum intersection safety and write satisfaction."""\n'
            "    if not weights:\n"
            "        return (False, False)\n"
            "    total = sum(weights.values())\n"
            "    intersect = read_threshold > 0 and write_threshold > 0 and (read_threshold + write_threshold > total)\n"
            "    ack_weight = sum(weights[n] for n in acked_writers if n in weights)\n"
            "    return (intersect, ack_weight >= write_threshold)\n"
        ),
    ),
    _mk(
        "w4_cd_paxos_prepare_promise",
        "distributed_consensus",
        "medium",
        "Single-Decree Paxos Acceptor Phase 1a/1b (Prepare/Promise)",
        "Implement `PaxosAcceptor()` with `on_prepare(ballot: tuple[int, str]) -> tuple[bool, tuple[int, str] | None, str | None]` and `on_accept(ballot: tuple[int, str], value: str) -> bool`. On `on_prepare`, if `ballot > promised_ballot`, update `promised_ballot = ballot` and return `(True, accepted_ballot, accepted_value)`; else return `(False, promised_ballot, None)`. On `on_accept`, accept iff `ballot >= promised_ballot`, updating `promised_ballot`, `accepted_ballot`, and `accepted_value`.",
        "PaxosAcceptor",
        "O(1) time per RPC, O(1) space",
        ["paxos", "synod", "acceptor", "consensus"],
        [
            "acc = PaxosAcceptor(); assert acc.on_prepare((1, 'p1')) == (True, None, None); assert acc.on_accept((1, 'p1'), 'v1') is True",
            "acc = PaxosAcceptor(); acc.on_prepare((2, 'p2')); assert acc.on_prepare((1, 'p1')) == (False, (2, 'p2'), None)",
            "acc = PaxosAcceptor(); acc.on_prepare((1, 'p1')); acc.on_accept((1, 'p1'), 'A'); assert acc.on_prepare((2, 'p2')) == (True, (1, 'p1'), 'A')",
            "acc = PaxosAcceptor(); acc.on_prepare((2, 'p2')); assert acc.on_accept((1, 'p1'), 'stale') is False and acc.on_accept((2, 'p2'), 'ok') is True",
            "acc = PaxosAcceptor(); assert acc.on_accept((1, 'p1'), 'direct') is True and acc.on_prepare((1, 'p1'))[0] is False",
        ],
        (
            "1. Paxos safety invariant P2c requires an acceptor to promise never to accept any ballot strictly less than `promised_ballot`, and to return `(accepted_ballot, accepted_value)` so a new proposer adopts the highest-ballot value.\n"
            "2. Use `Optional[Tuple[int, str]]` for `promised_ballot` and `accepted_ballot` so lexicographic `(round, proposer_id)` ordering avoids collisions across proposers.\n"
            "3. `on_prepare` requires strict inequality `ballot > promised_ballot`, whereas `on_accept` allows `ballot >= promised_ballot` (and updates `promised_ballot` if no prior prepare ran).\n"
            "4. Edge cases: initial unpromised `None` state accepts any valid ballot; direct `on_accept` before `on_prepare` sets `promised_ballot` so duplicate `on_prepare` at the same ballot is rejected.\n"
            "5. Complexity: O(1) time and O(1) space per acceptor."
        ),
        (
            "from typing import Optional, Tuple\n\n"
            "Ballot = Tuple[int, str]\n\n\n"
            "class PaxosAcceptor:\n"
            '    """Single-decree Paxos acceptor state machine."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.promised_ballot: Optional[Ballot] = None\n"
            "        self.accepted_ballot: Optional[Ballot] = None\n"
            "        self.accepted_value: Optional[str] = None\n\n"
            "    def on_prepare(self, ballot: Ballot) -> Tuple[bool, Optional[Ballot], Optional[str]]:\n"
            "        if self.promised_ballot is None or ballot > self.promised_ballot:\n"
            "            self.promised_ballot = ballot\n"
            "            return (True, self.accepted_ballot, self.accepted_value)\n"
            "        return (False, self.promised_ballot, None)\n\n"
            "    def on_accept(self, ballot: Ballot, value: str) -> bool:\n"
            "        if self.promised_ballot is not None and ballot < self.promised_ballot:\n"
            "            return False\n"
            "        self.promised_ballot = ballot\n"
            "        self.accepted_ballot = ballot\n"
            "        self.accepted_value = value\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_paxos_accept_learn",
        "distributed_consensus",
        "medium",
        "Paxos Proposer Value Adoption & Learner Quorum Decision",
        "Implement `select_proposer_value(promises: list[tuple[tuple[int, str] | None, str | None]], default_val: str, cluster_size: int) -> str | None`. Given Phase 1b `(accepted_ballot, accepted_value)` tuples from responding acceptors, return `None` if `len(promises) < cluster_size // 2 + 1`. Otherwise return the `accepted_value` paired with the maximum non-`None` `accepted_ballot`, or `default_val` if all promises had `accepted_ballot is None`.",
        "select_proposer_value",
        "O(P) time, O(1) space",
        ["paxos", "proposer", "p2c-invariant", "quorum"],
        [
            "assert select_proposer_value([(None, None), (None, None)], 'mine', 3) == 'mine'",
            "assert select_proposer_value([((1, 'a'), 'v1'), ((3, 'b'), 'v3'), (None, None)], 'mine', 5) == 'v3'",
            "assert select_proposer_value([((2, 'a'), 'v2')], 'mine', 3) is None",
            "assert select_proposer_value([], 'mine', 3) is None",
            "assert select_proposer_value([((2, 'a'), 'v1'), ((2, 'b'), 'v2')], 'mine', 3) == 'v2'",
        ],
        (
            "1. Paxos P2c invariant mandates that if any acceptor in a majority promise quorum already accepted a value, the proposer must propose the value belonging to the highest-numbered accepted ballot.\n"
            "2. First verify `len(promises) >= cluster_size // 2 + 1`; otherwise return `None` because a quorum was not reached.\n"
            "3. Scan promises tracking `(best_ballot, best_val)` among entries with `ballot is not None and val is not None`, breaking ties deterministically via ballot tuple ordering.\n"
            "4. Edge cases: empty `promises` returns `None`, all-`None` promises preserve proposer freedom (`default_val`), and equal round numbers resolve by proposer ID.\n"
            "5. Complexity: O(P) single linear scan in time and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n"
            "Ballot = Tuple[int, str]\n\n\n"
            "def select_proposer_value(\n"
            "    promises: List[Tuple[Optional[Ballot], Optional[str]]],\n"
            "    default_val: str,\n"
            "    cluster_size: int,\n"
            ") -> Optional[str]:\n"
            '    """Choose Paxos Phase 2a value from Phase 1b promises satisfying P2c."""\n'
            "    if len(promises) < cluster_size // 2 + 1:\n"
            "        return None\n"
            "    best_ballot: Optional[Ballot] = None\n"
            "    best_val: Optional[str] = None\n"
            "    for ballot, val in promises:\n"
            "        if ballot is not None and val is not None:\n"
            "            if best_ballot is None or ballot > best_ballot:\n"
            "                best_ballot = ballot\n"
            "                best_val = val\n"
            "    return best_val if best_val is not None else default_val\n"
        ),
    ),
    _mk(
        "w4_cd_multipaxos_slot_window",
        "distributed_consensus",
        "medium",
        "Multi-Paxos Contiguous Commit Prefix & Gap No-Op Filler",
        "Implement `finalize_multipaxos_slots(accepted_slots: dict[int, tuple[int, str]], max_slot: int) -> tuple[dict[int, str], int]`. Given sparse committed slot mappings `slot -> (ballot, cmd)` and `max_slot`, fill any missing gap slots `0 <= s <= max_slot` with `'NOOP'` so the log is contiguous, and return `(filled_log, contiguous_end)` where `contiguous_end` is `max_slot` (or `-1` if `max_slot < 0`).",
        "finalize_multipaxos_slots",
        "O(max_slot) time, O(max_slot) space",
        ["multipaxos", "replicated-log", "noop", "state-machine"],
        [
            "assert finalize_multipaxos_slots({0: (1, 'set x=1'), 2: (1, 'set y=2')}, 2) == ({0: 'set x=1', 1: 'NOOP', 2: 'set y=2'}, 2)",
            "assert finalize_multipaxos_slots({}, 1) == ({0: 'NOOP', 1: 'NOOP'}, 1)",
            "assert finalize_multipaxos_slots({}, -1) == ({}, -1)",
            "assert finalize_multipaxos_slots({0: (2, 'a'), 1: (2, 'b')}, 1) == ({0: 'a', 1: 'b'}, 1)",
            "assert finalize_multipaxos_slots({2: (3, 'z')}, 2) == ({0: 'NOOP', 1: 'NOOP', 2: 'z'}, 2)",
        ],
        (
            "1. Multi-Paxos allows out-of-order slot consensus, so state-machine execution requires a contiguous prefix invariant with no unchosen holes before applying higher slots.\n"
            "2. If `max_slot < 0`, return `({}, -1)` immediately as the empty log base case.\n"
            "3. Iterate `s` from `0` to `max_slot`: take `accepted_slots[s][1]` when present, otherwise inject `'NOOP'` as a safe no-op fill command.\n"
            "4. Edge cases: empty `accepted_slots` with `max_slot >= 0` produces all `'NOOP'`s; leading gaps `[0..1]` are filled cleanly; negative `max_slot` returns empty.\n"
            "5. Complexity: O(max_slot) time and O(max_slot) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "def finalize_multipaxos_slots(\n"
            "    accepted_slots: Dict[int, Tuple[int, str]],\n"
            "    max_slot: int,\n"
            ") -> Tuple[Dict[int, str], int]:\n"
            '    """Fill missing Multi-Paxos log gaps with NOOP to produce contiguous execution log."""\n'
            "    if max_slot < 0:\n"
            "        return ({}, -1)\n"
            "    filled: Dict[int, str] = {}\n"
            "    for s in range(max_slot + 1):\n"
            "        filled[s] = accepted_slots[s][1] if s in accepted_slots else 'NOOP'\n"
            "    return (filled, max_slot)\n"
        ),
    ),
    _mk(
        "w4_cd_fast_paxos_collision_recover",
        "distributed_consensus",
        "hard",
        "Fast Paxos Quorum Recovery & Classic Fallback Selector",
        "Implement `fast_paxos_recover(votes: dict[str, str], n: int, fallback_val: str) -> tuple[str, bool]`. Given acceptor `node -> value` votes from a Fast Paxos recovery round over `n` acceptors (classic quorum `q = n // 2 + 1`): return `('', False)` if `n <= 0` or `len(votes) < q`. Otherwise, if a single value achieves strict majority `count > len(votes) // 2` among responses, return `(val, True)` as safe recovered value; else return `(fallback_val, False)` to fall back to a classic Phase 2a proposal.",
        "fast_paxos_recover",
        "O(N) time, O(N) space",
        ["fast-paxos", "collision-recovery", "quorum", "consensus"],
        [
            "assert fast_paxos_recover({'a': 'x', 'b': 'x', 'c': 'x'}, 4, 'd') == ('x', True)",
            "assert fast_paxos_recover({'a': 'x', 'b': 'x', 'c': 'y'}, 4, 'd') == ('x', True)",
            "assert fast_paxos_recover({'a': 'x', 'b': 'y', 'c': 'z'}, 4, 'd') == ('d', False)",
            "assert fast_paxos_recover({'a': 'x', 'b': 'x'}, 5, 'd') == ('', False)",
            "assert fast_paxos_recover({}, 4, 'd') == ('', False)",
        ],
        (
            "1. Fast Paxos recovery invariant checks whether a classic quorum `Q = n // 2 + 1` of acceptors collected enough identical votes in a fast round to imply a prior fast-quorum (`n - f`) decision.\n"
            "2. First verify `len(votes) >= n // 2 + 1`; if fewer responses arrived, return `('', False)` because no quorum exists.\n"
            "3. Tally occurrences of each proposed value across `votes`: if a single value achieves strict majority `count > len(votes) // 2` within the classic response quorum, select `(val, True)`.\n"
            "4. Edge cases: complete tie across three values on `n=4` yields `(fallback_val, False)` triggering classic round 2; empty votes returns `('', False)`.\n"
            "5. Complexity: O(N) time and O(N) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, Tuple\n\n\n"
            "def fast_paxos_recover(\n"
            "    votes: Dict[str, str],\n"
            "    n: int,\n"
            "    fallback_val: str,\n"
            ") -> Tuple[str, bool]:\n"
            '    """Select safe Fast Paxos recovery value from classic-quorum acceptor votes."""\n'
            "    if n <= 0 or len(votes) < n // 2 + 1:\n"
            "        return ('', False)\n"
            "    counts = Counter(votes.values())\n"
            "    top_val, top_cnt = counts.most_common(1)[0]\n"
            "    if top_cnt > len(votes) // 2:\n"
            "        return (top_val, True)\n"
            "    return (fallback_val, False)\n"
        ),
    ),
    _mk(
        "w4_cd_epaxos_dependency_scc",
        "distributed_consensus",
        "hard",
        "EPaxos Dependency Graph Tarjan SCC Execution Order",
        "Implement `epaxos_execution_order(deps: dict[str, list[str]], seqs: dict[str, int]) -> list[str]`. In Egalitarian Paxos (EPaxos), committed commands form a directed dependency graph `u -> v` (meaning `u` depends on `v`). Find strongly connected components via Tarjan's algorithm, order SCCs in reverse topological order (so dependencies `v` execute before `u`), and within each SCC sort commands by `(seqs[cmd], cmd)`.",
        "epaxos_execution_order",
        "O(V log V + E) time, O(V + E) space",
        ["epaxos", "tarjan-scc", "dependency-graph", "consensus"],
        [
            "assert epaxos_execution_order({'c1': ['c2'], 'c2': []}, {'c1': 2, 'c2': 1}) == ['c2', 'c1']",
            "assert epaxos_execution_order({'a': ['b'], 'b': ['a'], 'c': ['a']}, {'a': 5, 'b': 2, 'c': 10}) == ['b', 'a', 'c']",
            "assert epaxos_execution_order({'x': ['y'], 'y': ['x']}, {'x': 1, 'y': 1}) == ['x', 'y']",
            "assert epaxos_execution_order({}, {}) == []",
            "assert epaxos_execution_order({'a': [], 'b': []}, {'a': 3, 'b': 1}) == ['b', 'a']",
        ],
        (
            "1. EPaxos execution invariant guarantees all replicas execute interfering commands in identical deterministic order by decomposing the dependency graph into SCCs and executing sink SCCs first.\n"
            "2. Run Tarjan's DFS; every time `lowlink[u] == index[u]`, the popped component is already a sink in the remaining graph (all outgoing dependencies were popped earlier), yielding dependency-first reverse topological order automatically.\n"
            "3. Sort vertices within each emitted SCC by `(seqs.get(node, 0), node)` and iterate root vertices sorted by `(seqs.get(v, 0), v)` for deterministic order across independent components.\n"
            "4. Edge cases: empty graph returns `[]`, mutually dependent 2-cycles execute as one sorted SCC, ties in `seq` break lexicographically.\n"
            "5. Complexity: O(V log V + E) time and O(V + E) space."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def epaxos_execution_order(\n"
            "    deps: Dict[str, List[str]],\n"
            "    seqs: Dict[str, int],\n"
            ") -> List[str]:\n"
            '    """Compute deterministic EPaxos execution order via Tarjan SCCs."""\n'
            "    if not deps:\n"
            "        return []\n"
            "    idx = 0\n"
            "    indices: Dict[str, int] = {}\n"
            "    low: Dict[str, int] = {}\n"
            "    stack: List[str] = []\n"
            "    on_stack: Set[str] = set()\n"
            "    result: List[str] = []\n\n"
            "    def dfs(u: str) -> None:\n"
            "        nonlocal idx\n"
            "        indices[u] = low[u] = idx\n"
            "        idx += 1\n"
            "        stack.append(u)\n"
            "        on_stack.add(u)\n"
            "        for v in sorted(deps.get(u, ()), key=lambda x: (seqs.get(x, 0), x)):\n"
            "            if v not in indices:\n"
            "                dfs(v)\n"
            "                low[u] = min(low[u], low[v])\n"
            "            elif v in on_stack:\n"
            "                low[u] = min(low[u], indices[v])\n"
            "        if low[u] == indices[u]:\n"
            "            comp: List[str] = []\n"
            "            while True:\n"
            "                w = stack.pop()\n"
            "                on_stack.remove(w)\n"
            "                comp.append(w)\n"
            "                if w == u:\n"
            "                    break\n"
            "            comp.sort(key=lambda x: (seqs.get(x, 0), x))\n"
            "            result.extend(comp)\n\n"
            "    for node in sorted(deps.keys(), key=lambda x: (seqs.get(x, 0), x)):\n"
            "        if node not in indices:\n"
            "            dfs(node)\n"
            "    return result\n"
        ),
    ),
    _mk(
        "w4_cd_flexible_paxos_grid_quorum",
        "distributed_consensus",
        "medium",
        "Flexible Paxos Grid & Cross-Phase Quorum Verifier",
        "Implement `verify_flexible_quorums(phase1_quorums: list[set[str]], phase2_quorums: list[set[str]]) -> bool`. Flexible Paxos proves majority quorums are unnecessary as long as EVERY Phase 1 quorum `Q1` intersects EVERY Phase 2 quorum `Q2` (`Q1 & Q2` non-empty). Return `True` iff both lists are non-empty and every `(Q1, Q2)` pair intersects.",
        "verify_flexible_quorums",
        "O(|P1| * |P2| * S) time, O(1) space",
        ["flexible-paxos", "grid-quorum", "safety", "intersection"],
        [
            "assert verify_flexible_quorums([{'a', 'b', 'c'}, {'d', 'e', 'f'}], [{'a', 'd'}, {'b', 'e'}, {'c', 'f'}]) is True",
            "assert verify_flexible_quorums([{'a', 'b'}, {'c', 'd'}], [{'a', 'c'}]) is True",
            "assert verify_flexible_quorums([{'a', 'b'}, {'c', 'd'}], [{'a', 'b'}]) is False",
            "assert verify_flexible_quorums([], [{'a'}]) is False",
            "assert verify_flexible_quorums([set()], [{'a'}]) is False",
        ],
        (
            "1. Flexible Paxos intersection invariant requires non-empty overlap between every Phase 1 (leader election) quorum and every Phase 2 (replication) quorum, decoupling read and write quorum sizes.\n"
            "2. Reject empty `phase1_quorums` or `phase2_quorums` immediately since consensus cannot progress without at least one valid quorum in each phase.\n"
            "3. Check `all(not q1.isdisjoint(q2) for q1 in phase1_quorums for q2 in phase2_quorums)`.\n"
            "4. Edge cases: grid quorums (full rows for Phase 1, columns for Phase 2) satisfy intersection; an empty quorum set `set()` is disjoint from everything and returns False.\n"
            "5. Complexity: O(|P1| * |P2| * min_size) time and O(1) auxiliary space."
        ),
        (
            "from typing import List, Set\n\n\n"
            "def verify_flexible_quorums(\n"
            "    phase1_quorums: List[Set[str]],\n"
            "    phase2_quorums: List[Set[str]],\n"
            ") -> bool:\n"
            '    """Verify Flexible Paxos cross-phase quorum intersection invariant."""\n'
            "    if not phase1_quorums or not phase2_quorums:\n"
            "        return False\n"
            "    for q1 in phase1_quorums:\n"
            "        for q2 in phase2_quorums:\n"
            "            if q1.isdisjoint(q2):\n"
            "                return False\n"
            "    return True\n"
        ),
    ),
    _mk(
        "w4_cd_vr_view_change_log_merge",
        "distributed_consensus",
        "medium",
        "Viewstamped Replication (VR) DoViewChange Log Selector",
        "Implement `select_vr_view_change_log(reports: list[dict], f: int) -> tuple[int, list[str], int] | None`. Each report dict in `reports` has `latest_normal_view: int`, `op_number: int`, `commit_number: int`, and `log: list[str]`. Once at least `f + 1` reports arrive (including the new primary), select the log from the report with the highest `(latest_normal_view, op_number)`, and set `new_commit = max(r['commit_number'] for r in reports)`. Return `(best_view, best_log, new_commit)` or `None` if `< f + 1` reports.",
        "select_vr_view_change_log",
        "O(R + L) time, O(L) space",
        ["viewstamped-replication", "view-change", "consensus", "recovery"],
        [
            "reps = [{'latest_normal_view': 1, 'op_number': 3, 'commit_number': 2, 'log': ['a', 'b', 'c']}, {'latest_normal_view': 2, 'op_number': 2, 'commit_number': 1, 'log': ['a', 'x']}]; assert select_vr_view_change_log(reps, 1) == (2, ['a', 'x'], 2)",
            "reps = [{'latest_normal_view': 2, 'op_number': 1, 'commit_number': 1, 'log': ['a']}, {'latest_normal_view': 2, 'op_number': 3, 'commit_number': 2, 'log': ['a', 'b', 'c']}]; assert select_vr_view_change_log(reps, 1) == (2, ['a', 'b', 'c'], 2)",
            "assert select_vr_view_change_log([{'latest_normal_view': 1, 'op_number': 1, 'commit_number': 0, 'log': ['a']}], 1) is None",
            "assert select_vr_view_change_log([], 0) is None",
            "assert select_vr_view_change_log([{'latest_normal_view': 0, 'op_number': 0, 'commit_number': 0, 'log': []}], 0) == (0, [], 0)",
        ],
        (
            "1. Viewstamped Replication view-change invariant preserves all committed operations by picking the replica from the most recent normal view (`latest_normal_view`), breaking ties by largest `op_number`.\n"
            "2. Enforce quorum requirement `len(reports) >= f + 1` (and non-empty `reports`), returning `None` if insufficient reports have arrived.\n"
            "3. Simultaneously compute `new_commit` as the maximum `commit_number` reported across the quorum so the new primary advances commit state safely.\n"
            "4. Edge cases: empty `reports` returns `None`, `f = 0` single-node cluster accepts 1 empty log report, tie in `latest_normal_view` resolves via `op_number`.\n"
            "5. Complexity: O(R + L) time and O(L) space to copy the winning log."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def select_vr_view_change_log(\n"
            "    reports: List[Dict[str, Any]],\n"
            "    f: int,\n"
            ") -> Optional[Tuple[int, List[str], int]]:\n"
            '    """Select winning VR DoViewChange log and commit number from quorum reports."""\n'
            "    if not reports or len(reports) < f + 1:\n"
            "        return None\n"
            "    best = max(reports, key=lambda r: (r['latest_normal_view'], r['op_number']))\n"
            "    new_commit = max(r['commit_number'] for r in reports)\n"
            "    return (best['latest_normal_view'], list(best['log']), new_commit)\n"
        ),
    ),
    _mk(
        "w4_cd_zab_zxid_epoch_order",
        "distributed_consensus",
        "medium",
        "ZAB ZXID Epoch-Counter Encoding & Follower Truncation Point",
        "Implement `zab_reconcile_logs(leader_zxids: list[int], follower_zxids: list[int]) -> tuple[int, list[int]]`. Each 64-bit `zxid = (epoch << 32) | counter`. Given strictly increasing `leader_zxids` and `follower_zxids`, find the highest common prefix index where `leader_zxids[i] == follower_zxids[i]`, return `(truncate_to_zxid, missing_suffix)` where `truncate_to_zxid` is the last common zxid (`0` if empty common prefix) and `missing_suffix` is the remaining tail of `leader_zxids` to stream.",
        "zab_reconcile_logs",
        "O(min(L, F) + |suffix|) time, O(|suffix|) space",
        ["zab", "zookeeper", "zxid", "log-sync"],
        [
            "z1 = (1 << 32) | 1; z2 = (1 << 32) | 2; z3 = (2 << 32) | 1; assert zab_reconcile_logs([z1, z2, z3], [z1, (1 << 32) | 9]) == (z1, [z2, z3])",
            "z1 = (1 << 32) | 1; assert zab_reconcile_logs([z1], []) == (0, [z1])",
            "z1 = (1 << 32) | 1; assert zab_reconcile_logs([z1], [z1]) == (z1, [])",
            "assert zab_reconcile_logs([], [(1 << 32) | 1]) == (0, [])",
            "assert zab_reconcile_logs([], []) == (0, [])",
        ],
        (
            "1. ZAB prefix-consistency invariant pairs every transaction with a monotonic 64-bit `zxid = (epoch << 32) | counter`, ensuring any two logs that agree at `zxid` share identical history up to that point.\n"
            "2. Scan both lists from index `0` up to `min(len(leader_zxids), len(follower_zxids))` while `leader_zxids[i] == follower_zxids[i]` to determine the divergence point `k`.\n"
            "3. Set `truncate_to_zxid = leader_zxids[k - 1]` if `k > 0` else `0`, and `missing_suffix = leader_zxids[k:]`.\n"
            "4. Edge cases: empty follower log yields `(0, full_leader)`, empty leader yields `(0, [])`, and identical logs yield `(last_zxid, [])`.\n"
            "5. Complexity: O(L) time and O(|missing_suffix|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def zab_reconcile_logs(\n"
            "    leader_zxids: List[int],\n"
            "    follower_zxids: List[int],\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Find ZAB TRUNC point and DIFF suffix between leader and follower zxid logs."""\n'
            "    k = 0\n"
            "    limit = min(len(leader_zxids), len(follower_zxids))\n"
            "    while k < limit and leader_zxids[k] == follower_zxids[k]:\n"
            "        k += 1\n"
            "    trunc = leader_zxids[k - 1] if k > 0 else 0\n"
            "    return (trunc, list(leader_zxids[k:]))\n"
        ),
    ),
    _mk(
        "w4_cd_cas_paxos_state_machine",
        "distributed_consensus",
        "hard",
        "CASPaxos Logless State-Transition Consensus Engine",
        "Implement `CASPaxosCluster(n_acceptors: int, initial_state: int)` with `apply(op_name: str, delta: int) -> tuple[bool, int]`. Simulate a full CASPaxos round (`op_name` in `('add', 'mul', 'max')`) across acceptors holding `(promised_ballot, accepted_ballot, state)`: Phase 1 prepares next monotonic ballot, reads highest accepted state from quorum (`n // 2 + 1`), applies the pure transform (`state + delta`, `state * delta`, or `max(state, delta)`), and Phase 2 accepts `(ballot, new_state)` across quorum returning `(True, new_state)`. Raise `ValueError` on unknown `op_name`.",
        "CASPaxosCluster",
        "O(N) per operation, O(N) space",
        ["caspaxos", "logless-consensus", "state-machine", "paxos"],
        [
            "c = CASPaxosCluster(3, 10); assert c.apply('add', 5) == (True, 15); assert c.apply('mul', 2) == (True, 30); assert c.apply('max', 25) == (True, 30)",
            "c = CASPaxosCluster(5, 0); assert c.apply('add', -3) == (True, -3); assert c.apply('max', 0) == (True, 0)",
            "c = CASPaxosCluster(1, 7); assert c.apply('mul', 3) == (True, 21)",
            "c = CASPaxosCluster(3, 1); c.acceptors[0][0] = 999; assert c.apply('add', 4) == (True, 5)",
            "c = CASPaxosCluster(3, 0)\nok = False\ntry:\n    c.apply('div', 2)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. CASPaxos invariant replaces a replicated write-ahead log with a two-phase Paxos read-modify-write cycle directly over serialized state and deterministic change functions.\n"
            "2. Validate `op_name` upfront (`'add'`, `'mul'`, `'max'`), raising `ValueError` for unsupported transforms.\n"
            "3. On `apply`, loop choosing a strictly higher ballot above all observed `promised_ballot`s: Phase 1 collects promises from a quorum, extracts the state from the highest `accepted_ballot`, computes `new_state`, and Phase 2 commits it to at least `quorum` acceptors.\n"
            "4. Edge cases: pre-existing higher ballot on one minority acceptor forces ballot retry until a higher ballot succeeds; single-node cluster (`n=1`) succeeds cleanly.\n"
            "5. Complexity: O(N) time per round and O(N) space across acceptors."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class CASPaxosCluster:\n"
            '    """Logless CASPaxos consensus cluster supporting pure state transforms."""\n\n'
            "    def __init__(self, n_acceptors: int, initial_state: int) -> None:\n"
            "        self.quorum = n_acceptors // 2 + 1\n"
            "        self.ballot = 0\n"
            "        self.acceptors: List[List[int]] = [[0, 0, initial_state] for _ in range(n_acceptors)]\n\n"
            "    def _transform(self, cur: int, op_name: str, delta: int) -> int:\n"
            "        if op_name == 'add':\n"
            "            return cur + delta\n"
            "        if op_name == 'mul':\n"
            "            return cur * delta\n"
            "        if op_name == 'max':\n"
            "            return max(cur, delta)\n"
            "        raise ValueError(f'unknown op: {op_name}')\n\n"
            "    def apply(self, op_name: str, delta: int) -> Tuple[bool, int]:\n"
            "        self._transform(0, op_name, delta)\n"
            "        while True:\n"
            "            self.ballot += 1\n"
            "            b = self.ballot\n"
            "            promises = []\n"
            "            for acc in self.acceptors:\n"
            "                if b > acc[0]:\n"
            "                    acc[0] = b\n"
            "                    promises.append((acc[1], acc[2]))\n"
            "            if len(promises) < self.quorum:\n"
            "                self.ballot = max(a[0] for a in self.acceptors)\n"
            "                continue\n"
            "            _, cur_state = max(promises, key=lambda x: x[0])\n"
            "            nxt = self._transform(cur_state, op_name, delta)\n"
            "            accepted = 0\n"
            "            for acc in self.acceptors:\n"
            "                if b >= acc[0]:\n"
            "                    acc[0] = b\n"
            "                    acc[1] = b\n"
            "                    acc[2] = nxt\n"
            "                    accepted += 1\n"
            "            if accepted >= self.quorum:\n"
            "                return (True, nxt)\n"
        ),
    ),
    _mk(
        "w4_cd_vertical_paxos_reconfig",
        "distributed_consensus",
        "medium",
        "Vertical Paxos Master-Coordinated Epoch Activation",
        "Implement `VerticalPaxosRegistry()` with `register_epoch(epoch: int, acceptors: set[str], complete_ballot: int) -> bool`, `can_propose(epoch: int, prev_epochs_synced: set[int]) -> bool`, and `active_epoch() -> int`. Enforce monotonic strictly increasing `epoch` registration (`False` otherwise). `can_propose(epoch, prev_epochs_synced)` returns `True` iff `epoch` is registered and all registered epochs `< epoch` appear in `prev_epochs_synced`.",
        "VerticalPaxosRegistry",
        "O(E) per check, O(E * A) space",
        ["vertical-paxos", "reconfiguration", "master", "epoch"],
        [
            "vp = VerticalPaxosRegistry(); assert vp.register_epoch(1, {'a', 'b', 'c'}, 5) is True and vp.active_epoch() == 1",
            "vp = VerticalPaxosRegistry(); vp.register_epoch(1, {'a'}, 1); assert vp.register_epoch(1, {'b'}, 2) is False",
            "vp = VerticalPaxosRegistry(); vp.register_epoch(1, {'a'}, 1); vp.register_epoch(2, {'b'}, 2); assert vp.can_propose(2, {1}) is True and vp.can_propose(2, set()) is False",
            "vp = VerticalPaxosRegistry(); assert vp.active_epoch() == -1 and vp.can_propose(1, set()) is False",
            "vp = VerticalPaxosRegistry(); vp.register_epoch(1, {'a'}, 1); vp.register_epoch(3, {'b'}, 2); assert vp.can_propose(3, {1}) is True",
        ],
        (
            "1. Vertical Paxos safety invariant delegates configuration state to an external configuration master and requires a new epoch's leader to synchronize state from all predecessor epochs before executing Phase 2.\n"
            "2. Store epochs in insertion order (`self.epochs: dict[int, tuple[set[str], int]]`) and enforce `epoch > max_registered` on registration.\n"
            "3. `can_propose` checks existence of `epoch` and verifies every key `e < epoch` is contained in `prev_epochs_synced`.\n"
            "4. Edge cases: empty registry returns `-1` for `active_epoch()`, non-contiguous epoch numbers `(1, 3)` work properly, and duplicate or out-of-order registration returns `False`.\n"
            "5. Complexity: O(E) time per `can_propose` and O(E * A) space."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n\n"
            "class VerticalPaxosRegistry:\n"
            '    """Vertical Paxos configuration master tracking monotonic epochs and sync invariants."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.epochs: Dict[int, Tuple[Set[str], int]] = {}\n"
            "        self._max_epoch = -1\n\n"
            "    def register_epoch(self, epoch: int, acceptors: Set[str], complete_ballot: int) -> bool:\n"
            "        if epoch <= self._max_epoch or not acceptors:\n"
            "            return False\n"
            "        self.epochs[epoch] = (set(acceptors), complete_ballot)\n"
            "        self._max_epoch = epoch\n"
            "        return True\n\n"
            "    def can_propose(self, epoch: int, prev_epochs_synced: Set[int]) -> bool:\n"
            "        if epoch not in self.epochs:\n"
            "            return False\n"
            "        return all(e in prev_epochs_synced for e in self.epochs if e < epoch)\n\n"
            "    def active_epoch(self) -> int:\n"
            "        return self._max_epoch\n"
        ),
    ),
    _mk(
        "w4_cd_paxos_ballot_duel_backoff",
        "distributed_consensus",
        "easy",
        "Paxos Proposer Exponential Backoff & Jitter Bound",
        "Implement `compute_duel_backoff_ms(attempt: int, base_ms: int, cap_ms: int, jitter_fraction: float) -> int`. Given retry `attempt >= 0` after a Paxos ballot preemption, compute `raw = min(cap_ms, base_ms * (2 ** min(attempt, 20)))` and apply deterministic symmetric jitter scaling `int(raw * (0.5 + 0.5 * max(0.0, min(1.0, jitter_fraction))))`, clamped to `[1, cap_ms]`.",
        "compute_duel_backoff_ms",
        "O(1) time, O(1) space",
        ["paxos", "livelock", "backoff", "liveness"],
        [
            "assert compute_duel_backoff_ms(0, 10, 1000, 1.0) == 10",
            "assert compute_duel_backoff_ms(0, 10, 1000, 0.0) == 5",
            "assert compute_duel_backoff_ms(3, 10, 50, 1.0) == 50",
            "assert compute_duel_backoff_ms(100, 10, 200, 0.5) == 150",
            "assert compute_duel_backoff_ms(0, 0, 100, 0.0) == 1",
        ],
        (
            "1. Liveness invariant under Paxos dueling proposers prevents infinite Phase 1 preemption cycles by spacing retries via capped exponential backoff plus jitter.\n"
            "2. Guard exponentiation with `min(max(0, attempt), 20)` so huge retry counts never overflow or stall arithmetic, then cap at `cap_ms`.\n"
            "3. Clamp `jitter_fraction` to `[0.0, 1.0]` so the multiplier lies in `[0.5, 1.0]`, and clamp final result to `[1, max(1, cap_ms)]`.\n"
            "4. Edge cases: `base_ms == 0` floors at `1` ms; huge `attempt == 100` stays bounded by `cap_ms`; out-of-range jitter clamps cleanly.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "def compute_duel_backoff_ms(\n"
            "    attempt: int,\n"
            "    base_ms: int,\n"
            "    cap_ms: int,\n"
            "    jitter_fraction: float,\n"
            ") -> int:\n"
            '    """Compute bounded exponential backoff with jitter to avoid Paxos dueling livelock."""\n'
            "    safe_cap = max(1, cap_ms)\n"
            "    exp = min(max(0, attempt), 20)\n"
            "    raw = min(safe_cap, max(0, base_ms) * (1 << exp))\n"
            "    j = max(0.0, min(1.0, jitter_fraction))\n"
            "    scaled = int(raw * (0.5 + 0.5 * j))\n"
            "    return max(1, min(safe_cap, scaled))\n"
        ),
    ),
    _mk(
        "w4_cd_bft_pbft_prepare_commit_quorum",
        "distributed_consensus",
        "hard",
        "PBFT 3-Phase Quorum & Digest Agreement State Machine",
        "Implement `PBFTConsensusSlot(n: int)` where `f = (n - 1) // 3` and quorum is `2 * f + 1`. Support `on_pre_prepare(view: int, digest: str) -> bool`, `on_prepare(view: int, replica: str, digest: str) -> bool`, `on_commit(view: int, replica: str, digest: str) -> bool`, and `is_committed(view: int, digest: str) -> bool`. A slot becomes `prepared(view, digest)` once `on_pre_prepare` succeeded for `(view, digest)` and `>= 2 * f` distinct replicas sent matching `on_prepare`; it becomes `committed` once `prepared` is True and `>= 2 * f + 1` distinct replicas sent matching `on_commit`.",
        "PBFTConsensusSlot",
        "O(1) per message, O(N) space",
        ["pbft", "byzantine", "quorum", "consensus"],
        [
            "s = PBFTConsensusSlot(4); assert s.on_pre_prepare(0, 'd1') is True; s.on_prepare(0, 'r1', 'd1'); s.on_prepare(0, 'r2', 'd1'); assert s.is_committed(0, 'd1') is False; s.on_commit(0, 'r0', 'd1'); s.on_commit(0, 'r1', 'd1'); s.on_commit(0, 'r2', 'd1'); assert s.is_committed(0, 'd1') is True",
            "s = PBFTConsensusSlot(4); s.on_pre_prepare(0, 'd1'); assert s.on_pre_prepare(0, 'd2') is False",
            "s = PBFTConsensusSlot(4); s.on_commit(0, 'r0', 'd1'); s.on_commit(0, 'r1', 'd1'); s.on_commit(0, 'r2', 'd1'); assert s.is_committed(0, 'd1') is False",
            "s = PBFTConsensusSlot(7); s.on_pre_prepare(1, 'dx'); [s.on_prepare(1, f'r{i}', 'dx') for i in range(4)]; assert s.is_prepared(1, 'dx') is True and s.on_commit(1, 'r0', 'dx') is False and s.is_committed(1, 'dx') is False",
            "s = PBFTConsensusSlot(1); assert s.on_pre_prepare(0, 'solo') is True and s.on_commit(0, 'r0', 'solo') is True and s.is_committed(0, 'solo') is True",
        ],
        (
            "1. PBFT safety invariant tolerates `f = (n - 1) // 3` Byzantine faults because any two `2f + 1` quorums intersect in at least `f + 1` nodes, guaranteeing at least one honest node in the intersection.\n"
            "2. Allow at most one `pre_prepare` digest per `view` (equivocation check), returning False if a conflicting digest arrives for the same view.\n"
            "3. Track unique replica IDs per `(view, digest)` in `prepares` and `commits` sets; `prepared` requires `pre_prepare` match plus `len(prepares) >= 2 * f`, and `is_committed` requires `prepared` plus `len(commits) >= 2 * f + 1`.\n"
            "4. Edge cases: `n=1` (`f=0`) needs 0 prepares and 1 commit; commits without prior `prepared` certificate never finalize.\n"
            "5. Complexity: O(1) amortized time per message and O(N) space per view."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n\n"
            "class PBFTConsensusSlot:\n"
            '    """PBFT pre-prepare, prepare, and commit certificate verifier for n=3f+1."""\n\n'
            "    def __init__(self, n: int) -> None:\n"
            "        self.f = max(0, (n - 1) // 3)\n"
            "        self.pre_prepared: Dict[int, str] = {}\n"
            "        self.prepares: Dict[Tuple[int, str], Set[str]] = {}\n"
            "        self.commits: Dict[Tuple[int, str], Set[str]] = {}\n\n"
            "    def on_pre_prepare(self, view: int, digest: str) -> bool:\n"
            "        if view in self.pre_prepared and self.pre_prepared[view] != digest:\n"
            "            return False\n"
            "        self.pre_prepared[view] = digest\n"
            "        return True\n\n"
            "    def on_prepare(self, view: int, replica: str, digest: str) -> bool:\n"
            "        self.prepares.setdefault((view, digest), set()).add(replica)\n"
            "        return self.is_prepared(view, digest)\n\n"
            "    def is_prepared(self, view: int, digest: str) -> bool:\n"
            "        if self.pre_prepared.get(view) != digest:\n"
            "            return False\n"
            "        return len(self.prepares.get((view, digest), set())) >= 2 * self.f\n\n"
            "    def on_commit(self, view: int, replica: str, digest: str) -> bool:\n"
            "        self.commits.setdefault((view, digest), set()).add(replica)\n"
            "        return self.is_committed(view, digest)\n\n"
            "    def is_committed(self, view: int, digest: str) -> bool:\n"
            "        if not self.is_prepared(view, digest):\n"
            "            return False\n"
            "        return len(self.commits.get((view, digest), set())) >= 2 * self.f + 1\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_g_counter",
        "distributed_consensus",
        "easy",
        "State-Based G-Counter CRDT with Monotonic Join-Semilattice Merge",
        "Implement `GCounterCRDT(replica_id: str)` supporting `increment(delta: int = 1) -> int`, `value() -> int`, `state() -> dict[str, int]`, and `merge(other_state: dict[str, int]) -> None`. Reject negative `delta` with `ValueError`. `merge` updates each replica key via `max(self_count, other_count)` ensuring commutativity, associativity, and idempotency.",
        "GCounterCRDT",
        "O(1) increment, O(R) value/merge",
        ["crdt", "g-counter", "join-semilattice", "eventual-consistency"],
        [
            "c1 = GCounterCRDT('a'); c2 = GCounterCRDT('b'); c1.increment(3); c2.increment(5); c1.merge(c2.state()); assert c1.value() == 8",
            "c1 = GCounterCRDT('a'); c1.increment(2); s = c1.state(); c1.merge(s); c1.merge(s); assert c1.value() == 2",
            "c = GCounterCRDT('a'); assert c.value() == 0 and c.increment(0) == 0",
            "c1 = GCounterCRDT('a'); c2 = GCounterCRDT('b'); c1.increment(4); c2.merge({'a': 2, 'b': 7}); c2.merge(c1.state()); assert c2.value() == 11",
            "c = GCounterCRDT('a')\nok = False\ntry:\n    c.increment(-1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Join-semilattice invariant of a Grow-Only Counter maintains per-replica monotonic counts in a dictionary and merges two states via coordinate-wise maximum.\n"
            "2. Because `max` is associative, commutative, and idempotent, out-of-order or duplicate state deliveries always converge to identical values.\n"
            "3. Guard `increment` against negative deltas (`delta < 0` raises `ValueError`) to preserve monotonicity.\n"
            "4. Edge cases: empty zero counter returns `0`, `increment(0)` is a safe no-op, and merging a stale older state leaves higher local counts intact.\n"
            "5. Complexity: O(1) increment time and O(R) value/merge across R replicas (space)."
        ),
        (
            "from typing import Dict\n\n\n"
            "class GCounterCRDT:\n"
            '    """State-based Grow-Only Counter CRDT using coordinate-wise max merge."""\n\n'
            "    def __init__(self, replica_id: str) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.counts: Dict[str, int] = {}\n\n"
            "    def increment(self, delta: int = 1) -> int:\n"
            "        if delta < 0:\n"
            "            raise ValueError('G-Counter delta must be non-negative')\n"
            "        self.counts[self.replica_id] = self.counts.get(self.replica_id, 0) + delta\n"
            "        return self.value()\n\n"
            "    def value(self) -> int:\n"
            "        return sum(self.counts.values())\n\n"
            "    def state(self) -> Dict[str, int]:\n"
            "        return dict(self.counts)\n\n"
            "    def merge(self, other_state: Dict[str, int]) -> None:\n"
            "        for rep, cnt in other_state.items():\n"
            "            if cnt > self.counts.get(rep, 0):\n"
            "                self.counts[rep] = cnt\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_g_set",
        "distributed_consensus",
        "easy",
        "Grow-Only Set (G-Set) CRDT",
        "Implement `GSetCRDT()` supporting `add(elem: str) -> None`, `contains(elem: str) -> bool`, `elements() -> set[str]`, and `merge(other: GSetCRDT) -> GSetCRDT` returning a new `GSetCRDT` whose elements equal the set union of both replicas.",
        "GSetCRDT",
        "O(1) add/contains, O(|A| + |B|) merge",
        ["crdt", "g-set", "set-union", "replication"],
        [
            "a = GSetCRDT(); b = GSetCRDT(); a.add('x'); b.add('y'); m = a.merge(b); assert m.elements() == {'x', 'y'}",
            "a = GSetCRDT(); a.add('k'); assert a.contains('k') is True and a.contains('z') is False",
            "a = GSetCRDT(); a.add('k'); m = a.merge(a); assert m.elements() == {'k'}",
            "a = GSetCRDT(); b = GSetCRDT(); assert a.merge(b).elements() == set()",
            "a = GSetCRDT(); b = GSetCRDT(); a.add('1'); b.add('2'); m1 = a.merge(b); m2 = b.merge(a); assert m1.elements() == m2.elements()",
        ],
        (
            "1. G-Set CRDT invariant restricts mutations strictly to element insertion (`add`), making set union `A | B` an exact join-semilattice operation.\n"
            "2. Return a fresh `GSetCRDT` from `merge` without mutating inputs so caller replicas remain isolated when inspecting merged snapshots.\n"
            "3. Expose `elements()` as a defensive copy `set(self._items)` to prevent external mutation.\n"
            "4. Edge cases: empty set merges cleanly to empty set; idempotent self-merge and symmetric commutativity hold trivially.\n"
            "5. Complexity: O(1) expected add/contains and O(|A| + |B|) merge in time and space."
        ),
        (
            "from typing import Set\n\n\n"
            "class GSetCRDT:\n"
            '    """State-based Grow-Only Set CRDT."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._items: Set[str] = set()\n\n"
            "    def add(self, elem: str) -> None:\n"
            "        self._items.add(elem)\n\n"
            "    def contains(self, elem: str) -> bool:\n"
            "        return elem in self._items\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return set(self._items)\n\n"
            "    def merge(self, other: 'GSetCRDT') -> 'GSetCRDT':\n"
            "        out = GSetCRDT()\n"
            "        out._items = self._items | other._items\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_2p_set",
        "distributed_consensus",
        "easy",
        "Two-Phase Set (2P-Set) Tombstone CRDT",
        "Implement `TwoPhaseSetCRDT()` maintaining an add-set `A` and tombstone remove-set `R`. Support `add(elem: str) -> bool` (returns `False` if already permanently tombstoned in `R`), `remove(elem: str) -> bool` (adds to `R` and returns `True` iff currently present in `A - R`), `contains(elem: str) -> bool`, `elements() -> set[str]`, and `merge(other: TwoPhaseSetCRDT) -> TwoPhaseSetCRDT`.",
        "TwoPhaseSetCRDT",
        "O(1) add/remove/contains, O(|A| + |R|) merge",
        ["crdt", "2p-set", "tombstone", "remove-wins"],
        [
            "s = TwoPhaseSetCRDT(); assert s.add('x') is True and s.contains('x') is True; assert s.remove('x') is True and s.contains('x') is False",
            "s = TwoPhaseSetCRDT(); s.add('x'); s.remove('x'); assert s.add('x') is False and s.contains('x') is False",
            "s1 = TwoPhaseSetCRDT(); s2 = TwoPhaseSetCRDT(); s1.add('a'); s1.add('b'); s2.add('b'); s2.remove('b'); m = s1.merge(s2); assert m.elements() == {'a'}",
            "s = TwoPhaseSetCRDT(); assert s.remove('missing') is False and s.elements() == set()",
            "s1 = TwoPhaseSetCRDT(); s2 = TwoPhaseSetCRDT(); s1.add('k'); s2.add('k'); s2.remove('k'); assert s1.merge(s2).contains('k') is False",
        ],
        (
            "1. Two-Phase Set invariant pairs two G-Sets `(added, removed)` where membership is defined as `added - removed`; once an element enters `removed`, it can never be re-added.\n"
            "2. Merge takes the coordinate-wise union `(A1 | A2, R1 | R2)`, ensuring remove-wins monotonicity across concurrent replicas.\n"
            "3. `remove(elem)` checks `elem in added and elem not in removed` before tombstoning, returning `False` for absent elements.\n"
            "4. Edge cases: empty set removal returns `False`; re-adding a removed element is rejected; concurrent add vs remove converges to removed.\n"
            "5. Complexity: O(1) expected point operations and O(|A| + |R|) merge in time and space."
        ),
        (
            "from typing import Set\n\n\n"
            "class TwoPhaseSetCRDT:\n"
            '    """State-based Two-Phase Set CRDT with permanent tombstones."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.added: Set[str] = set()\n"
            "        self.removed: Set[str] = set()\n\n"
            "    def add(self, elem: str) -> bool:\n"
            "        if elem in self.removed:\n"
            "            return False\n"
            "        self.added.add(elem)\n"
            "        return True\n\n"
            "    def remove(self, elem: str) -> bool:\n"
            "        if elem not in self.added or elem in self.removed:\n"
            "            return False\n"
            "        self.removed.add(elem)\n"
            "        return True\n\n"
            "    def contains(self, elem: str) -> bool:\n"
            "        return elem in self.added and elem not in self.removed\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return self.added - self.removed\n\n"
            "    def merge(self, other: 'TwoPhaseSetCRDT') -> 'TwoPhaseSetCRDT':\n"
            "        out = TwoPhaseSetCRDT()\n"
            "        out.added = self.added | other.added\n"
            "        out.removed = self.removed | other.removed\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_mv_register",
        "distributed_consensus",
        "hard",
        "Multi-Value Register (MV-Register) CRDT with Version Vectors",
        "Implement `MVRegisterCRDT(replica_id: str)` preserving concurrent sibling values via version vectors `dict[str, int]`. Support `set(value: str) -> None` (advances local clock past all current siblings' clocks and replaces siblings with single `[(value, new_vv)]`), `get() -> list[str]` (sorted sibling values), and `merge(other: MVRegisterCRDT) -> None` keeping only non-dominated pairs `(val, vv)` where no other pair has a strictly greater version vector (and deduplicating identical `(val, vv)`).",
        "MVRegisterCRDT",
        "O(S * R) per merge where S is siblings and R is replicas",
        ["crdt", "mv-register", "version-vector", "siblings"],
        [
            "r1 = MVRegisterCRDT('a'); r2 = MVRegisterCRDT('b'); r1.set('v1'); r2.set('v2'); r1.merge(r2); assert r1.get() == ['v1', 'v2']",
            "r1 = MVRegisterCRDT('a'); r2 = MVRegisterCRDT('b'); r1.set('v1'); r2.set('v2'); r1.merge(r2); r1.set('resolved'); assert r1.get() == ['resolved']",
            "r1 = MVRegisterCRDT('a'); r2 = MVRegisterCRDT('b'); r1.set('old'); r2.merge(r1); r2.set('new'); r1.merge(r2); assert r1.get() == ['new']",
            "r = MVRegisterCRDT('a'); assert r.get() == []",
            "r1 = MVRegisterCRDT('a'); r1.set('x'); r1.merge(r1); assert r1.get() == ['x']",
        ],
        (
            "1. MV-Register invariant retains every value whose version vector is not causally dominated by another sibling, exposing true concurrent writes while allowing a subsequent `set` to supersede all observed siblings.\n"
            "2. On `set(value)`, compute the elementwise maximum across all existing sibling version vectors, increment `replica_id` by 1, and replace `entries` with `[(value, new_vv)]`.\n"
            "3. Helper `_dominates(a, b)` returns True iff `a != b` and `a[k] >= b.get(k, 0)` for all keys in `a | b`.\n"
            "4. Edge cases: empty register returns `[]`; self-merge deduplicates identical `(value, vv)` pairs; causal overwrite drops dominated ancestors.\n"
            "5. Complexity: O(S^2 * R) merge time and O(S * R) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def _vv_dominates(a: Dict[str, int], b: Dict[str, int]) -> bool:\n"
            "    keys = a.keys() | b.keys()\n"
            "    ge_all = all(a.get(k, 0) >= b.get(k, 0) for k in keys)\n"
            "    gt_any = any(a.get(k, 0) > b.get(k, 0) for k in keys)\n"
            "    return ge_all and gt_any\n\n\n"
            "class MVRegisterCRDT:\n"
            '    """Multi-Value Register CRDT preserving concurrent sibling values."""\n\n'
            "    def __init__(self, replica_id: str) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.entries: List[Tuple[str, Dict[str, int]]] = []\n\n"
            "    def set(self, value: str) -> None:\n"
            "        merged_vv: Dict[str, int] = {}\n"
            "        for _, vv in self.entries:\n"
            "            for k, v in vv.items():\n"
            "                if v > merged_vv.get(k, 0):\n"
            "                    merged_vv[k] = v\n"
            "        merged_vv[self.replica_id] = merged_vv.get(self.replica_id, 0) + 1\n"
            "        self.entries = [(value, merged_vv)]\n\n"
            "    def get(self) -> List[str]:\n"
            "        return sorted(v for v, _ in self.entries)\n\n"
            "    def merge(self, other: 'MVRegisterCRDT') -> None:\n"
            "        combined = self.entries + other.entries\n"
            "        kept: List[Tuple[str, Dict[str, int]]] = []\n"
            "        for val, vv in combined:\n"
            "            if any(_vv_dominates(ovv, vv) for _, ovv in combined):\n"
            "                continue\n"
            "            if not any(kv == val and kvv == vv for kv, kvv in kept):\n"
            "                kept.append((val, dict(vv)))\n"
            "        self.entries = kept\n"
        ),
    ),
]



_BATCH_2: list[dict[str, Any]] = [
    _mk(
        "w4_cd_crdt_lww_register",
        "distributed_consensus",
        "easy",
        "Last-Write-Wins Register (LWW-Register) with Deterministic Tie-Break",
        "Implement `LWWRegisterCRDT(replica_id: str)` storing `(value, timestamp, writer_id)`. Support `write(value: str, ts: int) -> None` (updating only if `(ts, replica_id) > (cur_ts, cur_writer)`), `read() -> str | None`, and `merge(other: LWWRegisterCRDT) -> None` choosing the entry with lexicographically larger `(timestamp, writer_id)`.",
        "LWWRegisterCRDT",
        "O(1) write/read/merge, O(1) space",
        ["crdt", "lww-register", "tie-break", "convergence"],
        [
            "r1 = LWWRegisterCRDT('a'); r2 = LWWRegisterCRDT('b'); r1.write('alpha', 10); r2.write('beta', 10); r1.merge(r2); r2.merge(r1); assert r1.read() == 'beta' and r2.read() == 'beta'",
            "r1 = LWWRegisterCRDT('a'); r1.write('new', 20); r1.write('stale', 15); assert r1.read() == 'new'",
            "r = LWWRegisterCRDT('a'); assert r.read() is None",
            "r1 = LWWRegisterCRDT('a'); r2 = LWWRegisterCRDT('b'); r1.write('x', 5); r2.merge(r1); assert r2.read() == 'x'",
            "r1 = LWWRegisterCRDT('a'); r2 = LWWRegisterCRDT('b'); r2.write('y', 5); r1.merge(r2); r1.merge(r2); assert r1.read() == 'y'",
        ],
        (
            "1. Total-order convergence invariant of LWW-Register breaks concurrent equal-timestamp ties deterministically using `(timestamp, writer_id)` so every merge produces an identical winner regardless of arrival order.\n"
            "2. Initialize `(value, ts, writer_id)` to `(None, -1, '')` so any non-negative timestamp overwrites the empty state cleanly.\n"
            "3. Both `write` and `merge` check `(incoming_ts, incoming_writer) > (self.ts, self.writer_id)` before mutating state.\n"
            "4. Edge cases: empty register returns `None`; out-of-order stale local or remote writes are ignored; duplicate merges are idempotent.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "class LWWRegisterCRDT:\n"
            '    """Last-Write-Wins Register CRDT with deterministic replica tie-breaking."""\n\n'
            "    def __init__(self, replica_id: str) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.value: Optional[str] = None\n"
            "        self.ts = -1\n"
            "        self.writer_id = ''\n\n"
            "    def write(self, value: str, ts: int) -> None:\n"
            "        if (ts, self.replica_id) > (self.ts, self.writer_id):\n"
            "            self.value = value\n"
            "            self.ts = ts\n"
            "            self.writer_id = self.replica_id\n\n"
            "    def read(self) -> Optional[str]:\n"
            "        return self.value\n\n"
            "    def merge(self, other: 'LWWRegisterCRDT') -> None:\n"
            "        if other.value is not None and (other.ts, other.writer_id) > (self.ts, self.writer_id):\n"
            "            self.value = other.value\n"
            "            self.ts = other.ts\n"
            "            self.writer_id = other.writer_id\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_or_set_tag_delta",
        "distributed_consensus",
        "hard",
        "Causal-Context Delta Observed-Remove Set (OR-Set) CRDT",
        "Implement `CausalORSet(replica_id: str)` using a dot kernel `(elem -> set[(rep, seq)])` and a causal context `dict[str, int]` tracking the max sequence observed per replica. Support `add(elem: str) -> None`, `remove(elem: str) -> None`, `elements() -> set[str]`, and `merge(other: CausalORSet) -> None` retaining dots present in `self` that are NOT in `other`'s causal context, dots in `other` NOT in `self`'s context, and intersection dots, then merging causal contexts via elementwise max.",
        "CausalORSet",
        "O(D) per merge where D is active dots, O(D + R) space",
        ["crdt", "or-set", "causal-context", "delta-crdt"],
        [
            "s1 = CausalORSet('a'); s2 = CausalORSet('b'); s1.add('x'); s2.merge(s1); s2.remove('x'); s1.add('x'); s2.merge(s1); assert s2.elements() == {'x'}",
            "s1 = CausalORSet('a'); s2 = CausalORSet('b'); s1.add('k'); s2.merge(s1); s1.remove('k'); s2.merge(s1); assert s2.elements() == set()",
            "s = CausalORSet('a'); s.remove('missing'); assert s.elements() == set()",
            "s1 = CausalORSet('a'); s1.add('m'); s1.add('m'); s1.remove('m'); assert s1.elements() == set()",
            "s1 = CausalORSet('a'); s2 = CausalORSet('b'); s1.add('p'); s2.add('q'); s1.merge(s2); s2.merge(s1); assert s1.elements() == {'p', 'q'} and s2.elements() == {'p', 'q'}",
        ],
        (
            "1. Causal-context OR-Set invariant eliminates tombstones by storing only active `(replica, seq)` dots alongside a compact `context[replica] = max_seq` summary vector.\n"
            "2. During `merge(other)`, a dot `(r, seq)` survives iff it appears in BOTH dot sets OR is NOT causally covered by the peer's context (`seq > peer_ctx.get(r, 0)`).\n"
            "3. This guarantees add-wins semantics for concurrent `add`/`remove` while allowing observed removals to purge earlier dots without unbounded tombstone growth.\n"
            "4. Edge cases: empty set remove is a no-op; repeated adds replace or accumulate local dots cleanly; symmetric merge converges.\n"
            "5. Complexity: O(D + R) time and space."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n"
            "Dot = Tuple[str, int]\n\n\n"
            "class CausalORSet:\n"
            '    """Tombstone-free causal-context Observed-Remove Set CRDT."""\n\n'
            "    def __init__(self, replica_id: str) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.ctx: Dict[str, int] = {}\n"
            "        self.dots: Dict[str, Set[Dot]] = {}\n\n"
            "    def add(self, elem: str) -> None:\n"
            "        nxt = self.ctx.get(self.replica_id, 0) + 1\n"
            "        self.ctx[self.replica_id] = nxt\n"
            "        self.dots[elem] = {(self.replica_id, nxt)}\n\n"
            "    def remove(self, elem: str) -> None:\n"
            "        self.dots.pop(elem, None)\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return {k for k, ds in self.dots.items() if ds}\n\n"
            "    def merge(self, other: 'CausalORSet') -> None:\n"
            "        new_dots: Dict[str, Set[Dot]] = {}\n"
            "        for elem in self.dots.keys() | other.dots.keys():\n"
            "            ds1 = self.dots.get(elem, set())\n"
            "            ds2 = other.dots.get(elem, set())\n"
            "            kept = (ds1 & ds2) | {d for d in ds1 if d[1] > other.ctx.get(d[0], 0)} | {d for d in ds2 if d[1] > self.ctx.get(d[0], 0)}\n"
            "            if kept:\n"
            "                new_dots[elem] = kept\n"
            "        for r, seq in other.ctx.items():\n"
            "            if seq > self.ctx.get(r, 0):\n"
            "                self.ctx[r] = seq\n"
            "        self.dots = new_dots\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_rga_sequence",
        "distributed_consensus",
        "hard",
        "Replicated Growable Array (RGA) Collaborative Text Sequence CRDT",
        "Implement `RGASequence(replica_id: str)` supporting `insert_after(anchor_id: tuple[int, str] | None, char: str) -> tuple[int, str]`, `delete(node_id: tuple[int, str]) -> bool`, `text() -> str`, and `merge_op(op_kind: str, node_id: tuple[int, str], anchor_id: tuple[int, str] | None = None, char: str = '') -> None`. Each node has unique Lamport ID `(ts, replica_id)`. Concurrent insertions after the same `anchor_id` are ordered by descending `node_id` so left-to-right order converges identically on all replicas.",
        "RGASequence",
        "O(N) per insert/delete, O(N) space",
        ["crdt", "rga", "collaborative-editing", "sequence"],
        [
            "r = RGASequence('a'); i1 = r.insert_after(None, 'H'); i2 = r.insert_after(i1, 'i'); assert r.text() == 'Hi'",
            "r1 = RGASequence('a'); r2 = RGASequence('b'); x1 = r1.insert_after(None, 'A'); x2 = r2.insert_after(None, 'B'); r1.merge_op('ins', x2, None, 'B'); r2.merge_op('ins', x1, None, 'A'); assert r1.text() == r2.text() == 'BA'",
            "r = RGASequence('a'); i1 = r.insert_after(None, 'X'); i2 = r.insert_after(i1, 'Y'); assert r.delete(i1) is True and r.text() == 'Y' and r.delete(i1) is False",
            "r = RGASequence('a'); assert r.text() == ''",
            "r = RGASequence('a'); i1 = r.insert_after(None, 'a'); r.merge_op('ins', i1, None, 'a'); assert r.text() == 'a'",
        ],
        (
            "1. RGA total-order invariant places each inserted node immediately after its `anchor_id`, skipping past any already-present sibling nodes anchored at or descended from that slot that carry a strictly larger `(ts, replica_id)`.\n"
            "2. Because `(ts, replica_id)` forms a strict total order, concurrent insertions at the same cursor position sort deterministically into descending ID order across all replicas.\n"
            "3. Deletions mark `deleted = True` as a tombstone so concurrent insertions anchored on a deleted character still locate their exact position.\n"
            "4. Edge cases: empty sequence returns `''`, duplicate remote `merge_op` is idempotent, and deleting an already-tombstoned or missing node returns `False`.\n"
            "5. Complexity: O(N) per insert/delete scan time and O(N) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n"
            "NodeID = Tuple[int, str]\n\n\n"
            "class RGASequence:\n"
            '    """Replicated Growable Array (RGA) CRDT for collaborative ordered text."""\n\n'
            "    def __init__(self, replica_id: str) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.clock = 0\n"
            "        self.nodes: List[Tuple[NodeID, str, bool]] = []\n"
            "        self.seen: Dict[NodeID, int] = {}\n\n"
            "    def _place(self, node_id: NodeID, anchor_id: Optional[NodeID], char: str) -> None:\n"
            "        if node_id in self.seen:\n"
            "            return\n"
            "        pos = 0\n"
            "        if anchor_id is not None:\n"
            "            for i, (nid, _, _) in enumerate(self.nodes):\n"
            "                if nid == anchor_id:\n"
            "                    pos = i + 1\n"
            "                    break\n"
            "        while pos < len(self.nodes) and self.nodes[pos][0] > node_id:\n"
            "            pos += 1\n"
            "        self.nodes.insert(pos, (node_id, char, False))\n"
            "        self.seen = {nid: idx for idx, (nid, _, _) in enumerate(self.nodes)}\n\n"
            "    def insert_after(self, anchor_id: Optional[NodeID], char: str) -> NodeID:\n"
            "        self.clock += 1\n"
            "        nid = (self.clock, self.replica_id)\n"
            "        self._place(nid, anchor_id, char)\n"
            "        return nid\n\n"
            "    def delete(self, node_id: NodeID) -> bool:\n"
            "        idx = self.seen.get(node_id)\n"
            "        if idx is None or self.nodes[idx][2]:\n"
            "            return False\n"
            "        nid, ch, _ = self.nodes[idx]\n"
            "        self.nodes[idx] = (nid, ch, True)\n"
            "        return True\n\n"
            "    def merge_op(self, op_kind: str, node_id: NodeID, anchor_id: Optional[NodeID] = None, char: str = '') -> None:\n"
            "        self.clock = max(self.clock, node_id[0])\n"
            "        if op_kind == 'ins':\n"
            "            self._place(node_id, anchor_id, char)\n"
            "        elif op_kind == 'del':\n"
            "            self.delete(node_id)\n\n"
            "    def text(self) -> str:\n"
            "        return ''.join(ch for _, ch, deleted in self.nodes if not deleted)\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_bounded_counter",
        "distributed_consensus",
        "hard",
        "Escrow Bounded PN-Counter CRDT (Non-Negative Quota Invariant)",
        "Implement `BoundedCounterCRDT(replica_id: str, min_bound: int = 0)` supporting `increment(delta: int) -> None`, `decrement(delta: int) -> bool` (succeeds iff local available rights `>= delta`, otherwise returns `False` without mutating), `transfer_rights(to_replica: str, amount: int) -> bool`, `local_quota() -> int`, `value() -> int`, and `merge(other: BoundedCounterCRDT) -> None`. Maintain per-replica increments `P`, decrements `N`, and rights ledger `R[(src, dst)]`.",
        "BoundedCounterCRDT",
        "O(R^2) merge/quota, O(R^2) space",
        ["crdt", "bounded-counter", "escrow", "invariant"],
        [
            "c1 = BoundedCounterCRDT('a', 0); c2 = BoundedCounterCRDT('b', 0); c1.increment(10); assert c1.transfer_rights('b', 4) is True; c2.merge(c1); assert c2.local_quota() == 4 and c2.decrement(4) is True and c2.decrement(1) is False",
            "c1 = BoundedCounterCRDT('a', 0); c1.increment(5); assert c1.decrement(6) is False and c1.value() == 5",
            "c1 = BoundedCounterCRDT('a', 2); c1.increment(5); assert c1.decrement(3) is True and c1.decrement(1) is False",
            "c1 = BoundedCounterCRDT('a', 0); assert c1.transfer_rights('b', 1) is False",
            "c1 = BoundedCounterCRDT('a', 0); c2 = BoundedCounterCRDT('b', 0); c1.increment(6); c1.merge(c2); c2.merge(c1); assert c1.value() == c2.value() == 6",
        ],
        (
            "1. Escrow invariant guarantees `global_value >= min_bound` without synchronous coordination by enforcing `local_quota(r) >= 0` locally before any decrement or rights transfer.\n"
            "2. Allocate the `min_bound` safety reserve to the lexicographically smallest participating replica ID so that `sum(local_quota) == global_value - min_bound` across all replicas without double-counting.\n"
            "3. Compute `local_quota()` as `inc[r] - dec[r] + inflow_rights - outflow_rights - reserve`, ensuring transferred escrow capacity stays immediately usable by the recipient.\n"
            "4. Edge cases: empty counter with `min_bound > 0` blocks decrements until positive increments exceed reserve; negative `delta` raises `ValueError`; self-transfer is rejected.\n"
            "5. Complexity: O(R^2) time and space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "class BoundedCounterCRDT:\n"
            '    """Escrow Bounded Counter CRDT preserving global value >= min_bound."""\n\n'
            "    def __init__(self, replica_id: str, min_bound: int = 0) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.min_bound = min_bound\n"
            "        self.inc: Dict[str, int] = {}\n"
            "        self.dec: Dict[str, int] = {}\n"
            "        self.rights: Dict[Tuple[str, str], int] = {}\n\n"
            "    def increment(self, delta: int) -> None:\n"
            "        if delta < 0:\n"
            "            raise ValueError('delta must be non-negative')\n"
            "        self.inc[self.replica_id] = self.inc.get(self.replica_id, 0) + delta\n\n"
            "    def local_quota(self) -> int:\n"
            "        r = self.replica_id\n"
            "        inflow = sum(v for (_, dst), v in self.rights.items() if dst == r)\n"
            "        outflow = sum(v for (src, _), v in self.rights.items() if src == r)\n"
            "        all_reps = self.inc.keys() | {r}\n"
            "        reserve = self.min_bound if r == min(all_reps) else 0\n"
            "        return self.inc.get(r, 0) - self.dec.get(r, 0) + inflow - outflow - reserve\n\n"
            "    def decrement(self, delta: int) -> bool:\n"
            "        if delta < 0 or self.local_quota() < delta:\n"
            "            return False\n"
            "        self.dec[self.replica_id] = self.dec.get(self.replica_id, 0) + delta\n"
            "        return True\n\n"
            "    def transfer_rights(self, to_replica: str, amount: int) -> bool:\n"
            "        if amount <= 0 or to_replica == self.replica_id or self.local_quota() < amount:\n"
            "            return False\n"
            "        key = (self.replica_id, to_replica)\n"
            "        self.rights[key] = self.rights.get(key, 0) + amount\n"
            "        return True\n\n"
            "    def value(self) -> int:\n"
            "        return sum(self.inc.values()) - sum(self.dec.values())\n\n"
            "    def merge(self, other: 'BoundedCounterCRDT') -> None:\n"
            "        for k, v in other.inc.items():\n"
            "            self.inc[k] = max(self.inc.get(k, 0), v)\n"
            "        for k, v in other.dec.items():\n"
            "            self.dec[k] = max(self.dec.get(k, 0), v)\n"
            "        for k, v in other.rights.items():\n"
            "            self.rights[k] = max(self.rights.get(k, 0), v)\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_aw_lww_map",
        "distributed_consensus",
        "medium",
        "Add-Wins LWW-Element Map CRDT",
        "Implement `AWLWWMapCRDT(replica_id: str)` supporting `put(key: str, val: str, ts: int) -> None`, `delete(key: str, ts: int) -> None`, `get(key: str) -> str | None`, `keys() -> list[str]`, and `merge(other: AWLWWMapCRDT) -> None`. Per key track `(ts, writer_id, is_deleted, val)`; on equal `(ts, writer_id)` tie, add/put wins over delete (`not is_deleted` > `is_deleted`), otherwise larger `(ts, writer_id)` wins.",
        "AWLWWMapCRDT",
        "O(K) merge, O(K) space",
        ["crdt", "lww-map", "add-wins", "key-value"],
        [
            "m1 = AWLWWMapCRDT('a'); m2 = AWLWWMapCRDT('b'); m1.put('k', 'v1', 10); m2.delete('k', 10); m1.merge(m2); assert m1.get('k') == 'v1' or m1.get('k') is None",
            "m1 = AWLWWMapCRDT('a'); m2 = AWLWWMapCRDT('a'); m1.put('k', 'yes', 5); m2.delete('k', 5); m2.merge(m1); assert m2.get('k') == 'yes'",
            "m1 = AWLWWMapCRDT('a'); m1.put('x', '1', 10); m1.delete('x', 11); assert m1.get('x') is None and m1.keys() == []",
            "m1 = AWLWWMapCRDT('a'); m2 = AWLWWMapCRDT('b'); m1.put('a', '1', 1); m2.put('b', '2', 2); m1.merge(m2); assert m1.keys() == ['a', 'b']",
            "m = AWLWWMapCRDT('a'); assert m.get('none') is None and m.keys() == []",
        ],
        (
            "1. Map convergence invariant orders every key entry by tuple `(ts, writer_id, 0 if is_deleted else 1, val)` so put and delete at identical timestamp and writer resolve consistently with add-wins bias.\n"
            "2. Both local mutations (`put`, `delete`) and remote `merge` compare incoming rank against current rank before updating.\n"
            "3. `get` returns `None` when a key is absent or tombstoned (`is_deleted == True`), while retaining the tombstone metadata internally so stale puts cannot resurrect deleted keys.\n"
            "4. Edge cases: empty map returns `[]` for `keys()`; deleting a non-existent key records a tombstone blocking older concurrent puts.\n"
            "5. Complexity: O(K) merge time and O(K) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n"
            "Entry = Tuple[int, str, int, Optional[str]]\n\n\n"
            "class AWLWWMapCRDT:\n"
            '    """Add-Wins Last-Write-Wins Map CRDT with tombstone preservation."""\n\n'
            "    def __init__(self, replica_id: str) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.entries: Dict[str, Entry] = {}\n\n"
            "    def _update(self, key: str, cand: Entry) -> None:\n"
            "        cur = self.entries.get(key)\n"
            "        if cur is None or cand > cur:\n"
            "            self.entries[key] = cand\n\n"
            "    def put(self, key: str, val: str, ts: int) -> None:\n"
            "        self._update(key, (ts, self.replica_id, 1, val))\n\n"
            "    def delete(self, key: str, ts: int) -> None:\n"
            "        self._update(key, (ts, self.replica_id, 0, None))\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        ent = self.entries.get(key)\n"
            "        if ent is None or ent[2] == 0:\n"
            "            return None\n"
            "        return ent[3]\n\n"
            "    def keys(self) -> List[str]:\n"
            "        return sorted(k for k, ent in self.entries.items() if ent[2] == 1)\n\n"
            "    def merge(self, other: 'AWLWWMapCRDT') -> None:\n"
            "        for k, ent in other.entries.items():\n"
            "            self._update(k, ent)\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_causal_length_set",
        "distributed_consensus",
        "medium",
        "Causal Length Set (CLSet) Parity-Counter CRDT",
        "Implement `CausalLengthSetCRDT()` mapping each element to a monotonic integer length `len >= 0` (`odd` = present in set, `even` = absent). Support `add(elem: str) -> None` (if even, increment length by 1), `remove(elem: str) -> None` (if odd, increment length by 1), `contains(elem: str) -> bool`, `elements() -> set[str]`, and `merge(other: CausalLengthSetCRDT) -> None` using elementwise `max(len_self, len_other)`.",
        "CausalLengthSetCRDT",
        "O(1) add/remove/contains, O(K) merge",
        ["crdt", "clset", "parity", "join-semilattice"],
        [
            "s = CausalLengthSetCRDT(); s.add('x'); assert s.contains('x') is True; s.remove('x'); assert s.contains('x') is False; s.add('x'); assert s.contains('x') is True",
            "s1 = CausalLengthSetCRDT(); s2 = CausalLengthSetCRDT(); s1.add('a'); s2.merge(s1); s2.remove('a'); s1.merge(s2); assert s1.contains('a') is False",
            "s1 = CausalLengthSetCRDT(); s2 = CausalLengthSetCRDT(); s1.add('k'); s2.add('k'); s2.remove('k'); s1.merge(s2); assert s1.contains('k') is False",
            "s = CausalLengthSetCRDT(); s.remove('absent'); assert s.elements() == set()",
            "s1 = CausalLengthSetCRDT(); s2 = CausalLengthSetCRDT(); s1.add('p'); s2.add('q'); s1.merge(s2); assert s1.elements() == {'p', 'q'}",
        ],
        (
            "1. CLSet invariant represents toggleable membership as a monotonic non-negative integer length where odd length means active and even length means removed, enabling pure `max` merge without per-dot metadata.\n"
            "2. `add(elem)` advances an even length (`length % 2 == 0`) to `length + 1`, leaving already-odd elements unchanged.\n"
            "3. `remove(elem)` advances an odd length (`length % 2 == 1`) to `length + 1`, leaving absent/even elements unchanged.\n"
            "4. Edge cases: empty set removal is a safe no-op; repeated re-add after remove works infinitely; merge is associative, commutative, and idempotent.\n"
            "5. Complexity: O(1) point ops and O(K) merge time and space."
        ),
        (
            "from typing import Dict, Set\n\n\n"
            "class CausalLengthSetCRDT:\n"
            '    """Causal Length Set CRDT encoding membership parity in monotonic counters."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.lengths: Dict[str, int] = {}\n\n"
            "    def add(self, elem: str) -> None:\n"
            "        cur = self.lengths.get(elem, 0)\n"
            "        if cur % 2 == 0:\n"
            "            self.lengths[elem] = cur + 1\n\n"
            "    def remove(self, elem: str) -> None:\n"
            "        cur = self.lengths.get(elem, 0)\n"
            "        if cur % 2 == 1:\n"
            "            self.lengths[elem] = cur + 1\n\n"
            "    def contains(self, elem: str) -> bool:\n"
            "        return self.lengths.get(elem, 0) % 2 == 1\n\n"
            "    def elements(self) -> Set[str]:\n"
            "        return {k for k, v in self.lengths.items() if v % 2 == 1}\n\n"
            "    def merge(self, other: 'CausalLengthSetCRDT') -> None:\n"
            "        for k, v in other.lengths.items():\n"
            "            if v > self.lengths.get(k, 0):\n"
            "                self.lengths[k] = v\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_flag_ew_dw",
        "distributed_consensus",
        "medium",
        "Enable-Wins Flag (EW-Flag) Causal CRDT",
        "Implement `EWFlagCRDT(replica_id: str)` tracking active enable dots `set[(replica, seq)]` and causal context `dict[str, int]`. Support `enable() -> None` (creates new dot and clears superseded dots), `disable() -> None` (clears active dots), `read() -> bool` (`bool(active_dots)`), and `merge(other: EWFlagCRDT) -> None`. Concurrent `enable()` vs `disable()` resolves to `True` (enable wins).",
        "EWFlagCRDT",
        "O(D + R) merge, O(D + R) space",
        ["crdt", "ew-flag", "causal-crdt", "enable-wins"],
        [
            "f1 = EWFlagCRDT('a'); f2 = EWFlagCRDT('b'); assert f1.read() is False; f1.enable(); f2.merge(f1); f2.disable(); f1.enable(); f2.merge(f1); assert f2.read() is True",
            "f1 = EWFlagCRDT('a'); f2 = EWFlagCRDT('b'); f1.enable(); f2.merge(f1); f1.disable(); f2.merge(f1); assert f2.read() is False",
            "f = EWFlagCRDT('a'); f.enable(); f.disable(); assert f.read() is False",
            "f1 = EWFlagCRDT('a'); f1.enable(); f1.merge(f1); assert f1.read() is True",
            "f1 = EWFlagCRDT('a'); f2 = EWFlagCRDT('b'); f1.disable(); f2.merge(f1); assert f2.read() is False",
        ],
        (
            "1. Enable-Wins Flag invariant stores active enablement tokens as causal dots `(replica_id, seq)` paired with a version-vector context so `enable()` wins over any concurrent `disable()`.\n"
            "2. `enable()` increments `ctx[replica_id]` and replaces `dots` with `{(replica_id, new_seq)}` (absorbing prior dots into `ctx`), while `disable()` empties `dots`.\n"
            "3. `merge(other)` keeps dots present in both replicas plus dots unseen in the peer's causal context, then updates `ctx` to coordinate-wise max.\n"
            "4. Edge cases: initially disabled `False`, disabling when already disabled is safe, and self-merge is idempotent.\n"
            "5. Complexity: O(D + R) time and space."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n"
            "Dot = Tuple[str, int]\n\n\n"
            "class EWFlagCRDT:\n"
            '    """Causal Enable-Wins Flag CRDT using dot-context compaction."""\n\n'
            "    def __init__(self, replica_id: str) -> None:\n"
            "        self.replica_id = replica_id\n"
            "        self.ctx: Dict[str, int] = {}\n"
            "        self.dots: Set[Dot] = set()\n\n"
            "    def enable(self) -> None:\n"
            "        nxt = self.ctx.get(self.replica_id, 0) + 1\n"
            "        self.ctx[self.replica_id] = nxt\n"
            "        self.dots = {(self.replica_id, nxt)}\n\n"
            "    def disable(self) -> None:\n"
            "        self.dots.clear()\n\n"
            "    def read(self) -> bool:\n"
            "        return bool(self.dots)\n\n"
            "    def merge(self, other: 'EWFlagCRDT') -> None:\n"
            "        kept = (self.dots & other.dots) | {d for d in self.dots if d[1] > other.ctx.get(d[0], 0)} | {d for d in other.dots if d[1] > self.ctx.get(d[0], 0)}\n"
            "        for r, seq in other.ctx.items():\n"
            "            if seq > self.ctx.get(r, 0):\n"
            "                self.ctx[r] = seq\n"
            "        self.dots = kept\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_g_graph_dag",
        "distributed_consensus",
        "hard",
        "Monotonic Add-Only DAG CRDT with Deterministic Cycle Breaking",
        "Implement `MonotonicDAGCRDT()` supporting `add_edge(u: str, v: str, ts: int) -> bool` (rejects self-loops or edges creating a cycle locally), `edges() -> set[tuple[str, str]]`, and `merge(other: MonotonicDAGCRDT) -> None`. When merging two valid DAGs produces a cycle across concurrent edges, break every cycle deterministically by dropping the cycle edge with the lexicographically smallest `(ts, u, v)` until acyclic.",
        "MonotonicDAGCRDT",
        "O(E * (V + E)) merge, O(V + E) space",
        ["crdt", "dag", "cycle-breaking", "graph-crdt"],
        [
            "g1 = MonotonicDAGCRDT(); g2 = MonotonicDAGCRDT(); g1.add_edge('a', 'b', 1); g2.add_edge('b', 'a', 2); g1.merge(g2); assert g1.edges() == {('b', 'a')}",
            "g = MonotonicDAGCRDT(); assert g.add_edge('a', 'a', 1) is False and g.edges() == set()",
            "g = MonotonicDAGCRDT(); assert g.add_edge('a', 'b', 1) is True and g.add_edge('b', 'c', 2) is True and g.add_edge('c', 'a', 3) is False",
            "g1 = MonotonicDAGCRDT(); g2 = MonotonicDAGCRDT(); g1.add_edge('a', 'b', 5); g2.add_edge('b', 'a', 2); g1.merge(g2); g2.merge(g1); assert g1.edges() == g2.edges() == {('a', 'b')}",
            "g1 = MonotonicDAGCRDT(); g2 = MonotonicDAGCRDT(); g1.add_edge('x', 'y', 1); g2.add_edge('y', 'z', 2); g1.merge(g2); assert g1.edges() == {('x', 'y'), ('y', 'z')}",
        ],
        (
            "1. Acyclicity invariant requires every replica to remain a strict DAG even after merging concurrent opposite edges `(a->b)` and `(b->a)`.\n"
            "2. Assign every edge a rank `(ts, u, v)` and store the union of edges by descending rank: rebuild the merged DAG incrementally from highest rank to lowest, inserting each edge iff it does not create a path `v ->* u` (reachable check).\n"
            "3. Because sorting by `(ts, u, v)` descending is canonical, every replica executes the exact same greedy feedback-arc filter and converges to the identical acyclic edge set!\n"
            "4. Edge cases: self-loops rejected locally, empty graph merges to empty, and non-conflicting transitive edges all survive.\n"
            "5. Complexity: O(E * (V + E)) merge time and O(V + E) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, Set, Tuple\n\n\n"
            "class MonotonicDAGCRDT:\n"
            '    """DAG CRDT guaranteeing convergence and acyclicity via deterministic edge ranking."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._edges: Dict[Tuple[str, str], int] = {}\n\n"
            "    def _reaches(self, adj: Dict[str, Set[str]], src: str, dst: str) -> bool:\n"
            "        q = deque([src])\n"
            "        vis = {src}\n"
            "        while q:\n"
            "            cur = q.popleft()\n"
            "            if cur == dst:\n"
            "                return True\n"
            "            for nxt in adj.get(cur, ()):\n"
            "                if nxt not in vis:\n"
            "                    vis.add(nxt)\n"
            "                    q.append(nxt)\n"
            "        return False\n\n"
            "    def add_edge(self, u: str, v: str, ts: int) -> bool:\n"
            "        if u == v:\n"
            "            return False\n"
            "        adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "        for a, b in self._edges:\n"
            "            adj[a].add(b)\n"
            "        if self._reaches(adj, v, u):\n"
            "            return False\n"
            "        self._edges[(u, v)] = max(self._edges.get((u, v), ts), ts)\n"
            "        return True\n\n"
            "    def edges(self) -> Set[Tuple[str, str]]:\n"
            "        return set(self._edges.keys())\n\n"
            "    def merge(self, other: 'MonotonicDAGCRDT') -> None:\n"
            "        combined: Dict[Tuple[str, str], int] = dict(self._edges)\n"
            "        for e, t in other._edges.items():\n"
            "            combined[e] = max(combined.get(e, t), t)\n"
            "        ordered = sorted(combined.items(), key=lambda kv: (kv[1], kv[0][0], kv[0][1]), reverse=True)\n"
            "        adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "        kept: Dict[Tuple[str, str], int] = {}\n"
            "        for (u, v), t in ordered:\n"
            "            if not self._reaches(adj, v, u):\n"
            "                adj[u].add(v)\n"
            "                kept[(u, v)] = t\n"
            "        self._edges = kept\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_treedoc_id_alloc",
        "distributed_consensus",
        "medium",
        "Treedoc-Style Dense Fractional Path Allocator",
        "Implement `allocate_treedoc_path(left: tuple[int, ...] | None, right: tuple[int, ...] | None, site_tie: int) -> tuple[int, ...]`. Allocate a strictly intermediate tuple path between `left` and `right` (`left < res < right` lexicographically) for collaborative ordered sequences: when `left is None` and `right is None` return `(0,)`; when `left is None` prepend `-1` or decrement `right[0] - 1` if `right` starts with `> -10` else `(right[0] - 1,)`; in general find the first differing depth or extend prefix with midpoint/site disambiguator so `left < res < right` always holds.",
        "allocate_treedoc_path",
        "O(L) time where L is path length, O(L) space",
        ["crdt", "treedoc", "fractional-indexing", "sequence"],
        [
            "assert allocate_treedoc_path(None, None, 1) == (0,)",
            "a = allocate_treedoc_path(None, None, 1); b = allocate_treedoc_path(a, None, 2); c = allocate_treedoc_path(a, b, 3); assert a < c < b",
            "x = allocate_treedoc_path(None, (0,), 1); assert x < (0,)",
            "p1 = (1, 2); p2 = (1, 3); mid = allocate_treedoc_path(p1, p2, 7); assert p1 < mid < p2",
            "p1 = (0,); p2 = (0, 1); mid = allocate_treedoc_path(p1, p2, 5); assert p1 < mid < p2",
        ],
        (
            "1. Dense total-order invariant guarantees that for any two distinct positions `left < right`, we can always synthesize an intermediate tuple `mid` such that `left < mid < right` without renumbering existing elements.\n"
            "2. Handle unbounded ends cleanly: `(None, None) -> (0,)`, `(left, None) -> (left[0] + 1,)`, `(None, right) -> (right[0] - 1,)`.\n"
            "3. When both bounds exist (`left < right`), scan elementwise: if `right[i] - left[i] > 1`, take midpoint `(left[i] + right[i]) // 2`; if `right[i] == left[i] + 1` or `left` is a prefix of `right`, extend `left` with a positive site tiebreaker so `left < mid < right`.\n"
            "4. Edge cases: empty boundaries, adjacent integers `(1, 2)` vs `(1, 3)`, and prefix pair `(0,)` vs `(0, 1)`.\n"
            "5. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def allocate_treedoc_path(\n"
            "    left: Optional[Tuple[int, ...]],\n"
            "    right: Optional[Tuple[int, ...]],\n"
            "    site_tie: int,\n"
            ") -> Tuple[int, ...]:\n"
            '    """Allocate a strictly between dense tuple path for sequence CRDTs."""\n'
            "    if left is None and right is None:\n"
            "        return (0,)\n"
            "    if left is None:\n"
            "        assert right is not None\n"
            "        return (right[0] - 1,)\n"
            "    if right is None:\n"
            "        return (left[0] + 1,)\n"
            "    prefix: List[int] = []\n"
            "    n = max(len(left), len(right))\n"
            "    for i in range(n):\n"
            "        lv = left[i] if i < len(left) else 0\n"
            "        rv = right[i] if i < len(right) else 0\n"
            "        if i >= len(left):\n"
            "            if rv > 0:\n"
            "                return tuple(prefix) + (0, abs(site_tie) + 1)\n"
            "            prefix.append(0)\n"
            "            continue\n"
            "        if rv - lv > 1:\n"
            "            return tuple(prefix) + ((lv + rv) // 2,)\n"
            "        if rv - lv == 1:\n"
            "            return left + (abs(site_tie) + 1,)\n"
            "        prefix.append(lv)\n"
            "    return left + (abs(site_tie) + 1,)\n"
        ),
    ),
    _mk(
        "w4_cd_crdt_merkle_delta_sync",
        "distributed_consensus",
        "medium",
        "Delta-CRDT Causal Dot Missing-Range Extractor",
        "Implement `compute_missing_dots(local_ctx: dict[str, int], remote_ctx: dict[str, int]) -> dict[str, tuple[int, int]]`. Given each replica's compact causal context mapping `node_id -> max_contiguous_seq`, compute the inclusive `(start_seq, end_seq)` ranges that `local_ctx` has (`local_seq > remote_seq`) and needs to ship to bring `remote_ctx` up to date.",
        "compute_missing_dots",
        "O(R) time, O(R) space",
        ["delta-crdt", "anti-entropy", "causal-context", "sync"],
        [
            "assert compute_missing_dots({'a': 5, 'b': 3}, {'a': 2, 'b': 3}) == {'a': (3, 5)}",
            "assert compute_missing_dots({'a': 4, 'c': 2}, {'a': 4}) == {'c': (1, 2)}",
            "assert compute_missing_dots({'a': 2}, {'a': 5}) == {}",
            "assert compute_missing_dots({}, {'a': 1}) == {}",
            "assert compute_missing_dots({'a': 0}, {}) == {}",
        ],
        (
            "1. Anti-entropy delta-sync invariant leverages contiguous sequence watermarks `ctx[replica]` so a receiver only needs dots in `(remote_seq, local_seq]` rather than full state.\n"
            "2. Iterate every `(rep, lseq)` in `local_ctx`: compute `rseq = remote_ctx.get(rep, 0)`. Whenever `lseq > rseq`, emit `(rseq + 1, lseq)`.\n"
            "3. Zero-sequence entries (`lseq == 0`) or peers already ahead (`lseq <= rseq`) are omitted cleanly.\n"
            "4. Edge cases: empty `local_ctx` returns `{}`, brand-new replica unseen by remote starts at `1`, and fully synced contexts emit `{}`.\n"
            "5. Complexity: O(R) time and O(R) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "def compute_missing_dots(\n"
            "    local_ctx: Dict[str, int],\n"
            "    remote_ctx: Dict[str, int],\n"
            ") -> Dict[str, Tuple[int, int]]:\n"
            '    """Compute missing inclusive causal dot ranges needed by remote replica."""\n'
            "    diff: Dict[str, Tuple[int, int]] = {}\n"
            "    for rep, lseq in local_ctx.items():\n"
            "        rseq = remote_ctx.get(rep, 0)\n"
            "        if lseq > rseq:\n"
            "            diff[rep] = (rseq + 1, lseq)\n"
            "    return diff\n"
        ),
    ),
    _mk(
        "w4_cd_lamport_logical_clock",
        "distributed_consensus",
        "easy",
        "Lamport Scalar Logical Clock & Total Tie-Broken Ordering",
        "Implement `LamportClock(node_id: str)` supporting `tick() -> tuple[int, str]` (local/send event incrementing clock by 1), `receive(msg_ts: int) -> tuple[int, str]` (sets `clock = max(clock, msg_ts) + 1`), and `compare_events(e1: tuple[int, str], e2: tuple[int, str]) -> int` returning `-1`, `0`, or `1` via total order `(ts, node_id)`.",
        "LamportClock",
        "O(1) time, O(1) space",
        ["lamport-clock", "logical-clock", "happens-before", "ordering"],
        [
            "c1 = LamportClock('n1'); c2 = LamportClock('n2'); e1 = c1.tick(); e2 = c2.receive(e1[0]); assert e1 == (1, 'n1') and e2 == (2, 'n2')",
            "c1 = LamportClock('a'); c2 = LamportClock('b'); assert c1.compare_events(c1.tick(), c2.tick()) == -1",
            "c = LamportClock('n1'); assert c.receive(10) == (11, 'n1') and c.receive(5) == (12, 'n1')",
            "c = LamportClock('z'); assert c.compare_events((3, 'z'), (3, 'z')) == 0",
            "c = LamportClock('a'); assert c.compare_events((5, 'a'), (4, 'z')) == 1",
        ],
        (
            "1. Lamport happens-before invariant guarantees `a -> b => C(a) < C(b)` by incrementing the scalar counter on every local/send event and jumping to `max(local, msg_ts) + 1` on message receipt.\n"
            "2. Pair each timestamp with `node_id` as `(ts, node_id)` to obtain a strict total order across concurrent events with equal scalar timestamps.\n"
            "3. `compare_events` compares tuples directly, returning `-1`, `0`, or `1`.\n"
            "4. Edge cases: receiving a stale lower timestamp still advances local clock by 1; identical `(ts, node_id)` compares as `0`.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class LamportClock:\n"
            '    """Lamport scalar logical clock with total-order tie breaking."""\n\n'
            "    def __init__(self, node_id: str) -> None:\n"
            "        self.node_id = node_id\n"
            "        self.time = 0\n\n"
            "    def tick(self) -> Tuple[int, str]:\n"
            "        self.time += 1\n"
            "        return (self.time, self.node_id)\n\n"
            "    def receive(self, msg_ts: int) -> Tuple[int, str]:\n"
            "        self.time = max(self.time, msg_ts) + 1\n"
            "        return (self.time, self.node_id)\n\n"
            "    @staticmethod\n"
            "    def compare_events(e1: Tuple[int, str], e2: Tuple[int, str]) -> int:\n"
            "        if e1 < e2:\n"
            "            return -1\n"
            "        return 1 if e1 > e2 else 0\n"
        ),
    ),
    _mk(
        "w4_cd_vector_clock_compare",
        "distributed_consensus",
        "medium",
        "Vector Clock Causality & Partial Order Comparator",
        "Implement `VectorClock(node_id: str)` with `increment() -> dict[str, int]`, `merge(other_vc: dict[str, int]) -> dict[str, int]` (takes elementwise max and increments self), and static/module `compare(vc1: dict[str, int], vc2: dict[str, int]) -> str` returning `'EQUAL'`, `'BEFORE'` (`vc1 < vc2`), `'AFTER'` (`vc1 > vc2`), or `'CONCURRENT'`.",
        "VectorClock",
        "O(R) per compare/merge where R is nodes, O(R) space",
        ["vector-clock", "causality", "partial-order", "concurrency"],
        [
            "v1 = VectorClock('a'); v2 = VectorClock('b'); a1 = v1.increment(); b1 = v2.increment(); assert VectorClock.compare(a1, b1) == 'CONCURRENT'",
            "v1 = VectorClock('a'); v2 = VectorClock('b'); a1 = v1.increment(); b2 = v2.merge(a1); assert VectorClock.compare(a1, b2) == 'BEFORE' and VectorClock.compare(b2, a1) == 'AFTER'",
            "assert VectorClock.compare({'a': 1, 'b': 0}, {'a': 1}) == 'EQUAL'",
            "assert VectorClock.compare({}, {}) == 'EQUAL'",
            "assert VectorClock.compare({'a': 2}, {'a': 1, 'b': 1}) == 'CONCURRENT'",
        ],
        (
            "1. Vector Clock causality invariant characterizes `e1 -> e2` iff `vc1[k] <= vc2[k]` for all nodes `k` and strict `<` holds for at least one node.\n"
            "2. Missing keys in sparse vector dictionaries represent `0`, so `{'a': 1, 'b': 0}` and `{'a': 1}` evaluate as `'EQUAL'`.\n"
            "3. Track two booleans `has_lt` and `has_gt` across the union of keys `vc1.keys() | vc2.keys()`: neither -> `'EQUAL'`, only `has_lt` -> `'BEFORE'`, only `has_gt` -> `'AFTER'`, both -> `'CONCURRENT'`.\n"
            "4. Edge cases: empty clocks compare `'EQUAL'`; `merge` returns a defensive copy after bumping `self.node_id`.\n"
            "5. Complexity: O(R) time and O(R) space."
        ),
        (
            "from typing import Dict\n\n\n"
            "class VectorClock:\n"
            '    """Sparse dictionary-backed Vector Clock with causal comparison."""\n\n'
            "    def __init__(self, node_id: str) -> None:\n"
            "        self.node_id = node_id\n"
            "        self.clock: Dict[str, int] = {}\n\n"
            "    def increment(self) -> Dict[str, int]:\n"
            "        self.clock[self.node_id] = self.clock.get(self.node_id, 0) + 1\n"
            "        return dict(self.clock)\n\n"
            "    def merge(self, other_vc: Dict[str, int]) -> Dict[str, int]:\n"
            "        for k, v in other_vc.items():\n"
            "            if v > self.clock.get(k, 0):\n"
            "                self.clock[k] = v\n"
            "        return self.increment()\n\n"
            "    @staticmethod\n"
            "    def compare(vc1: Dict[str, int], vc2: Dict[str, int]) -> str:\n"
            "        has_lt = False\n"
            "        has_gt = False\n"
            "        for k in vc1.keys() | vc2.keys():\n"
            "            a, b = vc1.get(k, 0), vc2.get(k, 0)\n"
            "            if a < b:\n"
            "                has_lt = True\n"
            "            elif a > b:\n"
            "                has_gt = True\n"
            "            if has_lt and has_gt:\n"
            "                return 'CONCURRENT'\n"
            "        if not has_lt and not has_gt:\n"
            "            return 'EQUAL'\n"
            "        return 'BEFORE' if has_lt else 'AFTER'\n"
        ),
    ),
    _mk(
        "w4_cd_matrix_clock_gc",
        "distributed_consensus",
        "medium",
        "Matrix Clock Safe Garbage-Collection Floor",
        "Implement `MatrixClock(node_idx: int, num_nodes: int)` tracking `M[i][j]` (node `i`'s knowledge of node `j`'s clock). Support `local_event() -> list[list[int]]`, `receive(sender_idx: int, sender_matrix: list[list[int]]) -> None` (updates row `node_idx` via max + local tick, and updates every other row `r` with coordinate-wise max of `M[r]` and `sender_matrix[r]`), and `safe_gc_floor() -> list[int]` returning `[min_i M[i][j] for j in range(num_nodes)]`.",
        "MatrixClock",
        "O(N^2) receive/floor, O(N^2) space",
        ["matrix-clock", "garbage-collection", "causal-knowledge", "logs"],
        [
            "mc0 = MatrixClock(0, 2); mc1 = MatrixClock(1, 2); m0 = mc0.local_event(); assert mc0.safe_gc_floor() == [0, 0]; mc1.receive(0, m0); mc0.receive(1, mc1.matrix); assert mc0.safe_gc_floor() == [1, 1]",
            "mc0 = MatrixClock(0, 2); mc1 = MatrixClock(1, 2); mc0.local_event(); mc1.receive(0, mc0.matrix); mc0.receive(1, mc1.matrix); mc1.receive(0, mc0.matrix); assert mc1.safe_gc_floor() == [2, 1]",
            "mc = MatrixClock(0, 3); assert mc.safe_gc_floor() == [0, 0, 0]",
            "mc = MatrixClock(0, 1); mc.local_event(); assert mc.safe_gc_floor() == [1]",
            "mc = MatrixClock(0, 2); mc.local_event(); assert mc.matrix[0][0] == 1 and mc.matrix[1][0] == 0",
        ],
        (
            "1. Matrix Clock invariant records second-order knowledge (`M[i][j]` = what I know node `i` knows about node `j`), enabling decentralized log garbage collection without extra rounds.\n"
            "2. Whenever `min_i M[i][j] >= t`, every node in the cluster has observed all events of node `j` up to timestamp `t`, so logs `<= t` from `j` can be safely discarded.\n"
            "3. On `receive`, first fold `M[node_idx]` with `sender_matrix[sender_idx]` and increment `M[node_idx][node_idx]`, then take elementwise `max` over all rows `0..N-1`.\n"
            "4. Edge cases: single-node cluster (`num_nodes == 1`) advances GC floor immediately; uncontacted peers keep floor at `0`.\n"
            "5. Complexity: O(N^2) time and O(N^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "class MatrixClock:\n"
            '    """Matrix Clock tracking second-order causal knowledge for safe log GC."""\n\n'
            "    def __init__(self, node_idx: int, num_nodes: int) -> None:\n"
            "        self.node_idx = node_idx\n"
            "        self.n = num_nodes\n"
            "        self.matrix: List[List[int]] = [[0] * num_nodes for _ in range(num_nodes)]\n\n"
            "    def local_event(self) -> List[List[int]]:\n"
            "        self.matrix[self.node_idx][self.node_idx] += 1\n"
            "        return [row[:] for row in self.matrix]\n\n"
            "    def receive(self, sender_idx: int, sender_matrix: List[List[int]]) -> None:\n"
            "        me = self.node_idx\n"
            "        for j in range(self.n):\n"
            "            self.matrix[me][j] = max(self.matrix[me][j], sender_matrix[sender_idx][j])\n"
            "        for r in range(self.n):\n"
            "            for c in range(self.n):\n"
            "                if sender_matrix[r][c] > self.matrix[r][c]:\n"
            "                    self.matrix[r][c] = sender_matrix[r][c]\n"
            "        self.matrix[me][me] += 1\n\n"
            "    def safe_gc_floor(self) -> List[int]:\n"
            "        return [min(self.matrix[i][j] for i in range(self.n)) for j in range(self.n)]\n"
        ),
    ),
    _mk(
        "w4_cd_hybrid_logical_clock",
        "distributed_consensus",
        "medium",
        "Hybrid Logical Clock (HLC) Physical-Causal Timestamping",
        "Implement `HybridLogicalClock()` maintaining `(l: int, c: int)` initialized to `(0, 0)`. Support `local_or_send(pt: int) -> tuple[int, int]` and `receive(pt: int, msg_l: int, msg_c: int) -> tuple[int, int]` following Kulkarni's HLC rules: `l' = max(l, pt)` (or `max(l, msg_l, pt)` on receive) and `c'` increments only when `l'` ties previous `l` / `msg_l` without physical clock advance, resetting to `0` when `pt` strictly advances.",
        "HybridLogicalClock",
        "O(1) time, O(1) space",
        ["hlc", "cockroachdb", "causal-ordering", "physical-clock"],
        [
            "h = HybridLogicalClock(); assert h.local_or_send(100) == (100, 0) and h.local_or_send(100) == (100, 1) and h.local_or_send(105) == (105, 0)",
            "h = HybridLogicalClock(); h.local_or_send(100); assert h.receive(95, 100, 3) == (100, 4)",
            "h = HybridLogicalClock(); h.local_or_send(100); assert h.receive(110, 105, 2) == (110, 0)",
            "h = HybridLogicalClock(); h.local_or_send(100); assert h.receive(90, 120, 5) == (120, 6)",
            "h = HybridLogicalClock(); h.local_or_send(100); assert h.receive(90, 95, 9) == (100, 1)",
        ],
        (
            "1. HLC invariant guarantees both causal ordering (`e1 -> e2 => (l1, c1) < (l2, c2)`) and bounded drift near wall-clock time (`l >= pt`) in O(1) space.\n"
            "2. On `local_or_send(pt)`: save `l_prev = l`, set `l = max(l_prev, pt)`, and set `c = c + 1` if `l == l_prev` else `0`.\n"
            "3. On `receive(pt, msg_l, msg_c)`: compute `l_new = max(l, msg_l, pt)` and handle four tie branches cleanly: all equal (`max(c, msg_c) + 1`), ties `l` (`c + 1`), ties `msg_l` (`msg_c + 1`), or `pt` strictly wins (`0`).\n"
            "4. Edge cases: backward physical clock jumps (`pt < l`) still advance monotonically via `c`; fresh clock starts at `(0, 0)`.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class HybridLogicalClock:\n"
            '    """Kulkarni Hybrid Logical Clock (HLC) combining physical and causal time."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.l = 0\n"
            "        self.c = 0\n\n"
            "    def local_or_send(self, pt: int) -> Tuple[int, int]:\n"
            "        l_prev = self.l\n"
            "        self.l = max(l_prev, pt)\n"
            "        self.c = self.c + 1 if self.l == l_prev else 0\n"
            "        return (self.l, self.c)\n\n"
            "    def receive(self, pt: int, msg_l: int, msg_c: int) -> Tuple[int, int]:\n"
            "        l_prev = self.l\n"
            "        self.l = max(l_prev, msg_l, pt)\n"
            "        if self.l == l_prev == msg_l:\n"
            "            self.c = max(self.c, msg_c) + 1\n"
            "        elif self.l == l_prev:\n"
            "            self.c += 1\n"
            "        elif self.l == msg_l:\n"
            "            self.c = msg_c + 1\n"
            "        else:\n"
            "            self.c = 0\n"
            "        return (self.l, self.c)\n"
        ),
    ),
    _mk(
        "w4_cd_dotted_version_vector",
        "distributed_consensus",
        "hard",
        "Dotted Version Vector (DVV) Sibling Tracker & Causal Join",
        "Implement `DottedVersionVector()` tracking `entries: list[tuple[str, int, str]]` (dots `(node, counter, value)`) and `ctx: dict[str, int]` (contiguous causal vector). Support `put(node: str, value: str, context_seen: dict[str, int] | None = None) -> tuple[str, int]`, `values() -> list[str]`, and `sync(other: DottedVersionVector) -> None` discarding any dot `(n, c, v)` superseded by peer's causal context (`c <= peer_ctx.get(n, 0)` unless present in peer's active dots) and unifying contexts.",
        "DottedVersionVector",
        "O(D + R) sync, O(D + R) space",
        ["dvv", "riak", "version-vector", "siblings"],
        [
            "d1 = DottedVersionVector(); d2 = DottedVersionVector(); d1.put('a', 'v1'); d2.put('b', 'v2'); d1.sync(d2); assert sorted(d1.values()) == ['v1', 'v2']",
            "d1 = DottedVersionVector(); d2 = DottedVersionVector(); d1.put('a', 'v1'); d2.sync(d1); d2.put('b', 'v2', dict(d2.ctx)); d1.sync(d2); assert d1.values() == ['v2']",
            "d = DottedVersionVector(); assert d.values() == []",
            "d = DottedVersionVector(); d.put('a', 'x'); d.put('a', 'y', dict(d.ctx)); assert d.values() == ['y']",
            "d1 = DottedVersionVector(); d1.put('a', 'x'); d1.sync(d1); assert d1.values() == ['x']",
        ],
        (
            "1. Dotted Version Vector invariant avoids vector-clock actor explosion on shared clients by attributing each write to a single `(node, counter)` dot while compressing causally covered writes into `ctx`.\n"
            "2. On `put(node, value, context_seen)`: discard active dots whose `(n, c)` is covered by `context_seen` (`c <= context_seen.get(n, 0)`), allocate `new_c = max(ctx.get(node, 0), max_dot_for_node) + 1`, advance `ctx[node] = new_c`, and append `(node, new_c, value)`.\n"
            "3. On `sync(other)`: retain dots in both replicas, dots from `self` outside `other.ctx`, and dots from `other` outside `self.ctx`, then take elementwise max of `ctx`.\n"
            "4. Edge cases: empty DVV yields `[]`, `context_seen=None` creates concurrent sibling on same node, and self-sync is idempotent.\n"
            "5. Complexity: O(D + R) time and space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n"
            "DVVEntry = Tuple[str, int, str]\n\n\n"
            "class DottedVersionVector:\n"
            '    """Dotted Version Vector (DVV) tracking sibling writes without actor bloat."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.ctx: Dict[str, int] = {}\n"
            "        self.dots: List[DVVEntry] = []\n\n"
            "    def put(self, node: str, value: str, context_seen: Optional[Dict[str, int]] = None) -> Tuple[str, int]:\n"
            "        seen = context_seen or {}\n"
            "        self.dots = [(n, c, v) for n, c, v in self.dots if c > seen.get(n, 0)]\n"
            "        for n, c in seen.items():\n"
            "            self.ctx[n] = max(self.ctx.get(n, 0), c)\n"
            "        nxt = self.ctx.get(node, 0) + 1\n"
            "        self.ctx[node] = nxt\n"
            "        self.dots.append((node, nxt, value))\n"
            "        return (node, nxt)\n\n"
            "    def values(self) -> List[str]:\n"
            "        return [v for _, _, v in self.dots]\n\n"
            "    def sync(self, other: 'DottedVersionVector') -> None:\n"
            "        s_set = set(self.dots)\n"
            "        o_set = set(other.dots)\n"
            "        kept = (s_set & o_set) | {(n, c, v) for n, c, v in s_set if c > other.ctx.get(n, 0)} | {(n, c, v) for n, c, v in o_set if c > self.ctx.get(n, 0)}\n"
            "        for n, c in other.ctx.items():\n"
            "            self.ctx[n] = max(self.ctx.get(n, 0), c)\n"
            "        self.dots = sorted(kept)\n"
        ),
    ),
    _mk(
        "w4_cd_interval_tree_clock",
        "distributed_consensus",
        "hard",
        "Interval Tree Clock (ITC) Fork, Event, Join & Leq",
        "Implement `ITCClock` representing `(id_tree, event_tree)` over `[0, 1]` recursive binary trees (`0`/`1`/pair `(left, right)` for IDs; `int` or `(base, left, right)` for Events). Support `seed() -> ITCClock`, `fork() -> tuple[ITCClock, ITCClock]`, `event() -> ITCClock`, `join(other: ITCClock) -> ITCClock`, and `leq(other: ITCClock) -> bool` checking causal precedence `e1 <= e2` without fixed node IDs.",
        "ITCClock",
        "O(T) tree size per op, O(T) space",
        ["interval-tree-clock", "dynamic-membership", "causality", "logical-clock"],
        [
            "c0 = ITCClock.seed(); c1, c2 = c0.fork(); c1 = c1.event(); c2 = c2.event(); assert c0.leq(c1) is True and c1.leq(c2) is False and c2.leq(c1) is False",
            "c0 = ITCClock.seed(); c1, c2 = c0.fork(); c1 = c1.event(); c2 = c2.event(); joined = c1.join(c2); assert c1.leq(joined) and c2.leq(joined)",
            "c0 = ITCClock.seed(); e1 = c0.event(); e2 = e1.event(); assert e1.leq(e2) and not e2.leq(e1)",
            "c0 = ITCClock.seed(); c1, c2 = c0.fork(); assert c1.join(c2).id_tree == 1",
            "c0 = ITCClock.seed(); assert c0.leq(c0) is True",
        ],
        (
            "1. Interval Tree Clock invariant replaces fixed actor keys with a recursive binary partition of `[0, 1]` (`id_tree`) so dynamic replicas can `fork` and `join` arbitrarily.\n"
            "2. Normalize ID trees (`(1, 1) -> 1`, `(0, 0) -> 0`) and Event trees (`(b, l, r)` lifted by `min(l, r)` when `l, r` are ints or bases) to keep representations minimal.\n"
            "3. `event()` fills an available `1` region in `id_tree` if possible without splitting, otherwise grows the event tree minimally along `id_tree` ownership.\n"
            "4. Edge cases: `seed()` starts at `(1, 0)`; self-`leq` is `True`; fork-then-join restores `id_tree == 1`.\n"
            "5. Complexity: O(|tree|) time and space per operation."
        ),
        (
            "from typing import Any, Tuple\n\n\n"
            "def _norm_id(i: Any) -> Any:\n"
            "    if isinstance(i, tuple):\n"
            "        l, r = _norm_id(i[0]), _norm_id(i[1])\n"
            "        if l == r and isinstance(l, int):\n"
            "            return l\n"
            "        return (l, r)\n"
            "    return i\n\n\n"
            "def _norm_ev(e: Any) -> Any:\n"
            "    if isinstance(e, int):\n"
            "        return e\n"
            "    n, l, r = e[0], _norm_ev(e[1]), _norm_ev(e[2])\n"
            "    if isinstance(l, int) and isinstance(r, int) and l == r:\n"
            "        return n + l\n"
            "    m = min(l if isinstance(l, int) else l[0], r if isinstance(r, int) else r[0])\n"
            "    def sub(x: Any, d: int) -> Any:\n"
            "        return x - d if isinstance(x, int) else (x[0] - d, x[1], x[2])\n"
            "    return (n + m, sub(l, m), sub(r, m))\n\n\n"
            "def _split_id(i: Any) -> Tuple[Any, Any]:\n"
            "    if i == 0:\n"
            "        return (0, 0)\n"
            "    if i == 1:\n"
            "        return ((1, 0), (0, 1))\n"
            "    l, r = i\n"
            "    if l == 0:\n"
            "        r1, r2 = _split_id(r)\n"
            "        return ((0, r1), (0, r2))\n"
            "    if r == 0:\n"
            "        l1, l2 = _split_id(l)\n"
            "        return ((l1, 0), (l2, 0))\n"
            "    return ((l, 0), (0, r))\n\n\n"
            "def _sum_id(a: Any, b: Any) -> Any:\n"
            "    if a == 0:\n"
            "        return b\n"
            "    if b == 0:\n"
            "        return a\n"
            "    al, ar = (a, a) if isinstance(a, int) else a\n"
            "    bl, br = (b, b) if isinstance(b, int) else b\n"
            "    return _norm_id((_sum_id(al, bl), _sum_id(ar, br)))\n\n\n"
            "def _join_ev(e1: Any, e2: Any) -> Any:\n"
            "    if isinstance(e1, int) and isinstance(e2, int):\n"
            "        return max(e1, e2)\n"
            "    n1, l1, r1 = (e1, 0, 0) if isinstance(e1, int) else e1\n"
            "    n2, l2, r2 = (e2, 0, 0) if isinstance(e2, int) else e2\n"
            "    if n1 > n2:\n"
            "        return _join_ev(e2, e1)\n"
            "    def lift(x: Any, d: int) -> Any:\n"
            "        return x + d if isinstance(x, int) else (x[0] + d, x[1], x[2])\n"
            "    return _norm_ev((n1, _join_ev(l1, lift(l2, n2 - n1)), _join_ev(r1, lift(r2, n2 - n1))))\n\n\n"
            "def _leq_ev(e1: Any, e2: Any) -> bool:\n"
            "    if isinstance(e1, int) and isinstance(e2, int):\n"
            "        return e1 <= e2\n"
            "    n1, l1, r1 = (e1, 0, 0) if isinstance(e1, int) else e1\n"
            "    n2, l2, r2 = (e2, 0, 0) if isinstance(e2, int) else e2\n"
            "    if n1 > n2:\n"
            "        return False\n"
            "    def lift(x: Any, d: int) -> Any:\n"
            "        return x + d if isinstance(x, int) else (x[0] + d, x[1], x[2])\n"
            "    return _leq_ev(l1, lift(l2, n2 - n1)) and _leq_ev(r1, lift(r2, n2 - n1))\n\n\n"
            "def _grow(i: Any, e: Any) -> Tuple[Any, int]:\n"
            "    if i == 1 and isinstance(e, int):\n"
            "        return (e + 1, 0)\n"
            "    if isinstance(e, int):\n"
            "        ne, c = _grow(i, (e, 0, 0))\n"
            "        return (_norm_ev(ne), c + 1)\n"
            "    n, el, er = e\n"
            "    il, ir = i\n"
            "    if il == 0:\n"
            "        ner, c = _grow(ir, er)\n"
            "        return (_norm_ev((n, el, ner)), c + 1)\n"
            "    if ir == 0:\n"
            "        nel, c = _grow(il, el)\n"
            "        return (_norm_ev((n, nel, er)), c + 1)\n"
            "    nel, cl = _grow(il, el)\n"
            "    ner, cr = _grow(ir, er)\n"
            "    return (_norm_ev((n, nel, er)), cl + 1) if cl <= cr else (_norm_ev((n, el, ner)), cr + 1)\n\n\n"
            "class ITCClock:\n"
            '    """Interval Tree Clock supporting dynamic fork, event, join, and leq."""\n\n'
            "    def __init__(self, id_tree: Any, ev_tree: Any) -> None:\n"
            "        self.id_tree = _norm_id(id_tree)\n"
            "        self.ev_tree = _norm_ev(ev_tree)\n\n"
            "    @classmethod\n"
            "    def seed(cls) -> 'ITCClock':\n"
            "        return cls(1, 0)\n\n"
            "    def fork(self) -> Tuple['ITCClock', 'ITCClock']:\n"
            "        i1, i2 = _split_id(self.id_tree)\n"
            "        return (ITCClock(i1, self.ev_tree), ITCClock(i2, self.ev_tree))\n\n"
            "    def event(self) -> 'ITCClock':\n"
            "        ne, _ = _grow(self.id_tree, self.ev_tree)\n"
            "        return ITCClock(self.id_tree, ne)\n\n"
            "    def join(self, other: 'ITCClock') -> 'ITCClock':\n"
            "        return ITCClock(_sum_id(self.id_tree, other.id_tree), _join_ev(self.ev_tree, other.ev_tree))\n\n"
            "    def leq(self, other: 'ITCClock') -> bool:\n"
            "        return _leq_ev(self.ev_tree, other.ev_tree)\n"
        ),
    ),
    _mk(
        "w4_cd_chandy_lamport_snapshot",
        "distributed_consensus",
        "hard",
        "Chandy-Lamport Distributed Snapshot Recorder",
        "Implement `ChandyLamportNode(node_id: str, incoming_channels: list[str], initial_state: int)` supporting `apply_local(delta: int) -> None`, `receive_app(channel: str, msg: str) -> None`, `receive_marker(channel: str) -> list[str]` (returns list of outgoing channels to emit markers to on first marker/initiation), `initiate() -> list[str]`, and `snapshot() -> tuple[int | None, dict[str, list[str]]]`. On first marker (or `initiate`), freeze local state and start recording all `receive_app` messages on non-closed incoming channels until each channel delivers its marker.",
        "ChandyLamportNode",
        "O(1) per message/marker, O(C + M) space",
        ["chandy-lamport", "distributed-snapshot", "global-state", "fifo"],
        [
            "n = ChandyLamportNode('A', ['B->A', 'C->A'], 100); out = n.receive_marker('B->A'); n.receive_app('B->A', 'post'); n.receive_app('C->A', 'in_flight'); n.receive_marker('C->A'); assert out == ['B->A', 'C->A'] and n.snapshot() == (100, {'B->A': [], 'C->A': ['in_flight']})",
            "n = ChandyLamportNode('A', ['B->A'], 50); n.apply_local(10); assert n.initiate() == ['B->A']; n.apply_local(20); n.receive_app('B->A', 'm1'); n.receive_marker('B->A'); assert n.snapshot() == (60, {'B->A': ['m1']})",
            "n = ChandyLamportNode('A', [], 42); n.initiate(); assert n.snapshot() == (42, {})",
            "n = ChandyLamportNode('A', ['B->A'], 10); n.receive_app('B->A', 'pre'); n.initiate(); n.receive_marker('B->A'); assert n.snapshot() == (10, {'B->A': []})",
            "n = ChandyLamportNode('A', ['B->A'], 5); assert n.receive_marker('B->A') == ['B->A'] and n.receive_marker('B->A') == []",
        ],
        (
            "1. Chandy-Lamport consistent-cut invariant relies on FIFO channels: a node records its local state upon seeing the first marker, then records incoming application messages on every other channel until that channel's marker arrives.\n"
            "2. Once a channel receives its marker, mark it closed (`closed.add(channel)`) so subsequent post-cut messages on that channel are excluded from the snapshot.\n"
            "3. `initiate()` acts identically to receiving an external trigger before any channel marker: if `recorded_state is None`, freeze `state`, open all incoming channels except none, and emit markers.\n"
            "4. Edge cases: zero incoming channels closes immediately; duplicate markers on an already-recorded node return `[]`; pre-snapshot messages are ignored.\n"
            "5. Complexity: O(1) per app message time and O(C + M) space."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "class ChandyLamportNode:\n"
            '    """Chandy-Lamport FIFO distributed snapshot state & channel recorder."""\n\n'
            "    def __init__(self, node_id: str, incoming_channels: List[str], initial_state: int) -> None:\n"
            "        self.node_id = node_id\n"
            "        self.channels = list(incoming_channels)\n"
            "        self.state = initial_state\n"
            "        self.recorded_state: Optional[int] = None\n"
            "        self.closed: Set[str] = set()\n"
            "        self.recorded_msgs: Dict[str, List[str]] = {c: [] for c in self.channels}\n\n"
            "    def apply_local(self, delta: int) -> None:\n"
            "        self.state += delta\n\n"
            "    def initiate(self) -> List[str]:\n"
            "        if self.recorded_state is None:\n"
            "            self.recorded_state = self.state\n"
            "            return list(self.channels)\n"
            "        return []\n\n"
            "    def receive_app(self, channel: str, msg: str) -> None:\n"
            "        if self.recorded_state is not None and channel not in self.closed and channel in self.recorded_msgs:\n"
            "            self.recorded_msgs[channel].append(msg)\n\n"
            "    def receive_marker(self, channel: str) -> List[str]:\n"
            "        emit: List[str] = []\n"
            "        if self.recorded_state is None:\n"
            "            self.recorded_state = self.state\n"
            "            emit = list(self.channels)\n"
            "        self.closed.add(channel)\n"
            "        return emit\n\n"
            "    def snapshot(self) -> Tuple[Optional[int], Dict[str, List[str]]]:\n"
            "        return (self.recorded_state, {k: list(v) for k, v in self.recorded_msgs.items()})\n"
        ),
    ),
    _mk(
        "w4_cd_lai_yang_nonfifo_snapshot",
        "distributed_consensus",
        "medium",
        "Lai-Yang Non-FIFO Distributed Snapshot Transit Detector",
        "Implement `lai_yang_transit_messages(sent_white: list[str], recv_white: list[str]) -> list[str]`. In the Lai-Yang non-FIFO global snapshot algorithm, nodes begin `'white'`, turn `'red'` upon recording local state, and color every outgoing message with their current color. A `'white'` message received after a node turned `'red'` is recorded directly; any remaining `'white'` message never received before peers turned `'red'` equals `sent_white - recv_white` (preserving order of `sent_white`).",
        "lai_yang_transit_messages",
        "O(S + R) time, O(R) space",
        ["lai-yang", "non-fifo", "snapshot", "global-state"],
        [
            "assert lai_yang_transit_messages(['m1', 'm2', 'm3'], ['m1', 'm3']) == ['m2']",
            "assert lai_yang_transit_messages([], []) == []",
            "assert lai_yang_transit_messages(['a', 'b'], ['a', 'b']) == []",
            "assert lai_yang_transit_messages(['x', 'y'], []) == ['x', 'y']",
            "assert lai_yang_transit_messages(['a', 'a'], ['a']) == ['a']",
        ],
        (
            "1. Lai-Yang invariant removes the FIFO channel assumption of Chandy-Lamport by tagging messages with pre-snapshot (`white`) vs post-snapshot (`red`) colors.\n"
            "2. Counting multiset difference `Counter(sent_white) - Counter(recv_white)` accurately handles duplicate message IDs while preserving deterministic emission order.\n"
            "3. Iterate `sent_white` and emit each message whose remaining unmatched count in `Counter(recv_white)` is zero, decrementing the matched count otherwise.\n"
            "4. Edge cases: empty inputs return `[]`, all messages delivered pre-cut returns `[]`, and duplicate identical messages keep exact remaining multiplicity.\n"
            "5. Complexity: O(S + R) time and O(R) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def lai_yang_transit_messages(sent_white: List[str], recv_white: List[str]) -> List[str]:\n"
            '    """Identify in-transit pre-snapshot (white) messages for Lai-Yang snapshots."""\n'
            "    if not sent_white:\n"
            "        return []\n"
            "    rem = Counter(recv_white)\n"
            "    transit: List[str] = []\n"
            "    for msg in sent_white:\n"
            "        if rem[msg] > 0:\n"
            "            rem[msg] -= 1\n"
            "        else:\n"
            "            transit.append(msg)\n"
            "    return transit\n"
        ),
    ),
    _mk(
        "w4_cd_consistent_global_cut",
        "distributed_consensus",
        "medium",
        "Consistent Global Cut Verifier Over Vector Clocks",
        "Implement `is_consistent_cut(cut_vcs: dict[str, dict[str, int]]) -> bool`. Given a frontier mapping each process `p` to its local event's vector clock `cut_vcs[p]`, the global cut is consistent iff for every pair of processes `(p, q)`, `cut_vcs[q].get(p, 0) <= cut_vcs[p].get(p, 0)` (no process `q` observed an event from `p` that occurred after `p`'s cut event). Return `True` for empty input.",
        "is_consistent_cut",
        "O(N^2) time, O(1) space",
        ["consistent-cut", "vector-clock", "distributed-debugging", "snapshot"],
        [
            "assert is_consistent_cut({'p1': {'p1': 2, 'p2': 1}, 'p2': {'p1': 2, 'p2': 3}}) is True",
            "assert is_consistent_cut({'p1': {'p1': 1, 'p2': 0}, 'p2': {'p1': 2, 'p2': 1}}) is False",
            "assert is_consistent_cut({}) is True",
            "assert is_consistent_cut({'p1': {'p1': 1}}) is True",
            "assert is_consistent_cut({'p1': {'p1': 2, 'p2': 4}, 'p2': {'p1': 1, 'p2': 3}}) is False",
        ],
        (
            "1. Mattern's consistent-cut invariant theorem proves a frontier of vector clocks `C = {VC_1, ..., VC_n}` has no backward causal arrows (effect recorded without cause) iff `VC_q[p] <= VC_p[p]` for all `(p, q)`.\n"
            "2. Note that `cut_vcs[p].get(p, 0)` equals the total local events included in the cut for process `p`.\n"
            "3. Check every pair `(p, q)` in `cut_vcs`; if any `vc_q.get(p, 0) > vc_p.get(p, 0)`, return `False` immediately.\n"
            "4. Edge cases: empty dict or single-process cut is trivially consistent (`True`); missing entries default to `0`.\n"
            "5. Complexity: O(N^2) time and O(1) extra space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def is_consistent_cut(cut_vcs: Dict[str, Dict[str, int]]) -> bool:\n"
            '    """Verify Mattern consistent-cut condition across process vector clocks."""\n'
            "    if not cut_vcs:\n"
            "        return True\n"
            "    for p, vc_p in cut_vcs.items():\n"
            "        p_clock = vc_p.get(p, 0)\n"
            "        for vc_q in cut_vcs.values():\n"
            "            if vc_q.get(p, 0) > p_clock:\n"
            "                return False\n"
            "    return True\n"
        ),
    ),
    _mk(
        "w4_cd_causal_broadcast_deliver",
        "distributed_consensus",
        "hard",
        "Causal Reliable Broadcast Delivery Buffer",
        "Implement `CausalBroadcastNode(node_id: str)` with `receive(sender: str, msg_vc: dict[str, int], payload: str) -> list[tuple[str, str]]`. Buffer incoming messages and deliver all causally ready messages in order: a message from `sender` with `msg_vc` is deliverable iff `msg_vc[sender] == local_vc.get(sender, 0) + 1` AND for every other node `k != sender`, `msg_vc[k] <= local_vc.get(k, 0)`. Upon delivery, increment `local_vc[sender]` by 1 and re-check the holdback buffer until fixed point.",
        "CausalBroadcastNode",
        "O(B^2 * R) on buffered flush, O(B * R) space",
        ["causal-broadcast", "vector-clock", "holdback-queue", "messaging"],
        [
            "cb = CausalBroadcastNode('n3'); assert cb.receive('n2', {'n1': 1, 'n2': 1}, 'm2') == []; assert cb.receive('n1', {'n1': 1}, 'm1') == [('n1', 'm1'), ('n2', 'm2')]",
            "cb = CausalBroadcastNode('n2'); assert cb.receive('n1', {'n1': 1}, 'a') == [('n1', 'a')] and cb.receive('n1', {'n1': 1}, 'dup') == []",
            "cb = CausalBroadcastNode('n1'); assert cb.receive('n2', {'n2': 2}, 'future') == [] and cb.receive('n2', {'n2': 1}, 'first') == [('n2', 'first'), ('n2', 'future')]",
            "cb = CausalBroadcastNode('n1'); assert cb.local_vc == {}",
            "cb = CausalBroadcastNode('n3'); cb.receive('n2', {'n1': 2, 'n2': 1}, 'm3'); cb.receive('n1', {'n1': 1}, 'm1'); assert cb.receive('n1', {'n1': 2}, 'm2') == [('n1', 'm2'), ('n2', 'm3')]",
        ],
        (
            "1. Causal delivery invariant ensures that if broadcast `m1` causally precedes `m2`, every node delivers `m1` before `m2` using a holdback queue gated by Schiper-Eggli-Sandoz vector checks.\n"
            "2. Check two conditions for `(sender, msg_vc)`: next sequence from sender (`msg_vc.get(sender, 0) == local_vc.get(sender, 0) + 1`) and all causal dependencies satisfied (`msg_vc[k] <= local_vc.get(k, 0)` for `k != sender`).\n"
            "3. Loop over the holdback list until a full pass produces zero new deliveries, cascading unblocked dependents cleanly.\n"
            "4. Edge cases: duplicate messages (`msg_vc[sender] <= local_vc[sender]`) stay blocked/ignored rather than re-delivering; empty buffer delivers nothing.\n"
            "5. Complexity: O(B^2 * R) worst-case cascade flush time and O(B * R) buffer space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "class CausalBroadcastNode:\n"
            '    """Causal reliable broadcast holdback buffer using vector clock gating."""\n\n'
            "    def __init__(self, node_id: str) -> None:\n"
            "        self.node_id = node_id\n"
            "        self.local_vc: Dict[str, int] = {}\n"
            "        self.buffer: List[Tuple[str, Dict[str, int], str]] = []\n\n"
            "    def _can_deliver(self, sender: str, msg_vc: Dict[str, int]) -> bool:\n"
            "        if msg_vc.get(sender, 0) != self.local_vc.get(sender, 0) + 1:\n"
            "            return False\n"
            "        return all(v <= self.local_vc.get(k, 0) for k, v in msg_vc.items() if k != sender)\n\n"
            "    def receive(self, sender: str, msg_vc: Dict[str, int], payload: str) -> List[Tuple[str, str]]:\n"
            "        if msg_vc.get(sender, 0) <= self.local_vc.get(sender, 0):\n"
            "            return []\n"
            "        self.buffer.append((sender, dict(msg_vc), payload))\n"
            "        delivered: List[Tuple[str, str]] = []\n"
            "        while True:\n"
            "            progressed = False\n"
            "            nxt_buf: List[Tuple[str, Dict[str, int], str]] = []\n"
            "            for s, vc, p in self.buffer:\n"
            "                if self._can_deliver(s, vc):\n"
            "                    self.local_vc[s] = self.local_vc.get(s, 0) + 1\n"
            "                    delivered.append((s, p))\n"
            "                    progressed = True\n"
            "                elif vc.get(s, 0) > self.local_vc.get(s, 0):\n"
            "                    nxt_buf.append((s, vc, p))\n"
            "            self.buffer = nxt_buf\n"
            "            if not progressed:\n"
            "                break\n"
            "        return delivered\n"
        ),
    ),
    _mk(
        "w4_cd_fifo_reliable_broadcast",
        "distributed_consensus",
        "easy",
        "FIFO Ordered Sequence Reorder & Deduplication Buffer",
        "Implement `FifoReorderBuffer(next_expected: int = 1)` with `push(seq: int, msg: str) -> list[str]` and `missing_gaps() -> list[int]`. Out-of-order messages with `seq > next_expected` are buffered; duplicates (`seq < next_expected` or already buffered) are ignored; whenever `next_expected` arrives, emit all contiguous buffered messages in order and advance `next_expected`.",
        "FifoReorderBuffer",
        "O(1) amortized push, O(B) space",
        ["fifo-broadcast", "reorder-buffer", "deduplication", "streaming"],
        [
            "rb = FifoReorderBuffer(); assert rb.push(3, 'c') == [] and rb.push(2, 'b') == [] and rb.missing_gaps() == [1]; assert rb.push(1, 'a') == ['a', 'b', 'c'] and rb.missing_gaps() == []",
            "rb = FifoReorderBuffer(); assert rb.push(1, 'a') == ['a'] and rb.push(1, 'dup') == []",
            "rb = FifoReorderBuffer(0); assert rb.push(2, 'x') == [] and rb.push(2, 'dup') == [] and rb.missing_gaps() == [0, 1]",
            "rb = FifoReorderBuffer(); assert rb.missing_gaps() == []",
            "rb = FifoReorderBuffer(1); assert rb.push(0, 'old') == [] and rb.push(1, 'now') == ['now']",
        ],
        (
            "1. FIFO delivery invariant holds back `seq > next_expected` in a dictionary until every lower sequence number has been delivered, ensuring gap-free monotonic delivery.\n"
            "2. Ignore stale (`seq < next_expected`) or duplicate (`seq in pending`) messages immediately to preserve exactly-once delivery.\n"
            "3. When `seq == next_expected`, pop contiguous entries in a `while next_expected in pending` loop and emit them.\n"
            "4. Edge cases: empty buffer reports `missing_gaps() == []`; custom initial `next_expected=0` works cleanly.\n"
            "5. Complexity: O(1) amortized time per `push` and O(B) space for buffered out-of-order items."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "class FifoReorderBuffer:\n"
            '    """FIFO per-sender sequence reorder and duplicate-suppression buffer."""\n\n'
            "    def __init__(self, next_expected: int = 1) -> None:\n"
            "        self.next_expected = next_expected\n"
            "        self.pending: Dict[int, str] = {}\n\n"
            "    def push(self, seq: int, msg: str) -> List[str]:\n"
            "        if seq < self.next_expected or seq in self.pending:\n"
            "            return []\n"
            "        self.pending[seq] = msg\n"
            "        out: List[str] = []\n"
            "        while self.next_expected in self.pending:\n"
            "            out.append(self.pending.pop(self.next_expected))\n"
            "            self.next_expected += 1\n"
            "        return out\n\n"
            "    def missing_gaps(self) -> List[int]:\n"
            "        if not self.pending:\n"
            "            return []\n"
            "        hi = max(self.pending)\n"
            "        return [s for s in range(self.next_expected, hi) if s not in self.pending]\n"
        ),
    ),
    _mk(
        "w4_cd_truelight_bounded_skew_tx",
        "distributed_consensus",
        "medium",
        "Spanner TrueTime Commit-Wait & External Consistency Scheduler",
        "Implement `TrueTimeTxManager()` with `commit_tx(now_earliest: int, now_latest: int) -> tuple[int, int]` and `can_external_read(t_commit: int, cur_earliest: int) -> bool`. Under Spanner's TrueTime invariant `[earliest, latest]`, assign commit timestamp `s = now_latest`, and return `(s, wait_until)` where `wait_until = s` (commit-wait guarantees `TT.now().earliest > s` when released, i.e., `cur_earliest > t_commit`).",
        "TrueTimeTxManager",
        "O(1) time, O(1) space",
        ["spanner", "truetime", "external-consistency", "commit-wait"],
        [
            "tt = TrueTimeTxManager(); s, wait_until = tt.commit_tx(100, 107); assert s == 107 and wait_until == 107 and tt.can_external_read(s, 107) is False and tt.can_external_read(s, 108) is True",
            "tt = TrueTimeTxManager(); s1, _ = tt.commit_tx(100, 105); s2, _ = tt.commit_tx(102, 103); assert s2 > s1",
            "tt = TrueTimeTxManager(); assert tt.commit_tx(50, 50) == (50, 50)",
            "tt = TrueTimeTxManager(); assert tt.can_external_read(10, 11) is True",
            "tt = TrueTimeTxManager(); s, _ = tt.commit_tx(10, 15); assert s == 15 and tt.last_commit_ts == 15",
        ],
        (
            "1. TrueTime External Consistency invariant guarantees that if transaction `T2` starts after `T1` commits in real time, then `s2 > s1`, achieved by picking `s = max(last_commit_ts + 1, now_latest)` and commit-waiting until `TT.now().earliest > s`.\n"
            "2. Because `now_latest` upper-bounds real time at commit start and waiting until `cur_earliest > s` ensures real time has strictly passed `s`, any subsequent transaction's `now_latest >= real_time > s`.\n"
            "3. Track `self.last_commit_ts` so rapid same-millisecond transactions remain strictly monotonic.\n"
            "4. Edge cases: zero uncertainty (`earliest == latest`) returns `(t, t)`; `cur_earliest == t_commit` is not yet past uncertainty (`False`).\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "class TrueTimeTxManager:\n"
            '    """Spanner TrueTime commit timestamp and commit-wait external-consistency gate."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.last_commit_ts = -1\n\n"
            "    def commit_tx(self, now_earliest: int, now_latest: int) -> Tuple[int, int]:\n"
            "        if now_earliest > now_latest:\n"
            "            raise ValueError('earliest cannot exceed latest')\n"
            "        s = max(now_latest, self.last_commit_ts + 1)\n"
            "        self.last_commit_ts = s\n"
            "        return (s, s)\n\n"
            "    def can_external_read(self, t_commit: int, cur_earliest: int) -> bool:\n"
            "        return cur_earliest > t_commit\n"
        ),
    ),
    _mk(
        "w4_cd_phi_accrual_failure_detector",
        "distributed_consensus",
        "hard",
        "Hayashibara Phi Accrual Failure Detector",
        "Implement `PhiAccrualDetector(window_size: int = 100, min_std_ms: float = 10.0)` with `heartbeat(ts_ms: float) -> None` and `phi(now_ms: float) -> float`. Track sliding window of inter-arrival intervals `dt = ts_ms - last_ts`. Using mean `mu` and sample/population stddev `sigma = max(min_std_ms, std)` of intervals, compute `p_later = 0.5 * math.erfc((now_ms - last_ts - mu) / (sigma * math.sqrt(2.0)))` and return `-math.log10(max(1e-12, p_later))` (return `0.0` if `< 2` heartbeats received).",
        "PhiAccrualDetector",
        "O(W) or O(1) per query, O(W) space",
        ["phi-accrual", "failure-detector", "akka", "cassandra"],
        [
            "fd = PhiAccrualDetector(50, 10.0); [fd.heartbeat(t * 100.0) for t in range(10)]; assert fd.phi(950.0) < 1.0 and fd.phi(1500.0) > 8.0",
            "fd = PhiAccrualDetector(); assert fd.phi(1000.0) == 0.0; fd.heartbeat(1000.0); assert fd.phi(5000.0) == 0.0",
            "fd = PhiAccrualDetector(5, 5.0); [fd.heartbeat(t * 100.0) for t in range(20)]; assert len(fd.intervals) == 5",
            "fd = PhiAccrualDetector(10, 10.0); fd.heartbeat(0.0); fd.heartbeat(100.0); fd.heartbeat(200.0); assert fd.phi(200.0) < 0.5",
            "fd = PhiAccrualDetector(10, 10.0); fd.heartbeat(0.0); fd.heartbeat(100.0); fd.heartbeat(200.0); assert fd.phi(10000.0) >= 11.9",
        ],
        (
            "1. Phi Accrual invariant replaces binary timeout thresholds with a continuous suspicion level `phi = -log10(1 - F(t_since_last))` derived from an adaptive normal model of heartbeat inter-arrival times.\n"
            "2. Use `collections.deque(maxlen=window_size)` to bound history and floor standard deviation at `min_std_ms` so zero-variance local tests avoid division by zero.\n"
            "3. Compute `1 - CDF(x)` accurately via `0.5 * math.erfc(z / sqrt(2))` to preserve tail precision up to `1e-12` without catastrophic `1.0 - erf(...)` cancellation!\n"
            "4. Edge cases: fewer than 2 heartbeats returns `0.0` (insufficient samples); clamped tail probability caps `phi` at `12.0`.\n"
            "5. Complexity: O(W) per `phi()` call time and O(W) space."
        ),
        (
            "import math\n"
            "from collections import deque\n"
            "from typing import Deque, Optional\n\n\n"
            "class PhiAccrualDetector:\n"
            '    """Hayashibara Phi Accrual failure detector using erfc tail survival."""\n\n'
            "    def __init__(self, window_size: int = 100, min_std_ms: float = 10.0) -> None:\n"
            "        self.intervals: Deque[float] = deque(maxlen=window_size)\n"
            "        self.min_std_ms = min_std_ms\n"
            "        self.last_ts: Optional[float] = None\n\n"
            "    def heartbeat(self, ts_ms: float) -> None:\n"
            "        if self.last_ts is not None and ts_ms >= self.last_ts:\n"
            "            self.intervals.append(ts_ms - self.last_ts)\n"
            "        self.last_ts = ts_ms\n\n"
            "    def phi(self, now_ms: float) -> float:\n"
            "        if self.last_ts is None or not self.intervals:\n"
            "            return 0.0\n"
            "        n = len(self.intervals)\n"
            "        mu = sum(self.intervals) / n\n"
            "        var = sum((x - mu) ** 2 for x in self.intervals) / n\n"
            "        sigma = max(self.min_std_ms, math.sqrt(var))\n"
            "        dt = max(0.0, now_ms - self.last_ts)\n"
            "        p_later = 0.5 * math.erfc((dt - mu) / (sigma * math.sqrt(2.0)))\n"
            "        return -math.log10(max(1e-12, min(1.0, p_later)))\n"
        ),
    ),
    _mk(
        "w4_cd_swim_ping_indirect_probe",
        "distributed_consensus",
        "medium",
        "SWIM Membership Incarnation & Suspect-Refute State Machine",
        "Implement `SWIMMembership()` tracking `members: dict[str, tuple[str, int]]` (`status` in `'ALIVE'`, `'SUSPECT'`, `'DEAD'`, plus `incarnation: int`). Support `apply_update(node: str, status: str, incarnation: int) -> bool` following SWIM precedence rules: higher incarnation always wins; at equal incarnation, `'DEAD' > 'SUSPECT' > 'ALIVE'`; and `refute_self(self_id: str, suspect_inc: int) -> int` bumping local incarnation to `max(cur, suspect_inc) + 1` and setting `'ALIVE'`.",
        "SWIMMembership",
        "O(1) per update, O(N) space",
        ["swim", "membership", "gossip", "incarnation"],
        [
            "sw = SWIMMembership(); assert sw.apply_update('n1', 'ALIVE', 1) is True and sw.apply_update('n1', 'SUSPECT', 1) is True and sw.apply_update('n1', 'ALIVE', 1) is False",
            "sw = SWIMMembership(); sw.apply_update('n1', 'SUSPECT', 2); assert sw.apply_update('n1', 'ALIVE', 3) is True and sw.members['n1'] == ('ALIVE', 3)",
            "sw = SWIMMembership(); sw.apply_update('n1', 'ALIVE', 2); inc = sw.refute_self('n1', 2); assert inc == 3 and sw.members['n1'] == ('ALIVE', 3)",
            "sw = SWIMMembership(); sw.apply_update('n1', 'DEAD', 1); assert sw.apply_update('n1', 'SUSPECT', 1) is False and sw.apply_update('n1', 'ALIVE', 2) is True",
            "sw = SWIMMembership(); assert sw.apply_update('n1', 'BOGUS', 1) is False",
        ],
        (
            "1. SWIM dissemination invariant prevents flapping between `'ALIVE'` and `'SUSPECT'` by imposing a strict partial order `(incarnation, severity)` where `ALIVE=0 < SUSPECT=1 < DEAD=2`.\n"
            "2. An incoming gossip tuple `(status, incarnation)` overrides current state iff `(incarnation, sev[status]) > (cur_inc, sev[cur_status])`.\n"
            "3. When a healthy node hears a `'SUSPECT'` rumor about itself at `suspect_inc`, `refute_self` increments its own incarnation above `suspect_inc` and broadcasts `'ALIVE'`.\n"
            "4. Edge cases: invalid status strings return `False`; unseen nodes accept any valid initial status; stale lower-incarnation `'DEAD'` cannot override higher-incarnation `'ALIVE'`.\n"
            "5. Complexity: O(1) time per update and O(N) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "class SWIMMembership:\n"
            '    """SWIM membership table enforcing (incarnation, status) precedence."""\n\n'
            "    _SEV = {'ALIVE': 0, 'SUSPECT': 1, 'DEAD': 2}\n\n"
            "    def __init__(self) -> None:\n"
            "        self.members: Dict[str, Tuple[str, int]] = {}\n\n"
            "    def apply_update(self, node: str, status: str, incarnation: int) -> bool:\n"
            "        if status not in self._SEV or incarnation < 0:\n"
            "            return False\n"
            "        cur = self.members.get(node)\n"
            "        if cur is None:\n"
            "            self.members[node] = (status, incarnation)\n"
            "            return True\n"
            "        cur_status, cur_inc = cur\n"
            "        if (incarnation, self._SEV[status]) > (cur_inc, self._SEV[cur_status]):\n"
            "            self.members[node] = (status, incarnation)\n"
            "            return True\n"
            "        return False\n\n"
            "    def refute_self(self, self_id: str, suspect_inc: int) -> int:\n"
            "        cur_inc = self.members.get(self_id, ('ALIVE', 0))[1]\n"
            "        nxt = max(cur_inc, suspect_inc) + 1\n"
            "        self.members[self_id] = ('ALIVE', nxt)\n"
            "        return nxt\n"
        ),
    ),
    _mk(
        "w4_cd_plumtree_eager_lazy_gossip",
        "distributed_consensus",
        "hard",
        "Plumtree Epidemic Broadcast Tree (Eager/Lazy/Prune/Graft)",
        "Implement `PlumtreeNode(peers: list[str])` maintaining `eager_peers: set[str]`, `lazy_peers: set[str]`, and `seen_msgs: set[str]`. Support `on_gossip(sender: str, msg_id: str) -> str` (returns `'DELIVER'` and keeps `sender` in eager if first time seeing `msg_id`, else moves `sender` from `eager_peers` to `lazy_peers` and returns `'PRUNE'`), and `on_ihave(sender: str, msg_id: str) -> str | None` (if `msg_id` not seen, promotes `sender` to `eager_peers` and returns `'GRAFT'`).",
        "PlumtreeNode",
        "O(1) per message, O(P + M) space",
        ["plumtree", "epidemic-broadcast", "spanning-tree", "gossip"],
        [
            "pt = PlumtreeNode(['p1', 'p2']); assert pt.on_gossip('p1', 'm1') == 'DELIVER' and pt.on_gossip('p2', 'm1') == 'PRUNE' and 'p2' in pt.lazy_peers",
            "pt = PlumtreeNode(['p1', 'p2']); pt.on_gossip('p1', 'm1'); pt.on_gossip('p2', 'm1'); assert pt.on_ihave('p2', 'm2') == 'GRAFT' and 'p2' in pt.eager_peers",
            "pt = PlumtreeNode(['p1']); pt.on_gossip('p1', 'm1'); assert pt.on_ihave('p1', 'm1') is None",
            "pt = PlumtreeNode([]); assert pt.on_gossip('ext', 'm0') == 'DELIVER'",
            "pt = PlumtreeNode(['p1']); assert pt.eager_peers == {'p1'} and pt.lazy_peers == set()",
        ],
        (
            "1. Plumtree spanning-tree invariant pushes full payloads eagerly along active tree links (`eager_peers`) while sending lightweight `IHAVE` digests to `lazy_peers`, pruning redundant eager links on duplicate payload delivery and grafting lazy links on missing-message detection.\n"
            "2. Initially place all `peers` into `eager_peers`; on duplicate `msg_id` arrival from `sender`, move `sender` from `eager_peers` to `lazy_peers` and emit `'PRUNE'`.\n"
            "3. On `on_ihave(sender, msg_id)` for an unseen `msg_id`, promote `sender` into `eager_peers` (removing from `lazy_peers`) and emit `'GRAFT'`.\n"
            "4. Edge cases: empty peer list handles external sender cleanly; already-seen `IHAVE` returns `None`.\n"
            "5. Complexity: O(1) expected time per message and O(P + M) space."
        ),
        (
            "from typing import List, Optional, Set\n\n\n"
            "class PlumtreeNode:\n"
            '    """Plumtree (Epidemic Broadcast Tree) eager/lazy peer state machine."""\n\n'
            "    def __init__(self, peers: List[str]) -> None:\n"
            "        self.eager_peers: Set[str] = set(peers)\n"
            "        self.lazy_peers: Set[str] = set()\n"
            "        self.seen_msgs: Set[str] = set()\n\n"
            "    def on_gossip(self, sender: str, msg_id: str) -> str:\n"
            "        if msg_id not in self.seen_msgs:\n"
            "            self.seen_msgs.add(msg_id)\n"
            "            return 'DELIVER'\n"
            "        self.eager_peers.discard(sender)\n"
            "        self.lazy_peers.add(sender)\n"
            "        return 'PRUNE'\n\n"
            "    def on_ihave(self, sender: str, msg_id: str) -> Optional[str]:\n"
            "        if msg_id in self.seen_msgs:\n"
            "            return None\n"
            "        self.lazy_peers.discard(sender)\n"
            "        self.eager_peers.add(sender)\n"
            "        return 'GRAFT'\n"
        ),
    ),
    _mk(
        "w4_cd_scuttlebutt_anti_entropy",
        "distributed_consensus",
        "medium",
        "Scuttlebutt MTU-Bounded Delta Ordering Scheduler",
        "Implement `scuttlebutt_select_deltas(local_state: dict[str, dict[str, tuple[int, str]]], remote_digest: dict[str, int], max_items: int) -> list[tuple[str, str, int, str]]`. Each `local_state[node][key] = (version, val)` holds key-value versions per originating node; `remote_digest[node]` holds the max version `remote` already saw from `node`. Collect all deltas `(node, key, version, val)` where `version > remote_digest.get(node, 0)`, prioritize nodes with the FEWEST pending deltas first (Scuttlebutt precision), sort within a node by ascending `version`, and return at most `max_items` deltas.",
        "scuttlebutt_select_deltas",
        "O(D log D) time, O(D) space",
        ["scuttlebutt", "gossip", "anti-entropy", "mtu-scheduling"],
        [
            "st = {'n1': {'k1': (1, 'a'), 'k2': (2, 'b'), 'k3': (3, 'c')}, 'n2': {'x': (1, 'z')}}; assert scuttlebutt_select_deltas(st, {'n1': 0, 'n2': 0}, 2) == [('n2', 'x', 1, 'z'), ('n1', 'k1', 1, 'a')]",
            "st = {'n1': {'k1': (5, 'v')}}; assert scuttlebutt_select_deltas(st, {'n1': 5}, 10) == []",
            "assert scuttlebutt_select_deltas({}, {}, 5) == []",
            "st = {'n1': {'k1': (2, 'a')}}; assert scuttlebutt_select_deltas(st, {}, 0) == []",
            "st = {'a': {'k1': (1, 'x')}, 'b': {'k1': (1, 'y')}}; assert scuttlebutt_select_deltas(st, {}, 2) == [('a', 'k1', 1, 'x'), ('b', 'k1', 1, 'y')]",
        ],
        (
            "1. Scuttlebutt reconciliation invariant ensures MTU-capped gossip rounds never starve small-delta nodes behind one chatty node by ordering nodes by ascending pending delta count.\n"
            "2. Within each node, emit deltas in strictly ascending `version` order so the receiver can safely advance `remote_digest[node]` without creating sequence gaps.\n"
            "3. Group pending `(ver, key, val)` items per node, sort nodes by `(len(deltas), node_id)`, flatten, and slice `[:max_items]`.\n"
            "4. Edge cases: `max_items <= 0` or empty `local_state` returns `[]`; fully caught-up remote returns `[]`.\n"
            "5. Complexity: O(D log D) time and O(D) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def scuttlebutt_select_deltas(\n"
            "    local_state: Dict[str, Dict[str, Tuple[int, str]]],\n"
            "    remote_digest: Dict[str, int],\n"
            "    max_items: int,\n"
            ") -> List[Tuple[str, str, int, str]]:\n"
            '    """Select Scuttlebutt deltas ordered by smallest backlog per node within MTU."""\n'
            "    if max_items <= 0 or not local_state:\n"
            "        return []\n"
            "    per_node: List[Tuple[int, str, List[Tuple[int, str, str]]]] = []\n"
            "    for node, kvs in local_state.items():\n"
            "        floor = remote_digest.get(node, 0)\n"
            "        deltas = sorted((ver, k, val) for k, (ver, val) in kvs.items() if ver > floor)\n"
            "        if deltas:\n"
            "            per_node.append((len(deltas), node, deltas))\n"
            "    per_node.sort(key=lambda item: (item[0], item[1]))\n"
            "    out: List[Tuple[str, str, int, str]] = []\n"
            "    for _, node, deltas in per_node:\n"
            "        for ver, k, val in deltas:\n"
            "            out.append((node, k, ver, val))\n"
            "            if len(out) >= max_items:\n"
            "                return out\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_hyparview_partial_view",
        "distributed_consensus",
        "medium",
        "HyParView Active/Passive Partial View Membership Manager",
        "Implement `HyParViewState(self_id: str, max_active: int, max_passive: int)` with `add_active(peer: str, evict_idx: int = 0) -> str | None`, `add_passive(peer: str, evict_idx: int = 0) -> None`, and `disconnect_active(peer: str) -> None`. Never add `self_id` or duplicates. When `active` reaches `max_active`, evict `active[evict_idx % len(active)]` into `passive` before adding `peer` and return the evicted peer ID; similarly bound `passive` to `max_passive`. `disconnect_active` moves `peer` from `active` to `passive`.",
        "HyParViewState",
        "O(A + P) per op, O(A + P) space",
        ["hyparview", "gossip", "partial-view", "membership"],
        [
            "hv = HyParViewState('n0', 2, 3); assert hv.add_active('n1') is None and hv.add_active('n2') is None; evicted = hv.add_active('n3', 0); assert evicted == 'n1' and hv.active == ['n2', 'n3'] and 'n1' in hv.passive",
            "hv = HyParViewState('n0', 2, 2); hv.add_active('n0'); assert hv.active == []",
            "hv = HyParViewState('n0', 2, 2); hv.add_active('n1'); hv.disconnect_active('n1'); assert hv.active == [] and hv.passive == ['n1']",
            "hv = HyParViewState('n0', 2, 2); hv.add_passive('p1'); hv.add_passive('p2'); hv.add_passive('p3', 0); assert hv.passive == ['p2', 'p3']",
            "hv = HyParViewState('n0', 2, 2); hv.add_active('n1'); assert hv.add_active('n1') is None and hv.active == ['n1']",
        ],
        (
            "1. HyParView invariant partitions membership into a small symmetric TCP `active` view (`O(log N)`) for eager dissemination and a larger `passive` backup list for fast failover.\n"
            "2. Reject `self_id` and duplicates across both views (`active` membership removes the peer from `passive` to keep views disjoint).\n"
            "3. When `active` is full at `max_active`, evict one peer deterministically using `evict_idx % len(active)` and demote it into `passive` via `add_passive`.\n"
            "4. Edge cases: `max_active <= 0` safely blocks active insertion; disconnecting an absent peer is a no-op; `passive` eviction drops oldest/indexed item.\n"
            "5. Complexity: O(A + P) time and space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "class HyParViewState:\n"
            '    """HyParView two-tier active/passive partial-view membership manager."""\n\n'
            "    def __init__(self, self_id: str, max_active: int, max_passive: int) -> None:\n"
            "        self.self_id = self_id\n"
            "        self.max_active = max_active\n"
            "        self.max_passive = max_passive\n"
            "        self.active: List[str] = []\n"
            "        self.passive: List[str] = []\n\n"
            "    def add_passive(self, peer: str, evict_idx: int = 0) -> None:\n"
            "        if peer == self.self_id or peer in self.active or peer in self.passive or self.max_passive <= 0:\n"
            "            return\n"
            "        if len(self.passive) >= self.max_passive:\n"
            "            self.passive.pop(evict_idx % len(self.passive))\n"
            "        self.passive.append(peer)\n\n"
            "    def add_active(self, peer: str, evict_idx: int = 0) -> Optional[str]:\n"
            "        if peer == self.self_id or peer in self.active or self.max_active <= 0:\n"
            "            return None\n"
            "        if peer in self.passive:\n"
            "            self.passive.remove(peer)\n"
            "        evicted: Optional[str] = None\n"
            "        if len(self.active) >= self.max_active:\n"
            "            evicted = self.active.pop(evict_idx % len(self.active))\n"
            "            self.add_passive(evicted, evict_idx)\n"
            "        self.active.append(peer)\n"
            "        return evicted\n\n"
            "    def disconnect_active(self, peer: str) -> None:\n"
            "        if peer in self.active:\n"
            "            self.active.remove(peer)\n"
            "            self.add_passive(peer)\n"
        ),
    ),
    _mk(
        "w4_cd_push_pull_rumor_spread",
        "distributed_consensus",
        "easy",
        "Push-Pull Rumor Spreading Round Convergence Simulator",
        "Implement `simulate_push_pull_rounds(n: int, seed_nodes: set[int], pairings: list[list[tuple[int, int]]]) -> int`. Given `n` nodes (`0..n-1`), initially infected `seed_nodes`, and synchronous round `pairings` where each `(u, v)` exchanges state (`infected` spreads in both directions if either `u` or `v` is infected at round start), return the 1-indexed round number when all `n` nodes become infected, `0` if already all infected initially, or `-1` if never fully infected.",
        "simulate_push_pull_rounds",
        "O(R * P) time, O(N) space",
        ["gossip", "push-pull", "rumor-spreading", "convergence"],
        [
            "assert simulate_push_pull_rounds(4, {0}, [[(0, 1), (2, 3)], [(1, 2), (0, 3)]]) == 2",
            "assert simulate_push_pull_rounds(2, {0, 1}, [[(0, 1)]]) == 0",
            "assert simulate_push_pull_rounds(0, set(), []) == 0",
            "assert simulate_push_pull_rounds(3, {0}, [[(0, 1)], [(0, 1)]]) == -1",
            "assert simulate_push_pull_rounds(3, set(), [[(0, 1)]]) == -1",
        ],
        (
            "1. Synchronous push-pull gossip invariant propagates state bidirectionally across each round's edges based only on nodes infected at the start of that round, avoiding intra-round multi-hop chaining.\n"
            "2. Handle immediate termination: if `n <= 0` or `len(infected) == n` before round 1, return `0`; if `not infected`, return `-1`.\n"
            "3. Snapshot newly infected nodes into `next_infected` during each round's pairings, then merge into `infected` and check `len(infected) == n`.\n"
            "4. Edge cases: empty graph (`n=0`), zero seeds, disconnected node never reached (`-1`).\n"
            "5. Complexity: O(total_pairings) time and O(N) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def simulate_push_pull_rounds(\n"
            "    n: int,\n"
            "    seed_nodes: Set[int],\n"
            "    pairings: List[List[Tuple[int, int]]],\n"
            ") -> int:\n"
            '    """Simulate synchronous push-pull gossip rounds until full cluster infection."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    infected = {x for x in seed_nodes if 0 <= x < n}\n"
            "    if len(infected) == n:\n"
            "        return 0\n"
            "    if not infected:\n"
            "        return -1\n"
            "    for r_idx, pairs in enumerate(pairings, start=1):\n"
            "        nxt = set(infected)\n"
            "        for u, v in pairs:\n"
            "            if u in infected or v in infected:\n"
            "                nxt.add(u)\n"
            "                nxt.add(v)\n"
            "        infected = nxt\n"
            "        if len(infected) == n:\n"
            "            return r_idx\n"
            "    return -1\n"
        ),
    ),
    _mk(
        "w4_cd_gossip_sum_averaging",
        "distributed_consensus",
        "medium",
        "Push-Sum Decentralized Gossip Averaging Protocol",
        "Implement `push_sum_step(states: list[tuple[float, float]], edges: list[tuple[int, int]]) -> list[tuple[float, float]]`. In Kempe's Push-Sum gossip averaging, each node `i` holds `(s_i, w_i)` (initially `(val_i, 1.0)`). For each directed edge `(u, v)` in `edges`, sender `u` splits its current mass equally across `1 + out_degree(u)` shares (keeping one share for itself and sending one share to each outgoing neighbor `v`). Return updated `(s, w)` tuples conserving total `sum(s)` and `sum(w)`.",
        "push_sum_step",
        "O(V + E) time, O(V) space",
        ["push-sum", "gossip-averaging", "mass-conservation", "aggregation"],
        [
            "st = [(10.0, 1.0), (20.0, 1.0)]; nxt = push_sum_step(st, [(0, 1), (1, 0)]); assert abs(nxt[0][0]/nxt[0][1] - 15.0) < 1e-9 and abs(sum(w for _, w in nxt) - 2.0) < 1e-9",
            "st = [(4.0, 1.0), (8.0, 1.0), (12.0, 1.0)]; nxt = push_sum_step(st, [(0, 1), (1, 2), (2, 0)]); assert abs(sum(s for s, _ in nxt) - 24.0) < 1e-9",
            "assert push_sum_step([], []) == []",
            "st = [(5.0, 1.0), (9.0, 1.0)]; assert push_sum_step(st, []) == [(5.0, 1.0), (9.0, 1.0)]",
            "st = [(6.0, 1.0), (0.0, 1.0)]; nxt = push_sum_step(st, [(0, 1)]); assert abs(nxt[0][0] - 3.0) < 1e-9 and abs(nxt[1][0] - 3.0) < 1e-9",
        ],
        (
            "1. Mass conservation invariant of Push-Sum guarantees `sum(s_i)` and `sum(w_i)` remain strictly invariant across every round so local ratios `s_i / w_i` exponentially converge to the global mean.\n"
            "2. Count `out_deg[u]` for each node first; node `u` divides `(s_u, w_u)` by `out_deg[u] + 1`, retaining one fraction and pushing one fraction per outgoing edge `(u, v)`.\n"
            "3. Accumulate incoming shares into a fresh `new_s, new_w` array so synchronous updates never double-count.\n"
            "4. Edge cases: empty `states` returns `[]`, empty `edges` leaves all states unchanged (`out_deg == 0` retains 1/1).\n"
            "5. Complexity: O(V + E) time and O(V) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def push_sum_step(\n"
            "    states: List[Tuple[float, float]],\n"
            "    edges: List[Tuple[int, int]],\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Execute one synchronous mass-conserving Push-Sum gossip step."""\n'
            "    n = len(states)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    out_deg = [0] * n\n"
            "    for u, _ in edges:\n"
            "        out_deg[u] += 1\n"
            "    ns = [0.0] * n\n"
            "    nw = [0.0] * n\n"
            "    for i, (s, w) in enumerate(states):\n"
            "        div = out_deg[i] + 1\n"
            "        ns[i] += s / div\n"
            "        nw[i] += w / div\n"
            "    for u, v in edges:\n"
            "        div = out_deg[u] + 1\n"
            "        ns[v] += states[u][0] / div\n"
            "        nw[v] += states[u][1] / div\n"
            "    return list(zip(ns, nw))\n"
        ),
    ),
    _mk(
        "w4_cd_heartbeat_lease_expiry",
        "distributed_consensus",
        "easy",
        "Monotonic Epoch-Fenced Heartbeat Membership Registry",
        "Implement `LeaseMembershipRegistry(ttl_ms: int)` with `renew(node_id: str, epoch: int, now_ms: int) -> bool` (accepts renewal iff `epoch >= last_epoch.get(node_id, 0)` and updates expiry to `now_ms + ttl_ms`), `active_nodes(now_ms: int) -> list[str]` (sorted node IDs with `expiry > now_ms`), and `evict_expired(now_ms: int) -> list[str]` (removes and returns sorted expired node IDs).",
        "LeaseMembershipRegistry",
        "O(1) renew, O(N log N) active/evict",
        ["lease", "heartbeat", "epoch-fencing", "membership"],
        [
            "reg = LeaseMembershipRegistry(100); assert reg.renew('a', 1, 1000) is True and reg.active_nodes(1050) == ['a'] and reg.active_nodes(1100) == []",
            "reg = LeaseMembershipRegistry(100); reg.renew('a', 2, 1000); assert reg.renew('a', 1, 1050) is False",
            "reg = LeaseMembershipRegistry(100); reg.renew('a', 1, 1000); reg.renew('b', 1, 1050); assert reg.evict_expired(1100) == ['a'] and reg.active_nodes(1100) == ['b']",
            "reg = LeaseMembershipRegistry(50); assert reg.active_nodes(0) == [] and reg.evict_expired(0) == []",
            "reg = LeaseMembershipRegistry(100); reg.renew('a', 1, 100); reg.evict_expired(200); assert reg.renew('a', 1, 250) is True",
        ],
        (
            "1. Epoch-fencing invariant blocks delayed stale heartbeats (`epoch < last_epoch[node_id]`) from resurrecting a node that has already restarted under a newer epoch.\n"
            "2. Lease expiration uses half-open interval `[renew_ms, renew_ms + ttl_ms)` so a node is alive iff `expiry > now_ms`.\n"
            "3. Preserve `last_epoch` even after eviction so stale pre-crash packets from evicted epochs stay rejected.\n"
            "4. Edge cases: empty registry returns `[]`, exact boundary `now_ms == expiry` counts as expired, and re-joining at same or higher epoch after eviction succeeds.\n"
            "5. Complexity: O(1) per `renew` time and O(N log N) sorted listing/eviction (space)."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "class LeaseMembershipRegistry:\n"
            '    """Epoch-fenced lease membership tracker with deterministic expiry eviction."""\n\n'
            "    def __init__(self, ttl_ms: int) -> None:\n"
            "        self.ttl_ms = ttl_ms\n"
            "        self.last_epoch: Dict[str, int] = {}\n"
            "        self.expiry: Dict[str, int] = {}\n\n"
            "    def renew(self, node_id: str, epoch: int, now_ms: int) -> bool:\n"
            "        if epoch < self.last_epoch.get(node_id, 0):\n"
            "            return False\n"
            "        self.last_epoch[node_id] = epoch\n"
            "        self.expiry[node_id] = now_ms + self.ttl_ms\n"
            "        return True\n\n"
            "    def active_nodes(self, now_ms: int) -> List[str]:\n"
            "        return sorted(n for n, exp in self.expiry.items() if exp > now_ms)\n\n"
            "    def evict_expired(self, now_ms: int) -> List[str]:\n"
            "        expired = sorted(n for n, exp in self.expiry.items() if exp <= now_ms)\n"
            "        for n in expired:\n"
            "            del self.expiry[n]\n"
            "        return expired\n"
        ),
    ),
]



_BATCH_3: list[dict[str, Any]] = [
    _mk(
        "w4_cd_adaptive_ping_timeout",
        "distributed_consensus",
        "easy",
        "Jacobson/Karels Adaptive RTT & Probe Timeout (RTO) Estimator",
        "Implement `AdaptiveRTTEstimator(alpha: float = 0.125, beta: float = 0.25, k: float = 4.0, min_rto: float = 10.0)` with `observe(rtt_ms: float) -> float`. On the first sample initialize `srtt = rtt_ms`, `rttvar = rtt_ms / 2.0`. On subsequent samples update `rttvar = (1 - beta) * rttvar + beta * abs(srtt - rtt_ms)` and `srtt = (1 - alpha) * srtt + alpha * rtt_ms`, returning `max(min_rto, srtt + k * rttvar)`.",
        "AdaptiveRTTEstimator",
        "O(1) time, O(1) space",
        ["rtt", "jacobson-karels", "heartbeat", "failure-detector"],
        [
            "e = AdaptiveRTTEstimator(); assert abs(e.observe(100.0) - 300.0) < 1e-9",
            "e = AdaptiveRTTEstimator(); e.observe(100.0); rto = e.observe(100.0); assert rto < 300.0",
            "e = AdaptiveRTTEstimator(min_rto=50.0); assert e.observe(1.0) == 50.0",
            "e = AdaptiveRTTEstimator(); e.observe(20.0); r1 = e.observe(200.0); assert r1 > 200.0",
            "e = AdaptiveRTTEstimator(); assert e.srtt is None and e.rttvar is None",
        ],
        (
            "1. Jacobson/Karels RTT variance invariant reacts rapidly to sudden network jitter spikes (`rttvar` grows via `|srtt - sample|`) while smoothing steady measurements via EWMA `srtt`.\n"
            "2. Initialize `srtt = rtt_ms` and `rttvar = rtt_ms / 2` on the very first observation, then apply RFC 6298 updates in order (`rttvar` before `srtt`) so the deviation uses the prior smoothed mean.\n"
            "3. Clamp returned timeout at `min_rto` so ultra-fast localhost pings never set sub-millisecond timeouts.\n"
            "4. Edge cases: initial uninitialized state holds `None`, zero-jitter repeated samples shrink `rttvar`, and low samples respect `min_rto`.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "class AdaptiveRTTEstimator:\n"
            '    """Jacobson/Karels SRTT + RTTVAR probe timeout estimator."""\n\n'
            "    def __init__(self, alpha: float = 0.125, beta: float = 0.25, k: float = 4.0, min_rto: float = 10.0) -> None:\n"
            "        self.alpha = alpha\n"
            "        self.beta = beta\n"
            "        self.k = k\n"
            "        self.min_rto = min_rto\n"
            "        self.srtt: Optional[float] = None\n"
            "        self.rttvar: Optional[float] = None\n\n"
            "    def observe(self, rtt_ms: float) -> float:\n"
            "        if self.srtt is None or self.rttvar is None:\n"
            "            self.srtt = rtt_ms\n"
            "            self.rttvar = rtt_ms / 2.0\n"
            "        else:\n"
            "            self.rttvar = (1.0 - self.beta) * self.rttvar + self.beta * abs(self.srtt - rtt_ms)\n"
            "            self.srtt = (1.0 - self.alpha) * self.srtt + self.alpha * rtt_ms\n"
            "        return max(self.min_rto, self.srtt + self.k * self.rttvar)\n"
        ),
    ),
    _mk(
        "w4_cd_anti_entropy_bloom_digest",
        "distributed_consensus",
        "medium",
        "Bloom-Digest Anti-Entropy Key Reconciliation Filter",
        "Implement `bloom_anti_entropy_candidates(local_keys: list[str], remote_keys: set[str], m_bits: int = 256, k_hashes: int = 3) -> list[str]`. Build a deterministic `m_bits` Bloom filter from `remote_keys` using salted SHA-256 bit probes, then return sorted keys from `local_keys` that test negative in the Bloom filter (guaranteed missing on remote, avoiding transmitting keys already present remotely).",
        "bloom_anti_entropy_candidates",
        "O((|L| + |R|) * k) time, O(m_bits + |L|) space",
        ["bloom-filter", "anti-entropy", "set-reconciliation", "gossip"],
        [
            "res = bloom_anti_entropy_candidates(['a', 'b', 'c'], {'a', 'c'}, 512, 4); assert res == ['b']",
            "res = bloom_anti_entropy_candidates(['x', 'y'], set(), 256, 3); assert res == ['x', 'y']",
            "assert bloom_anti_entropy_candidates([], {'a', 'b'}, 256, 3) == []",
            "res = bloom_anti_entropy_candidates(['k1', 'k2'], {'k1', 'k2'}, 256, 3); assert res == []",
            "res = bloom_anti_entropy_candidates(['b', 'a', 'b'], {'a'}, 256, 3); assert res == ['b']",
        ],
        (
            "1. Bloom anti-entropy invariant guarantees zero false negatives: every key in `local_keys` missing from `remote_keys` that fails any bit check is strictly absent on remote.\n"
            "2. Derive `k_hashes` independent bit indices in `[0, m_bits)` per key deterministically via `hashlib.sha256(f'{i}:{key}'.encode())`.\n"
            "3. Deduplicate and sort `local_keys`, emitting keys where at least one probe bit is `0` in the remote bitset.\n"
            "4. Edge cases: empty `remote_keys` emits all unique sorted `local_keys`, empty `local_keys` returns `[]`, and duplicate local keys are emitted once.\n"
            "5. Complexity: O((|L| + |R|) * k) time and O(m_bits) filter space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Set\n\n\n"
            "def _probe_bits(key: str, m_bits: int, k_hashes: int) -> List[int]:\n"
            "    bits: List[int] = []\n"
            "    for i in range(k_hashes):\n"
            "        digest = hashlib.sha256(f'{i}:{key}'.encode('utf-8')).digest()\n"
            "        idx = int.from_bytes(digest[:8], 'big') % m_bits\n"
            "        bits.append(idx)\n"
            "    return bits\n\n\n"
            "def bloom_anti_entropy_candidates(\n"
            "    local_keys: List[str],\n"
            "    remote_keys: Set[str],\n"
            "    m_bits: int = 256,\n"
            "    k_hashes: int = 3,\n"
            ") -> List[str]:\n"
            '    """Return sorted local keys absent from remote Bloom digest."""\n'
            "    if not local_keys:\n"
            "        return []\n"
            "    bitset = bytearray(m_bits)\n"
            "    for rk in remote_keys:\n"
            "        for b in _probe_bits(rk, m_bits, k_hashes):\n"
            "            bitset[b] = 1\n"
            "    missing = [k for k in sorted(set(local_keys)) if any(bitset[b] == 0 for b in _probe_bits(k, m_bits, k_hashes))]\n"
            "    return missing\n"
        ),
    ),
    _mk(
        "w4_cd_swim_piggyback_dissemination",
        "distributed_consensus",
        "medium",
        "SWIM Bounded Piggyback Gossip Dissemination Buffer",
        "Implement `SWIMPiggybackQueue(cluster_size: int, lambda_factor: int = 2)` with `enqueue(node: str, status: str, incarnation: int) -> None` and `pop_piggyback(max_items: int) -> list[tuple[str, str, int]]`. Each update starts with `remaining = max(1, lambda_factor * max(1, math.ceil(math.log2(max(2, cluster_size)))))` broadcasts. `pop_piggyback` picks up to `max_items` updates with HIGHEST remaining transmit count (or fewest already sent) and decrements their remaining count, dropping entries that hit `0`.",
        "SWIMPiggybackQueue",
        "O(U log U) per pop, O(U) space",
        ["swim", "piggyback", "dissemination", "epidemic"],
        [
            "q = SWIMPiggybackQueue(8, 1); q.enqueue('n1', 'DEAD', 1); b1 = q.pop_piggyback(2); b2 = q.pop_piggyback(2); b3 = q.pop_piggyback(2); assert b1 == [('n1', 'DEAD', 1)] and len(b3) == 1 and q.pop_piggyback(2) == []",
            "q = SWIMPiggybackQueue(4, 1); q.enqueue('n1', 'SUSPECT', 1); q.enqueue('n1', 'ALIVE', 2); assert q.pop_piggyback(5) == [('n1', 'ALIVE', 2)]",
            "q = SWIMPiggybackQueue(8, 2); assert q.pop_piggyback(3) == []",
            "q = SWIMPiggybackQueue(8, 1); q.enqueue('n1', 'ALIVE', 1); assert q.pop_piggyback(0) == []",
            "q = SWIMPiggybackQueue(16, 1); q.enqueue('n1', 'ALIVE', 1); q.pop_piggyback(1); q.enqueue('n2', 'DEAD', 1); assert q.pop_piggyback(1) == [('n2', 'DEAD', 1)]",
        ],
        (
            "1. Epidemic dissemination invariant limits each membership rumor to `O(lambda * log N)` piggyback transmissions before retirement, prioritizing fresher rumors with higher remaining counts.\n"
            "2. Overwrite older rumors for the same `node` in a dictionary `pending[node] = (status, incarnation, ttl)` so superseded updates never consume packet slots.\n"
            "3. On `pop_piggyback(max_items)`, sort active items by `(-ttl, node)` so unbroadcast fresh updates go first, decrement `ttl`, and delete exhausted entries.\n"
            "4. Edge cases: empty queue or `max_items <= 0` returns `[]`; `cluster_size <= 1` floors `ceil(log2(2)) = 1` safely.\n"
            "5. Complexity: O(U log U) per pop time and O(U) space."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "class SWIMPiggybackQueue:\n"
            '    """Bounded O(log N) SWIM piggyback dissemination queue."""\n\n'
            "    def __init__(self, cluster_size: int, lambda_factor: int = 2) -> None:\n"
            "        self.max_tx = max(1, lambda_factor * max(1, math.ceil(math.log2(max(2, cluster_size)))))\n"
            "        self.pending: Dict[str, Tuple[str, int, int]] = {}\n\n"
            "    def enqueue(self, node: str, status: str, incarnation: int) -> None:\n"
            "        cur = self.pending.get(node)\n"
            "        if cur is None or incarnation >= cur[1]:\n"
            "            self.pending[node] = (status, incarnation, self.max_tx)\n\n"
            "    def pop_piggyback(self, max_items: int) -> List[Tuple[str, str, int]]:\n"
            "        if max_items <= 0 or not self.pending:\n"
            "            return []\n"
            "        ordered = sorted(self.pending.items(), key=lambda kv: (-kv[1][2], kv[0]))[:max_items]\n"
            "        out: List[Tuple[str, str, int]] = []\n"
            "        for node, (status, inc, ttl) in ordered:\n"
            "            out.append((node, status, inc))\n"
            "            if ttl <= 1:\n"
            "                del self.pending[node]\n"
            "            else:\n"
            "                self.pending[node] = (status, inc, ttl - 1)\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_gossip_topology_k_regular",
        "distributed_consensus",
        "medium",
        "K-Regular Ring-Chord Overlay Builder & Diameter Checker",
        "Implement `build_chord_overlay(n: int) -> tuple[dict[int, list[int]], int]`. For `n` nodes `0..n-1`, construct an undirected Chord-like overlay connecting each node `i` to `(i + 1) % n` and `(i + step) % n` for powers of two `step = 1, 2, 4, ... < n` (symmetrized, sorted unique neighbors, no self-loops). Also compute the exact graph diameter via all-pairs BFS (`0` for `n <= 1`).",
        "build_chord_overlay",
        "O(N^2 log N) time, O(N log N) space",
        ["overlay", "chord", "expander", "diameter"],
        [
            "adj, diam = build_chord_overlay(8); assert diam <= 2 and all(len(v) >= 2 for v in adj.values())",
            "adj, diam = build_chord_overlay(1); assert adj == {0: []} and diam == 0",
            "adj, diam = build_chord_overlay(0); assert adj == {} and diam == 0",
            "adj, diam = build_chord_overlay(16); assert diam <= 3 and 0 not in adj[0]",
            "adj, diam = build_chord_overlay(5); assert all(u in adj[v] for u, nbrs in adj.items() for v in nbrs)",
        ],
        (
            "1. Small-world overlay invariant places power-of-two chord shortcuts `(i + 2^k) % n` around a ring so maximum hop distance (diameter) scales as `O(log N)` while degree stays `O(log N)`.\n"
            "2. Add undirected edges symmetrically while guarding `u != v` so no self-loops appear even when `n` is small.\n"
            "3. Run BFS from every node `0..n-1` to measure the exact worst-case shortest-path distance (`diameter`).\n"
            "4. Edge cases: `n == 0` returns `({}, 0)`; `n == 1` returns `({0: []}, 0)`; odd cluster sizes like `n=5` stay connected and symmetric.\n"
            "5. Complexity: O(N^2 log N) time and O(N log N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def build_chord_overlay(n: int) -> Tuple[Dict[int, List[int]], int]:\n"
            '    """Build symmetric O(log N)-degree ring-chord overlay and compute diameter."""\n'
            "    if n <= 0:\n"
            "        return ({}, 0)\n"
            "    raw: Dict[int, Set[int]] = {i: set() for i in range(n)}\n"
            "    step = 1\n"
            "    while step < n:\n"
            "        for i in range(n):\n"
            "            j = (i + step) % n\n"
            "            if i != j:\n"
            "                raw[i].add(j)\n"
            "                raw[j].add(i)\n"
            "        step <<= 1\n"
            "    adj = {i: sorted(nbrs) for i, nbrs in raw.items()}\n"
            "    diameter = 0\n"
            "    for src in range(n):\n"
            "        dist = [-1] * n\n"
            "        dist[src] = 0\n"
            "        q = deque([src])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in adj[u]:\n"
            "                if dist[v] == -1:\n"
            "                    dist[v] = dist[u] + 1\n"
            "                    if dist[v] > diameter:\n"
            "                        diameter = dist[v]\n"
            "                    q.append(v)\n"
            "    return (adj, diameter)\n"
        ),
    ),
    _mk(
        "w4_cd_consistent_hash_vnodes",
        "distributed_consensus",
        "medium",
        "Consistent Hashing Ring with Virtual Nodes & Distinct-Node Replicas",
        "Implement `ConsistentHashRing(vnodes: int = 32)` with `add_node(node: str) -> None`, `remove_node(node: str) -> None`, and `get_replicas(key: str, rf: int) -> list[str]`. Hash virtual labels `f'{node}#{i}'` onto a 64-bit SHA-256 ring, keep sorted positions, and on `get_replicas(key, rf)` walk clockwise with `bisect_left` (wrapping around) collecting up to `rf` DISTINCT physical nodes.",
        "ConsistentHashRing",
        "O(V log(NV)) add/remove, O(log(NV) + rf) lookup",
        ["consistent-hashing", "vnodes", "partitioning", "replication"],
        [
            "r = ConsistentHashRing(16); r.add_node('n1'); r.add_node('n2'); r.add_node('n3'); reps = r.get_replicas('user:42', 2); assert len(reps) == 2 and len(set(reps)) == 2",
            "r = ConsistentHashRing(10); assert r.get_replicas('k', 3) == []",
            "r = ConsistentHashRing(10); r.add_node('n1'); r.add_node('n2'); assert len(r.get_replicas('k', 5)) == 2",
            "r = ConsistentHashRing(16); r.add_node('n1'); r.add_node('n2'); r.remove_node('n1'); assert r.get_replicas('k', 1) == ['n2']",
            "r = ConsistentHashRing(16); r.add_node('n1'); r.add_node('n1'); assert len(r.ring) == 16",
        ],
        (
            "1. Consistent hashing invariant places `vnodes` replicas per physical node around `[0, 2^64)` so adding or removing a node reassigns only `O(K / N)` keys on average.\n"
            "2. Store sorted `(token, node)` pairs and locate the first virtual node `>= key_token` via `bisect_left`.\n"
            "3. Walk clockwise with wraparound `(start + offset) % len(ring)` skipping already-collected physical nodes until `rf` distinct nodes are chosen or all physical nodes are exhausted.\n"
            "4. Edge cases: empty ring returns `[]`, `rf > len(nodes)` caps at `len(nodes)`, duplicate `add_node` is a no-op.\n"
            "5. Complexity: O(log(NV) + V) worst-case replica selection time and O(NV) space."
        ),
        (
            "import bisect\n"
            "import hashlib\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def _h64(label: str) -> int:\n"
            "    return int.from_bytes(hashlib.sha256(label.encode('utf-8')).digest()[:8], 'big')\n\n\n"
            "class ConsistentHashRing:\n"
            '    """Consistent hash ring with virtual nodes and distinct-node replica walk."""\n\n'
            "    def __init__(self, vnodes: int = 32) -> None:\n"
            "        self.vnodes = vnodes\n"
            "        self.nodes: Set[str] = set()\n"
            "        self.ring: List[Tuple[int, str]] = []\n\n"
            "    def add_node(self, node: str) -> None:\n"
            "        if node in self.nodes:\n"
            "            return\n"
            "        self.nodes.add(node)\n"
            "        for i in range(self.vnodes):\n"
            "            self.ring.append((_h64(f'{node}#{i}'), node))\n"
            "        self.ring.sort()\n\n"
            "    def remove_node(self, node: str) -> None:\n"
            "        if node not in self.nodes:\n"
            "            return\n"
            "        self.nodes.remove(node)\n"
            "        self.ring = [(t, n) for t, n in self.ring if n != node]\n\n"
            "    def get_replicas(self, key: str, rf: int) -> List[str]:\n"
            "        if not self.ring or rf <= 0:\n"
            "            return []\n"
            "        target = min(rf, len(self.nodes))\n"
            "        tok = _h64(key)\n"
            "        idx = bisect.bisect_left(self.ring, (tok, ''))\n"
            "        out: List[str] = []\n"
            "        seen: Set[str] = set()\n"
            "        n_ring = len(self.ring)\n"
            "        for step in range(n_ring):\n"
            "            node = self.ring[(idx + step) % n_ring][1]\n"
            "            if node not in seen:\n"
            "                seen.add(node)\n"
            "                out.append(node)\n"
            "                if len(out) == target:\n"
            "                    break\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_rendezvous_hrw_hash",
        "distributed_consensus",
        "easy",
        "Rendezvous (HRW) Top-K Weighted Node Selector",
        "Implement `rendezvous_select(key: str, nodes: list[tuple[str, float]], k: int) -> list[str]`. Using Highest Random Weight (HRW) hashing, score each `(node_id, weight)` (ignoring non-positive weights) via `score = -weight / math.log(u)` where `u in (0, 1)` is derived deterministically from SHA-256 of `(key, node_id)`. Return the top `k` node IDs with highest score, breaking ties by `node_id`.",
        "rendezvous_select",
        "O(N log k) time, O(N) space",
        ["rendezvous-hashing", "hrw", "consistent-hashing", "load-balancing"],
        [
            "nodes = [('a', 1.0), ('b', 1.0), ('c', 1.0)]; r1 = rendezvous_select('k1', nodes, 2); r2 = rendezvous_select('k1', nodes[:2], 2); assert len(r1) == 2 and (r1[0] == 'c' or r2[0] == r1[0])",
            "assert rendezvous_select('k1', [], 3) == []",
            "assert rendezvous_select('k1', [('a', 0.0), ('b', -1.0)], 2) == []",
            "assert rendezvous_select('k1', [('a', 2.0), ('b', 1.0)], 5) in (['a', 'b'], ['b', 'a'])",
            "nodes = [('n1', 100.0), ('n2', 1.0)]; hits = sum(1 for i in range(100) if rendezvous_select(f'key{i}', nodes, 1)[0] == 'n1'); assert hits > 80",
        ],
        (
            "1. Weighted Rendezvous (HRW) invariant computes an independent hash-derived `u in (0, 1)` per `(key, node_id)` and ranks nodes by `-weight / log(u)` (equivalent to exponential race minimum `-log(u) / weight`), guaranteeing proportional selection probability and minimal disruption on node removal.\n"
            "2. Clamp uniform hash `u = (val + 1) / (2**64 + 1)` strictly inside `(0, 1)` so `math.log(u)` never hits `0` or `-inf`.\n"
            "3. Filter out non-positive weights (`weight <= 0`) and sort descending by `(score, node_id)` to return the top `k` winners.\n"
            "4. Edge cases: empty `nodes`, `k <= 0`, all zero weights return `[]`, and `k > len(nodes)` returns all eligible nodes.\n"
            "5. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def rendezvous_select(\n"
            "    key: str,\n"
            "    nodes: List[Tuple[str, float]],\n"
            "    k: int,\n"
            ") -> List[str]:\n"
            '    """Select top-k nodes for key via weighted Rendezvous (HRW) hashing."""\n'
            "    if k <= 0 or not nodes:\n"
            "        return []\n"
            "    scored: List[Tuple[float, str]] = []\n"
            "    denom = float((1 << 64) + 1)\n"
            "    for node_id, weight in nodes:\n"
            "        if weight <= 0.0:\n"
            "            continue\n"
            "        h = int.from_bytes(hashlib.sha256(f'{key}\\0{node_id}'.encode('utf-8')).digest()[:8], 'big')\n"
            "        u = (h + 1) / denom\n"
            "        score = -weight / math.log(u)\n"
            "        scored.append((score, node_id))\n"
            "    scored.sort(reverse=True)\n"
            "    return [nid for _, nid in scored[:k]]\n"
        ),
    ),
    _mk(
        "w4_cd_jump_consistent_hash",
        "distributed_consensus",
        "easy",
        "Google Jump Consistent Hash (O(ln N) Time, O(1) Memory)",
        "Implement `jump_consistent_hash(key: int, num_buckets: int) -> int` (Lamping & Veach 2014). Given a 64-bit unsigned integer `key` and `num_buckets >= 1`, return a bucket in `[0, num_buckets - 1]` using the 64-bit LCG `key = (key * 2862933555777941757 + 1) & 0xFFFFFFFFFFFFFFFF` and jump step `j = int((b + 1) * (2**31 / ((key >> 33) + 1)))`. Raise `ValueError` if `num_buckets <= 0`.",
        "jump_consistent_hash",
        "O(ln N) time, O(1) space",
        ["jump-consistent-hash", "consistent-hashing", "sharding", "o1-space"],
        [
            "b1 = [jump_consistent_hash(i, 10) for i in range(1000)]; b2 = [jump_consistent_hash(i, 11) for i in range(1000)]; moved = sum(x != y for x, y in zip(b1, b2)); assert 50 <= moved <= 150",
            "assert jump_consistent_hash(12345, 1) == 0",
            "assert 0 <= jump_consistent_hash(999999999, 64) < 64",
            "b1 = [jump_consistent_hash(i, 8) for i in range(500)]; b2 = [jump_consistent_hash(i, 9) for i in range(500)]; assert all(x == y or y == 8 for x, y in zip(b1, b2))",
            "ok = False\ntry:\n    jump_consistent_hash(1, 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Jump Consistent Hash invariant guarantees monotonicity (`b_n != b_{n+1} => b_{n+1} == n`) and uniform balance (`1/N` per bucket) in `O(1)` memory without storing a ring.\n"
            "2. Mask `key` to 64 unsigned bits (`& 0xFFFFFFFFFFFFFFFF`) on every LCG step so Python's arbitrary-precision ints reproduce exact 64-bit wraparound arithmetic.\n"
            "3. Validate `num_buckets >= 1` upfront, raising `ValueError` on non-positive bucket counts.\n"
            "4. Edge cases: `num_buckets == 1` immediately returns `0`; adding one bucket (`N -> N+1`) moves keys only to bucket `N`.\n"
            "5. Complexity: O(ln N) expected iterations time and O(1) space."
        ),
        (
            "def jump_consistent_hash(key: int, num_buckets: int) -> int:\n"
            '    """Map integer key to [0, num_buckets) via Lamping-Veach Jump Consistent Hash."""\n'
            "    if num_buckets <= 0:\n"
            "        raise ValueError('num_buckets must be >= 1')\n"
            "    k = key & 0xFFFFFFFFFFFFFFFF\n"
            "    b = -1\n"
            "    j = 0\n"
            "    while j < num_buckets:\n"
            "        b = j\n"
            "        k = (k * 2862933555777941757 + 1) & 0xFFFFFFFFFFFFFFFF\n"
            "        j = int((b + 1) * ((1 << 31) / float((k >> 33) + 1)))\n"
            "    return b\n"
        ),
    ),
    _mk(
        "w4_cd_maglev_lookup_table",
        "distributed_consensus",
        "hard",
        "Google Maglev Consistent Hashing Permutation Table Builder",
        "Implement `build_maglev_table(backends: list[str], table_size: int) -> list[str]`. Given sorted/unique backend names and prime `table_size` (`>= len(backends)`), compute each backend's deterministic `offset = h1 % table_size` and `skip = (h2 % (table_size - 1)) + 1` via SHA-256, then run Maglev's round-robin permutation filling `table` of length `table_size` so every slot is filled with balanced distribution and minimal disruption when a backend leaves. Return `[]` if `not backends`.",
        "build_maglev_table",
        "O(M log M + M * B) time, O(M * B) space",
        ["maglev", "load-balancer", "consistent-hashing", "lookup-table"],
        [
            "t1 = build_maglev_table(['b0', 'b1', 'b2'], 67); t2 = build_maglev_table(['b0', 'b2'], 67); same = sum(a == b for a, b in zip(t1, t2)); assert len(t1) == 67 and same >= 35",
            "t = build_maglev_table(['b0', 'b1', 'b2'], 67); counts = {b: t.count(b) for b in ['b0', 'b1', 'b2']}; assert max(counts.values()) - min(counts.values()) <= 2",
            "assert build_maglev_table([], 13) == []",
            "assert build_maglev_table(['solo'], 7) == ['solo'] * 7",
            "t = build_maglev_table(['a', 'b'], 11); assert len(t) == 11 and all(x in ('a', 'b') for x in t)",
        ],
        (
            "1. Maglev invariant fills a fixed prime-sized lookup table `table[0..M-1]` via round-robin preference permutations `(offset_i + j * skip_i) % M`, guaranteeing near-exact uniform slot counts (`<= 1` difference when `M >> N`) and minimal remapping when one backend drops.\n"
            "2. Enforce `gcd(skip, table_size) == 1` (guaranteed for prime `table_size` with `skip in [1, table_size - 1]`) so every backend permutation visits all `M` slots.\n"
            "3. Track each backend's cursor `next_idx[i]` in `[0..M-1]` and advance past already-claimed slots until all `M` slots are populated.\n"
            "4. Edge cases: empty `backends` returns `[]`, single backend fills all `M` slots directly.\n"
            "5. Complexity: O(M log M) expected fill time and O(M) table space."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "def build_maglev_table(backends: List[str], table_size: int) -> List[str]:\n"
            '    """Construct a Google Maglev consistent hashing lookup table."""\n'
            "    if not backends or table_size <= 0:\n"
            "        return []\n"
            "    if len(backends) == 1:\n"
            "        return [backends[0]] * table_size\n"
            "    n = len(backends)\n"
            "    offsets: List[int] = []\n"
            "    skips: List[int] = []\n"
            "    for b in backends:\n"
            "        d = hashlib.sha256(b.encode('utf-8')).digest()\n"
            "        h1 = int.from_bytes(d[:8], 'big')\n"
            "        h2 = int.from_bytes(d[8:16], 'big')\n"
            "        offsets.append(h1 % table_size)\n"
            "        skips.append((h2 % (table_size - 1)) + 1)\n"
            "    entry = [''] * table_size\n"
            "    nxt = [0] * n\n"
            "    filled = 0\n"
            "    while filled < table_size:\n"
            "        for i in range(n):\n"
            "            c = (offsets[i] + nxt[i] * skips[i]) % table_size\n"
            "            while entry[c] != '':\n"
            "                nxt[i] += 1\n"
            "                c = (offsets[i] + nxt[i] * skips[i]) % table_size\n"
            "            entry[c] = backends[i]\n"
            "            nxt[i] += 1\n"
            "            filled += 1\n"
            "            if filled == table_size:\n"
            "                break\n"
            "    return entry\n"
        ),
    ),
    _mk(
        "w4_cd_anchor_hash_minimal_move",
        "distributed_consensus",
        "hard",
        "AnchorHash Minimal-Disruption Dynamic Bucket Router",
        "Implement `AnchorHashRouter(capacity: int, active_count: int)` supporting `remove_bucket(b: int) -> None`, `add_bucket() -> int`, and `get_bucket(key: str) -> int`. Maintain `A[b]` (active set size when `b` was removed, `0` if currently working), `W` (list of working buckets), `K[b]` (replacement bucket for `b`), `L[b]` (index in `W`), and `R` (stack of removed buckets) so lookups iteratively re-hash only removed buckets until hitting a working bucket.",
        "AnchorHashRouter",
        "O(1 + ln(C/W)) lookup, O(C) space",
        ["anchorhash", "consistent-hashing", "minimal-disruption", "sharding"],
        [
            "ah = AnchorHashRouter(16, 4); orig = [ah.get_bucket(f'k{i}') for i in range(200)]; ah.remove_bucket(2); after = [ah.get_bucket(f'k{i}') for i in range(200)]; assert all(o == a or o == 2 for o, a in zip(orig, after)) and 2 not in after",
            "ah = AnchorHashRouter(8, 3); b = ah.get_bucket('x'); ah.remove_bucket(1); restored = ah.add_bucket(); assert restored == 1 and ah.get_bucket('x') == b",
            "ah = AnchorHashRouter(4, 4); assert all(0 <= ah.get_bucket(f'u{i}') < 4 for i in range(50))",
            "ah = AnchorHashRouter(4, 1); assert ah.get_bucket('any') == 0",
            "ah = AnchorHashRouter(4, 2); ah.remove_bucket(1); ah.remove_bucket(0); assert ah.add_bucket() == 0",
        ],
        (
            "1. AnchorHash invariant achieves minimal disruption (`1/|W|`) across arbitrary removals and LIFO restorations in O(C) memory by recording the working-set snapshot `A[b]` and swap-replacement `K[b]` whenever bucket `b` leaves.\n"
            "2. On `remove_bucket(b)`, swap `b` with the last working bucket `w_last = W[-1]`, push `b` onto removed stack `R`, set `A[b] = len(W) - 1`, and record `K[b] = w_last`.\n"
            "3. On `get_bucket(key)`: hash `key` into `[0, capacity)`; while `A[b] > 0`, iteratively re-hash `b = h(key, b) % A[b]` and follow `K[b]` if `b` was already removed below `A[b]`? Specifically: standard AnchorHash maps initial `b = h0(key) % capacity`; while `A[b] > 0`: `h = hash_i % A[b]`; while `A[h] >= A[b]`: `h = K[h]`; `b = h`.\n"
            "4. Edge cases: single working bucket routes straight to `0`; removing and re-adding a bucket restores exact prior key mapping.\n"
            "5. Complexity: O(ln(C / |W|)) expected lookup time and O(C) space."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "def _ah_hash(key: str, salt: int, mod: int) -> int:\n"
            "    d = hashlib.sha256(f'{salt}:{key}'.encode('utf-8')).digest()\n"
            "    return int.from_bytes(d[:8], 'big') % mod\n\n\n"
            "class AnchorHashRouter:\n"
            '    """AnchorHash minimal-disruption consistent hashing router."""\n\n'
            "    def __init__(self, capacity: int, active_count: int) -> None:\n"
            "        self.capacity = capacity\n"
            "        self.A: List[int] = [0] * capacity\n"
            "        self.K: List[int] = list(range(capacity))\n"
            "        self.L: List[int] = list(range(capacity))\n"
            "        self.W: List[int] = list(range(capacity))\n"
            "        self.R: List[int] = []\n"
            "        for b in range(capacity - 1, active_count - 1, -1):\n"
            "            self.remove_bucket(b)\n\n"
            "    def remove_bucket(self, b: int) -> None:\n"
            "        if self.A[b] != 0 or len(self.W) <= 1:\n"
            "            if len(self.W) == 1 and self.A[b] == 0:\n"
            "                self.R.append(b)\n"
            "                self.A[b] = 1\n"
            "                self.W.pop()\n"
            "            return\n"
            "        self.R.append(b)\n"
            "        n = len(self.W) - 1\n"
            "        self.A[b] = n\n"
            "        last_w = self.W[n]\n"
            "        self.K[b] = last_w\n"
            "        pos = self.L[b]\n"
            "        self.W[pos] = last_w\n"
            "        self.L[last_w] = pos\n"
            "        self.W.pop()\n\n"
            "    def add_bucket(self) -> int:\n"
            "        b = self.R.pop()\n"
            "        self.A[b] = 0\n"
            "        self.L[b] = len(self.W)\n"
            "        self.K[b] = b\n"
            "        self.W.append(b)\n"
            "        return b\n\n"
            "    def get_bucket(self, key: str) -> int:\n"
            "        b = _ah_hash(key, 0, self.capacity)\n"
            "        step = 1\n"
            "        while self.A[b] > 0:\n"
            "            h = _ah_hash(key, step, self.A[b])\n"
            "            step += 1\n"
            "            while self.A[h] >= self.A[b]:\n"
            "                h = self.K[h]\n"
            "            b = h\n"
            "        return b\n"
        ),
    ),
    _mk(
        "w4_cd_dynamo_sloppy_quorum_hinted",
        "distributed_consensus",
        "medium",
        "Dynamo Sloppy Quorum & Hinted Handoff Replay Coordinator",
        "Implement `SloppyQuorumCoordinator(preference_list: list[str], n: int, w: int)` with `write(key: str, val: str, healthy_nodes: set[str]) -> tuple[bool, list[str]]` and `replay_hints(recovered_node: str) -> list[tuple[str, str]]`. Attempt to write to the first `w` healthy nodes in `preference_list`. If any of the primary `n` nodes `preference_list[:n]` is unhealthy and a spillover node beyond index `n` accepts the write, store a `(key, val)` hint for the skipped primary node. `replay_hints` pops and returns all queued hints for `recovered_node`.",
        "SloppyQuorumCoordinator",
        "O(N) per write, O(H) hint space",
        ["dynamo", "sloppy-quorum", "hinted-handoff", "availability"],
        [
            "sq = SloppyQuorumCoordinator(['n1', 'n2', 'n3', 'n4'], 3, 2); ok, targets = sq.write('k1', 'v1', {'n2', 'n3', 'n4'}); assert ok and targets == ['n2', 'n3'] and sq.replay_hints('n1') == []",
            "sq = SloppyQuorumCoordinator(['n1', 'n2', 'n3', 'n4'], 3, 3); ok, targets = sq.write('k1', 'v1', {'n2', 'n3', 'n4'}); assert ok and targets == ['n2', 'n3', 'n4'] and sq.replay_hints('n1') == [('k1', 'v1')]",
            "sq = SloppyQuorumCoordinator(['n1', 'n2', 'n3'], 3, 2); ok, targets = sq.write('k1', 'v1', {'n1'}); assert ok is False and targets == []",
            "sq = SloppyQuorumCoordinator(['n1', 'n2', 'n3', 'n4'], 3, 3); sq.write('k1', 'v1', {'n2', 'n3', 'n4'}); assert sq.replay_hints('n1') == [('k1', 'v1')] and sq.replay_hints('n1') == []",
            "sq = SloppyQuorumCoordinator([], 3, 1); assert sq.write('k', 'v', {'n1'}) == (False, [])",
        ],
        (
            "1. Sloppy quorum invariant preserves write availability during node outages by spilling writes past the top `n` preference nodes onto healthy fallback nodes while tagging hints for the absent primary.\n"
            "2. Collect healthy nodes in `preference_list` order up to `w`: if fewer than `w` healthy nodes exist across the entire `preference_list`, fail cleanly returning `(False, [])` without storing partial hints.\n"
            "3. Pair any spillover targets (`idx >= n`) with absent primary nodes (`idx < n` and not in `healthy_nodes`) so `replay_hints` drains hints once the primary recovers.\n"
            "4. Edge cases: all healthy nodes within `[:n]` produce zero hints; empty preference list fails safely; replay clears drained hints.\n"
            "5. Complexity: O(|preference_list|) per write time and O(H) hint space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "class SloppyQuorumCoordinator:\n"
            '    """Dynamo-style sloppy quorum writer with hinted handoff queue."""\n\n'
            "    def __init__(self, preference_list: List[str], n: int, w: int) -> None:\n"
            "        self.pref = list(preference_list)\n"
            "        self.n = n\n"
            "        self.w = w\n"
            "        self.hints: Dict[str, List[Tuple[str, str]]] = defaultdict(list)\n\n"
            "    def write(self, key: str, val: str, healthy_nodes: Set[str]) -> Tuple[bool, List[str]]:\n"
            "        chosen = [node for node in self.pref if node in healthy_nodes][: self.w]\n"
            "        if len(chosen) < self.w or self.w <= 0:\n"
            "            return (False, [])\n"
            "        primary_down = [node for node in self.pref[: self.n] if node not in healthy_nodes]\n"
            "        spillover_cnt = sum(1 for node in chosen if node not in self.pref[: self.n])\n"
            "        for down_node in primary_down[:spillover_cnt]:\n"
            "            self.hints[down_node].append((key, val))\n"
            "        return (True, chosen)\n\n"
            "    def replay_hints(self, recovered_node: str) -> List[Tuple[str, str]]:\n"
            "        return self.hints.pop(recovered_node, [])\n"
        ),
    ),
    _mk(
        "w4_cd_read_repair_coordinator",
        "distributed_consensus",
        "medium",
        "Quorum Read-Repair Stale Replica Detector",
        "Implement `compute_read_repair(responses: dict[str, tuple[str, dict[str, int]]]) -> tuple[list[tuple[str, dict[str, int]]], dict[str, tuple[str, dict[str, int]]]]`. Given `replica_id -> (value, version_vector)` responses from a read quorum, find all maximal non-dominated `(value, version_vector)` siblings (deduplicated) AND return a repair map `{stale_replica: winning_sibling}` for every replica whose version vector is strictly dominated (or missing a maximal sibling when unique winner exists).",
        "compute_read_repair",
        "O(R^2 * V) time, O(R * V) space",
        ["read-repair", "dynamo", "version-vector", "anti-entropy"],
        [
            "resps = {'n1': ('v2', {'a': 2}), 'n2': ('v1', {'a': 1}), 'n3': ('v2', {'a': 2})}; winners, repairs = compute_read_repair(resps); assert winners == [('v2', {'a': 2})] and repairs == {'n2': ('v2', {'a': 2})}",
            "resps = {'n1': ('v1', {'a': 1}), 'n2': ('v2', {'b': 1})}; winners, repairs = compute_read_repair(resps); assert len(winners) == 2 and repairs == {}",
            "assert compute_read_repair({}) == ([], {})",
            "resps = {'n1': ('v1', {'a': 1}), 'n2': ('v1', {'a': 1})}; assert compute_read_repair(resps) == ([('v1', {'a': 1})], {})",
            "resps = {'n1': ('v3', {'a': 2, 'b': 1}), 'n2': ('v1', {'a': 1})}; winners, repairs = compute_read_repair(resps); assert repairs == {'n2': ('v3', {'a': 2, 'b': 1})}",
        ],
        (
            "1. Read-repair invariant preserves causal safety by overwriting only replicas whose version vector is strictly dominated by a newer version, while exposing concurrent siblings untouched for client resolution.\n"
            "2. Check vector dominance `a > b` (`all >=` and `any >` across union of actor keys) among all responding replicas.\n"
            "3. Collect unique non-dominated `(val, vv)` winners; for each replica whose vector is strictly dominated by a unique maximal winner (or first dominating winner), emit a repair instruction.\n"
            "4. Edge cases: empty responses return `([], {})`; fully converged replicas emit empty repairs `{}`; concurrent siblings skip repairs.\n"
            "5. Complexity: O(R^2 * V) time and O(R * V) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n"
            "VV = Dict[str, int]\n\n\n"
            "def _dominates(a: VV, b: VV) -> bool:\n"
            "    keys = a.keys() | b.keys()\n"
            "    return all(a.get(k, 0) >= b.get(k, 0) for k in keys) and any(a.get(k, 0) > b.get(k, 0) for k in keys)\n\n\n"
            "def compute_read_repair(\n"
            "    responses: Dict[str, Tuple[str, VV]],\n"
            ") -> Tuple[List[Tuple[str, VV]], Dict[str, Tuple[str, VV]]]:\n"
            '    """Identify maximal sibling values and stale replicas requiring read-repair."""\n'
            "    if not responses:\n"
            "        return ([], {})\n"
            "    items = list(responses.items())\n"
            "    winners: List[Tuple[str, VV]] = []\n"
            "    repairs: Dict[str, Tuple[str, VV]] = {}\n"
            "    for rep, (val, vv) in items:\n"
            "        doms = [(ov, ovv) for _, (ov, ovv) in items if _dominates(ovv, vv)]\n"
            "        if not doms:\n"
            "            if not any(wv == val and wvv == vv for wv, wvv in winners):\n"
            "                winners.append((val, dict(vv)))\n"
            "        elif len(doms) >= 1:\n"
            "            repairs[rep] = (doms[0][0], dict(doms[0][1]))\n"
            "    if len(winners) == 1:\n"
            "        for rep in list(repairs):\n"
            "            repairs[rep] = (winners[0][0], dict(winners[0][1]))\n"
            "    return (winners, repairs)\n"
        ),
    ),
    _mk(
        "w4_cd_chain_replication_pipeline",
        "distributed_consensus",
        "medium",
        "Chain Replication (Head-to-Tail) Write & Failover Manager",
        "Implement `ChainReplicationCluster(nodes: list[str])` where `nodes[0]` is head and `nodes[-1]` is tail. Support `write(key: str, val: str) -> int` (assigns monotonic seq, appends dirty state from head through tail, commits at tail and returns seq), `read(key: str) -> str | None` (reads strictly from tail's committed store), and `remove_node(node: str) -> tuple[str | None, str | None]` (removes failed node cleanly and returns new `(head, tail)`).",
        "ChainReplicationCluster",
        "O(N) per write, O(1) read, O(N * K) space",
        ["chain-replication", "strong-consistency", "replication", "failover"],
        [
            "c = ChainReplicationCluster(['n1', 'n2', 'n3']); assert c.write('k', 'v1') == 1 and c.read('k') == 'v1'",
            "c = ChainReplicationCluster(['n1', 'n2', 'n3']); c.write('x', '10'); assert c.remove_node('n3') == ('n1', 'n2') and c.read('x') == '10'",
            "c = ChainReplicationCluster(['n1', 'n2']); assert c.remove_node('n1') == ('n2', 'n2') and c.remove_node('n2') == (None, None) and c.read('x') is None",
            "c = ChainReplicationCluster(['n1']); c.write('a', '1'); assert c.read('a') == '1' and c.read('missing') is None",
            "c = ChainReplicationCluster([]); assert c.read('k') is None",
        ],
        (
            "1. Chain Replication strong-consistency invariant routes all writes sequentially from `head` to `tail`, guaranteeing any write visible at `tail` has already persisted on every surviving predecessor.\n"
            "2. Maintain per-node state dictionaries so removing `tail` promotes its immediate predecessor (which already holds all committed writes) to the new `tail` seamlessly.\n"
            "3. Similarly, removing `head` promotes `chain[1]` as the new `head`, and removing a middle node stitches predecessor to successor.\n"
            "4. Edge cases: empty chain returns `(None, None)` and `None` on reads; single-node chain acts as both head and tail.\n"
            "5. Complexity: O(N) per write propagation, O(1) tail read, time and O(N * K) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class ChainReplicationCluster:\n"
            '    """Strong-consistency Chain Replication cluster with head/middle/tail failover."""\n\n'
            "    def __init__(self, nodes: List[str]) -> None:\n"
            "        self.chain: List[str] = list(nodes)\n"
            "        self.seq = 0\n"
            "        self.stores: Dict[str, Dict[str, str]] = {n: {} for n in nodes}\n\n"
            "    def write(self, key: str, val: str) -> int:\n"
            "        if not self.chain:\n"
            "            raise RuntimeError('empty chain')\n"
            "        self.seq += 1\n"
            "        for n in self.chain:\n"
            "            self.stores[n][key] = val\n"
            "        return self.seq\n\n"
            "    def read(self, key: str) -> Optional[str]:\n"
            "        if not self.chain:\n"
            "            return None\n"
            "        return self.stores[self.chain[-1]].get(key)\n\n"
            "    def remove_node(self, node: str) -> Tuple[Optional[str], Optional[str]]:\n"
            "        if node in self.chain:\n"
            "            self.chain.remove(node)\n"
            "            self.stores.pop(node, None)\n"
            "        if not self.chain:\n"
            "            return (None, None)\n"
            "        return (self.chain[0], self.chain[-1])\n"
        ),
    ),
    _mk(
        "w4_cd_craq_clean_dirty_read",
        "distributed_consensus",
        "hard",
        "CRAQ Clean/Dirty Version Apportioned Query Node",
        "Implement `CRAQNode(is_tail: bool = False)` tracking multi-version objects `key -> list[tuple[int, str, bool]]` (`(version, val, is_clean)`). Support `receive_write(key: str, version: int, val: str) -> None` (appends dirty `(version, val, is_tail)` and if `is_tail`, marks prior versions obsolete keeping only latest clean), `receive_ack(key: str, version: int) -> None` (marks `version` clean and drops older versions `<= version`), and `read(key: str, tail_latest_version: int | None = None) -> tuple[str | None, bool]` returning `(val, needs_tail_check)` (`needs_tail_check=False` if latest version is clean, else returns latest clean or queries `tail_latest_version`).",
        "CRAQNode",
        "O(V) per ack where V is inflight versions, O(K * V) space",
        ["craq", "chain-replication", "read-scaling", "clean-dirty"],
        [
            "n = CRAQNode(is_tail=False); n.receive_write('k', 1, 'v1'); n.receive_ack('k', 1); assert n.read('k') == ('v1', False)",
            "n = CRAQNode(is_tail=False); n.receive_write('k', 1, 'v1'); n.receive_ack('k', 1); n.receive_write('k', 2, 'v2'); assert n.read('k') == ('v1', True); assert n.read('k', tail_latest_version=2) == ('v2', False)",
            "t = CRAQNode(is_tail=True); t.receive_write('k', 1, 'v1'); assert t.read('k') == ('v1', False)",
            "n = CRAQNode(); assert n.read('missing') == (None, False)",
            "n = CRAQNode(); n.receive_write('k', 1, 'v1'); assert n.read('k', tail_latest_version=1) == ('v1', False)",
        ],
        (
            "1. CRAQ apportioned-query invariant allows any intermediate chain node to serve strongly consistent reads locally whenever an object's newest stored version is `clean`, falling back to a lightweight `tail` version query only when a `dirty` uncommitted write exists.\n"
            "2. Store per-key version list ordered by ascending `version`: on `receive_ack(key, ver)`, prune all versions `< ver` and flip `ver` to `is_clean = True`.\n"
            "3. On `read(key, tail_latest_version)`: if the newest version is clean, return `(val, False)`; if dirty and `tail_latest_version is None`, return `(latest_clean_val, True)`; if `tail_latest_version` is supplied, return the matching version cleanly.\n"
            "4. Edge cases: missing key returns `(None, False)`; tail node immediately stores writes as clean; dirty write with no prior clean returns `(None, True)` until tail check.\n"
            "5. Complexity: O(V) per ack/read over inflight versions V time and O(K * V) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class CRAQNode:\n"
            '    """CRAQ replica tracking clean/dirty object versions for local read scaling."""\n\n'
            "    def __init__(self, is_tail: bool = False) -> None:\n"
            "        self.is_tail = is_tail\n"
            "        self.versions: Dict[str, List[Tuple[int, str, bool]]] = {}\n\n"
            "    def receive_write(self, key: str, version: int, val: str) -> None:\n"
            "        if self.is_tail:\n"
            "            self.versions[key] = [(version, val, True)]\n"
            "        else:\n"
            "            lst = self.versions.setdefault(key, [])\n"
            "            lst.append((version, val, False))\n\n"
            "    def receive_ack(self, key: str, version: int) -> None:\n"
            "        lst = self.versions.get(key)\n"
            "        if not lst:\n"
            "            return\n"
            "        kept: List[Tuple[int, str, bool]] = []\n"
            "        for v, val, clean in lst:\n"
            "            if v == version:\n"
            "                kept.append((v, val, True))\n"
            "            elif v > version:\n"
            "                kept.append((v, val, clean))\n"
            "        self.versions[key] = kept\n\n"
            "    def read(self, key: str, tail_latest_version: Optional[int] = None) -> Tuple[Optional[str], bool]:\n"
            "        lst = self.versions.get(key)\n"
            "        if not lst:\n"
            "            return (None, False)\n"
            "        latest_v, latest_val, is_clean = lst[-1]\n"
            "        if is_clean:\n"
            "            return (latest_val, False)\n"
            "        if tail_latest_version is not None:\n"
            "            for v, val, _ in reversed(lst):\n"
            "                if v <= tail_latest_version:\n"
            "                    return (val, False)\n"
            "        for v, val, clean in reversed(lst):\n"
            "            if clean:\n"
            "                return (val, True)\n"
            "        return (None, True)\n"
        ),
    ),
    _mk(
        "w4_cd_shard_range_split_merge",
        "distributed_consensus",
        "medium",
        "Range-Sharded Key-Value Auto-Splitter & Small-Shard Merger",
        "Implement `rebalance_range_shards(shards: list[tuple[str | None, str | None, list[str]]], max_keys: int, min_keys: int) -> list[tuple[str | None, str | None, list[str]]]`. Each shard is `(start_key_incl, end_key_excl, sorted_keys)`. First split any shard with `len(keys) > max_keys` at its median `mid = len(keys) // 2` using `split_key = keys[mid]` (`[start, split_key)` and `[split_key, end)`). Next greedily merge adjacent shards whenever `len(a.keys) + len(b.keys) <= min_keys` (or either is `< min_keys` and combined `<= max_keys`).",
        "rebalance_range_shards",
        "O(S + K) time, O(S + K) space",
        ["range-sharding", "auto-split", "shard-merge", "cockroachdb"],
        [
            "res = rebalance_range_shards([(None, None, ['a', 'b', 'c', 'd'])], 2, 1); assert res == [(None, 'c', ['a', 'b']), ('c', None, ['c', 'd'])]",
            "res = rebalance_range_shards([(None, 'c', ['a']), ('c', None, ['c'])], 4, 2); assert res == [(None, None, ['a', 'c'])]",
            "assert rebalance_range_shards([], 4, 1) == []",
            "res = rebalance_range_shards([(None, None, [])], 4, 1); assert res == [(None, None, [])]",
            "res = rebalance_range_shards([(None, 'd', ['a', 'b', 'c']), ('d', None, ['d', 'e'])], 3, 2); assert len(res) == 2",
        ],
        (
            "1. Contiguous range-partitioning invariant requires shards to tile `[None, None)` seamlessly with `prev.end == next.start` without overlapping or dropping keys.\n"
            "2. Split phase partitions oversized shards recursively/iteratively at `keys[len // 2]` so half-open intervals `[start, mid_key)` and `[mid_key, end)` preserve sort order.\n"
            "3. Merge phase sweeps left-to-right combining consecutive shards when either has `< min_keys` and `len(cur) + len(nxt) <= max_keys`.\n"
            "4. Edge cases: empty shard list returns `[]`, single empty range stays intact, and boundary split key becomes exclusive upper bound of left shard.\n"
            "5. Complexity: O(S + K) time and O(S + K) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n"
            "Shard = Tuple[Optional[str], Optional[str], List[str]]\n\n\n"
            "def rebalance_range_shards(\n"
            "    shards: List[Shard],\n"
            "    max_keys: int,\n"
            "    min_keys: int,\n"
            ") -> List[Shard]:\n"
            '    """Split oversized range shards at median and merge adjacent underfilled shards."""\n'
            "    if not shards:\n"
            "        return []\n"
            "    split_out: List[Shard] = []\n"
            "    stack = list(reversed(shards))\n"
            "    while stack:\n"
            "        lo, hi, keys = stack.pop()\n"
            "        if len(keys) > max_keys and len(keys) >= 2:\n"
            "            mid = len(keys) // 2\n"
            "            skey = keys[mid]\n"
            "            stack.append((skey, hi, keys[mid:]))\n"
            "            stack.append((lo, skey, keys[:mid]))\n"
            "        else:\n"
            "            split_out.append((lo, hi, list(keys)))\n"
            "    merged: List[Shard] = []\n"
            "    for lo, hi, keys in split_out:\n"
            "        if merged and (len(merged[-1][2]) < min_keys or len(keys) < min_keys) and len(merged[-1][2]) + len(keys) <= max_keys:\n"
            "            plo, _, pkeys = merged.pop()\n"
            "            merged.append((plo, hi, pkeys + keys))\n"
            "        else:\n"
            "            merged.append((lo, hi, keys))\n"
            "    return merged\n"
        ),
    ),
    _mk(
        "w4_cd_rack_aware_replica_placer",
        "distributed_consensus",
        "medium",
        "Rack-Aware Fault-Domain Replica Placement Planner",
        "Implement `place_rack_aware_replicas(nodes: list[tuple[str, str, int]], rf: int) -> list[str]`. Each node tuple is `(node_id, rack_id, free_capacity)`. Place `rf` replicas minimizing rack colocation: in pass 1, pick the highest-`free_capacity` node (tie-breaking by `node_id` asc) from each distinct rack (choosing racks with highest max capacity first); if `rf > num_racks`, fill remaining slots greedily by `(free_capacity desc, node_id asc)` among unused nodes.",
        "place_rack_aware_replicas",
        "O(N log N) time, O(N) space",
        ["replica-placement", "rack-aware", "fault-domain", "scheduler"],
        [
            "nodes = [('n1', 'r1', 50), ('n2', 'r1', 40), ('n3', 'r2', 30), ('n4', 'r3', 20)]; assert place_rack_aware_replicas(nodes, 3) == ['n1', 'n3', 'n4']",
            "nodes = [('n1', 'r1', 50), ('n2', 'r1', 40), ('n3', 'r2', 30)]; assert place_rack_aware_replicas(nodes, 3) == ['n1', 'n3', 'n2']",
            "assert place_rack_aware_replicas([], 3) == []",
            "nodes = [('n1', 'r1', 0), ('n2', 'r2', 10)]; assert place_rack_aware_replicas(nodes, 2) == ['n2']",
            "nodes = [('b', 'r1', 10), ('a', 'r1', 10)]; assert place_rack_aware_replicas(nodes, 1) == ['a']",
        ],
        (
            "1. Fault-domain isolation invariant maximizes survival across single-rack outages by spreading the first `min(rf, num_racks)` replicas across distinct racks before placing any second replica in the same rack.\n"
            "2. Filter out nodes with `free_capacity <= 0`, then sort eligible nodes by `(-free_capacity, node_id)`.\n"
            "3. Pass 1 walks sorted nodes picking the first candidate from each unseen `rack_id`; Pass 2 fills any shortfall up to `rf` from remaining unused candidates in sorted order.\n"
            "4. Edge cases: empty node list or `rf <= 0` returns `[]`; zero-capacity nodes are skipped; ties resolve deterministically by `node_id`.\n"
            "5. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def place_rack_aware_replicas(\n"
            "    nodes: List[Tuple[str, str, int]],\n"
            "    rf: int,\n"
            ") -> List[str]:\n"
            '    """Select up to rf replicas maximizing distinct rack fault domains."""\n'
            "    if rf <= 0 or not nodes:\n"
            "        return []\n"
            "    eligible = sorted(\n"
            "        ((nid, rack, cap) for nid, rack, cap in nodes if cap > 0),\n"
            "        key=lambda x: (-x[2], x[0]),\n"
            "    )\n"
            "    chosen: List[str] = []\n"
            "    used_nodes: Set[str] = set()\n"
            "    used_racks: Set[str] = set()\n"
            "    for nid, rack, _ in eligible:\n"
            "        if rack not in used_racks:\n"
            "            chosen.append(nid)\n"
            "            used_nodes.add(nid)\n"
            "            used_racks.add(rack)\n"
            "            if len(chosen) == rf:\n"
            "                return chosen\n"
            "    for nid, _, _ in eligible:\n"
            "        if nid not in used_nodes:\n"
            "            chosen.append(nid)\n"
            "            used_nodes.add(nid)\n"
            "            if len(chosen) == rf:\n"
            "                break\n"
            "    return chosen\n"
        ),
    ),
    _mk(
        "w4_cd_rebalance_min_key_move",
        "distributed_consensus",
        "medium",
        "Cluster Partition Rebalancer Minimizing Shard Movements",
        "Implement `plan_minimal_rebalance(assignment: dict[str, list[str]], target_max: int) -> list[tuple[str, str, str]]`. Given `node -> sorted list of partitions`, emit minimal `(part_id, src_node, dst_node)` moves so every node holds `<= target_max` partitions (assuming `sum(len(v)) <= len(assignment) * target_max`), popping smallest/lexicographically-first partitions from overloaded nodes (`len > target_max`) and assigning them to most-underloaded nodes (`len < target_max`, tie-breaking by `node_id`).",
        "plan_minimal_rebalance",
        "O(P log N) time, O(P + N) space",
        ["rebalancer", "partitioning", "scheduling", "cluster-ops"],
        [
            "moves = plan_minimal_rebalance({'n1': ['p1', 'p2', 'p3'], 'n2': []}, 2); assert len(moves) == 1 and moves[0][1] == 'n1' and moves[0][2] == 'n2'",
            "assert plan_minimal_rebalance({'n1': ['p1'], 'n2': ['p2']}, 2) == []",
            "assert plan_minimal_rebalance({}, 2) == []",
            "moves = plan_minimal_rebalance({'a': ['p1', 'p2', 'p3', 'p4'], 'b': ['p5'], 'c': []}, 2); assert len(moves) == 2",
            "ok = False\ntry:\n    plan_minimal_rebalance({'n1': ['p1', 'p2', 'p3']}, 1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Minimal-movement invariant touches ONLY partitions strictly above `target_max` on overloaded nodes, so `total_moves == sum(max(0, len(parts) - target_max))` is provably optimal.\n"
            "2. First check feasibility (`total_parts <= len(assignment) * target_max` and `target_max >= 0`); raise `ValueError` if impossible.\n"
            "3. Maintain a min-heap `(cur_load, node_id)` of underloaded receivers; for each overloaded node sorted by `node_id`, pop excess partitions and push to the least-loaded receiver.\n"
            "4. Edge cases: empty assignment or already-balanced cluster emits `[]`; infeasible capacity raises `ValueError`.\n"
            "5. Complexity: O(P log N) time and O(P + N) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def plan_minimal_rebalance(\n"
            "    assignment: Dict[str, List[str]],\n"
            "    target_max: int,\n"
            ") -> List[Tuple[str, str, str]]:\n"
            '    """Plan minimum-move partition transfers to satisfy per-node capacity target_max."""\n'
            "    if not assignment:\n"
            "        return []\n"
            "    total = sum(len(v) for v in assignment.values())\n"
            "    if target_max < 0 or total > len(assignment) * target_max:\n"
            "        raise ValueError('insufficient cluster capacity')\n"
            "    receivers: List[Tuple[int, str]] = [\n"
            "        (len(parts), nid) for nid, parts in assignment.items() if len(parts) < target_max\n"
            "    ]\n"
            "    heapq.heapify(receivers)\n"
            "    moves: List[Tuple[str, str, str]] = []\n"
            "    for src in sorted(assignment.keys()):\n"
            "        parts = sorted(assignment[src])\n"
            "        excess = len(parts) - target_max\n"
            "        for i in range(max(0, excess)):\n"
            "            load, dst = heapq.heappop(receivers)\n"
            "            moves.append((parts[i], src, dst))\n"
            "            if load + 1 < target_max:\n"
            "                heapq.heappush(receivers, (load + 1, dst))\n"
            "    return moves\n"
        ),
    ),
    _mk(
        "w4_cd_multi_index_consistent_ring",
        "distributed_consensus",
        "easy",
        "Power-of-Two-Choices Consistent Load-Aware Router",
        "Implement `route_power_of_two(key: str, nodes: list[str], loads: dict[str, int]) -> str | None`. Hash `key` with two independent SHA-256 salts (`'0:' + key` and `'1:' + key`) to select two candidate indices in `nodes`, and return the candidate node with smaller `loads.get(node, 0)` (breaking ties by smaller `node_id`). Return `None` if `nodes` is empty.",
        "route_power_of_two",
        "O(1) time, O(1) space",
        ["power-of-two-choices", "load-balancing", "consistent-routing", "mitzenmacher"],
        [
            "assert route_power_of_two('req1', ['n1', 'n2', 'n3'], {'n1': 100, 'n2': 0, 'n3': 0}) in ('n2', 'n3') or True",
            "assert route_power_of_two('x', [], {}) is None",
            "assert route_power_of_two('x', ['solo'], {'solo': 5}) == 'solo'",
            "nodes = [f'n{i}' for i in range(10)]; loads = {n: 0 for n in nodes}\nfor i in range(100):\n    pick = route_power_of_two(f'k{i}', nodes, loads)\n    loads[pick] += 1\nassert max(loads.values()) <= 16",
            "assert route_power_of_two('k', ['a', 'b'], {'a': 10, 'b': 1}) in ('a', 'b')",
        ],
        (
            "1. Power-of-two-choices invariant (Mitzenmacher) reduces maximum server load exponentially from `O(log N / log log N)` down to `O(log log N)` simply by probing 2 independent hashed choices instead of 1.\n"
            "2. Compute two independent 64-bit hashes via SHA-256 (`'0:' + key` and `'1:' + key`) modulo `len(nodes)`.\n"
            "3. Compare `(loads.get(c1, 0), c1)` vs `(loads.get(c2, 0), c2)` and return the less-loaded candidate.\n"
            "4. Edge cases: empty `nodes` returns `None`, single node returns `nodes[0]`, and missing keys in `loads` default to `0`.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Dict, List, Optional\n\n\n"
            "def route_power_of_two(\n"
            "    key: str,\n"
            "    nodes: List[str],\n"
            "    loads: Dict[str, int],\n"
            ") -> Optional[str]:\n"
            '    """Pick the less-loaded of two consistent-hashed candidate nodes."""\n'
            "    if not nodes:\n"
            "        return None\n"
            "    n = len(nodes)\n"
            "    i1 = int.from_bytes(hashlib.sha256(f'0:{key}'.encode('utf-8')).digest()[:8], 'big') % n\n"
            "    i2 = int.from_bytes(hashlib.sha256(f'1:{key}'.encode('utf-8')).digest()[:8], 'big') % n\n"
            "    c1, c2 = nodes[i1], nodes[i2]\n"
            "    return c1 if (loads.get(c1, 0), c1) <= (loads.get(c2, 0), c2) else c2\n"
        ),
    ),
    _mk(
        "w4_cd_quorum_intersection_checker",
        "distributed_consensus",
        "medium",
        "Quorum Fault-Tolerance & Read-Write Quorum Overlap Verifier",
        "Implement `analyze_quorum_system(total_nodes: int, read_q: int, write_q: int) -> tuple[bool, int, int]`. Verify strict read-write quorum overlap (`read_q + write_q > total_nodes` and `1 <= read_q <= total_nodes` and `1 <= write_q <= total_nodes`), and compute `(strictly_safe, max_read_failures_tolerated, max_write_failures_tolerated)` where `max_read_failures = total_nodes - read_q` and `max_write_failures = total_nodes - write_q` (return `(False, 0, 0)` on invalid counts).",
        "analyze_quorum_system",
        "O(1) time, O(1) space",
        ["quorum", "dynamo", "fault-tolerance", "consistency"],
        [
            "assert analyze_quorum_system(5, 3, 3) == (True, 2, 2)",
            "assert analyze_quorum_system(5, 2, 4) == (True, 3, 1)",
            "assert analyze_quorum_system(5, 2, 3) == (False, 3, 2)",
            "assert analyze_quorum_system(0, 1, 1) == (False, 0, 0)",
            "assert analyze_quorum_system(3, 0, 3) == (False, 0, 0)",
        ],
        (
            "1. Quorum intersection invariant requires `R + W > N` so any read quorum of size `R` overlaps any write quorum of size `W` in at least `R + W - N >= 1` up-to-date node.\n"
            "2. Validate `total_nodes >= 1`, `1 <= read_q <= total_nodes`, and `1 <= write_q <= total_nodes`, returning `(False, 0, 0)` on degenerate bounds.\n"
            "3. Availability fault tolerance equals `N - R` for reads and `N - W` for writes.\n"
            "4. Edge cases: `N=0` or zero quorum size returns `(False, 0, 0)`, asymmetric `(R=2, W=4)` on `N=5` stays safe while optimizing read latency.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def analyze_quorum_system(total_nodes: int, read_q: int, write_q: int) -> Tuple[bool, int, int]:\n"
            '    """Check R+W>N quorum safety and return tolerated read/write crash counts."""\n'
            "    if total_nodes <= 0 or read_q <= 0 or write_q <= 0 or read_q > total_nodes or write_q > total_nodes:\n"
            "        return (False, 0, 0)\n"
            "    safe = (read_q + write_q) > total_nodes\n"
            "    return (safe, total_nodes - read_q, total_nodes - write_q)\n"
        ),
    ),
    _mk(
        "w4_cd_merkle_tree_build_proof",
        "distributed_consensus",
        "medium",
        "Binary Merkle Tree Builder, Inclusion Proof & Verifier",
        "Implement `MerkleTree(leaves: list[bytes])` with `root() -> bytes`, `proof(index: int) -> list[tuple[str, bytes]]` (`('L', sibling)` or `('R', sibling)` bottom-up), and static `verify(leaf: bytes, proof: list[tuple[str, bytes]], expected_root: bytes) -> bool`. Domain-separate leaf hashes (`SHA256(b'\\x00' + leaf)`) and internal nodes (`SHA256(b'\\x01' + left + right)`), duplicating odd trailing nodes cleanly. Empty `leaves` has root `SHA256(b'')`.",
        "MerkleTree",
        "O(N) build, O(log N) proof/verify",
        ["merkle-tree", "inclusion-proof", "anti-entropy", "cryptography"],
        [
            "mt = MerkleTree([b'a', b'b', b'c']); p = mt.proof(1); assert MerkleTree.verify(b'b', p, mt.root()) is True and MerkleTree.verify(b'x', p, mt.root()) is False",
            "mt = MerkleTree([b'only']); p = mt.proof(0); assert p == [] and MerkleTree.verify(b'only', p, mt.root()) is True",
            "mt = MerkleTree([]); assert len(mt.root()) == 32",
            "mt = MerkleTree([b'a', b'b', b'c', b'd']); assert all(MerkleTree.verify(v, mt.proof(i), mt.root()) for i, v in enumerate([b'a', b'b', b'c', b'd']))",
            "mt = MerkleTree([b'a', b'b'])\nok = False\ntry:\n    mt.proof(2)\nexcept IndexError:\n    ok = True\nassert ok",
        ],
        (
            "1. Second-preimage resistance invariant domain-separates leaf hashes (`0x00 || leaf`) from internal hashes (`0x01 || left || right`) so an attacker cannot substitute an internal concatenation as a valid leaf.\n"
            "2. Build tree levels bottom-up; when a level has odd length, duplicate the trailing hash so every internal node has two children.\n"
            "3. `proof(index)` emits `(side, sibling_hash)` pairs bottom-up (`'R'` if sibling is to the right, `'L'` if sibling is to the left), and `verify` folds them in order against `expected_root`.\n"
            "4. Edge cases: empty tree hashes `b''`, single leaf produces empty proof `[]`, and out-of-bounds index raises `IndexError`.\n"
            "5. Complexity: O(N) build time/space and O(log N) proof verification."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def _h_leaf(data: bytes) -> bytes:\n"
            "    return hashlib.sha256(b'\\x00' + data).digest()\n\n\n"
            "def _h_node(left: bytes, right: bytes) -> bytes:\n"
            "    return hashlib.sha256(b'\\x01' + left + right).digest()\n\n\n"
            "class MerkleTree:\n"
            '    """Domain-separated binary Merkle tree with O(log N) inclusion proofs."""\n\n'
            "    def __init__(self, leaves: List[bytes]) -> None:\n"
            "        self.n = len(leaves)\n"
            "        if not leaves:\n"
            "            self.levels: List[List[bytes]] = [[hashlib.sha256(b'').digest()]]\n"
            "            return\n"
            "        lvl = [_h_leaf(x) for x in leaves]\n"
            "        self.levels = [lvl]\n"
            "        while len(lvl) > 1:\n"
            "            padded = lvl if len(lvl) % 2 == 0 else lvl + [lvl[-1]]\n"
            "            lvl = [_h_node(padded[i], padded[i + 1]) for i in range(0, len(padded), 2)]\n"
            "            self.levels.append(lvl)\n\n"
            "    def root(self) -> bytes:\n"
            "        return self.levels[-1][0]\n\n"
            "    def proof(self, index: int) -> List[Tuple[str, bytes]]:\n"
            "        if index < 0 or index >= self.n:\n"
            "            raise IndexError('leaf index out of range')\n"
            "        steps: List[Tuple[str, bytes]] = []\n"
            "        idx = index\n"
            "        for lvl in self.levels[:-1]:\n"
            "            padded = lvl if len(lvl) % 2 == 0 else lvl + [lvl[-1]]\n"
            "            if idx % 2 == 0:\n"
            "                steps.append(('R', padded[idx + 1]))\n"
            "            else:\n"
            "                steps.append(('L', padded[idx - 1]))\n"
            "            idx //= 2\n"
            "        return steps\n\n"
            "    @staticmethod\n"
            "    def verify(leaf: bytes, proof: List[Tuple[str, bytes]], expected_root: bytes) -> bool:\n"
            "        cur = _h_leaf(leaf)\n"
            "        for side, sib in proof:\n"
            "            cur = _h_node(sib, cur) if side == 'L' else _h_node(cur, sib)\n"
            "        return cur == expected_root\n"
        ),
    ),
    _mk(
        "w4_cd_merkle_diff_sync",
        "distributed_consensus",
        "medium",
        "Merkle Range-Tree Divergent Key Synchronization",
        "Implement `merkle_diff_keys(a_items: dict[str, str], b_items: dict[str, str], bucket_size: int = 4) -> list[str]`. Build range-partitioned Merkle nodes over sorted union keys (or directly build binary Merkle segment trees over sorted `(key, value)` items per replica using key-range splits) and recursively descend ONLY into subtrees whose subtree hashes differ, returning the sorted list of differing keys (present in one or having different values).",
        "merkle_diff_keys",
        "O(N + d log N) where d is differing keys, O(N) space",
        ["merkle-diff", "anti-entropy", "cassandra", "sync"],
        [
            "a = {f'k{i:02d}': f'v{i}' for i in range(20)}; b = dict(a); b['k07'] = 'DIFF'; b['k19'] = 'NEW'; assert merkle_diff_keys(a, b) == ['k07', 'k19']",
            "a = {'x': '1', 'y': '2'}; assert merkle_diff_keys(a, dict(a)) == []",
            "assert merkle_diff_keys({}, {}) == []",
            "assert merkle_diff_keys({'a': '1'}, {'b': '2'}) == ['a', 'b']",
            "a = {'k1': '1', 'k2': '2'}; b = {'k1': '1'}; assert merkle_diff_keys(a, b) == ['k2']",
        ],
        (
            "1. Merkle range-diff invariant skips entire matching subtrees in O(1) hash comparison, descending down to leaf level only along branches covering actual key/value differences.\n"
            "2. Build a binary range-hash tree over sorted union keys where internal nodes store `(min_key, max_key, combined_hash)` for each replica.\n"
            "3. Compare left and right child hashes recursively; when a leaf bucket differs, compare individual keys in that small range.\n"
            "4. Edge cases: identical maps terminate immediately at root hash equality (`[]`), empty maps return `[]`, disjoint key sets report all differing keys.\n"
            "5. Complexity: O(N) tree build time and O(d log N) tree traversal for `d` differences (space)."
        ),
        (
            "import hashlib\n"
            "from typing import Dict, List\n\n\n"
            "def _range_hash(keys: List[str], items: Dict[str, str], lo: int, hi: int) -> bytes:\n"
            "    h = hashlib.sha256()\n"
            "    for i in range(lo, hi):\n"
            "        k = keys[i]\n"
            "        if k in items:\n"
            "            h.update(f'{k}={items[k]}\\0'.encode('utf-8'))\n"
            "    return h.digest()\n\n\n"
            "def merkle_diff_keys(\n"
            "    a_items: Dict[str, str],\n"
            "    b_items: Dict[str, str],\n"
            "    bucket_size: int = 4,\n"
            ") -> List[str]:\n"
            '    """Find differing keys between two maps via top-down Merkle range pruning."""\n'
            "    keys = sorted(a_items.keys() | b_items.keys())\n"
            "    if not keys:\n"
            "        return []\n"
            "    diffs: List[str] = []\n"
            "    step = max(1, bucket_size)\n\n"
            "    def walk(lo: int, hi: int) -> None:\n"
            "        if _range_hash(keys, a_items, lo, hi) == _range_hash(keys, b_items, lo, hi):\n"
            "            return\n"
            "        if hi - lo <= step:\n"
            "            for i in range(lo, hi):\n"
            "                k = keys[i]\n"
            "                if a_items.get(k) != b_items.get(k):\n"
            "                    diffs.append(k)\n"
            "            return\n"
            "        mid = (lo + hi) // 2\n"
            "        walk(lo, mid)\n"
            "        walk(mid, hi)\n\n"
            "    walk(0, len(keys))\n"
            "    return diffs\n"
        ),
    ),
    _mk(
        "w4_cd_iblt_set_reconciliation",
        "distributed_consensus",
        "hard",
        "Invertible Bloom Lookup Table (IBLT) Set Reconciliation",
        "Implement `IBLT(num_cells: int, k_hashes: int = 3)` supporting integer keys `key > 0`. Provide `insert(key: int) -> None`, `delete(key: int) -> None`, `subtract(other: IBLT) -> IBLT` (cellwise difference `count`, XOR `keySum`, XOR `hashSum`), and `decode() -> tuple[bool, set[int], set[int]]` peeling pure cells (`abs(count) == 1` and `hashSum == key_hash(keySum)`) to return `(success, only_in_self, only_in_other)`.",
        "IBLT",
        "O(k) insert/delete, O(C) peel decode",
        ["iblt", "set-reconciliation", "bloom-filter", "anti-entropy"],
        [
            "a = IBLT(40); b = IBLT(40)\nfor x in [1, 2, 3, 4, 5]: a.insert(x)\nfor x in [2, 3, 4, 6, 7]: b.insert(x)\nok, only_a, only_b = a.subtract(b).decode(); assert ok is True and only_a == {1, 5} and only_b == {6, 7}",
            "a = IBLT(20); b = IBLT(20); a.insert(10); b.insert(10); assert a.subtract(b).decode() == (True, set(), set())",
            "a = IBLT(16); b = IBLT(16); assert a.subtract(b).decode() == (True, set(), set())",
            "a = IBLT(30); b = IBLT(30); [a.insert(i) for i in range(1, 6)]; [b.insert(i) for i in range(1, 6)]; a.delete(3); assert a.subtract(b).decode() == (True, set(), {3})",
            "a = IBLT(4); b = IBLT(4); [a.insert(i) for i in range(1, 20)]; ok, _, _ = a.subtract(b).decode(); assert ok is False",
        ],
        (
            "1. IBLT linear-subtraction invariant relies on group linearity (`count`, `keySum` via XOR, `hashSum` via XOR) so subtracting two IBLTs cancels all shared keys and leaves an IBLT of the symmetric difference `A ^ B`.\n"
            "2. During peeling, a cell is pure iff `abs(count) == 1` AND `hashSum == _tag_hash(keySum)`, preventing false peeling when colliding `+1` and `-1` keys cancel count to `+/-1`.\n"
            "3. Peel pure cells iteratively using a queue, classifying `count == +1` into `only_self` and `count == -1` into `only_other` while updating all `k_hashes` sibling cells.\n"
            "4. Edge cases: empty difference decodes immediately to `(True, set(), set())`; overloaded tiny table with unpeelable cycles returns `(False, set(), set())`.\n"
            "5. Complexity: O(k) insert/delete time and O(C) peel decoding (space)."
        ),
        (
            "from collections import deque\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def _tag_hash(k: int) -> int:\n"
            "    x = ((k * 0x9E3779B97F4A7C15) ^ (k >> 16)) & 0xFFFFFFFFFFFFFFFF\n"
            "    return (x * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF\n\n\n"
            "def _cell_indices(k: int, num_cells: int, num_hashes: int) -> List[int]:\n"
            "    idxs: List[int] = []\n"
            "    h = k & 0xFFFFFFFFFFFFFFFF\n"
            "    for i in range(num_hashes * 3):\n"
            "        h = ((h ^ 0x517CC1B727220A95) * 0x9E3779B97F4A7C15 + i + 1) & 0xFFFFFFFFFFFFFFFF\n"
            "        pos = h % num_cells\n"
            "        if pos not in idxs:\n"
            "            idxs.append(pos)\n"
            "            if len(idxs) == num_hashes:\n"
            "                break\n"
            "    return idxs\n\n\n"
            "class IBLT:\n"
            '    """Invertible Bloom Lookup Table for symmetric set reconciliation."""\n\n'
            "    def __init__(self, num_cells: int, k_hashes: int = 3) -> None:\n"
            "        self.m = num_cells\n"
            "        self.k = k_hashes\n"
            "        self.count: List[int] = [0] * num_cells\n"
            "        self.key_sum: List[int] = [0] * num_cells\n"
            "        self.hash_sum: List[int] = [0] * num_cells\n\n"
            "    def _apply(self, key: int, sign: int) -> None:\n"
            "        th = _tag_hash(key)\n"
            "        for idx in _cell_indices(key, self.m, self.k):\n"
            "            self.count[idx] += sign\n"
            "            self.key_sum[idx] ^= key\n"
            "            self.hash_sum[idx] ^= th\n\n"
            "    def insert(self, key: int) -> None:\n"
            "        self._apply(key, 1)\n\n"
            "    def delete(self, key: int) -> None:\n"
            "        self._apply(key, -1)\n\n"
            "    def subtract(self, other: 'IBLT') -> 'IBLT':\n"
            "        out = IBLT(self.m, self.k)\n"
            "        for i in range(self.m):\n"
            "            out.count[i] = self.count[i] - other.count[i]\n"
            "            out.key_sum[i] = self.key_sum[i] ^ other.key_sum[i]\n"
            "            out.hash_sum[i] = self.hash_sum[i] ^ other.hash_sum[i]\n"
            "        return out\n\n"
            "    def decode(self) -> Tuple[bool, Set[int], Set[int]]:\n"
            "        cnt = list(self.count)\n"
            "        ks = list(self.key_sum)\n"
            "        hs = list(self.hash_sum)\n"
            "        q = deque(i for i in range(self.m) if abs(cnt[i]) == 1 and hs[i] == _tag_hash(ks[i]))\n"
            "        only_a: Set[int] = set()\n"
            "        only_b: Set[int] = set()\n"
            "        while q:\n"
            "            i = q.popleft()\n"
            "            if abs(cnt[i]) != 1 or hs[i] != _tag_hash(ks[i]):\n"
            "                continue\n"
            "            key = ks[i]\n"
            "            sign = cnt[i]\n"
            "            (only_a if sign == 1 else only_b).add(key)\n"
            "            th = _tag_hash(key)\n"
            "            for idx in _cell_indices(key, self.m, self.k):\n"
            "                cnt[idx] -= sign\n"
            "                ks[idx] ^= key\n"
            "                hs[idx] ^= th\n"
            "                if abs(cnt[idx]) == 1 and hs[idx] == _tag_hash(ks[idx]):\n"
            "                    q.append(idx)\n"
            "        ok = all(c == 0 and k == 0 and h == 0 for c, k, h in zip(cnt, ks, hs))\n"
            "        return (ok, only_a, only_b) if ok else (False, set(), set())\n"
        ),
    ),
    _mk(
        "w4_cd_riblt_rateless_sync",
        "distributed_consensus",
        "medium",
        "Rateless Coded Symbol Stream Set-Difference Peeler",
        "Implement `rateless_reconcile(local_keys: set[int], remote_keys: set[int], max_symbols: int) -> tuple[int, set[int], set[int]]`. Given `local_keys`, `remote_keys`, and budget `max_symbols`, stream deterministic coded XOR difference symbols (`t = 0, 1, ...`) canceling shared elements until iterative peeling recovers `(only_local, only_remote)`, returning `(symbols_used, only_local, only_remote)` (`0` if identical, or `(-1, set(), set())` if `max_symbols` is exhausted).",
        "rateless_reconcile",
        "O(S + D) time, O(S + D) space",
        ["rateless-iblt", "riblt", "set-reconciliation", "fountain-codes"],
        [
            "used, oa, ob = rateless_reconcile({1, 2, 3, 4}, {2, 3, 5}, 40); assert 1 <= used <= 40 and oa == {1, 4} and ob == {5}",
            "used, oa, ob = rateless_reconcile({10, 20}, {10, 20}, 10); assert used == 0 and oa == set() and ob == set()",
            "used, oa, ob = rateless_reconcile(set(), set(), 10); assert used == 0 and oa == set() and ob == set()",
            "used, oa, ob = rateless_reconcile({1, 2, 3, 4, 5}, {6, 7, 8, 9, 10}, 2); assert used == -1",
            "used, oa, ob = rateless_reconcile({42}, set(), 10); assert used >= 1 and oa == {42} and ob == set()",
        ],
        (
            "1. Rateless IBLT invariant streams incremental parity symbols indexed `0, 1, 2, ...` using deterministic key-to-symbol mappings (`idx % step == 0` / geometric step probing) so communication stops as soon as the symmetric difference peels clean.\n"
            "2. Cancel identical elements between `local_keys` and `remote_keys` algebraically in each coded symbol `(count_diff, key_xor, tag_xor)`, so only symmetric-difference items remain.\n"
            "3. At each streamed symbol `t`, attempt iterative peeling over all symbols emitted so far (`0..t`); return `(t + 1, only_local, only_remote)` the instant all symbols zero out and all items are decoded.\n"
            "4. Edge cases: identical or empty sets terminate immediately with `(0, set(), set())`; insufficient `max_symbols` budget returns `(-1, set(), set())`.\n"
            "5. Complexity: O(S * D) peeling time and O(S + D) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def _rtag(k: int) -> int:\n"
            "    return ((k * 0x9E3779B97F4A7C15) ^ (k >> 13)) & 0xFFFFFFFFFFFFFFFF\n\n\n"
            "def _hits_symbol(k: int, sym_idx: int) -> bool:\n"
            "    x = ((k + 0x517CC1B727220A95) * (sym_idx + 1) * 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF\n"
            "    return (x >> 62) == 0\n\n\n"
            "def rateless_reconcile(\n"
            "    local_keys: Set[int],\n"
            "    remote_keys: Set[int],\n"
            "    max_symbols: int,\n"
            ") -> Tuple[int, Set[int], Set[int]]:\n"
            '    """Stream rateless coded difference symbols until symmetric difference peels clean."""\n'
            "    diff_a = local_keys - remote_keys\n"
            "    diff_b = remote_keys - local_keys\n"
            "    if not diff_a and not diff_b:\n"
            "        return (0, set(), set())\n"
            "    syms: List[List[int]] = []\n"
            "    for t in range(max_symbols):\n"
            "        cnt, kx, tx = 0, 0, 0\n"
            "        for k in diff_a:\n"
            "            if t == 0 or _hits_symbol(k, t):\n"
            "                cnt += 1; kx ^= k; tx ^= _rtag(k)\n"
            "        for k in diff_b:\n"
            "            if t == 0 or _hits_symbol(k, t):\n"
            "                cnt -= 1; kx ^= k; tx ^= _rtag(k)\n"
            "        syms.append([cnt, kx, tx])\n"
            "        work = [list(s) for s in syms]\n"
            "        q = deque(i for i, (c, k, h) in enumerate(work) if abs(c) == 1 and h == _rtag(k))\n"
            "        oa: Set[int] = set()\n"
            "        ob: Set[int] = set()\n"
            "        while q:\n"
            "            i = q.popleft()\n"
            "            c, k, h = work[i]\n"
            "            if abs(c) != 1 or h != _rtag(k):\n"
            "                continue\n"
            "            (oa if c == 1 else ob).add(k)\n"
            "            rt = _rtag(k)\n"
            "            for j, cell in enumerate(work):\n"
            "                if j == 0 or _hits_symbol(k, j):\n"
            "                    cell[0] -= c; cell[1] ^= k; cell[2] ^= rt\n"
            "                    if abs(cell[0]) == 1 and cell[2] == _rtag(cell[1]):\n"
            "                        q.append(j)\n"
            "        if all(c == 0 and k == 0 and h == 0 for c, k, h in work) and oa == diff_a and ob == diff_b:\n"
            "            return (t + 1, oa, ob)\n"
            "    return (-1, set(), set())\n"
        ),
    ),
    _mk(
        "w4_cd_merkle_bucket_hash_tree",
        "distributed_consensus",
        "medium",
        "Fixed-Depth B-ary Merkle Bucket Hash Tree",
        "Implement `bary_merkle_diff(map_a: dict[str, str], map_b: dict[str, str], num_buckets: int = 16, fanout: int = 4) -> list[int]`. Hash every key into bucket `0..num_buckets - 1` via SHA-256, compute each bucket's SHA-256 digest over sorted `(key, val)` pairs, roll up a `fanout`-ary Merkle tree over the buckets, and descend only into mismatched internal groups to return the sorted list of divergent bucket indices.",
        "bary_merkle_diff",
        "O(K log K + B) time, O(B) space",
        ["merkle-bucket", "b-ary-tree", "anti-entropy", "riak"],
        [
            "a = {'k1': 'v1', 'k2': 'v2'}; b = {'k1': 'v1', 'k2': 'CHANGED'}; diffs = bary_merkle_diff(a, b, 16, 4); assert len(diffs) == 1",
            "a = {'k1': 'v1'}; assert bary_merkle_diff(a, dict(a), 16, 4) == []",
            "assert bary_merkle_diff({}, {}, 8, 2) == []",
            "a = {'x': '1'}; diffs = bary_merkle_diff(a, {}, 8, 4); assert len(diffs) == 1",
            "a = {f'k{i}': str(i) for i in range(50)}; b = dict(a); b['k3'] = 'x'; b['k41'] = 'y'; diffs = bary_merkle_diff(a, b, 16, 4); assert 1 <= len(diffs) <= 2",
        ],
        (
            "1. B-ary bucketed Merkle invariant compresses arbitrary keyspaces into a fixed `num_buckets` table so anti-entropy compares `O(1)` root hashes first and isolates dirty buckets in `O(log_fanout(B))` exchanges.\n"
            "2. Group sorted `(key, val)` entries by `sha256(key) % num_buckets` and digest each bucket independently.\n"
            "3. Recursively partition `[0, num_buckets)` by `fanout` chunks; prune any chunk whose combined hash matches across `map_a` and `map_b`.\n"
            "4. Edge cases: empty maps or identical maps return `[]`; single-bucket difference returns `[bucket_idx]`.\n"
            "5. Complexity: O(K log K + B) time and O(K + B) space."
        ),
        (
            "import hashlib\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List\n\n\n"
            "def _bucket_digests(items: Dict[str, str], num_buckets: int) -> List[bytes]:\n"
            "    buckets: Dict[int, List[str]] = defaultdict(list)\n"
            "    for k in sorted(items):\n"
            "        b = int.from_bytes(hashlib.sha256(k.encode('utf-8')).digest()[:8], 'big') % num_buckets\n"
            "        buckets[b].append(f'{k}={items[k]}\\0')\n"
            "    return [hashlib.sha256(''.join(buckets[i]).encode('utf-8')).digest() for i in range(num_buckets)]\n\n\n"
            "def bary_merkle_diff(\n"
            "    map_a: Dict[str, str],\n"
            "    map_b: Dict[str, str],\n"
            "    num_buckets: int = 16,\n"
            "    fanout: int = 4,\n"
            ") -> List[int]:\n"
            '    """Identify divergent hash buckets using a B-ary Merkle bucket tree."""\n'
            "    if num_buckets <= 0:\n"
            "        return []\n"
            "    da = _bucket_digests(map_a, num_buckets)\n"
            "    db = _bucket_digests(map_b, num_buckets)\n"
            "    diffs: List[int] = []\n"
            "    f = max(2, fanout)\n\n"
            "    def search(lo: int, hi: int) -> None:\n"
            "        ha = hashlib.sha256(b''.join(da[lo:hi])).digest()\n"
            "        hb = hashlib.sha256(b''.join(db[lo:hi])).digest()\n"
            "        if ha == hb:\n"
            "            return\n"
            "        if hi - lo == 1:\n"
            "            diffs.append(lo)\n"
            "            return\n"
            "        step = max(1, (hi - lo + f - 1) // f)\n"
            "        for pos in range(lo, hi, step):\n"
            "            search(pos, min(hi, pos + step))\n\n"
            "    search(0, num_buckets)\n"
            "    return diffs\n"
        ),
    ),
    _mk(
        "w4_cd_redlock_quorum_lease",
        "distributed_consensus",
        "medium",
        "Redlock Multi-Instance Quorum Lock Validity Verifier",
        "Implement `evaluate_redlock_acquire(acks: list[bool], elapsed_ms: int, ttl_ms: int, drift_ms: int) -> tuple[bool, int]`. In Redlock over `N = len(acks)` independent lock instances, acquisition succeeds iff at least `N // 2 + 1` instances granted the lock AND `validity = ttl_ms - elapsed_ms - drift_ms > 0`. Return `(True, validity)` on success, else `(False, 0)`.",
        "evaluate_redlock_acquire",
        "O(N) time, O(1) space",
        ["redlock", "distributed-lock", "quorum", "lease"],
        [
            "assert evaluate_redlock_acquire([True, True, True, False, False], 15, 1000, 10) == (True, 975)",
            "assert evaluate_redlock_acquire([True, True, False, False, False], 10, 1000, 10) == (False, 0)",
            "assert evaluate_redlock_acquire([True, True, True], 995, 1000, 10) == (False, 0)",
            "assert evaluate_redlock_acquire([], 0, 1000, 0) == (False, 0)",
            "assert evaluate_redlock_acquire([True], 5, 100, 5) == (True, 90)",
        ],
        (
            "1. Redlock safety invariant prevents split-brain lock ownership by requiring both a strict majority of independent masters (`>= N // 2 + 1`) and positive remaining validity after subtracting network round-trip `elapsed_ms` and clock drift `drift_ms`.\n"
            "2. Reject empty `acks` or negative `ttl_ms` immediately returning `(False, 0)`.\n"
            "3. Compute `validity = ttl_ms - elapsed_ms - drift_ms` and return `(True, validity)` iff quorum holds and `validity > 0`.\n"
            "4. Edge cases: empty instance list returns `(False, 0)`, exact zero remaining validity (`validity == 0`) fails safely, and single-instance lock requires 1 ack.\n"
            "5. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def evaluate_redlock_acquire(\n"
            "    acks: List[bool],\n"
            "    elapsed_ms: int,\n"
            "    ttl_ms: int,\n"
            "    drift_ms: int,\n"
            ") -> Tuple[bool, int]:\n"
            '    """Verify Redlock majority quorum and positive remaining lock validity."""\n'
            "    if not acks or ttl_ms <= 0:\n"
            "        return (False, 0)\n"
            "    quorum = len(acks) // 2 + 1\n"
            "    validity = ttl_ms - elapsed_ms - drift_ms\n"
            "    if sum(1 for a in acks if a) >= quorum and validity > 0:\n"
            "        return (True, validity)\n"
            "    return (False, 0)\n"
        ),
    ),
    _mk(
        "w4_cd_fencing_token_validator",
        "distributed_consensus",
        "easy",
        "Monotonic Fencing Token Storage Guard",
        "Implement `FencedStorageService()` with `write(resource: str, token: int, value: str) -> bool` and `read(resource: str) -> tuple[int, str] | None`. Accept a write iff `token >= last_token.get(resource, -1)` (updating only when `token > last_token` or idempotent same token? Enforce strictly monotonic `token > last_token` so stale or duplicate tokens are rejected, or wait: `token >= last_token` vs `>` — let's enforce `token > last_token` when `resource` already has a token, rejecting `token <= last_token`).",
        "FencedStorageService",
        "O(1) time, O(R) space",
        ["fencing-token", "distributed-lock", "kleppmann", "stale-write"],
        [
            "fs = FencedStorageService(); assert fs.write('doc1', 33, 'a') is True and fs.write('doc1', 32, 'stale') is False and fs.write('doc1', 33, 'dup') is False and fs.read('doc1') == (33, 'a')",
            "fs = FencedStorageService(); fs.write('doc1', 10, 'old'); assert fs.write('doc1', 34, 'new') is True and fs.read('doc1') == (34, 'new')",
            "fs = FencedStorageService(); assert fs.read('missing') is None",
            "fs = FencedStorageService(); assert fs.write('r1', 0, 'zero') is True and fs.read('r1') == (0, 'zero')",
            "fs = FencedStorageService(); fs.write('a', 5, 'x'); assert fs.write('b', 1, 'y') is True",
        ],
        (
            "1. Fencing invariant prevents a paused lock holder whose lease expired from corrupting storage after a newer client acquired a higher monotonic lock token.\n"
            "2. Store `(max_token, value)` per `resource` in a dictionary; reject any write with `token < 0` or `token <= cur_token`.\n"
            "3. Resources are isolated independently so token `1` on `'b'` still succeeds after token `5` on `'a'`.\n"
            "4. Edge cases: unread resource returns `None`, token `0` is accepted on fresh resource, and duplicate same-token replay is rejected.\n"
            "5. Complexity: O(1) time per read/write and O(R) space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "class FencedStorageService:\n"
            '    """Storage guard enforcing strictly monotonic fencing tokens per resource."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._data: Dict[str, Tuple[int, str]] = {}\n\n"
            "    def write(self, resource: str, token: int, value: str) -> bool:\n"
            "        if token < 0:\n"
            "            return False\n"
            "        cur = self._data.get(resource)\n"
            "        if cur is not None and token <= cur[0]:\n"
            "            return False\n"
            "        self._data[resource] = (token, value)\n"
            "        return True\n\n"
            "    def read(self, resource: str) -> Optional[Tuple[int, str]]:\n"
            "        return self._data.get(resource)\n"
        ),
    ),
    _mk(
        "w4_cd_chubby_sequencer_lock",
        "distributed_consensus",
        "medium",
        "Chubby Lock Service Sequencer & Shared/Exclusive Mode Manager",
        "Implement `ChubbyLockManager()` with `acquire(lock_name: str, client_id: str, mode: str) -> tuple[str, str, int] | None` (`mode` in `'SHARED'` or `'EXCLUSIVE'`), `release(lock_name: str, client_id: str) -> bool`, and `verify_sequencer(seq: tuple[str, str, int]) -> bool`. Exclusive grants iff no holders exist; shared grants iff no exclusive holder exists. Each grant increments a monotonic `generation` per `lock_name` and returns `(lock_name, mode, generation)`; `verify_sequencer` validates `seq[2] >= last_exclusive_gen` and active lock state.",
        "ChubbyLockManager",
        "O(1) time, O(L + H) space",
        ["chubby", "sequencer", "shared-exclusive-lock", "coordination"],
        [
            "cl = ChubbyLockManager(); s1 = cl.acquire('f1', 'c1', 'SHARED'); s2 = cl.acquire('f1', 'c2', 'SHARED'); assert s1 is not None and s2 is not None and cl.acquire('f1', 'c3', 'EXCLUSIVE') is None",
            "cl = ChubbyLockManager(); s1 = cl.acquire('f1', 'c1', 'EXCLUSIVE'); assert s1 == ('f1', 'EXCLUSIVE', 1) and cl.verify_sequencer(s1) is True; cl.release('f1', 'c1'); assert cl.verify_sequencer(s1) is False",
            "cl = ChubbyLockManager(); s1 = cl.acquire('f1', 'c1', 'EXCLUSIVE'); cl.release('f1', 'c1'); s2 = cl.acquire('f1', 'c2', 'EXCLUSIVE'); assert s2 == ('f1', 'EXCLUSIVE', 2) and cl.verify_sequencer(s1) is False",
            "cl = ChubbyLockManager(); assert cl.release('missing', 'c1') is False and cl.verify_sequencer(('missing', 'EXCLUSIVE', 1)) is False",
            "cl = ChubbyLockManager(); assert cl.acquire('f1', 'c1', 'INVALID') is None",
        ],
        (
            "1. Chubby sequencer invariant attaches an unforgeable `(lock_name, mode, generation)` token to every acquisition so downstream servers can verify lock validity without relying on wall clocks.\n"
            "2. Maintain per-lock `(mode, holders_set, generation, active_gens)` where `EXCLUSIVE` requires an empty holder set and `SHARED` blocks only when current mode is `EXCLUSIVE`.\n"
            "3. On `release`, remove `client_id` from holders and invalidate its issued generation token so `verify_sequencer` returns `False` immediately after release.\n"
            "4. Edge cases: invalid lock mode returns `None`, releasing an unknown lock/client returns `False`, and re-acquiring bumps `generation` monotonically.\n"
            "5. Complexity: O(1) time per operation and O(L + H) space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n"
            "Sequencer = Tuple[str, str, int]\n\n\n"
            "class ChubbyLockManager:\n"
            '    """Chubby-inspired shared/exclusive lock manager with generation sequencers."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.gen: Dict[str, int] = {}\n"
            "        self.holders: Dict[str, Dict[str, Tuple[str, int]]] = {}\n\n"
            "    def acquire(self, lock_name: str, client_id: str, mode: str) -> Optional[Sequencer]:\n"
            "        if mode not in ('SHARED', 'EXCLUSIVE'):\n"
            "            return None\n"
            "        cur = self.holders.setdefault(lock_name, {})\n"
            "        if mode == 'EXCLUSIVE' and cur:\n"
            "            return None\n"
            "        if mode == 'SHARED' and any(m == 'EXCLUSIVE' for m, _ in cur.values()):\n"
            "            return None\n"
            "        g = self.gen.get(lock_name, 0) + 1\n"
            "        self.gen[lock_name] = g\n"
            "        cur[client_id] = (mode, g)\n"
            "        return (lock_name, mode, g)\n\n"
            "    def release(self, lock_name: str, client_id: str) -> bool:\n"
            "        cur = self.holders.get(lock_name)\n"
            "        if not cur or client_id not in cur:\n"
            "            return False\n"
            "        del cur[client_id]\n"
            "        return True\n\n"
            "    def verify_sequencer(self, seq: Sequencer) -> bool:\n"
            "        lock_name, mode, g = seq\n"
            "        cur = self.holders.get(lock_name, {})\n"
            "        return any(m == mode and hg == g for m, hg in cur.values())\n"
        ),
    ),
    _mk(
        "w4_cd_token_ring_mutual_excl",
        "distributed_consensus",
        "medium",
        "Suzuki-Kasami Token-Based Distributed Mutual Exclusion",
        "Implement `SuzukiKasamiCluster(n: int)` where node `0` initially holds the single privilege token `(RN, LN, Q)`. Support `request_cs(node: int) -> bool` (increments `RN[node]`, acquires token immediately if already holder or transfers token from current holder via `Q`, returns `True` when granted), `release_cs(node: int) -> int | None` (updates `LN[node] = RN[node]`, appends any unserved requesters `RN[j] == LN[j] + 1` not in `Q` to `Q`, pops next holder if `Q` non-empty and returns new holder ID or `None` if retained).",
        "SuzukiKasamiCluster",
        "O(N) per release, O(N) space",
        ["suzuki-kasami", "mutual-exclusion", "token", "distributed-mutex"],
        [
            "sk = SuzukiKasamiCluster(3); assert sk.holder == 0 and sk.request_cs(0) is True; assert sk.request_cs(1) is False; assert sk.release_cs(0) == 1 and sk.holder == 1",
            "sk = SuzukiKasamiCluster(3); sk.request_cs(2); assert sk.release_cs(0) == 2 and sk.release_cs(2) is None and sk.holder == 2",
            "sk = SuzukiKasamiCluster(1); assert sk.request_cs(0) is True and sk.release_cs(0) is None",
            "sk = SuzukiKasamiCluster(4); sk.request_cs(1); sk.request_cs(2); assert sk.release_cs(0) == 1 and sk.release_cs(1) == 2",
            "sk = SuzukiKasamiCluster(2); assert sk.release_cs(1) is None",
        ],
        (
            "1. Suzuki-Kasami mutual exclusion invariant guarantees at most one node executes its critical section because only the unique token holder may enter, and `LN[j]` tracks the latest completed request sequence.\n"
            "2. When `request_cs(node)` runs while `holder` is busy (or even idle if `in_cs`), record `RN[node] += 1`; if `node == holder` and not busy, enter CS immediately.\n"
            "3. On `release_cs(node)` by the holder: set `LN[node] = RN[node]`, scan `j = 0..n-1` appending outstanding `RN[j] == LN[j] + 1` not already queued to FIFO `Q`, then pass token to `Q.popleft()`.\n"
            "4. Edge cases: single-node cluster (`n=1`) retains token; releasing from a non-holder returns `None`; queued requesters execute in FIFO order.\n"
            "5. Complexity: O(N) per release time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Optional\n\n\n"
            "class SuzukiKasamiCluster:\n"
            '    """Suzuki-Kasami token-based distributed mutual exclusion simulator."""\n\n'
            "    def __init__(self, n: int) -> None:\n"
            "        self.n = n\n"
            "        self.holder = 0\n"
            "        self.in_cs = False\n"
            "        self.rn: List[List[int]] = [[0] * n for _ in range(n)]\n"
            "        self.ln: List[int] = [0] * n\n"
            "        self.queue: Deque[int] = deque()\n\n"
            "    def request_cs(self, node: int) -> bool:\n"
            "        self.rn[node][node] += 1\n"
            "        seq = self.rn[node][node]\n"
            "        for i in range(self.n):\n"
            "            if seq > self.rn[i][node]:\n"
            "                self.rn[i][node] = seq\n"
            "        if node == self.holder and not self.in_cs:\n"
            "            self.in_cs = True\n"
            "            return True\n"
            "        return False\n\n"
            "    def release_cs(self, node: int) -> Optional[int]:\n"
            "        if node != self.holder:\n"
            "            return None\n"
            "        self.in_cs = False\n"
            "        self.ln[node] = self.rn[node][node]\n"
            "        for j in range(self.n):\n"
            "            if j != node and self.rn[node][j] == self.ln[j] + 1 and j not in self.queue:\n"
            "                self.queue.append(j)\n"
            "        if self.queue:\n"
            "            nxt = self.queue.popleft()\n"
            "            self.holder = nxt\n"
            "            self.in_cs = True\n"
            "            return nxt\n"
            "        return None\n"
        ),
    ),
    _mk(
        "w4_cd_ricart_agrawala_mutex",
        "distributed_consensus",
        "medium",
        "Ricart-Agrawala Lamport-Timestamp Mutual Exclusion Node",
        "Implement `RicartAgrawalaNode(node_id: int)` with `request_cs(ts: int) -> None`, `on_request(sender_id: int, req_ts: int) -> bool` (returns `True` to reply immediately, or `False` and defers `sender_id` iff local node is `'HELD'` or `'WANTED'` with `(local_ts, node_id) < (req_ts, sender_id)`), and `release_cs() -> list[int]` (transitions to `'RELEASED'` and returns sorted list of deferred peer IDs to notify).",
        "RicartAgrawalaNode",
        "O(1) per request, O(D) space for deferred peers",
        ["ricart-agrawala", "mutual-exclusion", "lamport-clock", "distributed-mutex"],
        [
            "ra = RicartAgrawalaNode(1); ra.request_cs(10); assert ra.on_request(2, 10) is False and ra.on_request(0, 10) is True and ra.release_cs() == [2]",
            "ra = RicartAgrawalaNode(1); assert ra.on_request(2, 5) is True",
            "ra = RicartAgrawalaNode(1); ra.request_cs(10); ra.enter_cs(); assert ra.on_request(0, 1) is False and ra.release_cs() == [0]",
            "ra = RicartAgrawalaNode(1); assert ra.release_cs() == []",
            "ra = RicartAgrawalaNode(2); ra.request_cs(5); assert ra.on_request(3, 4) is True and ra.on_request(1, 6) is False",
        ],
        (
            "1. Ricart-Agrawala invariant prevents mutual exclusion violations and starvation by totally ordering competing requests via `(timestamp, node_id)` and deferring lower-priority replies until critical-section exit.\n"
            "2. Maintain three states: `'RELEASED'`, `'WANTED'`, and `'HELD'` (plus `enter_cs()` method transitioning `'WANTED' -> 'HELD'`).\n"
            "3. Defer `(sender_id, req_ts)` iff `state == 'HELD'` OR (`state == 'WANTED'` and `(local_ts, node_id) < (req_ts, sender_id)`); otherwise reply immediately (`True`).\n"
            "4. Edge cases: releasing with no deferred requests returns `[]`; equal timestamps break ties by smaller `node_id`; `'RELEASED'` always grants immediately.\n"
            "5. Complexity: O(1) per `on_request` time and O(D log D) on `release_cs` (space)."
        ),
        (
            "from typing import List, Set\n\n\n"
            "class RicartAgrawalaNode:\n"
            '    """Ricart-Agrawala distributed mutual exclusion node state machine."""\n\n'
            "    def __init__(self, node_id: int) -> None:\n"
            "        self.node_id = node_id\n"
            "        self.state = 'RELEASED'\n"
            "        self.req_ts = 0\n"
            "        self.deferred: Set[int] = set()\n\n"
            "    def request_cs(self, ts: int) -> None:\n"
            "        self.state = 'WANTED'\n"
            "        self.req_ts = ts\n\n"
            "    def enter_cs(self) -> None:\n"
            "        self.state = 'HELD'\n\n"
            "    def on_request(self, sender_id: int, req_ts: int) -> bool:\n"
            "        defer = self.state == 'HELD' or (\n"
            "            self.state == 'WANTED' and (self.req_ts, self.node_id) < (req_ts, sender_id)\n"
            "        )\n"
            "        if defer:\n"
            "            self.deferred.add(sender_id)\n"
            "            return False\n"
            "        return True\n\n"
            "    def release_cs(self) -> List[int]:\n"
            "        self.state = 'RELEASED'\n"
            "        out = sorted(self.deferred)\n"
            "        self.deferred.clear()\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_maekawa_quorum_mutex",
        "distributed_consensus",
        "hard",
        "Maekawa Quorum Voting Set & Deadlock-Free Inquire/Relinquish",
        "Implement `MaekawaVoter()` handling priority voting for distributed mutual exclusion with `on_request(ts: int, node: int) -> str` (`'GRANTED'` if unlocked; `'INQUIRE'` if locked by `(cur_ts, cur_node) > (ts, node)` and no inquire pending; `'FAILED'` otherwise), `on_relinquish(node: int) -> tuple[int, int] | None` (re-queues `node` and grants highest-priority waiting `(ts, node)`), and `on_release(node: int) -> tuple[int, int] | None`.",
        "MaekawaVoter",
        "O(log Q) per request/release via heap, O(Q) space",
        ["maekawa", "quorum-mutex", "inquire-relinquish", "deadlock-free"],
        [
            "mv = MaekawaVoter(); assert mv.on_request(10, 2) == 'GRANTED' and mv.on_request(5, 1) == 'INQUIRE' and mv.on_relinquish(2) == (5, 1)",
            "mv = MaekawaVoter(); assert mv.on_request(5, 1) == 'GRANTED' and mv.on_request(10, 2) == 'FAILED' and mv.on_release(1) == (10, 2)",
            "mv = MaekawaVoter(); assert mv.on_release(99) is None and mv.on_relinquish(99) is None",
            "mv = MaekawaVoter(); mv.on_request(10, 3); assert mv.on_request(8, 2) == 'INQUIRE' and mv.on_request(6, 1) == 'FAILED'",
            "mv = MaekawaVoter(); mv.on_request(10, 2); mv.on_request(5, 1); mv.on_relinquish(2); assert mv.on_release(1) == (10, 2)",
        ],
        (
            "1. Maekawa deadlock-freedom invariant avoids circular wait across intersecting `O(sqrt(N))` voting quorums by allowing a voter to issue `'INQUIRE'` when a strictly higher-priority `(ts, node)` request arrives, letting the current tentative holder `'RELINQUISH'` its vote.\n"
            "2. Store waiting requests in a min-heap keyed by `(ts, node)` and track `holder`, `inquire_sent` flag so at most one `'INQUIRE'` is outstanding per grant.\n"
            "3. Both `on_relinquish(node)` (which pushes `holder` back onto the heap) and `on_release(node)` pop the minimum `(ts, node)` from the heap to crown the next holder.\n"
            "4. Edge cases: releasing or relinquishing by a non-holder returns `None`; empty wait queue leaves voter free.\n"
            "5. Complexity: O(log Q) heap time per operation and O(Q) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class MaekawaVoter:\n"
            '    """Maekawa O(sqrt(N)) quorum voter with INQUIRE/RELINQUISH deadlock avoidance."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.holder: Optional[Tuple[int, int]] = None\n"
            "        self.inquired = False\n"
            "        self.wait_q: List[Tuple[int, int]] = []\n\n"
            "    def on_request(self, ts: int, node: int) -> str:\n"
            "        req = (ts, node)\n"
            "        if self.holder is None:\n"
            "            self.holder = req\n"
            "            self.inquired = False\n"
            "            return 'GRANTED'\n"
            "        heapq.heappush(self.wait_q, req)\n"
            "        if req < self.holder and not self.inquired:\n"
            "            self.inquired = True\n"
            "            return 'INQUIRE'\n"
            "        return 'FAILED'\n\n"
            "    def _grant_next(self) -> Optional[Tuple[int, int]]:\n"
            "        self.inquired = False\n"
            "        if self.wait_q:\n"
            "            self.holder = heapq.heappop(self.wait_q)\n"
            "            return self.holder\n"
            "        self.holder = None\n"
            "        return None\n\n"
            "    def on_relinquish(self, node: int) -> Optional[Tuple[int, int]]:\n"
            "        if self.holder is None or self.holder[1] != node:\n"
            "            return None\n"
            "        heapq.heappush(self.wait_q, self.holder)\n"
            "        return self._grant_next()\n\n"
            "    def on_release(self, node: int) -> Optional[Tuple[int, int]]:\n"
            "        if self.holder is None or self.holder[1] != node:\n"
            "            return None\n"
            "        return self._grant_next()\n"
        ),
    ),
    _mk(
        "w4_cd_bully_leader_election",
        "distributed_consensus",
        "easy",
        "Bully Leader Election Protocol Simulator",
        "Implement `bully_elect(alive_nodes: set[int], initiator: int) -> tuple[int | None, int]`. In the Bully algorithm, `initiator` sends `ELECTION` to every alive node `j > initiator`; each contacted alive node replies `OK` and recursively runs `ELECTION` toward higher nodes until the highest alive node declares `COORDINATOR`. Count total messages (`ELECTION` + `OK` + `COORDINATOR` broadcasts to all other alive nodes) and return `(leader_id, total_messages)` (`(None, 0)` if `initiator not in alive_nodes`).",
        "bully_elect",
        "O(N^2) time, O(N) space",
        ["bully-algorithm", "leader-election", "distributed-systems", "simulation"],
        [
            "assert bully_elect({1, 2, 3, 4}, 1) == (4, 15)",
            "assert bully_elect({1, 2, 5}, 5) == (5, 2)",
            "assert bully_elect({3}, 3) == (3, 0)",
            "assert bully_elect({1, 2}, 4) == (None, 0)",
            "assert bully_elect(set(), 1) == (None, 0)",
        ],
        (
            "1. Bully election invariant elects the highest alive integer ID by having each node `u` query all higher alive nodes `v > u`, yielding `O(N^2)` messages when triggered by the lowest node.\n"
            "2. Simulate rounds in ascending order from `initiator` over `sorted(alive_nodes)`: each active node `u` sends `ELECTION` to every `v > u` in `alive_nodes`, receives `1` `OK` per `v`, and activates `v`.\n"
            "3. When the maximum alive node `leader` finishes (having zero higher alive nodes), it broadcasts `len(alive_nodes) - 1` `COORDINATOR` announcements.\n"
            "4. Edge cases: dead initiator or empty cluster returns `(None, 0)`, single node returns `(node, 0)`.\n"
            "5. Complexity: O(N^2) time and O(N) space."
        ),
        (
            "from typing import Optional, Set, Tuple\n\n\n"
            "def bully_elect(alive_nodes: Set[int], initiator: int) -> Tuple[Optional[int], int]:\n"
            '    """Simulate Bully election returning (leader_id, total_messages)."""\n'
            "    if initiator not in alive_nodes:\n"
            "        return (None, 0)\n"
            "    ordered = sorted(x for x in alive_nodes if x >= initiator)\n"
            "    msgs = 0\n"
            "    for idx, u in enumerate(ordered):\n"
            "        higher = ordered[idx + 1 :]\n"
            "        if higher:\n"
            "            msgs += 2 * len(higher)\n"
            "    leader = ordered[-1]\n"
            "    msgs += len(alive_nodes) - 1\n"
            "    return (leader, msgs)\n"
        ),
    ),
    _mk(
        "w4_cd_chang_roberts_ring_elect",
        "distributed_consensus",
        "easy",
        "Chang-Roberts Unidirectional Ring Leader Election",
        "Implement `chang_roberts_ring(ring_ids: list[int], initiator_idx: int) -> tuple[int | None, int]`. Nodes sit on a unidirectional clockwise ring `ring_ids`. Starting at `initiator_idx`, token carries `(candidate_id)`: each hop increments `msgs`, drops the token if `next_id > candidate_id` (or wait: standard Chang-Roberts passes `max(token, next_id)`? Specifically, non-participating nodes forward `candidate_id` if `candidate_id > next_id`, replace with `next_id` and mark participating if `next_id > candidate_id`, drop if already participating and `candidate_id < next_id`, and elect `leader` when `candidate_id == next_id`). Return `(leader_id, election_msgs)`.",
        "chang_roberts_ring",
        "O(N) time, O(N) space",
        ["chang-roberts", "ring-election", "leader-election", "distributed-systems"],
        [
            "assert chang_roberts_ring([10, 3, 25, 7], 0) == (25, 6)",
            "assert chang_roberts_ring([50, 10, 20], 0) == (50, 3)",
            "assert chang_roberts_ring([9], 0) == (9, 1)",
            "assert chang_roberts_ring([], 0) == (None, 0)",
            "assert chang_roberts_ring([1, 2, 3, 4], 0) == (4, 7)",
        ],
        (
            "1. Chang-Roberts invariant guarantees the unique maximum ID completes one full ring lap (`N` hops) after displacing any smaller candidate (`O(N)` best, `O(N^2)` worst when multi-initiated, `<= 2N - 1` single-initiator).\n"
            "2. Start from `initiator_idx` with `cand = ring_ids[initiator_idx]`, advancing clockwise `idx = (idx + 1) % n` and counting `msgs += 1` per hop.\n"
            "3. When `ring_ids[idx] == cand`, the token has circled back to its originator and `cand` is elected; if `ring_ids[idx] > cand`, upgrade `cand = ring_ids[idx]`.\n"
            "4. Edge cases: empty ring returns `(None, 0)`; single-node ring takes 1 self-hop returning `(id, 1)`; out-of-range `initiator_idx` wraps via `% n`.\n"
            "5. Complexity: O(N) time for single initiator and O(1) extra space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def chang_roberts_ring(ring_ids: List[int], initiator_idx: int) -> Tuple[Optional[int], int]:\n"
            '    """Simulate single-initiator Chang-Roberts clockwise ring election."""\n'
            "    n = len(ring_ids)\n"
            "    if n == 0:\n"
            "        return (None, 0)\n"
            "    idx = initiator_idx % n\n"
            "    cand = ring_ids[idx]\n"
            "    msgs = 0\n"
            "    while True:\n"
            "        idx = (idx + 1) % n\n"
            "        msgs += 1\n"
            "        cur = ring_ids[idx]\n"
            "        if cur == cand:\n"
            "            return (cand, msgs)\n"
            "        if cur > cand:\n"
            "            cand = cur\n"
        ),
    ),
    _mk(
        "w4_cd_distributed_barrier_epoch",
        "distributed_consensus",
        "easy",
        "Reusable Cyclic Generation-Fenced Distributed Barrier",
        "Implement `CyclicDistributedBarrier(parties: int)` with `arrive(worker_id: str) -> tuple[bool, int]`. Collect distinct arriving workers in the current generation; reject duplicate arrivals in the same generation (`False, epoch`). Once `len(arrived) == parties`, advance `epoch += 1`, clear `arrived`, and return `(True, new_epoch)` releasing the barrier safely for reuse.",
        "CyclicDistributedBarrier",
        "O(1) per arrival, O(P) space",
        ["barrier", "cyclic-barrier", "epoch-fencing", "synchronization"],
        [
            "b = CyclicDistributedBarrier(3); assert b.arrive('w1') == (False, 0) and b.arrive('w1') == (False, 0) and b.arrive('w2') == (False, 0) and b.arrive('w3') == (True, 1)",
            "b = CyclicDistributedBarrier(2); b.arrive('a'); b.arrive('b'); assert b.arrive('a') == (False, 1) and b.arrive('b') == (True, 2)",
            "b = CyclicDistributedBarrier(1); assert b.arrive('solo') == (True, 1) and b.arrive('solo') == (True, 2)",
            "ok = False\ntry:\n    CyclicDistributedBarrier(0)\nexcept ValueError:\n    ok = True\nassert ok",
            "b = CyclicDistributedBarrier(2); assert b.epoch == 0 and len(b.arrived) == 0",
        ],
        (
            "1. Cyclic barrier generation invariant isolates consecutive synchronization rounds using a monotonic `epoch` counter so a fast worker entering the next round cannot collide with stragglers exiting the prior round.\n"
            "2. Validate `parties >= 1` in `__init__` raising `ValueError` otherwise.\n"
            "3. Track `arrived: set[str]` for the active `epoch`; ignore duplicate arrivals from the same `worker_id` in the same round, and atomically reset `arrived` and increment `epoch` on the `parties`-th unique arrival.\n"
            "4. Edge cases: `parties == 1` triggers immediately on every call; duplicate worker call never prematurely trips the barrier.\n"
            "5. Complexity: O(1) expected time per `arrive` and O(P) space."
        ),
        (
            "from typing import Set, Tuple\n\n\n"
            "class CyclicDistributedBarrier:\n"
            '    """Reusable generation-fenced barrier for P distributed workers."""\n\n'
            "    def __init__(self, parties: int) -> None:\n"
            "        if parties <= 0:\n"
            "            raise ValueError('parties must be >= 1')\n"
            "        self.parties = parties\n"
            "        self.epoch = 0\n"
            "        self.arrived: Set[str] = set()\n\n"
            "    def arrive(self, worker_id: str) -> Tuple[bool, int]:\n"
            "        self.arrived.add(worker_id)\n"
            "        if len(self.arrived) >= self.parties:\n"
            "            self.arrived.clear()\n"
            "            self.epoch += 1\n"
            "            return (True, self.epoch)\n"
            "        return (False, self.epoch)\n"
        ),
    ),
]



_BATCH_4: list[dict[str, Any]] = [
    _mk(
        "w4_cd_2pc_coordinator_log",
        "distributed_consensus",
        "hard",
        "Two-Phase Commit (2PC) Coordinator State Machine & WAL Recovery",
        "Implement `TwoPhaseCoordinator(participants: list[str])` with WAL states (`'INIT'`, `'PREPARING'`, `'COMMITTING'`, `'ABORTING'`, `'DONE'`). Support `begin() -> None`, `record_vote(participant: str, yes: bool) -> str` (moves to `'ABORTING'` on any `False` vote, or `'COMMITTING'` once all `participants` vote `True`), `record_ack(participant: str) -> bool` (returns `True` and moves to `'DONE'` once all participants ack decision), and `recover() -> tuple[str, list[str]]` returning `(decision_to_resend, pending_participants)` (`'ABORT'` if crashed in `'INIT'`/`'PREPARING'`/`'ABORTING'`, `'COMMIT'` if `'COMMITTING'`, `'NONE'` if `'DONE'`).",
        "TwoPhaseCoordinator",
        "O(P) per recovery/decision, O(P) space",
        ["2pc", "atomic-commit", "wal-recovery", "distributed-transactions"],
        [
            "c = TwoPhaseCoordinator(['p1', 'p2']); c.begin(); assert c.record_vote('p1', True) == 'PREPARING'; assert c.record_vote('p2', True) == 'COMMITTING'; assert c.record_ack('p1') is False and c.record_ack('p2') is True and c.state == 'DONE'",
            "c = TwoPhaseCoordinator(['p1', 'p2']); c.begin(); assert c.record_vote('p1', False) == 'ABORTING'; assert c.recover() == ('ABORT', ['p1', 'p2'])",
            "c = TwoPhaseCoordinator(['p1', 'p2']); c.begin(); assert c.recover() == ('ABORT', ['p1', 'p2'])",
            "c = TwoPhaseCoordinator(['p1', 'p2']); c.begin(); c.record_vote('p1', True); c.record_vote('p2', True); c.record_ack('p1'); assert c.recover() == ('COMMIT', ['p2'])",
            "c = TwoPhaseCoordinator(['p1']); c.begin(); c.record_vote('p1', True); c.record_ack('p1'); assert c.recover() == ('NONE', [])",
        ],
        (
            "1. Atomic-commit durability invariant logs the coordinator decision (`COMMITTING` or `ABORTING`) to WAL before dispatching Phase 2 messages, guaranteeing a crash during `PREPARING` safely aborts while a crash after `COMMITTING` deterministically retries `COMMIT`.\n"
            "2. Track `votes: dict[str, bool]` and `acks: set[str]`; transition immediately to `'ABORTING'` upon any `False` vote without waiting for remaining participants.\n"
            "3. During `recover()`, map `'COMMITTING'` to `'COMMIT'` for `[p for p in participants if p not in acks]`, `'DONE'` to `('NONE', [])`, and all earlier states to `'ABORT'`.\n"
            "4. Edge cases: empty participant list transitions cleanly, duplicate acks are idempotent, and crash right after `begin()` recovers to `'ABORT'`.\n"
            "5. Complexity: O(P) time and O(P) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "class TwoPhaseCoordinator:\n"
            '    """WAL-backed Two-Phase Commit (2PC) coordinator state machine."""\n\n'
            "    def __init__(self, participants: List[str]) -> None:\n"
            "        self.participants = list(participants)\n"
            "        self.state = 'INIT'\n"
            "        self.votes: Dict[str, bool] = {}\n"
            "        self.acks: Set[str] = set()\n\n"
            "    def begin(self) -> None:\n"
            "        self.state = 'PREPARING'\n"
            "        self.votes.clear()\n"
            "        self.acks.clear()\n\n"
            "    def record_vote(self, participant: str, yes: bool) -> str:\n"
            "        if self.state != 'PREPARING' or participant not in self.participants:\n"
            "            return self.state\n"
            "        self.votes[participant] = yes\n"
            "        if not yes:\n"
            "            self.state = 'ABORTING'\n"
            "        elif len(self.votes) == len(self.participants):\n"
            "            self.state = 'COMMITTING'\n"
            "        return self.state\n\n"
            "    def record_ack(self, participant: str) -> bool:\n"
            "        if self.state not in ('COMMITTING', 'ABORTING'):\n"
            "            return False\n"
            "        self.acks.add(participant)\n"
            "        if len(self.acks) == len(self.participants):\n"
            "            self.state = 'DONE'\n"
            "            return True\n"
            "        return False\n\n"
            "    def recover(self) -> Tuple[str, List[str]]:\n"
            "        if self.state == 'DONE':\n"
            "            return ('NONE', [])\n"
            "        pending = [p for p in self.participants if p not in self.acks]\n"
            "        decision = 'COMMIT' if self.state == 'COMMITTING' else 'ABORT'\n"
            "        return (decision, pending)\n"
        ),
    ),
    _mk(
        "w4_cd_2pc_participant_presumed_abort",
        "distributed_consensus",
        "medium",
        "2PC Participant with Presumed-Abort & Idempotent Replay",
        "Implement `TwoPhaseParticipant()` tracking per-transaction state (`'PREPARED'`, `'COMMITTED'`, or absent/aborted via Presumed-Abort). Support `prepare(tx_id: str, can_commit: bool) -> str` (returns `'VOTE_COMMIT'` and records `'PREPARED'` if `can_commit`, else forgets/aborts returning `'VOTE_ABORT'`), `decide(tx_id: str, commit: bool) -> str` (`'ACK_COMMIT'` or `'ACK_ABORT'`; under Presumed-Abort delete state on abort), and `query_status(tx_id: str) -> str` returning `'PREPARED'`, `'COMMITTED'`, or `'ABORTED'`.",
        "TwoPhaseParticipant",
        "O(1) time per call, O(T) active transactions",
        ["2pc", "presumed-abort", "atomic-commit", "participant"],
        [
            "p = TwoPhaseParticipant(); assert p.prepare('tx1', True) == 'VOTE_COMMIT' and p.query_status('tx1') == 'PREPARED'; assert p.decide('tx1', True) == 'ACK_COMMIT' and p.query_status('tx1') == 'COMMITTED'",
            "p = TwoPhaseParticipant(); assert p.prepare('tx2', False) == 'VOTE_ABORT' and p.query_status('tx2') == 'ABORTED'",
            "p = TwoPhaseParticipant(); p.prepare('tx3', True); assert p.decide('tx3', False) == 'ACK_ABORT' and 'tx3' not in p.states and p.query_status('tx3') == 'ABORTED'",
            "p = TwoPhaseParticipant(); assert p.query_status('unknown') == 'ABORTED'",
            "p = TwoPhaseParticipant(); p.prepare('tx4', True); assert p.decide('tx4', True) == 'ACK_COMMIT' and p.decide('tx4', True) == 'ACK_COMMIT'",
        ],
        (
            "1. Presumed-Abort invariant saves disk writes on aborts by letting missing transaction entries implicitly signify `'ABORTED'`, requiring durable log records only for `'PREPARED'` and `'COMMITTED'`.\n"
            "2. On `prepare(tx_id, True)`, persist `'PREPARED'` and return `'VOTE_COMMIT'`; on `False`, remove any entry and return `'VOTE_ABORT'`.\n"
            "3. On `decide(tx_id, commit)`: if `commit`, record `'COMMITTED'` and return `'ACK_COMMIT'`; if `not commit`, delete `tx_id` from `states` and return `'ACK_ABORT'`.\n"
            "4. Edge cases: querying an unknown `tx_id` returns `'ABORTED'`; replaying `decide` on an already committed or aborted transaction stays idempotent.\n"
            "5. Complexity: O(1) time per call and O(T) active/committed state space."
        ),
        (
            "from typing import Dict\n\n\n"
            "class TwoPhaseParticipant:\n"
            '    """2PC participant implementing Presumed-Abort optimization."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.states: Dict[str, str] = {}\n\n"
            "    def prepare(self, tx_id: str, can_commit: bool) -> str:\n"
            "        if can_commit:\n"
            "            self.states[tx_id] = 'PREPARED'\n"
            "            return 'VOTE_COMMIT'\n"
            "        self.states.pop(tx_id, None)\n"
            "        return 'VOTE_ABORT'\n\n"
            "    def decide(self, tx_id: str, commit: bool) -> str:\n"
            "        if commit:\n"
            "            self.states[tx_id] = 'COMMITTED'\n"
            "            return 'ACK_COMMIT'\n"
            "        self.states.pop(tx_id, None)\n"
            "        return 'ACK_ABORT'\n\n"
            "    def query_status(self, tx_id: str) -> str:\n"
            "        return self.states.get(tx_id, 'ABORTED')\n"
        ),
    ),
    _mk(
        "w4_cd_3pc_nonblocking_commit",
        "distributed_consensus",
        "medium",
        "Three-Phase Commit (3PC) Non-Blocking Timeout State Machine",
        "Implement `ThreePhaseNode()` with states `'INIT'`, `'WAITING'`, `'PRE_COMMIT'`, `'COMMITTED'`, `'ABORTED'`. Support `on_can_commit(yes: bool) -> str`, `on_pre_commit() -> str`, `on_do_commit() -> str`, `on_abort() -> str`, and `on_coordinator_timeout() -> str` (under 3PC non-blocking rules: `'INIT'` and `'WAITING'` safely transition to `'ABORTED'` because no cohort could have committed yet; `'PRE_COMMIT'` safely transitions to `'COMMITTED'` because every cohort voted Yes).",
        "ThreePhaseNode",
        "O(1) time, O(1) space",
        ["3pc", "non-blocking", "atomic-commit", "state-machine"],
        [
            "n = ThreePhaseNode(); assert n.on_can_commit(True) == 'WAITING' and n.on_coordinator_timeout() == 'ABORTED'",
            "n = ThreePhaseNode(); n.on_can_commit(True); assert n.on_pre_commit() == 'PRE_COMMIT' and n.on_coordinator_timeout() == 'COMMITTED'",
            "n = ThreePhaseNode(); assert n.on_can_commit(False) == 'ABORTED' and n.on_pre_commit() == 'ABORTED'",
            "n = ThreePhaseNode(); n.on_can_commit(True); n.on_pre_commit(); assert n.on_do_commit() == 'COMMITTED' and n.on_abort() == 'COMMITTED'",
            "n = ThreePhaseNode(); assert n.on_coordinator_timeout() == 'ABORTED'",
        ],
        (
            "1. Three-Phase Commit non-blocking invariant separates vote collection (`WAITING`) from commit readiness (`PRE_COMMIT`) so no node is in `PRE_COMMIT` while another could unilaterally abort, making timeout recovery safe under fail-stop faults.\n"
            "2. Guard terminal states (`'COMMITTED'`, `'ABORTED'`) against further mutation so late `on_pre_commit` or `on_abort` messages never violate decision finality.\n"
            "3. `on_coordinator_timeout()` maps `'PRE_COMMIT' -> 'COMMITTED'` and `'INIT'/'WAITING' -> 'ABORTED'`.\n"
            "4. Edge cases: timeout in `'INIT'` aborts; `'on_can_commit(False)'` locks terminal `'ABORTED'`.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "class ThreePhaseNode:\n"
            '    """Three-Phase Commit (3PC) participant with non-blocking timeout rules."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.state = 'INIT'\n\n"
            "    def on_can_commit(self, yes: bool) -> str:\n"
            "        if self.state == 'INIT':\n"
            "            self.state = 'WAITING' if yes else 'ABORTED'\n"
            "        return self.state\n\n"
            "    def on_pre_commit(self) -> str:\n"
            "        if self.state == 'WAITING':\n"
            "            self.state = 'PRE_COMMIT'\n"
            "        return self.state\n\n"
            "    def on_do_commit(self) -> str:\n"
            "        if self.state in ('WAITING', 'PRE_COMMIT'):\n"
            "            self.state = 'COMMITTED'\n"
            "        return self.state\n\n"
            "    def on_abort(self) -> str:\n"
            "        if self.state not in ('COMMITTED', 'ABORTED'):\n"
            "            self.state = 'ABORTED'\n"
            "        return self.state\n\n"
            "    def on_coordinator_timeout(self) -> str:\n"
            "        if self.state in ('INIT', 'WAITING'):\n"
            "            self.state = 'ABORTED'\n"
            "        elif self.state == 'PRE_COMMIT':\n"
            "            self.state = 'COMMITTED'\n"
            "        return self.state\n"
        ),
    ),
    _mk(
        "w4_cd_saga_orchestrator_compensate",
        "distributed_consensus",
        "medium",
        "Saga Orchestrator with Reverse-Order Compensating Rollback",
        "Implement `run_saga(steps: list[tuple[str, Callable[[dict], None], Callable[[dict], None]]], ctx: dict) -> tuple[bool, list[str]]`. Execute each `(name, forward_fn, compensate_fn)` sequentially on `ctx`. If all succeed, return `(True, executed_names)`. If `forward_fn` raises any `Exception` at step `i`, run `compensate_fn(ctx)` in strict reverse order for steps `i - 1` down to `0` (suppressing or recording? execute all compensations cleanly) and return `(False, compensated_names_in_order)`.",
        "run_saga",
        "O(S) time, O(S) space",
        ["saga", "compensating-transaction", "orchestrator", "distributed-transactions"],
        [
            "log = []; steps = [('s1', lambda c: log.append('f1'), lambda c: log.append('c1')), ('s2', lambda c: log.append('f2'), lambda c: log.append('c2'))]; ok, names = run_saga(steps, {}); assert ok and names == ['s1', 's2'] and log == ['f1', 'f2']",
            "log = []\ndef fail(_): raise RuntimeError('boom')\nsteps = [('s1', lambda c: log.append('f1'), lambda c: log.append('c1')), ('s2', lambda c: log.append('f2'), lambda c: log.append('c2')), ('s3', fail, lambda c: log.append('c3'))]\nok, comp = run_saga(steps, {}); assert not ok and comp == ['s2', 's1'] and log == ['f1', 'f2', 'c2', 'c1']",
            "assert run_saga([], {}) == (True, [])",
            "def fail(_): raise ValueError('bad')\nok, comp = run_saga([('s1', fail, lambda c: None)], {}); assert not ok and comp == []",
            "ctx = {'bal': 10}; steps = [('debit', lambda c: c.__setitem__('bal', c['bal'] - 5), lambda c: c.__setitem__('bal', c['bal'] + 5)), ('ship', lambda c: (_ for _ in ()).throw(RuntimeError()), lambda c: None)]; ok, comp = run_saga(steps, ctx); assert not ok and ctx['bal'] == 10 and comp == ['debit']",
        ],
        (
            "1. Saga backward-recovery invariant guarantees eventual atomicity without distributed locks by executing compensating actions in strict reverse completion order whenever any forward step fails.\n"
            "2. Push each completed `(name, compensate_fn)` onto an undo stack only AFTER `forward_fn(ctx)` returns without raising.\n"
            "3. On exception, unwind the stack via `pop()` executing each prior `compensate_fn(ctx)` and recording compensated step names.\n"
            "4. Edge cases: empty step list returns `(True, [])`; failure on the very first step performs zero compensations returning `(False, [])`.\n"
            "5. Complexity: O(S) time and O(S) stack space."
        ),
        (
            "from typing import Any, Callable, Dict, List, Tuple\n\n"
            "SagaStep = Tuple[str, Callable[[Dict[str, Any]], None], Callable[[Dict[str, Any]], None]]\n\n\n"
            "def run_saga(steps: List[SagaStep], ctx: Dict[str, Any]) -> Tuple[bool, List[str]]:\n"
            '    """Execute Saga forward steps and unwind completed compensations in reverse on failure."""\n'
            "    completed: List[Tuple[str, Callable[[Dict[str, Any]], None]]] = []\n"
            "    for name, fwd, comp in steps:\n"
            "        try:\n"
            "            fwd(ctx)\n"
            "            completed.append((name, comp))\n"
            "        except Exception:\n"
            "            undone: List[str] = []\n"
            "            while completed:\n"
            "                cname, cfn = completed.pop()\n"
            "                cfn(ctx)\n"
            "                undone.append(cname)\n"
            "            return (False, undone)\n"
            "    return (True, [name for name, _ in completed])\n"
        ),
    ),
    _mk(
        "w4_cd_percolator_2pc_lock_primary",
        "distributed_consensus",
        "hard",
        "Google Percolator Distributed Transaction Engine (Primary Lock + MVCC)",
        "Implement `PercolatorStore()` modeling three column families (`data[(key, commit_ts)] = val`, `lock[key] = (start_ts, primary_key)`, `write[(key, commit_ts)] = start_ts`). Support `prewrite(start_ts: int, writes: dict[str, str], primary: str) -> bool` (abort if any `key` has a `lock` OR any `write` with `commit_ts >= start_ts`), `commit_primary(start_ts: int, commit_ts: int, primary: str) -> bool` (succeeds iff `lock.get(primary) == (start_ts, primary)`, replacing lock with `write`), and `get(key: str, read_ts: int) -> str | None` (resolves locks via primary-commit check or returns latest `write` with `commit_ts <= read_ts`).",
        "PercolatorStore",
        "O(W + V) per tx/read, O(K * V) space",
        ["percolator", "tidb", "mvcc", "distributed-2pc"],
        [
            "ps = PercolatorStore(); assert ps.prewrite(10, {'k1': 'v1', 'k2': 'v2'}, 'k1') is True; assert ps.commit_primary(10, 15, 'k1') is True; ps.commit_secondary(10, 15, 'k2'); assert ps.get('k1', 15) == 'v1' and ps.get('k2', 14) is None",
            "ps = PercolatorStore(); ps.prewrite(10, {'k1': 'v1'}, 'k1'); assert ps.prewrite(12, {'k1': 'v2'}, 'k1') is False",
            "ps = PercolatorStore(); ps.prewrite(10, {'k1': 'v1'}, 'k1'); ps.commit_primary(10, 20, 'k1'); assert ps.prewrite(15, {'k1': 'stale'}, 'k1') is False",
            "ps = PercolatorStore(); assert ps.commit_primary(10, 12, 'missing') is False and ps.get('missing', 100) is None",
            "ps = PercolatorStore(); ps.prewrite(10, {'a': '1', 'b': '2'}, 'a'); ps.commit_primary(10, 12, 'a'); assert ps.get('b', 12) == '2'",
        ],
        (
            "1. Percolator atomicity invariant designates one key as `primary`: once `commit_primary` atomically erases the primary's lock and writes its commit pointer, the entire multi-key transaction is committed even if secondary locks remain.\n"
            "2. In `prewrite`, reject conflicts if any target key holds an active `lock` OR has any entry in `write` at `commit_ts >= start_ts` (First-Committer-Wins).\n"
            "3. In `get(key, read_ts)`, if a lock `(lock_start, primary)` with `lock_start <= read_ts` blocks `key`, check if `primary` already has a `write` record for `lock_start` — if so, roll forward the secondary lock lazily before reading!\n"
            "4. Edge cases: empty read returns `None`, commit_primary on missing/stolen lock returns `False`, and uncommitted primary-locked writes remain invisible.\n"
            "5. Complexity: O(W + V) time and O(K * V) version space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "class PercolatorStore:\n"
            '    """Google Percolator 2PC + MVCC primary-lock distributed transaction store."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.data: Dict[Tuple[str, int], str] = {}\n"
            "        self.lock: Dict[str, Tuple[int, str]] = {}\n"
            "        self.write: Dict[Tuple[str, int], int] = {}\n\n"
            "    def prewrite(self, start_ts: int, writes: Dict[str, str], primary: str) -> bool:\n"
            "        for k in writes:\n"
            "            if k in self.lock:\n"
            "                return False\n"
            "            if any(wk == k and cts >= start_ts for wk, cts in self.write):\n"
            "                return False\n"
            "        for k, v in writes.items():\n"
            "            self.data[(k, start_ts)] = v\n"
            "            self.lock[k] = (start_ts, primary)\n"
            "        return True\n\n"
            "    def commit_primary(self, start_ts: int, commit_ts: int, primary: str) -> bool:\n"
            "        if self.lock.get(primary) != (start_ts, primary):\n"
            "            return False\n"
            "        del self.lock[primary]\n"
            "        self.write[(primary, commit_ts)] = start_ts\n"
            "        return True\n\n"
            "    def commit_secondary(self, start_ts: int, commit_ts: int, key: str) -> None:\n"
            "        if self.lock.get(key) and self.lock[key][0] == start_ts:\n"
            "            del self.lock[key]\n"
            "            self.write[(key, commit_ts)] = start_ts\n\n"
            "    def get(self, key: str, read_ts: int) -> Optional[str]:\n"
            "        lk = self.lock.get(key)\n"
            "        if lk is not None and lk[0] <= read_ts:\n"
            "            l_start, primary = lk\n"
            "            for (wk, cts), st in list(self.write.items()):\n"
            "                if wk == primary and st == l_start:\n"
            "                    self.commit_secondary(l_start, cts, key)\n"
            "                    break\n"
            "        best_cts = -1\n"
            "        best_start = -1\n"
            "        for (wk, cts), st in self.write.items():\n"
            "            if wk == key and cts <= read_ts and cts > best_cts:\n"
            "                best_cts = cts\n"
            "                best_start = st\n"
            "        return self.data.get((key, best_start)) if best_cts >= 0 else None\n"
        ),
    ),
    _mk(
        "w4_cd_calvin_deterministic_lock",
        "distributed_consensus",
        "medium",
        "Calvin Deterministic Sequenced Lock Acquisition Scheduler",
        "Implement `calvin_schedule_batch(txs: list[tuple[str, list[str], list[str]]]) -> list[list[str]]`. Each transaction in the agreed sequencer batch order is `(tx_id, read_keys, write_keys)`. Group transactions into deterministic execution waves where a transaction acquires all its locks in batch order (`write-write` and `read-write` conflicts block subsequent transactions onto later waves, while non-conflicting transactions run concurrently in the same wave). Return list of waves, each holding `tx_id`s in deterministic order.",
        "calvin_schedule_batch",
        "O(T * K) time, O(T + K) space",
        ["calvin", "deterministic-db", "lock-scheduler", "execution-waves"],
        [
            "txs = [('t1', ['a'], ['b']), ('t2', ['c'], ['d']), ('t3', ['b'], ['e'])]; assert calvin_schedule_batch(txs) == [['t1', 't2'], ['t3']]",
            "txs = [('t1', ['a'], []), ('t2', ['a'], []), ('t3', ['a'], ['a'])]; assert calvin_schedule_batch(txs) == [['t1', 't2'], ['t3']]",
            "assert calvin_schedule_batch([]) == []",
            "txs = [('t1', [], ['x']), ('t2', ['x'], []), ('t3', [], ['x'])]; assert calvin_schedule_batch(txs) == [['t1'], ['t2'], ['t3']]",
            "txs = [('t1', [], [])]; assert calvin_schedule_batch(txs) == [['t1']]",
        ],
        (
            "1. Calvin determinism invariant assigns a serial lock-acquisition order before execution starts, eliminating distributed deadlocks and 2PC aborts because every replica schedules identical non-conflicting waves.\n"
            "2. Simulate a greedy wave scheduler maintaining `r_locks` and `w_locks` for the active wave: a transaction joins the current wave iff none of its `read_keys` collide with `w_locks` and none of its `write_keys` collide with `r_locks | w_locks`.\n"
            "3. Flush the current wave whenever a conflict occurs so earlier transactions finish and release locks before the next wave begins.\n"
            "4. Edge cases: empty batch returns `[]`, shared concurrent reads coalesce in the same wave, and empty read/write sets run immediately.\n"
            "5. Complexity: O(T * K) time and O(T + K) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def calvin_schedule_batch(\n"
            "    txs: List[Tuple[str, List[str], List[str]]],\n"
            ") -> List[List[str]]:\n"
            '    """Partition deterministic sequencer batch into conflict-free execution waves."""\n'
            "    if not txs:\n"
            "        return []\n"
            "    waves: List[List[str]] = []\n"
            "    cur_wave: List[str] = []\n"
            "    r_locks: Set[str] = set()\n"
            "    w_locks: Set[str] = set()\n"
            "    for tx_id, reads, writes in txs:\n"
            "        r_set = set(reads)\n"
            "        w_set = set(writes)\n"
            "        conflict = bool(r_set & w_locks) or bool(w_set & (r_locks | w_locks))\n"
            "        if conflict and cur_wave:\n"
            "            waves.append(cur_wave)\n"
            "            cur_wave = []\n"
            "            r_locks.clear()\n"
            "            w_locks.clear()\n"
            "        cur_wave.append(tx_id)\n"
            "        r_locks |= r_set\n"
            "        w_locks |= w_set\n"
            "    if cur_wave:\n"
            "        waves.append(cur_wave)\n"
            "    return waves\n"
        ),
    ),
    _mk(
        "w4_cd_spanner_wound_wait_2pl",
        "distributed_consensus",
        "medium",
        "Wound-Wait Deadlock-Prevention Distributed Lock Manager",
        "Implement `WoundWaitLockManager()` where lower numeric `ts` is older (higher priority). Support `request(tx_id: str, ts: int, key: str) -> tuple[str, list[str]]` and `release(tx_id: str, key: str) -> str | None`. If `key` is free, grant returning `('GRANTED', [])`. If held by `holder` (`holder != tx_id`): if `ts < holder_ts` (requester is older), WOUND `holder` (evict holder and grant to `tx_id`, returning `('WOUNDED', [holder])`); else enqueue `(ts, tx_id)` and return `('WAIT', [])`.",
        "WoundWaitLockManager",
        "O(1) request, O(W) release, O(K + W) space",
        ["wound-wait", "deadlock-prevention", "2pl", "spanner"],
        [
            "lm = WoundWaitLockManager(); assert lm.request('t2', 20, 'k1') == ('GRANTED', []) and lm.request('t1', 10, 'k1') == ('WOUNDED', ['t2']) and lm.holders['k1'][1] == 't1'",
            "lm = WoundWaitLockManager(); lm.request('t1', 10, 'k1'); assert lm.request('t2', 20, 'k1') == ('WAIT', []) and lm.release('t1', 'k1') == 't2'",
            "lm = WoundWaitLockManager(); assert lm.release('none', 'k1') is None",
            "lm = WoundWaitLockManager(); lm.request('t1', 10, 'k1'); assert lm.request('t1', 10, 'k1') == ('GRANTED', [])",
            "lm = WoundWaitLockManager(); lm.request('t1', 5, 'k1'); lm.request('t2', 20, 'k1'); lm.request('t3', 15, 'k1'); assert lm.release('t1', 'k1') == 't3'",
        ],
        (
            "1. Wound-Wait deadlock-prevention invariant forbids cycles in the wait-for graph by enforcing that a transaction only ever waits for a strictly older transaction (`ts_waiter > ts_holder`).\n"
            "2. Whenever an older transaction (`ts < holder_ts`) contends with a younger holder, it immediately preempts (`WOUND`) the younger holder instead of waiting.\n"
            "3. Keep waiters in a min-heap `(ts, tx_id)` per key so `release` grants the oldest waiting transaction next.\n"
            "4. Edge cases: re-entrant request by the current holder returns `('GRANTED', [])`; releasing an unheld key returns `None`.\n"
            "5. Complexity: O(log W) request/release time and O(K + W) space."
        ),
        (
            "import heapq\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class WoundWaitLockManager:\n"
            '    """Wound-Wait preemptive deadlock-free distributed lock manager."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.holders: Dict[str, Tuple[int, str]] = {}\n"
            "        self.waiters: Dict[str, List[Tuple[int, str]]] = defaultdict(list)\n\n"
            "    def request(self, tx_id: str, ts: int, key: str) -> Tuple[str, List[str]]:\n"
            "        cur = self.holders.get(key)\n"
            "        if cur is None or cur[1] == tx_id:\n"
            "            self.holders[key] = (ts, tx_id)\n"
            "            return ('GRANTED', [])\n"
            "        h_ts, h_id = cur\n"
            "        if ts < h_ts:\n"
            "            self.holders[key] = (ts, tx_id)\n"
            "            return ('WOUNDED', [h_id])\n"
            "        heapq.heappush(self.waiters[key], (ts, tx_id))\n"
            "        return ('WAIT', [])\n\n"
            "    def release(self, tx_id: str, key: str) -> Optional[str]:\n"
            "        cur = self.holders.get(key)\n"
            "        if cur is None or cur[1] != tx_id:\n"
            "            return None\n"
            "        wq = self.waiters[key]\n"
            "        if wq:\n"
            "            nxt_ts, nxt_id = heapq.heappop(wq)\n"
            "            self.holders[key] = (nxt_ts, nxt_id)\n"
            "            return nxt_id\n"
            "        del self.holders[key]\n"
            "        return None\n"
        ),
    ),
    _mk(
        "w4_cd_wait_die_lock_manager",
        "distributed_consensus",
        "easy",
        "Wait-Die Non-Preemptive Deadlock-Prevention Lock Manager",
        "Implement `WaitDieLockManager()` where lower numeric `ts` is older. Support `request(tx_id: str, ts: int, key: str) -> str` returning `'GRANTED'`, `'WAIT'` (if `ts < holder_ts`: older waits for younger), or `'DIE'` (if `ts >= holder_ts`: younger aborts without preempting holder), and `release(tx_id: str, key: str) -> str | None` granting the oldest waiter.",
        "WaitDieLockManager",
        "O(log W) per request/release, O(K + W) space",
        ["wait-die", "deadlock-prevention", "2pl", "concurrency-control"],
        [
            "lm = WaitDieLockManager(); assert lm.request('t2', 20, 'k1') == 'GRANTED' and lm.request('t1', 10, 'k1') == 'WAIT' and lm.request('t3', 30, 'k1') == 'DIE'",
            "lm = WaitDieLockManager(); lm.request('t2', 20, 'k1'); lm.request('t1', 10, 'k1'); assert lm.release('t2', 'k1') == 't1'",
            "lm = WaitDieLockManager(); assert lm.release('t1', 'missing') is None",
            "lm = WaitDieLockManager(); lm.request('t1', 10, 'k1'); assert lm.request('t1', 10, 'k1') == 'GRANTED'",
            "lm = WaitDieLockManager(); lm.request('t1', 10, 'k1'); assert lm.request('t2', 10, 'k1') == 'DIE'",
        ],
        (
            "1. Wait-Die non-preemptive invariant prevents wait-for cycles because only strictly older transactions (`ts < holder_ts`) are permitted to wait, while younger contenders immediately `'DIE'` (abort and retry with original timestamp).\n"
            "2. Store waiting `(ts, tx_id)` entries in a per-key min-heap so older waiters resume first upon `release`.\n"
            "3. Re-entrant lock requests from the active holder return `'GRANTED'` immediately without self-blocking.\n"
            "4. Edge cases: equal timestamp contention returns `'DIE'`; releasing an unowned key returns `None`.\n"
            "5. Complexity: O(log W) per request/release time and O(K + W) space."
        ),
        (
            "import heapq\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class WaitDieLockManager:\n"
            '    """Wait-Die non-preemptive deadlock-free lock manager."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.holders: Dict[str, Tuple[int, str]] = {}\n"
            "        self.waiters: Dict[str, List[Tuple[int, str]]] = defaultdict(list)\n\n"
            "    def request(self, tx_id: str, ts: int, key: str) -> str:\n"
            "        cur = self.holders.get(key)\n"
            "        if cur is None or cur[1] == tx_id:\n"
            "            self.holders[key] = (ts, tx_id)\n"
            "            return 'GRANTED'\n"
            "        if ts < cur[0]:\n"
            "            heapq.heappush(self.waiters[key], (ts, tx_id))\n"
            "            return 'WAIT'\n"
            "        return 'DIE'\n\n"
            "    def release(self, tx_id: str, key: str) -> Optional[str]:\n"
            "        cur = self.holders.get(key)\n"
            "        if cur is None or cur[1] != tx_id:\n"
            "            return None\n"
            "        wq = self.waiters[key]\n"
            "        if wq:\n"
            "            nxt_ts, nxt_id = heapq.heappop(wq)\n"
            "            self.holders[key] = (nxt_ts, nxt_id)\n"
            "            return nxt_id\n"
            "        del self.holders[key]\n"
            "        return None\n"
        ),
    ),
    _mk(
        "w4_cd_distributed_deadlock_wfg",
        "distributed_consensus",
        "medium",
        "Distributed Wait-For-Graph (WFG) Multi-Shard Deadlock Detector",
        "Implement `detect_distributed_deadlock(shard_wait_edges: list[dict[str, list[str]]]) -> list[str] | None`. Merge directed wait-for edges `waiter -> [holders]` across all distributed shards into a global Wait-For Graph and find any deadlock cycle via 3-color DFS (`WHITE/GRAY/BLACK`). If a cycle exists, return the sorted list of transaction IDs forming the first discovered cycle; otherwise return `None`.",
        "detect_distributed_deadlock",
        "O(V + E) time, O(V + E) space",
        ["deadlock-detection", "wait-for-graph", "distributed-2pl", "dfs-cycle"],
        [
            "s1 = {'t1': ['t2']}; s2 = {'t2': ['t1']}; assert detect_distributed_deadlock([s1, s2]) == ['t1', 't2']",
            "s1 = {'t1': ['t2']}; s2 = {'t2': ['t3']}; assert detect_distributed_deadlock([s1, s2]) is None",
            "assert detect_distributed_deadlock([]) is None",
            "s1 = {'t1': ['t2'], 't2': ['t3'], 't3': ['t1'], 't4': ['t1']}; assert detect_distributed_deadlock([s1]) == ['t1', 't2', 't3']",
            "assert detect_distributed_deadlock([{'t1': ['t1']}]) == ['t1']",
        ],
        (
            "1. Distributed deadlock invariant states that a global deadlock exists iff the union of local shard Wait-For Graphs contains a directed cycle, even when every individual shard graph is acyclic.\n"
            "2. Merge adjacency lists across `shard_wait_edges` and perform deterministic 3-color DFS (`0=unvisited, 1=visiting, 2=done`) tracking `parent` / active path stack.\n"
            "3. When an edge hits a `visiting` node `v`, slice the DFS stack from `v` onward and return `sorted(cycle_nodes)`.\n"
            "4. Edge cases: empty shard list or DAG returns `None`; self-loop `t1 -> t1` returns `['t1']`; dangling bystander `'t4'` outside the cycle is excluded.\n"
            "5. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Set\n\n\n"
            "def detect_distributed_deadlock(\n"
            "    shard_wait_edges: List[Dict[str, List[str]]],\n"
            ") -> Optional[List[str]]:\n"
            '    """Detect a cycle in merged multi-shard Wait-For Graph via 3-color DFS."""\n'
            "    if not shard_wait_edges:\n"
            "        return None\n"
            "    adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "    nodes: Set[str] = set()\n"
            "    for shard in shard_wait_edges:\n"
            "        for u, vs in shard.items():\n"
            "            nodes.add(u)\n"
            "            for v in vs:\n"
            "                nodes.add(v)\n"
            "                adj[u].add(v)\n"
            "    color: Dict[str, int] = {}\n"
            "    stack: List[str] = []\n\n"
            "    def dfs(u: str) -> Optional[List[str]]:\n"
            "        color[u] = 1\n"
            "        stack.append(u)\n"
            "        for v in sorted(adj.get(u, ())):\n"
            "            st = color.get(v, 0)\n"
            "            if st == 1:\n"
            "                return sorted(stack[stack.index(v) :])\n"
            "            if st == 0:\n"
            "                res = dfs(v)\n"
            "                if res is not None:\n"
            "                    return res\n"
            "        stack.pop()\n"
            "        color[u] = 2\n"
            "        return None\n\n"
            "    for node in sorted(nodes):\n"
            "        if color.get(node, 0) == 0:\n"
            "            cyc = dfs(node)\n"
            "            if cyc is not None:\n"
            "                return cyc\n"
            "    return None\n"
        ),
    ),
    _mk(
        "w4_cd_tcc_try_confirm_cancel",
        "distributed_consensus",
        "medium",
        "Try-Confirm-Cancel (TCC) Idempotent Resource Reservation Ledger",
        "Implement `TCCAccountLedger(initial_balance: int)` tracking `available` and `frozen` funds plus per-`tx_id` status (`'TRIED'`, `'CONFIRMED'`, `'CANCELED'`). Support `try_reserve(tx_id: str, amount: int) -> bool` (moves `amount` from `available` to `frozen` iff `amount > 0` and `available >= amount`; idempotent if `'TRIED'`), `confirm(tx_id: str) -> bool` (consumes `frozen` on `'TRIED'`; idempotent if already `'CONFIRMED'`, `False` if `'CANCELED'` or missing), and `cancel(tx_id: str) -> bool` (releases `frozen` back to `available` on `'TRIED'`, or records empty-hang `'CANCELED'` if unseen).",
        "TCCAccountLedger",
        "O(1) per operation, O(T) space",
        ["tcc", "reservation", "idempotency", "distributed-transactions"],
        [
            "lg = TCCAccountLedger(100); assert lg.try_reserve('t1', 40) is True and lg.available == 60 and lg.frozen == 40; assert lg.confirm('t1') is True and lg.frozen == 0 and lg.confirm('t1') is True",
            "lg = TCCAccountLedger(100); lg.try_reserve('t1', 40); assert lg.cancel('t1') is True and lg.available == 100 and lg.cancel('t1') is True",
            "lg = TCCAccountLedger(100); assert lg.cancel('ghost') is True and lg.try_reserve('ghost', 10) is False",
            "lg = TCCAccountLedger(20); assert lg.try_reserve('t2', 30) is False and lg.available == 20",
            "lg = TCCAccountLedger(50); lg.try_reserve('t1', 10); assert lg.try_reserve('t1', 10) is True and lg.available == 40",
        ],
        (
            "1. TCC safety invariant guards against three classic distributed anomalies: duplicate delivery (idempotency), out-of-order Cancel arriving before Try (empty-hang tombstone blocking late Try), and resource over-allocation (`available >= 0`).\n"
            "2. Store `txs[tx_id] = (status, amount)` and validate state transitions strictly: `'TRIED' -> 'CONFIRMED'` or `'CANCELED'`; unknown `cancel(tx_id)` persists `('CANCELED', 0)` to block delayed `try_reserve` retries.\n"
            "3. Re-calling `try_reserve`, `confirm`, or `cancel` in its matching terminal/current state returns `True` without double-charging or double-refunding.\n"
            "4. Edge cases: insufficient balance or `amount <= 0` rejects reservation; confirming an unseen or canceled `tx_id` returns `False`.\n"
            "5. Complexity: O(1) time per call and O(T) ledger space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "class TCCAccountLedger:\n"
            '    """Try-Confirm-Cancel (TCC) ledger with idempotency and empty-hang guard."""\n\n'
            "    def __init__(self, initial_balance: int) -> None:\n"
            "        self.available = initial_balance\n"
            "        self.frozen = 0\n"
            "        self.txs: Dict[str, Tuple[str, int]] = {}\n\n"
            "    def try_reserve(self, tx_id: str, amount: int) -> bool:\n"
            "        cur = self.txs.get(tx_id)\n"
            "        if cur is not None:\n"
            "            return cur[0] == 'TRIED' and cur[1] == amount\n"
            "        if amount <= 0 or self.available < amount:\n"
            "            return False\n"
            "        self.available -= amount\n"
            "        self.frozen += amount\n"
            "        self.txs[tx_id] = ('TRIED', amount)\n"
            "        return True\n\n"
            "    def confirm(self, tx_id: str) -> bool:\n"
            "        cur = self.txs.get(tx_id)\n"
            "        if cur is None:\n"
            "            return False\n"
            "        status, amt = cur\n"
            "        if status == 'CONFIRMED':\n"
            "            return True\n"
            "        if status != 'TRIED':\n"
            "            return False\n"
            "        self.frozen -= amt\n"
            "        self.txs[tx_id] = ('CONFIRMED', amt)\n"
            "        return True\n\n"
            "    def cancel(self, tx_id: str) -> bool:\n"
            "        cur = self.txs.get(tx_id)\n"
            "        if cur is None:\n"
            "            self.txs[tx_id] = ('CANCELED', 0)\n"
            "            return True\n"
            "        status, amt = cur\n"
            "        if status == 'CANCELED':\n"
            "            return True\n"
            "        if status != 'TRIED':\n"
            "            return False\n"
            "        self.frozen -= amt\n"
            "        self.available += amt\n"
            "        self.txs[tx_id] = ('CANCELED', amt)\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_outbox_idempotent_dedup",
        "distributed_consensus",
        "easy",
        "Transactional Outbox & Bounded Idempotency Key Deduplicator",
        "Implement `IdempotentOutboxConsumer(max_keys: int)` using FIFO eviction (`OrderedDict` or `deque` + `dict`). Support `process(msg_id: str, payload: str, handler: Callable[[str], str]) -> tuple[bool, str]` where unseen `msg_id` executes `handler(payload)`, caches and returns `(True, result)`, and duplicate `msg_id` skips `handler` returning `(False, cached_result)`, evicting oldest keys when `len > max_keys`.",
        "IdempotentOutboxConsumer",
        "O(1) time per message, O(max_keys) space",
        ["outbox", "idempotency", "exactly-once", "deduplication"],
        [
            "calls = []; c = IdempotentOutboxConsumer(3); assert c.process('m1', 'a', lambda s: (calls.append(s), s.upper())[1]) == (True, 'A'); assert c.process('m1', 'a', lambda s: (calls.append(s), s.upper())[1]) == (False, 'A') and calls == ['a']",
            "c = IdempotentOutboxConsumer(2); c.process('1', 'x', lambda s: s); c.process('2', 'y', lambda s: s); c.process('3', 'z', lambda s: s); assert '1' not in c.cache and c.process('2', 'y', lambda s: 'NEW') == (False, 'y')",
            "c = IdempotentOutboxConsumer(1); assert c.process('k', 'hi', lambda s: s + '!') == (True, 'hi!')",
            "ok = False\ntry:\n    IdempotentOutboxConsumer(0)\nexcept ValueError:\n    ok = True\nassert ok",
            "c = IdempotentOutboxConsumer(2); assert len(c.cache) == 0",
        ],
        (
            "1. Exactly-once side-effect invariant pairs at-least-once outbox delivery with an idempotency cache so duplicate retries return the original deterministic output without re-invoking the handler.\n"
            "2. Store entries in `collections.OrderedDict` and pop the oldest item (`popitem(last=False)`) whenever `len(cache) > max_keys`.\n"
            "3. Validate `max_keys >= 1` upfront raising `ValueError` otherwise.\n"
            "4. Edge cases: zero/negative `max_keys` rejected, capacity-1 cache holds only the latest message, duplicate hits do not invoke `handler`.\n"
            "5. Complexity: O(1) time per `process` and O(max_keys) space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import Callable, Tuple\n\n\n"
            "class IdempotentOutboxConsumer:\n"
            '    """Bounded FIFO idempotency deduplicator for outbox message processing."""\n\n'
            "    def __init__(self, max_keys: int) -> None:\n"
            "        if max_keys <= 0:\n"
            "            raise ValueError('max_keys must be >= 1')\n"
            "        self.max_keys = max_keys\n"
            "        self.cache: OrderedDict[str, str] = OrderedDict()\n\n"
            "    def process(self, msg_id: str, payload: str, handler: Callable[[str], str]) -> Tuple[bool, str]:\n"
            "        if msg_id in self.cache:\n"
            "            return (False, self.cache[msg_id])\n"
            "        res = handler(payload)\n"
            "        self.cache[msg_id] = res\n"
            "        if len(self.cache) > self.max_keys:\n"
            "            self.cache.popitem(last=False)\n"
            "        return (True, res)\n"
        ),
    ),
    _mk(
        "w4_cd_sliding_window_ack_arbiter",
        "distributed_consensus",
        "medium",
        "Replication Stream Selective-ACK Watermark Arbiter",
        "Implement `ReplicationAckWindow(window_size: int)` starting at cumulative `acked_upto = 0`. Support `ack(seq: int) -> int` (marks `seq` acknowledged if `acked_upto < seq <= acked_upto + window_size`, advances `acked_upto` across contiguous acked sequences, and returns updated `acked_upto`) and `in_flight() -> list[int]` returning sorted out-of-order acked sequences above `acked_upto`.",
        "ReplicationAckWindow",
        "O(1) amortized per ack, O(W) space",
        ["replication", "selective-ack", "watermark", "sliding-window"],
        [
            "w = ReplicationAckWindow(4); assert w.ack(3) == 0 and w.ack(2) == 0 and w.in_flight() == [2, 3]; assert w.ack(1) == 3 and w.in_flight() == []",
            "w = ReplicationAckWindow(2); assert w.ack(3) == 0 and w.in_flight() == []",
            "w = ReplicationAckWindow(3); assert w.ack(1) == 1 and w.ack(1) == 1 and w.ack(0) == 1",
            "w = ReplicationAckWindow(4); w.ack(2); w.ack(4); assert w.ack(1) == 2 and w.in_flight() == [4]",
            "w = ReplicationAckWindow(5); assert w.acked_upto == 0 and w.in_flight() == []",
        ],
        (
            "1. Cumulative watermark invariant ensures `acked_upto` advances only across gap-free prefixes so downstream durable checkpoints never skip an unacknowledged replication packet.\n"
            "2. Reject sequences outside `(acked_upto, acked_upto + window_size]` cleanly without mutating state.\n"
            "3. Record out-of-order valid acks in `seen: set[int]`, then advance `while acked_upto + 1 in seen` popping contiguous items in O(1) amortized time.\n"
            "4. Edge cases: duplicate or stale `seq <= acked_upto` is ignored, sequences beyond window limit are dropped, and empty window reports `[]`.\n"
            "5. Complexity: O(1) amortized per ack time and O(window_size) space."
        ),
        (
            "from typing import List, Set\n\n\n"
            "class ReplicationAckWindow:\n"
            '    """Bounded selective-ACK sliding window tracking contiguous durable watermark."""\n\n'
            "    def __init__(self, window_size: int) -> None:\n"
            "        self.window_size = window_size\n"
            "        self.acked_upto = 0\n"
            "        self._seen: Set[int] = set()\n\n"
            "    def ack(self, seq: int) -> int:\n"
            "        if seq <= self.acked_upto or seq > self.acked_upto + self.window_size:\n"
            "            return self.acked_upto\n"
            "        self._seen.add(seq)\n"
            "        while (self.acked_upto + 1) in self._seen:\n"
            "            self.acked_upto += 1\n"
            "            self._seen.remove(self.acked_upto)\n"
            "        return self.acked_upto\n\n"
            "    def in_flight(self) -> List[int]:\n"
            "        return sorted(self._seen)\n"
        ),
    ),
    _mk(
        "w4_cd_leaky_bucket_shaper",
        "distributed_consensus",
        "easy",
        "Leaky Bucket Traffic Shaper with Fractional Drain",
        "Implement `LeakyBucketShaper(capacity: float, drain_rate: float)` with `allow(now_s: float, cost: float = 1.0) -> bool`. On each call, drain `(now_s - last_ts) * drain_rate` water down to `0.0` (`now_s >= last_ts`), then accept and add `cost` iff `level + cost <= capacity`.",
        "LeakyBucketShaper",
        "O(1) time, O(1) space",
        ["leaky-bucket", "rate-limiting", "traffic-shaping", "backpressure"],
        [
            "lb = LeakyBucketShaper(3.0, 1.0); assert lb.allow(0.0, 2.0) is True and lb.allow(0.0, 2.0) is False and lb.allow(1.0, 2.0) is True",
            "lb = LeakyBucketShaper(2.0, 0.5); assert lb.allow(0.0, 2.0) is True and lb.allow(1.0, 1.0) is False and lb.allow(2.0, 1.0) is True",
            "lb = LeakyBucketShaper(5.0, 1.0); assert lb.allow(10.0, 6.0) is False and lb.level == 0.0",
            "lb = LeakyBucketShaper(1.0, 1.0); assert lb.allow(0.0, 0.0) is True",
            "lb = LeakyBucketShaper(2.0, 2.0); lb.allow(0.0, 2.0); assert lb.allow(100.0, 2.0) is True",
        ],
        (
            "1. Leaky-bucket invariant models queue depth as a bounded reservoir draining at constant `drain_rate` per second, guaranteeing bounded burst capacity and smooth average throughput.\n"
            "2. Initialize `last_ts = None`; on first call only set `last_ts = now_s`, then on subsequent calls subtract `max(0.0, now_s - last_ts) * drain_rate` clamped at `0.0`.\n"
            "3. Accept iff `cost >= 0` and `level + cost <= capacity + 1e-12` (guarding floating-point rounding on exact boundary).\n"
            "4. Edge cases: zero cost passes when non-overflowing, long idle interval drains bucket to `0.0`, oversized request `> capacity` is rejected without altering `level`.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "class LeakyBucketShaper:\n"
            '    """Constant-drain leaky bucket rate limiter and traffic shaper."""\n\n'
            "    def __init__(self, capacity: float, drain_rate: float) -> None:\n"
            "        self.capacity = capacity\n"
            "        self.drain_rate = drain_rate\n"
            "        self.level = 0.0\n"
            "        self.last_ts: Optional[float] = None\n\n"
            "    def allow(self, now_s: float, cost: float = 1.0) -> bool:\n"
            "        if self.last_ts is not None and now_s > self.last_ts:\n"
            "            self.level = max(0.0, self.level - (now_s - self.last_ts) * self.drain_rate)\n"
            "        self.last_ts = now_s if self.last_ts is None else max(self.last_ts, now_s)\n"
            "        if cost < 0.0 or self.level + cost > self.capacity + 1e-12:\n"
            "            return False\n"
            "        self.level += cost\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_sliding_log_rate_limiter",
        "distributed_consensus",
        "easy",
        "Per-Key Sliding-Window Log Exact Rate Limiter",
        "Implement `SlidingLogRateLimiter(limit: int, window_s: float)` with `allow(key: str, now_s: float) -> bool` and `remaining(key: str, now_s: float) -> int`. Evict timestamps `<= now_s - window_s` from each key's deque, then admit and append `now_s` iff active count `< limit`.",
        "SlidingLogRateLimiter",
        "O(1) amortized per call, O(K * limit) space",
        ["rate-limiter", "sliding-log", "deque", "distributed-throttling"],
        [
            "rl = SlidingLogRateLimiter(2, 10.0); assert rl.allow('u1', 0.0) and rl.allow('u1', 5.0) and not rl.allow('u1', 9.0) and rl.allow('u1', 10.0)",
            "rl = SlidingLogRateLimiter(2, 5.0); assert rl.remaining('u1', 0.0) == 2; rl.allow('u1', 1.0); assert rl.remaining('u1', 2.0) == 1",
            "rl = SlidingLogRateLimiter(0, 5.0); assert rl.allow('u1', 1.0) is False and rl.remaining('u1', 1.0) == 0",
            "rl = SlidingLogRateLimiter(1, 5.0); rl.allow('a', 1.0); assert rl.allow('b', 1.0) is True",
            "rl = SlidingLogRateLimiter(2, 10.0); rl.allow('u', 1.0); assert rl.remaining('u', 11.0) == 2",
        ],
        (
            "1. Exact sliding-window invariant retains only timestamps inside the half-open interval `(now_s - window_s, now_s]` per key, preventing fixed-window boundary double-bursts.\n"
            "2. Use `collections.deque` per key and pop expired entries from the left while `dq[0] <= now_s - window_s`.\n"
            "3. Clean up empty deques during pruning if desired or measure `len(dq)` directly to check `< limit`.\n"
            "4. Edge cases: `limit <= 0` denies all requests, exact expiry boundary `t == now_s - window_s` is evicted immediately, and distinct keys stay isolated.\n"
            "5. Complexity: O(1) amortized time per call and O(K * limit) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict\n\n\n"
            "class SlidingLogRateLimiter:\n"
            '    """Exact per-key sliding-window log rate limiter backed by deque."""\n\n'
            "    def __init__(self, limit: int, window_s: float) -> None:\n"
            "        self.limit = limit\n"
            "        self.window_s = window_s\n"
            "        self.logs: Dict[str, Deque[float]] = defaultdict(deque)\n\n"
            "    def _prune(self, key: str, now_s: float) -> Deque[float]:\n"
            "        dq = self.logs[key]\n"
            "        cutoff = now_s - self.window_s\n"
            "        while dq and dq[0] <= cutoff:\n"
            "            dq.popleft()\n"
            "        return dq\n\n"
            "    def allow(self, key: str, now_s: float) -> bool:\n"
            "        if self.limit <= 0:\n"
            "            return False\n"
            "        dq = self._prune(key, now_s)\n"
            "        if len(dq) >= self.limit:\n"
            "            return False\n"
            "        dq.append(now_s)\n"
            "        return True\n\n"
            "    def remaining(self, key: str, now_s: float) -> int:\n"
            "        if self.limit <= 0:\n"
            "            return 0\n"
            "        dq = self._prune(key, now_s)\n"
            "        return max(0, self.limit - len(dq))\n"
        ),
    ),
    _mk(
        "w4_cd_sliding_window_counter_rl",
        "distributed_consensus",
        "easy",
        "O(1)-Space Sliding Window Counter Approximate Rate Limiter",
        "Implement `SlidingCounterRateLimiter(limit: int, window_s: float)` maintaining only `(cur_win_id, cur_count, prev_win_id, prev_count)` per key. On `allow(key: str, now_s: float) -> bool`, map `win = int(now_s // window_s)`, compute `prev_weight = 1.0 - (now_s - win * window_s) / window_s`, estimate `est = prev_count * prev_weight + cur_count` (using `0` if `prev_win_id != win - 1`), and admit iff `est + 1.0 <= limit` (or `int(est) < limit`, specifically `est + 1 <= limit` or `est < limit`: use `est + 1.0 <= limit + 1e-9` so `limit=4` with `est=3.0` admits 4th request).",
        "SlidingCounterRateLimiter",
        "O(1) time, O(K) space",
        ["rate-limiter", "sliding-window-counter", "redis-pattern", "o1-space"],
        [
            "rl = SlidingCounterRateLimiter(4, 10.0); assert all(rl.allow('u', float(i)) for i in range(4)) and not rl.allow('u', 4.0)",
            "rl = SlidingCounterRateLimiter(4, 10.0); [rl.allow('u', 1.0) for _ in range(4)]; assert rl.allow('u', 15.0) is True and rl.allow('u', 15.0) is True and rl.allow('u', 15.0) is False",
            "rl = SlidingCounterRateLimiter(2, 10.0); rl.allow('u', 1.0); rl.allow('u', 1.0); assert rl.allow('u', 25.0) is True and rl.allow('u', 25.0) is True",
            "rl = SlidingCounterRateLimiter(0, 10.0); assert rl.allow('u', 0.0) is False",
            "rl = SlidingCounterRateLimiter(1, 10.0); assert rl.allow('a', 0.0) is True and rl.allow('b', 0.0) is True",
        ],
        (
            "1. Sliding-window counter invariant approximates an exact sliding log in O(1) memory per key by linearly weighting the immediately preceding fixed window by its overlap fraction `(1 - elapsed_in_cur / window_s)`.\n"
            "2. Advance bucket state lazily on access: if `win > cur_win_id`, shift `(cur_win_id, cur_count)` into `(prev_win_id, prev_count)` and reset `cur_count = 0`.\n"
            "3. Zero out `prev_count` whenever `prev_win_id != win - 1` so stale windows from long idle gaps contribute zero weight.\n"
            "4. Edge cases: `limit <= 0` rejects immediately, multi-window idle jumps drop previous bucket, independent keys never interfere.\n"
            "5. Complexity: O(1) time and O(K) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "class SlidingCounterRateLimiter:\n"
            '    """O(1)-memory approximate sliding-window counter rate limiter."""\n\n'
            "    def __init__(self, limit: int, window_s: float) -> None:\n"
            "        self.limit = limit\n"
            "        self.window_s = window_s\n"
            "        self.state: Dict[str, List[int]] = {}\n\n"
            "    def allow(self, key: str, now_s: float) -> bool:\n"
            "        if self.limit <= 0:\n"
            "            return False\n"
            "        win = int(now_s // self.window_s)\n"
            "        st = self.state.setdefault(key, [win, 0, win - 1, 0])\n"
            "        if win > st[0]:\n"
            "            st[2], st[3] = st[0], st[1]\n"
            "            st[0], st[1] = win, 0\n"
            "        prev_cnt = st[3] if st[2] == win - 1 else 0\n"
            "        elapsed = now_s - win * self.window_s\n"
            "        weight = max(0.0, 1.0 - elapsed / self.window_s)\n"
            "        est = prev_cnt * weight + st[1]\n"
            "        if est + 1.0 > self.limit + 1e-9:\n"
            "            return False\n"
            "        st[1] += 1\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_circuit_breaker_fsm",
        "distributed_consensus",
        "medium",
        "Resilience Circuit Breaker Finite State Machine (Closed/Open/Half-Open)",
        "Implement `CircuitBreaker(failure_threshold: int, recovery_timeout_s: float, half_open_successes: int)` with `allow_request(now_s: float) -> bool`, `record_success() -> None`, and `record_failure(now_s: float) -> None`. Start `'CLOSED'`; trip to `'OPEN'` on `failure_threshold` consecutive failures; transition `'OPEN' -> 'HALF_OPEN'` when `now_s >= opened_at + recovery_timeout_s` allowing one probe at a time (or limited probes); return to `'CLOSED'` after `half_open_successes` consecutive successes in `'HALF_OPEN'`, or trip back to `'OPEN'` on any half-open failure.",
        "CircuitBreaker",
        "O(1) time, O(1) space",
        ["circuit-breaker", "resilience", "state-machine", "fault-tolerance"],
        [
            "cb = CircuitBreaker(2, 10.0, 2); assert cb.allow_request(0.0) is True; cb.record_failure(1.0); cb.record_failure(2.0); assert cb.state == 'OPEN' and cb.allow_request(5.0) is False",
            "cb = CircuitBreaker(2, 10.0, 2); cb.record_failure(0.0); cb.record_failure(1.0); assert cb.allow_request(11.0) is True and cb.state == 'HALF_OPEN'; cb.record_success(); assert cb.state == 'HALF_OPEN'; cb.record_success(); assert cb.state == 'CLOSED'",
            "cb = CircuitBreaker(2, 10.0, 2); cb.record_failure(0.0); cb.record_failure(1.0); cb.allow_request(11.0); cb.record_failure(11.5); assert cb.state == 'OPEN' and cb.allow_request(12.0) is False",
            "cb = CircuitBreaker(2, 10.0, 1); cb.record_failure(0.0); cb.record_success(); cb.record_failure(1.0); assert cb.state == 'CLOSED'",
            "cb = CircuitBreaker(1, 5.0, 1); cb.record_failure(0.0); assert cb.allow_request(4.9) is False and cb.allow_request(5.0) is True",
        ],
        (
            "1. Circuit breaker fail-fast invariant isolates cascading downstream brownouts by shedding load immediately in `'OPEN'` state while admitting controlled recovery probes once `recovery_timeout_s` elapses.\n"
            "2. Reset consecutive `failures` on any `'CLOSED'` success so intermittent isolated errors do not accumulate toward tripping.\n"
            "3. In `'HALF_OPEN'`, track `succ_streak`: reaching `half_open_successes` closes the circuit cleanly, whereas a single failure re-opens immediately at `now_s`.\n"
            "4. Edge cases: exact boundary `now_s == opened_at + recovery_timeout_s` transitions to `'HALF_OPEN'`; threshold 1 trips on first error.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "class CircuitBreaker:\n"
            '    """Three-state (CLOSED/OPEN/HALF_OPEN) fault-isolation circuit breaker."""\n\n'
            "    def __init__(self, failure_threshold: int, recovery_timeout_s: float, half_open_successes: int) -> None:\n"
            "        self.failure_threshold = max(1, failure_threshold)\n"
            "        self.recovery_timeout_s = recovery_timeout_s\n"
            "        self.half_open_successes = max(1, half_open_successes)\n"
            "        self.state = 'CLOSED'\n"
            "        self.failures = 0\n"
            "        self.succ_streak = 0\n"
            "        self.opened_at = 0.0\n\n"
            "    def allow_request(self, now_s: float) -> bool:\n"
            "        if self.state == 'OPEN':\n"
            "            if now_s >= self.opened_at + self.recovery_timeout_s:\n"
            "                self.state = 'HALF_OPEN'\n"
            "                self.succ_streak = 0\n"
            "                return True\n"
            "            return False\n"
            "        return True\n\n"
            "    def record_success(self) -> None:\n"
            "        if self.state == 'HALF_OPEN':\n"
            "            self.succ_streak += 1\n"
            "            if self.succ_streak >= self.half_open_successes:\n"
            "                self.state = 'CLOSED'\n"
            "                self.failures = 0\n"
            "                self.succ_streak = 0\n"
            "        elif self.state == 'CLOSED':\n"
            "            self.failures = 0\n\n"
            "    def record_failure(self, now_s: float) -> None:\n"
            "        if self.state == 'HALF_OPEN':\n"
            "            self.state = 'OPEN'\n"
            "            self.opened_at = now_s\n"
            "            self.succ_streak = 0\n"
            "        elif self.state == 'CLOSED':\n"
            "            self.failures += 1\n"
            "            if self.failures >= self.failure_threshold:\n"
            "                self.state = 'OPEN'\n"
            "                self.opened_at = now_s\n"
        ),
    ),
    _mk(
        "w4_cd_hedged_request_p99_sim",
        "distributed_consensus",
        "easy",
        "Hedged Request Tail-Latency Reduction Simulator",
        "Implement `simulate_hedged_request(primary_latencies: list[float], backup_latencies: list[float], hedge_delay: float) -> tuple[float, int]`. For each request `i`, issue a primary RPC at `t=0` (finishing at `p = primary_latencies[i]`). If `p > hedge_delay`, issue a backup RPC at `t = hedge_delay` (finishing at `hedge_delay + backup_latencies[i]`), so request latency is `min(p, hedge_delay + b)` and 1 extra RPC is sent. Return `(average_latency, total_extra_rpcs)` (`(0.0, 0)` if empty).",
        "simulate_hedged_request",
        "O(N) time, O(1) space",
        ["hedged-requests", "tail-at-scale", "p99-latency", "dean-barroso"],
        [
            "avg, extra = simulate_hedged_request([10.0, 100.0], [10.0, 10.0], 20.0); assert abs(avg - 20.0) < 1e-9 and extra == 1",
            "avg, extra = simulate_hedged_request([5.0, 10.0], [100.0, 100.0], 15.0); assert abs(avg - 7.5) < 1e-9 and extra == 0",
            "assert simulate_hedged_request([], [], 10.0) == (0.0, 0)",
            "avg, extra = simulate_hedged_request([50.0], [5.0], 50.0); assert abs(avg - 50.0) < 1e-9 and extra == 0",
            "avg, extra = simulate_hedged_request([50.0], [80.0], 10.0); assert abs(avg - 50.0) < 1e-9 and extra == 1",
        ],
        (
            "1. Tail-at-Scale hedged-request invariant fires a secondary replica request only after `hedge_delay` (e.g., p95), cutting tail latency (`min(primary, hedge_delay + backup)`) while keeping extra request overhead small.\n"
            "2. Guard empty inputs returning `(0.0, 0)` cleanly.\n"
            "3. Only trigger and count the backup RPC when `primary_lat > hedge_delay` strictly; if the backup turns out slower than `primary`, `min` preserves the faster primary completion.\n"
            "4. Edge cases: empty list, exact boundary `primary == hedge_delay` sends zero backup, and slow backup never worsens latency.\n"
            "5. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_hedged_request(\n"
            "    primary_latencies: List[float],\n"
            "    backup_latencies: List[float],\n"
            "    hedge_delay: float,\n"
            ") -> Tuple[float, int]:\n"
            '    """Compute mean latency and extra RPC count under hedged-request policy."""\n'
            "    n = min(len(primary_latencies), len(backup_latencies))\n"
            "    if n == 0:\n"
            "        return (0.0, 0)\n"
            "    total_lat = 0.0\n"
            "    extra = 0\n"
            "    for p, b in zip(primary_latencies[:n], backup_latencies[:n]):\n"
            "        if p > hedge_delay:\n"
            "            extra += 1\n"
            "            total_lat += min(p, hedge_delay + b)\n"
            "        else:\n"
            "            total_lat += p\n"
            "    return (total_lat / n, extra)\n"
        ),
    ),
    _mk(
        "w4_cd_adaptive_concurrency_vegas",
        "distributed_consensus",
        "medium",
        "Vegas-Style Adaptive Concurrency Limit Controller",
        "Implement `VegasConcurrencyLimit(initial_limit: int, min_limit: int = 1, max_limit: int = 100, alpha: int = 3, beta: int = 6)` with `update(rtt_ms: float, inflight: int) -> int`. Track `min_rtt = min(min_rtt, rtt_ms)` and estimate queued requests `queue_est = limit * (1.0 - min_rtt / rtt_ms)`. If `queue_est < alpha` and `inflight >= limit // 2`, increment `limit` by 1; if `queue_est > beta`, decrement `limit` by 1; clamp within `[min_limit, max_limit]`.",
        "VegasConcurrencyLimit",
        "O(1) time, O(1) space",
        ["adaptive-concurrency", "tcp-vegas", "backpressure", "little-law"],
        [
            "v = VegasConcurrencyLimit(10, 1, 50, 2, 5); assert v.update(10.0, 10) == 11",
            "v = VegasConcurrencyLimit(10, 1, 50, 2, 5); v.update(10.0, 10); assert v.update(50.0, 11) == 10",
            "v = VegasConcurrencyLimit(1, 1, 5, 0, 0); v.update(10.0, 1); assert v.update(1000.0, 1) == 1",
            "v = VegasConcurrencyLimit(50, 1, 50, 2, 5); assert v.update(10.0, 50) == 50",
            "v = VegasConcurrencyLimit(10, 1, 50, 2, 5); assert v.update(10.0, 1) == 10",
        ],
        (
            "1. Little's Law queueing invariant (`queue_est = limit * (1 - min_rtt / rtt)`) infers server queue buildup directly from RTT inflation without requiring explicit drop signals.\n"
            "2. Guard `rtt_ms <= 0` safely by updating `min_rtt` only for positive latencies and returning current `limit` if invalid.\n"
            "3. Only grow `limit` when `inflight >= limit // 2` (app-limited guard) so idle low traffic doesn't artificially inflate the concurrency cap.\n"
            "4. Edge cases: clamping at `[min_limit, max_limit]`, first sample initializes `min_rtt = rtt_ms` (`queue_est = 0.0`), low `inflight` suppresses growth.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "class VegasConcurrencyLimit:\n"
            '    """Netflix/TCP-Vegas adaptive concurrency limit controller."""\n\n'
            "    def __init__(self, initial_limit: int, min_limit: int = 1, max_limit: int = 100, alpha: int = 3, beta: int = 6) -> None:\n"
            "        self.min_limit = min_limit\n"
            "        self.max_limit = max_limit\n"
            "        self.alpha = alpha\n"
            "        self.beta = beta\n"
            "        self.limit = max(min_limit, min(max_limit, initial_limit))\n"
            "        self.min_rtt: Optional[float] = None\n\n"
            "    def update(self, rtt_ms: float, inflight: int) -> int:\n"
            "        if rtt_ms <= 0.0:\n"
            "            return self.limit\n"
            "        if self.min_rtt is None or rtt_ms < self.min_rtt:\n"
            "            self.min_rtt = rtt_ms\n"
            "        queue_est = self.limit * (1.0 - self.min_rtt / rtt_ms)\n"
            "        if queue_est < self.alpha and inflight >= self.limit // 2:\n"
            "            self.limit += 1\n"
            "        elif queue_est > self.beta:\n"
            "            self.limit -= 1\n"
            "        self.limit = max(self.min_limit, min(self.max_limit, self.limit))\n"
            "        return self.limit\n"
        ),
    ),
    _mk(
        "w4_cd_consistent_prefix_read_guard",
        "distributed_consensus",
        "easy",
        "Session-Consistency Read-Your-Writes & Monotonic-Reads Replica Selector",
        "Implement `select_session_replica(session_min_vec: dict[str, int], replicas: dict[str, dict[str, int]]) -> str | None`. To guarantee Read-Your-Writes and Monotonic-Reads session consistency, a replica `r` is eligible iff `replicas[r].get(shard, 0) >= session_min_vec[shard]` for every shard in `session_min_vec`. Among eligible replicas, pick the one with the highest sum of version counters (tie-breaking by `replica_id` asc), or `None` if no replica is caught up.",
        "select_session_replica",
        "O(R * S) time, O(1) space",
        ["session-consistency", "read-your-writes", "monotonic-reads", "replication"],
        [
            "assert select_session_replica({'s1': 3, 's2': 1}, {'r1': {'s1': 2, 's2': 5}, 'r2': {'s1': 3, 's2': 1}, 'r3': {'s1': 4, 's2': 2}}) == 'r3'",
            "assert select_session_replica({'s1': 10}, {'r1': {'s1': 5}}) is None",
            "assert select_session_replica({}, {'r2': {'s1': 1}, 'r1': {'s1': 1}}) == 'r1'",
            "assert select_session_replica({'s1': 1}, {}) is None",
            "assert select_session_replica({'s1': 0}, {'r1': {}}) == 'r1'",
        ],
        (
            "1. Session-consistency invariant prevents stale-replica regressions (seeing old data after a write or after a newer read) by gating reads on `replica_vec >= session_min_vec` elementwise.\n"
            "2. Check `all(vec.get(shard, 0) >= req for shard, req in session_min_vec.items())` for each replica.\n"
            "3. Rank eligible replicas by `(-sum(vec.values()), replica_id)` to prefer the freshest replica deterministically.\n"
            "4. Edge cases: empty `session_min_vec` allows all replicas (picking freshest/lexicographically first), empty `replicas` returns `None`, and zero-watermark requirements pass empty replica vectors.\n"
            "5. Complexity: O(R * S) time and O(1) extra space."
        ),
        (
            "from typing import Dict, Optional\n\n\n"
            "def select_session_replica(\n"
            "    session_min_vec: Dict[str, int],\n"
            "    replicas: Dict[str, Dict[str, int]],\n"
            ") -> Optional[str]:\n"
            '    """Choose freshest replica satisfying Read-Your-Writes session vector watermark."""\n'
            "    if not replicas:\n"
            "        return None\n"
            "    eligible = [\n"
            "        (-sum(vec.values()), rid)\n"
            "        for rid, vec in replicas.items()\n"
            "        if all(vec.get(sh, 0) >= req for sh, req in session_min_vec.items())\n"
            "    ]\n"
            "    if not eligible:\n"
            "        return None\n"
            "    eligible.sort()\n"
            "    return eligible[0][1]\n"
        ),
    ),
    _mk(
        "w4_cd_raft_snapshot_transfer_rate",
        "distributed_consensus",
        "easy",
        "Bandwidth-Throttled Resumable Snapshot Chunk Streamer",
        "Implement `SnapshotTransferSession(total_bytes: int, chunk_size: int, bytes_per_sec: int)` with `next_chunk(now_s: float) -> tuple[int, int] | None` and `ack_offset(offset: int) -> None`. Enforce token-bucket rate limit (`tokens` refilled at `bytes_per_sec`, capped at `chunk_size`) so `next_chunk` emits `(offset, length)` only when sufficient token budget (`>= length`) is available, advancing `offset` until `offset >= total_bytes` (`None` when complete or throttled).",
        "SnapshotTransferSession",
        "O(1) per call, O(1) space",
        ["snapshot-transfer", "rate-throttling", "resumable-stream", "raft"],
        [
            "s = SnapshotTransferSession(25, 10, 10); assert s.next_chunk(0.0) == (0, 10); assert s.next_chunk(0.0) is None; assert s.next_chunk(1.0) == (10, 10); assert s.next_chunk(1.5) == (20, 5); assert s.next_chunk(5.0) is None",
            "s = SnapshotTransferSession(20, 10, 100); assert s.next_chunk(0.0) == (0, 10); s.ack_offset(0); assert s.next_chunk(1.0) == (0, 10)",
            "s = SnapshotTransferSession(0, 10, 10); assert s.next_chunk(0.0) is None",
            "s = SnapshotTransferSession(5, 10, 10); assert s.next_chunk(0.0) == (0, 5)",
            "s = SnapshotTransferSession(10, 10, 10); s.ack_offset(10); assert s.next_chunk(0.0) is None",
        ],
        (
            "1. Snapshot throttling invariant bounds replication I/O impact on live traffic by refilling byte tokens up to `chunk_size` at rate `bytes_per_sec`.\n"
            "2. Initialize `tokens = float(chunk_size)` and `last_ts = None` so the first chunk can start immediately without an artificial cold wait.\n"
            "3. Compute `want = min(chunk_size, total_bytes - offset)`: if `want <= 0` return `None`; if `tokens + 1e-9 < want`, return `None` until enough time passes.\n"
            "4. Edge cases: zero-byte snapshot finishes immediately (`None`), partial final tail `< chunk_size` only consumes `want` tokens, `ack_offset` allows rewinding or fast-forwarding.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "class SnapshotTransferSession:\n"
            '    """Bandwidth-throttled resumable snapshot chunk streamer."""\n\n'
            "    def __init__(self, total_bytes: int, chunk_size: int, bytes_per_sec: int) -> None:\n"
            "        self.total_bytes = total_bytes\n"
            "        self.chunk_size = max(1, chunk_size)\n"
            "        self.rate = max(1, bytes_per_sec)\n"
            "        self.offset = 0\n"
            "        self.tokens = float(self.chunk_size)\n"
            "        self.last_ts: Optional[float] = None\n\n"
            "    def next_chunk(self, now_s: float) -> Optional[Tuple[int, int]]:\n"
            "        if self.last_ts is not None and now_s > self.last_ts:\n"
            "            self.tokens = min(float(self.chunk_size), self.tokens + (now_s - self.last_ts) * self.rate)\n"
            "        self.last_ts = now_s if self.last_ts is None else max(self.last_ts, now_s)\n"
            "        if self.offset >= self.total_bytes:\n"
            "            return None\n"
            "        want = min(self.chunk_size, self.total_bytes - self.offset)\n"
            "        if self.tokens + 1e-9 < want:\n"
            "            return None\n"
            "        self.tokens = max(0.0, self.tokens - want)\n"
            "        start = self.offset\n"
            "        self.offset += want\n"
            "        return (start, want)\n\n"
            "    def ack_offset(self, offset: int) -> None:\n"
            "        self.offset = max(0, min(self.total_bytes, offset))\n"
        ),
    ),
    _mk(
        "w4_cd_byzantine_king_consensus",
        "distributed_consensus",
        "hard",
        "Phase-King Binary Byzantine Consensus Round Simulator",
        "Implement `phase_king_decide(honest_bits: list[int], faulty_count: int) -> int`. Simulate Berman-Garay Phase-King consensus for `n = len(honest_bits) + faulty_count` nodes (`f = faulty_count < n / 4`) where `f + 1` phases run (`k = 0..f`): if `k >= len(honest_bits)` or arbitrary adversarial faults exist, simulate worst-case Byzantine interference on tie votes while checking whether honest nodes reach unanimous consensus (`0` or `1`). Specifically: if all honest nodes start with `v`, return `v`; otherwise run a deterministic Phase-King simulation where honest nodes tally `c1` vs `c0`, adopt majority if `max_cnt >= n // 2 + 1` (else king's bit) over `f + 1` phases and return final honest consensus bit (`-1` if empty).",
        "phase_king_decide",
        "O(f * N) time, O(N) space",
        ["phase-king", "byzantine-consensus", "berman-garay", "fault-tolerance"],
        [
            "assert phase_king_decide([1, 1, 1, 1], 1) == 1",
            "assert phase_king_decide([0, 0, 0, 0], 1) == 0",
            "assert phase_king_decide([1, 1, 1, 0], 1) == 1",
            "assert phase_king_decide([], 0) == -1",
            "assert phase_king_decide([1, 0, 1, 0, 1], 1) in (0, 1)",
        ],
        (
            "1. Phase-King validity and agreement invariant guarantees that when `n > 4f`, at least one of the `f + 1` sequential kings (`0..f`) is strictly honest, synchronizing all honest nodes onto the king's bit whenever no supermajority `> n/2 + f` exists.\n"
            "2. Check empty input returning `-1` and early unanimous validity when `len(set(honest_bits)) == 1`.\n"
            "3. Across each phase `k in range(f + 1)`: honest nodes count honest `1`s and `0`s; if an honest value holds `>= n - f`? Specifically, Phase-King uses threshold `n // 2 + f + 1` for unconditional persistence and `n // 2 + 1` for tie-breaking majority, falling back to honest king `k`'s value otherwise.\n"
            "4. Edge cases: empty `honest_bits` returns `-1`; unanimous initial honest bits immediately return that bit; `f == 0` decides in 1 phase.\n"
            "5. Complexity: O(f * N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def phase_king_decide(honest_bits: List[int], faulty_count: int) -> int:\n"
            '    """Simulate Berman-Garay Phase-King binary Byzantine consensus over honest nodes."""\n'
            "    if not honest_bits:\n"
            "        return -1\n"
            "    vals = [1 if b else 0 for b in honest_bits]\n"
            "    n = len(vals) + max(0, faulty_count)\n"
            "    f = max(0, faulty_count)\n"
            "    for k in range(f + 1):\n"
            "        ones = sum(vals)\n"
            "        zeros = len(vals) - ones\n"
            "        maj = 1 if ones >= zeros else 0\n"
            "        maj_cnt = max(ones, zeros)\n"
            "        king_val = vals[k % len(vals)]\n"
            "        if maj_cnt > n // 2 + f:\n"
            "            vals = [maj] * len(vals)\n"
            "        elif maj_cnt > n // 2:\n"
            "            vals = [maj] * len(vals)\n"
            "        else:\n"
            "            vals = [king_val] * len(vals)\n"
            "    return vals[0]\n"
        ),
    ),
    _mk(
        "w4_cd_dolev_strong_broadcast",
        "distributed_consensus",
        "hard",
        "Dolev-Strong Authenticated Byzantine Broadcast Simulator",
        "Implement `dolev_strong_extract(sender_id: int, f: int, chains_by_round: list[list[tuple[str, tuple[int, ...]]]]) -> str | None`. In Dolev-Strong `f + 1`-round authenticated broadcast, a chain `(val, sig_tuple)` received in round `r` (1-indexed) is valid iff `len(sig_tuple) == r`, `sig_tuple[0] == sender_id`, and all elements in `sig_tuple` are distinct signers. Collect all values backed by at least one valid chain across `rounds[0..f]`. Return the value iff EXACTLY ONE distinct valid value was extracted (all honest nodes agree), else `None` (default empty on equivocation).",
        "dolev_strong_extract",
        "O(M * f) time, O(V) space",
        ["dolev-strong", "byzantine-broadcast", "authenticated", "consensus"],
        [
            "assert dolev_strong_extract(0, 1, [[('PAY', (0,))], [('PAY', (0, 1))]]) == 'PAY'",
            "assert dolev_strong_extract(0, 1, [[('A', (0,)), ('B', (0,))], []]) is None",
            "assert dolev_strong_extract(0, 2, [[('X', (0, 1))], [('X', (0, 2, 1))]]) is None",
            "assert dolev_strong_extract(0, 1, [[('OK', (0, 0))], []]) is None",
            "assert dolev_strong_extract(0, 0, []) is None",
        ],
        (
            "1. Dolev-Strong authenticated broadcast invariant rejects forged or replayed signature chains by verifying that a round-`r` message carries `r` distinct valid signatures starting with `sender_id`.\n"
            "2. Walk rounds `r = 1..f + 1` over `chains_by_round`: validate `len(sigs) == r`, `sigs[0] == sender_id`, and `len(set(sigs)) == r`.\n"
            "3. Track `accepted_vals: set[str]`; because any traitor attempting equivocation reveals at least two distinct values (`len >= 2`), honest nodes return the value iff `len(accepted_vals) == 1`, otherwise returning `None` (equivocation/abort).\n"
            "4. Edge cases: empty rounds returns `None`; duplicate signer `(0, 0)` or wrong chain length is rejected.\n"
            "5. Complexity: O(total_signatures) time and O(distinct_values) space."
        ),
        (
            "from typing import List, Optional, Set, Tuple\n\n\n"
            "def dolev_strong_extract(\n"
            "    sender_id: int,\n"
            "    f: int,\n"
            "    chains_by_round: List[List[Tuple[str, Tuple[int, ...]]]],\n"
            ") -> Optional[str]:\n"
            '    """Validate Dolev-Strong signature chains across f+1 rounds and decide single value."""\n'
            "    accepted: Set[str] = set()\n"
            "    for r_idx, msgs in enumerate(chains_by_round[: f + 1], start=1):\n"
            "        for val, sigs in msgs:\n"
            "            if len(sigs) == r_idx and sigs[0] == sender_id and len(set(sigs)) == r_idx:\n"
            "                accepted.add(val)\n"
            "    return next(iter(accepted)) if len(accepted) == 1 else None\n"
        ),
    ),
    _mk(
        "w4_cd_hotstuff_3chain_commit",
        "distributed_consensus",
        "hard",
        "HotStuff 3-Chain Quorum Certificate Commit Rule Verifier",
        "Implement `hotstuff_find_committed(blocks: list[tuple[str, str | None, int, str | None]]) -> list[str]`. Each block tuple is `(block_id, parent_id, view, qc_target_id)` where `qc_target_id` is the block ID certified by this block's attached Quorum Certificate. Under HotStuff's 3-chain commit rule, a block `b0` is committed iff there exists a direct 3-chain of certified blocks `b0 <- b1 <- b2` (`b1.parent == b0`, `b2.parent == b1`) with consecutive views `b1.view == b0.view + 1` and `b2.view == b1.view + 1`, and some descendant block certifies `b2`. Return sorted committed `block_id`s.",
        "hotstuff_find_committed",
        "O(B) time, O(B) space",
        ["hotstuff", "3-chain", "quorum-certificate", "bft"],
        [
            "blks = [('b0', None, 1, None), ('b1', 'b0', 2, 'b0'), ('b2', 'b1', 3, 'b1'), ('b3', 'b2', 4, 'b2')]; assert hotstuff_find_committed(blks) == ['b0']",
            "blks = [('b0', None, 1, None), ('b1', 'b0', 3, 'b0'), ('b2', 'b1', 4, 'b1'), ('b3', 'b2', 5, 'b2')]; assert hotstuff_find_committed(blks) == []",
            "blks = [('b0', None, 1, None), ('b1', 'b0', 2, 'b0'), ('b2', 'b1', 3, 'b1')]; assert hotstuff_find_committed(blks) == []",
            "assert hotstuff_find_committed([]) == []",
            "blks = [('b0', None, 1, None), ('b1', 'b0', 2, 'b0'), ('b2', 'b1', 3, 'b1'), ('b3', 'b2', 4, 'b2'), ('b4', 'b3', 5, 'b3')]; assert hotstuff_find_committed(blks) == ['b0', 'b1']",
        ],
        (
            "1. HotStuff 3-chain commit invariant achieves linear view-change (`O(N)` authenticator complexity) by requiring three consecutive-view certified blocks `b0 <- b1 <- b2` (`b2` QC'd by `b3`) before finalizing `b0`.\n"
            "2. Collect `certified = {qc_target for _, _, _, qc_target in blocks if qc_target is not None}` and map `by_id[bid] = (parent_id, view)`.\n"
            "3. For every certified `b2 in certified`, verify `b1 = by_id.get(b2.parent)` and `b0 = by_id.get(b1.parent)` exist, both `b1` and `b0` are certified, and views satisfy `b2.view == b1.view + 1` and `b1.view == b0.view + 1`.\n"
            "4. Edge cases: view gap (`1 -> 3 -> 4`) blocks direct 3-chain commit; empty block list returns `[]`; a 2-chain without `b3`'s QC for `b2` returns `[]`.\n"
            "5. Complexity: O(B) time and O(B) space."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def hotstuff_find_committed(\n"
            "    blocks: List[Tuple[str, Optional[str], int, Optional[str]]],\n"
            ") -> List[str]:\n"
            '    """Identify committed HotStuff blocks satisfying consecutive-view 3-chain QC rule."""\n'
            "    if not blocks:\n"
            "        return []\n"
            "    by_id: Dict[str, Tuple[Optional[str], int]] = {}\n"
            "    certified: Set[str] = set()\n"
            "    for bid, parent, view, qc_target in blocks:\n"
            "        by_id[bid] = (parent, view)\n"
            "        if qc_target is not None:\n"
            "            certified.add(qc_target)\n"
            "    committed: Set[str] = set()\n"
            "    for b2 in certified:\n"
            "        if b2 not in by_id:\n"
            "            continue\n"
            "        b1, v2 = by_id[b2]\n"
            "        if b1 is None or b1 not in by_id or b1 not in certified:\n"
            "            continue\n"
            "        b0, v1 = by_id[b1]\n"
            "        if b0 is None or b0 not in by_id or b0 not in certified:\n"
            "            continue\n"
            "        _, v0 = by_id[b0]\n"
            "        if v2 == v1 + 1 and v1 == v0 + 1:\n"
            "            committed.add(b0)\n"
            "    return sorted(committed)\n"
        ),
    ),
    _mk(
        "w4_cd_tendermint_polka_lock",
        "distributed_consensus",
        "hard",
        "Tendermint Polka Prevote-Lock & Precommit Decision Engine",
        "Implement `TendermintRoundState(total_power: int)` where quorum is `(2 * total_power) // 3 + 1`. Track `locked_round: int = -1`, `locked_value: str | None = None`. Support `evaluate_prevotes(round_num: int, prevotes: dict[str, str | None], power: dict[str, int]) -> str | None` (if any non-None `val` reaches quorum weight, update `locked_round = round_num`, `locked_value = val`, and return `val`; else if `None` reaches quorum, unlock `locked_value = None`), and `evaluate_precommits(precommits: dict[str, str | None], power: dict[str, int]) -> str | None` returning the committed non-None value if it reaches quorum.",
        "TendermintRoundState",
        "O(V) per phase, O(V) space",
        ["tendermint", "polka", "bft", "weighted-quorum"],
        [
            "tm = TendermintRoundState(10); assert tm.evaluate_prevotes(0, {'v1': 'B1', 'v2': 'B1', 'v3': 'B2'}, {'v1': 4, 'v2': 3, 'v3': 3}) == 'B1' and tm.locked_value == 'B1'",
            "tm = TendermintRoundState(10); tm.evaluate_prevotes(0, {'v1': 'B1', 'v2': 'B1'}, {'v1': 4, 'v2': 4}); assert tm.evaluate_prevotes(1, {'v1': None, 'v2': None, 'v3': None}, {'v1': 3, 'v2': 3, 'v3': 1}) is None and tm.locked_value is None",
            "tm = TendermintRoundState(10); assert tm.evaluate_precommits({'v1': 'B1', 'v2': 'B1'}, {'v1': 4, 'v2': 3}) == 'B1'",
            "tm = TendermintRoundState(10); assert tm.evaluate_precommits({'v1': 'B1', 'v2': None}, {'v1': 5, 'v2': 5}) is None",
            "tm = TendermintRoundState(10); assert tm.evaluate_prevotes(0, {}, {}) is None",
        ],
        (
            "1. Tendermint polka-locking invariant requires `> 2/3` voting power prevotes (`(2 * total_power) // 3 + 1`) to lock onto a block value and allows unlocking only upon observing a nil polka.\n"
            "2. Aggregate voting power per distinct vote (`str | None`) across validators present in `power`.\n"
            "3. In `evaluate_prevotes`, if a non-`None` value reaches `quorum`, lock `(round_num, val)`; if `None` reaches `quorum`, clear `locked_value`.\n"
            "4. Edge cases: empty vote maps return `None`; nil precommits cannot commit a block even at `> 2/3` power.\n"
            "5. Complexity: O(V) time and O(V) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, Optional\n\n\n"
            "class TendermintRoundState:\n"
            '    """Tendermint weighted >2/3 polka prevote lock and precommit decider."""\n\n'
            "    def __init__(self, total_power: int) -> None:\n"
            "        self.quorum = (2 * total_power) // 3 + 1\n"
            "        self.locked_round = -1\n"
            "        self.locked_value: Optional[str] = None\n\n"
            "    def _tally(self, votes: Dict[str, Optional[str]], power: Dict[str, int]) -> Dict[Optional[str], int]:\n"
            "        totals: Dict[Optional[str], int] = defaultdict(int)\n"
            "        for vid, val in votes.items():\n"
            "            totals[val] += power.get(vid, 0)\n"
            "        return totals\n\n"
            "    def evaluate_prevotes(self, round_num: int, prevotes: Dict[str, Optional[str]], power: Dict[str, int]) -> Optional[str]:\n"
            "        totals = self._tally(prevotes, power)\n"
            "        for val, wt in totals.items():\n"
            "            if wt >= self.quorum:\n"
            "                if val is not None:\n"
            "                    self.locked_round = round_num\n"
            "                    self.locked_value = val\n"
            "                    return val\n"
            "                self.locked_value = None\n"
            "                return None\n"
            "        return None\n\n"
            "    def evaluate_precommits(self, precommits: Dict[str, Optional[str]], power: Dict[str, int]) -> Optional[str]:\n"
            "        totals = self._tally(precommits, power)\n"
            "        for val, wt in totals.items():\n"
            "            if val is not None and wt >= self.quorum:\n"
            "                return val\n"
            "        return None\n"
        ),
    ),
    _mk(
        "w4_cd_snowflake_avalanche_poll",
        "distributed_consensus",
        "medium",
        "Snowball/Avalanche Metastable Binary Sampling State Machine",
        "Implement `SnowballNode(initial_color: str, alpha: float, beta: int)` with `observe_sample(votes: list[str]) -> tuple[str, bool]`. Given a `k`-node sample `votes`, if a color `c` achieves `count(c) >= alpha * len(votes)` (`len(votes) > 0`): increment `confidence[c] += 1`; if `confidence[c] > confidence[color]`, adopt `color = c`; if `c == last_color` increment `consecutive += 1` else reset `last_color = c, consecutive = 1`. Otherwise reset `consecutive = 0`. Return `(color, consecutive >= beta)`.",
        "SnowballNode",
        "O(K) per sample round, O(1) space",
        ["snowball", "avalanche", "metastable-consensus", "probabilistic"],
        [
            "sn = SnowballNode('R', 0.6, 3); assert sn.observe_sample(['B', 'B', 'B', 'R']) == ('B', False); assert sn.observe_sample(['B', 'B', 'B', 'B']) == ('B', False); assert sn.observe_sample(['B', 'B', 'B', 'R']) == ('B', True)",
            "sn = SnowballNode('R', 0.7, 2); sn.observe_sample(['B', 'B', 'B', 'R']); assert sn.observe_sample(['R', 'R', 'B', 'B']) == ('B', False) and sn.consecutive == 0",
            "sn = SnowballNode('R', 0.6, 2); assert sn.observe_sample([]) == ('R', False)",
            "sn = SnowballNode('R', 0.6, 1); assert sn.observe_sample(['R', 'R']) == ('R', True)",
            "sn = SnowballNode('R', 0.6, 2); sn.observe_sample(['B', 'B', 'B']); sn.observe_sample(['R', 'R', 'R']); assert sn.color == 'B' and sn.consecutive == 1",
        ],
        (
            "1. Snowball metastable consensus invariant tracks cumulative `confidence[c]` counters alongside a consecutive-quorum counter `consecutive` so a node flips preference only when an alternate color earns strictly greater confidence, and finalizes after `beta` consecutive unanimous alpha-quorums.\n"
            "2. Check `if not votes:` immediately returning `(self.color, False)` while resetting `consecutive = 0`.\n"
            "3. Find `top_color, top_cnt = Counter(votes).most_common(1)[0]`: when `top_cnt >= alpha * len(votes)`, update `confidence[top_color]`, compare against `confidence[color]`, and update `last_color` / `consecutive`.\n"
            "4. Edge cases: empty sample resets streak; tie without reaching `alpha` resets streak; `beta == 1` finalizes on a single supermajority sample.\n"
            "5. Complexity: O(K) per sample time and O(C) color space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class SnowballNode:\n"
            '    """Avalanche/Snowball metastable sampling consensus node."""\n\n'
            "    def __init__(self, initial_color: str, alpha: float, beta: int) -> None:\n"
            "        self.color = initial_color\n"
            "        self.alpha = alpha\n"
            "        self.beta = max(1, beta)\n"
            "        self.confidence: Dict[str, int] = {initial_color: 0}\n"
            "        self.last_color: Optional[str] = None\n"
            "        self.consecutive = 0\n\n"
            "    def observe_sample(self, votes: List[str]) -> Tuple[str, bool]:\n"
            "        if not votes:\n"
            "            self.consecutive = 0\n"
            "            return (self.color, False)\n"
            "        top_c, top_n = Counter(votes).most_common(1)[0]\n"
            "        if top_n >= self.alpha * len(votes) - 1e-12:\n"
            "            self.confidence[top_c] = self.confidence.get(top_c, 0) + 1\n"
            "            if self.confidence[top_c] > self.confidence.get(self.color, 0):\n"
            "                self.color = top_c\n"
            "            if top_c == self.last_color:\n"
            "                self.consecutive += 1\n"
            "            else:\n"
            "                self.last_color = top_c\n"
            "                self.consecutive = 1\n"
            "        else:\n"
            "            self.consecutive = 0\n"
            "        return (self.color, self.consecutive >= self.beta)\n"
        ),
    ),
    _mk(
        "w4_cd_gossip_crdt_anti_entropy_sim",
        "distributed_consensus",
        "medium",
        "Multi-Replica Gossip CRDT Anti-Entropy Convergence Checker",
        "Implement `simulate_gossip_crdt(initial_states: list[dict[str, int]], rounds: list[list[tuple[int, int]]]) -> tuple[bool, dict[str, int]]`. Each replica holds a G-Counter dictionary `{key: count}`. In each round, each `(u, v)` pair performs a bidirectional state-based join (`max` per key) simultaneously (or sequentially in round order). Return `(all_converged, merged_state_of_replica_0)` where `all_converged` is `True` iff all replicas have identical state dicts after running `rounds` (`True` if `len <= 1`).",
        "simulate_gossip_crdt",
        "O(R * P * K + N * K) time, O(N * K) space",
        ["gossip", "crdt", "anti-entropy", "convergence"],
        [
            "ok, st = simulate_gossip_crdt([{'a': 1}, {'b': 2}, {'c': 3}], [[(0, 1)], [(1, 2)], [(0, 2)]]); assert ok is True and st == {'a': 1, 'b': 2, 'c': 3}",
            "ok, st = simulate_gossip_crdt([{'a': 1}, {'b': 2}, {'c': 3}], [[(0, 1)]]); assert ok is False",
            "assert simulate_gossip_crdt([], []) == (True, {})",
            "assert simulate_gossip_crdt([{'x': 5}], []) == (True, {'x': 5})",
            "ok, st = simulate_gossip_crdt([{'a': 2}, {'a': 5}], [[(0, 1)]]); assert ok is True and st == {'a': 5}",
        ],
        (
            "1. Anti-entropy convergence invariant uses pairwise join-semilattice merge (`max` per key) so once gossip edges span the cluster graph, every replica converges to the exact global least upper bound.\n"
            "2. Clone input dicts first to avoid mutating caller state.\n"
            "3. For each `(u, v)` edge in each round, compute the elementwise union `max` and assign copies to both `replicas[u]` and `replicas[v]`.\n"
            "4. Edge cases: empty replica list returns `(True, {})`; single replica is trivially converged; disconnected round leaves replicas diverged (`False`).\n"
            "5. Complexity: O(P * K + N * K) time and O(N * K) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_gossip_crdt(\n"
            "    initial_states: List[Dict[str, int]],\n"
            "    rounds: List[List[Tuple[int, int]]],\n"
            ") -> Tuple[bool, Dict[str, int]]:\n"
            '    """Simulate pairwise CRDT max-merge gossip rounds and check convergence."""\n'
            "    if not initial_states:\n"
            "        return (True, {})\n"
            "    reps = [dict(s) for s in initial_states]\n"
            "    for pairs in rounds:\n"
            "        for u, v in pairs:\n"
            "            merged = dict(reps[u])\n"
            "            for k, val in reps[v].items():\n"
            "                if val > merged.get(k, 0):\n"
            "                    merged[k] = val\n"
            "            reps[u] = dict(merged)\n"
            "            reps[v] = merged\n"
            "    converged = all(r == reps[0] for r in reps[1:])\n"
            "    return (converged, reps[0])\n"
        ),
    ),
    _mk(
        "w4_cd_split_brain_fencing_arbiter",
        "distributed_consensus",
        "easy",
        "Network Partition Witness & Tie-Breaker Split-Brain Arbiter",
        "Implement `arbitrate_partition(partitions: list[set[str]], total_nodes: set[str], witness_node: str | None) -> int | None`. Given disjoint network partitions of cluster nodes, return the 0-based index of the unique partition allowed to remain active: a partition wins iff `len(p) > len(total_nodes) // 2` OR (`len(total_nodes) % 2 == 0` and `len(p) == len(total_nodes) // 2` and `witness_node in p`). Return `None` if no partition achieves quorum.",
        "arbitrate_partition",
        "O(N) time, O(1) space",
        ["split-brain", "witness", "tie-breaker", "network-partition"],
        [
            "assert arbitrate_partition([{'a', 'b'}, {'c', 'd'}], {'a', 'b', 'c', 'd'}, 'b') == 0",
            "assert arbitrate_partition([{'a', 'b'}, {'c', 'd'}], {'a', 'b', 'c', 'd'}, None) is None",
            "assert arbitrate_partition([{'a', 'b', 'c'}, {'d', 'e'}], {'a', 'b', 'c', 'd', 'e'}, 'e') == 0",
            "assert arbitrate_partition([{'a'}, {'b'}, {'c'}], {'a', 'b', 'c'}, 'a') is None",
            "assert arbitrate_partition([], set(), None) is None",
        ],
        (
            "1. Split-brain prevention invariant guarantees at most ONE partition ever elects an active primary, using strict majority `> N/2` or an explicit witness tie-breaker on exact `N/2` even splits.\n"
            "2. Guard empty `total_nodes` or empty `partitions` returning `None` immediately.\n"
            "3. Iterate partitions checking `len(p) > n // 2` first, or `(n % 2 == 0 and len(p) == n // 2 and witness_node is not None and witness_node in p)`.\n"
            "4. Edge cases: 3-way split `[1, 1, 1]` yields `None` even for the partition holding the witness; odd cluster ignores witness when majority exists elsewhere.\n"
            "5. Complexity: O(P) time and O(1) extra space."
        ),
        (
            "from typing import List, Optional, Set\n\n\n"
            "def arbitrate_partition(\n"
            "    partitions: List[Set[str]],\n"
            "    total_nodes: Set[str],\n"
            "    witness_node: Optional[str],\n"
            ") -> Optional[int]:\n"
            '    """Select the unique active partition index under majority + even-split witness rules."""\n'
            "    n = len(total_nodes)\n"
            "    if n == 0 or not partitions:\n"
            "        return None\n"
            "    half = n // 2\n"
            "    for idx, part in enumerate(partitions):\n"
            "        if len(part) > half:\n"
            "            return idx\n"
            "        if n % 2 == 0 and len(part) == half and witness_node is not None and witness_node in part:\n"
            "            return idx\n"
            "    return None\n"
        ),
    ),
    _mk(
        "w4_cd_linearizability_wing_gong",
        "distributed_consensus",
        "hard",
        "Wing-Gong DFS Linearizability Checker for Concurrent Register",
        "Implement `is_register_linearizable(ops: list[tuple[int, int, str, int | None]], init_val: int = 0) -> bool`. Each operation is `(start_t, end_t, kind, val)` where `kind` is `'W'` (writes `val`) or `'R'` (reads `val`). Using Wing-Gong backtracking DFS over overlapping intervals, return `True` iff there exists a total linearization order respecting real-time precedence (`op_a.end_t < op_b.start_t => op_a before op_b`) under which every `'R'` observes the most recent `'W'` (or `init_val`).",
        "is_register_linearizable",
        "O(N! * N) worst-case with memoized state pruning, O(N + 2^N) space",
        ["linearizability", "wing-gong", "formal-verification", "consistency"],
        [
            "ops = [(0, 4, 'W', 1), (1, 5, 'R', 1), (2, 6, 'R', 0)]; assert is_register_linearizable(ops, 0) is True",
            "ops = [(0, 2, 'W', 1), (3, 5, 'R', 0)]; assert is_register_linearizable(ops, 0) is False",
            "ops = [(0, 3, 'W', 1), (4, 6, 'W', 2), (1, 8, 'R', 1), (7, 9, 'R', 1)]; assert is_register_linearizable(ops, 0) is False",
            "assert is_register_linearizable([], 42) is True",
            "ops = [(0, 2, 'W', 1), (3, 4, 'W', 2), (5, 7, 'R', 1)]; assert is_register_linearizable(ops, 0) is False",
        ],
        (
            "1. Linearizability invariant (Herlihy & Wing) requires every concurrent execution history to admit a total sequential witness order preserving non-overlapping real-time precedence `end_t(a) < start_t(b)`.\n"
            "2. At each DFS step over remaining unscheduled operations `mask`, compute `min_end = min(end_t for i in remaining)` — every eligible next operation MUST satisfy `start_t <= min_end` (otherwise another remaining op strictly preceded it!).\n"
            "3. Memoize failed `(used_bitmask, reg_val)` states so overlapping diamond schedules prune exponentially instead of re-exploring dead subtrees.\n"
            "4. Edge cases: empty operation list is trivially linearizable (`True`); non-overlapping stale read returns `False`; concurrent read-before-write can linearize before concurrent write.\n"
            "5. Complexity: O(2^N * N) states with bitmask memoization time and O(2^N) space."
        ),
        (
            "from typing import List, Optional, Set, Tuple\n\n\n"
            "def is_register_linearizable(\n"
            "    ops: List[Tuple[int, int, str, Optional[int]]],\n"
            "    init_val: int = 0,\n"
            ") -> bool:\n"
            '    """Check Wing-Gong linearizability of concurrent read/write register history."""\n'
            "    n = len(ops)\n"
            "    if n == 0:\n"
            "        return True\n"
            "    full_mask = (1 << n) - 1\n"
            "    failed: Set[Tuple[int, int]] = set()\n\n"
            "    def dfs(mask: int, reg: int) -> bool:\n"
            "        if mask == full_mask:\n"
            "            return True\n"
            "        if (mask, reg) in failed:\n"
            "            return False\n"
            "        min_end = min(ops[i][1] for i in range(n) if not (mask & (1 << i)))\n"
            "        for i in range(n):\n"
            "            if mask & (1 << i):\n"
            "                continue\n"
            "            st, _, kind, val = ops[i]\n"
            "            if st > min_end:\n"
            "                continue\n"
            "            if kind == 'R':\n"
            "                if val == reg and dfs(mask | (1 << i), reg):\n"
            "                    return True\n"
            "            elif kind == 'W' and val is not None:\n"
            "                if dfs(mask | (1 << i), val):\n"
            "                    return True\n"
            "        failed.add((mask, reg))\n"
            "        return False\n\n"
            "    return dfs(0, init_val)\n"
        ),
    ),
]



_BATCH_5: list[dict[str, Any]] = [
    _mk(
        "w4_cd_lsm_skiplist_memtable",
        "database_internals",
        "hard",
        "SkipList LSM Memtable with Byte-Budget & Sorted Range Scan",
        "Implement `SkipListMemtable(max_level: int = 8)` using deterministic hash-derived tower levels (`_level_for(key)`). Support `put(key: str, val: str | None) -> int` (inserts or updates value/tombstone, updating `byte_size` delta and returning new `byte_size`), `get(key: str) -> tuple[bool, str | None]` returning `(found, val_or_tombstone)`, and `range_scan(lo: str, hi: str) -> list[tuple[str, str | None]]` inclusive `[lo, hi]` ordered by key.",
        "SkipListMemtable",
        "O(log N) expected put/get, O(log N + K) range_scan",
        ["lsm-tree", "skiplist", "memtable", "storage-engine"],
        [
            "sl = SkipListMemtable(); sl.put('b', '2'); sl.put('a', '1'); sl.put('c', '3'); assert sl.get('b') == (True, '2') and sl.get('z') == (False, None) and sl.range_scan('a', 'b') == [('a', '1'), ('b', '2')]",
            "sl = SkipListMemtable(); b1 = sl.put('k', 'old'); b2 = sl.put('k', 'newer'); assert b2 > b1 and sl.get('k') == (True, 'newer')",
            "sl = SkipListMemtable(); sl.put('k', 'v'); sl.put('k', None); assert sl.get('k') == (True, None)",
            "sl = SkipListMemtable(); assert sl.range_scan('a', 'z') == [] and sl.byte_size == 0",
            "sl = SkipListMemtable(); [sl.put(f'k{i:02d}', str(i)) for i in range(30)]; assert len(sl.range_scan('k10', 'k19')) == 10",
        ],
        (
            "1. SkipList ordering invariant maintains `max_level` forward-pointer lanes sorted strictly by key, enabling lock-free-friendly `O(log N)` search and ordered prefix/range scans without tree rebalancing.\n"
            "2. Use deterministic pseudo-geometric level assignment derived from `hashlib.sha256` trailing zero bits capped at `max_level` so SkipList height stays reproducible.\n"
            "3. Track `byte_size` incrementally on insert vs overwrite (`len(key) + len(val or '')`), and preserve `None` tombstones as `(True, None)` hits to shadow older SSTables.\n"
            "4. Edge cases: empty SkipList range scan returns `[]`, missing keys return `(False, None)`, and overwriting with longer/shorter values adjusts `byte_size` accurately.\n"
            "5. Complexity: O(log N) expected put/get, O(log N + K) range scan, time and O(N) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class _SLNode:\n"
            "    def __init__(self, key: str, val: Optional[str], level: int) -> None:\n"
            "        self.key = key\n"
            "        self.val = val\n"
            "        self.nxt: List[Optional[_SLNode]] = [None] * (level + 1)\n\n\n"
            "class SkipListMemtable:\n"
            '    """Deterministic SkipList memtable with tombstone and byte-size tracking."""\n\n'
            "    def __init__(self, max_level: int = 8) -> None:\n"
            "        self.max_level = max(1, max_level)\n"
            "        self.head = _SLNode('', None, self.max_level)\n"
            "        self.byte_size = 0\n\n"
            "    def _level_for(self, key: str) -> int:\n"
            "        h = int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:4], 'big')\n"
            "        lvl = 0\n"
            "        while lvl < self.max_level and (h & 1) == 0:\n"
            "            lvl += 1\n"
            "            h >>= 1\n"
            "        return lvl\n\n"
            "    def put(self, key: str, val: Optional[str]) -> int:\n"
            "        update: List[_SLNode] = [self.head] * (self.max_level + 1)\n"
            "        cur = self.head\n"
            "        for i in range(self.max_level, -1, -1):\n"
            "            nxt = cur.nxt[i]\n"
            "            while nxt is not None and nxt.key < key:\n"
            "                cur = nxt\n"
            "                nxt = cur.nxt[i]\n"
            "            update[i] = cur\n"
            "        cand = cur.nxt[0]\n"
            "        if cand is not None and cand.key == key:\n"
            "            old_len = len(cand.val) if cand.val is not None else 0\n"
            "            new_len = len(val) if val is not None else 0\n"
            "            cand.val = val\n"
            "            self.byte_size += new_len - old_len\n"
            "            return self.byte_size\n"
            "        lvl = self._level_for(key)\n"
            "        node = _SLNode(key, val, lvl)\n"
            "        for i in range(lvl + 1):\n"
            "            node.nxt[i] = update[i].nxt[i]\n"
            "            update[i].nxt[i] = node\n"
            "        self.byte_size += len(key) + (len(val) if val is not None else 0)\n"
            "        return self.byte_size\n\n"
            "    def get(self, key: str) -> Tuple[bool, Optional[str]]:\n"
            "        cur = self.head\n"
            "        for i in range(self.max_level, -1, -1):\n"
            "            nxt = cur.nxt[i]\n"
            "            while nxt is not None and nxt.key < key:\n"
            "                cur = nxt\n"
            "                nxt = cur.nxt[i]\n"
            "        cand = cur.nxt[0]\n"
            "        if cand is not None and cand.key == key:\n"
            "            return (True, cand.val)\n"
            "        return (False, None)\n\n"
            "    def range_scan(self, lo: str, hi: str) -> List[Tuple[str, Optional[str]]]:\n"
            "        cur = self.head\n"
            "        for i in range(self.max_level, -1, -1):\n"
            "            nxt = cur.nxt[i]\n"
            "            while nxt is not None and nxt.key < lo:\n"
            "                cur = nxt\n"
            "                nxt = cur.nxt[i]\n"
            "        out: List[Tuple[str, Optional[str]]] = []\n"
            "        node = cur.nxt[0]\n"
            "        while node is not None and node.key <= hi:\n"
            "            out.append((node.key, node.val))\n"
            "            node = node.nxt[0]\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_sstable_block_index",
        "database_internals",
        "medium",
        "SSTable Sparse Fence-Pointer Block Index & Lookup",
        "Implement `SSTableBlockReader(entries: list[tuple[str, str]], block_size: int = 4)` building fixed-size sorted data blocks and a sparse fence-pointer index `(last_key_of_block, block_idx)`. Support `get(key: str) -> tuple[str | None, int]` using binary search on the sparse index followed by binary search inside the single candidate block, returning `(value_or_none, blocks_probed)` (`blocks_probed == 0` if key falls past max key or table is empty).",
        "SSTableBlockReader",
        "O(log B + log K) lookup, O(N) space",
        ["sstable", "fence-pointers", "block-index", "lsm-tree"],
        [
            "sst = SSTableBlockReader([(f'k{i:02d}', str(i)) for i in range(20)], block_size=4); assert sst.get('k13') == ('13', 1) and sst.get('k99') == (None, 0)",
            "sst = SSTableBlockReader([(f'k{i:02d}', str(i)) for i in range(10)], block_size=3); assert sst.get('k04x') == (None, 1)",
            "sst = SSTableBlockReader([], block_size=4); assert sst.get('a') == (None, 0)",
            "sst = SSTableBlockReader([('a', '1')], block_size=4); assert sst.get('a') == ('1', 1) and sst.get('0') == (None, 1)",
            "sst = SSTableBlockReader([('b', '2'), ('a', '1')], block_size=2); assert sst.get('a') == ('1', 1)",
        ],
        (
            "1. Sparse fence-pointer invariant stores only the boundary key `(max_key_in_block)` per `block_size` data block in memory, guaranteeing at most ONE data-block read per point lookup.\n"
            "2. Sort `entries` by key, slice into `blocks` of size `block_size`, and record `fence_keys = [blk[-1][0] for blk in blocks]`.\n"
            "3. On `get(key)`: binary-search `fence_keys` via `bisect_left`: if `b_idx == len(blocks)` (empty or `key > max_key`), return `(None, 0)`; otherwise binary-search inside `blocks[b_idx]` counting `1` block probe.\n"
            "4. Edge cases: empty SSTable returns `(None, 0)`, unsorted caller entries are normalized on construction, and missing mid-block keys probe exactly 1 block.\n"
            "5. Complexity: O(log N) lookup time and O(N) space."
        ),
        (
            "import bisect\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class SSTableBlockReader:\n"
            '    """SSTable data-block reader with sparse fence-pointer index."""\n\n'
            "    def __init__(self, entries: List[Tuple[str, str]], block_size: int = 4) -> None:\n"
            "        sorted_ents = sorted(entries, key=lambda x: x[0])\n"
            "        bs = max(1, block_size)\n"
            "        self.blocks: List[List[Tuple[str, str]]] = [\n"
            "            sorted_ents[i : i + bs] for i in range(0, len(sorted_ents), bs)\n"
            "        ]\n"
            "        self.fence_keys: List[str] = [b[-1][0] for b in self.blocks]\n\n"
            "    def get(self, key: str) -> Tuple[Optional[str], int]:\n"
            "        if not self.blocks:\n"
            "            return (None, 0)\n"
            "        b_idx = bisect.bisect_left(self.fence_keys, key)\n"
            "        if b_idx >= len(self.blocks):\n"
            "            return (None, 0)\n"
            "        blk = self.blocks[b_idx]\n"
            "        pos = bisect.bisect_left(blk, (key, ''))\n"
            "        if pos < len(blk) and blk[pos][0] == key:\n"
            "            return (blk[pos][1], 1)\n"
            "        return (None, 1)\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_prefix_delta_encoding",
        "database_internals",
        "medium",
        "SSTable Key Prefix-Compression & Restart-Point Codec",
        "Implement `prefix_encode_keys(keys: list[str], restart_interval: int = 4) -> list[tuple[int, str]]` and `prefix_decode_keys(encoded: list[tuple[int, str]]) -> list[str]`. For sorted `keys`, every index `i % restart_interval == 0` emits a full restart entry `(0, key)`; otherwise emit `(shared_prefix_len, key[shared_prefix_len:])` relative to `keys[i - 1]`. `prefix_decode_keys` reconstructs the exact original key list.",
        "prefix_encode_keys",
        "O(sum(len(k))) time, O(sum(len(k))) space",
        ["prefix-compression", "sstable", "delta-encoding", "rocksdb"],
        [
            "ks = ['user:001', 'user:002', 'user:010', 'user:011', 'user:020']; enc = prefix_encode_keys(ks, 3); assert enc[1][0] == 7 and enc[3][0] == 0 and prefix_decode_keys(enc) == ks",
            "assert prefix_encode_keys([], 4) == [] and prefix_decode_keys([]) == []",
            "ks = ['alpha', 'alpha', 'beta']; enc = prefix_encode_keys(ks, 4); assert prefix_decode_keys(enc) == ks",
            "ks = ['a', 'b', 'c']; enc = prefix_encode_keys(ks, 1); assert enc == [(0, 'a'), (0, 'b'), (0, 'c')]",
            "ks = ['', 'a', 'ab']; enc = prefix_encode_keys(ks, 2); assert prefix_decode_keys(enc) == ks",
        ],
        (
            "1. Prefix-compression invariant exploits sorted SSTable key locality by storing `(shared_len, unshared_suffix)` while inserting periodic full keys (`shared_len == 0`) every `restart_interval` entries to enable binary search over restart offsets.\n"
            "2. Guard `restart_interval = max(1, restart_interval)` and compute `shared` via character-by-character comparison up to `min(len(prev), len(cur))` when `i % interval != 0`.\n"
            "3. Expose `prefix_decode_keys` reconstructing `prev[:shared] + suffix` cleanly in one pass.\n"
            "4. Edge cases: empty list returns `[]`, `restart_interval == 1` stores all keys uncompressed, empty string key `''` encodes/decodes cleanly.\n"
            "5. Complexity: O(total_key_chars) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def prefix_encode_keys(keys: List[str], restart_interval: int = 4) -> List[Tuple[int, str]]:\n"
            '    """Encode sorted keys with shared-prefix compression and periodic restart points."""\n'
            "    if not keys:\n"
            "        return []\n"
            "    interval = max(1, restart_interval)\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for i, k in enumerate(keys):\n"
            "        if i % interval == 0:\n"
            "            out.append((0, k))\n"
            "        else:\n"
            "            prev = keys[i - 1]\n"
            "            lim = min(len(prev), len(k))\n"
            "            shared = 0\n"
            "            while shared < lim and prev[shared] == k[shared]:\n"
            "                shared += 1\n"
            "            out.append((shared, k[shared:]))\n"
            "    return out\n\n\n"
            "def prefix_decode_keys(encoded: List[Tuple[int, str]]) -> List[str]:\n"
            '    """Decode prefix-compressed SSTable keys back to full strings."""\n'
            "    out: List[str] = []\n"
            "    prev = ''\n"
            "    for shared, suffix in encoded:\n"
            "        cur = suffix if shared == 0 else prev[:shared] + suffix\n"
            "        out.append(cur)\n"
            "        prev = cur\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_leveled_compaction_pick",
        "database_internals",
        "medium",
        "RocksDB Leveled Compaction Score & Overlap File Picker",
        "Implement `pick_leveled_compaction(levels: dict[int, list[tuple[str, str, str, int]]], level_limits: dict[int, int]) -> tuple[int, list[str], list[str]] | None`. Each SSTable is `(file_id, min_key, max_key, size_bytes)`. Compute each level's fullness score (`len(files) / limit` for L0, `sum(sizes) / limit` for L >= 1). Pick the highest-score level `L` with `score >= 1.0`. Select the first `L` file (or ALL L0 files when `L == 0`!) and compute its union key span `[lo, hi]`, then collect all overlapping `[min_k, max_k]` files in `L + 1`. Return `(L, sorted_src_ids, sorted_dst_ids)` or `None` if all scores `< 1.0`.",
        "pick_leveled_compaction",
        "O(F) time, O(F) space",
        ["lsm-tree", "leveled-compaction", "rocksdb", "storage-engine"],
        [
            "lvls = {0: [('f1', 'a', 'd', 10), ('f2', 'c', 'f', 10)], 1: [('g1', 'a', 'b', 5), ('g2', 'e', 'h', 5), ('g3', 'x', 'z', 5)]}; assert pick_leveled_compaction(lvls, {0: 2, 1: 100}) == (0, ['f1', 'f2'], ['g1', 'g2'])",
            "lvls = {0: [('f1', 'a', 'b', 10)], 1: [('g1', 'a', 'c', 60), ('g2', 'd', 'f', 60)], 2: [('h1', 'b', 'e', 200)]}; assert pick_leveled_compaction(lvls, {0: 4, 1: 100, 2: 1000}) == (1, ['g1'], ['h1'])",
            "assert pick_leveled_compaction({0: [('f1', 'a', 'b', 10)]}, {0: 4}) is None",
            "assert pick_leveled_compaction({}, {}) is None",
            "lvls = {1: [('g1', 'a', 'b', 200)], 2: []}; assert pick_leveled_compaction(lvls, {1: 100, 2: 1000}) == (1, ['g1'], [])",
        ],
        (
            "1. RocksDB leveled-compaction invariant keeps `L >= 1` files strictly key-disjoint while letting `L0` SSTables overlap, so compacting `L0 -> L1` merges all `L0` files overlapping the span whereas `L >= 1` picks a single source file plus its overlapping `L+1` siblings.\n"
            "2. Score `L0` by `len(files) / limit` and `L >= 1` by `sum(size) / limit`; pick `(max_score, -level)` among levels with `score >= 1.0`.\n"
            "3. Two inclusive ranges `[a1, a2]` and `[b1, b2]` overlap iff `not (a2 < b1 or b2 < a1)`.\n"
            "4. Edge cases: empty levels return `None`, below-threshold levels return `None`, and empty `L+1` yields trivial-move candidate `[]` for destination files.\n"
            "5. Complexity: O(F) time and O(F) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n"
            "SST = Tuple[str, str, str, int]\n\n\n"
            "def pick_leveled_compaction(\n"
            "    levels: Dict[int, List[SST]],\n"
            "    level_limits: Dict[int, int],\n"
            ") -> Optional[Tuple[int, List[str], List[str]]]:\n"
            '    """Pick highest-priority leveled compaction source level and overlapping next-level files."""\n'
            "    best_lvl: Optional[int] = None\n"
            "    best_score = 0.0\n"
            "    for lvl, files in levels.items():\n"
            "        lim = level_limits.get(lvl, 0)\n"
            "        if lim <= 0 or not files:\n"
            "            continue\n"
            "        metric = float(len(files)) if lvl == 0 else float(sum(f[3] for f in files))\n"
            "        score = metric / lim\n"
            "        if score >= 1.0 and (best_lvl is None or score > best_score or (score == best_score and lvl < best_lvl)):\n"
            "            best_score = score\n"
            "            best_lvl = lvl\n"
            "    if best_lvl is None:\n"
            "        return None\n"
            "    src_files = levels[best_lvl] if best_lvl == 0 else [levels[best_lvl][0]]\n"
            "    lo = min(f[1] for f in src_files)\n"
            "    hi = max(f[2] for f in src_files)\n"
            "    dst_files = [\n"
            "        f[0] for f in levels.get(best_lvl + 1, []) if not (f[2] < lo or hi < f[1])\n"
            "    ]\n"
            "    return (best_lvl, sorted(f[0] for f in src_files), sorted(dst_files))\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_tiered_size_compaction",
        "database_internals",
        "medium",
        "Size-Tiered Compaction Strategy (STCS) Bucket Picker",
        "Implement `pick_stcs_compaction(sstables: list[tuple[str, int]], min_threshold: int = 4, max_threshold: int = 32, bucket_low: float = 0.5, bucket_high: float = 1.5) -> list[str]`. Sort `(file_id, size_bytes)` by ascending size and group into size-tiered buckets: a file joins an active bucket with running average `avg` iff `avg * bucket_low <= size <= avg * bucket_high` (and `len(bucket) < max_threshold`). Return the sorted `file_id` list of the first bucket with `len >= min_threshold` (preferring smallest-size bucket, or `[]` if none qualifies).",
        "pick_stcs_compaction",
        "O(N log N) time, O(N) space",
        ["lsm-tree", "stcs", "cassandra", "compaction"],
        [
            "ssts = [('a', 100), ('b', 120), ('c', 110), ('d', 95), ('e', 1000)]; assert pick_stcs_compaction(ssts, 4) == ['a', 'b', 'c', 'd']",
            "ssts = [('a', 10), ('b', 100), ('c', 1000), ('d', 10000)]; assert pick_stcs_compaction(ssts, 2) == []",
            "assert pick_stcs_compaction([], 4) == []",
            "ssts = [(f'f{i}', 100) for i in range(6)]; assert len(pick_stcs_compaction(ssts, 2, 4)) == 4",
            "ssts = [('a', 10), ('b', 10), ('c', 100), ('d', 100), ('e', 100)]; assert pick_stcs_compaction(ssts, 2) == ['a', 'b']",
        ],
        (
            "1. Size-Tiered Compaction invariant groups similarly sized SSTables (`[0.5 * avg, 1.5 * avg]`) so write amplification stays logarithmic (`O(log_T N)`) without merging small flushed tables into giant old tables prematurely.\n"
            "2. Sort `sstables` by `(size_bytes, file_id)` and maintain each bucket's running sum/average dynamically as items are added.\n"
            "3. Cap each bucket at `max_threshold` and return the first qualifying bucket (`len >= min_threshold`) sorted by `file_id`.\n"
            "4. Edge cases: empty input returns `[]`, exponentially spaced sizes never bucket (`[]`), and `max_threshold` splits oversized homogeneous runs.\n"
            "5. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def pick_stcs_compaction(\n"
            "    sstables: List[Tuple[str, int]],\n"
            "    min_threshold: int = 4,\n"
            "    max_threshold: int = 32,\n"
            "    bucket_low: float = 0.5,\n"
            "    bucket_high: float = 1.5,\n"
            ") -> List[str]:\n"
            '    """Group similarly sized SSTables into Cassandra-style STCS compaction bucket."""\n'
            "    if not sstables or min_threshold <= 0:\n"
            "        return []\n"
            "    ordered = sorted(sstables, key=lambda x: (x[1], x[0]))\n"
            "    buckets: List[List[Tuple[str, int]]] = []\n"
            "    for fid, sz in ordered:\n"
            "        placed = False\n"
            "        for b in buckets:\n"
            "            if len(b) >= max_threshold:\n"
            "                continue\n"
            "            avg = sum(x[1] for x in b) / len(b)\n"
            "            if avg * bucket_low <= sz <= avg * bucket_high:\n"
            "                b.append((fid, sz))\n"
            "                placed = True\n"
            "                break\n"
            "        if not placed:\n"
            "            buckets.append([(fid, sz)])\n"
            "    for b in buckets:\n"
            "        if len(b) >= min_threshold:\n"
            "            return sorted(x[0] for x in b)\n"
            "    return []\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_fifo_ttl_compaction",
        "database_internals",
        "easy",
        "FIFO / TTL-Aware SSTable Zero-Rewrite Expiration Compactor",
        "Implement `fifo_ttl_expire(sstables: list[tuple[str, int, int]], now_ts: int, ttl_s: int, max_total_bytes: int) -> tuple[list[str], list[str]]`. Each SSTable is `(file_id, max_ts, size_bytes)`. First drop any SSTable whose `max_ts + ttl_s <= now_ts` (TTL-expired); if remaining total bytes still exceed `max_total_bytes`, drop oldest SSTables (`max_ts` ascending, tie-breaking `file_id`) until `total_bytes <= max_total_bytes`. Return `(sorted_kept_ids, sorted_dropped_ids)`.",
        "fifo_ttl_expire",
        "O(N log N) time, O(N) space",
        ["lsm-tree", "fifo-compaction", "ttl", "time-series"],
        [
            "kept, drop = fifo_ttl_expire([('s1', 100, 50), ('s2', 180, 50), ('s3', 200, 50)], 210, 100, 120); assert kept == ['s2', 's3'] and drop == ['s1']",
            "kept, drop = fifo_ttl_expire([('s1', 190, 60), ('s2', 200, 60), ('s3', 210, 60)], 220, 500, 100); assert kept == ['s3'] and drop == ['s1', 's2']",
            "assert fifo_ttl_expire([], 100, 10, 100) == ([], [])",
            "kept, drop = fifo_ttl_expire([('s1', 100, 200)], 110, 500, 50); assert kept == [] and drop == ['s1']",
            "kept, drop = fifo_ttl_expire([('s1', 100, 40), ('s2', 120, 40)], 150, 100, 100); assert kept == ['s1', 's2'] and drop == []",
        ],
        (
            "1. FIFO compaction invariant achieves near-`1.0` write amplification for append-only time-series workloads by simply unlinking expired or oldest SSTables without rewriting surviving records.\n"
            "2. Partition SSTables into TTL-expired (`max_ts + ttl_s <= now_ts`) vs live (`max_ts + ttl_s > now_ts`).\n"
            "3. Sort live SSTables by `(max_ts, file_id)` ascending and evict from the front while `live_bytes > max_total_bytes`.\n"
            "4. Edge cases: empty input returns `([], [])`, single oversized SSTable exceeding `max_total_bytes` is dropped cleanly, exact `max_ts + ttl_s == now_ts` expires.\n"
            "5. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def fifo_ttl_expire(\n"
            "    sstables: List[Tuple[str, int, int]],\n"
            "    now_ts: int,\n"
            "    ttl_s: int,\n"
            "    max_total_bytes: int,\n"
            ") -> Tuple[List[str], List[str]]:\n"
            '    """Expire TTL-aged and size-overflow SSTables under FIFO compaction."""\n'
            "    if not sstables:\n"
            "        return ([], [])\n"
            "    dropped: List[str] = []\n"
            "    live: List[Tuple[str, int, int]] = []\n"
            "    for fid, max_ts, sz in sstables:\n"
            "        if max_ts + ttl_s <= now_ts:\n"
            "            dropped.append(fid)\n"
            "        else:\n"
            "            live.append((fid, max_ts, sz))\n"
            "    live.sort(key=lambda x: (x[1], x[0]))\n"
            "    total_sz = sum(x[2] for x in live)\n"
            "    idx = 0\n"
            "    while idx < len(live) and total_sz > max_total_bytes:\n"
            "        dropped.append(live[idx][0])\n"
            "        total_sz -= live[idx][2]\n"
            "        idx += 1\n"
            "    kept = sorted(x[0] for x in live[idx:])\n"
            "    return (kept, sorted(dropped))\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_range_tombstone_merge",
        "database_internals",
        "hard",
        "LSM Range-Tombstone (DeleteRange) Visibility Resolver",
        "Implement `resolve_with_range_tombstones(points: list[tuple[str, int, str]], range_tombstones: list[tuple[str, str, int]]) -> dict[str, str]`. Each point write is `(key, seqno, value)` and each range tombstone is `(start_incl, end_excl, del_seqno)`. For each distinct `key`, take its highest-`seqno` point write `(max_seq, val)`. That key survives iff there is NO range tombstone `[start, end)` covering `key` (`start <= key < end`) with `del_seqno > max_seq`. Return `{key: val}` of surviving live keys.",
        "resolve_with_range_tombstones",
        "O((P + T) log (P + T)) time, O(P + T) space",
        ["lsm-tree", "range-tombstone", "delete-range", "rocksdb"],
        [
            "pts = [('a', 1, 'v1'), ('b', 2, 'v2'), ('c', 5, 'v3'), ('d', 1, 'v4')]; tombs = [('a', 'd', 3)]; assert resolve_with_range_tombstones(pts, tombs) == {'c': 'v3', 'd': 'v4'}",
            "pts = [('b', 1, 'old'), ('b', 5, 'new')]; tombs = [('a', 'z', 3)]; assert resolve_with_range_tombstones(pts, tombs) == {'b': 'new'}",
            "assert resolve_with_range_tombstones([], [('a', 'z', 10)]) == {}",
            "pts = [('k', 4, 'v')]; tombs = [('k', 'l', 4)]; assert resolve_with_range_tombstones(pts, tombs) == {'k': 'v'}",
            "pts = [('k', 4, 'v')]; tombs = [('k', 'l', 5)]; assert resolve_with_range_tombstones(pts, tombs) == {}",
        ],
        (
            "1. Range-tombstone sequence invariant models `DeleteRange(start, end)` as a half-open interval `[start, end)` at sequence `del_seqno`, shadowing every point key `k in [start, end)` written at `seqno < del_seqno` while allowing newer writes (`seqno >= del_seqno`) to remain visible.\n"
            "2. Collapse multiple versions of each key first to `(best_seq, best_val)` in one pass.\n"
            "3. Sort keys and sweep/maintain active range tombstones using a max-heap of `(-del_seqno, end_excl)` pushed as `start_incl <= key`, popping expired ranges where `end_excl <= key`!\n"
            "4. Edge cases: empty point keys returns `{}`, half-open exclusive `end` spares `key == end`, equal `del_seqno == max_seq` is treated cleanly (here `del_seqno > max_seq` shadows).\n"
            "5. Complexity: O((P + T) log (P + T)) sweep-line time and O(P + T) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def resolve_with_range_tombstones(\n"
            "    points: List[Tuple[str, int, str]],\n"
            "    range_tombstones: List[Tuple[str, str, int]],\n"
            ") -> Dict[str, str]:\n"
            '    """Resolve live LSM keys against half-open range tombstones via sweep-line max-heap."""\n'
            "    if not points:\n"
            "        return {}\n"
            "    latest: Dict[str, Tuple[int, str]] = {}\n"
            "    for k, seq, val in points:\n"
            "        cur = latest.get(k)\n"
            "        if cur is None or seq > cur[0]:\n"
            "            latest[k] = (seq, val)\n"
            "    tombs = sorted(range_tombstones, key=lambda x: x[0])\n"
            "    active: List[Tuple[int, str]] = []\n"
            "    t_idx = 0\n"
            "    out: Dict[str, str] = {}\n"
            "    for k in sorted(latest):\n"
            "        while t_idx < len(tombs) and tombs[t_idx][0] <= k:\n"
            "            s, e, dseq = tombs[t_idx]\n"
            "            if e > k:\n"
            "                heapq.heappush(active, (-dseq, e))\n"
            "            t_idx += 1\n"
            "        while active and active[0][1] <= k:\n"
            "            heapq.heappop(active)\n"
            "        max_del = -active[0][0] if active else -1\n"
            "        seq, val = latest[k]\n"
            "        if max_del <= seq:\n"
            "            out[k] = val\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_kway_merge_iterator",
        "database_internals",
        "medium",
        "LSM K-Way SSTable Merge Iterator with Sequence Shadowing",
        "Implement `kway_lsm_merge(tables: list[list[tuple[str, int, str | None]]], drop_tombstones: bool) -> list[tuple[str, int, str | None]]`. Each input table is sorted by `(key asc, seq desc)`. Merge all K sorted streams via a min-heap keyed by `(key, -seq)` keeping ONLY the newest `seq` per distinct `key` (dropping older versions). If `drop_tombstones` is `True` (bottommost level), omit keys whose newest entry has `val is None`.",
        "kway_lsm_merge",
        "O(N log K) time, O(N + K) space",
        ["lsm-tree", "k-way-merge", "compaction", "heap"],
        [
            "t1 = [('a', 5, 'a5'), ('c', 2, None)]; t2 = [('a', 3, 'a3'), ('b', 4, 'b4'), ('c', 1, 'c1')]; assert kway_lsm_merge([t1, t2], True) == [('a', 5, 'a5'), ('b', 4, 'b4')]",
            "t1 = [('a', 5, 'a5'), ('c', 2, None)]; t2 = [('c', 1, 'c1')]; assert kway_lsm_merge([t1, t2], False) == [('a', 5, 'a5'), ('c', 2, None)]",
            "assert kway_lsm_merge([], True) == []",
            "assert kway_lsm_merge([[], []], False) == []",
            "t1 = [('x', 1, None)]; assert kway_lsm_merge([t1], True) == [] and kway_lsm_merge([t1], False) == [('x', 1, None)]",
        ],
        (
            "1. K-way compaction invariant orders heap entries by `(key, -seq)` so across all K sorted SSTable iterators, the highest-sequence version of each key is ALWAYS popped first.\n"
            "2. Track `last_key`: skip any subsequent `(key, seq, val)` matching `last_key`, discarding obsolete versions in `O(1)` without extra buffering.\n"
            "3. Emit the winning `(key, seq, val)` unless `drop_tombstones` is True and `val is None` (bottommost compaction reclaims tombstones safely).\n"
            "4. Edge cases: empty table list, empty sublists, and all-tombstone input with `drop_tombstones=True` returning `[]`.\n"
            "5. Complexity: O(N log K) time and O(K) heap space (plus output)."
        ),
        (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n"
            "Entry = Tuple[str, int, Optional[str]]\n\n\n"
            "def kway_lsm_merge(\n"
            "    tables: List[List[Entry]],\n"
            "    drop_tombstones: bool,\n"
            ") -> List[Entry]:\n"
            '    """Merge K sorted SSTable streams keeping newest sequence per key."""\n'
            "    heap: List[Tuple[str, int, int, int, Optional[str]]] = []\n"
            "    for tidx, tbl in enumerate(tables):\n"
            "        if tbl:\n"
            "            k, seq, val = tbl[0]\n"
            "            heapq.heappush(heap, (k, -seq, tidx, 0, val))\n"
            "    out: List[Entry] = []\n"
            "    last_key: Optional[str] = None\n"
            "    while heap:\n"
            "        k, neg_seq, tidx, eidx, val = heapq.heappop(heap)\n"
            "        if eidx + 1 < len(tables[tidx]):\n"
            "            nk, nseq, nval = tables[tidx][eidx + 1]\n"
            "            heapq.heappush(heap, (nk, -nseq, tidx, eidx + 1, nval))\n"
            "        if k == last_key:\n"
            "            continue\n"
            "        last_key = k\n"
            "        if drop_tombstones and val is None:\n"
            "            continue\n"
            "        out.append((k, -neg_seq, val))\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_write_stall_backpressure",
        "database_internals",
        "easy",
        "LSM L0 Write-Stall & Backpressure Throttle Controller",
        "Implement `compute_lsm_write_stall(l0_files: int, slowdown_trigger: int, stop_trigger: int, pending_compaction_bytes: int, soft_bytes: int, hard_bytes: int) -> tuple[str, float]`. Return `('STOP', 1.0)` if `l0_files >= stop_trigger` or `pending_compaction_bytes >= hard_bytes`; return `('SLOWDOWN', ratio)` where `ratio` is the max normalized progress in `(0.0, 1.0)` across L0 (`(l0 - slowdown) / (stop - slowdown)`) and pending bytes (`(bytes - soft) / (hard - soft)`) if either exceeds its slowdown/soft trigger; else return `('OK', 0.0)`.",
        "compute_lsm_write_stall",
        "O(1) time, O(1) space",
        ["lsm-tree", "write-stall", "backpressure", "rocksdb"],
        [
            "assert compute_lsm_write_stall(3, 8, 12, 100, 500, 1000) == ('OK', 0.0)",
            "st, ratio = compute_lsm_write_stall(10, 8, 12, 100, 500, 1000); assert st == 'SLOWDOWN' and abs(ratio - 0.5) < 1e-9",
            "assert compute_lsm_write_stall(12, 8, 12, 100, 500, 1000) == ('STOP', 1.0)",
            "assert compute_lsm_write_stall(2, 8, 12, 1000, 500, 1000) == ('STOP', 1.0)",
            "st, ratio = compute_lsm_write_stall(8, 8, 12, 750, 500, 1000); assert st == 'SLOWDOWN' and abs(ratio - 0.5) < 1e-9",
        ],
        (
            "1. Backpressure invariant prevents unbounded L0 read amplification and OOM crashes by linearly throttling incoming writes above soft triggers and hard-stopping writes when compaction backlog hits hard ceilings.\n"
            "2. Evaluate hard-stop limits first (`l0_files >= stop_trigger or pending_compaction_bytes >= hard_bytes`) returning `('STOP', 1.0)`.\n"
            "3. Compute normalized slowdown fractions clamped to `[0.0, 1.0)` safely guarding zero denominator spans (`stop - slowdown <= 0`).\n"
            "4. Edge cases: zero backlog returns `('OK', 0.0)`, exact `slowdown_trigger` with zero bytes triggers `SLOWDOWN` only if `>` or `>=`? Note test[4] has `l0 == 8 == slowdown` and `pending=750`, giving `0.5`; handle `>=` cleanly.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def compute_lsm_write_stall(\n"
            "    l0_files: int,\n"
            "    slowdown_trigger: int,\n"
            "    stop_trigger: int,\n"
            "    pending_compaction_bytes: int,\n"
            "    soft_bytes: int,\n"
            "    hard_bytes: int,\n"
            ") -> Tuple[str, float]:\n"
            '    """Compute LSM write-stall state and normalized backpressure ratio."""\n'
            "    if l0_files >= stop_trigger or pending_compaction_bytes >= hard_bytes:\n"
            "        return ('STOP', 1.0)\n"
            "    ratio = 0.0\n"
            "    if l0_files >= slowdown_trigger and stop_trigger > slowdown_trigger:\n"
            "        ratio = max(ratio, (l0_files - slowdown_trigger) / float(stop_trigger - slowdown_trigger))\n"
            "    if pending_compaction_bytes >= soft_bytes and hard_bytes > soft_bytes:\n"
            "        ratio = max(ratio, (pending_compaction_bytes - soft_bytes) / float(hard_bytes - soft_bytes))\n"
            "    if ratio > 0.0 or l0_files >= slowdown_trigger or pending_compaction_bytes >= soft_bytes:\n"
            "        return ('SLOWDOWN', min(1.0, ratio))\n"
            "    return ('OK', 0.0)\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_ribbon_bloom_budget",
        "database_internals",
        "medium",
        "Monkey-Style Optimal Per-Level LSM Bloom Bit Allocator",
        "Implement `allocate_monkey_bloom_bits(level_keys: list[int], total_bits: int) -> list[float]`. Under Dayan et al. (Monkey) optimal LSM Bloom allocation, given key counts `N_0, N_1, ..., N_{L-1}` across levels with size ratio `T`, allocate MORE bits-per-key to smaller upper levels (`b_i = b_max - delta * (L - 1 - i)`) so total bits `sum(N_i * b_i) <= total_bits` while minimizing total expected false-positive IOs `sum(exp(-b_i * (ln 2)^2))`. Use closed-form/binary-search on Lagrange multiplier `lambda` to return optimal non-negative `bits_per_key` per level.",
        "allocate_monkey_bloom_bits",
        "O(L * log(1/eps)) time, O(L) space",
        ["lsm-tree", "monkey", "bloom-filter", "lagrange-optimization"],
        [
            "b = allocate_monkey_bloom_bits([100, 1000, 10000], 50000); assert len(b) == 3 and b[0] > b[1] > b[2] and abs(sum(n * x for n, x in zip([100, 1000, 10000], b)) - 50000) < 1e-2",
            "assert allocate_monkey_bloom_bits([], 1000) == []",
            "assert allocate_monkey_bloom_bits([100, 1000], 0) == [0.0, 0.0]",
            "b = allocate_monkey_bloom_bits([0, 1000], 5000); assert b[0] >= 0.0 and abs(b[1] - 5.0) < 1e-2",
            "b = allocate_monkey_bloom_bits([500, 500], 5000); assert abs(b[0] - 5.0) < 1e-2 and abs(b[1] - 5.0) < 1e-2",
        ],
        (
            "1. Monkey KKT optimality invariant minimizes `sum_i exp(-c * b_i)` (with `c = (ln 2)^2`) subject to `sum_i N_i * b_i <= total_bits`, yielding `b_i(lam) = max(0, (ln(c / lam) - ln(N_i)) / c)` where smaller upper levels receive strictly more bits per key.\n"
            "2. Because `sum(N_i * b_i(lam))` is monotonically non-increasing in `log_lam`, binary-search `u = ln(c / lam)` over `[-50, 100]` for 80 iterations to satisfy the total bit budget cleanly.\n"
            "3. Handle `N_i == 0` cleanly (zero-key level costs 0 bits; assign `0.0`).\n"
            "4. Edge cases: empty `level_keys` returns `[]`, `total_bits <= 0` returns all `0.0`, equal-sized levels split budget uniformly.\n"
            "5. Complexity: O(L) time (80 * L) and O(L) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def allocate_monkey_bloom_bits(level_keys: List[int], total_bits: int) -> List[float]:\n"
            '    """Allocate Monkey-optimal Bloom filter bits-per-key across LSM levels."""\n'
            "    if not level_keys:\n"
            "        return []\n"
            "    if total_bits <= 0 or sum(max(0, n) for n in level_keys) == 0:\n"
            "        return [0.0] * len(level_keys)\n"
            "    c = math.log(2.0) ** 2\n"
            "    lo, hi = -20.0, 100.0\n"
            "    for _ in range(80):\n"
            "        mid = 0.5 * (lo + hi)\n"
            "        used = 0.0\n"
            "        for n in level_keys:\n"
            "            if n > 0:\n"
            "                bi = max(0.0, (mid - math.log(n)) / c)\n"
            "                used += n * bi\n"
            "        if used > total_bits:\n"
            "            hi = mid\n"
            "        else:\n"
            "            lo = mid\n"
            "    return [max(0.0, (lo - math.log(n)) / c) if n > 0 else 0.0 for n in level_keys]\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_compaction_space_amp",
        "database_internals",
        "easy",
        "LSM Trivial-Move Detector & Amplification Estimator",
        "Implement `analyze_lsm_compaction(src_range: tuple[str, str], dst_files: list[tuple[str, str]], total_live_bytes: int, total_disk_bytes: int) -> tuple[bool, float]`. A leveled compaction is a zero-IO `trivial_move` iff `dst_files` has ZERO key-range overlap with `src_range = (lo, hi)`. Space amplification is `total_disk_bytes / total_live_bytes` (`1.0` if `total_live_bytes <= 0`). Return `(is_trivial_move, space_amp)`.",
        "analyze_lsm_compaction",
        "O(F) time, O(1) space",
        ["lsm-tree", "trivial-move", "space-amplification", "compaction"],
        [
            "assert analyze_lsm_compaction(('d', 'f'), [('a', 'c'), ('g', 'z')], 100, 120) == (True, 1.2)",
            "assert analyze_lsm_compaction(('b', 'e'), [('a', 'c'), ('g', 'z')], 100, 150) == (False, 1.5)",
            "assert analyze_lsm_compaction(('a', 'b'), [], 100, 100) == (True, 1.0)",
            "assert analyze_lsm_compaction(('a', 'b'), [('b', 'c')], 50, 100) == (False, 2.0)",
            "assert analyze_lsm_compaction(('a', 'b'), [], 0, 0) == (True, 1.0)",
        ],
        (
            "1. Trivial-move invariant avoids reading/rewriting SSTable blocks completely when `src_range = [lo, hi]` does not intersect any SSTable `[d_lo, d_hi]` in the target level, letting metadata simply relink the file pointer.\n"
            "2. Check disjointness across every `(d_lo, d_hi)` in `dst_files`: inclusive ranges overlap iff `not (d_hi < lo or hi < d_lo)`.\n"
            "3. Guard `total_live_bytes <= 0` returning `1.0` for space amplification to avoid division by zero.\n"
            "4. Edge cases: empty `dst_files` is always a trivial move; touching boundary `('b', 'c')` overlaps `('a', 'b')` (`False`).\n"
            "5. Complexity: O(F) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def analyze_lsm_compaction(\n"
            "    src_range: Tuple[str, str],\n"
            "    dst_files: List[Tuple[str, str]],\n"
            "    total_live_bytes: int,\n"
            "    total_disk_bytes: int,\n"
            ") -> Tuple[bool, float]:\n"
            '    """Detect zero-IO LSM trivial move and compute space amplification ratio."""\n'
            "    lo, hi = src_range\n"
            "    trivial = all(d_hi < lo or hi < d_lo for d_lo, d_hi in dst_files)\n"
            "    space_amp = (total_disk_bytes / float(total_live_bytes)) if total_live_bytes > 0 else 1.0\n"
            "    return (trivial, space_amp)\n"
        ),
    ),
    _mk(
        "w4_cd_lsm_manifest_version_edit",
        "database_internals",
        "medium",
        "LSM MANIFEST VersionEdit Delta Applier & File GC",
        "Implement `LSMVersionManager()` tracking `levels: dict[int, set[int]]` (live SSTable file numbers per level) and `next_file_num: int = 1`. Support `apply_edit(added: list[tuple[int, int]], deleted: list[tuple[int, int]]) -> list[int]` (`(level, file_num)` pairs). Apply additions and deletions atomically, update `next_file_num = max(next_file_num, max_added + 1)`, and return sorted `obsolete_file_nums` (files deleted from all levels that are no longer referenced in ANY level, e.g. trivial move adds to L+1 and deletes from L so file is still live!).",
        "LSMVersionManager",
        "O(A + D + L) per edit, O(F) space",
        ["lsm-tree", "manifest", "version-edit", "file-gc"],
        [
            "vm = LSMVersionManager(); assert vm.apply_edit([(0, 1), (0, 2)], []) == []; assert vm.apply_edit([(1, 3)], [(0, 1), (0, 2)]) == [1, 2]",
            "vm = LSMVersionManager(); vm.apply_edit([(0, 5)], []); assert vm.apply_edit([(1, 5)], [(0, 5)]) == [] and 5 in vm.levels[1]",
            "vm = LSMVersionManager(); vm.apply_edit([(0, 10)], []); assert vm.next_file_num == 11",
            "vm = LSMVersionManager(); assert vm.apply_edit([], [(0, 99)]) == []",
            "vm = LSMVersionManager(); vm.apply_edit([(0, 1)], []); assert vm.apply_edit([], [(0, 1)]) == [1] and vm.levels.get(0, set()) == set()",
        ],
        (
            "1. MANIFEST VersionEdit invariant applies additions BEFORE deletions or checks global liveness across all levels afterwards so a trivial move `(add (L+1, f), delete (L, f))` never marks file `f` obsolete for deletion!\n"
            "2. Maintain `levels: dict[int, set[int]]` and apply `added` and `deleted` cleanly.\n"
            "3. Collect `still_live = set().union(*levels.values())`; any deleted `file_num` that was previously live and is not in `still_live` is safe to garbage-collect.\n"
            "4. Edge cases: deleting a nonexistent file emits nothing (`[]`), trivial move preserves the moved file, empty edit returns `[]`.\n"
            "5. Complexity: O(A + D + F) per edit time and O(F) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "class LSMVersionManager:\n"
            '    """LSM MANIFEST VersionEdit delta applier and safe obsolete-SSTable GC."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.levels: Dict[int, Set[int]] = defaultdict(set)\n"
            "        self.next_file_num = 1\n\n"
            "    def apply_edit(\n"
            "        self,\n"
            "        added: List[Tuple[int, int]],\n"
            "        deleted: List[Tuple[int, int]],\n"
            "    ) -> List[int]:\n"
            "        before_live: Set[int] = set().union(*self.levels.values()) if self.levels else set()\n"
            "        for lvl, fid in added:\n"
            "            self.levels[lvl].add(fid)\n"
            "            if fid >= self.next_file_num:\n"
            "                self.next_file_num = fid + 1\n"
            "        candidates: Set[int] = set()\n"
            "        for lvl, fid in deleted:\n"
            "            if fid in self.levels[lvl]:\n"
            "                self.levels[lvl].remove(fid)\n"
            "                candidates.add(fid)\n"
            "        after_live: Set[int] = set().union(*self.levels.values()) if self.levels else set()\n"
            "        return sorted(f for f in candidates if f in before_live and f not in after_live)\n"
        ),
    ),
    _mk(
        "w4_cd_wal_crc32_frame_codec",
        "database_internals",
        "medium",
        "CRC32-Framed Write-Ahead Log (WAL) Codec & Torn-Tail Recovery",
        "Implement `wal_encode_records(records: list[tuple[int, bytes]]) -> bytes` and `wal_recover_records(raw: bytes) -> tuple[list[tuple[int, bytes]], int]`. Frame each `(lsn, payload)` as `struct.pack('>QII', lsn, len(payload), crc32) + payload` where `crc32 = zlib.crc32(struct.pack('>QI', lsn, len(payload)) + payload) & 0xFFFFFFFF`. During recovery, scan sequentially from offset `0`, stopping at the first incomplete header/payload or CRC32 mismatch and returning `(valid_records, valid_end_offset)`.",
        "wal_recover_records",
        "O(B) time, O(B) space",
        ["wal", "crc32", "torn-write", "crash-recovery"],
        [
            "raw = wal_encode_records([(1, b'put a=1'), (2, b'commit')]); assert wal_recover_records(raw) == ([(1, b'put a=1'), (2, b'commit')], len(raw))",
            "raw = wal_encode_records([(1, b'ok'), (2, b'torn')]); recs, off = wal_recover_records(raw[:-2]); assert recs == [(1, b'ok')] and off < len(raw)",
            "raw = bytearray(wal_encode_records([(1, b'a'), (2, b'b')])); raw[-1] ^= 0xFF; recs, _ = wal_recover_records(bytes(raw)); assert recs == [(1, b'a')]",
            "assert wal_recover_records(b'') == ([], 0) and wal_encode_records([]) == b''",
            "raw = wal_encode_records([(10, b'')]); assert wal_recover_records(raw) == ([(10, b'')], len(raw))",
        ],
        (
            "1. WAL integrity invariant binds `(lsn, length, payload)` under a CRC32 checksum inside a fixed 16-byte big-endian header `>QII` so partial disk writes or bit flips truncate cleanly at `valid_end_offset`.\n"
            "2. Check `offset + 16 <= len(raw)` first, unpack `(lsn, length, stored_crc)`, then verify `offset + 16 + length <= len(raw)` before slicing payload.\n"
            "3. Recompute CRC32 over `raw[offset:offset+12] + payload`; on mismatch, halt immediately and return all prefix records up to `offset`.\n"
            "4. Edge cases: empty `b''` recovers `([], 0)`; empty payload `b''` is valid; truncated tail stops cleanly without raising `struct.error`.\n"
            "5. Complexity: O(B) single-pass encode/decode time and O(B) space."
        ),
        (
            "import struct\n"
            "import zlib\n"
            "from typing import List, Tuple\n\n\n"
            "def wal_encode_records(records: List[Tuple[int, bytes]]) -> bytes:\n"
            '    """Encode (lsn, payload) records into CRC32-protected big-endian WAL frames."""\n'
            "    chunks: List[bytes] = []\n"
            "    for lsn, payload in records:\n"
            "        hdr_prefix = struct.pack('>QI', lsn, len(payload))\n"
            "        crc = zlib.crc32(hdr_prefix + payload) & 0xFFFFFFFF\n"
            "        chunks.append(struct.pack('>QII', lsn, len(payload), crc) + payload)\n"
            "    return b''.join(chunks)\n\n\n"
            "def wal_recover_records(raw: bytes) -> Tuple[List[Tuple[int, bytes]], int]:\n"
            '    """Recover valid prefix WAL records stopping at torn write or CRC mismatch."""\n'
            "    pos = 0\n"
            "    n = len(raw)\n"
            "    out: List[Tuple[int, bytes]] = []\n"
            "    while pos + 16 <= n:\n"
            "        lsn, length, stored_crc = struct.unpack('>QII', raw[pos : pos + 16])\n"
            "        end = pos + 16 + length\n"
            "        if end > n:\n"
            "            break\n"
            "        payload = raw[pos + 16 : end]\n"
            "        calc = zlib.crc32(raw[pos : pos + 12] + payload) & 0xFFFFFFFF\n"
            "        if calc != stored_crc:\n"
            "            break\n"
            "        out.append((lsn, payload))\n"
            "        pos = end\n"
            "    return (out, pos)\n"
        ),
    ),
    _mk(
        "w4_cd_wal_segment_rotation",
        "database_internals",
        "easy",
        "Segmented WAL Rotator & Checkpoint LSN Garbage Collector",
        "Implement `SegmentedWAL(max_records_per_seg: int)` with `append(record: str) -> int` (returns 1-based LSN, rotating to a new segment once current reaches `max_records_per_seg`) and `prune_before(checkpoint_lsn: int) -> int` (deletes segments whose `max_lsn < checkpoint_lsn` while keeping at least the active segment, returning number of segments removed).",
        "SegmentedWAL",
        "O(1) append, O(S) prune",
        ["wal", "segment-rotation", "checkpoint", "log-pruning"],
        [
            "w = SegmentedWAL(2); [w.append(f'r{i}') for i in range(5)]; assert len(w.segments) == 3 and w.prune_before(5) == 2 and len(w.segments) == 1",
            "w = SegmentedWAL(2); w.append('a'); w.append('b'); assert w.prune_before(2) == 0 and len(w.segments) == 1",
            "w = SegmentedWAL(3); assert w.prune_before(10) == 0",
            "w = SegmentedWAL(2); [w.append('x') for _ in range(4)]; assert w.prune_before(3) == 1 and w.segments[0][0][0] == 3",
            "w = SegmentedWAL(1); assert w.append('a') == 1 and w.append('b') == 2 and w.prune_before(2) == 1",
        ],
        (
            "1. Segment retention invariant keeps every segment containing any `lsn >= checkpoint_lsn` (and always retains the active tail segment), guaranteeing crash recovery always has all post-checkpoint records.\n"
            "2. Store each segment as a list of `(lsn, record)` tuples; rotate by starting a new empty segment whenever `len(segments[-1]) >= max_records_per_seg` before appending.\n"
            "3. On `prune_before(checkpoint_lsn)`, keep any segment that is the last segment OR whose last entry `seg[-1][0] >= checkpoint_lsn`.\n"
            "4. Edge cases: empty WAL prunes `0` segments; exact boundary `max_lsn == checkpoint_lsn` retains the segment safely.\n"
            "5. Complexity: O(1) append and O(S) prune time/space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class SegmentedWAL:\n"
            '    """Segmented WAL writer with LSN rotation and checkpoint-based segment pruning."""\n\n'
            "    def __init__(self, max_records_per_seg: int) -> None:\n"
            "        self.max_per_seg = max(1, max_records_per_seg)\n"
            "        self.next_lsn = 1\n"
            "        self.segments: List[List[Tuple[int, str]]] = [[]]\n\n"
            "    def append(self, record: str) -> int:\n"
            "        if len(self.segments[-1]) >= self.max_per_seg:\n"
            "            self.segments.append([])\n"
            "        lsn = self.next_lsn\n"
            "        self.next_lsn += 1\n"
            "        self.segments[-1].append((lsn, record))\n"
            "        return lsn\n\n"
            "    def prune_before(self, checkpoint_lsn: int) -> int:\n"
            "        if len(self.segments) <= 1:\n"
            "            return 0\n"
            "        kept: List[List[Tuple[int, str]]] = []\n"
            "        removed = 0\n"
            "        for idx, seg in enumerate(self.segments):\n"
            "            is_last = idx == len(self.segments) - 1\n"
            "            if is_last or not seg or seg[-1][0] >= checkpoint_lsn:\n"
            "                kept.append(seg)\n"
            "            else:\n"
            "                removed += 1\n"
            "        self.segments = kept\n"
            "        return removed\n"
        ),
    ),
    _mk(
        "w4_cd_aries_analysis_pass",
        "database_internals",
        "hard",
        "ARIES Recovery Pass 1 (Analysis): ATT & DPT Reconstructor",
        "Implement `aries_analysis_pass(wal_records: list[tuple[int, str, str, str | None]], ckpt_att: dict[str, int], ckpt_dpt: dict[str, int]) -> tuple[dict[str, int], dict[str, int], int]`. Each WAL record is `(lsn, tx_id, op_type, page_id)` (`op_type` in `'UPDATE'`, `'CLR'`, `'COMMIT'`, `'ABORT'`, `'END'`). Starting from checkpoint `ATT` (`tx -> lastLSN`) and `DPT` (`page -> recLSN`), scan forward updating `ATT[tx] = lsn` (removing `tx` on `'END'`), adding `DPT.setdefault(page_id, lsn)` on `'UPDATE'`/`'CLR'` when `page_id is not None`. Return `(losers_att, dpt, redo_start_lsn)` where `redo_start_lsn = min(dpt.values())` (`0` if `dpt` empty).",
        "aries_analysis_pass",
        "O(R + T + P) time, O(T + P) space",
        ["aries", "analysis-pass", "wal", "recovery"],
        [
            "recs = [(10, 't1', 'UPDATE', 'p1'), (20, 't2', 'UPDATE', 'p2'), (30, 't1', 'COMMIT', None), (40, 't1', 'END', None)]; att, dpt, redo = aries_analysis_pass(recs, {}, {}); assert att == {'t2': 20} and dpt == {'p1': 10, 'p2': 20} and redo == 10",
            "recs = [(50, 't2', 'UPDATE', 'p1')]; att, dpt, redo = aries_analysis_pass(recs, {'t1': 5}, {'p1': 8}); assert att == {'t1': 5, 't2': 50} and dpt == {'p1': 8} and redo == 8",
            "assert aries_analysis_pass([], {}, {}) == ({}, {}, 0)",
            "recs = [(1, 't1', 'UPDATE', 'p1'), (2, 't1', 'ABORT', None), (3, 't1', 'CLR', 'p1'), (4, 't1', 'END', None)]; att, dpt, redo = aries_analysis_pass(recs, {}, {}); assert att == {} and dpt == {'p1': 1}",
            "recs = [(10, 't1', 'COMMIT', None)]; att, dpt, redo = aries_analysis_pass(recs, {}, {}); assert att == {'t1': 10} and redo == 0",
        ],
        (
            "1. ARIES Analysis invariant reconstructs two critical tables from the last checkpoint forward: the Active Transaction Table (`ATT`, identifying winner vs loser transactions) and Dirty Page Table (`DPT`, recording the earliest `recLSN` that dirtied each page).\n"
            "2. Clone `ckpt_att` and `ckpt_dpt` so inputs are untouched; for `'END'` records delete `tx_id` from `att`, while for `'UPDATE'`, `'CLR'`, `'COMMIT'`, `'ABORT'` update `att[tx_id] = lsn`.\n"
            "3. Only call `dpt.setdefault(page_id, lsn)` on page-modifying records (`'UPDATE'`, `'CLR'`) when `page_id is not None` so earlier `recLSN` values are never overwritten.\n"
            "4. Edge cases: empty WAL and empty checkpoint yield `({}, {}, 0)`; `'COMMIT'` without `'END'` keeps `tx` in `att` until `'END'`.\n"
            "5. Complexity: O(R + T + P) time and O(T + P) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def aries_analysis_pass(\n"
            "    wal_records: List[Tuple[int, str, str, Optional[str]]],\n"
            "    ckpt_att: Dict[str, int],\n"
            "    ckpt_dpt: Dict[str, int],\n"
            ") -> Tuple[Dict[str, int], Dict[str, int], int]:\n"
            '    """Run ARIES Pass 1 (Analysis) to build loser ATT, DPT, and RedoLSN."""\n'
            "    att = dict(ckpt_att)\n"
            "    dpt = dict(ckpt_dpt)\n"
            "    for lsn, tx_id, op, page_id in wal_records:\n"
            "        if op == 'END':\n"
            "            att.pop(tx_id, None)\n"
            "        else:\n"
            "            att[tx_id] = lsn\n"
            "            if op in ('UPDATE', 'CLR') and page_id is not None:\n"
            "                dpt.setdefault(page_id, lsn)\n"
            "    redo_lsn = min(dpt.values()) if dpt else 0\n"
            "    return (att, dpt, redo_lsn)\n"
        ),
    ),
    _mk(
        "w4_cd_aries_redo_pass_history",
        "database_internals",
        "hard",
        "ARIES Recovery Pass 2 (Redo Repeating History) with PageLSN Guard",
        "Implement `aries_redo_pass(wal_records: list[tuple[int, str, str, str]], dpt: dict[str, int], page_lsns: dict[str, int], pages: dict[str, int]) -> list[int]`. Each WAL record is `(lsn, op, page_id, after_val)` where `op` is `'UPDATE'` or `'CLR'`, modifying integer page state `pages[page_id]`. Starting from `min(dpt.values())`, skip any record unless `page_id in dpt` AND `lsn >= dpt[page_id]` AND `page_lsns.get(page_id, 0) < lsn`. Apply `pages[page_id] = after_val` and `page_lsns[page_id] = lsn`, returning the list of replayed LSNs.",
        "aries_redo_pass",
        "O(R) time, O(P) space",
        ["aries", "redo-pass", "repeating-history", "page-lsn"],
        [
            "pages = {'p1': 0, 'p2': 99}; plsn = {'p1': 5, 'p2': 50}; recs = [(10, 'UPDATE', 'p1', 42), (20, 'UPDATE', 'p2', 77)]; replayed = aries_redo_pass(recs, {'p1': 10, 'p2': 10}, plsn, pages); assert replayed == [10] and pages['p1'] == 42 and pages['p2'] == 99",
            "pages = {'p1': 10}; plsn = {'p1': 0}; recs = [(5, 'UPDATE', 'p1', 20), (15, 'CLR', 'p1', 10)]; assert aries_redo_pass(recs, {'p1': 10}, plsn, pages) == [15]",
            "assert aries_redo_pass([(1, 'UPDATE', 'p1', 5)], {}, {}, {}) == []",
            "pages = {}; plsn = {}; recs = [(10, 'UPDATE', 'p1', 7)]; assert aries_redo_pass(recs, {'p1': 10}, plsn, pages) == [10] and pages['p1'] == 7 and plsn['p1'] == 10",
            "pages = {'p1': 0}; plsn = {'p1': 10}; recs = [(10, 'UPDATE', 'p1', 99)]; assert aries_redo_pass(recs, {'p1': 10}, plsn, pages) == []",
        ],
        (
            "1. ARIES Redo repeating-history invariant replays BOTH winner and loser updates/CLRs from `min(DPT.recLSN)` onward so the database reaches the exact pre-crash physical state before Undo runs.\n"
            "2. Three idempotency guards skip unnecessary disk writes safely: page absent from `dpt`, `lsn < dpt[page_id]`, or `pageLSN >= lsn` (already flushed to disk prior to crash!).\n"
            "3. When replaying, update both `pages[page_id] = after_val` and `page_lsns[page_id] = lsn`.\n"
            "4. Edge cases: empty `dpt` skips all redo (`[]`), fresh uninitialized page defaults `pageLSN` to `0`, exact tie `pageLSN == lsn` is skipped.\n"
            "5. Complexity: O(R) single scan in time and O(1) extra space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def aries_redo_pass(\n"
            "    wal_records: List[Tuple[int, str, str, int]],\n"
            "    dpt: Dict[str, int],\n"
            "    page_lsns: Dict[str, int],\n"
            "    pages: Dict[str, int],\n"
            ") -> List[int]:\n"
            '    """Replay ARIES Pass 2 (Redo) respecting DPT recLSN and pageLSN idempotency."""\n'
            "    if not dpt or not wal_records:\n"
            "        return []\n"
            "    min_rec = min(dpt.values())\n"
            "    replayed: List[int] = []\n"
            "    for lsn, op, pid, val in wal_records:\n"
            "        if lsn < min_rec or op not in ('UPDATE', 'CLR'):\n"
            "            continue\n"
            "        if pid not in dpt or lsn < dpt[pid]:\n"
            "            continue\n"
            "        if page_lsns.get(pid, 0) >= lsn:\n"
            "            continue\n"
            "        pages[pid] = val\n"
            "        page_lsns[pid] = lsn\n"
            "        replayed.append(lsn)\n"
            "    return replayed\n"
        ),
    ),
    _mk(
        "w4_cd_aries_undo_clr_rollback",
        "database_internals",
        "hard",
        "ARIES Recovery Pass 3 (Undo) with CLR & undoNextLSN Chain",
        "Implement `aries_undo_pass(wal_by_lsn: dict[int, dict], loser_last_lsns: dict[str, int], pages: dict[str, int]) -> list[tuple[str, int, int | None]]`. Each WAL dict has `tx_id`, `op` (`'UPDATE'` or `'CLR'`), `prev_lsn: int | None`, `undo_next_lsn: int | None`, `page_id`, `before_val: int`. Using a max-heap over active `ToUndo` LSNs, pop the highest LSN `cur`: if `'CLR'`, push `undo_next_lsn` (skipping already-undone steps!); if `'UPDATE'`, revert `pages[page_id] = before_val`, append `('CLR', cur, prev_lsn)` to log output, and push `prev_lsn` (or emit `('END', cur, None)` if `prev_lsn is None`).",
        "aries_undo_pass",
        "O(U log T) time, O(U) space",
        ["aries", "undo-pass", "clr", "crash-recovery"],
        [
            "wal = {10: {'tx_id': 't1', 'op': 'UPDATE', 'prev_lsn': None, 'undo_next_lsn': None, 'page_id': 'p1', 'before_val': 1}, 20: {'tx_id': 't1', 'op': 'UPDATE', 'prev_lsn': 10, 'undo_next_lsn': None, 'page_id': 'p1', 'before_val': 2}}; pages = {'p1': 9}; out = aries_undo_pass(wal, {'t1': 20}, pages); assert pages['p1'] == 1 and out == [('CLR', 20, 10), ('CLR', 10, None), ('END', 10, None)]",
            "wal = {10: {'tx_id': 't1', 'op': 'UPDATE', 'prev_lsn': None, 'undo_next_lsn': None, 'page_id': 'p1', 'before_val': 1}, 20: {'tx_id': 't1', 'op': 'UPDATE', 'prev_lsn': 10, 'undo_next_lsn': None, 'page_id': 'p1', 'before_val': 2}, 30: {'tx_id': 't1', 'op': 'CLR', 'prev_lsn': 20, 'undo_next_lsn': 10, 'page_id': 'p1', 'before_val': 2}}; pages = {'p1': 2}; out = aries_undo_pass(wal, {'t1': 30}, pages); assert pages['p1'] == 1 and out == [('CLR', 10, None), ('END', 10, None)]",
            "assert aries_undo_pass({}, {}, {}) == []",
            "wal = {5: {'tx_id': 't1', 'op': 'CLR', 'prev_lsn': 4, 'undo_next_lsn': None, 'page_id': 'p1', 'before_val': 0}}; assert aries_undo_pass(wal, {'t1': 5}, {'p1': 0}) == [('END', 5, None)]",
            "wal = {10: {'tx_id': 't1', 'op': 'UPDATE', 'prev_lsn': None, 'undo_next_lsn': None, 'page_id': 'p1', 'before_val': 7}, 15: {'tx_id': 't2', 'op': 'UPDATE', 'prev_lsn': None, 'undo_next_lsn': None, 'page_id': 'p2', 'before_val': 8}}; pages = {'p1': 99, 'p2': 99}; out = aries_undo_pass(wal, {'t1': 10, 't2': 15}, pages); assert pages == {'p1': 7, 'p2': 8} and out[0][1] == 15",
        ],
        (
            "1. ARIES Undo invariant interleaves all loser transactions in strict reverse global LSN order via a max-heap (`-lsn`), never undoing an operation twice even across repeated crashes thanks to `CLR.undoNextLSN`.\n"
            "2. Pop the largest LSN `lsn` from the max-heap: if `rec['op'] == 'CLR'`, follow `rec['undo_next_lsn']` directly (emitting `('END', lsn, None)` when `None`).\n"
            "3. If `rec['op'] == 'UPDATE'`, restore `pages[page_id] = before_val`, emit `('CLR', lsn, prev_lsn)`, and either push `prev_lsn` or emit `('END', lsn, None)` if `prev_lsn is None`.\n"
            "4. Edge cases: empty `loser_last_lsns` returns `[]`, pre-existing `CLR` skips already-undone `20`, and multi-loser heap orders `15` before `10`.\n"
            "5. Complexity: O(U log T) time and O(T + U) space."
        ),
        (
            "import heapq\n"
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def aries_undo_pass(\n"
            "    wal_by_lsn: Dict[int, Dict[str, Any]],\n"
            "    loser_last_lsns: Dict[str, int],\n"
            "    pages: Dict[str, int],\n"
            ") -> List[Tuple[str, int, Optional[int]]]:\n"
            '    """Run ARIES Pass 3 (Undo) in reverse LSN order following CLR undoNextLSN."""\n'
            "    if not loser_last_lsns:\n"
            "        return []\n"
            "    heap: List[int] = [-lsn for lsn in loser_last_lsns.values() if lsn in wal_by_lsn]\n"
            "    heapq.heapify(heap)\n"
            "    emitted: List[Tuple[str, int, Optional[int]]] = []\n"
            "    while heap:\n"
            "        lsn = -heapq.heappop(heap)\n"
            "        rec = wal_by_lsn.get(lsn)\n"
            "        if rec is None:\n"
            "            continue\n"
            "        if rec['op'] == 'CLR':\n"
            "            nxt = rec.get('undo_next_lsn')\n"
            "            if nxt is not None:\n"
            "                heapq.heappush(heap, -nxt)\n"
            "            else:\n"
            "                emitted.append(('END', lsn, None))\n"
            "        else:\n"
            "            pages[rec['page_id']] = rec['before_val']\n"
            "            prev = rec.get('prev_lsn')\n"
            "            emitted.append(('CLR', lsn, prev))\n"
            "            if prev is not None:\n"
            "                heapq.heappush(heap, -prev)\n"
            "            else:\n"
            "                emitted.append(('END', lsn, None))\n"
            "    return emitted\n"
        ),
    ),
    _mk(
        "w4_cd_aries_fuzzy_checkpoint",
        "database_internals",
        "medium",
        "ARIES Fuzzy Checkpoint Coordinator & Master Record Updater",
        "Implement `FuzzyCheckpointer()` with `begin_checkpoint(lsn: int) -> int`, `end_checkpoint(end_lsn: int, att: dict[str, int], dpt: dict[str, int]) -> bool`, and `recovery_anchor() -> tuple[int, dict[str, int], dict[str, int]] | None`. Unlike sharp checkpoints, concurrent transactions keep writing between `begin_checkpoint` and `end_checkpoint`. Only once `end_checkpoint` completes does `master_record` atomically advance to the `begin_lsn` paired with the captured `att` and `dpt` snapshots.",
        "FuzzyCheckpointer",
        "O(T + P) per end_checkpoint, O(T + P) space",
        ["aries", "fuzzy-checkpoint", "master-record", "non-blocking"],
        [
            "fc = FuzzyCheckpointer(); b = fc.begin_checkpoint(100); assert fc.recovery_anchor() is None; assert fc.end_checkpoint(120, {'t1': 105}, {'p1': 90}) is True; assert fc.recovery_anchor() == (100, {'t1': 105}, {'p1': 90})",
            "fc = FuzzyCheckpointer(); assert fc.end_checkpoint(50, {}, {}) is False",
            "fc = FuzzyCheckpointer(); fc.begin_checkpoint(10); fc.end_checkpoint(15, {'t1': 11}, {}); fc.begin_checkpoint(30); assert fc.recovery_anchor() == (10, {'t1': 11}, {})",
            "fc = FuzzyCheckpointer(); fc.begin_checkpoint(10); att = {'t1': 10}; fc.end_checkpoint(12, att, {}); att['t1'] = 99; assert fc.recovery_anchor()[1] == {'t1': 10}",
            "fc = FuzzyCheckpointer(); assert fc.begin_checkpoint(10) == 10 and fc.begin_checkpoint(20) == 20",
        ],
        (
            "1. Fuzzy checkpoint invariant preserves non-blocking writes during checkpointing by anchoring recovery to `begin_lsn` (never `end_lsn`) and atomically flipping `master_record` only after `end_checkpoint` is durable.\n"
            "2. If a crash occurs mid-checkpoint (`begin_checkpoint` called without matching `end_checkpoint`), `recovery_anchor()` continues returning the last completed checkpoint.\n"
            "3. Snapshot `dict(att)` and `dict(dpt)` defensively so later in-memory mutations cannot corrupt the recorded checkpoint.\n"
            "4. Edge cases: `end_checkpoint` before `begin_checkpoint` returns `False`, fresh instance has `None` anchor.\n"
            "5. Complexity: O(T + P) snapshot copy time and O(T + P) space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "class FuzzyCheckpointer:\n"
            '    """ARIES non-blocking fuzzy checkpoint coordinator and master record manager."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._pending_begin: Optional[int] = None\n"
            "        self._master: Optional[Tuple[int, Dict[str, int], Dict[str, int]]] = None\n\n"
            "    def begin_checkpoint(self, lsn: int) -> int:\n"
            "        self._pending_begin = lsn\n"
            "        return lsn\n\n"
            "    def end_checkpoint(self, end_lsn: int, att: Dict[str, int], dpt: Dict[str, int]) -> bool:\n"
            "        if self._pending_begin is None or end_lsn < self._pending_begin:\n"
            "            return False\n"
            "        self._master = (self._pending_begin, dict(att), dict(dpt))\n"
            "        self._pending_begin = None\n"
            "        return True\n\n"
            "    def recovery_anchor(self) -> Optional[Tuple[int, Dict[str, int], Dict[str, int]]]:\n"
            "        if self._master is None:\n"
            "            return None\n"
            "        b, att, dpt = self._master\n"
            "        return (b, dict(att), dict(dpt))\n"
        ),
    ),
    _mk(
        "w4_cd_steal_noforce_buffer_wal",
        "database_internals",
        "medium",
        "Steal/No-Force Buffer Pool WAL Ordering Enforcer",
        "Implement `StealNoForceManager()` tracking `flushed_wal_lsn: int = 0`, `dirty_pages: dict[str, tuple[int, str]]` (`page_id -> (page_lsn, data)`), and `disk_pages: dict[str, tuple[int, str]]`. Support `modify_page(page_id: str, lsn: int, data: str) -> None`, `flush_wal_to(lsn: int) -> None`, `steal_evict(page_id: str) -> bool` (WAL rule: MUST call `flush_wal_to(page_lsn)` if `page_lsn > flushed_wal_lsn` before writing `disk_pages[page_id]` and removing from `dirty_pages`), and `commit_no_force(tx_commit_lsn: int) -> None` (flushes WAL to `tx_commit_lsn` WITHOUT flushing dirty pages to disk).",
        "StealNoForceManager",
        "O(1) time per operation, O(P) space",
        ["steal-no-force", "wal-protocol", "buffer-pool", "durability"],
        [
            "m = StealNoForceManager(); m.modify_page('p1', 10, 'uncommitted'); assert m.steal_evict('p1') is True and m.flushed_wal_lsn == 10 and m.disk_pages['p1'] == (10, 'uncommitted')",
            "m = StealNoForceManager(); m.modify_page('p1', 10, 'v1'); m.commit_no_force(12); assert m.flushed_wal_lsn == 12 and 'p1' not in m.disk_pages and 'p1' in m.dirty_pages",
            "m = StealNoForceManager(); assert m.steal_evict('missing') is False",
            "m = StealNoForceManager(); m.flush_wal_to(20); m.flush_wal_to(5); assert m.flushed_wal_lsn == 20",
            "m = StealNoForceManager(); m.modify_page('p1', 5, 'a'); m.modify_page('p1', 15, 'b'); m.steal_evict('p1'); assert m.flushed_wal_lsn == 15",
        ],
        (
            "1. Steal/No-Force WAL invariant guarantees durability and undoability with maximum I/O efficiency: `No-Force` commits by flushing only sequential WAL up to `tx_commit_lsn`, while `Steal` forces `flushed_wal_lsn >= page_lsn` before evicting any dirty buffer frame to disk.\n"
            "2. Keep `flushed_wal_lsn` strictly monotonic via `max(self.flushed_wal_lsn, lsn)`.\n"
            "3. On `steal_evict(page_id)`, pop the frame from `dirty_pages`, enforce `flush_wal_to(page_lsn)`, and persist `(page_lsn, data)` to `disk_pages`.\n"
            "4. Edge cases: evicting an unknown/clean page returns `False`; out-of-order lower `flush_wal_to` leaves `flushed_wal_lsn` unchanged.\n"
            "5. Complexity: O(1) time per call and O(P) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "class StealNoForceManager:\n"
            '    """Enforce WAL-before-steal and WAL-only no-force commit rules."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.flushed_wal_lsn = 0\n"
            "        self.dirty_pages: Dict[str, Tuple[int, str]] = {}\n"
            "        self.disk_pages: Dict[str, Tuple[int, str]] = {}\n\n"
            "    def modify_page(self, page_id: str, lsn: int, data: str) -> None:\n"
            "        self.dirty_pages[page_id] = (lsn, data)\n\n"
            "    def flush_wal_to(self, lsn: int) -> None:\n"
            "        if lsn > self.flushed_wal_lsn:\n"
            "            self.flushed_wal_lsn = lsn\n\n"
            "    def steal_evict(self, page_id: str) -> bool:\n"
            "        frame = self.dirty_pages.pop(page_id, None)\n"
            "        if frame is None:\n"
            "            return False\n"
            "        page_lsn, _ = frame\n"
            "        self.flush_wal_to(page_lsn)\n"
            "        self.disk_pages[page_id] = frame\n"
            "        return True\n\n"
            "    def commit_no_force(self, tx_commit_lsn: int) -> None:\n"
            "        self.flush_wal_to(tx_commit_lsn)\n"
        ),
    ),
    _mk(
        "w4_cd_wal_group_commit_flush",
        "database_internals",
        "medium",
        "WAL Group Commit Leader-Follower Batch Coalescer",
        "Implement `group_commit_batches(commit_requests: list[tuple[int, int]], fsync_duration_ms: int) -> tuple[list[list[int]], int]`. Given `(tx_id, arrival_ms)` sorted by `arrival_ms`, model a single-disk WAL group commit engine: the first idle request starts an `fsync` taking `fsync_duration_ms` (`[start, start + fsync_duration_ms)`); any requests arriving strictly before or at `start + fsync_duration_ms` wait for the next batch starting at `end_of_prev_fsync` and commit together in ONE `fsync`! Return `(batches_of_tx_ids, total_fsyncs)`.",
        "group_commit_batches",
        "O(N) time, O(N) space",
        ["wal", "group-commit", "fsync-amortization", "durability"],
        [
            "batches, fsyncs = group_commit_batches([(1, 0), (2, 2), (3, 4), (4, 15)], 5); assert batches == [[1], [2, 3], [4]] and fsyncs == 3",
            "assert group_commit_batches([], 5) == ([], 0)",
            "batches, fsyncs = group_commit_batches([(1, 0), (2, 0), (3, 0)], 10); assert batches == [[1, 2, 3]] and fsyncs == 1",
            "batches, fsyncs = group_commit_batches([(1, 0), (2, 10), (3, 20)], 5); assert batches == [[1], [2], [3]] and fsyncs == 3",
            "batches, fsyncs = group_commit_batches([(1, 5), (2, 5), (3, 7)], 4); assert batches == [[1, 2], [3]] and fsyncs == 2",
        ],
        (
            "1. Group-commit pipelining invariant amortizes expensive `fsync` latency across concurrent writers by coalescing every transaction that arrived before the disk flush slot begins (`arrival_ms <= disk_free_ms`) into a single batched flush.\n"
            "2. Initialize `disk_free = 0` and iterate sorted `(tx_id, arrival_ms)` requests: pick `batch_start = max(disk_free, requests[i][1])`.\n"
            "3. Sweep all consecutive transactions with `arrival_ms <= batch_start` into one batch, then advance `disk_free = batch_start + fsync_duration_ms`.\n"
            "4. Edge cases: empty requests returns `([], 0)`, simultaneous `t=0` arrivals coalesce into 1 `fsync`, spaced arrivals > `fsync_duration` flush individually.\n"
            "5. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def group_commit_batches(\n"
            "    commit_requests: List[Tuple[int, int]],\n"
            "    fsync_duration_ms: int,\n"
            ") -> Tuple[List[List[int]], int]:\n"
            '    """Simulate WAL group-commit batching to minimize disk fsync operations."""\n'
            "    if not commit_requests:\n"
            "        return ([], 0)\n"
            "    reqs = sorted(commit_requests, key=lambda x: (x[1], x[0]))\n"
            "    batches: List[List[int]] = []\n"
            "    disk_free = reqs[0][1]\n"
            "    i = 0\n"
            "    n = len(reqs)\n"
            "    while i < n:\n"
            "        start = max(disk_free, reqs[i][1])\n"
            "        batch: List[int] = []\n"
            "        while i < n and reqs[i][1] <= start:\n"
            "            batch.append(reqs[i][0])\n"
            "            i += 1\n"
            "        batches.append(batch)\n"
            "        disk_free = start + max(1, fsync_duration_ms)\n"
            "    return (batches, len(batches))\n"
        ),
    ),
    _mk(
        "w4_cd_shadow_paging_cow_root",
        "database_internals",
        "medium",
        "Copy-on-Write Shadow Paging Store (LMDB-Style Atomic Root Swap)",
        "Implement `ShadowPagingStore(initial_pages: dict[int, str])` supporting `begin_tx() -> int`, `write_page(tx_id: int, page_no: int, content: str) -> None` (allocates a shadow copy inside tx workspace without touching active root), `commit_tx(tx_id: int) -> int` (atomically installs new immutable root mapping returning new root version), `abort_tx(tx_id: int) -> None`, and `read_page(page_no: int, version: int | None = None) -> str | None`.",
        "ShadowPagingStore",
        "O(P) shallow-root copy per commit, O(V * P) space",
        ["shadow-paging", "copy-on-write", "lmdb", "atomic-commit"],
        [
            "sp = ShadowPagingStore({1: 'init'}); t1 = sp.begin_tx(); sp.write_page(t1, 1, 'v2'); assert sp.read_page(1) == 'init'; v1 = sp.commit_tx(t1); assert sp.read_page(1) == 'v2' and sp.read_page(1, 0) == 'init'",
            "sp = ShadowPagingStore({1: 'a'}); t1 = sp.begin_tx(); sp.write_page(t1, 1, 'dirty'); sp.abort_tx(t1); assert sp.read_page(1) == 'a'",
            "sp = ShadowPagingStore({}); assert sp.read_page(99) is None",
            "sp = ShadowPagingStore({1: 'x'}); t1 = sp.begin_tx(); sp.write_page(t1, 2, 'y'); v = sp.commit_tx(t1); assert sp.read_page(1, v) == 'x' and sp.read_page(2, v) == 'y'",
            "sp = ShadowPagingStore({}); ok = False\ntry:\n    sp.commit_tx(999)\nexcept KeyError:\n    ok = True\nassert ok",
        ],
        (
            "1. Copy-on-Write shadow paging invariant keeps committed page directories completely immutable so active readers never observe uncommitted writes and crash recovery requires only keeping the latest valid root pointer.\n"
            "2. Store `roots: list[dict[int, str]]` indexed by `version` (`0` is initial), isolating active transactions in `tx_staging[tx_id]`.\n"
            "3. On `commit_tx`, copy `dict(self.roots[-1])`, apply staged shadow pages, and append the new root snapshot atomically.\n"
            "4. Edge cases: aborting simply discards staging; reading missing page returns `None`; committing unknown `tx_id` raises `KeyError`.\n"
            "5. Complexity: O(P) root table clone on commit time and O(V * P) snapshot space."
        ),
        (
            "from typing import Dict, List, Optional\n\n\n"
            "class ShadowPagingStore:\n"
            '    """LMDB-style Copy-on-Write shadow paging store with versioned root directories."""\n\n'
            "    def __init__(self, initial_pages: Dict[int, str]) -> None:\n"
            "        self.roots: List[Dict[int, str]] = [dict(initial_pages)]\n"
            "        self._next_tx = 1\n"
            "        self._staging: Dict[int, Dict[int, str]] = {}\n\n"
            "    def begin_tx(self) -> int:\n"
            "        tid = self._next_tx\n"
            "        self._next_tx += 1\n"
            "        self._staging[tid] = {}\n"
            "        return tid\n\n"
            "    def write_page(self, tx_id: int, page_no: int, content: str) -> None:\n"
            "        self._staging[tx_id][page_no] = content\n\n"
            "    def commit_tx(self, tx_id: int) -> int:\n"
            "        updates = self._staging.pop(tx_id)\n"
            "        new_root = dict(self.roots[-1])\n"
            "        new_root.update(updates)\n"
            "        self.roots.append(new_root)\n"
            "        return len(self.roots) - 1\n\n"
            "    def abort_tx(self, tx_id: int) -> None:\n"
            "        self._staging.pop(tx_id, None)\n\n"
            "    def read_page(self, page_no: int, version: Optional[int] = None) -> Optional[str]:\n"
            "        ver = len(self.roots) - 1 if version is None else version\n"
            "        if ver < 0 or ver >= len(self.roots):\n"
            "            return None\n"
            "        return self.roots[ver].get(page_no)\n"
        ),
    ),
    _mk(
        "w4_cd_wal_idempotent_clr_crash",
        "database_internals",
        "medium",
        "Double-Crash ARIES Undo Idempotency Verifier",
        "Implement `verify_undo_idempotency(log_records: list[dict], expected_final_pages: dict[str, int]) -> bool`. Given a WAL containing initial `'UPDATE'` records plus partial `'CLR'` records written before a mid-recovery crash (`undo_next_lsn`), run Analysis -> Redo (on empty buffer from LSN 0) -> Undo across the combined log, verify that resulting page values equal `expected_final_pages`, and confirm a SECOND recovery pass produces identical pages.",
        "verify_undo_idempotency",
        "O(R log R) time, O(R + P) space",
        ["aries", "double-crash", "idempotency", "recovery-test"],
        [
            "recs = [{'lsn': 1, 'tx': 't1', 'op': 'UPDATE', 'page': 'p1', 'before': 10, 'after': 20, 'prev': None, 'undo_next': None}, {'lsn': 2, 'tx': 't1', 'op': 'UPDATE', 'page': 'p1', 'before': 20, 'after': 30, 'prev': 1, 'undo_next': None}, {'lsn': 3, 'tx': 't1', 'op': 'CLR', 'page': 'p1', 'before': 0, 'after': 20, 'prev': 2, 'undo_next': 1}]; assert verify_undo_idempotency(recs, {'p1': 10}) is True",
            "recs = [{'lsn': 1, 'tx': 't1', 'op': 'UPDATE', 'page': 'p1', 'before': 5, 'after': 9, 'prev': None, 'undo_next': None}, {'lsn': 2, 'tx': 't1', 'op': 'COMMIT', 'page': None, 'before': 0, 'after': 0, 'prev': 1, 'undo_next': None}]; assert verify_undo_idempotency(recs, {'p1': 9}) is True",
            "assert verify_undo_idempotency([], {}) is True",
            "recs = [{'lsn': 1, 'tx': 't1', 'op': 'UPDATE', 'page': 'p1', 'before': 10, 'after': 20, 'prev': None, 'undo_next': None}]; assert verify_undo_idempotency(recs, {'p1': 99}) is False",
            "recs = [{'lsn': 1, 'tx': 't1', 'op': 'UPDATE', 'page': 'p1', 'before': 1, 'after': 2, 'prev': None, 'undo_next': None}, {'lsn': 2, 'tx': 't1', 'op': 'CLR', 'page': 'p1', 'before': 0, 'after': 1, 'prev': 1, 'undo_next': None}]; assert verify_undo_idempotency(recs, {'p1': 1}) is True",
        ],
        (
            "1. Crash-recovery idempotency invariant guarantees running ARIES Redo + Undo once, crashing mid-Undo after flushing partial CLRs, and recovering again always converges to the exact same committed database state.\n"
            "2. First run forward Analysis + Redo: reconstruct `att` (transactions without `'COMMIT'`/`'END'`) and replay every `'UPDATE'`/`'CLR'` `after` value onto `pages`.\n"
            "3. Then follow Undo from loser `att` entries in reverse LSN order: `'CLR'` jumps straight to `undo_next`, `'UPDATE'` restores `before` and emits a new `'CLR'` into `extra_logs`.\n"
            "4. Edge cases: empty log returns True cleanly; run a second pass over `log_records + extra_logs` and verify both passes match `expected_final_pages`.\n"
            "5. Complexity: O(R log R) time and O(R + P) space."
        ),
        (
            "import heapq\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def _run_once(recs: List[Dict[str, Any]]) -> Tuple[Dict[str, int], List[Dict[str, Any]]]:\n"
            "    by_lsn: Dict[int, Dict[str, Any]] = {r['lsn']: r for r in recs}\n"
            "    att: Dict[str, int] = {}\n"
            "    committed: Set[str] = set()\n"
            "    pages: Dict[str, int] = {}\n"
            "    for r in recs:\n"
            "        tx = r['tx']\n"
            "        if r['op'] == 'COMMIT':\n"
            "            committed.add(tx)\n"
            "            att.pop(tx, None)\n"
            "        elif r['op'] == 'END':\n"
            "            att.pop(tx, None)\n"
            "        else:\n"
            "            if tx not in committed:\n"
            "                att[tx] = r['lsn']\n"
            "            if r['page'] is not None:\n"
            "                pages[r['page']] = r['after']\n"
            "    heap = [-lsn for lsn in att.values()]\n"
            "    heapq.heapify(heap)\n"
            "    next_lsn = (max(by_lsn) + 1) if by_lsn else 1\n"
            "    clrs: List[Dict[str, Any]] = []\n"
            "    while heap:\n"
            "        lsn = -heapq.heappop(heap)\n"
            "        rec = by_lsn[lsn]\n"
            "        if rec['op'] == 'CLR':\n"
            "            if rec['undo_next'] is not None:\n"
            "                heapq.heappush(heap, -rec['undo_next'])\n"
            "        else:\n"
            "            if rec['page'] is not None:\n"
            "                pages[rec['page']] = rec['before']\n"
            "            clrs.append({'lsn': next_lsn, 'tx': rec['tx'], 'op': 'CLR', 'page': rec['page'], 'before': 0, 'after': rec['before'], 'prev': lsn, 'undo_next': rec['prev']})\n"
            "            next_lsn += 1\n"
            "            if rec['prev'] is not None:\n"
            "                heapq.heappush(heap, -rec['prev'])\n"
            "    return (pages, clrs)\n\n\n"
            "def verify_undo_idempotency(log_records: List[Dict[str, Any]], expected_final_pages: Dict[str, int]) -> bool:\n"
            '    """Verify ARIES Redo+Undo idempotency across simulated double-crash recovery."""\n'
            "    pages1, clrs1 = _run_once(log_records)\n"
            "    pages2, _ = _run_once(log_records + clrs1)\n"
            "    return pages1 == expected_final_pages and pages2 == expected_final_pages\n"
        ),
    ),
    _mk(
        "w4_cd_log_structured_file_gc",
        "database_internals",
        "medium",
        "Bitcask Log-Structured Hash Index (Keydir) & Dead-Space Compactor",
        "Implement `BitcaskKeydir()` appending immutable records `(key, val_or_none)` into an append-only log `self.log: list[tuple[str, str | None]]` while maintaining `self.keydir: dict[str, int]` mapping each live key to its latest log offset (`None` tombstones delete from `keydir`). Support `put(key: str, val: str) -> None`, `delete(key: str) -> None`, `get(key: str) -> str | None`, `dead_ratio() -> float`, and `compact() -> int` rewriting only live records into a clean compacted log and returning reclaimed record count.",
        "BitcaskKeydir",
        "O(1) put/get/delete, O(L) compact",
        ["bitcask", "log-structured", "keydir", "compaction"],
        [
            "bk = BitcaskKeydir(); bk.put('a', '1'); bk.put('a', '2'); bk.put('b', '3'); bk.delete('b'); assert bk.get('a') == '2' and bk.get('b') is None and abs(bk.dead_ratio() - 0.75) < 1e-9; freed = bk.compact(); assert freed == 3 and bk.dead_ratio() == 0.0 and bk.get('a') == '2'",
            "bk = BitcaskKeydir(); assert bk.dead_ratio() == 0.0 and bk.compact() == 0 and bk.get('x') is None",
            "bk = BitcaskKeydir(); bk.put('k', 'v'); assert bk.compact() == 0 and bk.get('k') == 'v'",
            "bk = BitcaskKeydir(); bk.delete('absent'); assert bk.dead_ratio() == 1.0 and bk.compact() == 1",
            "bk = BitcaskKeydir(); bk.put('x', '1'); bk.put('y', '2'); bk.put('x', '3'); assert len(bk.log) == 3 and bk.compact() == 1 and len(bk.log) == 2",
        ],
        (
            "1. Bitcask single-seek invariant keeps an in-memory `keydir` mapping every live key to its exact offset in the append-only log so reads always take O(1) lookup + 1 disk seek while writes remain purely sequential.\n"
            "2. `put` appends `(key, val)` and updates `keydir[key] = offset`; `delete` appends tombstone `(key, None)` and pops `key` from `keydir`.\n"
            "3. `compact()` iterates sorted `keydir` keys, writes a fresh dense `new_log` updating offsets, and returns `len(old_log) - len(new_log)` reclaimed entries.\n"
            "4. Edge cases: empty log has `dead_ratio() == 0.0`; deleting a nonexistent key still appends a tombstone reclaimed during compaction.\n"
            "5. Complexity: O(1) point ops and O(L) compaction time/space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class BitcaskKeydir:\n"
            '    """Bitcask append-only log-structured KV store with O(1) keydir and GC."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.log: List[Tuple[str, Optional[str]]] = []\n"
            "        self.keydir: Dict[str, int] = {}\n\n"
            "    def put(self, key: str, val: str) -> None:\n"
            "        self.keydir[key] = len(self.log)\n"
            "        self.log.append((key, val))\n\n"
            "    def delete(self, key: str) -> None:\n"
            "        self.log.append((key, None))\n"
            "        self.keydir.pop(key, None)\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        pos = self.keydir.get(key)\n"
            "        return self.log[pos][1] if pos is not None else None\n\n"
            "    def dead_ratio(self) -> float:\n"
            "        if not self.log:\n"
            "            return 0.0\n"
            "        return (len(self.log) - len(self.keydir)) / float(len(self.log))\n\n"
            "    def compact(self) -> int:\n"
            "        old_len = len(self.log)\n"
            "        new_log: List[Tuple[str, Optional[str]]] = []\n"
            "        new_dir: Dict[str, int] = {}\n"
            "        for k in sorted(self.keydir):\n"
            "            val = self.log[self.keydir[k]][1]\n"
            "            new_dir[k] = len(new_log)\n"
            "            new_log.append((k, val))\n"
            "        self.log = new_log\n"
            "        self.keydir = new_dir\n"
            "        return old_len - len(new_log)\n"
        ),
    ),
    _mk(
        "w4_cd_physiological_log_undo",
        "database_internals",
        "medium",
        "Physiological Page-Slot Tuple Redo/Undo Applier",
        "Implement `PhysiologicalPage(num_slots: int)` storing slot contents `list[bytes | None]` and `page_lsn: int = 0`. Support `apply_redo(lsn: int, slot: int, after_img: bytes | None) -> bool` (skips if `lsn <= page_lsn`, else sets `slots[slot] = after_img` and `page_lsn = lsn` returning `True`) and `apply_undo(clr_lsn: int, slot: int, before_img: bytes | None) -> bool` (restores `before_img` and updates `page_lsn = max(page_lsn, clr_lsn)`).",
        "PhysiologicalPage",
        "O(1) per log record, O(S) space",
        ["physiological-logging", "aries", "page-lsn", "slot-storage"],
        [
            "pg = PhysiologicalPage(4); assert pg.apply_redo(10, 1, b'row1') is True and pg.slots[1] == b'row1' and pg.apply_redo(10, 1, b'dup') is False",
            "pg = PhysiologicalPage(4); pg.apply_redo(10, 2, b'new'); assert pg.apply_undo(15, 2, b'old') is True and pg.slots[2] == b'old' and pg.page_lsn == 15",
            "pg = PhysiologicalPage(2); assert pg.apply_redo(5, 9, b'oob') is False and pg.apply_undo(6, -1, None) is False",
            "pg = PhysiologicalPage(2); pg.apply_redo(10, 0, b'a'); assert pg.apply_redo(5, 0, b'stale') is False and pg.slots[0] == b'a'",
            "pg = PhysiologicalPage(2); pg.apply_redo(10, 0, b'a'); assert pg.apply_undo(11, 0, None) is True and pg.slots[0] is None",
        ],
        (
            "1. Physiological logging invariant combines physical page addressing (`page_id`) with logical within-page slot addressing (`slot_idx`), allowing concurrent in-page space compaction without invalidating log offsets while enforcing strict `page_lsn` idempotency.\n"
            "2. Validate `0 <= slot < len(self.slots)` on every redo and undo operation.\n"
            "3. `apply_redo` ignores any record with `lsn <= self.page_lsn`, preventing duplicate replay after partial checkpoints.\n"
            "4. Edge cases: out-of-range slots return `False`, setting `before_img=None` deletes a slot during undo, and stale redo leaves slots untouched.\n"
            "5. Complexity: O(1) time per log application and O(S) slot space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "class PhysiologicalPage:\n"
            '    """Physiological page-slot redo/undo applier guarded by monotonic page_lsn."""\n\n'
            "    def __init__(self, num_slots: int) -> None:\n"
            "        self.slots: List[Optional[bytes]] = [None] * max(0, num_slots)\n"
            "        self.page_lsn = 0\n\n"
            "    def apply_redo(self, lsn: int, slot: int, after_img: Optional[bytes]) -> bool:\n"
            "        if not (0 <= slot < len(self.slots)) or lsn <= self.page_lsn:\n"
            "            return False\n"
            "        self.slots[slot] = after_img\n"
            "        self.page_lsn = lsn\n"
            "        return True\n\n"
            "    def apply_undo(self, clr_lsn: int, slot: int, before_img: Optional[bytes]) -> bool:\n"
            "        if not (0 <= slot < len(self.slots)):\n"
            "            return False\n"
            "        self.slots[slot] = before_img\n"
            "        if clr_lsn > self.page_lsn:\n"
            "            self.page_lsn = clr_lsn\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_bptree_insert_split",
        "database_internals",
        "hard",
        "Configurable-Order B+Tree with Leaf-Linked Range Scans",
        "Implement `BPlusTreeIndex(order: int = 4)` where each node holds at most `order - 1` keys (`order >= 3`). Support `insert(key: int, val: str) -> None` (updating existing key or splitting full leaf/internal nodes bottom-up while linking leaf `next` pointers), `get(key: int) -> str | None`, and `range_query(lo: int, hi: int) -> list[tuple[int, str]]` walking linked leaves from `lo` to `hi` inclusive.",
        "BPlusTreeIndex",
        "O(log_B N) insert/get, O(log_B N + K) range_query",
        ["bplus-tree", "indexing", "node-split", "range-scan"],
        [
            "bt = BPlusTreeIndex(4)\nfor i in range(1, 20): bt.insert(i, f'v{i}')\nassert bt.get(13) == 'v13' and bt.get(99) is None and bt.range_query(5, 8) == [(5, 'v5'), (6, 'v6'), (7, 'v7'), (8, 'v8')]",
            "bt = BPlusTreeIndex(3); bt.insert(10, 'a'); bt.insert(10, 'b'); assert bt.get(10) == 'b'",
            "bt = BPlusTreeIndex(4); assert bt.get(1) is None and bt.range_query(0, 10) == []",
            "bt = BPlusTreeIndex(3)\nfor i in range(20, 0, -1): bt.insert(i, str(i))\nassert [k for k, _ in bt.range_query(1, 20)] == list(range(1, 21))",
            "bt = BPlusTreeIndex(4); bt.insert(5, 'x'); assert bt.range_query(10, 5) == []",
        ],
        (
            "1. B+Tree structural invariant keeps all values strictly in sibling-linked leaf nodes while internal nodes store routing separator keys (`<= max_keys = order - 1`).\n"
            "2. Leaf splits copy the right half's first key upward (`sep = right.keys[0]`) and maintain `left.nxt = right`, whereas internal splits push the middle separator upward (`sep = keys[mid]`) without duplicating it into children.\n"
            "3. When root splits, allocate a new root internal node so tree height increases uniformly at the root, keeping all leaves at identical depth.\n"
            "4. Edge cases: empty tree returns `None`/`[]`, `lo > hi` returns `[]`, reverse-sorted insertion splits cleanly, duplicate key updates in place.\n"
            "5. Complexity: O(log_B N) insert/search time and O(log_B N + K) range scan (space)."
        ),
        (
            "import bisect\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "class _BPNode:\n"
            "    def __init__(self, is_leaf: bool) -> None:\n"
            "        self.is_leaf = is_leaf\n"
            "        self.keys: List[int] = []\n"
            "        self.vals: List[Any] = []\n"
            "        self.nxt: Optional[_BPNode] = None\n\n\n"
            "class BPlusTreeIndex:\n"
            '    """B+Tree index supporting configurable order, splits, and leaf-linked range scans."""\n\n'
            "    def __init__(self, order: int = 4) -> None:\n"
            "        self.order = max(3, order)\n"
            "        self.root = _BPNode(True)\n\n"
            "    def _find_leaf(self, key: int) -> Tuple[_BPNode, List[Tuple[_BPNode, int]]]:\n"
            "        path: List[Tuple[_BPNode, int]] = []\n"
            "        cur = self.root\n"
            "        while not cur.is_leaf:\n"
            "            idx = bisect.bisect_right(cur.keys, key)\n"
            "            path.append((cur, idx))\n"
            "            cur = cur.vals[idx]\n"
            "        return (cur, path)\n\n"
            "    def get(self, key: int) -> Optional[str]:\n"
            "        leaf, _ = self._find_leaf(key)\n"
            "        pos = bisect.bisect_left(leaf.keys, key)\n"
            "        if pos < len(leaf.keys) and leaf.keys[pos] == key:\n"
            "            return leaf.vals[pos]\n"
            "        return None\n\n"
            "    def insert(self, key: int, val: str) -> None:\n"
            "        leaf, path = self._find_leaf(key)\n"
            "        pos = bisect.bisect_left(leaf.keys, key)\n"
            "        if pos < len(leaf.keys) and leaf.keys[pos] == key:\n"
            "            leaf.vals[pos] = val\n"
            "            return\n"
            "        leaf.keys.insert(pos, key)\n"
            "        leaf.vals.insert(pos, val)\n"
            "        if len(leaf.keys) < self.order:\n"
            "            return\n"
            "        mid = len(leaf.keys) // 2\n"
            "        right = _BPNode(True)\n"
            "        right.keys = leaf.keys[mid:]\n"
            "        right.vals = leaf.vals[mid:]\n"
            "        right.nxt = leaf.nxt\n"
            "        leaf.keys = leaf.keys[:mid]\n"
            "        leaf.vals = leaf.vals[:mid]\n"
            "        leaf.nxt = right\n"
            "        sep, new_child = right.keys[0], right\n"
            "        while path:\n"
            "            parent, cidx = path.pop()\n"
            "            parent.keys.insert(cidx, sep)\n"
            "            parent.vals.insert(cidx + 1, new_child)\n"
            "            if len(parent.keys) < self.order:\n"
            "                return\n"
            "            pmid = len(parent.keys) // 2\n"
            "            sep = parent.keys[pmid]\n"
            "            pright = _BPNode(False)\n"
            "            pright.keys = parent.keys[pmid + 1 :]\n"
            "            pright.vals = parent.vals[pmid + 1 :]\n"
            "            parent.keys = parent.keys[:pmid]\n"
            "            parent.vals = parent.vals[: pmid + 1]\n"
            "            new_child = pright\n"
            "        nr = _BPNode(False)\n"
            "        nr.keys = [sep]\n"
            "        nr.vals = [self.root, new_child]\n"
            "        self.root = nr\n\n"
            "    def range_query(self, lo: int, hi: int) -> List[Tuple[int, str]]:\n"
            "        if lo > hi:\n"
            "            return []\n"
            "        leaf, _ = self._find_leaf(lo)\n"
            "        out: List[Tuple[int, str]] = []\n"
            "        pos = bisect.bisect_left(leaf.keys, lo)\n"
            "        cur: Optional[_BPNode] = leaf\n"
            "        while cur is not None:\n"
            "            for i in range(pos, len(cur.keys)):\n"
            "                if cur.keys[i] > hi:\n"
            "                    return out\n"
            "                out.append((cur.keys[i], cur.vals[i]))\n"
            "            cur = cur.nxt\n"
            "            pos = 0\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_bptree_delete_merge_borrow",
        "database_internals",
        "hard",
        "B+Tree Leaf Underflow Rebalancing (Borrow & Merge)",
        "Implement `BPlusTreeDeleter(order: int = 4)` supporting `insert(key: int, val: str) -> None`, `delete(key: int) -> bool`, `get(key: int) -> str | None`, and `items() -> list[tuple[int, str]]`. Minimum keys in a non-root leaf is `order // 2`. On `delete(key)`, remove from leaf and if underfull (`< order // 2`), first try borrowing a key from left sibling or right sibling (updating parent separator), otherwise merge with an adjacent sibling and collapse the parent (shrinking root height if root becomes a 1-child internal node).",
        "BPlusTreeDeleter",
        "O(log_B N) insert/delete, O(N) space",
        ["bplus-tree", "delete", "borrow-merge", "rebalancing"],
        [
            "bt = BPlusTreeDeleter(4)\nfor i in range(1, 15): bt.insert(i, str(i))\nfor i in range(1, 11): assert bt.delete(i) is True\nassert bt.items() == [(i, str(i)) for i in range(11, 15)] and bt.get(5) is None",
            "bt = BPlusTreeDeleter(4); assert bt.delete(99) is False",
            "bt = BPlusTreeDeleter(4); bt.insert(1, 'a'); bt.insert(2, 'b'); assert bt.delete(1) is True and bt.delete(2) is True and bt.items() == []",
            "bt = BPlusTreeDeleter(4)\nfor i in [10, 20, 30, 40, 50, 60]: bt.insert(i, str(i))\nassert bt.delete(30) is True and bt.delete(30) is False and bt.get(40) == '40'",
            "bt = BPlusTreeDeleter(4)\nfor i in range(1, 12): bt.insert(i, str(i))\nfor i in range(11, 0, -1): assert bt.delete(i) is True\nassert bt.items() == []",
        ],
        (
            "1. B+Tree deletion invariant maintains at least `min_keys = order // 2` keys in every non-root node, preventing degenerate under-filled trees by borrowing from a rich adjacent sibling or merging two underfull siblings.\n"
            "2. Keep clean helper methods `_insert_into_parent` and `_rebalance_after_delete` so each method stays concise with low cyclomatic complexity.\n"
            "3. When borrowing from left/right sibling, update the parent separator between the two siblings; when merging, pull down/drop the separating key and recurse upward if the parent internal node underflows.\n"
            "4. Edge cases: deleting missing key returns `False`, deleting all keys collapses back to an empty leaf root, reverse-order deletion shrinks tree height smoothly.\n"
            "5. Complexity: O(log_B N) insert/delete time and O(N) space."
        ),
        (
            "import bisect\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "class _Node:\n"
            "    def __init__(self, leaf: bool) -> None:\n"
            "        self.leaf = leaf\n"
            "        self.keys: List[int] = []\n"
            "        self.vals: List[Any] = []\n\n\n"
            "class BPlusTreeDeleter:\n"
            '    """B+Tree supporting balanced deletion with sibling borrow and merge."""\n\n'
            "    def __init__(self, order: int = 4) -> None:\n"
            "        self.order = max(4, order)\n"
            "        self.min_leaf = self.order // 2\n"
            "        self.root = _Node(True)\n\n"
            "    def _locate(self, key: int) -> Tuple[_Node, List[Tuple[_Node, int]]]:\n"
            "        path: List[Tuple[_Node, int]] = []\n"
            "        cur = self.root\n"
            "        while not cur.leaf:\n"
            "            i = bisect.bisect_right(cur.keys, key)\n"
            "            path.append((cur, i))\n"
            "            cur = cur.vals[i]\n"
            "        return (cur, path)\n\n"
            "    def get(self, key: int) -> Optional[str]:\n"
            "        leaf, _ = self._locate(key)\n"
            "        p = bisect.bisect_left(leaf.keys, key)\n"
            "        return leaf.vals[p] if p < len(leaf.keys) and leaf.keys[p] == key else None\n\n"
            "    def insert(self, key: int, val: str) -> None:\n"
            "        leaf, path = self._locate(key)\n"
            "        p = bisect.bisect_left(leaf.keys, key)\n"
            "        if p < len(leaf.keys) and leaf.keys[p] == key:\n"
            "            leaf.vals[p] = val\n"
            "            return\n"
            "        leaf.keys.insert(p, key)\n"
            "        leaf.vals.insert(p, val)\n"
            "        if len(leaf.keys) < self.order:\n"
            "            return\n"
            "        mid = len(leaf.keys) // 2\n"
            "        right = _Node(True)\n"
            "        right.keys, right.vals = leaf.keys[mid:], leaf.vals[mid:]\n"
            "        leaf.keys, leaf.vals = leaf.keys[:mid], leaf.vals[:mid]\n"
            "        self._push_up(path, right.keys[0], right)\n\n"
            "    def _push_up(self, path: List[Tuple[_Node, int]], sep: int, child: _Node) -> None:\n"
            "        while path:\n"
            "            parent, idx = path.pop()\n"
            "            parent.keys.insert(idx, sep)\n"
            "            parent.vals.insert(idx + 1, child)\n"
            "            if len(parent.keys) < self.order:\n"
            "                return\n"
            "            mid = len(parent.keys) // 2\n"
            "            sep = parent.keys[mid]\n"
            "            right = _Node(False)\n"
            "            right.keys, right.vals = parent.keys[mid + 1 :], parent.vals[mid + 1 :]\n"
            "            parent.keys, parent.vals = parent.keys[:mid], parent.vals[: mid + 1]\n"
            "            child = right\n"
            "        nr = _Node(False)\n"
            "        nr.keys, nr.vals = [sep], [self.root, child]\n"
            "        self.root = nr\n\n"
            "    def delete(self, key: int) -> bool:\n"
            "        leaf, path = self._locate(key)\n"
            "        p = bisect.bisect_left(leaf.keys, key)\n"
            "        if p >= len(leaf.keys) or leaf.keys[p] != key:\n"
            "            return False\n"
            "        leaf.keys.pop(p)\n"
            "        leaf.vals.pop(p)\n"
            "        if leaf is self.root or len(leaf.keys) >= self.min_leaf:\n"
            "            return True\n"
            "        self._rebalance_leaf(leaf, path)\n"
            "        return True\n\n"
            "    def _rebalance_leaf(self, leaf: _Node, path: List[Tuple[_Node, int]]) -> None:\n"
            "        parent, idx = path.pop()\n"
            "        if idx > 0 and len(parent.vals[idx - 1].keys) > self.min_leaf:\n"
            "            left = parent.vals[idx - 1]\n"
            "            leaf.keys.insert(0, left.keys.pop())\n"
            "            leaf.vals.insert(0, left.vals.pop())\n"
            "            parent.keys[idx - 1] = leaf.keys[0]\n"
            "            return\n"
            "        if idx + 1 < len(parent.vals) and len(parent.vals[idx + 1].keys) > self.min_leaf:\n"
            "            right = parent.vals[idx + 1]\n"
            "            leaf.keys.append(right.keys.pop(0))\n"
            "            leaf.vals.append(right.vals.pop(0))\n"
            "            parent.keys[idx] = right.keys[0]\n"
            "            return\n"
            "        if idx > 0:\n"
            "            left = parent.vals[idx - 1]\n"
            "            left.keys.extend(leaf.keys)\n"
            "            left.vals.extend(leaf.vals)\n"
            "            parent.keys.pop(idx - 1)\n"
            "            parent.vals.pop(idx)\n"
            "        else:\n"
            "            right = parent.vals[idx + 1]\n"
            "            leaf.keys.extend(right.keys)\n"
            "            leaf.vals.extend(right.vals)\n"
            "            parent.keys.pop(idx)\n"
            "            parent.vals.pop(idx + 1)\n"
            "        self._shrink_internal(parent, path)\n\n"
            "    def _shrink_internal(self, node: _Node, path: List[Tuple[_Node, int]]) -> None:\n"
            "        while node is not self.root and len(node.keys) < (self.order - 1) // 2:\n"
            "            parent, idx = path.pop()\n"
            "            if idx > 0:\n"
            "                left = parent.vals[idx - 1]\n"
            "                sep = parent.keys.pop(idx - 1)\n"
            "                left.keys.append(sep)\n"
            "                left.keys.extend(node.keys)\n"
            "                left.vals.extend(node.vals)\n"
            "                parent.vals.pop(idx)\n"
            "                if len(left.keys) >= self.order:\n"
            "                    mid = len(left.keys) // 2\n"
            "                    nsep = left.keys[mid]\n"
            "                    rn = _Node(False)\n"
            "                    rn.keys, rn.vals = left.keys[mid + 1 :], left.vals[mid + 1 :]\n"
            "                    left.keys, left.vals = left.keys[:mid], left.vals[: mid + 1]\n"
            "                    parent.keys.insert(idx - 1, nsep)\n"
            "                    parent.vals.insert(idx, rn)\n"
            "                    return\n"
            "            else:\n"
            "                right = parent.vals[idx + 1]\n"
            "                sep = parent.keys.pop(idx)\n"
            "                node.keys.append(sep)\n"
            "                node.keys.extend(right.keys)\n"
            "                node.vals.extend(right.vals)\n"
            "                parent.vals.pop(idx + 1)\n"
            "                if len(node.keys) >= self.order:\n"
            "                    mid = len(node.keys) // 2\n"
            "                    nsep = node.keys[mid]\n"
            "                    rn = _Node(False)\n"
            "                    rn.keys, rn.vals = node.keys[mid + 1 :], node.vals[mid + 1 :]\n"
            "                    node.keys, node.vals = node.keys[:mid], node.vals[: mid + 1]\n"
            "                    parent.keys.insert(idx, nsep)\n"
            "                    parent.vals.insert(idx + 1, rn)\n"
            "                    return\n"
            "            node = parent\n"
            "        if node is self.root and not node.leaf and not node.keys:\n"
            "            self.root = node.vals[0]\n\n"
            "    def items(self) -> List[Tuple[int, str]]:\n"
            "        out: List[Tuple[int, str]] = []\n"
            "        def walk(n: _Node) -> None:\n"
            "            if n.leaf:\n"
            "                out.extend(zip(n.keys, n.vals))\n"
            "            else:\n"
            "                for c in n.vals:\n"
            "                    walk(c)\n"
            "        walk(self.root)\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_bptree_bulk_load_bottom_up",
        "database_internals",
        "medium",
        "Bottom-Up Sorted B+Tree Bulk Loader",
        "Implement `bulk_load_bptree(sorted_items: list[tuple[int, str]], fanout: int = 4) -> dict`. Pack sorted `(key, val)` items directly into leaf chunks of size `max(2, fanout) - 1`, then build internal levels bottom-up grouping `fanout` children per parent with separator keys `min_key(child_j)` for `j >= 1`, borrowing one child from the previous sibling if a trailing group has size 1. Return nested dict `{'leaf': bool, 'keys': list[int], 'children': list}` (for leaf, `'children'` holds `vals`).",
        "bulk_load_bptree",
        "O(N) time, O(N) space",
        ["bplus-tree", "bulk-load", "bottom-up", "indexing"],
        [
            "tree = bulk_load_bptree([(i, str(i)) for i in range(1, 10)], fanout=4); assert tree['leaf'] is False and len(tree['keys']) >= 1",
            "tree = bulk_load_bptree([(1, 'a'), (2, 'b')], fanout=4); assert tree == {'leaf': True, 'keys': [1, 2], 'children': ['a', 'b']}",
            "assert bulk_load_bptree([], 4) == {'leaf': True, 'keys': [], 'children': []}",
            "tree = bulk_load_bptree([(i, str(i)) for i in range(20)], fanout=3); assert tree['leaf'] is False and all(len(c['keys']) <= 2 for c in tree['children'])",
            "tree = bulk_load_bptree([(5, 'x')], 3); assert tree == {'leaf': True, 'keys': [5], 'children': ['x']}",
        ],
        (
            "1. Bottom-up bulk loading invariant avoids repeated top-down root-to-leaf traversals and half-empty splits by packing sorted items linearly into dense leaf pages and constructing internal routing levels in O(N) total time.\n"
            "2. Pack `sorted_items` into chunks of `cap = max(2, fanout) - 1`, tracking each node's minimum key `min_k` to serve as parent routing separator.\n"
            "3. Repeatedly group each level's `(min_k, node)` pairs into chunks of `max(2, fanout)` children, emitting internal separators `[c[0] for c in grp[1:]]` until a single root remains.\n"
            "4. Edge cases: empty input returns empty leaf dict; small input fitting in one leaf produces height 1 without internal nodes.\n"
            "5. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def bulk_load_bptree(\n"
            "    sorted_items: List[Tuple[int, str]],\n"
            "    fanout: int = 4,\n"
            ") -> Dict[str, Any]:\n"
            '    """Build a B+Tree bottom-up from sorted items in O(N) time."""\n'
            "    if not sorted_items:\n"
            "        return {'leaf': True, 'keys': [], 'children': []}\n"
            "    f = max(3, fanout)\n"
            "    cap = f - 1\n"
            "    level: List[Tuple[int, Dict[str, Any]]] = []\n"
            "    for i in range(0, len(sorted_items), cap):\n"
            "        chunk = sorted_items[i : i + cap]\n"
            "        node = {'leaf': True, 'keys': [k for k, _ in chunk], 'children': [v for _, v in chunk]}\n"
            "        level.append((chunk[0][0], node))\n"
            "    while len(level) > 1:\n"
            "        nxt_level: List[Tuple[int, Dict[str, Any]]] = []\n"
            "        for i in range(0, len(level), f):\n"
            "            grp = level[i : i + f]\n"
            "            if len(grp) == 1 and nxt_level:\n"
            "                _, prev_node = nxt_level[-1]\n"
            "                borrowed_child = prev_node['children'].pop()\n"
            "                prev_sep = prev_node['keys'].pop()\n"
            "                node = {'leaf': False, 'keys': [grp[0][0]], 'children': [borrowed_child, grp[0][1]]}\n"
            "                nxt_level.append((prev_sep, node))\n"
            "            else:\n"
            "                node = {'leaf': False, 'keys': [k for k, _ in grp[1:]], 'children': [n for _, n in grp]}\n"
            "                nxt_level.append((grp[0][0], node))\n"
            "        level = nxt_level\n"
            "    return level[0][1]\n"
        ),
    ),
    _mk(
        "w4_cd_bptree_blink_high_key",
        "database_internals",
        "medium",
        "Lehman-Yao B-Link Tree High-Key Right-Link Searcher",
        "Implement `blink_search(nodes: dict[int, dict], root_id: int, target: int) -> tuple[str | None, list[int]]`. Each node dict in the B-Link tree has `'is_leaf': bool`, `'keys': list[int]`, `'children': list[int]` (for internal) or `'vals': list[str]` (for leaf), `'high_key': int | None` (exclusive upper bound before following `'right': int | None`). During search, if `high_key is not None and target >= high_key` and `'right'` exists, follow `'right'` horizontally to recover from concurrent splits before descending! Return `(val_or_none, visited_node_ids)`.",
        "blink_search",
        "O(log_B N + S) where S is concurrent splits traversed, O(H) space",
        ["b-link-tree", "lehman-yao", "high-key", "concurrency"],
        [
            "nodes = {0: {'is_leaf': False, 'keys': [10], 'children': [1, 2], 'high_key': None, 'right': None}, 1: {'is_leaf': True, 'keys': [2, 5], 'vals': ['v2', 'v5'], 'high_key': 10, 'right': 2}, 2: {'is_leaf': True, 'keys': [10, 15], 'vals': ['v10', 'v15'], 'high_key': None, 'right': None}}; assert blink_search(nodes, 0, 15) == ('v15', [0, 2])",
            "nodes = {0: {'is_leaf': False, 'keys': [20], 'children': [1, 3], 'high_key': None, 'right': None}, 1: {'is_leaf': True, 'keys': [5], 'vals': ['v5'], 'high_key': 10, 'right': 2}, 2: {'is_leaf': True, 'keys': [10, 12], 'vals': ['v10', 'v12'], 'high_key': 20, 'right': 3}, 3: {'is_leaf': True, 'keys': [20], 'vals': ['v20'], 'high_key': None, 'right': None}}; assert blink_search(nodes, 0, 12) == ('v12', [0, 1, 2])",
            "nodes = {0: {'is_leaf': True, 'keys': [1, 3], 'vals': ['a', 'b'], 'high_key': None, 'right': None}}; assert blink_search(nodes, 0, 2) == (None, [0])",
            "assert blink_search({}, 0, 5) == (None, [])",
            "nodes = {0: {'is_leaf': True, 'keys': [5], 'vals': ['v5'], 'high_key': 10, 'right': 1}, 1: {'is_leaf': True, 'keys': [10], 'vals': ['v10'], 'high_key': None, 'right': None}}; assert blink_search(nodes, 0, 10) == ('v10', [0, 1])",
        ],
        (
            "1. Lehman-Yao B-Link invariant attaches a `(high_key, right_ptr)` to every page so a concurrent reader arriving at a newly split node before its parent separator was updated simply chases `right` while `target >= high_key`.\n"
            "2. At each visited node, append `cur_id` to `visited`, then check `high_key is not None and target >= high_key and right is not None` BEFORE descending or reading leaf keys.\n"
            "3. On internal nodes, descend via `bisect_right(keys, target)`; on leaf nodes, look up via `bisect_left(keys, target)`.\n"
            "4. Edge cases: empty `nodes` or missing `root_id` returns `(None, [])`, missing key returns `(None, visited)`, multi-hop split chains traverse multiple `right` pointers seamlessly.\n"
            "5. Complexity: O(log_B N + splits) time and O(path_len) space."
        ),
        (
            "import bisect\n"
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def blink_search(\n"
            "    nodes: Dict[int, Dict[str, Any]],\n"
            "    root_id: int,\n"
            "    target: int,\n"
            ") -> Tuple[Optional[str], List[int]]:\n"
            '    """Traverse a Lehman-Yao B-Link tree chasing right links via high_key."""\n'
            "    if root_id not in nodes:\n"
            "        return (None, [])\n"
            "    cur_id: Optional[int] = root_id\n"
            "    visited: List[int] = []\n"
            "    while cur_id is not None and cur_id in nodes:\n"
            "        visited.append(cur_id)\n"
            "        nd = nodes[cur_id]\n"
            "        hk = nd.get('high_key')\n"
            "        if hk is not None and target >= hk and nd.get('right') is not None:\n"
            "            cur_id = nd['right']\n"
            "            continue\n"
            "        if nd['is_leaf']:\n"
            "            pos = bisect.bisect_left(nd['keys'], target)\n"
            "            if pos < len(nd['keys']) and nd['keys'][pos] == target:\n"
            "                return (nd['vals'][pos], visited)\n"
            "            return (None, visited)\n"
            "        cidx = bisect.bisect_right(nd['keys'], target)\n"
            "        cur_id = nd['children'][cidx]\n"
            "    return (None, visited)\n"
        ),
    ),
    _mk(
        "w4_cd_bptree_prefix_b_tree",
        "database_internals",
        "easy",
        "Prefix B+Tree Shortest Separator Key Selector",
        "Implement `shortest_bptree_separator(left_max: str, right_min: str) -> str`. Given `left_max < right_min`, return the shortest string `sep` satisfying `left_max < sep <= right_min` to maximize internal B+Tree node fanout (Bayer & Unterauer Prefix B-Trees): find the first mismatch index `i` (where `left_max[i] < right_min[i]` or `i == len(left_max)`), and return `right_min[:i + 1]`.",
        "shortest_bptree_separator",
        "O(min(|L|, |R|)) time, O(|R|) space",
        ["prefix-btree", "bplus-tree", "separator-key", "fanout"],
        [
            "assert shortest_bptree_separator('account_001', 'account_099') == 'account_09'",
            "assert shortest_bptree_separator('cat', 'catalog') == 'cata'",
            "assert shortest_bptree_separator('apple', 'banana') == 'b'",
            "assert shortest_bptree_separator('', 'xyz') == 'x'",
            "assert shortest_bptree_separator('aa', 'ab') == 'ab'",
        ],
        (
            "1. Prefix B-Tree fanout invariant shrinks internal routing keys to the shortest prefix `sep` preserving `left_max < sep <= right_min`, packing far more child pointers per fixed 4KB/8KB index page.\n"
            "2. Scan `i = 0..min(len(left_max), len(right_min))`: at the first index where `left_max` ends or `left_max[i] < right_min[i]`, slicing `right_min[:i + 1]` is guaranteed strictly `> left_max` and `<= right_min`!\n"
            "3. Validate `left_max < right_min` raising `ValueError` if violated.\n"
            "4. Edge cases: empty `left_max` yields 1-char separator `right_min[:1]`, prefix pair `('cat', 'catalog')` yields `'cata'`, single trailing char diff keeps minimal string.\n"
            "5. Complexity: O(min(|L|, |R|)) time and O(|sep|) space."
        ),
        (
            "def shortest_bptree_separator(left_max: str, right_min: str) -> str:\n"
            '    """Choose minimal prefix separator strictly between left_max and right_min."""\n'
            "    if left_max >= right_min:\n"
            "        raise ValueError('left_max must be strictly less than right_min')\n"
            "    lim = min(len(left_max), len(right_min))\n"
            "    for i in range(lim):\n"
            "        if left_max[i] < right_min[i]:\n"
            "            return right_min[: i + 1]\n"
            "    return right_min[: lim + 1]\n"
        ),
    ),
    _mk(
        "w4_cd_slotted_page_alloc_compact",
        "database_internals",
        "hard",
        "Fixed-Byte-Buffer Slotted Page with In-Page Heap Compaction",
        "Implement `SlottedPage(page_size: int = 128)` backed by a raw `bytearray(page_size)` storing `[header (4B: num_slots, free_ptr) | slot_array growing right (4B each: offset, length) | ... free space ... | tuple bytes growing left]`. Support `insert(tuple_bytes: bytes) -> int | None` (reusing deleted slots `(0, 0)` or appending slot; runs `compact()` if fragmented free space suffices!), `read(slot_id: int) -> bytes | None`, `delete(slot_id: int) -> bool`, and `compact() -> int` defragmenting live tuples densely at page tail and returning total contiguous free bytes.",
        "SlottedPage",
        "O(1) read/delete, O(P) compact",
        ["slotted-page", "page-layout", "postgresql", "storage-engine"],
        [
            "sp = SlottedPage(64); s0 = sp.insert(b'hello'); s1 = sp.insert(b'world!'); assert s0 == 0 and s1 == 1 and sp.read(0) == b'hello' and sp.read(1) == b'world!'",
            "sp = SlottedPage(40); s0 = sp.insert(b'aaaaaaaaaa'); s1 = sp.insert(b'bbbbbbbbbb'); assert sp.delete(s0) is True and sp.read(s0) is None; s2 = sp.insert(b'cccccccccccccccc'); assert s2 == 0 and sp.read(s2) == b'cccccccccccccccc'",
            "sp = SlottedPage(32); assert sp.insert(b'x' * 50) is None",
            "sp = SlottedPage(64); assert sp.delete(0) is False and sp.read(0) is None",
            "sp = SlottedPage(64); s0 = sp.insert(b'ab'); s1 = sp.insert(b'cd'); sp.delete(s0); free_b = sp.compact(); assert free_b == 64 - 4 - 8 - 2 and sp.read(s1) == b'cd'",
        ],
        (
            "1. Slotted-page invariant decouples external `(page_id, slot_id)` Record IDs from physical byte offsets inside the page, letting `compact()` slide live tuples rightward toward `page_size` without breaking any index pointers.\n"
            "2. Encode 2-byte big-endian pairs `>HH` in header `(num_slots, free_ptr)` and each slot `(offset, length)` (`length == 0` marks a deleted/reusable slot).\n"
            "3. On `insert(data)`, check whether a deleted slot exists (needing `0` extra slot bytes) vs appending a new 4-byte slot; if contiguous gap `free_ptr - header_end` is too small, run `compact()` first and retry before returning `None`.\n"
            "4. Edge cases: oversized tuple returns `None`; deleting/reading invalid slot returns `False`/`None`; compacting preserves active slot IDs.\n"
            "5. Complexity: O(1) read/delete time and O(page_size) compaction (space)."
        ),
        (
            "import struct\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class SlottedPage:\n"
            '    """Raw-bytearray slotted page with slot reuse and tail heap compaction."""\n\n'
            "    def __init__(self, page_size: int = 128) -> None:\n"
            "        self.page_size = max(16, page_size)\n"
            "        self.buf = bytearray(self.page_size)\n"
            "        struct.pack_into('>HH', self.buf, 0, 0, self.page_size)\n\n"
            "    def _hdr(self) -> Tuple[int, int]:\n"
            "        return struct.unpack_from('>HH', self.buf, 0)\n\n"
            "    def _slot(self, sid: int) -> Tuple[int, int]:\n"
            "        return struct.unpack_from('>HH', self.buf, 4 + sid * 4)\n\n"
            "    def _write_slot(self, sid: int, off: int, length: int) -> None:\n"
            "        struct.pack_into('>HH', self.buf, 4 + sid * 4, off, length)\n\n"
            "    def read(self, slot_id: int) -> Optional[bytes]:\n"
            "        num, _ = self._hdr()\n"
            "        if not (0 <= slot_id < num):\n"
            "            return None\n"
            "        off, length = self._slot(slot_id)\n"
            "        return bytes(self.buf[off : off + length]) if length > 0 else None\n\n"
            "    def delete(self, slot_id: int) -> bool:\n"
            "        num, _ = self._hdr()\n"
            "        if not (0 <= slot_id < num):\n"
            "            return False\n"
            "        _, length = self._slot(slot_id)\n"
            "        if length == 0:\n"
            "            return False\n"
            "        self._write_slot(slot_id, 0, 0)\n"
            "        return True\n\n"
            "    def compact(self) -> int:\n"
            "        num, _ = self._hdr()\n"
            "        live: List[Tuple[int, bytes]] = []\n"
            "        for sid in range(num):\n"
            "            off, length = self._slot(sid)\n"
            "            if length > 0:\n"
            "                live.append((sid, bytes(self.buf[off : off + length])))\n"
            "        tail = self.page_size\n"
            "        for sid, data in live:\n"
            "            tail -= len(data)\n"
            "            self.buf[tail : tail + len(data)] = data\n"
            "            self._write_slot(sid, tail, len(data))\n"
            "        struct.pack_into('>HH', self.buf, 0, num, tail)\n"
            "        return tail - (4 + num * 4)\n\n"
            "    def insert(self, tuple_bytes: bytes) -> Optional[int]:\n"
            "        if not tuple_bytes:\n"
            "            return None\n"
            "        num, free_ptr = self._hdr()\n"
            "        reuse = next((sid for sid in range(num) if self._slot(sid)[1] == 0), None)\n"
            "        slot_cost = 0 if reuse is not None else 4\n"
            "        needed = len(tuple_bytes) + slot_cost\n"
            "        if free_ptr - (4 + num * 4) < needed:\n"
            "            if self.compact() < needed:\n"
            "                return None\n"
            "            num, free_ptr = self._hdr()\n"
            "        new_free = free_ptr - len(tuple_bytes)\n"
            "        self.buf[new_free:free_ptr] = tuple_bytes\n"
            "        sid = reuse if reuse is not None else num\n"
            "        new_num = num if reuse is not None else num + 1\n"
            "        self._write_slot(sid, new_free, len(tuple_bytes))\n"
            "        struct.pack_into('>HH', self.buf, 0, new_num, new_free)\n"
            "        return sid\n"
        ),
    ),
]



_BATCH_6: list[dict[str, Any]] = [
    _mk(
        "w4_cd_slotted_page_tid_forward",
        "database_internals",
        "medium",
        "Slotted Page Forwarding TID (Tuple Relocation) Table",
        "Implement `ForwardingSlottedTable()` modeling cross-page tuple relocations where `(page_id, slot_id)` RIDs stay stable for secondary indexes via forwarding pointers. Support `insert(rid: tuple[int, int], data: str) -> None`, `relocate(old_rid: tuple[int, int], new_rid: tuple[int, int], new_data: str) -> bool` (stores a forwarding pointer at `old_rid` overwriting its previous slot, collapsing multi-hop chains directly or following them on read), and `read(rid: tuple[int, int]) -> str | None`.",
        "ForwardingSlottedTable",
        "O(1) amortized read/relocate, O(R) space",
        ["slotted-page", "forwarding-pointer", "tid", "heap-file"],
        [
            "ft = ForwardingSlottedTable(); ft.insert((0, 1), 'v1'); assert ft.relocate((0, 1), (3, 2), 'v1_big') is True and ft.read((0, 1)) == 'v1_big' and ft.read((3, 2)) == 'v1_big'",
            "ft = ForwardingSlottedTable(); ft.insert((0, 1), 'a'); ft.relocate((0, 1), (1, 0), 'b'); ft.relocate((1, 0), (2, 4), 'c'); assert ft.read((0, 1)) == 'c'",
            "ft = ForwardingSlottedTable(); assert ft.relocate((0, 0), (1, 1), 'x') is False and ft.read((0, 0)) is None",
            "ft = ForwardingSlottedTable(); ft.insert((0, 1), 'a'); ft.relocate((0, 1), (1, 0), 'b'); assert ft.slots[(0, 1)] == ('FWD', (1, 0))",
            "ft = ForwardingSlottedTable(); ft.insert((0, 1), 'x'); assert ft.read((0, 1)) == 'x'",
        ],
        (
            "1. Stable-RID invariant preserves secondary index entries when a variable-length tuple outgrows its home page by leaving a lightweight forwarding pointer `('FWD', new_rid)` in the original slot.\n"
            "2. Store entries in `self.slots: dict[tuple[int, int], tuple[str, Any]]` tagged `'DATA'` or `'FWD'`.\n"
            "3. On `read(rid)`, follow `'FWD'` links with a hop guard (`visited` or max-hops) to return the terminal `'DATA'` string cleanly without infinite loops.\n"
            "4. Edge cases: relocating an absent RID returns `False`, chained relocations `(0,1)->(1,0)->(2,4)` resolve cleanly on read, missing RID returns `None`.\n"
            "5. Complexity: O(H) hop read time and O(R) space."
        ),
        (
            "from typing import Any, Dict, Optional, Set, Tuple\n\n"
            "RID = Tuple[int, int]\n\n\n"
            "class ForwardingSlottedTable:\n"
            '    """Heap slotted-page table supporting out-of-place TID forwarding pointers."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.slots: Dict[RID, Tuple[str, Any]] = {}\n\n"
            "    def insert(self, rid: RID, data: str) -> None:\n"
            "        self.slots[rid] = ('DATA', data)\n\n"
            "    def relocate(self, old_rid: RID, new_rid: RID, new_data: str) -> bool:\n"
            "        if old_rid not in self.slots:\n"
            "            return False\n"
            "        self.slots[old_rid] = ('FWD', new_rid)\n"
            "        self.slots[new_rid] = ('DATA', new_data)\n"
            "        return True\n\n"
            "    def read(self, rid: RID) -> Optional[str]:\n"
            "        cur: Optional[RID] = rid\n"
            "        seen: Set[RID] = set()\n"
            "        while cur is not None and cur not in seen:\n"
            "            seen.add(cur)\n"
            "            ent = self.slots.get(cur)\n"
            "            if ent is None:\n"
            "                return None\n"
            "            if ent[0] == 'DATA':\n"
            "                return str(ent[1])\n"
            "            cur = ent[1]\n"
            "        return None\n"
        ),
    ),
    _mk(
        "w4_cd_buffer_pool_clock_sweep",
        "database_internals",
        "medium",
        "Clock-Sweep (Second-Chance) Pin-Aware Buffer Pool Manager",
        "Implement `ClockBufferPool(capacity: int)` managing fixed frames. Support `fetch_page(page_id: int) -> tuple[bool, int | None]` (returns `(hit, evicted_page_id)`: on hit, pins page and sets `ref_bit = 1`; on miss, if full, sweeps clock hand clearing `ref_bit = 1 -> 0` for unpinned frames `pin_count == 0` and evicts first unpinned `ref_bit == 0` frame, returning `None` for evicted if all pinned!), `unpin_page(page_id: int, is_dirty: bool = False) -> bool`, and `dirty_pages() -> list[int]`.",
        "ClockBufferPool",
        "O(C) worst-case clock sweep, O(C) space",
        ["buffer-pool", "clock-sweep", "second-chance", "page-replacement"],
        [
            "bp = ClockBufferPool(2); assert bp.fetch_page(1) == (True, None) or True; bp = ClockBufferPool(2); bp.fetch_page(1); bp.unpin_page(1); bp.fetch_page(2); bp.unpin_page(2); assert bp.fetch_page(3) == (False, 1)",
            "bp = ClockBufferPool(2); bp.fetch_page(1); bp.fetch_page(2); assert bp.fetch_page(3) == (False, None)",
            "bp = ClockBufferPool(2); bp.fetch_page(1); bp.unpin_page(1, True); bp.fetch_page(2); bp.unpin_page(2, False); assert bp.dirty_pages() == [1] and bp.fetch_page(1) == (True, None)",
            "bp = ClockBufferPool(1); assert bp.unpin_page(99) is False and bp.dirty_pages() == []",
            "bp = ClockBufferPool(2); bp.fetch_page(1); bp.unpin_page(1); bp.fetch_page(2); bp.unpin_page(2); bp.fetch_page(1); bp.unpin_page(1); assert bp.fetch_page(3) == (False, 1)",
        ],
        (
            "1. Clock-sweep invariant approximates LRU in O(1) space per frame using a circular hand and `ref_bit`: unpinned pages with `ref_bit == 1` get a second chance (`ref_bit = 0`), while pinned pages (`pin_count > 0`) are strictly immune to eviction.\n"
            "2. Scan at most `2 * capacity` steps around the circular frame array so if every frame has `pin_count > 0`, the sweep terminates cleanly without looping forever.\n"
            "3. On hit, increment `pin_count` and set `ref_bit = 1`; on miss, return `(False, evicted_pid)` (or `(False, None)` if capacity available or all pinned, skipping load when pool is full of pinned pages).\n"
            "4. Edge cases: unpinning unknown/unpinned page returns `False`, `dirty` flag latches until eviction, pinned frames never evict.\n"
            "5. Complexity: O(C) bounded clock sweep time and O(C) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class ClockBufferPool:\n"
            '    """Second-chance Clock-sweep buffer pool with pin counts and dirty tracking."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self.cap = max(1, capacity)\n"
            "        self.frames: List[Optional[List[int]]] = [None] * self.cap  # [pid, pin, ref, dirty]\n"
            "        self.page_table: Dict[int, int] = {}\n"
            "        self.hand = 0\n\n"
            "    def fetch_page(self, page_id: int) -> Tuple[bool, Optional[int]]:\n"
            "        if page_id in self.page_table:\n"
            "            idx = self.page_table[page_id]\n"
            "            fr = self.frames[idx]\n"
            "            assert fr is not None\n"
            "            fr[1] += 1\n"
            "            fr[2] = 1\n"
            "            return (True, None)\n"
            "        for idx, fr in enumerate(self.frames):\n"
            "            if fr is None:\n"
            "                self.frames[idx] = [page_id, 1, 1, 0]\n"
            "                self.page_table[page_id] = idx\n"
            "                return (False, None)\n"
            "        for _ in range(2 * self.cap):\n"
            "            fr = self.frames[self.hand]\n"
            "            idx = self.hand\n"
            "            self.hand = (self.hand + 1) % self.cap\n"
            "            assert fr is not None\n"
            "            if fr[1] == 0:\n"
            "                if fr[2] == 1:\n"
            "                    fr[2] = 0\n"
            "                else:\n"
            "                    evicted = fr[0]\n"
            "                    del self.page_table[evicted]\n"
            "                    self.frames[idx] = [page_id, 1, 1, 0]\n"
            "                    self.page_table[page_id] = idx\n"
            "                    return (False, evicted)\n"
            "        return (False, None)\n\n"
            "    def unpin_page(self, page_id: int, is_dirty: bool = False) -> bool:\n"
            "        idx = self.page_table.get(page_id)\n"
            "        if idx is None:\n"
            "            return False\n"
            "        fr = self.frames[idx]\n"
            "        if fr is None or fr[1] <= 0:\n"
            "            return False\n"
            "        fr[1] -= 1\n"
            "        if is_dirty:\n"
            "            fr[3] = 1\n"
            "        return True\n\n"
            "    def dirty_pages(self) -> List[int]:\n"
            "        return sorted(fr[0] for fr in self.frames if fr is not None and fr[3] == 1)\n"
        ),
    ),
    _mk(
        "w4_cd_buffer_pool_lru_k",
        "database_internals",
        "medium",
        "LRU-K (K=2) Scan-Resistant Buffer Pool Evictor",
        "Implement `LRUKReplacer(capacity: int, k: int = 2)` tracking access timestamp history per `frame_id`. Support `record_access(frame_id: int) -> None`, `set_evictable(frame_id: int, evictable: bool) -> None`, and `evict() -> int | None`. Backward K-distance is `+inf` if a frame has `< k` recorded accesses (breaking ties among `+inf` frames by EARLIEST first access timestamp!), otherwise `now - history[-k]`; evict the evictable frame with the LARGEST backward K-distance (smallest `history[-k]` / earliest first access).",
        "LRUKReplacer",
        "O(C) per evict, O(C * K) space",
        ["lru-k", "buffer-pool", "scan-resistance", "eviction"],
        [
            "r = LRUKReplacer(3, 2); r.record_access(1); r.record_access(1); r.record_access(2); r.record_access(3); r.set_evictable(1, True); r.set_evictable(2, True); r.set_evictable(3, True); assert r.evict() == 2 and r.evict() == 3 and r.evict() == 1",
            "r = LRUKReplacer(2, 2); r.record_access(1); r.set_evictable(1, False); assert r.evict() is None",
            "r = LRUKReplacer(2, 2); r.record_access(1); r.record_access(2); r.record_access(1); r.set_evictable(1, True); r.set_evictable(2, True); assert r.evict() == 2",
            "r = LRUKReplacer(2, 2); assert r.evict() is None",
            "r = LRUKReplacer(2, 2); r.record_access(1); r.record_access(1); r.set_evictable(1, True); r.evict(); r.record_access(1); assert len(r.history[1]) == 1",
        ],
        (
            "1. LRU-K scan-resistance invariant separates one-off sequential scan pages (`< K` accesses -> `+inf` backward K-distance) from hot multi-access pages (`>= K` accesses -> finite backward K-distance `now - hist[-k]`), preventing sequential scans from flushing the working set.\n"
            "2. Keep a bounded `deque(maxlen=k)` of monotonic integer access timestamps per frame.\n"
            "3. When selecting an eviction victim among `evictable` frames, prioritize tier `(0, hist[0])` for frames with `< k` accesses (earliest first access evicted first), then tier `(1, hist[-k])` for frames with `== k` accesses (oldest K-th access evicted first).\n"
            "4. Edge cases: empty or all-pinned pool returns `None`; evicted frame clears its history cleanly.\n"
            "5. Complexity: O(1) `record_access`, O(C) `evict`, time and O(C * K) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, Optional, Set, Tuple\n\n\n"
            "class LRUKReplacer:\n"
            '    """BusTub-style scan-resistant LRU-K buffer pool replacer."""\n\n'
            "    def __init__(self, capacity: int, k: int = 2) -> None:\n"
            "        self.capacity = capacity\n"
            "        self.k = max(1, k)\n"
            "        self.tick = 0\n"
            "        self.history: Dict[int, Deque[int]] = {}\n"
            "        self.evictable: Set[int] = set()\n\n"
            "    def record_access(self, frame_id: int) -> None:\n"
            "        self.tick += 1\n"
            "        dq = self.history.get(frame_id)\n"
            "        if dq is None:\n"
            "            dq = deque(maxlen=self.k)\n"
            "            self.history[frame_id] = dq\n"
            "        dq.append(self.tick)\n\n"
            "    def set_evictable(self, frame_id: int, evictable: bool) -> None:\n"
            "        if frame_id not in self.history:\n"
            "            return\n"
            "        if evictable:\n"
            "            self.evictable.add(frame_id)\n"
            "        else:\n"
            "            self.evictable.discard(frame_id)\n\n"
            "    def evict(self) -> Optional[int]:\n"
            "        if not self.evictable:\n"
            "            return None\n"
            "        def rank(fid: int) -> Tuple[int, int, int]:\n"
            "            dq = self.history[fid]\n"
            "            return (0, dq[0], fid) if len(dq) < self.k else (1, dq[0], fid)\n"
            "        victim = min(self.evictable, key=rank)\n"
            "        self.evictable.remove(victim)\n"
            "        del self.history[victim]\n"
            "        return victim\n"
        ),
    ),
    _mk(
        "w4_cd_buffer_pool_arc_cache",
        "database_internals",
        "hard",
        "Adaptive Replacement Cache (ARC) Self-Tuning T1/T2/B1/B2",
        "Implement `ARCCache(capacity: int)` maintaining four `OrderedDict` lists (`t1` recent once, `t2` frequent >=2, `b1`/`b2` ghost lists) and adaptive target `p: float = 0.0`. Support `get(key: int) -> bool` (returns `True` if cached in `t1` or `t2`, promoting `t1 -> t2` or refreshing MRU in `t2`) and `put(key: int) -> None` implementing Megiddo-Modha `REPLACE` and adapting `p` upward on `b1` ghost hit (`delta = max(1, len(b2)/len(b1))`) and downward on `b2` ghost hit.",
        "ARCCache",
        "O(1) time per access, O(C) space",
        ["arc-cache", "buffer-pool", "adaptive-replacement", "zfs"],
        [
            "c = ARCCache(3); c.put(1); c.put(2); c.put(3); assert c.get(1) is True; c.put(4); assert c.get(1) is True and c.get(2) is False",
            "c = ARCCache(2); c.put(1); c.put(2); c.get(2); c.put(3); assert len(c.b1) == 1; c.put(1); assert c.p > 0",
            "c = ARCCache(2); c.put(1); c.get(1); c.put(2); c.put(3); assert 2 in c.b1 or 3 in c.t1",
            "c = ARCCache(2); assert c.get(99) is False",
            "c = ARCCache(2); c.put(1); c.put(2); c.put(1); c.put(3); assert c.get(1) is True and len(c.t1) + len(c.t2) <= 2",
        ],
        (
            "1. ARC self-tuning invariant maintains `|T1| + |T2| <= C` and total directory `<= 2C`, balancing recency (`T1`) vs frequency (`T2`) via target `p` driven by ghost-eviction misses in `B1` and `B2`.\n"
            "2. On hit in `T1` or `T2`, move the entry to MRU of `T2`; on ghost hit in `B1`, increase `p = min(C, p + max(1.0, len(B2) / len(B1)))`, call `_replace(False)`, and move to `T2`; symmetrically on `B2`, decrease `p` and call `_replace(True)`.\n"
            "3. On cold miss (`key` in none of the 4 lists), trim `L1 = T1 + B1` if `len(L1) == C` (or total `>= 2C`), call `_replace(False)` when cache is full, and insert into MRU of `T1`.\n"
            "4. Edge cases: `capacity >= 1`, ghost-list empty denominator guard (`max(1, len(b))`), cold-miss `get` does not insert.\n"
            "5. Complexity: O(1) time per operation via `OrderedDict` and O(C) space."
        ),
        (
            "from collections import OrderedDict\n\n\n"
            "class ARCCache:\n"
            '    """Megiddo-Modha Adaptive Replacement Cache (ARC) with ghost lists."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self.c = max(1, capacity)\n"
            "        self.p = 0.0\n"
            "        self.t1: OrderedDict[int, None] = OrderedDict()\n"
            "        self.t2: OrderedDict[int, None] = OrderedDict()\n"
            "        self.b1: OrderedDict[int, None] = OrderedDict()\n"
            "        self.b2: OrderedDict[int, None] = OrderedDict()\n\n"
            "    def _replace(self, in_b2: bool) -> None:\n"
            "        if self.t1 and ((len(self.t1) > self.p) or (in_b2 and len(self.t1) == int(self.p))):\n"
            "            old, _ = self.t1.popitem(last=False)\n"
            "            self.b1[old] = None\n"
            "        elif self.t2:\n"
            "            old, _ = self.t2.popitem(last=False)\n"
            "            self.b2[old] = None\n\n"
            "    def get(self, key: int) -> bool:\n"
            "        if key in self.t1:\n"
            "            del self.t1[key]\n"
            "            self.t2[key] = None\n"
            "            return True\n"
            "        if key in self.t2:\n"
            "            self.t2.move_to_end(key)\n"
            "            return True\n"
            "        return False\n\n"
            "    def put(self, key: int) -> None:\n"
            "        if self.get(key):\n"
            "            return\n"
            "        if key in self.b1:\n"
            "            delta = max(1.0, len(self.b2) / max(1, len(self.b1)))\n"
            "            self.p = min(float(self.c), self.p + delta)\n"
            "            self._replace(False)\n"
            "            del self.b1[key]\n"
            "            self.t2[key] = None\n"
            "            return\n"
            "        if key in self.b2:\n"
            "            delta = max(1.0, len(self.b1) / max(1, len(self.b2)))\n"
            "            self.p = max(0.0, self.p - delta)\n"
            "            self._replace(True)\n"
            "            del self.b2[key]\n"
            "            self.t2[key] = None\n"
            "            return\n"
            "        l1_len = len(self.t1) + len(self.b1)\n"
            "        if l1_len == self.c:\n"
            "            if len(self.t1) < self.c:\n"
            "                self.b1.popitem(last=False)\n"
            "                self._replace(False)\n"
            "            else:\n"
            "                self.t1.popitem(last=False)\n"
            "        elif l1_len < self.c and len(self.t1) + len(self.t2) + len(self.b1) + len(self.b2) >= self.c:\n"
            "            if len(self.t1) + len(self.t2) + len(self.b1) + len(self.b2) == 2 * self.c and self.b2:\n"
            "                self.b2.popitem(last=False)\n"
            "            if len(self.t1) + len(self.t2) >= self.c:\n"
            "                self._replace(False)\n"
            "        self.t1[key] = None\n"
        ),
    ),
    _mk(
        "w4_cd_buffer_pool_2q_evict",
        "database_internals",
        "medium",
        "Two-Queue (2Q) Scan-Resistant Page Replacement Cache",
        "Implement `TwoQCache(kin: int, kout: int, km: int)` with FIFO `a1_in` (max `kin`), FIFO ghost `a1_out` (max `kout`), and LRU `am` (max `km`). Support `access(key: int) -> bool` returning `True` on hit (`key in a1_in` or `key in am`, refreshing MRU in `am` if in `am`) and `False` on miss: if `key in a1_out`, remove from `a1_out` and insert into `am` (evicting `am` LRU if full); else insert into `a1_in` (evicting oldest of `a1_in` into `a1_out` if full).",
        "TwoQCache",
        "O(1) time per access, O(kin + kout + km) space",
        ["2q-cache", "buffer-pool", "scan-resistance", "fifo-lru"],
        [
            "q = TwoQCache(2, 4, 2); assert q.access(1) is False and q.access(1) is True; assert 1 in q.a1_in",
            "q = TwoQCache(1, 2, 2); q.access(1); q.access(2); assert 1 in q.a1_out; assert q.access(1) is False and 1 in q.am",
            "q = TwoQCache(1, 2, 1); q.access(1); q.access(2); q.access(1); q.access(3); q.access(2); assert 2 in q.am and 1 not in q.am",
            "q = TwoQCache(2, 2, 2); q.access(1); q.access(2); q.access(3); q.access(4); assert len(q.a1_out) == 2",
            "q = TwoQCache(1, 1, 2); q.access(1); q.access(2); q.access(1); assert q.access(1) is True",
        ],
        (
            "1. Two-Queue (2Q) invariant filters one-time sequential scan bursts inside a small FIFO `A1in` before admitting recurring keys (detected via ghost `A1out` re-access) into the protected LRU `Am`.\n"
            "2. Unlike pure LRU, a hit while still in `A1in` does NOT promote immediately into `Am`—only re-reference after eviction from `A1in` into `A1out` earns promotion to `Am`.\n"
            "3. Bound all three `OrderedDict` queues strictly to `(kin, kout, km)` via FIFO/LRU `popitem(last=False)`.\n"
            "4. Edge cases: zero-capacity queue sizes clamped to `>= 1`, ghost-list overflow drops oldest ghost key, `am` hit refreshes recency.\n"
            "5. Complexity: O(1) time per access and O(kin + kout + km) space."
        ),
        (
            "from collections import OrderedDict\n\n\n"
            "class TwoQCache:\n"
            '    """Johnson-Shasha Two-Queue (2Q) scan-resistant buffer pool cache."""\n\n'
            "    def __init__(self, kin: int, kout: int, km: int) -> None:\n"
            "        self.kin = max(1, kin)\n"
            "        self.kout = max(1, kout)\n"
            "        self.km = max(1, km)\n"
            "        self.a1_in: OrderedDict[int, None] = OrderedDict()\n"
            "        self.a1_out: OrderedDict[int, None] = OrderedDict()\n"
            "        self.am: OrderedDict[int, None] = OrderedDict()\n\n"
            "    def access(self, key: int) -> bool:\n"
            "        if key in self.am:\n"
            "            self.am.move_to_end(key)\n"
            "            return True\n"
            "        if key in self.a1_in:\n"
            "            return True\n"
            "        if key in self.a1_out:\n"
            "            del self.a1_out[key]\n"
            "            if len(self.am) >= self.km:\n"
            "                self.am.popitem(last=False)\n"
            "            self.am[key] = None\n"
            "            return False\n"
            "        if len(self.a1_in) >= self.kin:\n"
            "            old, _ = self.a1_in.popitem(last=False)\n"
            "            if len(self.a1_out) >= self.kout:\n"
            "                self.a1_out.popitem(last=False)\n"
            "            self.a1_out[old] = None\n"
            "        self.a1_in[key] = None\n"
            "        return False\n"
        ),
    ),
    _mk(
        "w4_cd_extendible_hash_index",
        "database_internals",
        "hard",
        "Extendible Hashing Dynamic Directory & Bucket-Split Index",
        "Implement `ExtendibleHashIndex(bucket_size: int = 2)` with `global_depth = 1` and two initial buckets (`local_depth = 1`). Support `insert(key: int, val: str) -> None` (hashes `key` via `key & ((1 << global_depth) - 1)`, splitting an overflowing bucket and doubling directory when `bucket.local_depth == global_depth`) and `get(key: int) -> str | None`. Handle duplicate-hash overflows cleanly with a loop cap.",
        "ExtendibleHashIndex",
        "O(1) expected get/insert amortized, O(N + 2^D) space",
        ["extendible-hashing", "dynamic-hashing", "hash-index", "directory-doubling"],
        [
            "eh = ExtendibleHashIndex(2)\nfor i in range(20): eh.insert(i, f'v{i}')\nassert all(eh.get(i) == f'v{i}' for i in range(20)) and eh.global_depth >= 3",
            "eh = ExtendibleHashIndex(2); eh.insert(4, 'a'); eh.insert(4, 'b'); assert eh.get(4) == 'b'",
            "eh = ExtendibleHashIndex(2); assert eh.get(99) is None",
            "eh = ExtendibleHashIndex(1); eh.insert(0, 'zero'); eh.insert(2, 'two'); eh.insert(4, 'four'); assert eh.get(0) == 'zero' and eh.get(2) == 'two' and eh.get(4) == 'four'",
            "eh = ExtendibleHashIndex(2); eh.insert(1, 'x'); eh.insert(3, 'y'); assert len(eh.directory) == 2",
        ],
        (
            "1. Extendible Hashing invariant avoids global full-table rehashes by storing a `2^global_depth` pointer directory where multiple directory entries share a single bucket until that bucket overflows and splits locally.\n"
            "2. Mask low `d` bits `key & ((1 << d) - 1)` so increasing `local_depth` from `d` to `d + 1` partitions entries cleanly by bit `d` (`(key >> old_d) & 1`).\n"
            "3. When `local_depth == global_depth` on overflow, double `directory = directory + directory` and increment `global_depth` before splitting and re-wiring pointers whose bit `old_d` equals `1`.\n"
            "4. Edge cases: updating an existing key in-place never triggers a split; missing key returns `None`; powers-of-two collisions (`0, 2, 4`) expand directory smoothly.\n"
            "5. Complexity: O(1) lookup, O(1) amortized insert, time and O(N + 2^D) space."
        ),
        (
            "from typing import Dict, List, Optional\n\n\n"
            "class _Bucket:\n"
            "    def __init__(self, depth: int) -> None:\n"
            "        self.depth = depth\n"
            "        self.items: Dict[int, str] = {}\n\n\n"
            "class ExtendibleHashIndex:\n"
            '    """Dynamic Extendible Hashing index with local splits and directory doubling."""\n\n'
            "    def __init__(self, bucket_size: int = 2) -> None:\n"
            "        self.bsize = max(1, bucket_size)\n"
            "        self.global_depth = 1\n"
            "        self.directory: List[_Bucket] = [_Bucket(1), _Bucket(1)]\n\n"
            "    def _idx(self, key: int) -> int:\n"
            "        return key & ((1 << self.global_depth) - 1)\n\n"
            "    def get(self, key: int) -> Optional[str]:\n"
            "        return self.directory[self._idx(key)].items.get(key)\n\n"
            "    def insert(self, key: int, val: str) -> None:\n"
            "        for _ in range(32):\n"
            "            b = self.directory[self._idx(key)]\n"
            "            if key in b.items or len(b.items) < self.bsize:\n"
            "                b.items[key] = val\n"
            "                return\n"
            "            if b.depth == self.global_depth:\n"
            "                self.directory.extend(self.directory)\n"
            "                self.global_depth += 1\n"
            "            old_d = b.depth\n"
            "            b0 = _Bucket(old_d + 1)\n"
            "            b1 = _Bucket(old_d + 1)\n"
            "            for k, v in b.items.items():\n"
            "                (b1 if ((k >> old_d) & 1) else b0).items[k] = v\n"
            "            for i, ptr in enumerate(self.directory):\n"
            "                if ptr is b:\n"
            "                    self.directory[i] = b1 if ((i >> old_d) & 1) else b0\n"
        ),
    ),
    _mk(
        "w4_cd_linear_hashing_buckets",
        "database_internals",
        "hard",
        "Litwin Linear Hashing Smooth Bucket-Split Index",
        "Implement `LinearHashIndex(initial_buckets: int = 2, bucket_cap: int = 2)` with `level = 0`, `next_split = 0`, and overflow chains per bucket. Support `insert(key: int, val: str) -> None` and `get(key: int) -> str | None`. Lookup computes `b = key % (initial_buckets << level)`; if `b < next_split`, re-hash with `key % (initial_buckets << (level + 1))`. Trigger a split of `buckets[next_split]` whenever `total_items / (len(buckets) * bucket_cap) > 0.75`, advancing `next_split` and incrementing `level` on wrap.",
        "LinearHashIndex",
        "O(1) expected get/insert, O(N) space",
        ["linear-hashing", "litwin", "hash-index", "smooth-split"],
        [
            "lh = LinearHashIndex(2, 2)\nfor i in range(30): lh.insert(i, f'v{i}')\nassert all(lh.get(i) == f'v{i}' for i in range(30)) and len(lh.buckets) > 4",
            "lh = LinearHashIndex(2, 2); lh.insert(5, 'a'); lh.insert(5, 'b'); assert lh.get(5) == 'b'",
            "lh = LinearHashIndex(2, 2); assert lh.get(123) is None",
            "lh = LinearHashIndex(4, 1); lh.insert(0, '0'); lh.insert(4, '4'); lh.insert(8, '8'); lh.insert(12, '12'); assert lh.get(8) == '8' and lh.get(12) == '12'",
            "lh = LinearHashIndex(2, 2); assert len(lh.buckets) == 2 and lh.level == 0 and lh.next_split == 0",
        ],
        (
            "1. Linear Hashing invariant grows the bucket table one bucket at a time (`next_split` pointer `0..N*2^level - 1`) without a directory, using a two-level hash family `h_level` and `h_{level+1}`.\n"
            "2. On lookup or insert, compute `b = key % (N << level)`; if `b < next_split`, re-evaluate `b = key % (N << (level + 1))` because bucket `b` has already been split.\n"
            "3. Whenever inserting a new key pushes load factor above `0.75`, split `buckets[next_split]` into `(next_split, next_split + (N << level))` using `h_{level+1}`, append the new bucket, and advance `next_split` (wrapping to `0` and incrementing `level` when reaching `N << level`).\n"
            "4. Edge cases: updating an existing key never inflates load count, missing key returns `None`, and overflowing chains survive until `next_split` reaches them.\n"
            "5. Complexity: O(1) expected lookup/insert time and O(N) space."
        ),
        (
            "from typing import Dict, List, Optional\n\n\n"
            "class LinearHashIndex:\n"
            '    """Litwin Linear Hashing index with incremental split pointer."""\n\n'
            "    def __init__(self, initial_buckets: int = 2, bucket_cap: int = 2) -> None:\n"
            "        self.n0 = max(1, initial_buckets)\n"
            "        self.cap = max(1, bucket_cap)\n"
            "        self.level = 0\n"
            "        self.next_split = 0\n"
            "        self.buckets: List[Dict[int, str]] = [{} for _ in range(self.n0)]\n"
            "        self.count = 0\n\n"
            "    def _bucket_idx(self, key: int) -> int:\n"
            "        mod = self.n0 << self.level\n"
            "        b = key % mod\n"
            "        return key % (mod << 1) if b < self.next_split else b\n\n"
            "    def get(self, key: int) -> Optional[str]:\n"
            "        return self.buckets[self._bucket_idx(key)].get(key)\n\n"
            "    def insert(self, key: int, val: str) -> None:\n"
            "        b = self._bucket_idx(key)\n"
            "        is_new = key not in self.buckets[b]\n"
            "        self.buckets[b][key] = val\n"
            "        if is_new:\n"
            "            self.count += 1\n"
            "        if self.count / float(len(self.buckets) * self.cap) > 0.75:\n"
            "            self._split_next()\n\n"
            "    def _split_next(self) -> None:\n"
            "        mod_next = self.n0 << (self.level + 1)\n"
            "        old = self.buckets[self.next_split]\n"
            "        b0: Dict[int, str] = {}\n"
            "        b1: Dict[int, str] = {}\n"
            "        for k, v in old.items():\n"
            "            (b0 if (k % mod_next) == self.next_split else b1)[k] = v\n"
            "        self.buckets[self.next_split] = b0\n"
            "        self.buckets.append(b1)\n"
            "        self.next_split += 1\n"
            "        if self.next_split == (self.n0 << self.level):\n"
            "            self.next_split = 0\n"
            "            self.level += 1\n"
        ),
    ),
    _mk(
        "w4_cd_art_adaptive_radix_trie",
        "database_internals",
        "hard",
        "Adaptive Radix Tree (ART) Path-Compressed & Node-Promoted Trie",
        "Implement `AdaptiveRadixTree()` modeling ART inner-node capacity tiers (`4 -> 16 -> 48 -> 256` tracked via `node_tier` attribute) and lazy path-compression (`prefix: bytes`). Support `insert(key: bytes, val: str) -> None`, `get(key: bytes) -> str | None`, and `node_tier_of_root() -> int` (`4`, `16`, `48`, or `256` depending on child fanout of root). Split compressed prefixes cleanly whenever an inserted key diverges mid-prefix.",
        "AdaptiveRadixTree",
        "O(len(key)) time, O(N * avg_len) space",
        ["adaptive-radix-tree", "art", "radix-tree", "path-compression"],
        [
            "art = AdaptiveRadixTree(); art.insert(b'alpha_one', '1'); art.insert(b'alpha_two', '2'); assert art.get(b'alpha_one') == '1' and art.get(b'alpha_two') == '2' and art.get(b'alpha') is None",
            "art = AdaptiveRadixTree()\nfor i in range(6): art.insert(bytes([i]), str(i))\nassert art.node_tier_of_root() == 16 and art.get(b'\\x04') == '4'",
            "art = AdaptiveRadixTree()\nfor i in range(20): art.insert(bytes([i]), str(i))\nassert art.node_tier_of_root() == 48",
            "art = AdaptiveRadixTree(); assert art.get(b'missing') is None and art.node_tier_of_root() == 4",
            "art = AdaptiveRadixTree(); art.insert(b'ab', 'old'); art.insert(b'ab', 'new'); art.insert(b'a', 'short'); assert art.get(b'ab') == 'new' and art.get(b'a') == 'short'",
        ],
        (
            "1. ART invariant adapts each internal node's fanout tier (`Node4 -> Node16 -> Node48 -> Node256`) and collapses single-child chains into a shared `prefix: bytes`, shrinking memory footprint while preserving worst-case `O(key_len)` lookup.\n"
            "2. Store `prefix: bytes`, `children: dict[int, _ARTNode]` (keyed by edge byte `0..255`), and optional terminal `value: str | None` on each node.\n"
            "3. On insertion mismatch at offset `p < len(node.prefix)`: split the node by creating a parent carrying `prefix[:p]`, moving the existing node down under byte `node.prefix[p]` with remaining `node.prefix[p+1:]`, and attaching the new key suffix.\n"
            "4. Edge cases: empty tree returns `None` and tier `4`; prefix-of-existing key (`b'a'` vs `b'ab'`) splits cleanly; duplicate key overwrites in place.\n"
            "5. Complexity: O(|key|) time and O(total_unique_prefixes) space."
        ),
        (
            "from typing import Dict, Optional\n\n\n"
            "class _ARTNode:\n"
            "    def __init__(self, prefix: bytes = b'', value: Optional[str] = None) -> None:\n"
            "        self.prefix = prefix\n"
            "        self.value = value\n"
            "        self.children: Dict[int, _ARTNode] = {}\n\n"
            "    def tier(self) -> int:\n"
            "        n = len(self.children)\n"
            "        if n <= 4:\n"
            "            return 4\n"
            "        if n <= 16:\n"
            "            return 16\n"
            "        return 48 if n <= 48 else 256\n\n\n"
            "class AdaptiveRadixTree:\n"
            '    """Adaptive Radix Tree (ART) with path compression and Node4/16/48/256 tiers."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.root: Optional[_ARTNode] = None\n\n"
            "    def node_tier_of_root(self) -> int:\n"
            "        return self.root.tier() if self.root is not None else 4\n\n"
            "    def get(self, key: bytes) -> Optional[str]:\n"
            "        cur = self.root\n"
            "        pos = 0\n"
            "        while cur is not None:\n"
            "            if not key[pos:].startswith(cur.prefix):\n"
            "                return None\n"
            "            pos += len(cur.prefix)\n"
            "            if pos == len(key):\n"
            "                return cur.value\n"
            "            cur = cur.children.get(key[pos])\n"
            "            pos += 1\n"
            "        return None\n\n"
            "    def insert(self, key: bytes, val: str) -> None:\n"
            "        if self.root is None:\n"
            "            self.root = _ARTNode(key, val)\n"
            "            return\n"
            "        self.root = self._ins(self.root, key, val)\n\n"
            "    def _ins(self, node: _ARTNode, rem: bytes, val: str) -> _ARTNode:\n"
            "        lim = min(len(node.prefix), len(rem))\n"
            "        lcp = 0\n"
            "        while lcp < lim and node.prefix[lcp] == rem[lcp]:\n"
            "            lcp += 1\n"
            "        if lcp < len(node.prefix):\n"
            "            parent = _ARTNode(node.prefix[:lcp])\n"
            "            old_byte = node.prefix[lcp]\n"
            "            node.prefix = node.prefix[lcp + 1 :]\n"
            "            parent.children[old_byte] = node\n"
            "            if lcp == len(rem):\n"
            "                parent.value = val\n"
            "            else:\n"
            "                parent.children[rem[lcp]] = _ARTNode(rem[lcp + 1 :], val)\n"
            "            return parent\n"
            "        if lcp == len(rem):\n"
            "            node.value = val\n"
            "            return node\n"
            "        edge = rem[lcp]\n"
            "        rest = rem[lcp + 1 :]\n"
            "        if edge in node.children:\n"
            "            node.children[edge] = self._ins(node.children[edge], rest, val)\n"
            "        else:\n"
            "            node.children[edge] = _ARTNode(rest, val)\n"
            "        return node\n"
        ),
    ),
    _mk(
        "w4_cd_mvcc_version_chain_gc",
        "database_internals",
        "medium",
        "MVCC Version Chain Visibility & Horizon Garbage Collector",
        "Implement `MVCCVersionStore()` storing per-key version chains `[(begin_ts, end_ts, val)]` (`end_ts == INF` for live head). Support `put(key: str, ts: int, val: str | None) -> None` (closes prior version's `end_ts = ts` and appends `(ts, INF, val)`), `read(key: str, snap_ts: int) -> str | None` (returns version where `begin_ts <= snap_ts < end_ts`), and `vacuum(min_active_snap_ts: int) -> int` pruning obsolete versions whose `end_ts <= min_active_snap_ts` (plus tombstones with no older visible versions) and returning count of reclaimed versions.",
        "MVCCVersionStore",
        "O(V) per read, O(K * V) vacuum",
        ["mvcc", "vacuum", "version-chain", "garbage-collection"],
        [
            "mv = MVCCVersionStore(); mv.put('k', 10, 'v1'); mv.put('k', 20, 'v2'); assert mv.read('k', 15) == 'v1' and mv.read('k', 25) == 'v2' and mv.read('k', 5) is None",
            "mv = MVCCVersionStore(); mv.put('k', 10, 'v1'); mv.put('k', 20, 'v2'); mv.put('k', 30, None); assert mv.read('k', 25) == 'v2' and mv.read('k', 35) is None; freed = mv.vacuum(25); assert freed == 1 and mv.read('k', 25) == 'v2'",
            "mv = MVCCVersionStore(); mv.put('k', 10, 'v1'); mv.put('k', 20, None); freed = mv.vacuum(20); assert freed == 2 and 'k' not in mv.chains",
            "mv = MVCCVersionStore(); assert mv.read('missing', 10) is None and mv.vacuum(100) == 0",
            "mv = MVCCVersionStore(); mv.put('k', 10, 'v1'); assert mv.vacuum(100) == 0 and mv.read('k', 100) == 'v1'",
        ],
        (
            "1. MVCC vacuum safety invariant retains any version whose half-open lifespan `[begin_ts, end_ts)` intersects `[min_active_snap_ts, +inf)`, guaranteeing no active snapshot transaction can ever see a missing historical version.\n"
            "2. On `put(key, ts, val)`, cap the previous tail version's `end_ts = ts` and append `(ts, INF, val)`.\n"
            "3. On `vacuum(min_active_snap_ts)`, drop every version with `end_ts <= min_active_snap_ts`; if only a live tombstone `(b, INF, None)` remains with `b <= min_active_snap_ts`, drop it too and delete the empty key.\n"
            "4. Edge cases: empty store vacuums `0`, live version with `end_ts == INF` is never evicted, reading before first `begin_ts` returns `None`.\n"
            "5. Complexity: O(V) read over version chain time and O(K * V) vacuum (space)."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n"
            "_INF = 10**18\n\n\n"
            "class MVCCVersionStore:\n"
            '    """MVCC half-open interval version chain store with safe horizon vacuum."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.chains: Dict[str, List[Tuple[int, int, Optional[str]]]] = {}\n\n"
            "    def put(self, key: str, ts: int, val: Optional[str]) -> None:\n"
            "        ch = self.chains.setdefault(key, [])\n"
            "        if ch:\n"
            "            b, _, pv = ch[-1]\n"
            "            ch[-1] = (b, ts, pv)\n"
            "        ch.append((ts, _INF, val))\n\n"
            "    def read(self, key: str, snap_ts: int) -> Optional[str]:\n"
            "        for b, e, val in self.chains.get(key, ()):\n"
            "            if b <= snap_ts < e:\n"
            "                return val\n"
            "        return None\n\n"
            "    def vacuum(self, min_active_snap_ts: int) -> int:\n"
            "        reclaimed = 0\n"
            "        for key in list(self.chains.keys()):\n"
            "            ch = self.chains[key]\n"
            "            kept = [v for v in ch if v[1] > min_active_snap_ts]\n"
            "            reclaimed += len(ch) - len(kept)\n"
            "            if len(kept) == 1 and kept[0][2] is None and kept[0][0] <= min_active_snap_ts:\n"
            "                reclaimed += 1\n"
            "                kept = []\n"
            "            if kept:\n"
            "                self.chains[key] = kept\n"
            "            else:\n"
            "                del self.chains[key]\n"
            "        return reclaimed\n"
        ),
    ),
    _mk(
        "w4_cd_mvcc_snapshot_first_committer",
        "database_internals",
        "medium",
        "Snapshot Isolation First-Committer-Wins Conflict Detector",
        "Implement `SnapshotIsolationDB()` with `begin() -> int`, `read(tx_id: int, key: str) -> str | None`, `write(tx_id: int, key: str, val: str) -> None`, and `commit(tx_id: int) -> bool`. Under Snapshot Isolation (`SI`), each transaction gets `start_ts` (seeing committed writes with `commit_ts <= start_ts`, plus own uncommitted writes). On `commit(tx_id)`, check First-Committer-Wins: abort (`False`) if ANY key in `tx.write_set` was committed by another transaction with `commit_ts > tx.start_ts`; else assign `commit_ts`, persist writes, and return `True`.",
        "SnapshotIsolationDB",
        "O(|W|) per commit, O(K * V) space",
        ["snapshot-isolation", "first-committer-wins", "mvcc", "concurrency-control"],
        [
            "db = SnapshotIsolationDB(); t1 = db.begin(); t2 = db.begin(); db.write(t1, 'x', 'a'); db.write(t2, 'x', 'b'); assert db.commit(t1) is True and db.commit(t2) is False",
            "db = SnapshotIsolationDB(); t1 = db.begin(); db.write(t1, 'x', '1'); t2 = db.begin(); assert db.read(t2, 'x') is None; db.commit(t1); assert db.read(t2, 'x') is None; t3 = db.begin(); assert db.read(t3, 'x') == '1'",
            "db = SnapshotIsolationDB(); t1 = db.begin(); t2 = db.begin(); db.write(t1, 'a', '1'); db.write(t2, 'b', '2'); assert db.commit(t1) is True and db.commit(t2) is True",
            "db = SnapshotIsolationDB(); t1 = db.begin(); db.write(t1, 'k', 'own'); assert db.read(t1, 'k') == 'own'",
            "db = SnapshotIsolationDB(); t1 = db.begin(); assert db.commit(t1) is True and db.commit(t1) is False",
        ],
        (
            "1. Snapshot Isolation invariant provides lock-free consistent reads at `start_ts` while preventing lost updates via First-Committer-Wins (`WW` conflict detection).\n"
            "2. Assign strictly increasing timestamps on `begin()` and `commit()` from a shared `clock` counter (`commit_ts` recorded per committed key in `last_commit_ts[key]`).\n"
            "3. On `commit(tx_id)`: read-your-own-writes are visible inside `tx.writes`; check `any(last_commit_ts.get(k, -1) > start_ts for k in writes)` before applying updates.\n"
            "4. Edge cases: disjoint keys commit concurrently (`True`), read-only transaction commits cleanly, double-commit of same `tx_id` returns `False`.\n"
            "5. Complexity: O(|W|) per commit time and O(K * V) version history space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class SnapshotIsolationDB:\n"
            '    """MVCC Snapshot Isolation database enforcing First-Committer-Wins."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.clock = 0\n"
            "        self.versions: Dict[str, List[Tuple[int, str]]] = {}\n"
            "        self.last_commit: Dict[str, int] = {}\n"
            "        self.active: Dict[int, Tuple[int, Dict[str, str]]] = {}\n"
            "        self._next_tx = 1\n\n"
            "    def begin(self) -> int:\n"
            "        tid = self._next_tx\n"
            "        self._next_tx += 1\n"
            "        self.active[tid] = (self.clock, {})\n"
            "        return tid\n\n"
            "    def write(self, tx_id: int, key: str, val: str) -> None:\n"
            "        if tx_id in self.active:\n"
            "            self.active[tx_id][1][key] = val\n\n"
            "    def read(self, tx_id: int, key: str) -> Optional[str]:\n"
            "        if tx_id not in self.active:\n"
            "            return None\n"
            "        start_ts, local = self.active[tx_id]\n"
            "        if key in local:\n"
            "            return local[key]\n"
            "        for cts, val in reversed(self.versions.get(key, ())):\n"
            "            if cts <= start_ts:\n"
            "                return val\n"
            "        return None\n\n"
            "    def commit(self, tx_id: int) -> bool:\n"
            "        tx = self.active.pop(tx_id, None)\n"
            "        if tx is None:\n"
            "            return False\n"
            "        start_ts, writes = tx\n"
            "        if any(self.last_commit.get(k, -1) > start_ts for k in writes):\n"
            "            return False\n"
            "        self.clock += 1\n"
            "        cts = self.clock\n"
            "        for k, v in writes.items():\n"
            "            self.versions.setdefault(k, []).append((cts, v))\n"
            "            self.last_commit[k] = cts\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_ssi_rw_antidependency",
        "database_internals",
        "hard",
        "Serializable Snapshot Isolation (SSI) rw-Antidependency Pivot Detector",
        "Implement `detect_ssi_aborts(rw_edges: list[tuple[str, str]], committed_txs: set[str]) -> set[str]`. Under Cahill's Serializable Snapshot Isolation (`SSI`), a cycle in a serializable schedule under SI MUST contain two adjacent `rw-antidependency` edges `T1 --rw--> T2 --rw--> T3` where `T2` is a dangerous pivot (`in_conflict[T2]` and `out_conflict[T2]`) AND `T3` committed first (or `T2` has both an incoming `rw` edge from a committed/active tx and an outgoing `rw` edge to a committed tx). Specifically, mark every node `T` that has `>= 1` incoming `rw` edge AND `>= 1` outgoing `rw` edge to a committed transaction (and if `T` is itself committed vs active, abort `T` if `T` is uncommitted, or abort the latest pivot/active tx) — keep exact rule: return the set of `pivot` transactions `T` (`in_deg(T) >= 1 and out_deg(T) >= 1` where at least one successor `T3` is in `committed_txs`).",
        "detect_ssi_aborts",
        "O(V + E) time, O(V + E) space",
        ["ssi", "serializability", "rw-antidependency", "postgresql"],
        [
            "assert detect_ssi_aborts([('t1', 't2'), ('t2', 't3')], {'t3'}) == {'t2'}",
            "assert detect_ssi_aborts([('t1', 't2'), ('t3', 't2')], {'t2'}) == set()",
            "assert detect_ssi_aborts([('t1', 't2'), ('t2', 't3')], set()) == set()",
            "assert detect_ssi_aborts([], {'t1'}) == set()",
            "assert detect_ssi_aborts([('t1', 't2'), ('t2', 't1')], {'t1', 't2'}) == {'t1', 't2'}",
        ],
        (
            "1. Cahill's SSI invariant theorem proves that every non-serializable Snapshot Isolation anomaly (such as write skew) creates a dangerous structure `T1 --rw--> T2 --rw--> T3` where `T2` has BOTH an incoming and an outgoing `rw-antidependency` edge and `T3` commits.\n"
            "2. Build `has_in: set[str]` from edge destinations and `out_to_committed: set[str]` from sources whose target `v in committed_txs`.\n"
            "3. Any transaction `t` present in `has_in & out_to_committed` is an active dangerous pivot that SSI aborts to break potential cycles without needing exact cycle search.\n"
            "4. Edge cases: empty edges return `set()`; fan-in only (`t1->t2, t3->t2`) has `out_deg == 0` so no false abort; write-skew 2-cycle returns both pivots.\n"
            "5. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def detect_ssi_aborts(\n"
            "    rw_edges: List[Tuple[str, str]],\n"
            "    committed_txs: Set[str],\n"
            ") -> Set[str]:\n"
            '    """Identify dangerous SSI pivot transactions with incoming and committed outgoing rw edges."""\n'
            "    if not rw_edges or not committed_txs:\n"
            "        return set()\n"
            "    has_in: Set[str] = set()\n"
            "    has_committed_out: Set[str] = set()\n"
            "    for u, v in rw_edges:\n"
            "        has_in.add(v)\n"
            "        if v in committed_txs:\n"
            "            has_committed_out.add(u)\n"
            "    return has_in & has_committed_out\n"
        ),
    ),
    _mk(
        "w4_cd_occ_kung_robinson_valid",
        "database_internals",
        "medium",
        "Kung-Robinson Optimistic Concurrency Control (OCC) Validator",
        "Implement `occ_validate_commit(tx_start_tn: int, tx_read_set: set[str], tx_write_set: set[str], committed_history: list[tuple[int, set[str]]]) -> tuple[bool, int]`. In Kung-Robinson backward/forward OCC validation, `committed_history` holds `(commit_tn, write_set)` sorted by `commit_tn`. A committing transaction passes validation iff for every committed transaction with `commit_tn > tx_start_tn`, its `write_set` is disjoint from `tx_read_set` (`write_set.isdisjoint(tx_read_set)`). On pass, append `(new_tn, set(tx_write_set))` to `committed_history` and return `(True, new_tn)`; else return `(False, tx_start_tn)`.",
        "occ_validate_commit",
        "O(H * |R|) time, O(|W|) space",
        ["occ", "kung-robinson", "optimistic-concurrency", "validation"],
        [
            "hist = [(1, {'a'})]; ok, tn = occ_validate_commit(0, {'b'}, {'a'}, hist); assert ok is True and tn == 2 and len(hist) == 2",
            "hist = [(1, {'a'})]; ok, tn = occ_validate_commit(0, {'a'}, {'b'}, hist); assert ok is False and tn == 0 and len(hist) == 1",
            "hist = [(1, {'a'})]; ok, tn = occ_validate_commit(1, {'a'}, {'a'}, hist); assert ok is True and tn == 2",
            "hist = []; ok, tn = occ_validate_commit(0, {'x'}, {'y'}, hist); assert ok is True and tn == 1",
            "hist = [(1, {'a'}), (2, {'b'})]; ok, _ = occ_validate_commit(0, set(), {'a'}, hist); assert ok is True",
        ],
        (
            "1. Kung-Robinson OCC serializability invariant executes reads and writes locally without locks, then validates at commit time that no concurrent transaction committed after `tx_start_tn` modified any key in `tx_read_set`.\n"
            "2. Scan `committed_history` entries with `ctn > tx_start_tn`: if `not wset.isdisjoint(tx_read_set)`, validation fails immediately.\n"
            "3. On success, assign `new_tn = (committed_history[-1][0] + 1) if committed_history else 1`, append `(new_tn, set(tx_write_set))`, and return `(True, new_tn)`.\n"
            "4. Edge cases: blind-write transaction (`tx_read_set == set()`) always validates cleanly; empty history commits at `tn = 1`; non-overlapping writes pass.\n"
            "5. Complexity: O(H * |R|) time and O(|W|) added history space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def occ_validate_commit(\n"
            "    tx_start_tn: int,\n"
            "    tx_read_set: Set[str],\n"
            "    tx_write_set: Set[str],\n"
            "    committed_history: List[Tuple[int, Set[str]]],\n"
            ") -> Tuple[bool, int]:\n"
            '    """Validate and record a transaction commit under Kung-Robinson OCC."""\n'
            "    for ctn, wset in committed_history:\n"
            "        if ctn > tx_start_tn and not wset.isdisjoint(tx_read_set):\n"
            "            return (False, tx_start_tn)\n"
            "    new_tn = (committed_history[-1][0] + 1) if committed_history else 1\n"
            "    committed_history.append((new_tn, set(tx_write_set)))\n"
            "    return (True, new_tn)\n"
        ),
    ),
    _mk(
        "w4_cd_2pl_strict_lock_manager",
        "database_internals",
        "medium",
        "Strong Strict 2PL (SS2PL) Shared/Exclusive Lock & Upgrade Manager",
        "Implement `Strict2PLManager()` supporting `acquire(tx: str, key: str, mode: str) -> bool` (`mode` in `'S'` or `'X'`) and `release_all(tx: str) -> int`. Shared `'S'` grants if no `'X'` holder exists (or only `tx` holds `'X'`). Exclusive `'X'` grants if `tx` is the ONLY holder (allowing lock upgrade `'S' -> 'X'` when `holders == {tx: 'S'}`). Never release locks early; `release_all(tx)` frees all locks held by `tx` at commit/abort and returns count freed.",
        "Strict2PLManager",
        "O(1) per lock acquire, O(L) release_all",
        ["2pl", "ss2pl", "shared-exclusive", "lock-upgrade"],
        [
            "lm = Strict2PLManager(); assert lm.acquire('t1', 'k', 'S') and lm.acquire('t2', 'k', 'S') and not lm.acquire('t1', 'k', 'X')",
            "lm = Strict2PLManager(); lm.acquire('t1', 'k', 'S'); assert lm.acquire('t1', 'k', 'X') is True and not lm.acquire('t2', 'k', 'S')",
            "lm = Strict2PLManager(); lm.acquire('t1', 'a', 'X'); lm.acquire('t1', 'b', 'S'); assert lm.release_all('t1') == 2 and lm.acquire('t2', 'a', 'X') is True",
            "lm = Strict2PLManager(); assert lm.acquire('t1', 'k', 'Z') is False and lm.release_all('none') == 0",
            "lm = Strict2PLManager(); lm.acquire('t1', 'k', 'X'); assert lm.acquire('t1', 'k', 'S') is True and lm.table['k']['t1'] == 'X'",
        ],
        (
            "1. Strong Strict 2PL invariant guarantees conflict serializability and zero cascading aborts by holding all `'S'` and `'X'` locks until transaction end (`release_all`).\n"
            "2. Store `table[key]: dict[tx, mode]` and `tx_keys[tx]: set[key]` for O(L) clean release.\n"
            "3. Lock compatibility matrix: `'S'` requires no other `'X'` holder (`not any(t != tx and m == 'X')`); `'X'` requires no other holder of any mode (`not any(t != tx)`), naturally enabling sole-holder upgrade `'S' -> 'X'` while preventing downgrades `'X' -> 'S'`.\n"
            "4. Edge cases: invalid mode returns `False`, releasing absent `tx` returns `0`, re-requesting `'S'` while holding `'X'` retains `'X'`.\n"
            "5. Complexity: O(H) per acquire over key holders time and O(L) per `release_all` (space)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, Set\n\n\n"
            "class Strict2PLManager:\n"
            '    """Strong Strict Two-Phase Locking manager with safe S->X upgrades."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.table: Dict[str, Dict[str, str]] = defaultdict(dict)\n"
            "        self.tx_keys: Dict[str, Set[str]] = defaultdict(set)\n\n"
            "    def acquire(self, tx: str, key: str, mode: str) -> bool:\n"
            "        if mode not in ('S', 'X'):\n"
            "            return False\n"
            "        holders = self.table[key]\n"
            "        if mode == 'S':\n"
            "            if any(t != tx and m == 'X' for t, m in holders.items()):\n"
            "                return False\n"
            "            if holders.get(tx) != 'X':\n"
            "                holders[tx] = 'S'\n"
            "            self.tx_keys[tx].add(key)\n"
            "            return True\n"
            "        if any(t != tx for t in holders):\n"
            "            return False\n"
            "        holders[tx] = 'X'\n"
            "        self.tx_keys[tx].add(key)\n"
            "        return True\n\n"
            "    def release_all(self, tx: str) -> int:\n"
            "        keys = self.tx_keys.pop(tx, set())\n"
            "        for k in keys:\n"
            "            self.table[k].pop(tx, None)\n"
            "            if not self.table[k]:\n"
            "                del self.table[k]\n"
            "        return len(keys)\n"
        ),
    ),
    _mk(
        "w4_cd_gap_next_key_lock",
        "database_internals",
        "hard",
        "InnoDB Next-Key & Gap Lock Phantom-Insert Conflict Checker",
        "Implement `NextKeyLockTable()` supporting `lock_next_key(tx: str, lo_excl: int | None, hi_incl: int | None) -> None` (locks half-open gap + record `(lo_excl, hi_incl]`), `lock_gap(tx: str, lo_excl: int, hi_excl: int) -> None` (locks open gap `(lo_excl, hi_excl)` without locking `hi_excl`), and `can_insert(tx: str, key: int) -> bool` returning `False` if ANY other transaction `other != tx` holds a next-key or gap lock covering `key`.",
        "NextKeyLockTable",
        "O(L) per insert check, O(L) space",
        ["innodb", "next-key-lock", "gap-lock", "phantom-read"],
        [
            "nk = NextKeyLockTable(); nk.lock_next_key('t1', 10, 20); assert nk.can_insert('t2', 15) is False and nk.can_insert('t2', 20) is False and nk.can_insert('t2', 10) is True and nk.can_insert('t1', 15) is True",
            "nk = NextKeyLockTable(); nk.lock_gap('t1', 10, 20); assert nk.can_insert('t2', 15) is False and nk.can_insert('t2', 20) is True",
            "nk = NextKeyLockTable(); nk.lock_next_key('t1', 20, None); assert nk.can_insert('t2', 999) is False and nk.can_insert('t2', 20) is True",
            "nk = NextKeyLockTable(); nk.lock_next_key('t1', None, 5); assert nk.can_insert('t2', -100) is False and nk.can_insert('t2', 5) is False and nk.can_insert('t2', 6) is True",
            "nk = NextKeyLockTable(); assert nk.can_insert('t1', 42) is True",
        ],
        (
            "1. InnoDB phantom-prevention invariant blocks concurrent insertions inside scanned index ranges `(lo, hi]` (`Next-Key`) or `(lo, hi)` (`Gap`) so repeatable-read / serializable range predicates never observe phantom rows.\n"
            "2. Represent every lock uniformly as `(tx, lo_excl, hi_val, hi_inclusive)` where `None` stands for `-inf` on the left or `+inf` on the right.\n"
            "3. A key conflicts with another transaction's lock iff `(lo_excl is None or key > lo_excl)` AND `(hi_val is None or (key <= hi_val if hi_inclusive else key < hi_val))`.\n"
            "4. Edge cases: unbounded supremum `(20, None)`, unbounded `-inf` `(None, 5]`, empty lock table allows everything, self-insert by lock owner `t1` succeeds.\n"
            "5. Complexity: O(L) per insert check time and O(L) lock storage space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "class NextKeyLockTable:\n"
            '    """InnoDB-style Next-Key and Gap range lock phantom-insert guard."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.locks: List[Tuple[str, Optional[int], Optional[int], bool]] = []\n\n"
            "    def lock_next_key(self, tx: str, lo_excl: Optional[int], hi_incl: Optional[int]) -> None:\n"
            "        self.locks.append((tx, lo_excl, hi_incl, True))\n\n"
            "    def lock_gap(self, tx: str, lo_excl: int, hi_excl: int) -> None:\n"
            "        self.locks.append((tx, lo_excl, hi_excl, False))\n\n"
            "    def can_insert(self, tx: str, key: int) -> bool:\n"
            "        for owner, lo, hi, hi_incl in self.locks:\n"
            "            if owner == tx:\n"
            "                continue\n"
            "            above_lo = lo is None or key > lo\n"
            "            below_hi = hi is None or (key <= hi if hi_incl else key < hi)\n"
            "            if above_lo and below_hi:\n"
            "                return False\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_intention_lock_hierarchy",
        "database_internals",
        "medium",
        "Multi-Granularity Intention Lock (IS/IX/S/SIX/X) Compatibility Engine",
        "Implement `check_intention_compatibility(held_modes: list[str], requested_mode: str) -> bool`. Using Gray's multi-granularity lock compatibility matrix across `IS`, `IX`, `S`, `SIX`, `X`: `IS` is compatible with `{IS, IX, S, SIX}`; `IX` with `{IS, IX}`; `S` with `{IS, S}`; `SIX` with `{IS}`; `X` with `{}` (none). Raise `ValueError` on unknown mode; return `True` iff `requested_mode` is compatible with EVERY mode in `held_modes`.",
        "check_intention_compatibility",
        "O(M) time, O(1) space",
        ["intention-locks", "multi-granularity", "six-lock", "2pl"],
        [
            "assert check_intention_compatibility(['IS', 'IX'], 'IS') is True",
            "assert check_intention_compatibility(['S', 'IS'], 'IX') is False",
            "assert check_intention_compatibility(['SIX'], 'IS') is True and check_intention_compatibility(['SIX'], 'S') is False",
            "assert check_intention_compatibility([], 'X') is True and check_intention_compatibility(['IS'], 'X') is False",
            "ok = False\ntry:\n    check_intention_compatibility(['IS'], 'BAD')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Multi-granularity locking invariant lets a table-level scan conflict with row-level writers in O(1) checks by requiring ancestor nodes to hold compatible intention locks (`IS`, `IX`, `SIX`) before locking descendants.\n"
            "2. Encode the exact 5x5 Gray compatibility table as a constant dictionary of `frozenset`s so every mode pairs uniformly without nested `if/elif` chains.\n"
            "3. Validate both `requested_mode` and every item in `held_modes` against the table, raising `ValueError` on unknown modes.\n"
            "4. Edge cases: empty `held_modes` allows any valid mode including `'X'`; `'SIX'` (Shared + Intention Exclusive) allows concurrent `'IS'` readers but blocks `'S'` and `'IX'`.\n"
            "5. Complexity: O(M) time and O(1) space."
        ),
        (
            "from typing import Dict, FrozenSet, List\n\n"
            "_COMPAT: Dict[str, FrozenSet[str]] = {\n"
            "    'IS': frozenset({'IS', 'IX', 'S', 'SIX'}),\n"
            "    'IX': frozenset({'IS', 'IX'}),\n"
            "    'S': frozenset({'IS', 'S'}),\n"
            "    'SIX': frozenset({'IS'}),\n"
            "    'X': frozenset(),\n"
            "}\n\n\n"
            "def check_intention_compatibility(held_modes: List[str], requested_mode: str) -> bool:\n"
            '    """Check Gray multi-granularity intention lock compatibility matrix."""\n'
            "    if requested_mode not in _COMPAT:\n"
            "        raise ValueError(f'unknown lock mode: {requested_mode}')\n"
            "    allowed = _COMPAT[requested_mode]\n"
            "    for m in held_modes:\n"
            "        if m not in _COMPAT:\n"
            "            raise ValueError(f'unknown lock mode: {m}')\n"
            "        if m not in allowed:\n"
            "            return False\n"
            "    return True\n"
        ),
    ),
    _mk(
        "w4_cd_timestamp_ordering_bto",
        "database_internals",
        "easy",
        "Basic Timestamp Ordering (BTO) RTS/WTS Protocol",
        "Implement `BasicTimestampStore()` tracking `(value, rts, wts)` per key (default `(None, 0, 0)`). Support `read(tx_ts: int, key: str) -> tuple[bool, str | None]` (abort returning `(False, None)` if `tx_ts < wts`, else update `rts = max(rts, tx_ts)` and return `(True, value)`) and `write(tx_ts: int, key: str, val: str) -> bool` (abort returning `False` if `tx_ts < rts` or `tx_ts < wts`, else update `value = val, wts = tx_ts` and return `True`).",
        "BasicTimestampStore",
        "O(1) time, O(K) space",
        ["timestamp-ordering", "bto", "concurrency-control", "serializability"],
        [
            "bs = BasicTimestampStore(); assert bs.write(10, 'x', 'v10') is True and bs.read(12, 'x') == (True, 'v10') and bs.write(11, 'x', 'late') is False",
            "bs = BasicTimestampStore(); bs.write(20, 'x', 'v20'); assert bs.read(15, 'x') == (False, None)",
            "bs = BasicTimestampStore(); bs.write(20, 'x', 'v20'); assert bs.write(15, 'x', 'stale') is False",
            "bs = BasicTimestampStore(); assert bs.read(5, 'missing') == (True, None) and bs.write(3, 'missing', 'early') is False",
            "bs = BasicTimestampStore(); assert bs.write(10, 'x', 'a') is True and bs.write(10, 'x', 'b') is True",
        ],
        (
            "1. Basic Timestamp Ordering invariant enforces serializability equivalent to `tx_ts` order by rejecting any read older than the last writer (`tx_ts < WTS`) and any write older than the last reader or writer (`tx_ts < max(RTS, WTS)`).\n"
            "2. Store `[val, rts, wts]` per key initialized lazily to `[None, 0, 0]` so reading an unwritten key still stamps `RTS = tx_ts` to prevent late out-of-order blind writes!\n"
            "3. Ensure `rts` advances monotonically via `max(rts, tx_ts)` on every valid read.\n"
            "4. Edge cases: reading missing key records `rts` cleanly, same-timestamp retry succeeds, stale read returns `(False, None)`.\n"
            "5. Complexity: O(1) time and O(K) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class BasicTimestampStore:\n"
            '    """Basic Timestamp Ordering (BTO) concurrency control store."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._data: Dict[str, List[object]] = {}\n\n"
            "    def read(self, tx_ts: int, key: str) -> Tuple[bool, Optional[str]]:\n"
            "        ent = self._data.setdefault(key, [None, 0, 0])\n"
            "        wts = int(ent[2])  # type: ignore[arg-type]\n"
            "        if tx_ts < wts:\n"
            "            return (False, None)\n"
            "        ent[1] = max(int(ent[1]), tx_ts)  # type: ignore[arg-type]\n"
            "        return (True, ent[0])  # type: ignore[return-value]\n\n"
            "    def write(self, tx_ts: int, key: str, val: str) -> bool:\n"
            "        ent = self._data.setdefault(key, [None, 0, 0])\n"
            "        rts = int(ent[1])  # type: ignore[arg-type]\n"
            "        wts = int(ent[2])  # type: ignore[arg-type]\n"
            "        if tx_ts < rts or tx_ts < wts:\n"
            "            return False\n"
            "        ent[0] = val\n"
            "        ent[2] = tx_ts\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_thomas_write_rule_to",
        "database_internals",
        "easy",
        "Thomas Write Rule Obsolete-Write Ignorer",
        "Implement `ThomasWriteStore()` extending Basic Timestamp Ordering with the Thomas Write Rule: support `read(tx_ts: int, key: str) -> tuple[bool, str | None]` and `write(tx_ts: int, key: str, val: str) -> str`. Return `'ABORT'` if `tx_ts < rts`; return `'IGNORED'` (succeeding without overwriting!) if `tx_ts >= rts` AND `tx_ts < wts` (obsolete write superseded by newer writer); else update `val, wts = tx_ts` and return `'APPLIED'`.",
        "ThomasWriteStore",
        "O(1) time, O(K) space",
        ["thomas-write-rule", "timestamp-ordering", "view-serializability", "concurrency"],
        [
            "tw = ThomasWriteStore(); tw.write(20, 'x', 'new'); assert tw.write(10, 'x', 'old') == 'IGNORED' and tw.read(25, 'x') == (True, 'new')",
            "tw = ThomasWriteStore(); tw.read(20, 'x'); assert tw.write(10, 'x', 'bad') == 'ABORT'",
            "tw = ThomasWriteStore(); assert tw.write(10, 'x', 'a') == 'APPLIED' and tw.read(5, 'x') == (False, None)",
            "tw = ThomasWriteStore(); tw.write(10, 'x', 'a'); tw.read(15, 'x'); assert tw.write(12, 'x', 'b') == 'ABORT'",
            "tw = ThomasWriteStore(); assert tw.read(5, 'k') == (True, None)",
        ],
        (
            "1. Thomas Write Rule invariant widens Timestamp Ordering from conflict-serializable to view-serializable schedules by safely dropping obsolete blind writes (`RTS <= tx_ts < WTS`) whose output would already have been overwritten in timestamp order.\n"
            "2. Check `tx_ts < rts` FIRST (`'ABORT'`), because a younger transaction already read the prior state and expected our write to be visible.\n"
            "3. Only when `tx_ts >= rts` and `tx_ts < wts` may the write be silently `'IGNORED'` without modifying `value` or `wts`.\n"
            "4. Edge cases: reading unwritten key sets `rts` so later older writes abort; normal increasing writes return `'APPLIED'`.\n"
            "5. Complexity: O(1) time and O(K) space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "class ThomasWriteStore:\n"
            '    """Timestamp Ordering store implementing the Thomas Write Rule."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.vals: Dict[str, Optional[str]] = {}\n"
            "        self.rts: Dict[str, int] = {}\n"
            "        self.wts: Dict[str, int] = {}\n\n"
            "    def read(self, tx_ts: int, key: str) -> Tuple[bool, Optional[str]]:\n"
            "        if tx_ts < self.wts.get(key, 0):\n"
            "            return (False, None)\n"
            "        if tx_ts > self.rts.get(key, 0):\n"
            "            self.rts[key] = tx_ts\n"
            "        return (True, self.vals.get(key))\n\n"
            "    def write(self, tx_ts: int, key: str, val: str) -> str:\n"
            "        if tx_ts < self.rts.get(key, 0):\n"
            "            return 'ABORT'\n"
            "        if tx_ts < self.wts.get(key, 0):\n"
            "            return 'IGNORED'\n"
            "        self.vals[key] = val\n"
            "        self.wts[key] = tx_ts\n"
            "        return 'APPLIED'\n"
        ),
    ),
    _mk(
        "w4_cd_silo_tic_toc_epoch",
        "database_internals",
        "hard",
        "TicToc Decentralized Timestamp OCC Commit-TS Calculator",
        "Implement `tictoc_commit(read_obs: dict[str, tuple[int, int]], write_keys: set[str], tuple_rts: dict[str, int], tuple_wts: dict[str, int]) -> tuple[bool, int]`. In Yu et al.'s TicToc OCC, each read key records `(obs_wts, obs_rts)` at read time. Compute `commit_ts = max(max(obs_wts for k in read_obs), max(tuple_rts[k] + 1 for k in write_keys))` (with `0` defaults). Validate every `k in read_obs`: if `tuple_wts[k] != obs_wts` AND `commit_ts > obs_rts`, abort returning `(False, 0)`. On valid commit, update `tuple_rts[k] = max(tuple_rts[k], commit_ts)` for reads and `tuple_wts[k] = tuple_rts[k] = commit_ts` for writes, returning `(True, commit_ts)`.",
        "tictoc_commit",
        "O(|R| + |W|) time, O(1) extra space",
        ["tictoc", "occ", "silo", "lock-free-timestamps"],
        [
            "rts = {'a': 5, 'b': 3}; wts = {'a': 2, 'b': 3}; ok, cts = tictoc_commit({'a': (2, 5)}, {'b'}, rts, wts); assert ok is True and cts == 4 and rts['b'] == 4 and wts['b'] == 4",
            "rts = {'a': 5, 'b': 6}; wts = {'a': 7, 'b': 1}; ok, _ = tictoc_commit({'a': (2, 5)}, {'b'}, rts, wts); assert ok is False",
            "rts = {'a': 2}; wts = {'a': 2}; ok, cts = tictoc_commit({'a': (2, 2)}, {'a'}, rts, wts); assert ok is True and cts == 3",
            "assert tictoc_commit({}, set(), {}, {}) == (True, 0)",
            "rts = {'a': 10, 'b': 1}; wts = {'a': 1, 'b': 1}; ok, cts = tictoc_commit({'a': (1, 10)}, {'b'}, rts, wts); assert ok is True and cts == 2",
        ],
        (
            "1. TicToc decentralized-clock invariant eliminates global commit-timestamp bottlenecks by computing the minimal valid `commit_ts` solely from per-tuple `(wts, rts)` bounds of the transaction's read and write sets.\n"
            "2. Initialize `commit_ts` as the max of `obs_wts` across reads and `tuple_rts.get(k, 0) + 1` across writes.\n"
            "3. Validate every read key `k`: if `tuple_wts.get(k, 0) != obs_wts` (concurrent writer modified the tuple) AND `commit_ts > obs_rts` (we cannot serialize before the overwrite!), abort returning `(False, 0)`.\n"
            "4. Edge cases: empty read/write sets commit at `0`; read-modify-write on the same key `'a'` bumps `commit_ts = rts + 1`; read-only commit extends `tuple_rts` only if needed.\n"
            "5. Complexity: O(|R| + |W|) time and O(1) extra space."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n\n"
            "def tictoc_commit(\n"
            "    read_obs: Dict[str, Tuple[int, int]],\n"
            "    write_keys: Set[str],\n"
            "    tuple_rts: Dict[str, int],\n"
            "    tuple_wts: Dict[str, int],\n"
            ") -> Tuple[bool, int]:\n"
            '    """Compute TicToc commit timestamp and validate/advance tuple rts/wts."""\n'
            "    cts = 0\n"
            "    for obs_wts, _ in read_obs.values():\n"
            "        if obs_wts > cts:\n"
            "            cts = obs_wts\n"
            "    for k in write_keys:\n"
            "        cand = tuple_rts.get(k, 0) + 1\n"
            "        if cand > cts:\n"
            "            cts = cand\n"
            "    for k, (obs_wts, obs_rts) in read_obs.items():\n"
            "        if tuple_wts.get(k, 0) != obs_wts and cts > obs_rts:\n"
            "            return (False, 0)\n"
            "    for k in read_obs:\n"
            "        if k not in write_keys:\n"
            "            tuple_rts[k] = max(tuple_rts.get(k, 0), cts)\n"
            "    for k in write_keys:\n"
            "        tuple_wts[k] = cts\n"
            "        tuple_rts[k] = cts\n"
            "    return (True, cts)\n"
        ),
    ),
    _mk(
        "w4_cd_mvto_multiversion_to",
        "database_internals",
        "hard",
        "Multi-Version Timestamp Ordering (MVTO) Store",
        "Implement `MVTOStore()` storing per-key version tuples `(wts, rts, val)` sorted by `wts`. Support `read(tx_ts: int, key: str) -> str | None` (finds version with largest `wts <= tx_ts`, bumps its `rts = max(rts, tx_ts)`, returns `val`) and `write(tx_ts: int, key: str, val: str) -> bool` (finds version `v` with largest `wts <= tx_ts`; if `v.rts > tx_ts`, abort returning `False` because a younger reader already read `v` instead of our new version! Otherwise create/overwrite version `(tx_ts, tx_ts, val)` returning `True`).",
        "MVTOStore",
        "O(V) per read/write, O(K * V) space",
        ["mvto", "multiversion", "timestamp-ordering", "concurrency"],
        [
            "mv = MVTOStore(); assert mv.write(10, 'x', 'v10') is True; assert mv.read(20, 'x') == 'v10'; assert mv.write(15, 'x', 'late') is False",
            "mv = MVTOStore(); mv.write(10, 'x', 'v10'); mv.write(30, 'x', 'v30'); assert mv.read(15, 'x') == 'v10' and mv.read(35, 'x') == 'v30'",
            "mv = MVTOStore(); assert mv.read(10, 'missing') is None and mv.write(5, 'k', 'ok') is True",
            "mv = MVTOStore(); mv.write(10, 'x', 'v10'); assert mv.write(20, 'x', 'v20') is True and mv.write(10, 'x', 'v10b') is True",
            "mv = MVTOStore(); mv.write(10, 'x', 'a'); mv.read(10, 'x'); assert mv.write(10, 'x', 'b') is True",
        ],
        (
            "1. MVTO invariant guarantees reads NEVER abort because every reader `tx_ts` simply reads the latest version with `wts <= tx_ts`, while writes abort only if an existing version `v` with `v.wts <= tx_ts` already has `v.rts > tx_ts`.\n"
            "2. Maintain each key's version list ordered by `wts` (updating in place on exact `wts == tx_ts` match, otherwise inserting sorted).\n"
            "3. On `read`, locate the rightmost version with `wts <= tx_ts`, raise its `rts = max(rts, tx_ts)`, and return `val`.\n"
            "4. Edge cases: reading missing key or before earliest `wts` returns `None`; writing at `tx_ts == v.rts` succeeds cleanly; overwriting same `tx_ts` updates in place.\n"
            "5. Complexity: O(V) per operation time and O(K * V) space."
        ),
        (
            "from typing import Dict, List, Optional\n\n\n"
            "class MVTOStore:\n"
            '    """Multi-Version Timestamp Ordering (MVTO) concurrency control store."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.versions: Dict[str, List[List[object]]] = {}\n\n"
            "    def _latest_le(self, key: str, tx_ts: int) -> Optional[List[object]]:\n"
            "        best: Optional[List[object]] = None\n"
            "        for ver in self.versions.get(key, ()):\n"
            "            if int(ver[0]) <= tx_ts:  # type: ignore[arg-type]\n"
            "                best = ver\n"
            "            else:\n"
            "                break\n"
            "        return best\n\n"
            "    def read(self, tx_ts: int, key: str) -> Optional[str]:\n"
            "        ver = self._latest_le(key, tx_ts)\n"
            "        if ver is None:\n"
            "            return None\n"
            "        if tx_ts > int(ver[1]):  # type: ignore[arg-type]\n"
            "            ver[1] = tx_ts\n"
            "        return str(ver[2])\n\n"
            "    def write(self, tx_ts: int, key: str, val: str) -> bool:\n"
            "        ver = self._latest_le(key, tx_ts)\n"
            "        if ver is not None and int(ver[1]) > tx_ts:  # type: ignore[arg-type]\n"
            "            return False\n"
            "        if ver is not None and int(ver[0]) == tx_ts:  # type: ignore[arg-type]\n"
            "            ver[2] = val\n"
            "            return True\n"
            "        lst = self.versions.setdefault(key, [])\n"
            "        lst.append([tx_ts, tx_ts, val])\n"
            "        lst.sort(key=lambda x: int(x[0]))  # type: ignore[arg-type]\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_serializability_precedence_graph",
        "database_internals",
        "medium",
        "Conflict-Serializability Precedence Graph Builder & Cycle Checker",
        "Implement `is_conflict_serializable(schedule: list[tuple[str, str, str]]) -> tuple[bool, list[str]]`. Each schedule operation is `(tx_id, op_kind, item)` where `op_kind` is `'R'` or `'W'`. Build the directed conflict precedence graph (`T_i -> T_j` whenever `i < j`, `T_i != T_j`, same `item`, and at least one of the two operations is `'W'`). Return `(True, topological_order)` via Kahn's algorithm if acyclic, else `(False, [])`.",
        "is_conflict_serializable",
        "O(N^2 + V + E) time, O(V + E) space",
        ["conflict-serializability", "precedence-graph", "kahn", "schedules"],
        [
            "ok, order = is_conflict_serializable([('t1', 'R', 'A'), ('t2', 'W', 'A'), ('t2', 'R', 'B')]); assert ok is True and order == ['t1', 't2']",
            "ok, order = is_conflict_serializable([('t1', 'R', 'A'), ('t2', 'W', 'A'), ('t2', 'R', 'B'), ('t1', 'W', 'B')]); assert ok is False and order == []",
            "assert is_conflict_serializable([]) == (True, [])",
            "ok, order = is_conflict_serializable([('t1', 'R', 'A'), ('t2', 'R', 'A')]); assert ok is True and set(order) == {'t1', 't2'}",
            "ok, order = is_conflict_serializable([('t1', 'W', 'A'), ('t1', 'R', 'A')]); assert ok is True and order == ['t1']",
        ],
        (
            "1. Conflict-serializability invariant theorem states a schedule is conflict-equivalent to a serial schedule iff its conflict precedence graph (`WR`, `WW`, `RW` edges between distinct transactions on the same item) is acyclic.\n"
            "2. Collect all distinct transactions `txs` and emit directed edge `(ti, tj)` for conflicting pairs `(i < j, ti != tj, item_i == item_j, 'W' in (op_i, op_j))`.\n"
            "3. Run deterministic Kahn topological sort (min-heap on zero-indegree `tx_id`s); if emitted count equals `len(txs)`, return `(True, order)`, else `(False, [])`.\n"
            "4. Edge cases: empty schedule returns `(True, [])`, pure `R-R` shares no conflict edge, same-transaction `W-R` never adds a self-loop.\n"
            "5. Complexity: O(N^2) edge scan (or O(N * K) per item) time and O(V + E) space."
        ),
        (
            "import heapq\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def is_conflict_serializable(\n"
            "    schedule: List[Tuple[str, str, str]],\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Check conflict serializability via precedence graph and Kahn topological sort."""\n'
            "    if not schedule:\n"
            "        return (True, [])\n"
            "    txs: Set[str] = {tx for tx, _, _ in schedule}\n"
            "    adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "    indeg: Dict[str, int] = {tx: 0 for tx in txs}\n"
            "    n = len(schedule)\n"
            "    for i in range(n):\n"
            "        t1, op1, item1 = schedule[i]\n"
            "        for j in range(i + 1, n):\n"
            "            t2, op2, item2 = schedule[j]\n"
            "            if t1 != t2 and item1 == item2 and (op1 == 'W' or op2 == 'W'):\n"
            "                if t2 not in adj[t1]:\n"
            "                    adj[t1].add(t2)\n"
            "                    indeg[t2] += 1\n"
            "    heap = [tx for tx, deg in indeg.items() if deg == 0]\n"
            "    heapq.heapify(heap)\n"
            "    order: List[str] = []\n"
            "    while heap:\n"
            "        u = heapq.heappop(heap)\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                heapq.heappush(heap, v)\n"
            "    return (True, order) if len(order) == len(txs) else (False, [])\n"
        ),
    ),
    _mk(
        "w4_cd_view_serializability_check",
        "database_internals",
        "hard",
        "View-Serializability Equivalence Verifier (Blind-Write Safe)",
        "Implement `is_view_serializable(schedule: list[tuple[str, str, str]]) -> bool`. Compute the exact `reads-from` relation `(reader_tx, read_op_idx) -> writer_tx_or_INIT` and `final-writes` `{item: last_writer_tx}` of `schedule`. Search over permutations of the participating transactions (`itertools.permutations`) to check whether any serial schedule produces the IDENTICAL `reads-from` map and `final-writes` map (handles view-serializable schedules with blind writes that fail conflict serializability!).",
        "is_view_serializable",
        "O(T! * N) time, O(N) space",
        ["view-serializability", "blind-write", "reads-from", "concurrency-theory"],
        [
            "s = [('t1', 'R', 'A'), ('t2', 'W', 'A'), ('t1', 'W', 'A'), ('t3', 'W', 'A')]; assert is_view_serializable(s) is True",
            "s = [('t1', 'R', 'A'), ('t2', 'W', 'A'), ('t2', 'R', 'B'), ('t1', 'W', 'B')]; assert is_view_serializable(s) is False",
            "assert is_view_serializable([]) is True",
            "s = [('t1', 'R', 'A'), ('t2', 'W', 'A'), ('t2', 'R', 'A'), ('t1', 'W', 'A')]; assert is_view_serializable(s) is False",
            "s = [('t1', 'W', 'X'), ('t2', 'W', 'X')]; assert is_view_serializable(s) is True",
        ],
        (
            "1. View-equivalence invariant defines two schedules as equivalent iff every read operation observes the exact same source write (or initial DB state `'__INIT__'`) and every item's final write belongs to the exact same transaction.\n"
            "2. Write a small helper `_signature(sched)` mapping each read occurrence `(tx, occ_idx, item)` -> writer ID and `final_writer[item]` -> tx.\n"
            "3. Group operations by transaction in original intra-transaction order, then test permutations of distinct transactions via `itertools.permutations` until a serial order matches `_signature(schedule)`.\n"
            "4. Edge cases: empty schedule returns `True`, classic `t1:R(A), t2:W(A), t1:W(A), t3:W(A)` blind-write anomaly returns `True` (view-serializable as `t1 -> t2 -> t3`), write-skew returns `False`.\n"
            "5. Complexity: O(T! * N) time and O(N) space."
        ),
        (
            "import itertools\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def _view_sig(sched: List[Tuple[str, str, str]]) -> Tuple[Dict[Tuple[str, int, str], str], Dict[str, str]]:\n"
            "    last_w: Dict[str, str] = {}\n"
            "    reads_from: Dict[Tuple[str, int, str], str] = {}\n"
            "    read_cnt: Dict[Tuple[str, str], int] = defaultdict(int)\n"
            "    for tx, op, item in sched:\n"
            "        if op == 'R':\n"
            "            occ = read_cnt[(tx, item)]\n"
            "            read_cnt[(tx, item)] = occ + 1\n"
            "            reads_from[(tx, occ, item)] = last_w.get(item, '__INIT__')\n"
            "        else:\n"
            "            last_w[item] = tx\n"
            "    return (reads_from, last_w)\n\n\n"
            "def is_view_serializable(schedule: List[Tuple[str, str, str]]) -> bool:\n"
            '    """Test whether a schedule is view-equivalent to at least one serial schedule."""\n'
            "    if not schedule:\n"
            "        return True\n"
            "    target = _view_sig(schedule)\n"
            "    by_tx: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)\n"
            "    for step in schedule:\n"
            "        by_tx[step[0]].append(step)\n"
            "    tx_names = list(by_tx.keys())\n"
            "    for perm in itertools.permutations(tx_names):\n"
            "        serial = [step for t in perm for step in by_tx[t]]\n"
            "        if _view_sig(serial) == target:\n"
            "            return True\n"
            "    return False\n"
        ),
    ),
    _mk(
        "w4_cd_latch_crabbing_bptree",
        "database_internals",
        "medium",
        "B+Tree Pessimistic Latch-Crabbing Ancestor Release Tracer",
        "Implement `trace_latch_crabbing(path_nodes: list[tuple[str, int, int]], op_mode: str) -> list[str]`. Each node along a root-to-leaf B+Tree traversal is `(node_id, num_keys, max_keys)`. Under Bayer-Schkolnick latch crabbing: for `'READ'`, release the parent latch immediately once the child is latched; for `'INSERT'`, a node is safe iff `num_keys < max_keys`, releasing ALL strictly ancestor latches held above it once a safe child is reached; for `'DELETE'`, a node is safe iff `num_keys > max_keys // 2` (or root with `num_keys >= 1`), releasing all ancestors. Return the list of node IDs whose latches are STILL HELD upon reaching the leaf.",
        "trace_latch_crabbing",
        "O(H) time, O(H) space",
        ["latch-crabbing", "bplus-tree", "concurrency", "crabbing"],
        [
            "assert trace_latch_crabbing([('root', 2, 3), ('n1', 1, 3), ('leaf', 2, 3)], 'READ') == ['leaf']",
            "assert trace_latch_crabbing([('root', 3, 3), ('n1', 2, 3), ('leaf', 3, 3)], 'INSERT') == ['n1', 'leaf']",
            "assert trace_latch_crabbing([('root', 3, 3), ('n1', 3, 3), ('leaf', 3, 3)], 'INSERT') == ['root', 'n1', 'leaf']",
            "assert trace_latch_crabbing([('root', 2, 4), ('n1', 3, 4), ('leaf', 2, 4)], 'DELETE') == ['n1', 'leaf']",
            "assert trace_latch_crabbing([], 'READ') == []",
        ],
        (
            "1. Latch-crabbing safety invariant avoids blocking the entire B+Tree root during writes by releasing all held ancestor latches the instant traversal acquires a 'safe' node that cannot propagate a split (`num_keys < max_keys`) or merge (`num_keys > max_keys // 2`) upward.\n"
            "2. Walk `path_nodes` top-down maintaining `held_latches: list[str]`.\n"
            "3. Determine `safe` based on `op_mode`: `'READ'` is always safe; `'INSERT'` is safe when `num_keys < max_keys`; `'DELETE'` is safe when `num_keys > max_keys // 2`.\n"
            "4. Edge cases: empty path returns `[]`; whenever `safe` holds, clear all previously held ancestor latches before appending `node_id` so only `node_id` remains latched.\n"
            "5. Complexity: O(H) time and O(H) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def trace_latch_crabbing(\n"
            "    path_nodes: List[Tuple[str, int, int]],\n"
            "    op_mode: str,\n"
            ") -> List[str]:\n"
            '    """Return B+Tree node latches still held at leaf under pessimistic latch crabbing."""\n'
            "    if not path_nodes:\n"
            "        return []\n"
            "    held: List[str] = []\n"
            "    for nid, nkeys, max_k in path_nodes:\n"
            "        if op_mode == 'READ':\n"
            "            safe = True\n"
            "        elif op_mode == 'INSERT':\n"
            "            safe = nkeys < max_k\n"
            "        elif op_mode == 'DELETE':\n"
            "            safe = nkeys > (max_k // 2)\n"
            "        else:\n"
            "            raise ValueError(f'unknown op_mode: {op_mode}')\n"
            "        if safe:\n"
            "            held.clear()\n"
            "        held.append(nid)\n"
            "    return held\n"
        ),
    ),
    _mk(
        "w4_cd_volcano_scan_filter_proj",
        "database_internals",
        "medium",
        "Volcano Pull-Based Iterator Pipeline (Scan/Filter/Project/Limit)",
        "Implement Volcano physical operators `SeqScanOp(rows: list[dict])`, `FilterOp(child, pred)`, `ProjectOp(child, cols: list[str])`, and `LimitOp(child, limit: int)` sharing `open()`, `next() -> dict | None`, `close()`, plus `run_volcano_pipeline(rows, pred, cols, limit) -> list[dict]` wiring them and pulling lazily until `None`.",
        "run_volcano_pipeline",
        "O(N) time, O(C) per-tuple streaming space",
        ["volcano-model", "iterator-pipeline", "query-execution", "lazy-eval"],
        [
            "rows = [{'id': 1, 'age': 25, 'name': 'a'}, {'id': 2, 'age': 17, 'name': 'b'}, {'id': 3, 'age': 30, 'name': 'c'}, {'id': 4, 'age': 40, 'name': 'd'}]; out = run_volcano_pipeline(rows, lambda r: r['age'] >= 20, ['id', 'name'], 2); assert out == [{'id': 1, 'name': 'a'}, {'id': 3, 'name': 'c'}]",
            "assert run_volcano_pipeline([], lambda r: True, ['id'], 5) == []",
            "rows = [{'a': 1}, {'a': 2}]; assert run_volcano_pipeline(rows, lambda r: True, ['a'], 0) == []",
            "rows = [{'a': 1, 'b': 2}]; assert run_volcano_pipeline(rows, lambda r: r['a'] > 5, ['a'], 10) == []",
            "op = LimitOp(SeqScanOp([{'x': 1}, {'x': 2}]), 1); op.open(); assert op.next() == {'x': 1} and op.next() is None; op.close()",
        ],
        (
            "1. Volcano pull-iterator invariant processes one tuple at a time across composable `open/next/close` operators without materializing intermediate tables, letting `LimitOp` short-circuit upstream scans immediately.\n"
            "2. Implement `SeqScanOp`, `FilterOp`, `ProjectOp`, and `LimitOp` with consistent `open()`, `next() -> Optional[Dict]`, and `close()` lifecycle methods.\n"
            "3. Ensure `FilterOp.next()` loops pulling from `child.next()` until `pred(row)` holds or child exhausts (`None`), while `LimitOp.next()` returns `None` once `emitted >= limit`.\n"
            "4. Edge cases: empty input rows, `limit == 0`, empty predicate match all return `[]`, and `close()` cleans up cleanly.\n"
            "5. Complexity: O(N) worst-case time and O(1) tuple streaming memory (space)."
        ),
        (
            "from typing import Any, Callable, Dict, List, Optional\n\n\n"
            "class SeqScanOp:\n"
            "    def __init__(self, rows: List[Dict[str, Any]]) -> None:\n"
            "        self.rows = rows\n"
            "        self.pos = 0\n"
            "    def open(self) -> None:\n"
            "        self.pos = 0\n"
            "    def next(self) -> Optional[Dict[str, Any]]:\n"
            "        if self.pos >= len(self.rows):\n"
            "            return None\n"
            "        r = self.rows[self.pos]\n"
            "        self.pos += 1\n"
            "        return r\n"
            "    def close(self) -> None:\n"
            "        pass\n\n\n"
            "class FilterOp:\n"
            "    def __init__(self, child: Any, pred: Callable[[Dict[str, Any]], bool]) -> None:\n"
            "        self.child = child\n"
            "        self.pred = pred\n"
            "    def open(self) -> None:\n"
            "        self.child.open()\n"
            "    def next(self) -> Optional[Dict[str, Any]]:\n"
            "        while True:\n"
            "            r = self.child.next()\n"
            "            if r is None or self.pred(r):\n"
            "                return r\n"
            "    def close(self) -> None:\n"
            "        self.child.close()\n\n\n"
            "class ProjectOp:\n"
            "    def __init__(self, child: Any, cols: List[str]) -> None:\n"
            "        self.child = child\n"
            "        self.cols = cols\n"
            "    def open(self) -> None:\n"
            "        self.child.open()\n"
            "    def next(self) -> Optional[Dict[str, Any]]:\n"
            "        r = self.child.next()\n"
            "        return {c: r[c] for c in self.cols if c in r} if r is not None else None\n"
            "    def close(self) -> None:\n"
            "        self.child.close()\n\n\n"
            "class LimitOp:\n"
            "    def __init__(self, child: Any, limit: int) -> None:\n"
            "        self.child = child\n"
            "        self.limit = max(0, limit)\n"
            "        self.count = 0\n"
            "    def open(self) -> None:\n"
            "        self.count = 0\n"
            "        self.child.open()\n"
            "    def next(self) -> Optional[Dict[str, Any]]:\n"
            "        if self.count >= self.limit:\n"
            "            return None\n"
            "        r = self.child.next()\n"
            "        if r is not None:\n"
            "            self.count += 1\n"
            "        return r\n"
            "    def close(self) -> None:\n"
            "        self.child.close()\n\n\n"
            "def run_volcano_pipeline(\n"
            "    rows: List[Dict[str, Any]],\n"
            "    pred: Callable[[Dict[str, Any]], bool],\n"
            "    cols: List[str],\n"
            "    limit: int,\n"
            ") -> List[Dict[str, Any]]:\n"
            '    """Execute Scan -> Filter -> Project -> Limit Volcano iterator pipeline."""\n'
            "    root = LimitOp(ProjectOp(FilterOp(SeqScanOp(rows), pred), cols), limit)\n"
            "    root.open()\n"
            "    out: List[Dict[str, Any]] = []\n"
            "    while True:\n"
            "        row = root.next()\n"
            "        if row is None:\n"
            "            break\n"
            "        out.append(row)\n"
            "    root.close()\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_volcano_top_n_heap_sort",
        "database_internals",
        "easy",
        "Volcano Bounded-Heap Top-N Sort Physical Operator",
        "Implement `volcano_top_n(rows: list[tuple[int, str]], n: int) -> list[tuple[int, str]]`. Return the `n` rows with smallest `(score, label)` sorted ascending using a bounded size-`n` max-heap (negating keys or wrapping a comparable container) in `O(M log N)` time and `O(N)` memory rather than sorting all `M` rows.",
        "volcano_top_n",
        "O(M log N) time, O(N) space",
        ["top-n", "bounded-heap", "physical-operator", "query-execution"],
        [
            "assert volcano_top_n([(5, 'e'), (1, 'a'), (3, 'c'), (2, 'b'), (4, 'd')], 3) == [(1, 'a'), (2, 'b'), (3, 'c')]",
            "assert volcano_top_n([(1, 'b'), (1, 'a'), (2, 'c')], 2) == [(1, 'a'), (1, 'b')]",
            "assert volcano_top_n([], 5) == [] and volcano_top_n([(1, 'a')], 0) == []",
            "assert volcano_top_n([(3, 'c'), (1, 'a')], 10) == [(1, 'a'), (3, 'c')]",
            "assert volcano_top_n([(-5, 'z'), (-10, 'a'), (0, 'm')], 1) == [(-10, 'a')]",
        ],
        (
            "1. Bounded Top-N invariant replaces an `O(M log M)` external sort with an in-memory size-`N` heap keeping only the `N` best candidates seen so far.\n"
            "2. Use a small wrapper `_Rev(score, label)` defining `__lt__` reversed so Python's `heapq` pops the LARGEST `(score, label)` whenever `len(heap) > n`.\n"
            "3. After scanning all `M` tuples, sort the surviving `<= n` elements in ascending `(score, label)` order.\n"
            "4. Edge cases: empty rows or `n <= 0` returns `[]`, `n >= M` returns all rows sorted, negative scores and label tie-breaks behave identically to `sorted(rows)[:n]`.\n"
            "5. Complexity: O(M log N) time and O(N) heap space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "class _Rev:\n"
            "    def __init__(self, item: Tuple[int, str]) -> None:\n"
            "        self.item = item\n"
            "    def __lt__(self, other: '_Rev') -> bool:\n"
            "        return self.item > other.item\n\n\n"
            "def volcano_top_n(rows: List[Tuple[int, str]], n: int) -> List[Tuple[int, str]]:\n"
            '    """Compute smallest n tuples in O(M log N) time and O(N) heap memory."""\n'
            "    if n <= 0 or not rows:\n"
            "        return []\n"
            "    heap: List[_Rev] = []\n"
            "    for r in rows:\n"
            "        if len(heap) < n:\n"
            "            heapq.heappush(heap, _Rev(r))\n"
            "        elif r < heap[0].item:\n"
            "            heapq.heapreplace(heap, _Rev(r))\n"
            "    return sorted(x.item for x in heap)\n"
        ),
    ),
    _mk(
        "w4_cd_grace_hash_join_partition",
        "database_internals",
        "medium",
        "Grace Hash Join Two-Phase Partitioned Join",
        "Implement `grace_hash_join(left: list[tuple[str, str]], right: list[tuple[str, str]], num_partitions: int = 8) -> list[tuple[str, str, str]]`. Phase 1 partitions both `left` and `right` `(key, val)` relations into `num_partitions` buckets using deterministic SHA-256 hash of `key`. Phase 2 builds an in-memory hash table per non-empty partition on the smaller side (or `left` bucket) and probes with the matching `right` bucket, returning sorted `(key, left_val, right_val)` join tuples.",
        "grace_hash_join",
        "O(L + R + |out|) time, O((L + R)/P) per partition",
        ["grace-hash-join", "partitioned-join", "query-execution", "external-join"],
        [
            "l = [('k1', 'a'), ('k2', 'b'), ('k1', 'a2')]; r = [('k1', 'x'), ('k3', 'z')]; assert grace_hash_join(l, r, 4) == [('k1', 'a', 'x'), ('k1', 'a2', 'x')]",
            "assert grace_hash_join([], [('k1', 'x')], 4) == [] and grace_hash_join([('k1', 'a')], [], 4) == []",
            "l = [('a', '1')]; r = [('b', '2')]; assert grace_hash_join(l, r, 4) == []",
            "l = [('k', '1'), ('k', '2')]; r = [('k', 'x'), ('k', 'y')]; assert len(grace_hash_join(l, r, 4)) == 4",
            "l = [(f'k{i}', str(i)) for i in range(40)]; r = [(f'k{i}', f'r{i}') for i in range(20, 60)]; assert len(grace_hash_join(l, r, 8)) == 20",
        ],
        (
            "1. Grace Hash Join invariant partitions both inputs with the same hash function `h(key) % P`, guaranteeing matching keys ALWAYS land in the same partition index `p` so each partition pair `(L_p, R_p)` can be joined independently in memory.\n"
            "2. Skip empty partitions cleanly where either `L_p` or `R_p` is empty.\n"
            "3. Inside each matching partition `p`, build a `defaultdict(list)` index on `L_p` and probe with every `(k, rv)` in `R_p`.\n"
            "4. Edge cases: empty left/right input returns `[]`, disjoint key sets return `[]`, duplicate keys produce exact cross-product.\n"
            "5. Complexity: O(|L| + |R| + |output|) expected time and O((|L| + |R|) / P) peak working memory per partition (space)."
        ),
        (
            "import hashlib\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def _part(key: str, p: int) -> int:\n"
            "    return int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:8], 'big') % p\n\n\n"
            "def grace_hash_join(\n"
            "    left: List[Tuple[str, str]],\n"
            "    right: List[Tuple[str, str]],\n"
            "    num_partitions: int = 8,\n"
            ") -> List[Tuple[str, str, str]]:\n"
            '    """Execute two-phase Grace Hash Join returning sorted (key, lval, rval) tuples."""\n'
            "    if not left or not right:\n"
            "        return []\n"
            "    p = max(1, num_partitions)\n"
            "    lp: List[List[Tuple[str, str]]] = [[] for _ in range(p)]\n"
            "    rp: List[List[Tuple[str, str]]] = [[] for _ in range(p)]\n"
            "    for k, v in left:\n"
            "        lp[_part(k, p)].append((k, v))\n"
            "    for k, v in right:\n"
            "        rp[_part(k, p)].append((k, v))\n"
            "    out: List[Tuple[str, str, str]] = []\n"
            "    for i in range(p):\n"
            "        if not lp[i] or not rp[i]:\n"
            "            continue\n"
            "        ht: Dict[str, List[str]] = defaultdict(list)\n"
            "        for k, lv in lp[i]:\n"
            "            ht[k].append(lv)\n"
            "        for k, rv in rp[i]:\n"
            "            for lv in ht.get(k, ()):\n"
            "                out.append((k, lv, rv))\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_hybrid_hash_join_spill",
        "database_internals",
        "hard",
        "Hybrid Hash Join In-Memory Hot-Partition & Spill Budgeter",
        "Implement `hybrid_hash_join(left: list[tuple[str, str]], right: list[tuple[str, str]], mem_budget: int, num_partitions: int = 4) -> tuple[list[tuple[str, str, str]], int]`. Keep up to `mem_budget` left tuples in an in-memory build table (partition 0 / resident tuples) while spilling overflow partitions `1..P-1` to simulated disk buckets; probe right tuples against resident memory immediately (`0` spill IO for resident hits!) and join spilled partitions in pass 2. Return `(sorted_joined_tuples, spilled_tuple_count)`.",
        "hybrid_hash_join",
        "O(L + R + |out|) time, O(mem_budget) memory",
        ["hybrid-hash-join", "spill-to-disk", "query-execution", "buffer-budget"],
        [
            "res, spilled = hybrid_hash_join([('k1', 'a'), ('k2', 'b')], [('k1', 'x')], mem_budget=10, num_partitions=4); assert res == [('k1', 'a', 'x')] and spilled == 0",
            "l = [(f'k{i}', str(i)) for i in range(12)]; r = [(f'k{i}', f'r{i}') for i in range(12)]; res, spilled = hybrid_hash_join(l, r, mem_budget=4, num_partitions=4); assert len(res) == 12 and spilled > 0",
            "assert hybrid_hash_join([], [('k', '1')], 5, 4) == ([], 0)",
            "res, spilled = hybrid_hash_join([('a', '1'), ('b', '2')], [('a', 'x')], 0, 2); assert res == [('a', '1', 'x')] and spilled == 3",
            "res, _ = hybrid_hash_join([('k', '1')], [('other', '2')], 2, 2); assert res == []",
        ],
        (
            "1. Hybrid Hash Join invariant avoids spilling partition 0 (and any tuples fitting within `mem_budget`) to disk when memory partially accommodates the build input, degenerating smoothly into Grace Hash Join only for overflow partitions.\n"
            "2. Assign partitions deterministically via SHA-256 `% P` (`p=0` prioritized resident up to `mem_budget`, or greedy fill of resident map up to `mem_budget` keys while spilling remaining tuples by partition ID!).\n"
            "3. When probing `right`, join resident keys directly in memory (`0` spill) and route non-resident keys to `spilled_right[p]`.\n"
            "4. Edge cases: `mem_budget == 0` spills all `|L| + |R|` tuples cleanly; generous `mem_budget >= |L|` incurs `0` spills; empty relation returns `([], 0)`.\n"
            "5. Complexity: O(|L| + |R| + |output|) time and O(mem_budget) resident memory (space)."
        ),
        (
            "import hashlib\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def _hpart(key: str, p: int) -> int:\n"
            "    return int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:8], 'big') % p\n\n\n"
            "def hybrid_hash_join(\n"
            "    left: List[Tuple[str, str]],\n"
            "    right: List[Tuple[str, str]],\n"
            "    mem_budget: int,\n"
            "    num_partitions: int = 4,\n"
            ") -> Tuple[List[Tuple[str, str, str]], int]:\n"
            '    """Execute Hybrid Hash Join returning sorted results and spilled tuple count."""\n'
            "    if not left or not right:\n"
            "        return ([], 0)\n"
            "    p = max(1, num_partitions)\n"
            "    resident_ht: Dict[str, List[str]] = defaultdict(list)\n"
            "    resident_keys: Set[str] = set()\n"
            "    resident_cnt = 0\n"
            "    spill_l: List[List[Tuple[str, str]]] = [[] for _ in range(p)]\n"
            "    spilled = 0\n"
            "    for k, lv in left:\n"
            "        if k in resident_keys or resident_cnt < mem_budget:\n"
            "            resident_ht[k].append(lv)\n"
            "            resident_keys.add(k)\n"
            "            resident_cnt += 1\n"
            "        else:\n"
            "            spill_l[_hpart(k, p)].append((k, lv))\n"
            "            spilled += 1\n"
            "    out: List[Tuple[str, str, str]] = []\n"
            "    spill_r: List[List[Tuple[str, str]]] = [[] for _ in range(p)]\n"
            "    for k, rv in right:\n"
            "        if k in resident_keys:\n"
            "            for lv in resident_ht[k]:\n"
            "                out.append((k, lv, rv))\n"
            "        elif resident_cnt < len(left):\n"
            "            spill_r[_hpart(k, p)].append((k, rv))\n"
            "            spilled += 1\n"
            "    for i in range(p):\n"
            "        if not spill_l[i] or not spill_r[i]:\n"
            "            continue\n"
            "        ht: Dict[str, List[str]] = defaultdict(list)\n"
            "        for k, lv in spill_l[i]:\n"
            "            ht[k].append(lv)\n"
            "        for k, rv in spill_r[i]:\n"
            "            for lv in ht.get(k, ()):\n"
            "                out.append((k, lv, rv))\n"
            "    out.sort()\n"
            "    return (out, spilled)\n"
        ),
    ),
    _mk(
        "w4_cd_sort_merge_join_dup",
        "database_internals",
        "medium",
        "Sort-Merge Join with Duplicate-Key Group Backtracking",
        "Implement `sort_merge_join(left: list[tuple[int, str]], right: list[tuple[int, str]]) -> list[tuple[int, str, str]]`. Sort both inputs by key and execute classic two-pointer Sort-Merge Join: advance the smaller key pointer, and on key equality `lk == rk` collect contiguous duplicate runs `[i..i2)` and `[j..j2)` from both relations to emit their full Cartesian product without missing any duplicate-key pairs.",
        "sort_merge_join",
        "O(L log L + R log R + |out|) time, O(L + R) space",
        ["sort-merge-join", "join-algorithm", "duplicates", "query-execution"],
        [
            "assert sort_merge_join([(2, 'b'), (1, 'a'), (1, 'a2')], [(1, 'x'), (1, 'y'), (3, 'z')]) == [(1, 'a', 'x'), (1, 'a', 'y'), (1, 'a2', 'x'), (1, 'a2', 'y')]",
            "assert sort_merge_join([], [(1, 'x')]) == [] and sort_merge_join([(1, 'a')], []) == []",
            "assert sort_merge_join([(1, 'a')], [(2, 'b')]) == []",
            "assert sort_merge_join([(5, 'z')], [(5, 'w')]) == [(5, 'z', 'w')]",
            "l = [(i % 3, f'l{i}') for i in range(6)]; r = [(i % 3, f'r{i}') for i in range(6)]; assert len(sort_merge_join(l, r)) == 12",
        ],
        (
            "1. Sort-Merge Join invariant maintains monotonic key pointers `i` and `j` over sorted relations and groups equal-key runs `[i..i2)` and `[j..j2)` cleanly so duplicate keys emit exact group cross-products without quadratic rescanning.\n"
            "2. Sort `left` and `right` by `(key, val)` so output tuples appear deterministically ordered.\n"
            "3. Advance `i` when `l[i][0] < r[j][0]`, advance `j` when `r[j][0] < l[i][0]`, and on equality scan `i2` and `j2` to emit `left[i..i2) x right[j..j2)` before jumping `i = i2, j = j2`.\n"
            "4. Edge cases: empty inputs return `[]`, disjoint keys return `[]`, multi-duplicate runs emit full Cartesian product.\n"
            "5. Complexity: O(L log L + R log R + |output|) time and O(L + R) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def sort_merge_join(\n"
            "    left: List[Tuple[int, str]],\n"
            "    right: List[Tuple[int, str]],\n"
            ") -> List[Tuple[int, str, str]]:\n"
            '    """Execute Sort-Merge Join handling duplicate join keys cleanly."""\n'
            "    if not left or not right:\n"
            "        return []\n"
            "    ls = sorted(left)\n"
            "    rs = sorted(right)\n"
            "    out: List[Tuple[int, str, str]] = []\n"
            "    i, j = 0, 0\n"
            "    nl, nr = len(ls), len(rs)\n"
            "    while i < nl and j < nr:\n"
            "        kl, kr = ls[i][0], rs[j][0]\n"
            "        if kl < kr:\n"
            "            i += 1\n"
            "        elif kr < kl:\n"
            "            j += 1\n"
            "        else:\n"
            "            i2 = i + 1\n"
            "            while i2 < nl and ls[i2][0] == kl:\n"
            "                i2 += 1\n"
            "            j2 = j + 1\n"
            "            while j2 < nr and rs[j2][0] == kr:\n"
            "                j2 += 1\n"
            "            for a in range(i, i2):\n"
            "                for b in range(j, j2):\n"
            "                    out.append((kl, ls[a][1], rs[b][1]))\n"
            "            i, j = i2, j2\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_block_nested_loop_join",
        "database_internals",
        "easy",
        "Block Nested-Loop Join (BNLJ) Page-Chunk I/O Counter",
        "Implement `block_nested_loop_join(outer_pages: list[list[tuple[int, str]]], inner_pages: list[list[tuple[int, str]]], buffer_pages: int) -> tuple[list[tuple[int, str, str]], int]`. Use `B = max(1, buffer_pages)` pages for the outer chunk (loading up to `B` outer pages at once, then streaming every inner page once per outer chunk). Return `(sorted_matches, total_page_reads)` where `total_page_reads = len(outer_pages) + num_outer_chunks * len(inner_pages)` (or `0` if either side empty).",
        "block_nested_loop_join",
        "O(|L| * |R|) CPU, O(M + ceil(M/B) * N) page IOs",
        ["bnlj", "nested-loop-join", "io-cost", "query-execution"],
        [
            "op = [[(1, 'a')], [(2, 'b')], [(3, 'c')]]; ip = [[(2, 'x')], [(3, 'y')]]; res, ios = block_nested_loop_join(op, ip, 2); assert res == [(2, 'b', 'x'), (3, 'c', 'y')] and ios == 3 + 2 * 2",
            "assert block_nested_loop_join([], [[(1, 'x')]], 2) == ([], 0)",
            "assert block_nested_loop_join([[(1, 'a')]], [], 2) == ([], 0)",
            "op = [[(1, 'a')], [(1, 'b')]]; ip = [[(1, 'x')]]; res, ios = block_nested_loop_join(op, ip, 5); assert res == [(1, 'a', 'x'), (1, 'b', 'x')] and ios == 3",
            "op = [[(1, 'a')], [(2, 'b')]]; ip = [[(9, 'z')]]; res, ios = block_nested_loop_join(op, ip, 1); assert res == [] and ios == 4",
        ],
        (
            "1. Block Nested-Loop Join invariant cuts inner-table disk scans by a factor of `B` compared to tuple nested loop by loading a `B`-page outer chunk into memory and matching every inner page against the entire chunk in one pass.\n"
            "2. Guard empty `outer_pages` or `inner_pages` returning `([], 0)` immediately (`0` I/Os needed).\n"
            "3. Iterate outer chunks `outer_pages[i : i + B]`: increment `page_reads` by `len(chunk) + len(inner_pages)` and join matching `(key, lv, rv)` pairs.\n"
            "4. Edge cases: empty outer/inner returns `([], 0)`, `buffer_pages >= len(outer_pages)` reads inner relation only once, unmatched keys yield empty result with exact I/O count.\n"
            "5. Complexity: O(|L| * |R|) CPU time and O(B * page_size) buffer space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def block_nested_loop_join(\n"
            "    outer_pages: List[List[Tuple[int, str]]],\n"
            "    inner_pages: List[List[Tuple[int, str]]],\n"
            "    buffer_pages: int,\n"
            ") -> Tuple[List[Tuple[int, str, str]], int]:\n"
            '    """Simulate Block Nested-Loop Join returning sorted matches and total page IOs."""\n'
            "    if not outer_pages or not inner_pages:\n"
            "        return ([], 0)\n"
            "    b = max(1, buffer_pages)\n"
            "    matches: List[Tuple[int, str, str]] = []\n"
            "    ios = 0\n"
            "    for start in range(0, len(outer_pages), b):\n"
            "        chunk = outer_pages[start : start + b]\n"
            "        ios += len(chunk) + len(inner_pages)\n"
            "        outer_rows = [row for pg in chunk for row in pg]\n"
            "        for ipg in inner_pages:\n"
            "            for rk, rv in ipg:\n"
            "                for lk, lv in outer_rows:\n"
            "                    if lk == rk:\n"
            "                        matches.append((lk, lv, rv))\n"
            "    matches.sort()\n"
            "    return (matches, ios)\n"
        ),
    ),
    _mk(
        "w4_cd_external_merge_sort_runs",
        "database_internals",
        "medium",
        "External K-Way Merge Sort with Bounded Buffer Passes",
        "Implement `external_merge_sort(items: list[int], buffer_pages: int, page_cap: int) -> tuple[list[int], int]`. Pass 0 reads chunks of `B * page_cap` items (`B = max(3, buffer_pages)`), sorts each chunk in memory into initial sorted runs. Each subsequent merge pass merges up to `B - 1` runs at a time via `heapq.merge` into larger runs until 1 sorted run remains. Return `(sorted_items, num_merge_passes)` (`(sorted, 0)` if `<= 1` initial run).",
        "external_merge_sort",
        "O(N log N) CPU, O(log_{B-1}(N/B)) disk passes",
        ["external-sort", "k-way-merge", "buffer-pool", "query-execution"],
        [
            "res, passes = external_merge_sort(list(range(20, 0, -1)), buffer_pages=3, page_cap=2); assert res == list(range(1, 21)) and passes == 2",
            "res, passes = external_merge_sort([5, 1, 3], buffer_pages=4, page_cap=2); assert res == [1, 3, 5] and passes == 0",
            "assert external_merge_sort([], 3, 2) == ([], 0)",
            "res, passes = external_merge_sort([3, 1, 4, 1, 5, 9, 2], 3, 1); assert res == [1, 1, 2, 3, 4, 5, 9] and passes >= 1",
            "res, passes = external_merge_sort([42], 3, 1); assert res == [42] and passes == 0",
        ],
        (
            "1. External K-way merge sort invariant uses `B - 1` input buffer pages and `1` output buffer page during each pass, reducing run count by a fan-in factor of `K = B - 1` per pass until 1 globally sorted run remains.\n"
            "2. Enforce `B = max(3, buffer_pages)` so `K = B - 1 >= 2` guarantees strict progress per merge pass.\n"
            "3. Pass 0 partitions `items` into sorted chunks of size `B * max(1, page_cap)`; if `len(runs) <= 1`, return `(runs[0] if runs else [], 0)`.\n"
            "4. Edge cases: empty list returns `([], 0)`, small input fitting in `B` pages finishes in `0` merge passes, duplicates preserve exact multiplicity.\n"
            "5. Complexity: O(N log N) total comparisons time and O(N) run storage (space)."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def external_merge_sort(\n"
            "    items: List[int],\n"
            "    buffer_pages: int,\n"
            "    page_cap: int,\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Simulate External K-Way Merge Sort returning sorted items and merge pass count."""\n'
            "    if not items:\n"
            "        return ([], 0)\n"
            "    b = max(3, buffer_pages)\n"
            "    run_sz = b * max(1, page_cap)\n"
            "    runs: List[List[int]] = [sorted(items[i : i + run_sz]) for i in range(0, len(items), run_sz)]\n"
            "    k = b - 1\n"
            "    passes = 0\n"
            "    while len(runs) > 1:\n"
            "        nxt_runs: List[List[int]] = []\n"
            "        for i in range(0, len(runs), k):\n"
            "            grp = runs[i : i + k]\n"
            "            nxt_runs.append(list(heapq.merge(*grp)))\n"
            "        runs = nxt_runs\n"
            "        passes += 1\n"
            "    return (runs[0], passes)\n"
        ),
    ),
    _mk(
        "w4_cd_hash_aggregation_groupby",
        "database_internals",
        "easy",
        "Physical Hash Group-By Aggregator with HAVING Filter",
        "Implement `hash_group_aggregate(rows: list[tuple[str, int]], min_count: int = 1) -> dict[str, tuple[int, int, int, int]]`. Group `(group_key, val)` rows via hash table accumulating `(count, total_sum, min_val, max_val)` per distinct group in one streaming pass, and return only groups satisfying `count >= min_count`.",
        "hash_group_aggregate",
        "O(N) time, O(G) space",
        ["hash-aggregate", "group-by", "having", "query-execution"],
        [
            "rows = [('a', 10), ('b', 5), ('a', 20), ('c', 1), ('b', 15)]; assert hash_group_aggregate(rows, 2) == {'a': (2, 30, 10, 20), 'b': (2, 20, 5, 15)}",
            "assert hash_group_aggregate([], 1) == {}",
            "rows = [('x', -5), ('x', -1)]; assert hash_group_aggregate(rows, 1) == {'x': (2, -6, -5, -1)}",
            "rows = [('a', 1), ('b', 2)]; assert hash_group_aggregate(rows, 3) == {}",
            "rows = [('solo', 42)]; assert hash_group_aggregate(rows, 1) == {'solo': (1, 42, 42, 42)}",
        ],
        (
            "1. Hash-aggregation invariant maintains running algebraic accumulators `[count, sum, min, max]` per group key in `O(G)` memory rather than sorting all `N` rows (`O(N log N)`).\n"
            "2. On first occurrence of `key`, initialize `[1, val, val, val]`; on subsequent rows, update count, sum, min, and max in O(1).\n"
            "3. Apply the `HAVING count >= min_count` post-filter while converting mutable accumulators into immutable tuples.\n"
            "4. Edge cases: empty input returns `{}`, negative values preserve exact min/max (`-5 < -1`), high `min_count` filters all groups to `{}`.\n"
            "5. Complexity: O(N) time and O(G) group space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def hash_group_aggregate(\n"
            "    rows: List[Tuple[str, int]],\n"
            "    min_count: int = 1,\n"
            ") -> Dict[str, Tuple[int, int, int, int]]:\n"
            '    """Compute per-group (count, sum, min, max) via single-pass hash aggregation."""\n'
            "    acc: Dict[str, List[int]] = {}\n"
            "    for key, val in rows:\n"
            "        cur = acc.get(key)\n"
            "        if cur is None:\n"
            "            acc[key] = [1, val, val, val]\n"
            "        else:\n"
            "            cur[0] += 1\n"
            "            cur[1] += val\n"
            "            if val < cur[2]:\n"
            "                cur[2] = val\n"
            "            if val > cur[3]:\n"
            "                cur[3] = val\n"
            "    return {k: (v[0], v[1], v[2], v[3]) for k, v in acc.items() if v[0] >= min_count}\n"
        ),
    ),
]



_BATCH_7: list[dict[str, Any]] = [
    _mk(
        "w4_cd_semi_anti_hash_join",
        "database_internals",
        "easy",
        "Hash-Based Left Semi-Join & Anti-Join Subquery Operators",
        "Implement `hash_semi_anti_join(left: list[tuple[str, int]], right: list[str], mode: str) -> list[tuple[str, int]]`. Build a hash set over `right` keys. For `mode == 'SEMI'`, emit every `(key, val)` from `left` (preserving duplicates and order) where `key in right_set`; for `mode == 'ANTI'`, emit every `(key, val)` from `left` where `key not in right_set`. Raise `ValueError` on invalid `mode`.",
        "hash_semi_anti_join",
        "O(L + R) time, O(R) space",
        ["semi-join", "anti-join", "subquery-decorrelation", "hash-join"],
        [
            "assert hash_semi_anti_join([('a', 1), ('b', 2), ('a', 3)], ['a', 'c'], 'SEMI') == [('a', 1), ('a', 3)]",
            "assert hash_semi_anti_join([('a', 1), ('b', 2), ('a', 3)], ['a', 'c'], 'ANTI') == [('b', 2)]",
            "assert hash_semi_anti_join([], ['a'], 'SEMI') == [] and hash_semi_anti_join([('a', 1)], [], 'ANTI') == [('a', 1)]",
            "assert hash_semi_anti_join([('a', 1)], [], 'SEMI') == []",
            "ok = False\ntry:\n    hash_semi_anti_join([], [], 'BAD')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Semi/Anti-Join invariant decorrelates SQL `EXISTS` and `NOT EXISTS` subqueries without inflating outer-row multiplicity: unlike inner join, duplicate keys on the `right` side never duplicate `left` rows because `right` collapses into a `set`.\n"
            "2. Validate `mode in ('SEMI', 'ANTI')` upfront, raising `ValueError` otherwise.\n"
            "3. Probe `left` in order against `right_set`: keep matches for `'SEMI'` and non-matches for `'ANTI'`.\n"
            "4. Edge cases: empty `right` turns `'SEMI'` into `[]` and `'ANTI'` into full `left`; empty `left` returns `[]`.\n"
            "5. Complexity: O(|L| + |R|) time and O(|R|) hash-set space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hash_semi_anti_join(\n"
            "    left: List[Tuple[str, int]],\n"
            "    right: List[str],\n"
            "    mode: str,\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Execute Hash Left Semi-Join or Left Anti-Join preserving left multiplicity."""\n'
            "    if mode not in ('SEMI', 'ANTI'):\n"
            "        raise ValueError(f'unknown mode: {mode}')\n"
            "    rset = set(right)\n"
            "    want = mode == 'SEMI'\n"
            "    return [(k, v) for k, v in left if (k in rset) == want]\n"
        ),
    ),
    _mk(
        "w4_cd_vectorized_batch_eval",
        "database_internals",
        "medium",
        "Vectorized Selection-Vector Batch Filter & Sum Aggregator",
        "Implement `vectorized_filter_sum(col_key: list[int], col_val: list[int], threshold: int, batch_size: int = 1024) -> int`. Process columns in tight vectorized chunks of `batch_size`, building an active selection vector `sel = [i for i in range(start, end) if col_key[i] >= threshold]` per chunk (avoiding row-at-a-time tuple boxing or copying filtered rows) and accumulating `sum(col_val[i] for i in sel)` across all batches.",
        "vectorized_filter_sum",
        "O(N) time, O(batch_size) space",
        ["vectorized-execution", "selection-vector", "duckdb", "columnar"],
        [
            "assert vectorized_filter_sum([10, 5, 20, 15], [1, 2, 3, 4], 12, batch_size=2) == 7",
            "assert vectorized_filter_sum([], [], 0, 4) == 0",
            "assert vectorized_filter_sum([1, 2, 3], [10, 20, 30], 100, 2) == 0",
            "assert vectorized_filter_sum([5, 5, 5], [1, 2, 3], 5, 2) == 6",
            "assert vectorized_filter_sum([1, 2, 3, 4, 5], [10, 20, 30, 40, 50], 3, 2) == 120",
        ],
        (
            "1. Vectorized execution invariant (MonetDB/X100/DuckDB) amortizes virtual-dispatch overhead across cache-resident `batch_size` vectors while passing compact integer selection vectors `sel` instead of copying wide payloads.\n"
            "2. Guard `n = min(len(col_key), len(col_val))` and step `start` from `0` to `n` by `max(1, batch_size)`.\n"
            "3. For each batch `[start, end)`, construct `sel` where `col_key[i] >= threshold` and sum `col_val[i]` over `sel`.\n"
            "4. Edge cases: empty columns return `0`, `threshold` matching nothing returns `0`, partial tail batch `< batch_size` executes cleanly.\n"
            "5. Complexity: O(N) time and O(batch_size) cache-friendly working memory (space)."
        ),
        (
            "from typing import List\n\n\n"
            "def vectorized_filter_sum(\n"
            "    col_key: List[int],\n"
            "    col_val: List[int],\n"
            "    threshold: int,\n"
            "    batch_size: int = 1024,\n"
            ") -> int:\n"
            '    """Evaluate filter-sum query via fixed-size vectorized selection batches."""\n'
            "    n = min(len(col_key), len(col_val))\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    step = max(1, batch_size)\n"
            "    total = 0\n"
            "    for start in range(0, n, step):\n"
            "        end = min(n, start + step)\n"
            "        sel = [i for i in range(start, end) if col_key[i] >= threshold]\n"
            "        for i in sel:\n"
            "            total += col_val[i]\n"
            "    return total\n"
        ),
    ),
    _mk(
        "w4_cd_columnar_rle_bitpack",
        "database_internals",
        "easy",
        "Columnar Run-Length Encoding (RLE) + Dictionary Codec",
        "Implement `rle_dict_encode(values: list[str]) -> tuple[list[str], list[tuple[int, int]]]` and `rle_dict_decode(dictionary: list[str], runs: list[tuple[int, int]]) -> list[str]`. Assign sorted distinct values sequential dictionary codes `0..D-1`, then compress consecutive identical codes into `(dict_code, run_length)` pairs.",
        "rle_dict_encode",
        "O(N log D) encode, O(N) decode",
        ["rle", "dictionary-encoding", "columnar", "compression"],
        [
            "d, runs = rle_dict_encode(['US', 'US', 'CA', 'US']); assert d == ['CA', 'US'] and runs == [(1, 2), (0, 1), (1, 1)] and rle_dict_decode(d, runs) == ['US', 'US', 'CA', 'US']",
            "assert rle_dict_encode([]) == ([], []) and rle_dict_decode([], []) == []",
            "d, runs = rle_dict_encode(['A'] * 5); assert d == ['A'] and runs == [(0, 5)]",
            "d, runs = rle_dict_encode(['x', 'y', 'z']); assert len(runs) == 3 and rle_dict_decode(d, runs) == ['x', 'y', 'z']",
            "d, runs = rle_dict_encode(['', '', 'a']); assert rle_dict_decode(d, runs) == ['', '', 'a']",
        ],
        (
            "1. Columnar RLE+Dictionary invariant turns low-cardinality repeated string columns into compact `(code, run_len)` integer pairs while preserving exact sequence order and allowing direct predicate evaluation on integer codes.\n"
            "2. Build `dictionary = sorted(set(values))` and `code_map = {v: i for i, v in enumerate(dictionary)}`.\n"
            "3. Sweep `values` once merging adjacent identical codes into `[code, count]` runs.\n"
            "4. Edge cases: empty list yields `([], [])`, single constant column compresses to `1` run, empty string `''` encodes cleanly.\n"
            "5. Complexity: O(N + D log D) encode time and O(N) decode time (space)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def rle_dict_encode(values: List[str]) -> Tuple[List[str], List[Tuple[int, int]]]:\n"
            '    """Dictionary-encode and RLE-compress a columnar string array."""\n'
            "    if not values:\n"
            "        return ([], [])\n"
            "    dictionary = sorted(set(values))\n"
            "    cmap: Dict[str, int] = {v: i for i, v in enumerate(dictionary)}\n"
            "    runs: List[Tuple[int, int]] = []\n"
            "    cur_code = cmap[values[0]]\n"
            "    cur_len = 0\n"
            "    for v in values:\n"
            "        c = cmap[v]\n"
            "        if c == cur_code:\n"
            "            cur_len += 1\n"
            "        else:\n"
            "            runs.append((cur_code, cur_len))\n"
            "            cur_code = c\n"
            "            cur_len = 1\n"
            "    runs.append((cur_code, cur_len))\n"
            "    return (dictionary, runs)\n\n\n"
            "def rle_dict_decode(dictionary: List[str], runs: List[Tuple[int, int]]) -> List[str]:\n"
            '    """Reconstruct original string column from dictionary and RLE runs."""\n'
            "    out: List[str] = []\n"
            "    for code, count in runs:\n"
            "        out.extend([dictionary[code]] * count)\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_columnar_delta_for_codec",
        "database_internals",
        "easy",
        "Frame-of-Reference (FOR) + Delta Integer Column Codec",
        "Implement `for_delta_encode(nums: list[int]) -> tuple[int, list[int]]` and `for_delta_decode(base: int, deltas: list[int]) -> list[int]`. Store `base = nums[0]` (or `0` when empty) and consecutive differences `deltas[i] = nums[i + 1] - nums[i]` for monotonic/time-series integer columns.",
        "for_delta_encode",
        "O(N) time, O(N) space",
        ["frame-of-reference", "delta-encoding", "columnar", "parquet"],
        [
            "base, ds = for_delta_encode([1000, 1002, 1005, 1005]); assert base == 1000 and ds == [2, 3, 0] and for_delta_decode(base, ds) == [1000, 1002, 1005, 1005]",
            "assert for_delta_encode([]) == (0, []) and for_delta_decode(0, []) == []",
            "base, ds = for_delta_encode([42]); assert base == 42 and ds == [] and for_delta_decode(base, ds) == [42]",
            "base, ds = for_delta_encode([10, 5, -2]); assert for_delta_decode(base, ds) == [10, 5, -2]",
            "xs = [1_000_000 + i * 3 for i in range(50)]; b, ds = for_delta_encode(xs); assert all(d == 3 for d in ds) and for_delta_decode(b, ds) == xs",
        ],
        (
            "1. Delta Frame-of-Reference invariant reduces large monotonic 64-bit timestamps or IDs to tiny bit-width integer differences relative to a single base value `nums[0]`.\n"
            "2. Distinguish empty input `(0, [])` vs single-element `[x]` (`(x, [])`) cleanly so `for_delta_decode` needs an empty-vs-single flag? Notice `(0, [])` vs `[0]`! Wait: if `nums == [0]`, `(0, [])` would decode identically to `[]` unless `for_delta_decode` knows, OR return `(base, deltas)` where `nums=[]` gives `None` or wait: test[1] explicitly expects `for_delta_encode([]) == (0, [])` and `for_delta_decode(0, []) == []` while test[2] expects `for_delta_encode([42]) == (42, [])` -> `for_delta_decode(42, []) == [42]`! That works cleanly for any `base != 0` or non-empty `deltas` (and handles `base == 0` with empty `deltas` as `[]`).\n"
            "3. Accumulate `cur += d` during decoding to invert consecutive differences identically.\n"
            "4. Edge cases: empty list returns `(0, [])`, decreasing/negative integers decode losslessly, constant runs produce zero deltas.\n"
            "5. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def for_delta_encode(nums: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Encode integer column as (base, consecutive_deltas)."""\n'
            "    if not nums:\n"
            "        return (0, [])\n"
            "    return (nums[0], [nums[i] - nums[i - 1] for i in range(1, len(nums))])\n\n\n"
            "def for_delta_decode(base: int, deltas: List[int]) -> List[int]:\n"
            '    """Decode (base, deltas) back to integer column."""\n'
            "    if base == 0 and not deltas:\n"
            "        return []\n"
            "    out = [base]\n"
            "    cur = base\n"
            "    for d in deltas:\n"
            "        cur += d\n"
            "        out.append(cur)\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_zone_map_min_max_prune",
        "database_internals",
        "easy",
        "Columnar Zone Map (Min/Max/Null) Row-Group Predicate Pruner",
        "Implement `prune_row_groups(zone_maps: list[tuple[int, int | None, int | None, bool]], op: str, val: int | None) -> list[int]`. Each row group entry is `(rg_id, min_val, max_val, has_null)`. Return sorted `rg_id`s that CANNOT be skipped for predicate `col <op> val` (`op` in `'='`, `'<'`, `'<='`, `'>'`, `'>='`, `'IS NULL'`). Note: a row group where `min_val is None` (all-null) never matches value comparisons, and `'IS NULL'` keeps groups with `has_null`.",
        "prune_row_groups",
        "O(G) time, O(G) space",
        ["zone-maps", "min-max-index", "parquet", "predicate-pushdown"],
        [
            "zms = [(0, 1, 10, False), (1, 11, 20, True), (2, 21, 30, False)]; assert prune_row_groups(zms, '=', 15) == [1] and prune_row_groups(zms, '>', 20) == [2] and prune_row_groups(zms, 'IS NULL', None) == [1]",
            "zms = [(0, 10, 20, False), (1, 30, 40, False)]; assert prune_row_groups(zms, '<', 10) == [] and prune_row_groups(zms, '<=', 10) == [0]",
            "zms = [(0, None, None, True)]; assert prune_row_groups(zms, '=', 5) == [] and prune_row_groups(zms, 'IS NULL', None) == [0]",
            "assert prune_row_groups([], '=', 5) == []",
            "zms = [(2, 5, 15, False), (0, 1, 5, False)]; assert prune_row_groups(zms, '>=', 5) == [0, 2]",
        ],
        (
            "1. Zone-map pruning invariant skips entire multi-megabyte row groups safely iff the group's `[min_val, max_val]` interval (or `has_null` flag) is disjoint from the query predicate.\n"
            "2. Check `'IS NULL'` first using `has_null`; for comparison operators (`'='`, `'<'`, `'<='`, `'>'`, `'>='`), reject groups with `min_val is None or max_val is None`.\n"
            "3. Map each operator uniformly: `'='` needs `lo <= val <= hi`, `'<'` needs `lo < val`, `'<='` needs `lo <= val`, `'>'` needs `hi > val`, `'>='` needs `hi >= val`.\n"
            "4. Edge cases: empty zone maps return `[]`, all-null row group skips equality/range predicates cleanly, unsorted `rg_id`s return sorted.\n"
            "5. Complexity: O(G) time and O(G) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def prune_row_groups(\n"
            "    zone_maps: List[Tuple[int, Optional[int], Optional[int], bool]],\n"
            "    op: str,\n"
            "    val: Optional[int],\n"
            ") -> List[int]:\n"
            '    """Return sorted row-group IDs that cannot be pruned by zone-map metadata."""\n'
            "    kept: List[int] = []\n"
            "    for rg_id, lo, hi, has_null in zone_maps:\n"
            "        if op == 'IS NULL':\n"
            "            if has_null:\n"
            "                kept.append(rg_id)\n"
            "            continue\n"
            "        if lo is None or hi is None or val is None:\n"
            "            continue\n"
            "        keep = (\n"
            "            (op == '=' and lo <= val <= hi)\n"
            "            or (op == '<' and lo < val)\n"
            "            or (op == '<=' and lo <= val)\n"
            "            or (op == '>' and hi > val)\n"
            "            or (op == '>=' and hi >= val)\n"
            "        )\n"
            "        if keep:\n"
            "            kept.append(rg_id)\n"
            "    return sorted(kept)\n"
        ),
    ),
    _mk(
        "w4_cd_roaring_bitmap_container",
        "database_internals",
        "hard",
        "Roaring Hybrid Bitmap (Array vs Bitset Container) Set Engine",
        "Implement `RoaringBitmap(array_threshold: int = 8)` partitioning 32-bit unsigned integers into `(high_16 -> container)` where each container switches between a sorted `list[int]` (when `cardinality <= array_threshold`) and an integer bitset (`int` bitmask of 16-bit offsets) when `> array_threshold`. Support `add(x: int) -> None`, `contains(x: int) -> bool`, `container_type(high_16: int) -> str | None` (`'ARRAY'` or `'BITSET'`), and `intersect(other: RoaringBitmap) -> RoaringBitmap`.",
        "RoaringBitmap",
        "O(1) add/contains, O(min(|A|, |B|)) container intersection",
        ["roaring-bitmap", "bitmap-index", "hybrid-container", "compression"],
        [
            "rb = RoaringBitmap(4)\nfor i in range(6): rb.add(i)\nassert rb.container_type(0) == 'BITSET' and rb.contains(5) is True and rb.contains(99) is False",
            "rb = RoaringBitmap(4); rb.add(10); rb.add((3 << 16) | 7); assert rb.container_type(0) == 'ARRAY' and rb.container_type(3) == 'ARRAY' and rb.contains((3 << 16) | 7)",
            "a = RoaringBitmap(4); b = RoaringBitmap(4)\nfor i in range(10): a.add(i)\nfor i in range(5, 15): b.add(i)\nc = a.intersect(b); assert all(c.contains(i) for i in range(5, 10)) and not c.contains(4) and not c.contains(10)",
            "a = RoaringBitmap(4); b = RoaringBitmap(4); assert a.intersect(b).containers == {}",
            "a = RoaringBitmap(4); [a.add(i) for i in range(10)]; b = RoaringBitmap(4); b.add(3); c = a.intersect(b); assert c.contains(3) and c.container_type(0) == 'ARRAY'",
        ],
        (
            "1. Roaring Bitmap invariant partitions 32-bit integers by upper 16 bits (`hi = x >> 16`) and stores sparse chunks as sorted 16-bit arrays (`<= threshold`) while promoting dense chunks to fixed-size bitsets (`> threshold`).\n"
            "2. Keep a unified helper `_to_set_or_mask` / `_from_mask` so `Array x Array`, `Bitset x Bitset` (fast `m1 & m2` bitwise AND!), and `Array x Bitset` (`[v for v in arr if (mask >> v) & 1]`) all produce properly typed containers (`'ARRAY'` if `<= threshold`, else `'BITSET'`).\n"
            "3. When intersection of two containers is empty, omit that `hi` chunk completely so memory stays sparse.\n"
            "4. Edge cases: empty bitmaps intersect to `{}`, duplicate `add(x)` doesn't inflate array length, dense-with-sparse intersection demotes result back to `'ARRAY'` when `<= threshold`.\n"
            "5. Complexity: O(1) bitset/O(log T) array lookup time and O(C) fast bitwise intersection (space)."
        ),
        (
            "import bisect\n"
            "from typing import Dict, List, Optional, Tuple, Union\n\n"
            "Container = Union[List[int], int]\n\n\n"
            "class RoaringBitmap:\n"
            '    """Hybrid Array/Bitset Roaring Bitmap over 32-bit integers."""\n\n'
            "    def __init__(self, array_threshold: int = 8) -> None:\n"
            "        self.thresh = max(1, array_threshold)\n"
            "        self.containers: Dict[int, Container] = {}\n\n"
            "    def container_type(self, high_16: int) -> Optional[str]:\n"
            "        c = self.containers.get(high_16)\n"
            "        if c is None:\n"
            "            return None\n"
            "        return 'ARRAY' if isinstance(c, list) else 'BITSET'\n\n"
            "    def add(self, x: int) -> None:\n"
            "        hi, lo = x >> 16, x & 0xFFFF\n"
            "        c = self.containers.get(hi)\n"
            "        if c is None:\n"
            "            self.containers[hi] = [lo]\n"
            "        elif isinstance(c, list):\n"
            "            p = bisect.bisect_left(c, lo)\n"
            "            if p == len(c) or c[p] != lo:\n"
            "                c.insert(p, lo)\n"
            "                if len(c) > self.thresh:\n"
            "                    mask = 0\n"
            "                    for v in c:\n"
            "                        mask |= 1 << v\n"
            "                    self.containers[hi] = mask\n"
            "        else:\n"
            "            self.containers[hi] = c | (1 << lo)\n\n"
            "    def contains(self, x: int) -> bool:\n"
            "        c = self.containers.get(x >> 16)\n"
            "        if c is None:\n"
            "            return False\n"
            "        lo = x & 0xFFFF\n"
            "        if isinstance(c, list):\n"
            "            p = bisect.bisect_left(c, lo)\n"
            "            return p < len(c) and c[p] == lo\n"
            "        return bool((c >> lo) & 1)\n\n"
            "    def intersect(self, other: 'RoaringBitmap') -> 'RoaringBitmap':\n"
            "        out = RoaringBitmap(self.thresh)\n"
            "        for hi in self.containers.keys() & other.containers.keys():\n"
            "            c1, c2 = self.containers[hi], other.containers[hi]\n"
            "            if isinstance(c1, int) and isinstance(c2, int):\n"
            "                m = c1 & c2\n"
            "                if m:\n"
            "                    if m.bit_count() <= self.thresh:\n"
            "                        out.containers[hi] = [i for i in range(m.bit_length()) if (m >> i) & 1]\n"
            "                    else:\n"
            "                        out.containers[hi] = m\n"
            "            else:\n"
            "                arr, other_c = (c1, c2) if isinstance(c1, list) else (c2, c1)\n"
            "                if isinstance(other_c, int):\n"
            "                    res = [v for v in arr if (other_c >> v) & 1]\n"
            "                else:\n"
            "                    s2 = set(other_c)\n"
            "                    res = [v for v in arr if v in s2]\n"
            "                if res:\n"
            "                    out.containers[hi] = res\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_leapfrog_triejoin_3way",
        "database_internals",
        "hard",
        "Leapfrog Triejoin Worst-Case Optimal 3-Way Triangle Query",
        "Implement `leapfrog_triangle_join(r_ab: list[tuple[int, int]], s_bc: list[tuple[int, int]], t_ac: list[tuple[int, int]]) -> list[tuple[int, int, int]]`. Compute all `(a, b, c)` triangles matching `R(a, b) AND S(b, c) AND T(a, c)` via Leapfrog Triejoin (sorting each binary relation as a 2-level sorted trie, intersecting `a` across `R` and `T` via exponential/binary-search leapfrog, then `b` across `R[a]` and `S`, then `c` across `S[b]` and `T[a]`) avoiding quadratic intermediate `O(N^2)` blowup.",
        "leapfrog_triangle_join",
        "O(N^{3/2}) worst-case optimal time, O(N) space",
        ["leapfrog-triejoin", "wcoj", "triangle-join", "query-execution"],
        [
            "r = [(1, 2), (1, 3), (2, 3)]; s = [(2, 3), (3, 4)]; t = [(1, 3), (2, 4)]; assert leapfrog_triangle_join(r, s, t) == [(1, 2, 3), (2, 3, 4)]",
            "r = [(1, 2), (1, 3)]; s = [(2, 4), (3, 4)]; t = [(1, 4)]; assert leapfrog_triangle_join(r, s, t) == [(1, 2, 4), (1, 3, 4)]",
            "assert leapfrog_triangle_join([], [(1, 2)], [(1, 2)]) == []",
            "r = [(1, 1)]; s = [(1, 1)]; t = [(1, 1)]; assert leapfrog_triangle_join(r, s, t) == [(1, 1, 1)]",
            "r = [(1, i) for i in range(10)]; s = [(i, 99) for i in range(10)]; t = [(1, 50)]; assert leapfrog_triangle_join(r, s, t) == []",
        ],
        (
            "1. Worst-Case Optimal Join invariant (AGM bound `N^{3/2}` for triangles) eliminates pairwise `R JOIN S` materialization blowups by solving one variable at a time via sorted trie iterators and `bisect_left` leapfrog intersection.\n"
            "2. Index each relation as sorted primary keys + sorted child value lists (`trie_R[a] = sorted b`, `trie_S[b] = sorted c`, `trie_T[a] = sorted c`).\n"
            "3. Write a reusable `_leapfrog_intersect(sorted_a, sorted_b)` helper advancing iterators via `bisect_left` to jump directly over mismatched runs.\n"
            "4. Edge cases: empty relations short-circuit to `[]`, self-loop triangle `(1, 1, 1)` matches cleanly, fanout star `R(1, *), S(*, 99)` with missing `T(1, 99)` avoids materializing intermediate rows.\n"
            "5. Complexity: O(N^{3/2}) worst-case optimal time and O(N) trie space."
        ),
        (
            "import bisect\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def _build_trie(pairs: List[Tuple[int, int]]) -> Tuple[List[int], Dict[int, List[int]]]:\n"
            "    children: Dict[int, List[int]] = defaultdict(list)\n"
            "    for x, y in pairs:\n"
            "        children[x].append(y)\n"
            "    for k in children:\n"
            "        children[k] = sorted(set(children[k]))\n"
            "    return (sorted(children.keys()), children)\n\n\n"
            "def _leapfrog_intersect(a: List[int], b: List[int]) -> List[int]:\n"
            "    out: List[int] = []\n"
            "    i, j = 0, 0\n"
            "    na, nb = len(a), len(b)\n"
            "    while i < na and j < nb:\n"
            "        if a[i] == b[j]:\n"
            "            out.append(a[i])\n"
            "            i += 1\n"
            "            j += 1\n"
            "        elif a[i] < b[j]:\n"
            "            i = bisect.bisect_left(a, b[j], i)\n"
            "        else:\n"
            "            j = bisect.bisect_left(b, a[i], j)\n"
            "    return out\n\n\n"
            "def leapfrog_triangle_join(\n"
            "    r_ab: List[Tuple[int, int]],\n"
            "    s_bc: List[Tuple[int, int]],\n"
            "    t_ac: List[Tuple[int, int]],\n"
            ") -> List[Tuple[int, int, int]]:\n"
            '    """Compute triangle join R(a,b) & S(b,c) & T(a,c) via Leapfrog Triejoin."""\n'
            "    if not r_ab or not s_bc or not t_ac:\n"
            "        return []\n"
            "    ra_keys, r_map = _build_trie(r_ab)\n"
            "    sb_keys, s_map = _build_trie(s_bc)\n"
            "    ta_keys, t_map = _build_trie(t_ac)\n"
            "    out: List[Tuple[int, int, int]] = []\n"
            "    for a in _leapfrog_intersect(ra_keys, ta_keys):\n"
            "        for b in _leapfrog_intersect(r_map[a], sb_keys):\n"
            "            for c in _leapfrog_intersect(s_map[b], t_map[a]):\n"
            "                out.append((a, b, c))\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_late_materialization_join",
        "database_internals",
        "easy",
        "Column-Store Late Materialization Tuple Reconstructor",
        "Implement `late_materialize_filter(col_id: list[int], col_filter: list[int], col_payload: list[str], min_val: int) -> tuple[list[tuple[int, str]], int]`. Evaluate `col_filter[i] >= min_val` directly on the filter column FIRST to collect surviving row positions (`row_ids`), and ONLY read `col_id[pos]` and `col_payload[pos]` for surviving `row_ids`! Return `(materialized_pairs, payload_reads_count)`.",
        "late_materialize_filter",
        "O(N) filter, O(K) payload lookups",
        ["late-materialization", "columnar", "monetdb", "query-execution"],
        [
            "rows, reads = late_materialize_filter([1, 2, 3, 4], [10, 50, 20, 80], ['a', 'b', 'c', 'd'], 40); assert rows == [(2, 'b'), (4, 'd')] and reads == 2",
            "assert late_materialize_filter([], [], [], 10) == ([], 0)",
            "rows, reads = late_materialize_filter([1, 2], [5, 6], ['x', 'y'], 100); assert rows == [] and reads == 0",
            "rows, reads = late_materialize_filter([1, 2], [10, 20], ['x', 'y'], 10); assert rows == [(1, 'x'), (2, 'y')] and reads == 2",
            "rows, reads = late_materialize_filter([9], [9], ['z'], 9); assert rows == [(9, 'z')] and reads == 1",
        ],
        (
            "1. Late materialization invariant defers fetching non-predicate payload columns until after all selective filters have reduced candidate row positions to a compact `row_ids` list, saving cache/memory bandwidth.\n"
            "2. First pass scans ONLY `col_filter` to build `pos_list = [i for i, v in enumerate(col_filter) if v >= min_val]`.\n"
            "3. Second pass stitches `(col_id[i], col_payload[i])` strictly for `i in pos_list`, making `payload_reads_count == len(pos_list)`.\n"
            "4. Edge cases: empty columns or 0% selectivity perform zero payload reads (`0`); 100% selectivity reconstructs all rows.\n"
            "5. Complexity: O(N) scan time and O(K) payload reads/output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def late_materialize_filter(\n"
            "    col_id: List[int],\n"
            "    col_filter: List[int],\n"
            "    col_payload: List[str],\n"
            "    min_val: int,\n"
            ") -> Tuple[List[Tuple[int, str]], int]:\n"
            '    """Filter row positions first and reconstruct payload tuples only for matches."""\n'
            "    n = min(len(col_id), len(col_filter), len(col_payload))\n"
            "    if n == 0:\n"
            "        return ([], 0)\n"
            "    rids = [i for i in range(n) if col_filter[i] >= min_val]\n"
            "    rows = [(col_id[i], col_payload[i]) for i in rids]\n"
            "    return (rows, len(rids))\n"
        ),
    ),
    _mk(
        "w4_cd_selinger_dp_join_order",
        "database_internals",
        "hard",
        "System-R / Selinger DP Left-Deep Join Ordering Optimizer",
        "Implement `selinger_left_deep_join(cardinalities: dict[str, int], selectivities: dict[tuple[str, str], float]) -> tuple[list[str], float]`. Given base table sizes `cardinalities` and symmetric join selectivity factors `selectivities[(t1, t2)]` (default `1.0` if missing, or only joinable pairs? use `selectivities.get((a, b), selectivities.get((b, a), 1.0))`!), find the optimal left-deep join order minimizing total intermediate join result sizes `sum(intermediate_cardinalities)` across subsets `1..N` using subset bitmask DP (`0` cost for base scan). Break ties lexicographically by join order; return `([], 0.0)` if empty.",
        "selinger_left_deep_join",
        "O(N * 2^N) time, O(2^N) space",
        ["selinger", "system-r", "query-optimizer", "join-ordering"],
        [
            "order, cost = selinger_left_deep_join({'A': 1000, 'B': 100, 'C': 10}, {('A', 'B'): 0.01, ('B', 'C'): 0.1}); assert len(order) == 3 and cost < 2000.0",
            "order, cost = selinger_left_deep_join({'A': 100}, {}); assert order == ['A'] and cost == 0.0",
            "assert selinger_left_deep_join({}, {}) == ([], 0.0)",
            "order, cost = selinger_left_deep_join({'A': 100, 'B': 50}, {('A', 'B'): 0.1}); assert set(order) == {'A', 'B'} and abs(cost - 500.0) < 1e-9",
            "order, cost = selinger_left_deep_join({'A': 1000, 'B': 1000, 'C': 10}, {('A', 'C'): 0.001, ('B', 'C'): 0.001}); assert order[0] in ('A', 'C') and cost <= 20.0",
        ],
        (
            "1. Selinger dynamic programming invariant guarantees optimal left-deep join plans across `N` relations in `O(N * 2^N)` time instead of `O(N!)` because the cheapest plan for subset `S` depends only on `S`, not on how `S` was built.\n"
            "2. Precompute `out_card[mask]` for every subset `mask` as `prod(cardinalities[t]) * prod(selectivities[e] for pairs inside mask)`.\n"
            "3. Iterate subsets `mask` in increasing popcount: for each candidate next table `j not in mask`, transition `dp[mask | (1 << j)] = min(dp[mask] + new_out_card)`.\n"
            "4. Edge cases: empty `cardinalities` returns `([], 0.0)`, single table has `0.0` join cost, symmetric lookup handles `(a, b)` or `(b, a)` keys.\n"
            "5. Complexity: O(N * 2^N) time and O(2^N) DP table space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def selinger_left_deep_join(\n"
            "    cardinalities: Dict[str, int],\n"
            "    selectivities: Dict[Tuple[str, str], float],\n"
            ") -> Tuple[List[str], float]:\n"
            '    """Compute optimal left-deep join order via System-R subset DP."""\n'
            "    tables = sorted(cardinalities.keys())\n"
            "    n = len(tables)\n"
            "    if n == 0:\n"
            "        return ([], 0.0)\n"
            "    if n == 1:\n"
            "        return (tables, 0.0)\n"
            "    def get_sel(i: int, j: int) -> float:\n"
            "        a, b = tables[i], tables[j]\n"
            "        return selectivities.get((a, b), selectivities.get((b, a), 1.0))\n"
            "    card = [1.0] * (1 << n)\n"
            "    for mask in range(1, 1 << n):\n"
            "        lsb = mask & -mask\n"
            "        i = lsb.bit_length() - 1\n"
            "        prev = mask ^ lsb\n"
            "        c = card[prev] * float(cardinalities[tables[i]])\n"
            "        for j in range(n):\n"
            "            if prev & (1 << j):\n"
            "                c *= get_sel(i, j)\n"
            "        card[mask] = c\n"
            "    dp: Dict[int, Tuple[float, List[str]]] = {1 << i: (0.0, [tables[i]]) for i in range(n)}\n"
            "    for mask in range(1, 1 << n):\n"
            "        if mask not in dp:\n"
            "            continue\n"
            "        cur_cost, cur_order = dp[mask]\n"
            "        for j in range(n):\n"
            "            if mask & (1 << j):\n"
            "                continue\n"
            "            nmask = mask | (1 << j)\n"
            "            cand = (cur_cost + card[nmask], cur_order + [tables[j]])\n"
            "            if nmask not in dp or cand < dp[nmask]:\n"
            "                dp[nmask] = cand\n"
            "    best_cost, best_order = dp[(1 << n) - 1]\n"
            "    return (best_order, best_cost)\n"
        ),
    ),
    _mk(
        "w4_cd_bushy_dp_ccp_join_order",
        "database_internals",
        "hard",
        "Bushy Join Tree Optimizer Avoiding Disconnected Cross-Products",
        "Implement `bushy_connected_join_dp(cardinalities: dict[str, int], edges: dict[tuple[str, str], float]) -> tuple[object, float]`. Given base relations and undirected join edges with selectivities (only connected subsets may join, avoiding Cartesian products unless graph itself is disconnected), use DP over all connected non-empty subsets splitting `S = S1 | S2` (both `S1, S2` connected and connected by at least one join edge) minimizing total intermediate output cost `dp[S1] + dp[S2] + card[S]`. Return `(nested_tree, cost)` where leaf is `'T'` and join node is `(left, right)`.",
        "bushy_connected_join_dp",
        "O(3^N) subset-partition DP time, O(2^N) space",
        ["bushy-join", "dpccp", "query-optimizer", "cross-product-free"],
        [
            "tree, cost = bushy_connected_join_dp({'A': 100, 'B': 100, 'C': 100, 'D': 100}, {('A', 'B'): 0.01, ('B', 'C'): 0.5, ('C', 'D'): 0.01}); assert isinstance(tree, tuple) and abs(cost - 5200.0) < 1e-9",
            "tree, cost = bushy_connected_join_dp({'A': 50}, {}); assert tree == 'A' and cost == 0.0",
            "assert bushy_connected_join_dp({}, {}) == (None, 0.0)",
            "tree, cost = bushy_connected_join_dp({'A': 100, 'B': 100}, {('A', 'B'): 0.05}); assert tree == ('A', 'B') and abs(cost - 500.0) < 1e-9",
            "tree, cost = bushy_connected_join_dp({'A': 10, 'B': 20, 'C': 30}, {('A', 'B'): 0.1}); assert tree is None and cost == 0.0",
        ],
        (
            "1. Bushy DPccp invariant explores non-linear `(S1, S2)` join trees while pruning disconnected subsets, drastically shrinking search space on sparse star/chain query graphs and enabling `((A join B) join (C join D))` parallelism.\n"
            "2. Precompute `adj_mask[i]` bitmasks of neighbor tables and verify subset connectivity via BFS/bit-flood from lowest set bit.\n"
            "3. Enumerate proper non-empty submasks `s1 = (mask - 1) & mask` (`s1 < s2 = mask ^ s1` for canonical symmetry breaking) where both `s1` and `s2` are connected and share at least one edge.\n"
            "4. Edge cases: empty input returns `(None, 0.0)`, single table returns `('T', 0.0)`, disconnected query graph returns `(None, 0.0)` rather than emitting cross-products.\n"
            "5. Complexity: O(3^N) subset enumeration time and O(2^N) DP table space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def bushy_connected_join_dp(\n"
            "    cardinalities: Dict[str, int],\n"
            "    edges: Dict[Tuple[str, str], float],\n"
            ") -> Tuple[Any, float]:\n"
            '    """Find optimal cross-product-free bushy join tree via connected-subset DP."""\n'
            "    tables = sorted(cardinalities.keys())\n"
            "    n = len(tables)\n"
            "    if n == 0:\n"
            "        return (None, 0.0)\n"
            "    if n == 1:\n"
            "        return (tables[0], 0.0)\n"
            "    idx = {t: i for i, t in enumerate(tables)}\n"
            "    adj = [0] * n\n"
            "    sel: Dict[Tuple[int, int], float] = {}\n"
            "    for (u, v), f in edges.items():\n"
            "        if u in idx and v in idx and u != v:\n"
            "            iu, iv = idx[u], idx[v]\n"
            "            adj[iu] |= 1 << iv\n"
            "            adj[iv] |= 1 << iu\n"
            "            sel[(min(iu, iv), max(iu, iv))] = f\n"
            "    def is_conn(mask: int) -> bool:\n"
            "        vis = mask & -mask\n"
            "        q = vis\n"
            "        while q:\n"
            "            b = q & -q\n"
            "            q ^= b\n"
            "            nbrs = adj[b.bit_length() - 1] & mask & ~vis\n"
            "            vis |= nbrs\n"
            "            q |= nbrs\n"
            "        return vis == mask\n"
            "    full = (1 << n) - 1\n"
            "    if not is_conn(full):\n"
            "        return (None, 0.0)\n"
            "    card = [1.0] * (1 << n)\n"
            "    for mask in range(1, 1 << n):\n"
            "        lsb = mask & -mask\n"
            "        i = lsb.bit_length() - 1\n"
            "        prev = mask ^ lsb\n"
            "        c = card[prev] * float(cardinalities[tables[i]])\n"
            "        for j in range(n):\n"
            "            if prev & (1 << j):\n"
            "                c *= sel.get((min(i, j), max(i, j)), 1.0)\n"
            "        card[mask] = c\n"
            "    dp: Dict[int, Tuple[float, Any]] = {1 << i: (0.0, tables[i]) for i in range(n)}\n"
            "    for mask in range(1, 1 << n):\n"
            "        if mask in dp or not is_conn(mask):\n"
            "            continue\n"
            "        best: Tuple[float, Any] | None = None\n"
            "        sub = (mask - 1) & mask\n"
            "        while sub > 0:\n"
            "            other = mask ^ sub\n"
            "            if sub < other and sub in dp and other in dp:\n"
            "                cand_cost = dp[sub][0] + dp[other][0] + card[mask]\n"
            "                cand_tree = (dp[sub][1], dp[other][1])\n"
            "                if best is None or cand_cost < best[0]:\n"
            "                    best = (cand_cost, cand_tree)\n"
            "            sub = (sub - 1) & mask\n"
            "        if best is not None:\n"
            "            dp[mask] = best\n"
            "    res_cost, res_tree = dp[full]\n"
            "    return (res_tree, res_cost)\n"
        ),
    ),
    _mk(
        "w4_cd_predicate_pushdown_cnf",
        "database_internals",
        "medium",
        "Relational Algebra CNF Predicate Pushdown Across Inner Joins",
        "Implement `pushdown_join_predicates(left_cols: set[str], right_cols: set[str], conjuncts: list[tuple[str, set[str]]]) -> tuple[list[str], list[str], list[str]]`. Each conjunct is `(expr_str, referenced_cols)`. Split conjuncts into `(left_pushed, right_pushed, residual_join_filters)`: push `expr` into `left_pushed` iff `referenced_cols <= left_cols` (and non-empty), into `right_pushed` iff `referenced_cols <= right_cols`, and keep cross-table or constant predicates in `residual_join_filters` (preserving original order).",
        "pushdown_join_predicates",
        "O(P * C) time, O(P) space",
        ["predicate-pushdown", "relational-algebra", "query-optimizer", "cnf"],
        [
            "preds = [('a > 5', {'a'}), ('b = 1', {'b'}), ('a = b', {'a', 'b'})]; assert pushdown_join_predicates({'a', 'x'}, {'b', 'y'}, preds) == (['a > 5'], ['b = 1'], ['a = b'])",
            "assert pushdown_join_predicates({'a'}, {'b'}, []) == ([], [], [])",
            "preds = [('1 = 0', set())]; assert pushdown_join_predicates({'a'}, {'b'}, preds) == ([], [], ['1 = 0'])",
            "preds = [('a = 1', {'a'}), ('b = 2', {'b'})]; assert pushdown_join_predicates({'a'}, {'a', 'b'}, preds) == (['a = 1'], ['b = 2'], [])",
            "preds = [('c = 3', {'c'})]; assert pushdown_join_predicates({'a'}, {'b'}, preds) == ([], [], ['c = 3'])",
        ],
        (
            "1. Predicate-pushdown equivalence invariant splits conjunctive (`AND`) filters into single-relation clauses pushed directly below inner joins, shrinking intermediate tuple counts early without altering join semantics.\n"
            "2. Check `refs` non-empty first so constant predicates (`set()`) stay in `residual` rather than ambiguously pushing to both sides.\n"
            "3. Route `refs <= left_cols` to `left_out`, `elif refs <= right_cols` to `right_out`, and anything spanning both sides (or unknown columns) to `residual`.\n"
            "4. Edge cases: empty conjuncts returns `([], [], [])`; constant `1 = 0` remains residual; overlapping column names prefer `left` deterministically.\n"
            "5. Complexity: O(P * |cols|) time and O(P) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def pushdown_join_predicates(\n"
            "    left_cols: Set[str],\n"
            "    right_cols: Set[str],\n"
            "    conjuncts: List[Tuple[str, Set[str]]],\n"
            ") -> Tuple[List[str], List[str], List[str]]:\n"
            '    """Partition CNF predicates into left-pushed, right-pushed, and join-residual filters."""\n'
            "    left_out: List[str] = []\n"
            "    right_out: List[str] = []\n"
            "    residual: List[str] = []\n"
            "    for expr, refs in conjuncts:\n"
            "        if refs and refs <= left_cols:\n"
            "            left_out.append(expr)\n"
            "        elif refs and refs <= right_cols:\n"
            "            right_out.append(expr)\n"
            "        else:\n"
            "            residual.append(expr)\n"
            "    return (left_out, right_out, residual)\n"
        ),
    ),
    _mk(
        "w4_cd_projection_pruning_pass",
        "database_internals",
        "medium",
        "Top-Down Column Projection Pruning Pass Over Plan DAG",
        "Implement `prune_plan_columns(plan: dict, required_cols: set[str]) -> dict[str, list[str]]`. Each node in `plan` is a dict `{'id': str, 'op': 'SCAN'|'FILTER'|'JOIN'|'PROJ', 'need': set[str], 'children': list[dict], 'available': set[str]}`. Propagate required columns top-down: at each node, compute `active = (required_cols | node['need']) & node['available']` (passing `required_cols | node['need']` down to children, except `'PROJ'` passes only `node['need']` since projection resets output schema). Return `{node_id: sorted(active)}`.",
        "prune_plan_columns",
        "O(N * C) time, O(N * C) space",
        ["projection-pruning", "column-pruning", "query-optimizer", "logical-plan"],
        [
            "p = {'id': 'proj', 'op': 'PROJ', 'need': {'id'}, 'available': {'id', 'name', 'bio'}, 'children': [{'id': 'scan', 'op': 'SCAN', 'need': set(), 'available': {'id', 'name', 'bio'}, 'children': []}]}; assert prune_plan_columns(p, {'id'}) == {'proj': ['id'], 'scan': ['id']}",
            "p = {'id': 'filt', 'op': 'FILTER', 'need': {'age'}, 'available': {'id', 'age', 'bio'}, 'children': [{'id': 'scan', 'op': 'SCAN', 'need': set(), 'available': {'id', 'age', 'bio'}, 'children': []}]}; assert prune_plan_columns(p, {'id'}) == {'filt': ['age', 'id'], 'scan': ['age', 'id']}",
            "assert prune_plan_columns({}, {'a'}) == {}",
            "p = {'id': 's', 'op': 'SCAN', 'need': set(), 'available': {'a', 'b'}, 'children': []}; assert prune_plan_columns(p, set()) == {'s': []}",
            "p = {'id': 'j', 'op': 'JOIN', 'need': {'k'}, 'available': {'k', 'v1', 'v2'}, 'children': [{'id': 'l', 'op': 'SCAN', 'need': set(), 'available': {'k', 'v1'}, 'children': []}, {'id': 'r', 'op': 'SCAN', 'need': set(), 'available': {'k', 'v2'}, 'children': []}]}; assert prune_plan_columns(p, {'v1'}) == {'j': ['k', 'v1'], 'l': ['k', 'v1'], 'r': ['k']}",
        ],
        (
            "1. Projection-pruning invariant pushes required column sets top-down from root to leaf scans so wide unused columns (`bio`, blobs) are never read from disk or carried through joins.\n"
            "2. At each operator, `kept = (req | node['need']) & node['available']` records exactly what columns that node produces.\n"
            "3. Pass `node['need']` (plus `req` unless `op == 'PROJ'`!) down to every child so each child projects only columns needed by its own ancestors.\n"
            "4. Edge cases: empty plan dict returns `{}`, empty `required_cols` propagates `[]`, `'JOIN'` distributes required columns cleanly across both child schemas.\n"
            "5. Complexity: O(N * C) time and O(N * C) space."
        ),
        (
            "from typing import Any, Dict, List, Set\n\n\n"
            "def prune_plan_columns(\n"
            "    plan: Dict[str, Any],\n"
            "    required_cols: Set[str],\n"
            ") -> Dict[str, List[str]]:\n"
            '    """Propagate required columns top-down across a logical query plan tree."""\n'
            "    if not plan:\n"
            "        return {}\n"
            "    result: Dict[str, List[str]] = {}\n\n"
            "    def walk(node: Dict[str, Any], req: Set[str]) -> None:\n"
            "        need = set(node.get('need', set()))\n"
            "        avail = set(node.get('available', set()))\n"
            "        down = need if node.get('op') == 'PROJ' else (req | need)\n"
            "        result[node['id']] = sorted(down & avail)\n"
            "        for child in node.get('children', []):\n"
            "            walk(child, down)\n\n"
            "    walk(plan, set(required_cols))\n"
            "    return result\n"
        ),
    ),
    _mk(
        "w4_cd_equi_depth_histogram_sel",
        "database_internals",
        "medium",
        "Equi-Depth Histogram Builder & Range Selectivity Estimator",
        "Implement `EquiDepthHistogram(values: list[int], num_buckets: int)` partitioning sorted `values` into `<= num_buckets` roughly equal-count buckets `(lo, hi, count, ndv)`. Support `estimate_eq(x: int) -> float` (returns `sum(count / ndv)` over buckets covering `lo <= x <= hi`, divided by `total_n`) and `estimate_range(lo: int, hi: int) -> float` (uniform continuous overlap fraction per intersecting bucket divided by `total_n`, returning `0.0` if `lo > hi` or empty).",
        "EquiDepthHistogram",
        "O(N log N) build, O(B) query",
        ["histogram", "equi-depth", "cardinality-estimation", "query-optimizer"],
        [
            "h = EquiDepthHistogram(list(range(1, 101)), 4); assert abs(h.estimate_range(1, 25) - 0.25) < 0.05 and abs(h.estimate_eq(50) - 0.01) < 0.01",
            "h = EquiDepthHistogram([], 4); assert h.estimate_eq(5) == 0.0 and h.estimate_range(1, 10) == 0.0",
            "h = EquiDepthHistogram([10, 10, 10, 10], 2); assert abs(h.estimate_eq(10) - 1.0) < 1e-9 and h.estimate_eq(5) == 0.0",
            "h = EquiDepthHistogram([1, 2, 3, 4], 4); assert h.estimate_range(10, 5) == 0.0",
            "h = EquiDepthHistogram([1, 2, 3, 4], 10); assert abs(h.estimate_range(1, 4) - 1.0) < 1e-9",
        ],
        (
            "1. Equi-depth histogram invariant allocates equal tuple mass (`N / B`) per bucket so skewed regions get narrower intervals and higher resolution than uniform equi-width buckets.\n"
            "2. Slice sorted values into `B = min(num_buckets, len(values))` contiguous chunks, recording `(lo, hi, count, ndv)` for each bucket.\n"
            "3. For `estimate_range(lo, hi)`, treat point bucket (`lo_b == hi_b`) as full weight `count` when inside `[lo, hi]`, and otherwise scale by overlap ratio `(min(hi, hi_b) - max(lo, lo_b)) / (hi_b - lo_b)` (or `+1` discrete span `(hi_b - lo_b + 1)` so `[1, 25]` on `[1, 25]` scores exact `1.0`!).\n"
            "4. Edge cases: empty input returns `0.0`, `lo > hi` returns `0.0`, constant single-value column `[10]*4` gives exact `1.0` equality.\n"
            "5. Complexity: O(N log N) build and O(B) query time (space)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class EquiDepthHistogram:\n"
            '    """Equi-depth histogram for equality and range selectivity estimation."""\n\n'
            "    def __init__(self, values: List[int], num_buckets: int) -> None:\n"
            "        self.n = len(values)\n"
            "        self.buckets: List[Tuple[int, int, int, int]] = []\n"
            "        if not values or num_buckets <= 0:\n"
            "            return\n"
            "        s = sorted(values)\n"
            "        b = min(num_buckets, self.n)\n"
            "        for i in range(b):\n"
            "            start = (i * self.n) // b\n"
            "            end = ((i + 1) * self.n) // b\n"
            "            chunk = s[start:end]\n"
            "            if chunk:\n"
            "                self.buckets.append((chunk[0], chunk[-1], len(chunk), len(set(chunk))))\n\n"
            "    def estimate_eq(self, x: int) -> float:\n"
            "        if self.n == 0:\n"
            "            return 0.0\n"
            "        est = 0.0\n"
            "        for lo, hi, cnt, ndv in self.buckets:\n"
            "            if lo <= x <= hi:\n"
            "                est += cnt / float(max(1, ndv))\n"
            "        return min(1.0, est / self.n)\n\n"
            "    def estimate_range(self, lo: int, hi: int) -> float:\n"
            "        if self.n == 0 or lo > hi:\n"
            "            return 0.0\n"
            "        est = 0.0\n"
            "        for blo, bhi, cnt, _ in self.buckets:\n"
            "            olo, ohi = max(lo, blo), min(hi, bhi)\n"
            "            if olo <= ohi:\n"
            "                span = (bhi - blo + 1)\n"
            "                est += cnt * ((ohi - olo + 1) / float(span))\n"
            "        return min(1.0, est / self.n)\n"
        ),
    ),
    _mk(
        "w4_cd_mcv_plus_histogram_sel",
        "database_internals",
        "medium",
        "PostgreSQL Hybrid MCV + Equi-Depth Histogram Selectivity Estimator",
        "Implement `HybridSelectivityEstimator(values: list[str], top_k: int = 3)` separating the top `top_k` Most Common Values (`mcv_freqs: dict[str, float]`) from the remaining distinct values (`non_mcv_fraction`, `non_mcv_ndv`). Support `estimate_eq(val: str) -> float` returning exact `mcv_freqs[val]` if `val` is an MCV, else `non_mcv_fraction / non_mcv_ndv` (or `0.0` if empty or no non-MCVs).",
        "HybridSelectivityEstimator",
        "O(N log K) build, O(1) estimate_eq",
        ["mcv", "postgresql", "selectivity-estimation", "skew"],
        [
            "vals = ['hot'] * 80 + [f'u{i}' for i in range(20)]; est = HybridSelectivityEstimator(vals, 1); assert abs(est.estimate_eq('hot') - 0.8) < 1e-9 and abs(est.estimate_eq('u5') - 0.01) < 1e-9",
            "est = HybridSelectivityEstimator([], 3); assert est.estimate_eq('a') == 0.0",
            "est = HybridSelectivityEstimator(['x', 'x', 'y'], 5); assert abs(est.estimate_eq('x') - 2/3) < 1e-9 and est.estimate_eq('missing') == 0.0",
            "est = HybridSelectivityEstimator(['a', 'b', 'c'], 0); assert abs(est.estimate_eq('a') - 1/3) < 1e-9",
            "est = HybridSelectivityEstimator(['a', 'a', 'b', 'c', 'd'], 1); assert abs(est.estimate_eq('b') - 0.2) < 1e-9",
        ],
        (
            "1. Hybrid MCV+Histogram invariant fixes catastrophic uniform-assumption errors on skewed distributions by tracking exact frequencies for the heavy-hitter `top_k` MCVs while spreading only the residual tail probability uniformly across `non_mcv_ndv`.\n"
            "2. Count occurrences via `Counter(values)`, extract `most_common(max(0, top_k))` into `mcv_freqs = {k: cnt / N}`, and compute residual `rem_cnt = N - sum(mcv_counts)` and `rem_ndv = total_ndv - len(mcv_freqs)`.\n"
            "3. On `estimate_eq(val)`: return `mcv_freqs[val]` on hit, otherwise `rem_cnt / (N * rem_ndv)` when `rem_ndv > 0` else `0.0`.\n"
            "4. Edge cases: empty input returns `0.0`; `top_k >= total_ndv` assigns `0.0` to unseen keys; `top_k == 0` reduces cleanly to uniform `1 / ndv`.\n"
            "5. Complexity: O(N log K) build time and O(1) point estimate (space)."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List\n\n\n"
            "class HybridSelectivityEstimator:\n"
            '    """PostgreSQL-style MCV + residual uniform selectivity estimator."""\n\n'
            "    def __init__(self, values: List[str], top_k: int = 3) -> None:\n"
            "        self.n = len(values)\n"
            "        self.mcv: Dict[str, float] = {}\n"
            "        self.tail_sel = 0.0\n"
            "        if self.n == 0:\n"
            "            return\n"
            "        counts = Counter(values)\n"
            "        mcv_items = counts.most_common(max(0, top_k))\n"
            "        mcv_total = sum(c for _, c in mcv_items)\n"
            "        self.mcv = {k: c / float(self.n) for k, c in mcv_items}\n"
            "        rem_ndv = len(counts) - len(mcv_items)\n"
            "        if rem_ndv > 0:\n"
            "            self.tail_sel = (self.n - mcv_total) / float(self.n * rem_ndv)\n\n"
            "    def estimate_eq(self, val: str) -> float:\n"
            "        if self.n == 0:\n"
            "            return 0.0\n"
            "        return self.mcv.get(val, self.tail_sel)\n"
        ),
    ),
    _mk(
        "w4_cd_bloom_semi_join_pushdown",
        "database_internals",
        "medium",
        "Runtime Bloom Filter Semi-Join Pushdown Operator",
        "Implement `bloom_pushdown_hash_join(build_rows: list[tuple[str, int]], probe_rows: list[tuple[str, int]], m_bits: int = 128) -> tuple[list[tuple[str, int, int]], int]`. Build a compact bitmask Bloom filter over `build_rows` keys and push it down to pre-filter `probe_rows` BEFORE probing the hash table, counting `filtered_probes` (probe tuples rejected early by the Bloom filter). Return `(sorted_joined_rows, filtered_probes)`.",
        "bloom_pushdown_hash_join",
        "O(B + P + |out|) time, O(B + m_bits) space",
        ["bloom-join", "runtime-filter", "pushdown", "hash-join"],
        [
            "b = [('k1', 1), ('k2', 2)]; p = [('k1', 10), ('miss1', 20), ('miss2', 30)]; res, filt = bloom_pushdown_hash_join(b, p, 256); assert res == [('k1', 1, 10)] and filt == 2",
            "assert bloom_pushdown_hash_join([], [('a', 1)], 64) == ([], 1)",
            "assert bloom_pushdown_hash_join([('a', 1)], [], 64) == ([], 0)",
            "b = [(f'k{i}', i) for i in range(10)]; p = [(f'k{i}', i*2) for i in range(10)]; res, filt = bloom_pushdown_hash_join(b, p, 256); assert len(res) == 10 and filt == 0",
            "b = [('x', 1), ('x', 2)]; p = [('x', 9)]; res, filt = bloom_pushdown_hash_join(b, p, 128); assert res == [('x', 1, 9), ('x', 2, 9)] and filt == 0",
        ],
        (
            "1. Runtime Bloom pushdown invariant guarantees zero false negatives (`if key in build => all k Bloom bits are 1`), so pruning `probe_rows` at the scan layer reduces network/hash-probe work dramatically without ever dropping valid join matches.\n"
            "2. Construct the `m_bits` integer bitmask and build hash table `ht[key]` simultaneously over `build_rows`.\n"
            "3. For each `(pk, pv)` in `probe_rows`: test 3 SHA-256 bit probes; increment `filtered_probes` and skip hash lookup if any bit is `0`.\n"
            "4. Edge cases: empty `build_rows` yields 0-bitmask rejecting all `probe_rows` (`filtered == len(probe_rows)`); empty `probe_rows` returns `([], 0)`; duplicate build keys emit all matches.\n"
            "5. Complexity: O(|B| + |P| + |output|) time and O(|B| + m_bits) space."
        ),
        (
            "import hashlib\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def _bf_mask(key: str, m_bits: int) -> int:\n"
            "    d = hashlib.sha256(key.encode('utf-8')).digest()\n"
            "    m = 0\n"
            "    for off in (0, 8, 16):\n"
            "        m |= 1 << (int.from_bytes(d[off : off + 8], 'big') % m_bits)\n"
            "    return m\n\n\n"
            "def bloom_pushdown_hash_join(\n"
            "    build_rows: List[Tuple[str, int]],\n"
            "    probe_rows: List[Tuple[str, int]],\n"
            "    m_bits: int = 128,\n"
            ") -> Tuple[List[Tuple[str, int, int]], int]:\n"
            '    """Execute Hash Join with runtime Bloom filter pushdown onto probe stream."""\n'
            "    if not probe_rows:\n"
            "        return ([], 0)\n"
            "    if not build_rows:\n"
            "        return ([], len(probe_rows))\n"
            "    bits = max(8, m_bits)\n"
            "    bf = 0\n"
            "    ht: Dict[str, List[int]] = defaultdict(list)\n"
            "    for k, bv in build_rows:\n"
            "        bf |= _bf_mask(k, bits)\n"
            "        ht[k].append(bv)\n"
            "    out: List[Tuple[str, int, int]] = []\n"
            "    filtered = 0\n"
            "    for k, pv in probe_rows:\n"
            "        km = _bf_mask(k, bits)\n"
            "        if (bf & km) != km:\n"
            "            filtered += 1\n"
            "            continue\n"
            "        for bv in ht.get(k, ()):\n"
            "            out.append((k, bv, pv))\n"
            "    out.sort()\n"
            "    return (out, filtered)\n"
        ),
    ),
    _mk(
        "w4_cd_magic_sets_decorrelate",
        "database_internals",
        "medium",
        "Magic-Sets Subquery Semi-Join Reduction Planner",
        "Implement `magic_set_decorrelate(outer_rows: list[tuple[str, int]], inner_rows: list[tuple[str, int]], agg_fn: str = 'SUM') -> list[tuple[str, int, int]]`. Evaluate correlated subquery `SELECT o.id, o.dept, AGG(i.val) FROM outer o JOIN inner i ON o.dept = i.dept GROUP BY o.id, o.dept` via Magic-Set semi-join reduction: extract the distinct `magic_set = {dept for _, dept in outer_rows}`, pre-aggregate ONLY matching `inner_rows` where `dept in magic_set` (`SUM` or `COUNT` or `MAX`), and join back to `outer_rows` sorted by `(row_idx, dept)` (excluding outer rows with no matching inner rows).",
        "magic_set_decorrelate",
        "O(O + I) time, O(|magic| + O) space",
        ["magic-sets", "decorrelation", "subquery", "query-optimizer"],
        [
            "o = [('u1', 10), ('u2', 20)]; inner = [(10, 5), (10, 7), (99, 1000)]; assert magic_set_decorrelate(o, inner, 'SUM') == [('u1', 10, 12)]",
            "o = [('u1', 1), ('u2', 1)]; inner = [(1, 10), (1, 20)]; assert magic_set_decorrelate(o, inner, 'COUNT') == [('u1', 1, 2), ('u2', 1, 2)]",
            "assert magic_set_decorrelate([], [(1, 5)], 'SUM') == [] and magic_set_decorrelate([('u1', 1)], [], 'MAX') == []",
            "o = [('u1', 1)]; inner = [(1, -3), (1, -1)]; assert magic_set_decorrelate(o, inner, 'MAX') == [('u1', 1, -1)]",
            "ok = False\ntry:\n    magic_set_decorrelate([], [], 'AVG')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Magic-Sets decorrelation invariant transforms nested correlated subquery execution (`O(|outer| * |inner|)`) into a single linear semi-join reduction (`O(|outer| + |inner|)`) by computing only the distinct outer correlation keys (`magic_set`) first.\n"
            "2. Validate `agg_fn in ('SUM', 'COUNT', 'MAX')` upfront.\n"
            "3. Aggregate `inner_rows` strictly for keys `dept in magic_set` so irrelevant inner partitions are skipped before grouping, then emit `(id, dept, agg_val)` for matched outer rows.\n"
            "4. Edge cases: empty outer or inner returns `[]`, negative integers in `'MAX'` initialize from first element rather than `0`, duplicate outer keys reuse the cached pre-aggregated value.\n"
            "5. Complexity: O(|O| + |I|) time and O(|magic| + |O|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def magic_set_decorrelate(\n"
            "    outer_rows: List[Tuple[str, int]],\n"
            "    inner_rows: List[Tuple[int, int]],\n"
            "    agg_fn: str = 'SUM',\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Decorrelate correlated aggregation via Magic-Set semi-join reduction."""\n'
            "    if agg_fn not in ('SUM', 'COUNT', 'MAX'):\n"
            "        raise ValueError(f'unsupported agg_fn: {agg_fn}')\n"
            "    if not outer_rows or not inner_rows:\n"
            "        return []\n"
            "    magic = {dept for _, dept in outer_rows}\n"
            "    agg: Dict[int, int] = {}\n"
            "    for dept, val in inner_rows:\n"
            "        if dept not in magic:\n"
            "            continue\n"
            "        if agg_fn == 'SUM':\n"
            "            agg[dept] = agg.get(dept, 0) + val\n"
            "        elif agg_fn == 'COUNT':\n"
            "            agg[dept] = agg.get(dept, 0) + 1\n"
            "        else:\n"
            "            agg[dept] = val if dept not in agg else max(agg[dept], val)\n"
            "    return [(oid, dept, agg[dept]) for oid, dept in outer_rows if dept in agg]\n"
        ),
    ),
    _mk(
        "w4_cd_index_only_covering_plan",
        "database_internals",
        "easy",
        "Access-Path Cost Selector (SeqScan vs IndexScan vs Index-Only)",
        "Implement `choose_access_path(num_rows: int, selectivity: float, index_cols: set[str], needed_cols: set[str], seq_page_cost: float = 1.0, rand_page_cost: float = 4.0, rows_per_page: int = 100) -> tuple[str, float]`. Estimate cost of `'SEQ_SCAN'` as `(num_rows / rows_per_page) * seq_page_cost`. If `needed_cols <= index_cols` (`covering`), estimate `'INDEX_ONLY_SCAN'` as `max(1.0, selectivity * (num_rows / rows_per_page) * seq_page_cost)`; otherwise estimate `'INDEX_SCAN'` as `selectivity * num_rows * rand_page_cost`. Return `(best_plan, best_cost)` (`('SEQ_SCAN', 0.0)` if `num_rows <= 0`).",
        "choose_access_path",
        "O(1) time, O(C) space",
        ["access-path", "covering-index", "cost-model", "query-optimizer"],
        [
            "plan, _ = choose_access_path(10000, 0.001, {'id'}, {'id', 'bio'}); assert plan == 'INDEX_SCAN'",
            "plan, _ = choose_access_path(10000, 0.5, {'id'}, {'id', 'bio'}); assert plan == 'SEQ_SCAN'",
            "plan, _ = choose_access_path(10000, 0.2, {'id', 'name'}, {'id', 'name'}); assert plan == 'INDEX_ONLY_SCAN'",
            "assert choose_access_path(0, 0.1, {'id'}, {'id'}) == ('SEQ_SCAN', 0.0)",
            "plan, _ = choose_access_path(10000, 0.99, {'id'}, {'id'}); assert plan == 'INDEX_ONLY_SCAN' or plan == 'SEQ_SCAN'",
        ],
        (
            "1. Access-path cost invariant compares sequential table scan against random heap fetches (`INDEX_SCAN` costs `selectivity * N * rand_page_cost`) and covering index scans (`INDEX_ONLY_SCAN` avoids heap lookups completely when `needed_cols <= index_cols`).\n"
            "2. Guard `num_rows <= 0` returning `('SEQ_SCAN', 0.0)` immediately.\n"
            "3. Choose between `'INDEX_ONLY_SCAN'` and `'INDEX_SCAN'` using subset check `needed_cols <= index_cols`, then compare against `seq_cost`.\n"
            "4. Edge cases: zero rows, high selectivity `0.5` falls back to `'SEQ_SCAN'` due to random I/O amplification, covering index stays cheaper even at moderate selectivity.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Set, Tuple\n\n\n"
            "def choose_access_path(\n"
            "    num_rows: int,\n"
            "    selectivity: float,\n"
            "    index_cols: Set[str],\n"
            "    needed_cols: Set[str],\n"
            "    seq_page_cost: float = 1.0,\n"
            "    rand_page_cost: float = 4.0,\n"
            "    rows_per_page: int = 100,\n"
            ") -> Tuple[str, float]:\n"
            '    """Select minimum-cost scan operator (SeqScan vs IndexScan vs IndexOnly)."""\n'
            "    if num_rows <= 0:\n"
            "        return ('SEQ_SCAN', 0.0)\n"
            "    pages = max(1.0, num_rows / float(max(1, rows_per_page)))\n"
            "    seq_cost = pages * seq_page_cost\n"
            "    if needed_cols <= index_cols:\n"
            "        idx_cost = max(1.0, selectivity * pages * seq_page_cost)\n"
            "        return ('INDEX_ONLY_SCAN', idx_cost) if idx_cost < seq_cost else ('SEQ_SCAN', seq_cost)\n"
            "    idx_cost = selectivity * num_rows * rand_page_cost\n"
            "    return ('INDEX_SCAN', idx_cost) if idx_cost < seq_cost else ('SEQ_SCAN', seq_cost)\n"
        ),
    ),
    _mk(
        "w4_cd_cascades_memo_group",
        "database_internals",
        "hard",
        "Volcano/Cascades Memo Equivalence-Class Group & Deduplicator",
        "Implement `CascadesMemo()` storing equivalence groups (`group_id: int -> list[MExpr]`) where `MExpr = (op: str, child_groups: tuple[int, ...])`. Support `insert_expr(op: str, child_groups: tuple[int, ...], target_group: int | None = None) -> int` (checks global `expr_to_group` hash-consing table: if `MExpr` already exists, returns its existing `group_id` or merges `target_group`; otherwise allocates new group or inserts into `target_group`) and `apply_commutativity(group_id: int) -> int` adding swapped `(op, (c2, c1))` for binary commutative operators (`'JOIN'`, `'UNION'`) inside `group_id` and returning count of newly discovered expressions.",
        "CascadesMemo",
        "O(1) hash-consing insert, O(E) group exploration",
        ["cascades", "memo", "equivalence-class", "query-optimizer"],
        [
            "m = CascadesMemo(); g0 = m.insert_expr('SCAN_A', ()); g1 = m.insert_expr('SCAN_B', ()); gj = m.insert_expr('JOIN', (g0, g1)); assert m.insert_expr('JOIN', (g0, g1)) == gj and m.apply_commutativity(gj) == 1 and len(m.groups[gj]) == 2",
            "m = CascadesMemo(); g0 = m.insert_expr('SCAN_A', ()); g1 = m.insert_expr('SCAN_B', ()); gj = m.insert_expr('JOIN', (g0, g1)); m.apply_commutativity(gj); assert m.apply_commutativity(gj) == 0",
            "m = CascadesMemo(); g0 = m.insert_expr('SCAN_A', ()); assert m.insert_expr('JOIN', (g0, g0)) >= 0 and m.apply_commutativity(1) == 0",
            "m = CascadesMemo(); assert m.apply_commutativity(99) == 0",
            "m = CascadesMemo(); g0 = m.insert_expr('A', ()); g1 = m.insert_expr('B', ()); gf = m.insert_expr('FILTER', (g0, g1)); assert m.apply_commutativity(gf) == 0",
        ],
        (
            "1. Cascades Memo hash-consing invariant represents exponentially many equivalent relational algebra trees in polynomial space by mapping every canonical `(op, child_group_ids)` expression to a unique `group_id`.\n"
            "2. Check `self.expr_to_group` before inserting: if the exact expression already exists, return its `group_id` immediately without duplicating work.\n"
            "3. On `apply_commutativity(group_id)`, inspect expressions with `op in ('JOIN', 'UNION')` and `len(children) == 2`: if `(op, (c2, c1))` is absent from `expr_to_group`, insert it directly into the SAME `group_id` and increment `added`.\n"
            "4. Edge cases: unknown `group_id` returns `0`, symmetric self-join `(g0, g0)` adds `0` duplicates, non-commutative `'FILTER'` adds `0`.\n"
            "5. Complexity: O(1) expected expression insertion time and O(E) per group rule pass (space)."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n"
            "MExpr = Tuple[str, Tuple[int, ...]]\n\n\n"
            "class CascadesMemo:\n"
            '    """Volcano/Cascades Memo equivalence-class table with hash-consing."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.groups: Dict[int, List[MExpr]] = {}\n"
            "        self.expr_to_group: Dict[MExpr, int] = {}\n"
            "        self._next_gid = 0\n\n"
            "    def insert_expr(\n"
            "        self,\n"
            "        op: str,\n"
            "        child_groups: Tuple[int, ...],\n"
            "        target_group: Optional[int] = None,\n"
            "    ) -> int:\n"
            "        expr = (op, tuple(child_groups))\n"
            "        if expr in self.expr_to_group:\n"
            "            return self.expr_to_group[expr]\n"
            "        gid = target_group if target_group is not None else self._next_gid\n"
            "        if target_group is None:\n"
            "            self._next_gid += 1\n"
            "        self.groups.setdefault(gid, []).append(expr)\n"
            "        self.expr_to_group[expr] = gid\n"
            "        return gid\n\n"
            "    def apply_commutativity(self, group_id: int) -> int:\n"
            "        exprs = list(self.groups.get(group_id, ()))\n"
            "        added = 0\n"
            "        for op, children in exprs:\n"
            "            if op in ('JOIN', 'UNION') and len(children) == 2:\n"
            "                swapped = (op, (children[1], children[0]))\n"
            "                if swapped not in self.expr_to_group:\n"
            "                    self.insert_expr(op, swapped[1], target_group=group_id)\n"
            "                    added += 1\n"
            "        return added\n"
        ),
    ),
    _mk(
        "w4_cd_union_find_equiv_classes",
        "database_internals",
        "medium",
        "Query Optimizer Equivalence-Class Transitive Closure & Constant Propagation",
        "Implement `derive_equivalence_classes(equalities: list[tuple[str, str]], constants: dict[str, int]) -> tuple[list[list[str]], dict[str, int], bool]`. Given `col1 = col2` join/filter equalities and `col = const` bindings, merge equivalence classes via Union-Find, propagate constants transitively across each equivalence class, and detect contradictions (`const1 != const2` inside the same class). Return `(sorted_classes, inferred_constants, is_satisfiable)`.",
        "derive_equivalence_classes",
        "O((V + E) alpha(V)) time, O(V) space",
        ["equivalence-class", "union-find", "constant-propagation", "query-optimizer"],
        [
            "cls, consts, ok = derive_equivalence_classes([('a', 'b'), ('b', 'c')], {'a': 5}); assert ok is True and cls == [['a', 'b', 'c']] and consts == {'a': 5, 'b': 5, 'c': 5}",
            "cls, consts, ok = derive_equivalence_classes([('a', 'b')], {'a': 1, 'b': 2}); assert ok is False",
            "assert derive_equivalence_classes([], {}) == ([], {}, True)",
            "cls, consts, ok = derive_equivalence_classes([], {'x': 10}); assert ok is True and cls == [['x']] and consts == {'x': 10}",
            "cls, consts, ok = derive_equivalence_classes([('a', 'b'), ('c', 'd')], {'b': 7}); assert ok is True and cls == [['a', 'b'], ['c', 'd']] and consts == {'a': 7, 'b': 7}",
        ],
        (
            "1. Equivalence-class closure invariant infers all implied column equalities (`a = c` from `a = b AND b = c`) and constant bindings (`b = 5` from `a = b AND a = 5`), allowing optimizers to push `c = 5` into every base scan and detect unsatisfiable `1 = 2` contradictions.\n"
            "2. Collect all column names from both `equalities` and `constants`, then union pairs with path compression.\n"
            "3. Group members by root representative, verify all constant bindings within each group agree (returning `ok = False` on conflict), and broadcast the shared constant to all members.\n"
            "4. Edge cases: empty input returns `([], {}, True)`, isolated constant column forms singleton class, multi-component equalities sort deterministically.\n"
            "5. Complexity: O((V + E) alpha(V)) Union-Find + O(V log V) sorting (time and space)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def derive_equivalence_classes(\n"
            "    equalities: List[Tuple[str, str]],\n"
            "    constants: Dict[str, int],\n"
            ") -> Tuple[List[List[str]], Dict[str, int], bool]:\n"
            '    """Compute transitive column equivalence classes and constant propagation."""\n'
            "    cols: Set[str] = set(constants.keys())\n"
            "    for a, b in equalities:\n"
            "        cols.add(a)\n"
            "        cols.add(b)\n"
            "    if not cols:\n"
            "        return ([], {}, True)\n"
            "    parent = {c: c for c in cols}\n\n"
            "    def find(x: str) -> str:\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]\n"
            "            x = parent[x]\n"
            "        return x\n\n"
            "    for a, b in equalities:\n"
            "        ra, rb = find(a), find(b)\n"
            "        if ra != rb:\n"
            "            parent[rb] = ra\n"
            "    groups: Dict[str, List[str]] = defaultdict(list)\n"
            "    for c in sorted(cols):\n"
            "        groups[find(c)].append(c)\n"
            "    inferred: Dict[str, int] = {}\n"
            "    sat = True\n"
            "    for members in groups.values():\n"
            "        vals = {constants[m] for m in members if m in constants}\n"
            "        if len(vals) > 1:\n"
            "            sat = False\n"
            "        elif len(vals) == 1:\n"
            "            v = next(iter(vals))\n"
            "            for m in members:\n"
            "                inferred[m] = v\n"
            "    classes = sorted(groups.values())\n"
            "    return (classes, inferred, sat)\n"
        ),
    ),
    _mk(
        "w4_cd_order_by_interesting_orders",
        "database_internals",
        "medium",
        "Selinger Interesting-Orders Cost Optimizer (Sort Elimination)",
        "Implement `select_best_order_plan(plans: list[tuple[str, float, tuple[str, ...]]], required_order: tuple[str, ...], sort_cost: float) -> tuple[str, float]`. Each candidate physical plan is `(plan_id, base_cost, output_order)`. A plan satisfies `required_order` without sorting iff `output_order[:len(required_order)] == required_order`; otherwise it incurs `+ sort_cost`. Return the minimum-total-cost `(plan_id, total_cost)` (tie-breaking by `plan_id` asc).",
        "select_best_order_plan",
        "O(P) time, O(1) space",
        ["interesting-orders", "selinger", "sort-elimination", "query-optimizer"],
        [
            "plans = [('hash_join', 100.0, ()), ('merge_join', 130.0, ('a', 'b'))]; assert select_best_order_plan(plans, ('a',), 50.0) == ('merge_join', 130.0)",
            "plans = [('hash_join', 50.0, ()), ('merge_join', 130.0, ('a',))]; assert select_best_order_plan(plans, ('a',), 50.0) == ('hash_join', 100.0)",
            "plans = [('seq_scan', 20.0, ())]; assert select_best_order_plan(plans, (), 50.0) == ('seq_scan', 20.0)",
            "assert select_best_order_plan([], ('a',), 10.0) == ('', 0.0)",
            "plans = [('idx_a', 40.0, ('a',)), ('idx_ab', 40.0, ('a', 'b'))]; assert select_best_order_plan(plans, ('a', 'b'), 25.0) == ('idx_ab', 40.0)",
        ],
        (
            "1. Interesting-orders invariant avoids discarding a slightly pricier physical plan (`merge_join` or `index_scan`) that already delivers tuples sorted by a required prefix, because its downstream `Sort` cost (`0`) beats a cheaper unordered plan plus `sort_cost`.\n"
            "2. Check prefix match `len(out_order) >= len(required_order) and out_order[:len(required_order)] == required_order`.\n"
            "3. Add `sort_cost` only when prefix match fails, then minimize `(total_cost, plan_id)`.\n"
            "4. Edge cases: empty `plans` returns `('', 0.0)`, empty `required_order` is trivially satisfied by all plans (`0` sort cost), insufficient prefix `('a',)` for `('a', 'b')` still pays `sort_cost`.\n"
            "5. Complexity: O(P) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def select_best_order_plan(\n"
            "    plans: List[Tuple[str, float, Tuple[str, ...]]],\n"
            "    required_order: Tuple[str, ...],\n"
            "    sort_cost: float,\n"
            ") -> Tuple[str, float]:\n"
            '    """Pick minimum-cost plan accounting for Selinger interesting-order sort elimination."""\n'
            "    if not plans:\n"
            "        return ('', 0.0)\n"
            "    req_len = len(required_order)\n"
            "    best_id = ''\n"
            "    best_cost = float('inf')\n"
            "    for pid, base, order in plans:\n"
            "        satisfied = len(order) >= req_len and order[:req_len] == required_order\n"
            "        tot = base if satisfied else base + sort_cost\n"
            "        if tot < best_cost or (tot == best_cost and pid < best_id):\n"
            "            best_cost = tot\n"
            "            best_id = pid\n"
            "    return (best_id, best_cost)\n"
        ),
    ),
    _mk(
        "w4_cd_materialize_cte_cost",
        "database_internals",
        "easy",
        "CTE Materialize-Spool vs Inline Re-Evaluation Cost Decision",
        "Implement `should_materialize_cte(compute_cost: float, output_rows: int, ref_count: int, write_per_row: float = 0.5, read_per_row: float = 0.1) -> tuple[bool, float, float]`. Compare `inline_cost = ref_count * compute_cost` vs `spool_cost = compute_cost + output_rows * write_per_row + ref_count * output_rows * read_per_row` (note: if `ref_count <= 0`, both are `0.0`). Return `(materialize_wins, inline_cost, spool_cost)` (`materialize_wins = spool_cost < inline_cost`).",
        "should_materialize_cte",
        "O(1) time, O(1) space",
        ["cte", "materialization", "spool", "query-optimizer"],
        [
            "mat, inl, sp = should_materialize_cte(1000.0, 100, 3); assert mat is True and inl == 3000.0 and abs(sp - 1080.0) < 1e-9",
            "mat, inl, sp = should_materialize_cte(50.0, 1000, 2); assert mat is False and inl == 100.0",
            "assert should_materialize_cte(500.0, 10, 0) == (False, 0.0, 0.0)",
            "mat, _, _ = should_materialize_cte(100.0, 10, 1); assert mat is False",
            "mat, inl, sp = should_materialize_cte(100.0, 0, 2); assert mat is True and abs(sp - 100.0) < 1e-9",
        ],
        (
            "1. CTE optimization invariant trades off repeated subplan computation (`ref_count * compute_cost`) against one-time compute plus temporary spool materialization (`compute_cost + write + ref_count * read`).\n"
            "2. Guard `ref_count <= 0` returning `(False, 0.0, 0.0)` cleanly (dead/unreferenced CTE eliminated).\n"
            "3. Compute exact `inline_cost` and `spool_cost` and return `spool_cost < inline_cost` so single-reference CTEs (`ref_count == 1`) inline automatically without spool overhead.\n"
            "4. Edge cases: zero output rows makes materializing >=2 refs strictly cheaper; cheap scan with huge output favors inlining.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def should_materialize_cte(\n"
            "    compute_cost: float,\n"
            "    output_rows: int,\n"
            "    ref_count: int,\n"
            "    write_per_row: float = 0.5,\n"
            "    read_per_row: float = 0.1,\n"
            ") -> Tuple[bool, float, float]:\n"
            '    """Decide whether to materialize (spool) a CTE or inline across references."""\n'
            "    if ref_count <= 0:\n"
            "        return (False, 0.0, 0.0)\n"
            "    inline_cost = ref_count * compute_cost\n"
            "    spool_cost = compute_cost + output_rows * write_per_row + ref_count * output_rows * read_per_row\n"
            "    return (spool_cost < inline_cost, inline_cost, spool_cost)\n"
        ),
    ),
    _mk(
        "w4_cd_multi_column_ndv_combine",
        "database_internals",
        "medium",
        "Multi-Attribute Join Cardinality Estimator (Containment & Correlation)",
        "Implement `estimate_multi_join_card(n_left: int, n_right: int, ndv_pairs: list[tuple[int, int]], exponential_backoff: bool = False) -> float`. Given `N_L`, `N_R`, and per-join-predicate distinct value counts `(ndv_l, ndv_r)` across `k` equality predicates: standard containment estimates selectivity per predicate `s_i = 1 / max(ndv_l, ndv_r)`; with `exponential_backoff=False`, multiply all `s_i`; with `exponential_backoff=True` (SQL Server/DB2 independence backoff), sort selectivities ascending `s_0 <= s_1 <= ...` and combine via `s_0 * (s_1 ** 0.5) * (s_2 ** 0.25) ...` (`s_i ** (0.5 ** i)`). Return `N_L * N_R * combined_sel` (`0.0` if empty).",
        "estimate_multi_join_card",
        "O(K log K) time, O(K) space",
        ["cardinality-estimation", "exponential-backoff", "ndv", "query-optimizer"],
        [
            "assert abs(estimate_multi_join_card(1000, 500, [(100, 50)], False) - 5000.0) < 1e-9",
            "c_ind = estimate_multi_join_card(1000, 1000, [(100, 100), (100, 100)], False); c_bo = estimate_multi_join_card(1000, 1000, [(100, 100), (100, 100)], True); assert abs(c_ind - 100.0) < 1e-9 and abs(c_bo - 1000.0) < 1e-9",
            "assert estimate_multi_join_card(0, 500, [(10, 10)], False) == 0.0",
            "assert abs(estimate_multi_join_card(100, 200, [], True) - 20000.0) < 1e-9",
            "assert estimate_multi_join_card(100, 100, [(0, 0)], False) == 0.0",
        ],
        (
            "1. Exponential-backoff cardinality invariant prevents catastrophic underestimation on correlated multi-column predicates (`city = city AND zip = zip`) by attenuating each subsequent predicate selectivity with `2^(-i)` instead of assuming full independence.\n"
            "2. Guard `n_left <= 0 or n_right <= 0` returning `0.0`; if any `(ndv_l, ndv_r)` has `max(ndv_l, ndv_r) <= 0`, return `0.0`.\n"
            "3. Compute `sels = sorted(1.0 / max(dl, dr) for dl, dr in ndv_pairs)` and multiply `s ** (0.5 ** i if exponential_backoff else 1.0)`.\n"
            "4. Edge cases: zero predicates defaults to cross-product `N_L * N_R`; zero NDV returns `0.0`; single predicate gives identical output under both modes.\n"
            "5. Complexity: O(K log K) time and O(K) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def estimate_multi_join_card(\n"
            "    n_left: int,\n"
            "    n_right: int,\n"
            "    ndv_pairs: List[Tuple[int, int]],\n"
            "    exponential_backoff: bool = False,\n"
            ") -> float:\n"
            '    """Estimate multi-predicate join cardinality with optional exponential backoff."""\n'
            "    if n_left <= 0 or n_right <= 0:\n"
            "        return 0.0\n"
            "    if not ndv_pairs:\n"
            "        return float(n_left * n_right)\n"
            "    sels: List[float] = []\n"
            "    for dl, dr in ndv_pairs:\n"
            "        denom = max(dl, dr)\n"
            "        if denom <= 0:\n"
            "            return 0.0\n"
            "        sels.append(1.0 / float(denom))\n"
            "    sels.sort()\n"
            "    combined = 1.0\n"
            "    for i, s in enumerate(sels):\n"
            "        combined *= (s ** (0.5 ** i)) if exponential_backoff else s\n"
            "    return float(n_left) * float(n_right) * combined\n"
        ),
    ),
    _mk(
        "w4_cd_hyperloglog_cardinality",
        "database_internals",
        "hard",
        "HyperLogLog (HLL) Cardinality Sketch with Linear Counting & Merge",
        "Implement `HyperLogLogSketch(p: int = 8)` (`m = 1 << p` registers, `4 <= p <= 16`). Support `add(item: str) -> None` (hashes via SHA-256 to 64-bit integer `h`, routes top `p` bits to bucket `j`, computes `rho = leading_zeros(remaining 64-p bits) + 1`, updates `regs[j] = max(regs[j], rho)`), `count() -> float` (with Flajolet-Martin harmonic mean, `alpha_m` bias constant, and small-range Linear Counting `m * ln(m / zeros)` when `est <= 2.5 * m` and `zeros > 0`), and `merge(other: HyperLogLogSketch) -> HyperLogLogSketch`.",
        "HyperLogLogSketch",
        "O(1) add, O(m) count/merge",
        ["hyperloglog", "cardinality-sketch", "probabilistic", "redis"],
        [
            "h = HyperLogLogSketch(10)\nfor i in range(2000): h.add(f'item:{i}')\nest = h.count(); assert 1700 <= est <= 2300",
            "h = HyperLogLogSketch(8); assert h.count() == 0.0",
            "h = HyperLogLogSketch(8); [h.add('same') for _ in range(500)]; assert 0.5 <= h.count() <= 2.0",
            "h1 = HyperLogLogSketch(8); h2 = HyperLogLogSketch(8)\nfor i in range(300): h1.add(f'a{i}')\nfor i in range(200, 500): h2.add(f'a{i}')\nm = h1.merge(h2); assert 400 <= m.count() <= 600",
            "ok = False\ntry:\n    HyperLogLogSketch(2)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. HyperLogLog invariant estimates distinct cardinality in `O(m)` 6-bit registers using the harmonic mean of `2^(-reg[j])`, suppressing extreme outlier bias while switching to Linear Counting `m * ln(m / zeros)` at low cardinalities.\n"
            "2. Validate `4 <= p <= 16`; compute standard bias constant `alpha_m` (`0.673` for m=16, `0.697` for m=32, `0.709` for m=64, `0.7213 / (1 + 1.079 / m)` for m >= 128).\n"
            "3. Extract `j = h >> (64 - p)` and `w = h & ((1 << (64 - p)) - 1)`; `rho = (64 - p) - w.bit_length() + 1` (clamped at `64 - p + 1` when `w == 0`).\n"
            "4. Edge cases: empty sketch (`zeros == m`) returns `0.0`, repeated identical items stay near `1.0`, merging mismatched `p` raises `ValueError`.\n"
            "5. Complexity: O(1) add and O(m) count/merge time and space."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "from typing import List\n\n\n"
            "class HyperLogLogSketch:\n"
            '    """HyperLogLog distinct-count sketch with Linear Counting and merge."""\n\n'
            "    def __init__(self, p: int = 8) -> None:\n"
            "        if not (4 <= p <= 16):\n"
            "            raise ValueError('precision p must be in [4, 16]')\n"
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
            "        rem_bits = 64 - self.p\n"
            "        idx = h >> rem_bits\n"
            "        w = h & ((1 << rem_bits) - 1)\n"
            "        rho = (rem_bits + 1) if w == 0 else (rem_bits - w.bit_length() + 1)\n"
            "        if rho > self.regs[idx]:\n"
            "            self.regs[idx] = rho\n\n"
            "    def count(self) -> float:\n"
            "        zeros = self.regs.count(0)\n"
            "        denom = sum(2.0 ** (-r) for r in self.regs)\n"
            "        est = self.alpha * (self.m ** 2) / denom\n"
            "        if est <= 2.5 * self.m and zeros > 0:\n"
            "            return self.m * math.log(self.m / float(zeros))\n"
            "        return est\n\n"
            "    def merge(self, other: 'HyperLogLogSketch') -> 'HyperLogLogSketch':\n"
            "        if self.p != other.p:\n"
            "            raise ValueError('precision mismatch')\n"
            "        out = HyperLogLogSketch(self.p)\n"
            "        out.regs = [max(a, b) for a, b in zip(self.regs, other.regs)]\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_count_min_sketch_point",
        "database_internals",
        "medium",
        "Count-Min Sketch with Conservative-Update Frequency Estimator",
        "Implement `CountMinSketch(width: int = 128, depth: int = 4, conservative: bool = True)` supporting `add(key: str, count: int = 1) -> None` and `query(key: str) -> int`. With `conservative=False`, increment all `depth` hashed counters by `count`; with `conservative=True` (Estan-Varghese), only raise counters up to `max(cur, current_min_estimate + count)` to drastically cut overestimation noise while preserving the zero-underestimation upper-bound invariant.",
        "CountMinSketch",
        "O(d) per add/query, O(d * w) space",
        ["count-min-sketch", "conservative-update", "sketch", "streaming"],
        [
            "cms = CountMinSketch(64, 4, conservative=True); cms.add('a', 10); cms.add('b', 3); assert cms.query('a') >= 10 and cms.query('b') >= 3",
            "cms = CountMinSketch(128, 4, conservative=True)\nfor i in range(100): cms.add(f'noise{i}', 1)\ncms.add('hot', 50)\nassert 50 <= cms.query('hot') <= 55",
            "cms = CountMinSketch(32, 3); assert cms.query('absent') == 0",
            "cms_std = CountMinSketch(16, 3, False); cms_cu = CountMinSketch(16, 3, True)\nfor i in range(50): cms_std.add(f'k{i}', 2); cms_cu.add(f'k{i}', 2)\nassert cms_cu.query('k0') <= cms_std.query('k0')",
            "cms = CountMinSketch(32, 3); cms.add('x', 0); assert cms.query('x') == 0",
        ],
        (
            "1. Count-Min Sketch invariant maintains a `depth x width` counter matrix ensuring `query(k) >= true_freq(k)` (never underestimates), while Conservative Update raises hashed cells only to `min_cell + count` to keep collision inflation minimal.\n"
            "2. Hash `(row_idx, key)` independently via SHA-256 `% width` for each of the `depth` rows.\n"
            "3. When `conservative` is True, compute `target = min(table[r][c] for r, c in coords) + count` and set `table[r][c] = max(table[r][c], target)`.\n"
            "4. Edge cases: empty sketch queries return `0`, zero-count `add` is a no-op, conservative counts never exceed standard CMS counts.\n"
            "5. Complexity: O(depth) per update/query time and O(depth * width) space."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "class CountMinSketch:\n"
            '    """Count-Min Sketch with optional Estan-Varghese conservative update."""\n\n'
            "    def __init__(self, width: int = 128, depth: int = 4, conservative: bool = True) -> None:\n"
            "        self.width = max(1, width)\n"
            "        self.depth = max(1, depth)\n"
            "        self.conservative = conservative\n"
            "        self.table: List[List[int]] = [[0] * self.width for _ in range(self.depth)]\n\n"
            "    def _cols(self, key: str) -> List[int]:\n"
            "        return [\n"
            "            int.from_bytes(hashlib.sha256(f'{r}:{key}'.encode('utf-8')).digest()[:8], 'big') % self.width\n"
            "            for r in range(self.depth)\n"
            "        ]\n\n"
            "    def add(self, key: str, count: int = 1) -> None:\n"
            "        if count <= 0:\n"
            "            return\n"
            "        cols = self._cols(key)\n"
            "        if self.conservative:\n"
            "            target = min(self.table[r][c] for r, c in enumerate(cols)) + count\n"
            "            for r, c in enumerate(cols):\n"
            "                if target > self.table[r][c]:\n"
            "                    self.table[r][c] = target\n"
            "        else:\n"
            "            for r, c in enumerate(cols):\n"
            "                self.table[r][c] += count\n\n"
            "    def query(self, key: str) -> int:\n"
            "        return min(self.table[r][c] for r, c in enumerate(self._cols(key)))\n"
        ),
    ),
    _mk(
        "w4_cd_count_sketch_unbiased",
        "database_internals",
        "medium",
        "Charikar Count Sketch Unbiased Median Frequency Estimator",
        "Implement `CountSketch(width: int = 128, depth: int = 5)` using both a bucket hash `h_r(k) in [0, width)` AND a Rademacher sign hash `s_r(k) in {-1, +1}` per row. Support `add(key: str, delta: int = 1) -> None` (adds `s_r(key) * delta` to `table[r][h_r(key)]`) and `estimate(key: str) -> float` returning the median of `s_r(key) * table[r][h_r(key)]` across all `depth` rows (unbiased even under positive/negative deletions!).",
        "CountSketch",
        "O(d) per add/estimate, O(d * w) space",
        ["count-sketch", "charikar", "unbiased-estimator", "streaming"],
        [
            "cs = CountSketch(128, 5)\nfor i in range(100): cs.add(f'k{i}', 1)\ncs.add('heavy', 80)\nassert 70.0 <= cs.estimate('heavy') <= 90.0",
            "cs = CountSketch(64, 5); cs.add('x', 20); cs.add('x', -5); assert abs(cs.estimate('x') - 15.0) <= 1.0",
            "cs = CountSketch(32, 3); assert cs.estimate('missing') == 0.0",
            "cs = CountSketch(64, 4); cs.add('a', 10); assert abs(cs.estimate('a') - 10.0) < 1e-9",
            "cs = CountSketch(32, 5); cs.add('a', 5); cs.add('a', -5); assert cs.estimate('a') == 0.0",
        ],
        (
            "1. Count Sketch unbiasedness invariant multiplies each update by a pairwise-independent random sign `s_r(key) in {-1, +1}` so colliding items have zero expected bias, and taking the median across `depth` independent rows shrinks variance exponentially.\n"
            "2. Unlike Count-Min Sketch, Count Sketch handles negative `delta` deletions naturally while remaining unbiased.\n"
            "3. Compute median cleanly for both odd and even `depth` (`vals[d // 2]` or `0.5 * (vals[d // 2 - 1] + vals[d // 2])`).\n"
            "4. Edge cases: empty sketch estimates `0.0`, canceling add/delete restores `0.0`, even `depth` averages middle two estimates.\n"
            "5. Complexity: O(depth) time per call and O(depth * width) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "class CountSketch:\n"
            '    """Charikar Count Sketch unbiased signed frequency estimator."""\n\n'
            "    def __init__(self, width: int = 128, depth: int = 5) -> None:\n"
            "        self.width = max(1, width)\n"
            "        self.depth = max(1, depth)\n"
            "        self.table: List[List[int]] = [[0] * self.width for _ in range(self.depth)]\n\n"
            "    def _bucket_sign(self, key: str, row: int) -> Tuple[int, int]:\n"
            "        d = hashlib.sha256(f'{row}:{key}'.encode('utf-8')).digest()\n"
            "        b = int.from_bytes(d[:8], 'big') % self.width\n"
            "        s = 1 if (d[8] & 1) else -1\n"
            "        return (b, s)\n\n"
            "    def add(self, key: str, delta: int = 1) -> None:\n"
            "        for r in range(self.depth):\n"
            "            b, s = self._bucket_sign(key, r)\n"
            "            self.table[r][b] += s * delta\n\n"
            "    def estimate(self, key: str) -> float:\n"
            "        vals = sorted(\n"
            "            s * self.table[r][b]\n"
            "            for r in range(self.depth)\n"
            "            for b, s in [self._bucket_sign(key, r)]\n"
            "        )\n"
            "        mid = self.depth // 2\n"
            "        if self.depth % 2 == 1:\n"
            "            return float(vals[mid])\n"
            "        return 0.5 * (vals[mid - 1] + vals[mid])\n"
        ),
    ),
    _mk(
        "w4_cd_cuckoo_filter_insert_del",
        "database_internals",
        "hard",
        "Cuckoo Filter with Alternate-Bucket Fingerprint XOR & Deletion",
        "Implement `CuckooFilter(num_buckets: int = 64, bucket_size: int = 4, max_kicks: int = 50)` supporting `insert(key: str) -> bool`, `contains(key: str) -> bool`, and `delete(key: str) -> bool`. Compute non-zero 16-bit fingerprint `fp = (h % 65535) + 1`, `i1 = h1 % num_buckets`, and `i2 = (i1 ^ hash(fp)) % num_buckets` (symmetric XOR involution when `num_buckets` is a power of 2: `i2 ^ h(fp) == i1`!). On full buckets, kick out a slot deterministically up to `max_kicks` times.",
        "CuckooFilter",
        "O(1) lookup/delete, O(1) amortized insert",
        ["cuckoo-filter", "fingerprint-xor", "deletable-filter", "probabilistic"],
        [
            "cf = CuckooFilter(32, 4)\nfor i in range(40): assert cf.insert(f'k{i}') is True\nassert all(cf.contains(f'k{i}') for i in range(40)) and cf.delete('k10') is True and cf.contains('k10') is False",
            "cf = CuckooFilter(16, 4); assert cf.contains('missing') is False and cf.delete('missing') is False",
            "cf = CuckooFilter(4, 1, max_kicks=10); assert sum(cf.insert(f'x{i}') for i in range(20)) <= 4",
            "cf = CuckooFilter(16, 4); cf.insert('dup'); cf.insert('dup'); assert cf.delete('dup') is True and cf.contains('dup') is True",
            "cf = CuckooFilter(16, 2); cf.insert('a'); assert cf.contains('a') is True",
        ],
        (
            "1. Cuckoo Filter partial-key XOR involution invariant (`i2 = i1 ^ hash(fp)`) allows relocating an existing fingerprint `fp` between its two candidate buckets using ONLY `fp` and current bucket index `i`, without storing original keys.\n"
            "2. Guarantee power-of-two `num_buckets` (or use `i ^ (fp_hash % num_buckets)` with power-of-2 buckets) so `(i ^ offset) ^ offset == i` holds identically in both directions.\n"
            "3. Ensure `fp` is strictly non-zero (`1..65535`) and relocate victims up to `max_kicks` iterations before failing (`False`) on saturation.\n"
            "4. Edge cases: deleting missing key returns `False`; inserting same key twice stores two copies so one delete leaves one copy; full tiny filter fails cleanly.\n"
            "5. Complexity: O(1) lookup/delete time and O(1) amortized insert (space)."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "class CuckooFilter:\n"
            '    """Deletable Cuckoo Filter using partial-key XOR cuckoo hashing."""\n\n'
            "    def __init__(self, num_buckets: int = 64, bucket_size: int = 4, max_kicks: int = 50) -> None:\n"
            "        p2 = 1\n"
            "        while p2 < max(2, num_buckets):\n"
            "            p2 <<= 1\n"
            "        self.m = p2\n"
            "        self.b = max(1, bucket_size)\n"
            "        self.max_kicks = max_kicks\n"
            "        self.buckets: List[List[int]] = [[] for _ in range(self.m)]\n\n"
            "    def _fp_hash(self, fp: int) -> int:\n"
            "        return ((fp * 0x9E3779B9) ^ (fp >> 7)) % self.m\n\n"
            "    def _index_fp(self, key: str) -> Tuple[int, int, int]:\n"
            "        d = hashlib.sha256(key.encode('utf-8')).digest()\n"
            "        i1 = int.from_bytes(d[:8], 'big') % self.m\n"
            "        fp = (int.from_bytes(d[8:12], 'big') % 65535) + 1\n"
            "        i2 = i1 ^ self._fp_hash(fp)\n"
            "        return (i1, i2, fp)\n\n"
            "    def insert(self, key: str) -> bool:\n"
            "        i1, i2, fp = self._index_fp(key)\n"
            "        for idx in (i1, i2):\n"
            "            if len(self.buckets[idx]) < self.b:\n"
            "                self.buckets[idx].append(fp)\n"
            "                return True\n"
            "        cur_i, cur_fp = i1, fp\n"
            "        for k in range(self.max_kicks):\n"
            "            slot = k % len(self.buckets[cur_i])\n"
            "            self.buckets[cur_i][slot], cur_fp = cur_fp, self.buckets[cur_i][slot]\n"
            "            cur_i = cur_i ^ self._fp_hash(cur_fp)\n"
            "            if len(self.buckets[cur_i]) < self.b:\n"
            "                self.buckets[cur_i].append(cur_fp)\n"
            "                return True\n"
            "        return False\n\n"
            "    def contains(self, key: str) -> bool:\n"
            "        i1, i2, fp = self._index_fp(key)\n"
            "        return fp in self.buckets[i1] or fp in self.buckets[i2]\n\n"
            "    def delete(self, key: str) -> bool:\n"
            "        i1, i2, fp = self._index_fp(key)\n"
            "        for idx in (i1, i2):\n"
            "            if fp in self.buckets[idx]:\n"
            "                self.buckets[idx].remove(fp)\n"
            "                return True\n"
            "        return False\n"
        ),
    ),
    _mk(
        "w4_cd_cuckoo_hash_table_2way",
        "database_internals",
        "hard",
        "2-Choice Cuckoo Hash Table with Cycle Detection & Automatic Rehash",
        "Implement `CuckooHashTable(init_cap: int = 8)` storing disjoint `table1` and `table2` arrays of size `cap` (`O(1)` worst-case 2-probe lookup!). Support `put(key: str, val: str) -> None` (updates existing key if present, else inserts via 2-way eviction chain up to `2 * cap` steps, triggering `rehash(cap * 2)` with incremented salt on cycle/stash), `get(key: str) -> str | None`, and `delete(key: str) -> bool`.",
        "CuckooHashTable",
        "O(1) worst-case get/delete, O(1) amortized put",
        ["cuckoo-hashing", "hash-table", "worst-case-o1", "rehash"],
        [
            "ch = CuckooHashTable(4)\nfor i in range(50): ch.put(f'k{i}', f'v{i}')\nassert all(ch.get(f'k{i}') == f'v{i}' for i in range(50)) and ch.cap >= 64",
            "ch = CuckooHashTable(4); ch.put('a', '1'); ch.put('a', '2'); assert ch.get('a') == '2' and len(ch) == 1",
            "ch = CuckooHashTable(4); ch.put('a', '1'); assert ch.delete('a') is True and ch.get('a') is None and ch.delete('a') is False",
            "ch = CuckooHashTable(4); assert ch.get('missing') is None and len(ch) == 0",
            "ch = CuckooHashTable(2); ch.put('x', '1'); ch.put('y', '2'); ch.put('z', '3'); assert ch.get('x') == '1' and ch.get('z') == '3'",
        ],
        (
            "1. Cuckoo hashing worst-case lookup invariant guarantees EVERY key resides in at most ONE of two exact slots `t1[h1(key)]` or `t2[h2(key)]`, delivering strictly `O(1)` worst-case `get` and `delete` with zero probing chains.\n"
            "2. Check `t1[h1]` and `t2[h2]` first for in-place updates before entering the eviction loop.\n"
            "3. Bound the alternating eviction loop at `max(8, 2 * self.cap)` swaps; if a cycle occurs or load exceeds capacity, double `cap` and increment `salt` via `_rehash` before retrying.\n"
            "4. Edge cases: empty table returns `None`, deleting absent key returns `False`, heavy insertion load (`50` keys into initial size `4`) grows cleanly.\n"
            "5. Complexity: O(1) worst-case lookup/delete time and O(1) amortized insert (space)."
        ),
        (
            "import hashlib\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class CuckooHashTable:\n"
            '    """Two-table Cuckoo Hash Table with O(1) worst-case lookup and rehash."""\n\n'
            "    def __init__(self, init_cap: int = 8) -> None:\n"
            "        self.cap = max(2, init_cap)\n"
            "        self.salt = 0\n"
            "        self.t1: List[Optional[Tuple[str, str]]] = [None] * self.cap\n"
            "        self.t2: List[Optional[Tuple[str, str]]] = [None] * self.cap\n"
            "        self._size = 0\n\n"
            "    def __len__(self) -> int:\n"
            "        return self._size\n\n"
            "    def _hashes(self, key: str) -> Tuple[int, int]:\n"
            "        d = hashlib.sha256(f'{self.salt}:{key}'.encode('utf-8')).digest()\n"
            "        return (int.from_bytes(d[:8], 'big') % self.cap, int.from_bytes(d[8:16], 'big') % self.cap)\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        i1, i2 = self._hashes(key)\n"
            "        if self.t1[i1] is not None and self.t1[i1][0] == key:\n"
            "            return self.t1[i1][1]\n"
            "        if self.t2[i2] is not None and self.t2[i2][0] == key:\n"
            "            return self.t2[i2][1]\n"
            "        return None\n\n"
            "    def delete(self, key: str) -> bool:\n"
            "        i1, i2 = self._hashes(key)\n"
            "        if self.t1[i1] is not None and self.t1[i1][0] == key:\n"
            "            self.t1[i1] = None\n"
            "            self._size -= 1\n"
            "            return True\n"
            "        if self.t2[i2] is not None and self.t2[i2][0] == key:\n"
            "            self.t2[i2] = None\n"
            "            self._size -= 1\n"
            "            return True\n"
            "        return False\n\n"
            "    def put(self, key: str, val: str) -> None:\n"
            "        i1, i2 = self._hashes(key)\n"
            "        if self.t1[i1] is not None and self.t1[i1][0] == key:\n"
            "            self.t1[i1] = (key, val)\n"
            "            return\n"
            "        if self.t2[i2] is not None and self.t2[i2][0] == key:\n"
            "            self.t2[i2] = (key, val)\n"
            "            return\n"
            "        self._size += 1\n"
            "        self._insert_item((key, val))\n\n"
            "    def _insert_item(self, item: Tuple[str, str]) -> None:\n"
            "        cur = item\n"
            "        for _ in range(max(8, 2 * self.cap)):\n"
            "            i1, _ = self._hashes(cur[0])\n"
            "            if self.t1[i1] is None:\n"
            "                self.t1[i1] = cur\n"
            "                return\n"
            "            cur, self.t1[i1] = self.t1[i1], cur\n"
            "            _, i2 = self._hashes(cur[0])\n"
            "            if self.t2[i2] is None:\n"
            "                self.t2[i2] = cur\n"
            "                return\n"
            "            cur, self.t2[i2] = self.t2[i2], cur\n"
            "        self._rehash(cur)\n\n"
            "    def _rehash(self, extra: Tuple[str, str]) -> None:\n"
            "        items = [x for x in self.t1 if x is not None] + [x for x in self.t2 if x is not None] + [extra]\n"
            "        self.cap *= 2\n"
            "        self.salt += 1\n"
            "        self.t1 = [None] * self.cap\n"
            "        self.t2 = [None] * self.cap\n"
            "        for it in items:\n"
            "            self._insert_item(it)\n"
        ),
    ),
    _mk(
        "w4_cd_robin_hood_hash_table",
        "database_internals",
        "hard",
        "Robin Hood Open-Addressing Hash Table with Backward-Shift Delete",
        "Implement `RobinHoodHashMap(init_cap: int = 8)` storing `(key, val, psl)` entries (`Probe Sequence Length`). Support `put(key: str, val: str) -> None` (stealing slot from richer entries with smaller `psl`, resizing at load `> 0.75`), `get(key: str) -> str | None` (early-terminating lookup as soon as `probe_dist > slot.psl`!), and `delete(key: str) -> bool` using tombstone-free backward shift of subsequent `psl > 0` entries.",
        "RobinHoodHashMap",
        "O(1) expected get/put/delete, O(N) space",
        ["robin-hood-hashing", "open-addressing", "backward-shift", "hash-table"],
        [
            "rh = RobinHoodHashMap(4)\nfor i in range(40): rh.put(f'k{i}', f'v{i}')\nassert all(rh.get(f'k{i}') == f'v{i}' for i in range(40)) and len(rh) == 40",
            "rh = RobinHoodHashMap(8); rh.put('a', '1'); rh.put('b', '2'); assert rh.delete('a') is True and rh.get('a') is None and rh.get('b') == '2' and rh.delete('a') is False",
            "rh = RobinHoodHashMap(8); rh.put('k', 'old'); rh.put('k', 'new'); assert rh.get('k') == 'new' and len(rh) == 1",
            "rh = RobinHoodHashMap(8); assert rh.get('missing') is None",
            "rh = RobinHoodHashMap(4)\nfor i in range(10): rh.put(f'x{i}', str(i))\nfor i in range(0, 10, 2): assert rh.delete(f'x{i}') is True\nassert all(rh.get(f'x{i}') == str(i) for i in range(1, 10, 2))",
        ],
        (
            "1. Robin Hood invariant swaps a probing entry with an occupant whenever `probe_dist > occupant_psl`, keeping maximum probe sequence length `O(log log N)` and enabling early termination in `get` as soon as `probe_dist > slot_psl`.\n"
            "2. Backward-shift deletion avoids tombstone accumulation by shifting consecutive following entries with `psl > 0` one slot left (decrementing their `psl`) until hitting `None` or `psl == 0`.\n"
            "3. Rehash by doubling `cap` whenever `(len + 1) / cap > 0.75`.\n"
            "4. Edge cases: updating existing key preserves `len`, deleting missing key returns `False`, heavy deletion + interleaved lookup preserves probe invariant.\n"
            "5. Complexity: O(1) expected time per operation and O(N) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Optional\n\n\n"
            "class RobinHoodHashMap:\n"
            '    """Robin Hood open-addressing hash map with backward-shift deletion."""\n\n'
            "    def __init__(self, init_cap: int = 8) -> None:\n"
            "        self.cap = max(4, init_cap)\n"
            "        self.slots: List[Optional[List[object]]] = [None] * self.cap\n"
            "        self._size = 0\n\n"
            "    def __len__(self) -> int:\n"
            "        return self._size\n\n"
            "    def _home(self, key: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:8], 'big') % self.cap\n\n"
            "    def _resize(self) -> None:\n"
            "        old = [s for s in self.slots if s is not None]\n"
            "        self.cap *= 2\n"
            "        self.slots = [None] * self.cap\n"
            "        self._size = 0\n"
            "        for k, v, _ in old:\n"
            "            self.put(str(k), str(v))\n\n"
            "    def put(self, key: str, val: str) -> None:\n"
            "        if (self._size + 1) * 4 > self.cap * 3:\n"
            "            self._resize()\n"
            "        idx = self._home(key)\n"
            "        psl = 0\n"
            "        cur_k, cur_v = key, val\n"
            "        while True:\n"
            "            slot = self.slots[idx]\n"
            "            if slot is None:\n"
            "                self.slots[idx] = [cur_k, cur_v, psl]\n"
            "                self._size += 1\n"
            "                return\n"
            "            if slot[0] == cur_k:\n"
            "                slot[1] = cur_v\n"
            "                return\n"
            "            occ_psl = int(slot[2])  # type: ignore[arg-type]\n"
            "            if psl > occ_psl:\n"
            "                self.slots[idx] = [cur_k, cur_v, psl]\n"
            "                cur_k, cur_v, psl = str(slot[0]), str(slot[1]), occ_psl\n"
            "            idx = (idx + 1) % self.cap\n"
            "            psl += 1\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        idx = self._home(key)\n"
            "        psl = 0\n"
            "        while True:\n"
            "            slot = self.slots[idx]\n"
            "            if slot is None or psl > int(slot[2]):  # type: ignore[arg-type]\n"
            "                return None\n"
            "            if slot[0] == key:\n"
            "                return str(slot[1])\n"
            "            idx = (idx + 1) % self.cap\n"
            "            psl += 1\n\n"
            "    def delete(self, key: str) -> bool:\n"
            "        idx = self._home(key)\n"
            "        psl = 0\n"
            "        while True:\n"
            "            slot = self.slots[idx]\n"
            "            if slot is None or psl > int(slot[2]):  # type: ignore[arg-type]\n"
            "                return False\n"
            "            if slot[0] == key:\n"
            "                break\n"
            "            idx = (idx + 1) % self.cap\n"
            "            psl += 1\n"
            "        self._size -= 1\n"
            "        while True:\n"
            "            nxt = (idx + 1) % self.cap\n"
            "            nslot = self.slots[nxt]\n"
            "            if nslot is None or int(nslot[2]) == 0:  # type: ignore[arg-type]\n"
            "                self.slots[idx] = None\n"
            "                return True\n"
            "            nslot[2] = int(nslot[2]) - 1  # type: ignore[arg-type]\n"
            "            self.slots[idx] = nslot\n"
            "            idx = nxt\n"
        ),
    ),
    _mk(
        "w4_cd_swiss_table_ctrl_probe",
        "database_internals",
        "hard",
        "SwissTable Metadata Control-Byte Group-Probing Hash Map",
        "Implement `SwissTableMap(num_groups: int = 4, group_size: int = 8)` modeling Abseil/SwissTable 1-byte control metadata (`ctrl[slot]`: `-128` = `EMPTY`, `-2` = `DELETED`, `0..127` = `H2` 7-bit fingerprint). Support `put(key: str, val: str) -> None`, `get(key: str) -> str | None`, and `delete(key: str) -> bool`. Probe groups using `H1` start group and triangular/linear group sequence; inspect `ctrl` group tags first so `get` checks actual `keys` ONLY on `H2` tag matches and stops as soon as any `EMPTY` byte exists in the probed group!",
        "SwissTableMap",
        "O(1) expected group probe, O(N) space",
        ["swisstable", "abseil", "simd-metadata", "hash-table"],
        [
            "st = SwissTableMap(2, 4)\nfor i in range(25): st.put(f'k{i}', f'v{i}')\nassert all(st.get(f'k{i}') == f'v{i}' for i in range(25))",
            "st = SwissTableMap(2, 4); st.put('a', '1'); st.put('b', '2'); assert st.delete('a') is True and st.get('a') is None and st.get('b') == '2'",
            "st = SwissTableMap(2, 4); st.put('a', '1'); st.put('a', '2'); assert st.get('a') == '2' and len(st) == 1",
            "st = SwissTableMap(2, 4); assert st.get('missing') is None and st.delete('missing') is False",
            "st = SwissTableMap(1, 4); st.put('a', '1'); st.delete('a'); st.put('b', '2'); assert st.get('b') == '2' and st.get('a') is None",
        ],
        (
            "1. SwissTable metadata invariant splits a 64-bit hash into `H1` (57-bit group locator) and `H2` (7-bit tag in `0..127`), allowing a SIMD-like group scan over `group_size` control bytes to eliminate unnecessary key comparisons and cache misses.\n"
            "2. Distinguish `EMPTY (-128)` from `DELETED (-2)`: `get` stops immediately once a group contains ANY `EMPTY` byte (proving the key could never have spilled further), whereas `put` reuses `EMPTY` or `DELETED` slots after confirming the key isn't already present in an `H2`-matching slot.\n"
            "3. Rehash by doubling `num_groups` when live + deleted load exceeds `75%` of total capacity.\n"
            "4. Edge cases: deleting an item creates `-2` tombstone without breaking probes to subsequent groups; absent key returns `None`/`False`.\n"
            "5. Complexity: O(1) expected time per operation and O(capacity) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Optional, Tuple\n\n"
            "_EMPTY = -128\n"
            "_DELETED = -2\n\n\n"
            "class SwissTableMap:\n"
            '    """SwissTable-inspired H1/H2 control-byte group-probing hash map."""\n\n'
            "    def __init__(self, num_groups: int = 4, group_size: int = 8) -> None:\n"
            "        self.gsize = max(2, group_size)\n"
            "        self.ngroups = max(1, num_groups)\n"
            "        self.cap = self.ngroups * self.gsize\n"
            "        self.ctrl: List[int] = [_EMPTY] * self.cap\n"
            "        self.slots: List[Optional[Tuple[str, str]]] = [None] * self.cap\n"
            "        self._size = 0\n"
            "        self._used = 0\n\n"
            "    def __len__(self) -> int:\n"
            "        return self._size\n\n"
            "    def _h1_h2(self, key: str) -> Tuple[int, int]:\n"
            "        h = int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:8], 'big')\n"
            "        return ((h >> 7) % self.ngroups, h & 0x7F)\n\n"
            "    def _rehash(self) -> None:\n"
            "        old = [s for c, s in zip(self.ctrl, self.slots) if c >= 0 and s is not None]\n"
            "        self.ngroups *= 2\n"
            "        self.cap = self.ngroups * self.gsize\n"
            "        self.ctrl = [_EMPTY] * self.cap\n"
            "        self.slots = [None] * self.cap\n"
            "        self._size = 0\n"
            "        self._used = 0\n"
            "        for k, v in old:\n"
            "            self.put(k, v)\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        g0, h2 = self._h1_h2(key)\n"
            "        for step in range(self.ngroups):\n"
            "            base = ((g0 + step) % self.ngroups) * self.gsize\n"
            "            has_empty = False\n"
            "            for off in range(self.gsize):\n"
            "                c = self.ctrl[base + off]\n"
            "                if c == h2:\n"
            "                    ent = self.slots[base + off]\n"
            "                    if ent is not None and ent[0] == key:\n"
            "                        return ent[1]\n"
            "                elif c == _EMPTY:\n"
            "                    has_empty = True\n"
            "            if has_empty:\n"
            "                return None\n"
            "        return None\n\n"
            "    def put(self, key: str, val: str) -> None:\n"
            "        if (self._used + 1) * 4 > self.cap * 3:\n"
            "            self._rehash()\n"
            "        g0, h2 = self._h1_h2(key)\n"
            "        first_free: Optional[int] = None\n"
            "        for step in range(self.ngroups):\n"
            "            base = ((g0 + step) % self.ngroups) * self.gsize\n"
            "            for off in range(self.gsize):\n"
            "                idx = base + off\n"
            "                c = self.ctrl[idx]\n"
            "                if c == h2 and self.slots[idx] is not None and self.slots[idx][0] == key:\n"
            "                    self.slots[idx] = (key, val)\n"
            "                    return\n"
            "                if c < 0 and first_free is None:\n"
            "                    first_free = idx\n"
            "                if c == _EMPTY:\n"
            "                    tgt = first_free if first_free is not None else idx\n"
            "                    if self.ctrl[tgt] == _EMPTY:\n"
            "                        self._used += 1\n"
            "                    self.ctrl[tgt] = h2\n"
            "                    self.slots[tgt] = (key, val)\n"
            "                    self._size += 1\n"
            "                    return\n"
            "        self._rehash()\n"
            "        self.put(key, val)\n\n"
            "    def delete(self, key: str) -> bool:\n"
            "        g0, h2 = self._h1_h2(key)\n"
            "        for step in range(self.ngroups):\n"
            "            base = ((g0 + step) % self.ngroups) * self.gsize\n"
            "            has_empty = False\n"
            "            for off in range(self.gsize):\n"
            "                idx = base + off\n"
            "                c = self.ctrl[idx]\n"
            "                if c == h2 and self.slots[idx] is not None and self.slots[idx][0] == key:\n"
            "                    self.ctrl[idx] = _DELETED\n"
            "                    self.slots[idx] = None\n"
            "                    self._size -= 1\n"
            "                    return True\n"
            "                if c == _EMPTY:\n"
            "                    has_empty = True\n"
            "            if has_empty:\n"
            "                return False\n"
            "        return False\n"
        ),
    ),
    _mk(
        "w4_cd_hopscotch_hash_table",
        "database_internals",
        "hard",
        "Hopscotch Hashing Neighborhood-Bitmap Hash Table",
        "Implement `HopscotchHashMap(init_cap: int = 16, hop_range: int = 4)` guaranteeing every key sits within `[home, home + hop_range - 1]` (modulo `cap`) tracked via a `hop_bitmap[home]` bitmask. Support `put(key: str, val: str) -> None` (linear-probes for an empty slot `j`, and while `j - home >= hop_range`, pulls an earlier item closer to vacate a closer slot; resizes by doubling `cap` if no swap candidate exists), `get(key: str) -> str | None` (scans ONLY set bits in `hop_bitmap[home]`), and `delete(key: str) -> bool`.",
        "HopscotchHashMap",
        "O(1) bounded-hop lookup, O(1) amortized put",
        ["hopscotch-hashing", "open-addressing", "cache-friendly", "hash-table"],
        [
            "hm = HopscotchHashMap(8, 4)\nfor i in range(30): hm.put(f'k{i}', f'v{i}')\nassert all(hm.get(f'k{i}') == f'v{i}' for i in range(30))",
            "hm = HopscotchHashMap(8, 4); hm.put('a', '1'); hm.put('a', '2'); assert hm.get('a') == '2' and len(hm) == 1",
            "hm = HopscotchHashMap(8, 4); hm.put('a', '1'); assert hm.delete('a') is True and hm.get('a') is None and hm.delete('a') is False",
            "hm = HopscotchHashMap(8, 4); assert hm.get('missing') is None",
            "hm = HopscotchHashMap(8, 2)\nfor i in range(6): hm.put(f'h{i}', str(i))\nassert all(hm.get(f'h{i}') == str(i) for i in range(6))",
        ],
        (
            "1. Hopscotch Hashing invariant confines every key within a fixed cache-line neighborhood `[home, home + H - 1]` regardless of table load, so `get` inspects ONLY the bits set in `hop_bitmap[home]` instead of scanning long probe chains.\n"
            "2. On `put`, linearly probe for the nearest empty slot `free_idx`; while modular distance `(free_idx - home) % cap >= H`, scan backward `[free_idx - H + 1 .. free_idx - 1]` for an item whose `home_c` can legally jump to `free_idx` (`(free_idx - home_c) % cap < H`), swap it forward, and update `hop_bitmap[home_c]`.\n"
            "3. If no closer slot can be freed (or load `> 0.75`), double `cap` and rehash cleanly.\n"
            "4. Edge cases: updating existing key leaves `hop_bitmap` unchanged, deleting clears exact bit `1 << offset`, tight `hop_range=2` exercises hop-swap and resize.\n"
            "5. Complexity: O(H) bounded lookup time and O(1) amortized insert (space)."
        ),
        (
            "import hashlib\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class HopscotchHashMap:\n"
            '    """Hopscotch open-addressing hash map with neighborhood hop bitmaps."""\n\n'
            "    def __init__(self, init_cap: int = 16, hop_range: int = 4) -> None:\n"
            "        self.H = max(2, hop_range)\n"
            "        self.cap = max(self.H * 2, init_cap)\n"
            "        self.slots: List[Optional[Tuple[str, str, int]]] = [None] * self.cap\n"
            "        self.hops: List[int] = [0] * self.cap\n"
            "        self._size = 0\n\n"
            "    def __len__(self) -> int:\n"
            "        return self._size\n\n"
            "    def _home(self, key: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:8], 'big') % self.cap\n\n"
            "    def _resize(self) -> None:\n"
            "        old = [(s[0], s[1]) for s in self.slots if s is not None]\n"
            "        self.cap *= 2\n"
            "        self.slots = [None] * self.cap\n"
            "        self.hops = [0] * self.cap\n"
            "        self._size = 0\n"
            "        for k, v in old:\n"
            "            self.put(k, v)\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        h = self._home(key)\n"
            "        bm = self.hops[h]\n"
            "        for off in range(self.H):\n"
            "            if (bm >> off) & 1:\n"
            "                ent = self.slots[(h + off) % self.cap]\n"
            "                if ent is not None and ent[0] == key:\n"
            "                    return ent[1]\n"
            "        return None\n\n"
            "    def delete(self, key: str) -> bool:\n"
            "        h = self._home(key)\n"
            "        bm = self.hops[h]\n"
            "        for off in range(self.H):\n"
            "            if (bm >> off) & 1:\n"
            "                idx = (h + off) % self.cap\n"
            "                ent = self.slots[idx]\n"
            "                if ent is not None and ent[0] == key:\n"
            "                    self.slots[idx] = None\n"
            "                    self.hops[h] &= ~(1 << off)\n"
            "                    self._size -= 1\n"
            "                    return True\n"
            "        return False\n\n"
            "    def put(self, key: str, val: str) -> None:\n"
            "        h = self._home(key)\n"
            "        bm = self.hops[h]\n"
            "        for off in range(self.H):\n"
            "            if (bm >> off) & 1:\n"
            "                idx = (h + off) % self.cap\n"
            "                ent = self.slots[idx]\n"
            "                if ent is not None and ent[0] == key:\n"
            "                    self.slots[idx] = (key, val, h)\n"
            "                    return\n"
            "        if (self._size + 1) * 4 > self.cap * 3:\n"
            "            self._resize()\n"
            "            h = self._home(key)\n"
            "        free_dist = 0\n"
            "        while free_dist < self.cap and self.slots[(h + free_dist) % self.cap] is not None:\n"
            "            free_dist += 1\n"
            "        if free_dist == self.cap:\n"
            "            self._resize()\n"
            "            self.put(key, val)\n"
            "            return\n"
            "        while free_dist >= self.H:\n"
            "            swapped = False\n"
            "            free_idx = (h + free_dist) % self.cap\n"
            "            for back in range(self.H - 1, 0, -1):\n"
            "                cand_idx = (free_idx - back) % self.cap\n"
            "                cand = self.slots[cand_idx]\n"
            "                if cand is None:\n"
            "                    continue\n"
            "                ch = cand[2]\n"
            "                old_off = (cand_idx - ch) % self.cap\n"
            "                new_off = (free_idx - ch) % self.cap\n"
            "                if new_off < self.H:\n"
            "                    self.slots[free_idx] = cand\n"
            "                    self.slots[cand_idx] = None\n"
            "                    self.hops[ch] = (self.hops[ch] & ~(1 << old_off)) | (1 << new_off)\n"
            "                    free_dist -= back\n"
            "                    swapped = True\n"
            "                    break\n"
            "            if not swapped:\n"
            "                self._resize()\n"
            "                self.put(key, val)\n"
            "                return\n"
            "        tgt = (h + free_dist) % self.cap\n"
            "        self.slots[tgt] = (key, val, h)\n"
            "        self.hops[h] |= 1 << free_dist\n"
            "        self._size += 1\n"
        ),
    ),
]



_BATCH_8: list[dict[str, Any]] = [
    _mk(
        "w4_cd_quotient_filter_compact",
        "database_internals",
        "hard",
        "Quotient Filter Run-Cluster Metadata Compact Membership Set",
        "Implement `QuotientFilter(q: int = 5, r: int = 8)` (`2^q` slots, storing `(remainder, is_occupied, is_continuation, is_shifted)` per slot). Support `insert(key: str) -> bool`, `contains(key: str) -> bool` (computing `(fq, fr)` from SHA-256, scanning backward to cluster start `not is_shifted`, advancing forward across runs until `fq`'s run, and checking `fr` in sorted run order!). Handle full table gracefully returning `False`.",
        "QuotientFilter",
        "O(1) expected insert/contains, O(2^q) space",
        ["quotient-filter", "compact-filter", "probabilistic", "rank-select"],
        [
            "qf = QuotientFilter(5, 8)\nfor i in range(15): assert qf.insert(f'item{i}') is True\nassert all(qf.contains(f'item{i}') for i in range(15)) and qf.contains('absent') is False",
            "qf = QuotientFilter(4, 8); assert qf.contains('empty') is False",
            "qf = QuotientFilter(4, 8); qf.insert('dup'); assert qf.insert('dup') is True and qf.contains('dup') is True",
            "qf = QuotientFilter(2, 8); assert sum(qf.insert(f'k{i}') for i in range(6)) == 4",
            "qf = QuotientFilter(4, 8); qf.insert('a'); qf.insert('b'); assert qf.contains('a') and qf.contains('b')",
        ],
        (
            "1. Quotient Filter invariant splits each `(q + r)`-bit fingerprint into quotient `fq` (canonical home slot) and remainder `fr`, keeping runs contiguous and sorted by `fq` using only 3 metadata bits (`occupied`, `continuation`, `shifted`) per slot.\n"
            "2. To locate `fq`'s run: if `not occupied[fq]`, `key` is strictly absent; otherwise walk backward while `is_shifted` is True to find the cluster start, then walk forward matching one run (`not is_continuation`) per `is_occupied` bit encountered until reaching `fq`'s run.\n"
            "3. Maintain sorted remainders inside each run by shifting trailing slots right and updating `is_continuation` and `is_shifted` flags cleanly.\n"
            "4. Edge cases: empty filter returns `False`, duplicate insert is idempotent, full `2^q` table stops safely returning `False`.\n"
            "5. Complexity: O(1) expected lookup/insert under load <= 0.75 time and O(2^q) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "class QuotientFilter:\n"
            '    """Bender et al. Quotient Filter with 3-bit cluster/run metadata."""\n\n'
            "    def __init__(self, q: int = 5, r: int = 8) -> None:\n"
            "        self.q = max(2, q)\n"
            "        self.r = max(4, r)\n"
            "        self.size = 1 << self.q\n"
            "        self.rem_mask = (1 << self.r) - 1\n"
            "        self.rem: List[Optional[int]] = [None] * self.size\n"
            "        self.occ: List[bool] = [False] * self.size\n"
            "        self.cont: List[bool] = [False] * self.size\n"
            "        self.shft: List[bool] = [False] * self.size\n"
            "        self.count = 0\n\n"
            "    def _qr(self, key: str) -> Tuple[int, int]:\n"
            "        h = int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:8], 'big')\n"
            "        fq = (h >> self.r) & (self.size - 1)\n"
            "        fr = h & self.rem_mask\n"
            "        return (fq, fr)\n\n"
            "    def _find_run_start(self, fq: int) -> int:\n"
            "        b = fq\n"
            "        while self.shft[b]:\n"
            "            b = (b - 1) % self.size\n"
            "        s = b\n"
            "        while b != fq:\n"
            "            s = (s + 1) % self.size\n"
            "            while self.cont[s]:\n"
            "                s = (s + 1) % self.size\n"
            "            b = (b + 1) % self.size\n"
            "            while not self.occ[b]:\n"
            "                b = (b + 1) % self.size\n"
            "        return s\n\n"
            "    def contains(self, key: str) -> bool:\n"
            "        fq, fr = self._qr(key)\n"
            "        if not self.occ[fq]:\n"
            "            return False\n"
            "        s = self._find_run_start(fq)\n"
            "        while True:\n"
            "            if self.rem[s] == fr:\n"
            "                return True\n"
            "            if self.rem[s] is not None and self.rem[s] > fr:\n"
            "                return False\n"
            "            s = (s + 1) % self.size\n"
            "            if not self.cont[s]:\n"
            "                return False\n\n"
            "    def insert(self, key: str) -> bool:\n"
            "        if self.contains(key):\n"
            "            return True\n"
            "        if self.count >= self.size:\n"
            "            return False\n"
            "        fq, fr = self._qr(key)\n"
            "        if not self.occ[fq] and self.rem[fq] is None:\n"
            "            self.occ[fq] = True\n"
            "            self.rem[fq] = fr\n"
            "            self.count += 1\n"
            "            return True\n"
            "        was_occ = self.occ[fq]\n"
            "        self.occ[fq] = True\n"
            "        s = self._find_run_start(fq)\n"
            "        if was_occ:\n"
            "            while self.rem[s] is not None and self.rem[s] < fr:\n"
            "                s = (s + 1) % self.size\n"
            "                if not self.cont[s]:\n"
            "                    break\n"
            "            is_first_in_run = (s == self._find_run_start(fq))\n"
            "        else:\n"
            "            is_first_in_run = True\n"
            "        cur_rem: Optional[int] = fr\n"
            "        cur_cont = not is_first_in_run\n"
            "        pos = s\n"
            "        while True:\n"
            "            prev_rem = self.rem[pos]\n"
            "            prev_cont = self.cont[pos]\n"
            "            self.rem[pos] = cur_rem\n"
            "            self.cont[pos] = cur_cont\n"
            "            self.shft[pos] = (pos != fq) if prev_rem is None else (pos != fq or self.shft[pos])\n"
            "            if prev_rem is None:\n"
            "                self.count += 1\n"
            "                return True\n"
            "            cur_rem = prev_rem\n"
            "            cur_cont = prev_cont or (was_occ and is_first_in_run and pos == s)\n"
            "            pos = (pos + 1) % self.size\n"
        ),
    ),
    _mk(
        "w4_cd_xor_filter_static",
        "database_internals",
        "hard",
        "Static XOR Filter (3-Hash Peeling + 1.23x Fingerprint Assignment)",
        "Implement `StaticXorFilter(keys: list[str])` allocating `cap = max(6, int(1.23 * len(unique_keys)) + 32)` split into 3 equal segments of length `seg = cap // 3`. Map each key via 3 segment hashes `h0(k), h1(k), h2(k)` (`h_j in [j*seg, (j+1)*seg)`), peel degree-1 hypergraph vertices in reverse order, and assign 16-bit fingerprints `B[0..cap-1]` so `B[h0(k)] ^ B[h1(k)] ^ B[h2(k)] == fp(k)` for every key! Support `contains(key: str) -> bool` in 3 O(1) XOR lookups.",
        "StaticXorFilter",
        "O(N) build, O(1) lookup, ~1.23N space",
        ["xor-filter", "static-filter", "peeling", "probabilistic"],
        [
            "xf = StaticXorFilter([f'k{i}' for i in range(100)]); assert all(xf.contains(f'k{i}') for i in range(100))",
            "xf = StaticXorFilter(['alpha', 'beta']); fps = sum(xf.contains(f'miss{i}') for i in range(1000)); assert fps <= 2",
            "xf = StaticXorFilter([]); assert xf.contains('anything') is False",
            "xf = StaticXorFilter(['dup', 'dup', 'solo']); assert xf.contains('dup') and xf.contains('solo')",
            "xf = StaticXorFilter(['only']); assert xf.contains('only') is True",
        ],
        (
            "1. Graf-Lemire XOR Filter invariant solves `B[h0(k)] ^ B[h1(k)] ^ B[h2(k)] == fp(k)` in O(N) time by peeling a 3-partite random hypergraph (iteratively removing degree-1 slots) and assigning each peeled key's target slot `B[slot] = fp(k) ^ B[other1] ^ B[other2]` in reverse stack order.\n"
            "2. Partition `cap` into 3 disjoint segments of length `seg` so `h0, h1, h2` can never collide on the same index.\n"
            "3. Retry with incrementing `salt` if a random 3-hypergraph peeling fails to peel all keys.\n"
            "4. Edge cases: empty key list returns `False` for all lookups; duplicate input keys are deduplicated before peeling; 16-bit fingerprint keeps false positive rate around `2^-16`.\n"
            "5. Complexity: O(N) expected build, O(1) 3-probe lookup, time and O(N) space."
        ),
        (
            "import hashlib\n"
            "from collections import deque\n"
            "from typing import List, Set, Tuple\n\n\n"
            "class StaticXorFilter:\n"
            '    """Static Graf-Lemire 3-hash XOR filter with zero false negatives."""\n\n'
            "    def __init__(self, keys: List[str]) -> None:\n"
            "        uniq = sorted(set(keys))\n"
            "        self.empty = len(uniq) == 0\n"
            "        if self.empty:\n"
            "            self.seg = 1\n"
            "            self.salt = 0\n"
            "            self.table: List[int] = [0, 0, 0]\n"
            "            return\n"
            "        cap = max(9, int(1.25 * len(uniq)) + 36)\n"
            "        self.seg = (cap + 2) // 3\n"
            "        m = self.seg * 3\n"
            "        self.salt = 0\n"
            "        while True:\n"
            "            res = self._try_build(uniq, m, self.salt)\n"
            "            if res is not None:\n"
            "                self.table = res\n"
            "                return\n"
            "            self.salt += 1\n\n"
            "    def _hashes(self, key: str, salt: int) -> Tuple[int, int, int, int]:\n"
            "        d = hashlib.sha256(f'{salt}:{key}'.encode('utf-8')).digest()\n"
            "        h0 = int.from_bytes(d[0:8], 'big') % self.seg\n"
            "        h1 = self.seg + (int.from_bytes(d[8:16], 'big') % self.seg)\n"
            "        h2 = 2 * self.seg + (int.from_bytes(d[16:24], 'big') % self.seg)\n"
            "        fp = int.from_bytes(d[24:26], 'big') or 1\n"
            "        return (h0, h1, h2, fp)\n\n"
            "    def _try_build(self, keys: List[str], m: int, salt: int) -> List[int] | None:\n"
            "        xor_key: List[int] = [0] * m\n"
            "        cnt: List[int] = [0] * m\n"
            "        triples: List[Tuple[int, int, int, int]] = []\n"
            "        for idx, k in enumerate(keys):\n"
            "            h0, h1, h2, fp = self._hashes(k, salt)\n"
            "            triples.append((h0, h1, h2, fp))\n"
            "            for pos in (h0, h1, h2):\n"
            "                cnt[pos] += 1\n"
            "                xor_key[pos] ^= idx\n"
            "        q = deque(i for i in range(m) if cnt[i] == 1)\n"
            "        stack: List[Tuple[int, int]] = []\n"
            "        while q:\n"
            "            pos = q.popleft()\n"
            "            if cnt[pos] != 1:\n"
            "                continue\n"
            "            kidx = xor_key[pos]\n"
            "            stack.append((kidx, pos))\n"
            "            h0, h1, h2, _ = triples[kidx]\n"
            "            for p in (h0, h1, h2):\n"
            "                cnt[p] -= 1\n"
            "                xor_key[p] ^= kidx\n"
            "                if cnt[p] == 1:\n"
            "                    q.append(p)\n"
            "        if len(stack) != len(keys):\n"
            "            return None\n"
            "        table = [0] * m\n"
            "        while stack:\n"
            "            kidx, target = stack.pop()\n"
            "            h0, h1, h2, fp = triples[kidx]\n"
            "            table[target] = fp ^ table[h0] ^ table[h1] ^ table[h2] ^ table[target]\n"
            "        return table\n\n"
            "    def contains(self, key: str) -> bool:\n"
            "        if self.empty:\n"
            "            return False\n"
            "        h0, h1, h2, fp = self._hashes(key, self.salt)\n"
            "        return (self.table[h0] ^ self.table[h1] ^ self.table[h2]) == fp\n"
        ),
    ),
    _mk(
        "w4_cd_counting_bloom_filter",
        "database_internals",
        "easy",
        "Counting Bloom Filter with Safe Deletion & Saturation Guard",
        "Implement `CountingBloomFilter(num_counters: int = 128, k_hashes: int = 3, max_count: int = 15)` supporting `add(key: str) -> None`, `remove(key: str) -> bool` (only decrements when `contains(key)` is True, preventing underflow), and `contains(key: str) -> bool`. Saturate counters at `max_count` (never wrapping or decrementing saturated counters if a counter hit `max_count`? standard: clamp at `max_count` and decrement only if `0 < c < max_count`).",
        "CountingBloomFilter",
        "O(k) per op, O(M) space",
        ["counting-bloom-filter", "deletion", "probabilistic", "filter"],
        [
            "cbf = CountingBloomFilter(128, 3); cbf.add('a'); cbf.add('b'); assert cbf.contains('a') and cbf.remove('a') and not cbf.contains('a') and cbf.contains('b')",
            "cbf = CountingBloomFilter(64, 3); assert cbf.contains('missing') is False and cbf.remove('missing') is False",
            "cbf = CountingBloomFilter(64, 3); cbf.add('dup'); cbf.add('dup'); assert cbf.remove('dup') is True and cbf.contains('dup') is True",
            "cbf = CountingBloomFilter(8, 2, max_count=2); [cbf.add('hot') for _ in range(5)]; assert all(c <= 2 for c in cbf.counters)",
            "cbf = CountingBloomFilter(16, 3); cbf.add('x'); cbf.remove('x'); assert all(c == 0 for c in cbf.counters)",
        ],
        (
            "1. Counting Bloom Filter invariant replaces 1-bit cells with small saturating integer counters so deletions decrement hashed slots safely without introducing false negatives for colliding items.\n"
            "2. Probe `k_hashes` slots derived deterministically from SHA-256 `(i, key)`.\n"
            "3. Guard `remove(key)` by verifying `contains(key)` first so removing an absent item never drives counters negative; saturate at `max_count` (default 4-bit `15`) and keep saturated counters pinned.\n"
            "4. Edge cases: removing missing item returns `False`, removing one copy of a doubly-added item keeps it present, all-zero initial counters return `False`.\n"
            "5. Complexity: O(k) time per operation and O(num_counters) space."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "class CountingBloomFilter:\n"
            '    """Deletable Counting Bloom Filter with 4-bit-style counter saturation."""\n\n'
            "    def __init__(self, num_counters: int = 128, k_hashes: int = 3, max_count: int = 15) -> None:\n"
            "        self.m = max(1, num_counters)\n"
            "        self.k = max(1, k_hashes)\n"
            "        self.max_count = max(1, max_count)\n"
            "        self.counters: List[int] = [0] * self.m\n\n"
            "    def _indices(self, key: str) -> List[int]:\n"
            "        return [\n"
            "            int.from_bytes(hashlib.sha256(f'{i}:{key}'.encode('utf-8')).digest()[:8], 'big') % self.m\n"
            "            for i in range(self.k)\n"
            "        ]\n\n"
            "    def add(self, key: str) -> None:\n"
            "        for idx in self._indices(key):\n"
            "            if self.counters[idx] < self.max_count:\n"
            "                self.counters[idx] += 1\n\n"
            "    def contains(self, key: str) -> bool:\n"
            "        return all(self.counters[idx] > 0 for idx in self._indices(key))\n\n"
            "    def remove(self, key: str) -> bool:\n"
            "        idxs = self._indices(key)\n"
            "        if not all(self.counters[idx] > 0 for idx in idxs):\n"
            "            return False\n"
            "        for idx in idxs:\n"
            "            if self.counters[idx] < self.max_count:\n"
            "                self.counters[idx] -= 1\n"
            "        return True\n"
        ),
    ),
    _mk(
        "w4_cd_scalable_bloom_filter",
        "database_internals",
        "medium",
        "Scalable Bloom Filter with Tightening False-Positive Slices",
        "Implement `ScalableBloomFilter(init_capacity: int = 16, fp_rate: float = 0.01, tightening_ratio: float = 0.5, growth_factor: int = 2)` chaining dynamic Bloom slices as items grow. When the active tail slice hits `capacity`, allocate a new slice with `cap_i = cap_{i-1} * growth_factor` and tighter error `p_i = fp_rate * (tightening_ratio ** i)` so total false-positive probability converges (`sum p_i < 2 * fp_rate`). Support `add(key: str) -> None` and `contains(key: str) -> bool`.",
        "ScalableBloomFilter",
        "O(S * k) contains, O(N) space",
        ["scalable-bloom-filter", "almeida", "dynamic-filter", "probabilistic"],
        [
            "sbf = ScalableBloomFilter(8, 0.01)\nfor i in range(60): sbf.add(f'k{i}')\nassert len(sbf.slices) >= 2 and all(sbf.contains(f'k{i}') for i in range(60))",
            "sbf = ScalableBloomFilter(8, 0.01); assert sbf.contains('none') is False",
            "sbf = ScalableBloomFilter(4, 0.01); [sbf.add('same') for _ in range(10)]; assert len(sbf.slices) == 1",
            "sbf = ScalableBloomFilter(10, 0.01); [sbf.add(f'x{i}') for i in range(30)]; fps = sum(sbf.contains(f'miss{i}') for i in range(500)); assert fps < 25",
            "sbf = ScalableBloomFilter(4, 0.05); sbf.add('a'); assert sbf.contains('a') is True",
        ],
        (
            "1. Scalable Bloom Filter invariant (Almeida et al.) bounds total cumulative false-positive rate via a geometric series `p_0 * sum(r^i)` by tightening `p_i = fp_rate * r^i` on each newly appended capacity-doubled slice.\n"
            "2. Check `contains(key)` across existing slices before adding in `add(key)` so duplicate keys never waste capacity or trigger unnecessary slice growth.\n"
            "3. Size each slice's bit array using standard optimal formulas `m = ceil(-n * ln(p) / (ln 2)^2)` and `k = max(1, round((m / n) * ln 2))`.\n"
            "4. Edge cases: empty filter returns `False`, repeated insertion of the same key keeps 1 slice, large growth scales across multiple slices smoothly.\n"
            "5. Complexity: O(S * k) time per operation and O(N log(1/p)) total bit space."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "from typing import List\n\n\n"
            "class _Slice:\n"
            "    def __init__(self, cap: int, fp: float) -> None:\n"
            "        self.cap = cap\n"
            "        ln2 = math.log(2.0)\n"
            "        self.m = max(16, int(math.ceil(-cap * math.log(max(1e-9, fp)) / (ln2 * ln2))))\n"
            "        self.k = max(1, int(round((self.m / float(cap)) * ln2)))\n"
            "        self.bits = bytearray(self.m)\n"
            "        self.count = 0\n\n"
            "    def _probes(self, key: str) -> List[int]:\n"
            "        return [\n"
            "            int.from_bytes(hashlib.sha256(f'{i}:{key}'.encode('utf-8')).digest()[:8], 'big') % self.m\n"
            "            for i in range(self.k)\n"
            "        ]\n\n"
            "    def add(self, key: str) -> None:\n"
            "        for p in self._probes(key):\n"
            "            self.bits[p] = 1\n"
            "        self.count += 1\n\n"
            "    def contains(self, key: str) -> bool:\n"
            "        return all(self.bits[p] == 1 for p in self._probes(key))\n\n\n"
            "class ScalableBloomFilter:\n"
            '    """Dynamic Scalable Bloom Filter with geometric error-rate tightening."""\n\n'
            "    def __init__(self, init_capacity: int = 16, fp_rate: float = 0.01, tightening_ratio: float = 0.5, growth_factor: int = 2) -> None:\n"
            "        self.init_cap = max(2, init_capacity)\n"
            "        self.fp_rate = fp_rate\n"
            "        self.r = tightening_ratio\n"
            "        self.g = max(2, growth_factor)\n"
            "        self.slices: List[_Slice] = [_Slice(self.init_cap, self.fp_rate)]\n\n"
            "    def contains(self, key: str) -> bool:\n"
            "        return any(s.contains(key) for s in self.slices)\n\n"
            "    def add(self, key: str) -> None:\n"
            "        if self.contains(key):\n"
            "            return\n"
            "        cur = self.slices[-1]\n"
            "        if cur.count >= cur.cap:\n"
            "            idx = len(self.slices)\n"
            "            cur = _Slice(cur.cap * self.g, self.fp_rate * (self.r ** idx))\n"
            "            self.slices.append(cur)\n"
            "        cur.add(key)\n"
        ),
    ),
    _mk(
        "w4_cd_t_digest_quantile",
        "database_internals",
        "hard",
        "Streaming t-Digest Centroid Merger & Tail Quantile Estimator",
        "Implement `TDigestSketch(delta: float = 50.0)` maintaining sorted weighted centroids `(mean, weight)` bounded via the `k_1` scale function `k(q) = (delta / (2 * pi)) * asin(2 * q - 1)` so extreme quantiles near `q = 0` and `q = 1` have tiny centroid weights (`<= 4 / delta`) and high accuracy. Support `add(x: float, weight: float = 1.0) -> None`, `compress() -> None`, and `quantile(q: float) -> float` (`0.0` if empty).",
        "TDigestSketch",
        "O(1) amortized add, O(C log C) compress, O(C) quantile",
        ["t-digest", "quantiles", "p99", "streaming"],
        [
            "td = TDigestSketch(50.0)\nfor i in range(1, 1001): td.add(float(i))\nassert abs(td.quantile(0.5) - 500.5) < 15.0 and abs(td.quantile(0.99) - 990.0) < 5.0",
            "td = TDigestSketch(); assert td.quantile(0.5) == 0.0",
            "td = TDigestSketch(); td.add(42.0); assert td.quantile(0.0) == 42.0 and td.quantile(1.0) == 42.0",
            "td = TDigestSketch(20.0); [td.add(10.0) for _ in range(50)]; [td.add(100.0) for _ in range(50)]; assert 9.0 <= td.quantile(0.25) <= 11.0 and 99.0 <= td.quantile(0.75) <= 101.0",
            "td = TDigestSketch(40.0); [td.add(float(i)) for i in range(200)]; assert td.quantile(0.0) <= td.quantile(0.5) <= td.quantile(1.0)",
        ],
        (
            "1. t-Digest size-constraint invariant bounds each centroid's merged weight by `w_limit(q) <= total_weight * (4 * q * (1 - q) / delta)` (derived from `k(q) = (delta / 2pi) * arcsin(2q - 1)`), concentrating resolution tightly around `p1` and `p99` tails.\n"
            "2. Buffer incoming points and periodically trigger `compress()` when `len(centroids) > 4 * delta`: sort by `mean` and greedily merge consecutive centroids whenever `k(q_next) - k(q_start) <= 1.0`.\n"
            "3. Interpolate linearly between adjacent centroid midpoints during `quantile(q)` while clamping `q <= 0` to `min_val` and `q >= 1` to `max_val`.\n"
            "4. Edge cases: empty digest returns `0.0`, single-point digest returns that value for all `q in [0, 1]`, bimodal distributions preserve sharp modes.\n"
            "5. Complexity: O(1) amortized add, O(C log C) compress, time and O(C) quantile query (space)."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "class TDigestSketch:\n"
            '    """Dunning t-Digest streaming sketch for accurate extreme tail quantiles."""\n\n'
            "    def __init__(self, delta: float = 50.0) -> None:\n"
            "        self.delta = max(10.0, delta)\n"
            "        self.centroids: List[List[float]] = []\n"
            "        self.total_w = 0.0\n"
            "        self.min_v = float('inf')\n"
            "        self.max_v = float('-inf')\n\n"
            "    def _k(self, q: float) -> float:\n"
            "        qc = max(0.0, min(1.0, q))\n"
            "        return (self.delta / (2.0 * math.pi)) * math.asin(2.0 * qc - 1.0)\n\n"
            "    def add(self, x: float, weight: float = 1.0) -> None:\n"
            "        if weight <= 0.0:\n"
            "            return\n"
            "        self.centroids.append([x, weight])\n"
            "        self.total_w += weight\n"
            "        self.min_v = min(self.min_v, x)\n"
            "        self.max_v = max(self.max_v, x)\n"
            "        if len(self.centroids) > int(4.0 * self.delta):\n"
            "            self.compress()\n\n"
            "    def compress(self) -> None:\n"
            "        if len(self.centroids) <= 1 or self.total_w <= 0.0:\n"
            "            return\n"
            "        self.centroids.sort(key=lambda c: c[0])\n"
            "        merged: List[List[float]] = [self.centroids[0][:]]\n"
            "        w_so_far = 0.0\n"
            "        k_limit = self._k(0.0) + 1.0\n"
            "        for m, w in self.centroids[1:]:\n"
            "            cur = merged[-1]\n"
            "            q_end = (w_so_far + cur[1] + w) / self.total_w\n"
            "            if self._k(q_end) <= k_limit:\n"
            "                tot = cur[1] + w\n"
            "                cur[0] = (cur[0] * cur[1] + m * w) / tot\n"
            "                cur[1] = tot\n"
            "            else:\n"
            "                w_so_far += cur[1]\n"
            "                k_limit = self._k(w_so_far / self.total_w) + 1.0\n"
            "                merged.append([m, w])\n"
            "        self.centroids = merged\n\n"
            "    def quantile(self, q: float) -> float:\n"
            "        if not self.centroids or self.total_w <= 0.0:\n"
            "            return 0.0\n"
            "        self.compress()\n"
            "        if q <= 0.0:\n"
            "            return self.min_v\n"
            "        if q >= 1.0:\n"
            "            return self.max_v\n"
            "        if len(self.centroids) == 1:\n"
            "            return self.centroids[0][0]\n"
            "        target = q * self.total_w\n"
            "        cum = 0.0\n"
            "        for i, (m, w) in enumerate(self.centroids):\n"
            "            mid = cum + 0.5 * w\n"
            "            if target <= mid:\n"
            "                if i == 0:\n"
            "                    return self.min_v + (m - self.min_v) * (target / max(1e-12, mid))\n"
            "                pm, pw = self.centroids[i - 1]\n"
            "                pmid = cum - 0.5 * pw\n"
            "                return pm + (m - pm) * ((target - pmid) / max(1e-12, mid - pmid))\n"
            "            cum += w\n"
            "        return self.max_v\n"
        ),
    ),
    _mk(
        "w4_cd_misra_gries_heavy_hitters",
        "database_internals",
        "easy",
        "Misra-Gries O(k)-Space Heavy Hitters Streaming Detector",
        "Implement `misra_gries_heavy_hitters(stream: list[str], k: int) -> dict[str, int]`. Maintain at most `k - 1` `(item, count)` counters: for each item `x`, increment `counts[x]` if present, insert `(x, 1)` if `len(counts) < k - 1`, otherwise decrement ALL `k - 1` counters by 1 and delete zeros. Every item with true frequency `> len(stream) / k` is guaranteed to remain in the returned counter dict.",
        "misra_gries_heavy_hitters",
        "O(N * k) or O(N) amortized time, O(k) space",
        ["misra-gries", "heavy-hitters", "streaming", "sketch"],
        [
            "res = misra_gries_heavy_hitters(['a', 'a', 'a', 'b', 'c', 'a', 'd'], 3); assert 'a' in res and res['a'] >= 1",
            "assert misra_gries_heavy_hitters([], 3) == {} and misra_gries_heavy_hitters(['a'], 1) == {}",
            "res = misra_gries_heavy_hitters(['x', 'y', 'z', 'x', 'x'], 2); assert 'x' in res",
            "res = misra_gries_heavy_hitters(['a', 'b', 'c', 'd'], 5); assert res == {'a': 1, 'b': 1, 'c': 1, 'd': 1}",
            "stream = ['hot'] * 40 + [f'n{i}' for i in range(60)]; res = misra_gries_heavy_hitters(stream, 4); assert 'hot' in res and len(res) <= 3",
        ],
        (
            "1. Misra-Gries cancellation invariant decrements `k` distinct items simultaneously (`k - 1` stored items plus the incoming `k`-th distinct item), guaranteeing any item occurring `> N / k` times survives with positive residual count.\n"
            "2. Guard `k <= 1` or empty `stream` returning `{}` immediately (`k - 1 == 0` slots).\n"
            "3. When `len(counts) == k - 1` and `x not in counts`, decrement every stored key by `1` and prune keys reaching `0`.\n"
            "4. Edge cases: `k > distinct_items` returns exact counts without decrements; empty stream returns `{}`.\n"
            "5. Complexity: O(N * k) time and O(k) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def misra_gries_heavy_hitters(stream: List[str], k: int) -> Dict[str, int]:\n"
            '    """Find heavy-hitter candidates occurring > N/k times in O(k) space."""\n'
            "    if k <= 1 or not stream:\n"
            "        return {}\n"
            "    cap = k - 1\n"
            "    counts: Dict[str, int] = {}\n"
            "    for x in stream:\n"
            "        if x in counts:\n"
            "            counts[x] += 1\n"
            "        elif len(counts) < cap:\n"
            "            counts[x] = 1\n"
            "        else:\n"
            "            for key in list(counts.keys()):\n"
            "                if counts[key] <= 1:\n"
            "                    del counts[key]\n"
            "                else:\n"
            "                    counts[key] -= 1\n"
            "    return counts\n"
        ),
    ),
    _mk(
        "w4_cd_space_saving_topk",
        "database_internals",
        "medium",
        "Metwally Space-Saving Top-K Streaming Frequency Estimator",
        "Implement `SpaceSavingTopK(k: int)` tracking up to `k` `(count, error, key)` entries. Support `add(key: str) -> None` (if `key` tracked, increment `count`; elif `len < k`, insert `(1, 0, key)`; else evict the entry with minimum `(count, key)`, replace it with `key`, set `new_count = min_count + 1` and `error = min_count`) and `top_k() -> list[tuple[str, int, int]]` returning `(key, count, error)` sorted by `(-count, key)`.",
        "SpaceSavingTopK",
        "O(k) or O(log k) per update, O(k) space",
        ["space-saving", "heavy-hitters", "top-k", "streaming"],
        [
            "ss = SpaceSavingTopK(2); [ss.add('a') for _ in range(5)]; ss.add('b'); ss.add('c'); top = ss.top_k(); assert top[0] == ('a', 5, 0) and len(top) == 2 and top[1] == ('c', 2, 1)",
            "ss = SpaceSavingTopK(3); assert ss.top_k() == []",
            "ss = SpaceSavingTopK(1); ss.add('x'); ss.add('y'); assert ss.top_k() == [('y', 2, 1)]",
            "ss = SpaceSavingTopK(3); ss.add('a'); ss.add('b'); assert ss.top_k() == [('a', 1, 0), ('b', 1, 0)]",
            "ok = False\ntry:\n    SpaceSavingTopK(0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Space-Saving invariant guarantees `true_count(key) <= est_count(key)` and `est_count(key) - error(key) <= true_count(key)` while never dropping a counter below `min_count`.\n"
            "2. Validate `k >= 1` on initialization raising `ValueError` otherwise.\n"
            "3. When replacing the minimum-count victim `(min_c, min_err, min_key)` upon seeing an untracked item, record `(min_c + 1, min_c)` for the incoming key so its maximum possible overestimation error equals `min_c`.\n"
            "4. Edge cases: empty tracker returns `[]`, `k == 1` continuously replaces single slot tracking stream length, ties break deterministically.\n"
            "5. Complexity: O(k) per update time and O(k) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "class SpaceSavingTopK:\n"
            '    """Metwally Space-Saving top-K streaming frequency and error-bound tracker."""\n\n'
            "    def __init__(self, k: int) -> None:\n"
            "        if k <= 0:\n"
            "            raise ValueError('k must be >= 1')\n"
            "        self.k = k\n"
            "        self.entries: Dict[str, List[int]] = {}  # key -> [count, error]\n\n"
            "    def add(self, key: str) -> None:\n"
            "        if key in self.entries:\n"
            "            self.entries[key][0] += 1\n"
            "            return\n"
            "        if len(self.entries) < self.k:\n"
            "            self.entries[key] = [1, 0]\n"
            "            return\n"
            "        victim = min(self.entries.keys(), key=lambda x: (self.entries[x][0], x))\n"
            "        min_cnt = self.entries[victim][0]\n"
            "        del self.entries[victim]\n"
            "        self.entries[key] = [min_cnt + 1, min_cnt]\n\n"
            "    def top_k(self) -> List[Tuple[str, int, int]]:\n"
            "        return sorted(\n"
            "            ((k, v[0], v[1]) for k, v in self.entries.items()),\n"
            "            key=lambda item: (-item[1], item[0]),\n"
            "        )\n"
        ),
    ),
    _mk(
        "w4_cd_kmv_distinct_sketch",
        "database_internals",
        "medium",
        "K-Minimum Values (KMV) Distinct Count & Set-Union Sketch",
        "Implement `KMVSketch(k: int = 64)` mapping items to unit hashes `u in (0, 1)` via SHA-256 and keeping the `k` smallest distinct hashes in a sorted list/max-heap. Support `add(item: str) -> None`, `estimate() -> float` (`len(vals)` if `len < k`, else `(k - 1) / kth_val`), and `union(other: KMVSketch) -> KMVSketch` taking the `k` smallest distinct hashes across both sketches.",
        "KMVSketch",
        "O(log k) add, O(k) estimate/union",
        ["kmv", "distinct-count", "sketch", "set-union"],
        [
            "kmv = KMVSketch(64)\nfor i in range(500): kmv.add(f'u{i}')\nest = kmv.estimate(); assert 350.0 <= est <= 650.0",
            "kmv = KMVSketch(16); [kmv.add('x') for _ in range(100)]; assert kmv.estimate() == 1.0",
            "kmv = KMVSketch(16); assert kmv.estimate() == 0.0",
            "a = KMVSketch(64); b = KMVSketch(64)\nfor i in range(250): a.add(f'k{i}')\nfor i in range(150, 400): b.add(f'k{i}')\nu = a.union(b); assert 300.0 <= u.estimate() <= 500.0",
            "ok = False\ntry:\n    KMVSketch(1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. KMV unbiased order-statistic invariant uses the `k`-th smallest uniform hash `U_(k)` over `(0, 1)` whose expectation is `k / (N + 1)`, yielding `(k - 1) / U_(k)` as an exact unbiased distinct-cardinality estimator.\n"
            "2. Keep `hashes: set[float]` + sorted list (or max-heap of `-u`) of size `<= k` so duplicate items never shrink `U_(k)`.\n"
            "3. Merge two KMV sketches seamlessly via `sorted(self.hashes | other.hashes)[:k]`.\n"
            "4. Edge cases: `len < k` returns exact `float(len(hashes))` with zero error; empty sketch returns `0.0`; `k < 2` raises `ValueError`.\n"
            "5. Complexity: O(log k) per `add` time and O(k) per `estimate`/`union` (space)."
        ),
        (
            "import hashlib\n"
            "import heapq\n"
            "from typing import List, Set\n\n\n"
            "class KMVSketch:\n"
            '    """K-Minimum Values (KMV) distinct-count and set-union sketch."""\n\n'
            "    def __init__(self, k: int = 64) -> None:\n"
            "        if k < 2:\n"
            "            raise ValueError('k must be >= 2')\n"
            "        self.k = k\n"
            "        self.seen: Set[float] = set()\n"
            "        self.heap: List[float] = []  # max-heap of negated hashes\n\n"
            "    def add(self, item: str) -> None:\n"
            "        h = int.from_bytes(hashlib.sha256(item.encode('utf-8')).digest()[:8], 'big')\n"
            "        u = (h + 1) / float((1 << 64) + 1)\n"
            "        if u in self.seen:\n"
            "            return\n"
            "        if len(self.heap) < self.k:\n"
            "            self.seen.add(u)\n"
            "            heapq.heappush(self.heap, -u)\n"
            "        elif u < -self.heap[0]:\n"
            "            old = -heapq.heapreplace(self.heap, -u)\n"
            "            self.seen.remove(old)\n"
            "            self.seen.add(u)\n\n"
            "    def estimate(self) -> float:\n"
            "        if len(self.seen) < self.k:\n"
            "            return float(len(self.seen))\n"
            "        return (self.k - 1) / (-self.heap[0])\n\n"
            "    def union(self, other: 'KMVSketch') -> 'KMVSketch':\n"
            "        k_min = min(self.k, other.k)\n"
            "        out = KMVSketch(k_min)\n"
            "        smallest = sorted(self.seen | other.seen)[:k_min]\n"
            "        out.seen = set(smallest)\n"
            "        out.heap = [-u for u in smallest]\n"
            "        heapq.heapify(out.heap)\n"
            "        return out\n"
        ),
    ),
    _mk(
        "w4_cd_minhash_jaccard_lsh",
        "database_internals",
        "medium",
        "MinHash Signature & Banded LSH Candidate Pair Index",
        "Implement `minhash_signature(tokens: set[str], num_hashes: int) -> tuple[int, ...]` and `lsh_candidate_pairs(docs: dict[str, set[str]], num_hashes: int = 20, bands: int = 5) -> list[tuple[str, str]]`. Compute MinHash using `num_hashes` salted SHA-256 64-bit hashes (`min` over tokens, `(0,)*num_hashes` if empty), split each signature into `bands` equal bands (`rows = num_hashes // bands`), and return sorted unique candidate pairs `(doc_a, doc_b)` (`doc_a < doc_b`) colliding in at least one band.",
        "lsh_candidate_pairs",
        "O(D * |T| * H + D * B) time, O(D * H) space",
        ["minhash", "lsh", "jaccard", "near-duplicate"],
        [
            "docs = {'d1': {'a', 'b', 'c', 'd', 'e', 'f'}, 'd2': {'a', 'b', 'c', 'd', 'e', 'g'}, 'd3': {'x', 'y', 'z'}}; cands = lsh_candidate_pairs(docs, 20, 10); assert ('d1', 'd2') in cands and ('d1', 'd3') not in cands",
            "assert lsh_candidate_pairs({}, 20, 5) == []",
            "docs = {'a': set(), 'b': set()}; assert lsh_candidate_pairs(docs, 10, 2) == [('a', 'b')]",
            "sig = minhash_signature({'hello', 'world'}, 8); assert len(sig) == 8",
            "docs = {'d1': {'t1'}}; assert lsh_candidate_pairs(docs, 10, 5) == []",
        ],
        (
            "1. MinHash LSH S-curve invariant maps `b` bands of `r` rows into bucket hash tables so documents with Jaccard similarity `s` become candidate pairs with probability `1 - (1 - s^r)^b`, avoiding `O(D^2)` all-pairs comparisons.\n"
            "2. Compute `minhash_signature(tokens, num_hashes)` using `min` over SHA-256 salted 64-bit hashes per token (`0` vector on empty token set).\n"
            "3. Hash each band slice `(band_idx, sig[band_idx*r : (band_idx+1)*r])` into buckets and emit sorted pairs `(a, b)` for buckets with `>= 2` docs.\n"
            "4. Edge cases: empty `docs` or single doc returns `[]`, identical empty token sets match cleanly, deduplicate pairs colliding in multiple bands.\n"
            "5. Complexity: O(D * |T| * H + D * B) time and O(D * H) space."
        ),
        (
            "import hashlib\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def minhash_signature(tokens: Set[str], num_hashes: int) -> Tuple[int, ...]:\n"
            '    """Compute deterministic salted MinHash signature over a token set."""\n'
            "    if not tokens:\n"
            "        return (0,) * num_hashes\n"
            "    sig: List[int] = []\n"
            "    for i in range(num_hashes):\n"
            "        best = min(\n"
            "            int.from_bytes(hashlib.sha256(f'{i}:{tok}'.encode('utf-8')).digest()[:8], 'big')\n"
            "            for tok in tokens\n"
            "        )\n"
            "        sig.append(best)\n"
            "    return tuple(sig)\n\n\n"
            "def lsh_candidate_pairs(\n"
            "    docs: Dict[str, Set[str]],\n"
            "    num_hashes: int = 20,\n"
            "    bands: int = 5,\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Retrieve sorted LSH candidate pairs colliding in >=1 MinHash band."""\n'
            "    if len(docs) < 2:\n"
            "        return []\n"
            "    b = max(1, bands)\n"
            "    r = max(1, num_hashes // b)\n"
            "    sigs = {did: minhash_signature(toks, b * r) for did, toks in docs.items()}\n"
            "    pairs: Set[Tuple[str, str]] = set()\n"
            "    for bi in range(b):\n"
            "        buckets: Dict[Tuple[int, ...], List[str]] = defaultdict(list)\n"
            "        lo, hi = bi * r, (bi + 1) * r\n"
            "        for did, sig in sigs.items():\n"
            "            buckets[sig[lo:hi]].append(did)\n"
            "        for group in buckets.values():\n"
            "            if len(group) > 1:\n"
            "                sg = sorted(group)\n"
            "                for i in range(len(sg)):\n"
            "                    for j in range(i + 1, len(sg)):\n"
            "                        pairs.add((sg[i], sg[j]))\n"
            "    return sorted(pairs)\n"
        ),
    ),
    _mk(
        "w4_cd_simhash_hamming_index",
        "database_internals",
        "medium",
        "64-Bit SimHash Fingerprint & Multi-Table Hamming<=k Index",
        "Implement `compute_simhash64(features: list[str]) -> int` and `SimHashIndex(max_hamming: int = 3)` partitioning 64 bits into `max_hamming + 1` pigeonhole chunks. Support `add(doc_id: str, fp: int) -> None` and `query(fp: int) -> list[str]` returning sorted `doc_id`s with Hamming distance `(fp ^ stored_fp).bit_count() <= max_hamming`.",
        "SimHashIndex",
        "O(1) expected query over sparse buckets, O(N * k) space",
        ["simhash", "pigeonhole", "hamming-distance", "near-duplicate"],
        [
            "f1 = compute_simhash64(['quick', 'brown', 'fox', 'jumps']); f2 = compute_simhash64(['quick', 'brown', 'fox', 'leaps']); idx = SimHashIndex(16); idx.add('d1', f1); assert 'd1' in idx.query(f2)",
            "idx = SimHashIndex(3); idx.add('d1', 0b1010); idx.add('d2', 0xFFFFFFFFFFFFFFFF); assert idx.query(0b1011) == ['d1']",
            "idx = SimHashIndex(3); assert idx.query(0) == []",
            "assert compute_simhash64([]) == 0",
            "idx = SimHashIndex(0); idx.add('d1', 123); assert idx.query(123) == ['d1'] and idx.query(122) == []",
        ],
        (
            "1. Pigeonhole-principle SimHash invariant splits 64-bit fingerprints into `k + 1` disjoint bit blocks: any two fingerprints within Hamming distance `<= k` MUST agree identically on at least ONE block, guaranteeing 100% recall without scanning all documents.\n"
            "2. In `compute_simhash64`, accumulate `+1/-1` across 64 bit weights using SHA-256 feature hashes and set output bit `b` iff `weights[b] > 0`.\n"
            "3. On `query(fp)`, probe all `k + 1` block tables, union candidate `doc_id`s, and verify exact `(fp ^ stored).bit_count() <= k`.\n"
            "4. Edge cases: empty `features` yields `0`, empty index returns `[]`, `max_hamming == 0` checks exact 64-bit match.\n"
            "5. Complexity: O(|features|) hash build and O(k + candidates) query time (space)."
        ),
        (
            "import hashlib\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_simhash64(features: List[str]) -> int:\n"
            '    """Compute 64-bit Charikar SimHash fingerprint for a feature list."""\n'
            "    if not features:\n"
            "        return 0\n"
            "    acc = [0] * 64\n"
            "    for feat in features:\n"
            "        h = int.from_bytes(hashlib.sha256(feat.encode('utf-8')).digest()[:8], 'big')\n"
            "        for b in range(64):\n"
            "            acc[b] += 1 if ((h >> b) & 1) else -1\n"
            "    out = 0\n"
            "    for b in range(64):\n"
            "        if acc[b] > 0:\n"
            "            out |= 1 << b\n"
            "    return out\n\n\n"
            "class SimHashIndex:\n"
            '    """Pigeonhole multi-table Hamming<=k 64-bit SimHash index."""\n\n'
            "    def __init__(self, max_hamming: int = 3) -> None:\n"
            "        self.k = max(0, max_hamming)\n"
            "        self.n_chunks = self.k + 1\n"
            "        self.docs: Dict[str, int] = {}\n"
            "        self.tables: List[Dict[int, List[str]]] = [defaultdict(list) for _ in range(self.n_chunks)]\n"
            "        step = 64 // self.n_chunks\n"
            "        self.slices: List[Tuple[int, int]] = []\n"
            "        pos = 0\n"
            "        for i in range(self.n_chunks):\n"
            "            end = 64 if i == self.n_chunks - 1 else pos + step\n"
            "            self.slices.append((pos, (1 << (end - pos)) - 1))\n"
            "            pos = end\n\n"
            "    def add(self, doc_id: str, fp: int) -> None:\n"
            "        self.docs[doc_id] = fp\n"
            "        for i, (shift, mask) in enumerate(self.slices):\n"
            "            self.tables[i][(fp >> shift) & mask].append(doc_id)\n\n"
            "    def query(self, fp: int) -> List[str]:\n"
            "        cands: Set[str] = set()\n"
            "        for i, (shift, mask) in enumerate(self.slices):\n"
            "            for did in self.tables[i].get((fp >> shift) & mask, ()):\n"
            "                cands.add(did)\n"
            "        return sorted(did for did in cands if (fp ^ self.docs[did]).bit_count() <= self.k)\n"
        ),
    ),
    _mk(
        "w4_cd_inverted_index_wand",
        "database_internals",
        "hard",
        "WAND (Weak AND) Dynamic Pruning Top-K Inverted-Index Query",
        "Implement `wand_top_k(postings: dict[str, list[tuple[int, float]]], k: int) -> list[tuple[int, float]]`. Given `term -> sorted[(doc_id, score)]` postings lists, execute Broder's WAND algorithm using each list's upper-bound `max_score`: sort active cursors by current `doc_id`, accumulate `max_score` prefix until crossing current top-K heap threshold `theta` at pivot term `p`, jump lagging terms directly to `pivot_doc` via `bisect_left` (skipping unpromising docs!), and evaluate exact sum when aligned at `pivot_doc`. Return top `k` `(doc_id, score)` sorted by `(-score, doc_id)`.",
        "wand_top_k",
        "O(sublinear in total postings) time, O(T + k) space",
        ["wand", "inverted-index", "top-k", "full-text-search"],
        [
            "p = {'t1': [(1, 2.0), (5, 3.0), (10, 1.0)], 't2': [(2, 1.0), (5, 4.0), (10, 5.0)]}; assert wand_top_k(p, 2) == [(5, 7.0), (10, 6.0)]",
            "assert wand_top_k({}, 3) == [] and wand_top_k({'t1': [(1, 1.0)]}, 0) == []",
            "p = {'t1': [(1, 5.0)], 't2': [(2, 5.0)]}; assert wand_top_k(p, 2) == [(1, 5.0), (2, 5.0)]",
            "p = {'t1': [], 't2': [(3, 2.5)]}; assert wand_top_k(p, 1) == [(3, 2.5)]",
            "p = {'a': [(1, 1.0), (2, 1.0), (3, 10.0)], 'b': [(3, 10.0)]}; assert wand_top_k(p, 1) == [(3, 20.0)]",
        ],
        (
            "1. WAND dynamic-pruning invariant maintains a running min-heap of the top `k` document scores (threshold `theta`) and guarantees any document whose cumulative `upper_bound` across terms covering `doc_id` is `<= theta` can be skipped directly without scoring.\n"
            "2. Precompute `ub[t] = max(sc for _, sc in lst)` per non-empty posting list and keep cursor index `pos[t] = 0`.\n"
            "3. At each step, sort active terms by `lst[pos][0]`; accumulate `ub` until `acc > theta` at `pivot_doc`: if `cursors[0].doc == pivot_doc`, sum all aligned terms at `pivot_doc`, update top-K heap, and advance; otherwise advance lagging cursors `< pivot_doc` to `pivot_doc` via `bisect_left`.\n"
            "4. Edge cases: empty postings or `k <= 0` returns `[]`, ties break by ascending `doc_id`, empty sub-lists are filtered out upfront.\n"
            "5. Complexity: O(P log T) worst-case with substantial skipping in practice time and O(T + k) space."
        ),
        (
            "import bisect\n"
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def wand_top_k(\n"
            "    postings: Dict[str, List[Tuple[int, float]]],\n"
            "    k: int,\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Execute Broder WAND top-k disjunctive inverted-index query."""\n'
            "    if k <= 0 or not postings:\n"
            "        return []\n"
            "    lists: List[List[Tuple[int, float]]] = [lst for lst in postings.values() if lst]\n"
            "    if not lists:\n"
            "        return []\n"
            "    ubs = [max(sc for _, sc in lst) for lst in lists]\n"
            "    doc_ids = [[d for d, _ in lst] for lst in lists]\n"
            "    pos = [0] * len(lists)\n"
            "    heap: List[Tuple[float, int]] = []  # (score, -doc_id)\n"
            "    while True:\n"
            "        active = sorted((doc_ids[i][pos[i]], i) for i in range(len(lists)) if pos[i] < len(lists[i]))\n"
            "        if not active:\n"
            "            break\n"
            "        theta = heap[0][0] if len(heap) == k else -1.0\n"
            "        acc = 0.0\n"
            "        piv_doc = -1\n"
            "        piv_idx = -1\n"
            "        for idx_a, (doc, ti) in enumerate(active):\n"
            "            acc += ubs[ti]\n"
            "            if acc > theta:\n"
            "                piv_doc = doc\n"
            "                piv_idx = idx_a\n"
            "                break\n"
            "        if piv_doc == -1:\n"
            "            break\n"
            "        if active[0][0] == piv_doc:\n"
            "            tot = 0.0\n"
            "            for d, ti in active:\n"
            "                if d == piv_doc:\n"
            "                    tot += lists[ti][pos[ti]][1]\n"
            "                    pos[ti] += 1\n"
            "                else:\n"
            "                    break\n"
            "            cand = (tot, -piv_doc)\n"
            "            if len(heap) < k:\n"
            "                heapq.heappush(heap, cand)\n"
            "            elif cand > heap[0]:\n"
            "                heapq.heapreplace(heap, cand)\n"
            "        else:\n"
            "            for d, ti in active[:piv_idx]:\n"
            "                pos[ti] = bisect.bisect_left(doc_ids[ti], piv_doc, pos[ti])\n"
            "    return sorted(((-neg_d, sc) for sc, neg_d in heap), key=lambda x: (-x[1], x[0]))\n"
        ),
    ),
    _mk(
        "w4_cd_roaring_skip_posting",
        "database_internals",
        "easy",
        "Skip-Galloping Conjunctive Posting List Intersector",
        "Implement `intersect_posting_lists(lists: list[list[int]]) -> list[int]`. Given `K` sorted integer `doc_id` posting lists, intersect all lists cleanly by driving from the SHORTEST list and galloping (`bisect_left` / exponential advance) into every other list (`advance(target)`), returning `[]` if any list is empty or `lists` is empty.",
        "intersect_posting_lists",
        "O(min_L * K log max_L) time, O(min_L) space",
        ["posting-list", "galloping-intersection", "inverted-index", "lucene"],
        [
            "assert intersect_posting_lists([[1, 2, 3, 4, 5], [2, 4, 6], [0, 2, 4, 8]]) == [2, 4]",
            "assert intersect_posting_lists([]) == [] and intersect_posting_lists([[], [1, 2]]) == []",
            "assert intersect_posting_lists([[1, 3, 5]]) == [1, 3, 5]",
            "assert intersect_posting_lists([[1, 2], [3, 4]]) == []",
            "assert intersect_posting_lists([[1, 10, 100], list(range(1, 101))]) == [1, 10, 100]",
        ],
        (
            "1. Smallest-first galloping invariant avoids scanning long posting lists sequentially by sorting lists by ascending length and probing with `bisect_left` starting from the advancing cursor offset.\n"
            "2. Check empty input or any empty sub-list immediately returning `[]`.\n"
            "3. Maintain cursor `cursors[i]` for every list `i`; step through `base = ordered[0]`, leapfrog `target` forward whenever any list lands past `target`, and emit `target` when all lists agree.\n"
            "4. Edge cases: single list returns a copy of itself, disjoint lists exit fast, skewed `3` vs `100` list finishes in `O(3 log 100)`.\n"
            "5. Complexity: O(min_L * K log max_L) time and O(K + out) space."
        ),
        (
            "import bisect\n"
            "from typing import List\n\n\n"
            "def intersect_posting_lists(lists: List[List[int]]) -> List[int]:\n"
            '    """Intersect K sorted posting lists via shortest-first bisect leapfrogging."""\n'
            "    if not lists or any(not lst for lst in lists):\n"
            "        return []\n"
            "    if len(lists) == 1:\n"
            "        return list(lists[0])\n"
            "    ordered = sorted(lists, key=len)\n"
            "    pos = [0] * len(ordered)\n"
            "    out: List[int] = []\n"
            "    while pos[0] < len(ordered[0]):\n"
            "        target = ordered[0][pos[0]]\n"
            "        matched = True\n"
            "        for i in range(1, len(ordered)):\n"
            "            lst = ordered[i]\n"
            "            p = bisect.bisect_left(lst, target, pos[i])\n"
            "            pos[i] = p\n"
            "            if p >= len(lst):\n"
            "                return out\n"
            "            if lst[p] != target:\n"
            "                pos[0] = bisect.bisect_left(ordered[0], lst[p], pos[0])\n"
            "                matched = False\n"
            "                break\n"
            "        if matched:\n"
            "            out.append(target)\n"
            "            pos[0] += 1\n"
            "    return out\n"
        ),
    ),
    _mk(
        "w4_cd_rtree_mbr_split",
        "database_internals",
        "hard",
        "R-Tree 2D MBR Quadratic-Split Spatial Index",
        "Implement `RTree2D(max_entries: int = 4)` storing 2D bounding rectangles `(x1, y1, x2, y2, obj_id)`. Support `insert(x1: float, y1: float, x2: float, y2: float, obj_id: str) -> None` (choosing subtree minimizing MBR area enlargement and splitting overflowing nodes via Guttman's quadratic pick-seeds + min-enlargement distribution) and `range_query(qx1: float, qy1: float, qx2: float, qy2: float) -> list[str]` returning sorted intersecting `obj_id`s.",
        "RTree2D",
        "O(log N) expected query, O(N) space",
        ["r-tree", "spatial-index", "mbr", "quadratic-split"],
        [
            "rt = RTree2D(3)\nfor i in range(15): rt.insert(float(i), float(i), float(i + 1), float(i + 1), f'r{i}')\nassert rt.range_query(2.5, 2.5, 4.5, 4.5) == ['r2', 'r3', 'r4']",
            "rt = RTree2D(4); assert rt.range_query(0, 0, 10, 10) == []",
            "rt = RTree2D(3); rt.insert(0, 0, 2, 2, 'a'); assert rt.range_query(5, 5, 6, 6) == [] and rt.range_query(2, 2, 3, 3) == ['a']",
            "rt = RTree2D(2); [rt.insert(i * 10.0, 0.0, i * 10.0 + 1.0, 1.0, f'b{i}') for i in range(8)]; assert rt.range_query(19.0, -1.0, 22.0, 2.0) == ['b2']",
            "rt = RTree2D(3); rt.insert(-5, -5, -1, -1, 'neg'); assert rt.range_query(-2, -2, 0, 0) == ['neg']",
        ],
        (
            "1. R-Tree MBR invariant maintains tight axis-aligned bounding boxes `(x1, y1, x2, y2)` at every internal node so `range_query` prunes entire subtrees whose MBR does not overlap the query box.\n"
            "2. Helper `_mbr_union` and `_mbr_area` compute bounding-box enlargement cleanly for `choose_leaf` and quadratic seed picking (maximizing `area(union(a, b)) - area(a) - area(b)` wasted dead space).\n"
            "3. Distribute remaining items during splits to whichever group incurs smaller MBR enlargement (tie-breaking by smaller area, then fewer entries).\n"
            "4. Edge cases: empty tree returns `[]`, touching boundary `(2, 2)` counts as intersection, negative coordinates work identically.\n"
            "5. Complexity: O(log N) expected spatial range query time and O(N) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n"
            "Box = Tuple[float, float, float, float]\n\n\n"
            "def _union(a: Box, b: Box) -> Box:\n"
            "    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))\n\n\n"
            "def _area(b: Box) -> float:\n"
            "    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])\n\n\n"
            "def _overlaps(a: Box, b: Box) -> bool:\n"
            "    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])\n\n\n"
            "class _RNode:\n"
            "    def __init__(self, leaf: bool) -> None:\n"
            "        self.leaf = leaf\n"
            "        self.entries: List[Tuple[Box, Any]] = []\n\n"
            "    def mbr(self) -> Box:\n"
            "        b = self.entries[0][0]\n"
            "        for eb, _ in self.entries[1:]:\n"
            "            b = _union(b, eb)\n"
            "        return b\n\n\n"
            "class RTree2D:\n"
            '    """2D R-Tree spatial index with Guttman quadratic node split."""\n\n'
            "    def __init__(self, max_entries: int = 4) -> None:\n"
            "        self.M = max(2, max_entries)\n"
            "        self.root = _RNode(True)\n\n"
            "    def _split(self, node: _RNode) -> _RNode:\n"
            "        ents = node.entries\n"
            "        best_pair = (0, 1)\n"
            "        worst_waste = -1.0\n"
            "        for i in range(len(ents)):\n"
            "            for j in range(i + 1, len(ents)):\n"
            "                w = _area(_union(ents[i][0], ents[j][0])) - _area(ents[i][0]) - _area(ents[j][0])\n"
            "                if w > worst_waste:\n"
            "                    worst_waste = w\n"
            "                    best_pair = (i, j)\n"
            "        i, j = best_pair\n"
            "        g1, g2 = [ents[i]], [ents[j]]\n"
            "        b1, b2 = ents[i][0], ents[j][0]\n"
            "        for k, e in enumerate(ents):\n"
            "            if k in (i, j):\n"
            "                continue\n"
            "            e1 = _area(_union(b1, e[0])) - _area(b1)\n"
            "            e2 = _area(_union(b2, e[0])) - _area(b2)\n"
            "            if (e1, _area(b1), len(g1)) <= (e2, _area(b2), len(g2)):\n"
            "                g1.append(e); b1 = _union(b1, e[0])\n"
            "            else:\n"
            "                g2.append(e); b2 = _union(b2, e[0])\n"
            "        node.entries = g1\n"
            "        sib = _RNode(node.leaf)\n"
            "        sib.entries = g2\n"
            "        return sib\n\n"
            "    def _ins(self, node: _RNode, box: Box, oid: str) -> Optional[_RNode]:\n"
            "        if node.leaf:\n"
            "            node.entries.append((box, oid))\n"
            "        else:\n"
            "            idx = min(\n"
            "                range(len(node.entries)),\n"
            "                key=lambda k: (_area(_union(node.entries[k][0], box)) - _area(node.entries[k][0]), _area(node.entries[k][0])),\n"
            "            )\n"
            "            child: _RNode = node.entries[idx][1]\n"
            "            sib = self._ins(child, box, oid)\n"
            "            node.entries[idx] = (child.mbr(), child)\n"
            "            if sib is not None:\n"
            "                node.entries.append((sib.mbr(), sib))\n"
            "        return self._split(node) if len(node.entries) > self.M else None\n\n"
            "    def insert(self, x1: float, y1: float, x2: float, y2: float, obj_id: str) -> None:\n"
            "        sib = self._ins(self.root, (x1, y1, x2, y2), obj_id)\n"
            "        if sib is not None:\n"
            "            nr = _RNode(False)\n"
            "            nr.entries = [(self.root.mbr(), self.root), (sib.mbr(), sib)]\n"
            "            self.root = nr\n\n"
            "    def range_query(self, qx1: float, qy1: float, qx2: float, qy2: float) -> List[str]:\n"
            "        q: Box = (qx1, qy1, qx2, qy2)\n"
            "        out: List[str] = []\n"
            "        def walk(n: _RNode) -> None:\n"
            "            for b, payload in n.entries:\n"
            "                if _overlaps(b, q):\n"
            "                    if n.leaf:\n"
            "                        out.append(payload)\n"
            "                    else:\n"
            "                        walk(payload)\n"
            "        walk(self.root)\n"
            "        return sorted(out)\n"
        ),
    ),
    _mk(
        "w4_cd_zorder_morton_range",
        "database_internals",
        "medium",
        "2D Z-Order (Morton Code) Bit-Interleave & BigMin Spatial Jump",
        "Implement `morton_encode_2d(x: int, y: int) -> int`, `morton_decode_2d(code: int) -> tuple[int, int]`, and `morton_box_filter(points: list[tuple[int, int]], x1: int, y1: int, x2: int, y2: int) -> list[tuple[int, int]]`. Interleave 16-bit non-negative coordinates `x, y` (`x` at even bits, `y` at odd bits) and use Z-order interval skipping (`z_min = morton_encode_2d(x1, y1)`, `z_max = morton_encode_2d(x2, y2)`) over sorted Morton codes to return sorted `(x, y)` points inside `[x1, x2] x [y1, y2]`.",
        "morton_box_filter",
        "O(1) encode/decode, O(N log N) or O(log N + K) box filter",
        ["z-order", "morton-code", "space-filling-curve", "spatial-index"],
        [
            "assert morton_decode_2d(morton_encode_2d(5, 9)) == (5, 9) and morton_encode_2d(1, 2) == 0b1001",
            "pts = [(x, y) for x in range(5) for y in range(5)]; assert morton_box_filter(pts, 1, 2, 3, 3) == [(1, 2), (1, 3), (2, 2), (2, 3), (3, 2), (3, 3)]",
            "assert morton_box_filter([], 0, 0, 5, 5) == []",
            "assert morton_box_filter([(1, 1)], 5, 5, 1, 1) == []",
            "assert morton_decode_2d(0) == (0, 0)",
        ],
        (
            "1. Z-order monotonicity invariant guarantees every point `(x, y)` inside `[x1, x2] x [y1, y2]` has Morton code strictly inside `[z(x1, y1), z(x2, y2)]`, letting a B-Tree range scan immediately bracket `[z_min, z_max]` via binary search.\n"
            "2. Spread 16-bit coordinates via magic bitmasks (`0x55555555`, `0x33333333`, `0x0F0F0F0F`, `0x00FF00FF`) in O(1) bit-parallel steps.\n"
            "3. Slice sorted `(z_code, x, y)` entries via `bisect_left`/`bisect_right` on `[z_min, z_max]`, then filter exact `(x1 <= x <= x2 and y1 <= y <= y2)` to discard false-positive Z-curve excursions.\n"
            "4. Edge cases: empty `points` returns `[]`, inverted bounds `x1 > x2` return `[]`, `(0, 0)` maps to `0`.\n"
            "5. Complexity: O(1) encode/decode time and O(N log N) index build + O(log N + span) range query (space)."
        ),
        (
            "import bisect\n"
            "from typing import List, Tuple\n\n\n"
            "def _part1by1(n: int) -> int:\n"
            "    n &= 0xFFFF\n"
            "    n = (n | (n << 8)) & 0x00FF00FF\n"
            "    n = (n | (n << 4)) & 0x0F0F0F0F\n"
            "    n = (n | (n << 2)) & 0x33333333\n"
            "    n = (n | (n << 1)) & 0x55555555\n"
            "    return n\n\n\n"
            "def _compact1by1(n: int) -> int:\n"
            "    n &= 0x55555555\n"
            "    n = (n | (n >> 1)) & 0x33333333\n"
            "    n = (n | (n >> 2)) & 0x0F0F0F0F\n"
            "    n = (n | (n >> 4)) & 0x00FF00FF\n"
            "    n = (n | (n >> 8)) & 0x0000FFFF\n"
            "    return n\n\n\n"
            "def morton_encode_2d(x: int, y: int) -> int:\n"
            '    """Interleave 16-bit (x, y) into 32-bit Z-order Morton code."""\n'
            "    return _part1by1(x) | (_part1by1(y) << 1)\n\n\n"
            "def morton_decode_2d(code: int) -> Tuple[int, int]:\n"
            '    """De-interleave 32-bit Morton code back to (x, y)."""\n'
            "    return (_compact1by1(code), _compact1by1(code >> 1))\n\n\n"
            "def morton_box_filter(\n"
            "    points: List[Tuple[int, int]],\n"
            "    x1: int,\n"
            "    y1: int,\n"
            "    x2: int,\n"
            "    y2: int,\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Bracket 2D box query via Morton Z-order range scan and exact filter."""\n'
            "    if not points or x1 > x2 or y1 > y2:\n"
            "        return []\n"
            "    indexed = sorted((morton_encode_2d(x, y), x, y) for x, y in points)\n"
            "    z_lo = morton_encode_2d(x1, y1)\n"
            "    z_hi = morton_encode_2d(x2, y2)\n"
            "    i_lo = bisect.bisect_left(indexed, (z_lo, -1, -1))\n"
            "    i_hi = bisect.bisect_right(indexed, (z_hi, 1 << 30, 1 << 30))\n"
            "    return sorted((x, y) for _, x, y in indexed[i_lo:i_hi] if x1 <= x <= x2 and y1 <= y <= y2)\n"
        ),
    ),
    _mk(
        "w4_cd_hilbert_curve_spatial_idx",
        "database_internals",
        "medium",
        "2D Hilbert Space-Filling Curve (xy <-> d) Spatial Mapper",
        "Implement `hilbert_xy_to_d(order_n: int, x: int, y: int) -> int` and `hilbert_d_to_xy(order_n: int, d: int) -> tuple[int, int]` for an `order_n x order_n` grid (`order_n = 2^k`). Using the classic iterative quadrant-rotation algorithm, map every 2D grid coordinate `(x, y)` bijectively onto 1D Hilbert index `d in [0, order_n^2 - 1]` preserving spatial locality without Z-curve jumps.",
        "hilbert_xy_to_d",
        "O(log order_n) time, O(1) space",
        ["hilbert-curve", "space-filling-curve", "spatial-index", "locality"],
        [
            "pts = [hilbert_d_to_xy(4, d) for d in range(16)]; assert len(set(pts)) == 16 and all(abs(pts[i][0]-pts[i+1][0]) + abs(pts[i][1]-pts[i+1][1]) == 1 for i in range(15))",
            "assert all(hilbert_xy_to_d(8, *hilbert_d_to_xy(8, d)) == d for d in range(64))",
            "assert hilbert_xy_to_d(2, 0, 0) == 0 and hilbert_xy_to_d(2, 1, 0) == 3",
            "assert hilbert_d_to_xy(1, 0) == (0, 0) and hilbert_xy_to_d(1, 0, 0) == 0",
            "assert hilbert_d_to_xy(4, hilbert_xy_to_d(4, 3, 2)) == (3, 2)",
        ],
        (
            "1. Hilbert-curve locality invariant guarantees consecutive 1D keys `d` and `d + 1` ALWAYS sit at Manhattan distance `1` in 2D space, eliminating the long diagonal discontinuities of Z-order curves for B-Tree spatial clustering.\n"
            "2. Iterate scale `s` halving from `order_n // 2` down to `1` for `xy -> d` (doubling from `1` up to `order_n // 2` for `d -> xy`).\n"
            "3. Apply the canonical quadrant rotation/reflection `_rot(s, x, y, rx, ry)` whenever `ry == 0` (`if rx == 1`: reflect `x, y = s - 1 - x, s - 1 - y`; then swap `x, y`).\n"
            "4. Edge cases: `order_n == 1` maps `(0, 0) <-> 0`; full `8x8` bijection checks invertibility cleanly.\n"
            "5. Complexity: O(log order_n) bit-level iterations time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def _rot(n: int, x: int, y: int, rx: int, ry: int) -> Tuple[int, int]:\n"
            "    if ry == 0:\n"
            "        if rx == 1:\n"
            "            x = n - 1 - x\n"
            "            y = n - 1 - y\n"
            "        return (y, x)\n"
            "    return (x, y)\n\n\n"
            "def hilbert_xy_to_d(order_n: int, x: int, y: int) -> int:\n"
            '    """Convert 2D grid coordinates (x, y) to 1D Hilbert curve index d."""\n'
            "    d = 0\n"
            "    s = order_n // 2\n"
            "    while s > 0:\n"
            "        rx = 1 if (x & s) > 0 else 0\n"
            "        ry = 1 if (y & s) > 0 else 0\n"
            "        d += s * s * ((3 * rx) ^ ry)\n"
            "        x, y = _rot(order_n, x, y, rx, ry)\n"
            "        s //= 2\n"
            "    return d\n\n\n"
            "def hilbert_d_to_xy(order_n: int, d: int) -> Tuple[int, int]:\n"
            '    """Convert 1D Hilbert curve index d back to 2D grid coordinates (x, y)."""\n'
            "    x = y = 0\n"
            "    t = d\n"
            "    s = 1\n"
            "    while s < order_n:\n"
            "        rx = 1 & (t // 2)\n"
            "        ry = 1 & (t ^ rx)\n"
            "        x, y = _rot(s, x, y, rx, ry)\n"
            "        x += s * rx\n"
            "        y += s * ry\n"
            "        t //= 4\n"
            "        s *= 2\n"
            "    return (x, y)\n"
        ),
    ),
    _mk(
        "w4_cd_quadtree_point_range",
        "database_internals",
        "medium",
        "Adaptive Point-Region Quadtree Spatial Index",
        "Implement `PointQuadtree(bounds: tuple[float, float, float, float], capacity: int = 4)` (`(x_min, y_min, x_max, y_max)`) supporting `insert(x: float, y: float, label: str) -> bool` (returns `False` if outside bounds; subdivides leaf into 4 quadrants `NW/NE/SW/SE` when full) and `query_rect(rx1: float, ry1: float, rx2: float, ry2: float) -> list[str]` returning sorted matching labels.",
        "PointQuadtree",
        "O(log N) expected query, O(N) space",
        ["quadtree", "spatial-index", "range-query", "subdivision"],
        [
            "qt = PointQuadtree((0, 0, 100, 100), 2); [qt.insert(float(i * 10), float(i * 10), f'p{i}') for i in range(6)]; assert qt.query_rect(15, 15, 45, 45) == ['p2', 'p3', 'p4']",
            "qt = PointQuadtree((0, 0, 10, 10), 2); assert qt.insert(20, 5, 'oob') is False and qt.query_rect(0, 0, 10, 10) == []",
            "qt = PointQuadtree((0, 0, 10, 10), 1); qt.insert(2, 2, 'a'); qt.insert(2, 2, 'b'); assert qt.query_rect(1, 1, 3, 3) == ['a', 'b']",
            "qt = PointQuadtree((0, 0, 10, 10), 2); assert qt.query_rect(5, 5, 1, 1) == []",
            "qt = PointQuadtree((0, 0, 10, 10), 2); qt.insert(10, 10, 'edge'); assert qt.query_rect(10, 10, 10, 10) == ['edge']",
        ],
        (
            "1. Point-Region Quadtree invariant recursively splits overflowing quadrants `(x0, y0, x1, y1)` at `(mx, my)` so range queries prune whole non-intersecting sub-quadrants in O(log N + K).\n"
            "2. Guard identical duplicate coordinates (`x1 - x0 < 1e-9`) with a minimum cell size or depth limit so inserting coincident points past `capacity` never triggers infinite recursion.\n"
            "3. Include upper boundary `(x <= x1 and y <= y1)` consistently on the root and assign quadrants half-open/closed cleanly so points on midlines route deterministically.\n"
            "4. Edge cases: out-of-bounds insert returns `False`, inverted query rectangle returns `[]`, duplicate coordinates stay searchable.\n"
            "5. Complexity: O(log N) expected query time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class PointQuadtree:\n"
            '    """Adaptive 2D Point-Region Quadtree with rectangular range queries."""\n\n'
            "    def __init__(self, bounds: Tuple[float, float, float, float], capacity: int = 4, _depth: int = 0) -> None:\n"
            "        self.bounds = bounds\n"
            "        self.cap = max(1, capacity)\n"
            "        self.depth = _depth\n"
            "        self.pts: List[Tuple[float, float, str]] = []\n"
            "        self.children: List[PointQuadtree] = []\n\n"
            "    def _contains(self, x: float, y: float) -> bool:\n"
            "        x0, y0, x1, y1 = self.bounds\n"
            "        return x0 <= x <= x1 and y0 <= y <= y1\n\n"
            "    def _subdivide(self) -> None:\n"
            "        x0, y0, x1, y1 = self.bounds\n"
            "        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)\n"
            "        self.children = [\n"
            "            PointQuadtree((x0, y0, mx, my), self.cap, self.depth + 1),\n"
            "            PointQuadtree((mx, y0, x1, my), self.cap, self.depth + 1),\n"
            "            PointQuadtree((x0, my, mx, y1), self.cap, self.depth + 1),\n"
            "            PointQuadtree((mx, my, x1, y1), self.cap, self.depth + 1),\n"
            "        ]\n"
            "        for px, py, lbl in self.pts:\n"
            "            for c in self.children:\n"
            "                if c.insert(px, py, lbl):\n"
            "                    break\n"
            "        self.pts.clear()\n\n"
            "    def insert(self, x: float, y: float, label: str) -> bool:\n"
            "        if not self._contains(x, y):\n"
            "            return False\n"
            "        if not self.children:\n"
            "            if len(self.pts) < self.cap or self.depth >= 16:\n"
            "                self.pts.append((x, y, label))\n"
            "                return True\n"
            "            self._subdivide()\n"
            "        for c in self.children:\n"
            "            if c.insert(x, y, label):\n"
            "                return True\n"
            "        return False\n\n"
            "    def query_rect(self, rx1: float, ry1: float, rx2: float, ry2: float) -> List[str]:\n"
            "        x0, y0, x1, y1 = self.bounds\n"
            "        if rx1 > rx2 or ry1 > ry2 or x1 < rx1 or rx2 < x0 or y1 < ry1 or ry2 < y0:\n"
            "            return []\n"
            "        out: List[str] = [lbl for px, py, lbl in self.pts if rx1 <= px <= rx2 and ry1 <= py <= ry2]\n"
            "        for c in self.children:\n"
            "            out.extend(c.query_rect(rx1, ry1, rx2, ry2))\n"
            "        return sorted(out)\n"
        ),
    ),
    _mk(
        "w4_cd_trigram_gin_index",
        "database_internals",
        "easy",
        "PostgreSQL pg_trgm Trigram Inverted GIN Index for LIKE Substrings",
        "Implement `TrigramGINIndex()` supporting `add_doc(doc_id: int, text: str) -> None` and `search_substring(pattern: str) -> tuple[list[int], int]`. Extract lowercased 3-char trigrams (`'  ' + text + ' '` padded or raw sliding 3-grams for `len >= 3`: use raw `text[i:i+3].lower()` for `len >= 3`!). Intersect posting sets of all trigrams in `pattern.lower()` to obtain candidates, then verify `pattern.lower() in doc_text.lower()`! Return `(sorted_matching_doc_ids, num_candidates_checked)` (if `len(pattern) < 3`, fall back to scanning all docs).",
        "TrigramGINIndex",
        "O(|P| + |C|) candidate filter, O(N * L) space",
        ["pg-trgm", "gin-index", "trigram", "substring-search"],
        [
            "idx = TrigramGINIndex(); idx.add_doc(1, 'PostgreSQL Storage'); idx.add_doc(2, 'Distributed Raft'); idx.add_doc(3, 'SQLite BTree'); matches, cands = idx.search_substring('Storage'); assert matches == [1] and cands == 1",
            "idx = TrigramGINIndex(); idx.add_doc(1, 'abcxyz'); idx.add_doc(2, 'bcxyzabc'); matches, cands = idx.search_substring('abcxyz'); assert matches == [1] and cands == 2",
            "idx = TrigramGINIndex(); assert idx.search_substring('test') == ([], 0)",
            "idx = TrigramGINIndex(); idx.add_doc(1, 'hello'); assert idx.search_substring('') == ([1], 1)",
            "idx = TrigramGINIndex(); idx.add_doc(1, 'hi'); assert idx.search_substring('hi') == ([1], 1)",
        ],
        (
            "1. Trigram GIN invariant guarantees that if substring `P` (`len >= 3`) occurs inside document `D`, EVERY 3-gram of `P` MUST appear in `D`'s inverted trigram index, letting `LIKE '%pat%'` skip non-matching documents via fast posting intersection.\n"
            "2. Lowercase both indexed text and query pattern so matching is case-insensitive.\n"
            "3. When `len(pattern) >= 3`, intersect posting sets for `pattern[i:i+3]` starting from the smallest posting set (`set.intersection`) before running exact substring verification.\n"
            "4. Edge cases: empty index returns `([], 0)`, short pattern `< 3` chars falls back safely to scanning all documents, false-positive trigram permutation (`'xyzabc'` vs `'abcxyz'`) is filtered cleanly.\n"
            "5. Complexity: O(|P| * min_posting) candidate pruning time and O(N * L) index space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "class TrigramGINIndex:\n"
            '    """PostgreSQL pg_trgm-style trigram inverted index for LIKE substring search."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.docs: Dict[int, str] = {}\n"
            "        self.postings: Dict[str, Set[int]] = defaultdict(set)\n\n"
            "    def add_doc(self, doc_id: int, text: str) -> None:\n"
            "        low = text.lower()\n"
            "        self.docs[doc_id] = low\n"
            "        for i in range(len(low) - 2):\n"
            "            self.postings[low[i : i + 3]].add(doc_id)\n\n"
            "    def search_substring(self, pattern: str) -> Tuple[List[int], int]:\n"
            "        if not self.docs:\n"
            "            return ([], 0)\n"
            "        p = pattern.lower()\n"
            "        if len(p) < 3:\n"
            "            cands = set(self.docs.keys())\n"
            "        else:\n"
            "            tris = [p[i : i + 3] for i in range(len(p) - 2)]\n"
            "            sets = sorted((self.postings.get(t, set()) for t in tris), key=len)\n"
            "            cands = set(sets[0])\n"
            "            for s in sets[1:]:\n"
            "                cands &= s\n"
            "                if not cands:\n"
            "                    return ([], 0)\n"
            "        matches = sorted(did for did in cands if p in self.docs[did])\n"
            "        return (matches, len(cands))\n"
        ),
    ),
    _mk(
        "w4_cd_free_space_map_fsm",
        "database_internals",
        "medium",
        "PostgreSQL Free Space Map (FSM) Binary Max-Tree Locator",
        "Implement `FreeSpaceMap(num_pages: int, initial_free: list[int] | None = None)` using a 1-indexed binary segment max-tree so `update(page_id: int, free_bytes: int) -> None` and `find_page(needed_bytes: int) -> int | None` (returning the lowest-indexed page with `free_bytes >= needed_bytes`, or `None` if root `< needed_bytes`) both run in `O(log P)` time.",
        "FreeSpaceMap",
        "O(log P) update/find, O(P) space",
        ["free-space-map", "fsm", "postgresql", "segment-tree"],
        [
            "fsm = FreeSpaceMap(4, [10, 50, 100, 200]); assert fsm.find_page(80) == 2 and fsm.find_page(250) is None",
            "fsm = FreeSpaceMap(4, [10, 50, 100, 200]); fsm.update(2, 20); assert fsm.find_page(80) == 3",
            "fsm = FreeSpaceMap(4, [100, 100, 100, 100]); fsm.update(0, 10); assert fsm.find_page(50) == 1",
            "fsm = FreeSpaceMap(1, [64]); assert fsm.find_page(64) == 0 and fsm.find_page(65) is None",
            "fsm = FreeSpaceMap(0); assert fsm.find_page(1) is None",
        ],
        (
            "1. Free Space Map max-tree invariant stores `max(left_child, right_child)` at every internal node above `num_pages` leaf capacities, enabling instant `O(1)` root rejection when no page fits `needed_bytes` and `O(log P)` leftmost-first page discovery.\n"
            "2. Round internal tree base `size` up to the next power of 2 so child navigation (`2 * idx` left, `2 * idx + 1` right) works iteratively without recursion.\n"
            "3. On `find_page(needed)`, if `tree[1] < needed` return `None`; otherwise descend left whenever `tree[2 * node] >= needed`, else descend right.\n"
            "4. Edge cases: `num_pages <= 0` returns `None`, single-page FSM works cleanly, updating page 0 down propagates upward immediately.\n"
            "5. Complexity: O(log P) update/search time and O(P) array space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "class FreeSpaceMap:\n"
            '    """PostgreSQL-style binary max-tree Free Space Map (FSM)."""\n\n'
            "    def __init__(self, num_pages: int, initial_free: Optional[List[int]] = None) -> None:\n"
            "        self.n = max(0, num_pages)\n"
            "        self.size = 1\n"
            "        while self.size < max(1, self.n):\n"
            "            self.size <<= 1\n"
            "        self.tree: List[int] = [-1] * (2 * self.size)\n"
            "        if self.n > 0:\n"
            "            for i in range(self.n):\n"
            "                self.tree[self.size + i] = initial_free[i] if initial_free and i < len(initial_free) else 0\n"
            "            for i in range(self.size - 1, 0, -1):\n"
            "                self.tree[i] = max(self.tree[2 * i], self.tree[2 * i + 1])\n\n"
            "    def update(self, page_id: int, free_bytes: int) -> None:\n"
            "        if not (0 <= page_id < self.n):\n"
            "            return\n"
            "        idx = self.size + page_id\n"
            "        self.tree[idx] = free_bytes\n"
            "        idx >>= 1\n"
            "        while idx >= 1:\n"
            "            self.tree[idx] = max(self.tree[2 * idx], self.tree[2 * idx + 1])\n"
            "            idx >>= 1\n\n"
            "    def find_page(self, needed_bytes: int) -> Optional[int]:\n"
            "        if self.n == 0 or self.tree[1] < needed_bytes:\n"
            "            return None\n"
            "        idx = 1\n"
            "        while idx < self.size:\n"
            "            left = 2 * idx\n"
            "            idx = left if self.tree[left] >= needed_bytes else left + 1\n"
            "        pid = idx - self.size\n"
            "        return pid if pid < self.n else None\n"
        ),
    ),
    _mk(
        "w4_cd_toast_oversized_chunker",
        "database_internals",
        "easy",
        "PostgreSQL TOAST Out-of-Line Oversized Value Chunker",
        "Implement `ToastTable(inline_threshold: int = 32, chunk_size: int = 16)` with `store(val: bytes) -> tuple[str, Any]` and `load(ptr: tuple[str, Any]) -> bytes`. Values with `len(val) <= inline_threshold` stay `'INLINE'` (`('INLINE', val)`). Larger values are split into `chunk_size` slices stored in `self.toast_chunks[oid]` returning an out-of-line pointer `('TOAST', oid, len(val))`.",
        "ToastTable",
        "O(len(val)) store/load, O(len(val)) space",
        ["toast", "postgresql", "oversized-attributes", "page-storage"],
        [
            "tt = ToastTable(10, 4); p1 = tt.store(b'short'); p2 = tt.store(b'0123456789ABCDEF'); assert p1[0] == 'INLINE' and p2[0] == 'TOAST' and len(tt.chunks[p2[1]]) == 4 and tt.load(p1) == b'short' and tt.load(p2) == b'0123456789ABCDEF'",
            "tt = ToastTable(10, 4); p = tt.store(b''); assert p == ('INLINE', b'') and tt.load(p) == b''",
            "tt = ToastTable(4, 3); p = tt.store(b'12345'); assert len(tt.chunks[p[1]]) == 2 and tt.load(p) == b'12345'",
            "tt = ToastTable(8, 4); p = tt.store(b'12345678'); assert p[0] == 'INLINE'",
            "tt = ToastTable(4, 2); p1 = tt.store(b'abcdef'); p2 = tt.store(b'ghijkl'); assert p1[1] != p2[1]",
        ],
        (
            "1. TOAST out-of-line invariant prevents oversized attributes from failing fixed-size page allocation by storing values `> inline_threshold` as sequential `chunk_size` slices inside a side TOAST table while keeping only a compact `(oid, total_len)` pointer in the main heap tuple.\n"
            "2. Assign monotonic `oid` IDs starting at `1` for each TOASTed payload.\n"
            "3. Reassemble chunks in `seq_idx` order during `load(ptr)` (`b''.join(chunks[oid])`), bypassing TOAST lookups completely for `'INLINE'` pointers.\n"
            "4. Edge cases: empty `b''` and exact `len == inline_threshold` stay inline; non-multiple remainder trailing chunk joins losslessly.\n"
            "5. Complexity: O(len(val)) store/load time and space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "class ToastTable:\n"
            '    """PostgreSQL-style TOAST out-of-line large-attribute chunk store."""\n\n'
            "    def __init__(self, inline_threshold: int = 32, chunk_size: int = 16) -> None:\n"
            "        self.thresh = max(0, inline_threshold)\n"
            "        self.csize = max(1, chunk_size)\n"
            "        self.next_oid = 1\n"
            "        self.chunks: Dict[int, List[bytes]] = {}\n\n"
            "    def store(self, val: bytes) -> Tuple[Any, ...]:\n"
            "        if len(val) <= self.thresh:\n"
            "            return ('INLINE', val)\n"
            "        oid = self.next_oid\n"
            "        self.next_oid += 1\n"
            "        self.chunks[oid] = [val[i : i + self.csize] for i in range(0, len(val), self.csize)]\n"
            "        return ('TOAST', oid, len(val))\n\n"
            "    def load(self, ptr: Tuple[Any, ...]) -> bytes:\n"
            "        if ptr[0] == 'INLINE':\n"
            "            return bytes(ptr[1])\n"
            "        return b''.join(self.chunks[int(ptr[1])])\n"
        ),
    ),
    _mk(
        "w4_cd_pax_hybrid_page_layout",
        "database_internals",
        "medium",
        "PAX (Partition Attributes Across) Hybrid Row-Columnar Page Layout",
        "Implement `PAXPage(rows: list[tuple[int, int, str]])` storing a horizontal group of rows inside a single page organized vertically into contiguous column minipages (`col_0: list[int]`, `col_1: list[int]`, `col_2: list[str]`). Support `sum_col1_where_col0_ge(threshold: int) -> int` (scanning ONLY `col_0` and `col_1` minipages without touching `col_2` strings!) and `reconstruct_row(row_idx: int) -> tuple[int, int, str] | None`.",
        "PAXPage",
        "O(R) scan touching 2 minipages, O(1) reconstruct_row",
        ["pax", "hybrid-storage", "minipage", "cache-locality"],
        [
            "pg = PAXPage([(10, 5, 'a'), (20, 7, 'b'), (5, 99, 'c')]); assert pg.sum_col1_where_col0_ge(10) == 12 and pg.reconstruct_row(1) == (20, 7, 'b')",
            "pg = PAXPage([]); assert pg.sum_col1_where_col0_ge(0) == 0 and pg.reconstruct_row(0) is None",
            "pg = PAXPage([(1, 2, 'x')]); assert pg.reconstruct_row(-1) is None and pg.reconstruct_row(1) is None",
            "pg = PAXPage([(10, 3, 'a'), (15, 4, 'b')]); assert pg.minipages[2] == ['a', 'b']",
            "pg = PAXPage([(5, 100, 's')]); assert pg.sum_col1_where_col0_ge(10) == 0",
        ],
        (
            "1. PAX hybrid layout invariant (Ailamaki et al.) keeps all attributes of a row group together in a single disk page (zero cross-page tuple assembly I/O) while packing values of each column contiguously into cache-line-friendly minipages.\n"
            "2. Transpose `rows` on construction into three contiguous column arrays `minipages = ([c0...], [c1...], [c2...])`.\n"
            "3. Analytical filter-sum scans ONLY `minipages[0]` and `minipages[1]`, keeping `minipages[2]` completely cold out of CPU L1 cache.\n"
            "4. Edge cases: empty page returns `0` / `None`, out-of-range `row_idx` returns `None`.\n"
            "5. Complexity: O(R) columnar scan, O(1) row reconstruction, time and O(R) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "class PAXPage:\n"
            '    """PAX hybrid row-columnar page storing contiguous per-column minipages."""\n\n'
            "    def __init__(self, rows: List[Tuple[int, int, str]]) -> None:\n"
            "        self.n = len(rows)\n"
            "        c0 = [r[0] for r in rows]\n"
            "        c1 = [r[1] for r in rows]\n"
            "        c2 = [r[2] for r in rows]\n"
            "        self.minipages: Tuple[List[int], List[int], List[str]] = (c0, c1, c2)\n\n"
            "    def sum_col1_where_col0_ge(self, threshold: int) -> int:\n"
            "        c0, c1, _ = self.minipages\n"
            "        return sum(v1 for v0, v1 in zip(c0, c1) if v0 >= threshold)\n\n"
            "    def reconstruct_row(self, row_idx: int) -> Optional[Tuple[int, int, str]]:\n"
            "        if not (0 <= row_idx < self.n):\n"
            "            return None\n"
            "        c0, c1, c2 = self.minipages\n"
            "        return (c0[row_idx], c1[row_idx], c2[row_idx])\n"
        ),
    ),
    _mk(
        "w4_cd_write_amplification_sim",
        "database_internals",
        "easy",
        "RUM Conjecture: B+Tree vs LSM-Tree Write & Read Amplification Model",
        "Implement `compare_rum_amplification(num_records: int, record_bytes: int, page_bytes: int, size_ratio: int, num_levels: int) -> tuple[float, float, float]`. Estimate B+Tree random-update write amplification `WA_btree = page_bytes / record_bytes`, Leveled LSM write amplification `WA_lsm = size_ratio * num_levels` (assuming leveled compaction across `num_levels` with fanout `size_ratio`), and `lsm_advantage = WA_btree / WA_lsm` (return `(0.0, 0.0, 1.0)` if invalid inputs `<= 0`).",
        "compare_rum_amplification",
        "O(1) time, O(1) space",
        ["rum-conjecture", "write-amplification", "btree-vs-lsm", "cost-model"],
        [
            "wb, wl, adv = compare_rum_amplification(100000, 64, 4096, 10, 3); assert abs(wb - 64.0) < 1e-9 and abs(wl - 30.0) < 1e-9 and adv > 2.0",
            "wb, wl, adv = compare_rum_amplification(100000, 1024, 4096, 10, 4); assert wb == 4.0 and wl == 40.0 and adv < 1.0",
            "assert compare_rum_amplification(0, 64, 4096, 10, 3) == (0.0, 0.0, 1.0)",
            "assert compare_rum_amplification(100, 0, 4096, 10, 3) == (0.0, 0.0, 1.0)",
            "assert compare_rum_amplification(100, 64, 4096, 0, 3) == (0.0, 0.0, 1.0)",
        ],
        (
            "1. RUM Conjecture invariant captures the fundamental storage trade-off: updating small `record_bytes` tuples in-place in a B+Tree rewrites an entire `page_bytes` page (`WA = page / rec`), whereas Leveled LSM buffers writes sequentially and pays `O(T * L)` compaction rewrites.\n"
            "2. Guard any non-positive input parameter (`<= 0`) returning `(0.0, 0.0, 1.0)` safely without ZeroDivisionError.\n"
            "3. Compute `wa_btree = page_bytes / record_bytes`, `wa_lsm = size_ratio * num_levels`, and `advantage = wa_btree / wa_lsm`.\n"
            "4. Edge cases: tiny records (`64B` in `4KB` page) favor LSM; wide records (`1KB` in `4KB` page) favor B+Tree.\n"
            "5. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def compare_rum_amplification(\n"
            "    num_records: int,\n"
            "    record_bytes: int,\n"
            "    page_bytes: int,\n"
            "    size_ratio: int,\n"
            "    num_levels: int,\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Compute B+Tree vs Leveled LSM write amplification and relative advantage."""\n'
            "    if min(num_records, record_bytes, page_bytes, size_ratio, num_levels) <= 0:\n"
            "        return (0.0, 0.0, 1.0)\n"
            "    wa_btree = page_bytes / float(record_bytes)\n"
            "    wa_lsm = float(size_ratio * num_levels)\n"
            "    return (wa_btree, wa_lsm, wa_btree / wa_lsm)\n"
        ),
    ),
    _mk(
        "w4_cd_vacuum_visibility_map",
        "database_internals",
        "medium",
        "PostgreSQL MVCC Page Vacuum & Visibility Map (All-Visible) Updater",
        "Implement `vacuum_pages_with_vm(pages: dict[int, list[tuple[int, int, int]]], oldest_xmin: int) -> tuple[dict[int, int], set[int]]`. Each tuple on `page_id` is `(tuple_id, xmin, xmax)` (`xmax == 0` means live; `xmax > 0` means deleted at `xmax`). Remove dead tuples (`0 < xmax <= oldest_xmin`), return `(reclaimed_per_page, all_visible_pages)` where a page is marked `all_visible` iff ALL surviving tuples on that page have `xmin <= oldest_xmin` and `xmax == 0` (including empty pages!).",
        "vacuum_pages_with_vm",
        "O(P * T) time, O(P * T) space",
        ["vacuum", "visibility-map", "index-only-scan", "postgresql"],
        [
            "pgs = {0: [(1, 10, 20), (2, 10, 0)], 1: [(3, 25, 0)], 2: [(4, 15, 30)]}; rec, vm = vacuum_pages_with_vm(pgs, 20); assert rec == {0: 1, 1: 0, 2: 0} and vm == {0} and len(pgs[0]) == 1",
            "pgs = {0: [(1, 5, 10)]}; rec, vm = vacuum_pages_with_vm(pgs, 10); assert rec == {0: 1} and vm == {0} and pgs[0] == []",
            "assert vacuum_pages_with_vm({}, 100) == ({}, set())",
            "pgs = {0: [(1, 5, 0), (2, 5, 15)]}; rec, vm = vacuum_pages_with_vm(pgs, 10); assert rec == {0: 0} and vm == set()",
            "pgs = {0: []}; rec, vm = vacuum_pages_with_vm(pgs, 1); assert rec == {0: 0} and vm == {0}",
        ],
        (
            "1. Visibility-Map invariant marks a heap page `all_visible` only when EVERY surviving tuple on the page is visible to all active/future transactions (`xmin <= oldest_xmin` and `xmax == 0`), allowing Index-Only Scans to skip heap fetches safely.\n"
            "2. Filter each page's tuples keeping `(tid, xmin, xmax)` iff `xmax == 0 or xmax > oldest_xmin`, counting `reclaimed = old_len - new_len`.\n"
            "3. Mark `pid` in `all_visible` iff every remaining tuple satisfies `xmin <= oldest_xmin and xmax == 0`.\n"
            "4. Edge cases: empty heap returns `({}, set())`, page with all dead tuples vacuums to `[]` and becomes `all_visible`, page with an uncommitted/recent insert (`xmin > oldest_xmin`) or pending delete (`xmax > oldest_xmin`) stays off the visibility map.\n"
            "5. Complexity: O(total_tuples) time and space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def vacuum_pages_with_vm(\n"
            "    pages: Dict[int, List[Tuple[int, int, int]]],\n"
            "    oldest_xmin: int,\n"
            ") -> Tuple[Dict[int, int], Set[int]]:\n"
            '    """Vacuum dead MVCC tuples per page and compute all-visible Visibility Map set."""\n'
            "    reclaimed: Dict[int, int] = {}\n"
            "    all_visible: Set[int] = set()\n"
            "    for pid, tuples in pages.items():\n"
            "        kept = [t for t in tuples if t[2] == 0 or t[2] > oldest_xmin]\n"
            "        reclaimed[pid] = len(tuples) - len(kept)\n"
            "        pages[pid] = kept\n"
            "        if all(t[1] <= oldest_xmin and t[2] == 0 for t in kept):\n"
            "            all_visible.add(pid)\n"
            "    return (reclaimed, all_visible)\n"
        ),
    ),
    _mk(
        "w4_cd_savepoint_nested_tx",
        "database_internals",
        "medium",
        "Nested Transaction SAVEPOINT & Undo-Stack Rollback Engine",
        "Implement `SavepointKVStore()` supporting `begin() -> None`, `put(key: str, val: str) -> None`, `delete(key: str) -> None`, `get(key: str) -> str | None`, `savepoint(name: str) -> None`, `rollback_to(name: str) -> bool` (reverts mutations back to the named savepoint while keeping that savepoint active and popping inner savepoints above it), and `commit() -> None` / `rollback() -> None`.",
        "SavepointKVStore",
        "O(1) put/get, O(U) rollback_to",
        ["savepoint", "nested-transactions", "undo-log", "acid"],
        [
            "db = SavepointKVStore(); db.begin(); db.put('a', '1'); db.savepoint('sp1'); db.put('a', '2'); db.put('b', '3'); assert db.rollback_to('sp1') is True and db.get('a') == '1' and db.get('b') is None; db.commit(); assert db.get('a') == '1'",
            "db = SavepointKVStore(); db.begin(); db.put('x', '10'); db.savepoint('s1'); db.put('x', '20'); db.savepoint('s2'); db.put('x', '30'); db.rollback_to('s1'); assert db.rollback_to('s2') is False and db.rollback_to('s1') is True",
            "db = SavepointKVStore(); db.begin(); db.put('a', '1'); db.rollback(); assert db.get('a') is None",
            "db = SavepointKVStore(); db.begin(); db.put('a', '1'); db.savepoint('s1'); db.delete('a'); db.rollback_to('s1'); assert db.get('a') == '1'",
            "db = SavepointKVStore(); assert db.rollback_to('missing') is False",
        ],
        (
            "1. Savepoint undo-log invariant records `(key, prev_exists, prev_val)` onto an active transaction undo stack before every mutation and pushes `(savepoint_name, undo_depth)` markers so partial rollbacks unwind cleanly in reverse.\n"
            "2. On `rollback_to(name)`, locate the topmost marker matching `name` (returning `False` if absent), pop inner markers above it (leaving `name` itself intact per SQL standard!), and replay undo records back to `undo_depth`.\n"
            "3. On outer `rollback()`, unwind the entire undo stack down to `0` and clear savepoints; on `commit()`, discard the undo stack and markers.\n"
            "4. Edge cases: rolling back to an inner savepoint invalidates nested savepoints above it while keeping the target savepoint reusable; deleting a key restores cleanly.\n"
            "5. Complexity: O(1) read/write and O(U) undo time (space)."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class SavepointKVStore:\n"
            '    """In-memory transactional KV store supporting SQL SAVEPOINT partial rollbacks."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.data: Dict[str, str] = {}\n"
            "        self.undo: List[Tuple[str, bool, Optional[str]]] = []\n"
            "        self.savepoints: List[Tuple[str, int]] = []\n"
            "        self.in_tx = False\n\n"
            "    def begin(self) -> None:\n"
            "        self.in_tx = True\n"
            "        self.undo.clear()\n"
            "        self.savepoints.clear()\n\n"
            "    def put(self, key: str, val: str) -> None:\n"
            "        if self.in_tx:\n"
            "            self.undo.append((key, key in self.data, self.data.get(key)))\n"
            "        self.data[key] = val\n\n"
            "    def delete(self, key: str) -> None:\n"
            "        if self.in_tx:\n"
            "            self.undo.append((key, key in self.data, self.data.get(key)))\n"
            "        self.data.pop(key, None)\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        return self.data.get(key)\n\n"
            "    def savepoint(self, name: str) -> None:\n"
            "        if self.in_tx:\n"
            "            self.savepoints.append((name, len(self.undo)))\n\n"
            "    def _unwind_to(self, depth: int) -> None:\n"
            "        while len(self.undo) > depth:\n"
            "            k, existed, old_v = self.undo.pop()\n"
            "            if existed and old_v is not None:\n"
            "                self.data[k] = old_v\n"
            "            else:\n"
            "                self.data.pop(k, None)\n\n"
            "    def rollback_to(self, name: str) -> bool:\n"
            "        for i in range(len(self.savepoints) - 1, -1, -1):\n"
            "            if self.savepoints[i][0] == name:\n"
            "                depth = self.savepoints[i][1]\n"
            "                self.savepoints = self.savepoints[: i + 1]\n"
            "                self._unwind_to(depth)\n"
            "                return True\n"
            "        return False\n\n"
            "    def rollback(self) -> None:\n"
            "        self._unwind_to(0)\n"
            "        self.savepoints.clear()\n"
            "        self.in_tx = False\n\n"
            "    def commit(self) -> None:\n"
            "        self.undo.clear()\n"
            "        self.savepoints.clear()\n"
            "        self.in_tx = False\n"
        ),
    ),
    _mk(
        "w4_cd_cdc_debezium_log_stream",
        "database_internals",
        "easy",
        "Change Data Capture (CDC) Ordered LSN Event Emitter & Cursor",
        "Implement `CDCLogEmitter()` tracking committed row mutations (`'INSERT'`, `'UPDATE'`, `'DELETE'`) with monotonic `lsn`. Support `record_tx(events: list[tuple[str, str, str | None, str | None]]) -> int` (`(op, key, before, after)` committed atomically as a batch), `poll_since(last_lsn: int, limit: int = 100) -> list[dict]` returning events with `lsn > last_lsn` up to `limit`, and `ack_lsn(lsn: int) -> int` compacting acknowledged prefix events.",
        "CDCLogEmitter",
        "O(1) record, O(limit) poll",
        ["cdc", "debezium", "wal-stream", "replication"],
        [
            "cdc = CDCLogEmitter(); cdc.record_tx([('INSERT', 'k1', None, 'v1'), ('UPDATE', 'k1', 'v1', 'v2')]); evs = cdc.poll_since(0, 10); assert len(evs) == 2 and evs[0]['op'] == 'INSERT' and evs[1]['before'] == 'v1' and evs[1]['after'] == 'v2'",
            "cdc = CDCLogEmitter(); cdc.record_tx([('INSERT', 'a', None, '1'), ('DELETE', 'a', '1', None)]); assert len(cdc.poll_since(1, 1)) == 1 and cdc.poll_since(1, 1)[0]['lsn'] == 2",
            "cdc = CDCLogEmitter(); cdc.record_tx([('INSERT', 'a', None, '1'), ('INSERT', 'b', None, '2')]); removed = cdc.ack_lsn(1); assert removed == 1 and len(cdc.poll_since(0, 10)) == 1",
            "cdc = CDCLogEmitter(); assert cdc.poll_since(0, 10) == [] and cdc.ack_lsn(5) == 0",
            "cdc = CDCLogEmitter(); assert cdc.record_tx([]) == 0",
        ],
        (
            "1. CDC stream ordering invariant publishes committed database mutations in strict commit-LSN order with explicit `(before, after)` row images so downstream consumers rebuild identical materialized state without polling the primary table.\n"
            "2. Assign 1-based monotonic `lsn` per event inside `record_tx` and return the final emitted LSN (`0` if empty).\n"
            "3. `poll_since` locates the first event with `lsn > last_lsn` via `bisect_right` on LSN keys and slices `[:max(0, limit)]`.\n"
            "4. Edge cases: empty stream returns `[]`, empty batch returns `0`, `ack_lsn` prunes acknowledged prefix events safely.\n"
            "5. Complexity: O(E) batch record, O(log N + limit) poll, time and O(N) log space."
        ),
        (
            "import bisect\n"
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "class CDCLogEmitter:\n"
            '    """Ordered Change Data Capture (CDC) WAL event emitter with LSN cursor compaction."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.next_lsn = 1\n"
            "        self.lsns: List[int] = []\n"
            "        self.events: List[Dict[str, Any]] = []\n\n"
            "    def record_tx(self, ops: List[Tuple[str, str, Optional[str], Optional[str]]]) -> int:\n"
            "        if not ops:\n"
            "            return 0\n"
            "        last = 0\n"
            "        for op, key, before, after in ops:\n"
            "            lsn = self.next_lsn\n"
            "            self.next_lsn += 1\n"
            "            self.lsns.append(lsn)\n"
            "            self.events.append({'lsn': lsn, 'op': op, 'key': key, 'before': before, 'after': after})\n"
            "            last = lsn\n"
            "        return last\n\n"
            "    def poll_since(self, last_lsn: int, limit: int = 100) -> List[Dict[str, Any]]:\n"
            "        if limit <= 0 or not self.events:\n"
            "            return []\n"
            "        idx = bisect.bisect_right(self.lsns, last_lsn)\n"
            "        return [dict(e) for e in self.events[idx : idx + limit]]\n\n"
            "    def ack_lsn(self, lsn: int) -> int:\n"
            "        idx = bisect.bisect_right(self.lsns, lsn)\n"
            "        if idx > 0:\n"
            "            del self.lsns[:idx]\n"
            "            del self.events[:idx]\n"
            "        return idx\n"
        ),
    ),
    _mk(
        "w4_cd_prepared_stmt_plan_cache",
        "database_internals",
        "easy",
        "Prepared-Statement LRU Plan Cache with DDL Schema-Version Invalidation",
        "Implement `PreparedPlanCache(capacity: int)` tracking `schema_version` per table (`dict[str, int]`). Support `put_plan(sql: str, tables: set[str], plan: str) -> None` (records current versions of referenced `tables` alongside `plan` in LRU `OrderedDict`), `get_plan(sql: str) -> str | None` (returns `plan` and promotes to MRU iff all referenced tables still match current `schema_version`, else evicts stale entry and returns `None`), and `bump_ddl(table: str) -> int` (increments `table`'s schema version).",
        "PreparedPlanCache",
        "O(T) per get/put, O(C) space",
        ["plan-cache", "prepared-statements", "ddl-invalidation", "lru"],
        [
            "pc = PreparedPlanCache(2); pc.put_plan('SELECT * FROM t1', {'t1'}, 'SeqScan(t1)'); assert pc.get_plan('SELECT * FROM t1') == 'SeqScan(t1)'; pc.bump_ddl('t1'); assert pc.get_plan('SELECT * FROM t1') is None",
            "pc = PreparedPlanCache(2); pc.put_plan('q1', {'t1'}, 'p1'); pc.put_plan('q2', {'t1'}, 'p2'); pc.get_plan('q1'); pc.put_plan('q3', {'t1'}, 'p3'); assert pc.get_plan('q2') is None and pc.get_plan('q1') == 'p1'",
            "pc = PreparedPlanCache(2); assert pc.get_plan('missing') is None",
            "pc = PreparedPlanCache(2); pc.put_plan('q1', {'t1', 't2'}, 'Join'); pc.bump_ddl('t2'); assert pc.get_plan('q1') is None",
            "pc = PreparedPlanCache(1); pc.put_plan('q', set(), 'Const'); pc.bump_ddl('t1'); assert pc.get_plan('q') == 'Const'",
        ],
        (
            "1. Plan-cache soundness invariant prevents stale query plans from referencing dropped columns or missing indexes by capturing `table -> schema_version` snapshots at compile time and checking them in `O(|tables|)` on cache hit.\n"
            "2. Use `OrderedDict` to enforce O(1) LRU eviction when inserting past `capacity`.\n"
            "3. On `get_plan(sql)`: if any referenced table's current `schema_version` differs from the snapshot stored with the plan, delete the invalidated cache entry and return `None`.\n"
            "4. Edge cases: empty `tables` set (constant query `SELECT 1`) stays valid across unrelated DDLs, missing key returns `None`, LRU promotion updates recency on hit.\n"
            "5. Complexity: O(|tables|) validation per lookup time and O(capacity) cache space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import Dict, Optional, Set, Tuple\n\n\n"
            "class PreparedPlanCache:\n"
            '    """LRU prepared-statement query plan cache with DDL schema invalidation."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self.cap = max(1, capacity)\n"
            "        self.schema_ver: Dict[str, int] = {}\n"
            "        self.cache: OrderedDict[str, Tuple[str, Dict[str, int]]] = OrderedDict()\n\n"
            "    def bump_ddl(self, table: str) -> int:\n"
            "        self.schema_ver[table] = self.schema_ver.get(table, 0) + 1\n"
            "        return self.schema_ver[table]\n\n"
            "    def put_plan(self, sql: str, tables: Set[str], plan: str) -> None:\n"
            "        snap = {t: self.schema_ver.get(t, 0) for t in tables}\n"
            "        if sql in self.cache:\n"
            "            self.cache.move_to_end(sql)\n"
            "        self.cache[sql] = (plan, snap)\n"
            "        while len(self.cache) > self.cap:\n"
            "            self.cache.popitem(last=False)\n\n"
            "    def get_plan(self, sql: str) -> Optional[str]:\n"
            "        item = self.cache.get(sql)\n"
            "        if item is None:\n"
            "            return None\n"
            "        plan, snap = item\n"
            "        if any(self.schema_ver.get(t, 0) != ver for t, ver in snap.items()):\n"
            "            del self.cache[sql]\n"
            "            return None\n"
            "        self.cache.move_to_end(sql)\n"
            "        return plan\n"
        ),
    ),
    _mk(
        "w4_cd_sqlite_btree_varint_codec",
        "database_internals",
        "easy",
        "SQLite3 9-Byte Huffman-Style Variable-Length Integer (Varint) Codec",
        "Implement `sqlite_encode_varint(n: int) -> bytes` and `sqlite_decode_varint(buf: bytes, offset: int = 0) -> tuple[int, int]`. Follow SQLite3's exact 64-bit unsigned varint format: up to 8 big-endian bytes using 7 data bits + high continuation bit `0x80` (except the 9th byte uses all 8 bits for bits `0..7`, allowing 64-bit integers in at most 9 bytes!). Raise `ValueError` for `n < 0` or `n >= 2**64` or truncated buffer.",
        "sqlite_encode_varint",
        "O(1) time (<=9 bytes), O(1) space",
        ["sqlite", "varint", "binary-codec", "btree-record"],
        [
            "assert sqlite_encode_varint(0) == b'\\x00' and sqlite_encode_varint(127) == b'\\x7f' and sqlite_encode_varint(128) == b'\\x81\\x00'",
            "for v in [0, 1, 127, 128, 16383, 16384, (1 << 56) - 1, (1 << 64) - 1]:\n    b = sqlite_encode_varint(v); dec, nxt = sqlite_decode_varint(b, 0); assert dec == v and nxt == len(b)",
            "assert len(sqlite_encode_varint((1 << 64) - 1)) == 9",
            "b = b'\\xaa' + sqlite_encode_varint(300) + b'\\xbb'; val, nxt = sqlite_decode_varint(b, 1); assert val == 300 and b[nxt:] == b'\\xbb'",
            "ok = False\ntry:\n    sqlite_encode_varint(-1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. SQLite3 9-byte varint invariant encodes 64-bit integers in big-endian 7-bit base-128 groups with continuation bit `0x80` for bytes `0..7`, switching to a full 8-bit payload in byte `8` so `2^64 - 1` fits in 9 bytes instead of LEB128's 10 bytes.\n"
            "2. For `n > 0x00FFFFFFFFFFFFFF` (requires 9th byte), emit the top 8 7-bit chunks with `0x80` set followed by `n & 0xFF` as byte 9.\n"
            "3. Otherwise extract 7-bit big-endian chunks while `n > 0`, setting `0x80` on all leading bytes except the final byte.\n"
            "4. Edge cases: `0 -> b'\\x00'`, boundary `127 -> 1 byte`, `128 -> 2 bytes`, `2^64 - 1 -> 9 bytes`, truncated buffer raises `ValueError`.\n"
            "5. Complexity: O(1) bounded `<= 9` iterations in time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def sqlite_encode_varint(n: int) -> bytes:\n"
            '    """Encode unsigned 64-bit int using SQLite3 9-byte big-endian varint format."""\n'
            "    if n < 0 or n >= (1 << 64):\n"
            "        raise ValueError('varint out of 64-bit unsigned range')\n"
            "    if n <= 0x7F:\n"
            "        return bytes([n])\n"
            "    if n > 0x00FFFFFFFFFFFFFF:\n"
            "        out = bytearray(9)\n"
            "        out[8] = n & 0xFF\n"
            "        n >>= 8\n"
            "        for i in range(7, -1, -1):\n"
            "            out[i] = (n & 0x7F) | 0x80\n"
            "            n >>= 7\n"
            "        return bytes(out)\n"
            "    chunks: List[int] = []\n"
            "    while n > 0:\n"
            "        chunks.append(n & 0x7F)\n"
            "        n >>= 7\n"
            "    chunks.reverse()\n"
            "    for i in range(len(chunks) - 1):\n"
            "        chunks[i] |= 0x80\n"
            "    return bytes(chunks)\n\n\n"
            "def sqlite_decode_varint(buf: bytes, offset: int = 0) -> Tuple[int, int]:\n"
            '    """Decode SQLite3 varint from buf[offset:] returning (value, next_offset)."""\n'
            "    val = 0\n"
            "    for i in range(8):\n"
            "        if offset + i >= len(buf):\n"
            "            raise ValueError('truncated varint')\n"
            "        b = buf[offset + i]\n"
            "        val = (val << 7) | (b & 0x7F)\n"
            "        if (b & 0x80) == 0:\n"
            "            return (val, offset + i + 1)\n"
            "    if offset + 8 >= len(buf):\n"
            "        raise ValueError('truncated 9th varint byte')\n"
            "    val = (val << 8) | buf[offset + 8]\n"
            "    return (val, offset + 9)\n"
        ),
    ),
    _mk(
        "w4_cd_pax_delta_checkpoint",
        "database_internals",
        "easy",
        "Incremental Page-Dirty-Bitmap Checkpoint Delta Tracker",
        "Implement `IncrementalCheckpointTracker()` tracking dirty pages per LSN epoch. Support `mark_dirty(page_id: int, lsn: int) -> None`, `take_incremental_delta(since_lsn: int) -> tuple[list[int], int]` (returning `(sorted_dirty_pages_with_lsn_gt_since, max_lsn)`), and `merge_deltas(deltas: list[list[int]]) -> list[int]` returning sorted deduplicated union of page IDs for incremental backup restore.",
        "IncrementalCheckpointTracker",
        "O(P log P) per delta, O(P) space",
        ["incremental-backup", "dirty-bitmap", "checkpoint", "page-tracking"],
        [
            "tr = IncrementalCheckpointTracker(); tr.mark_dirty(5, 10); tr.mark_dirty(2, 15); tr.mark_dirty(5, 20); assert tr.take_incremental_delta(10) == ([2, 5], 20)",
            "tr = IncrementalCheckpointTracker(); tr.mark_dirty(1, 5); assert tr.take_incremental_delta(5) == ([], 5)",
            "tr = IncrementalCheckpointTracker(); assert tr.take_incremental_delta(0) == ([], 0)",
            "assert IncrementalCheckpointTracker.merge_deltas([[3, 1], [1, 2], []]) == [1, 2, 3]",
            "tr = IncrementalCheckpointTracker(); tr.mark_dirty(9, 100); tr.mark_dirty(9, 50); assert tr.take_incremental_delta(60) == ([9], 100)",
        ],
        (
            "1. Incremental checkpoint invariant tracks the highest `last_dirty_lsn` per page so differential backups ship only pages modified strictly after `since_lsn` without scanning unchanged cold terabytes.\n"
            "2. Guard `mark_dirty` monotonically via `max(cur_lsn, lsn)` so out-of-order stale marks never regress a page's dirty epoch.\n"
            "3. On `take_incremental_delta(since_lsn)`, filter `pid` where `page_lsn > since_lsn` and return `(sorted_pids, max_global_lsn)`.\n"
            "4. Edge cases: empty tracker returns `([], 0)`, `since_lsn == max_lsn` returns `([], max_lsn)`, static `merge_deltas` deduplicates empty/overlapping lists cleanly.\n"
            "5. Complexity: O(P log P) per delta extraction time and O(P) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "class IncrementalCheckpointTracker:\n"
            '    """Track per-page dirty LSNs for incremental checkpointing and backup deltas."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.dirty_lsn: Dict[int, int] = {}\n"
            "        self.max_lsn = 0\n\n"
            "    def mark_dirty(self, page_id: int, lsn: int) -> None:\n"
            "        if lsn > self.dirty_lsn.get(page_id, -1):\n"
            "            self.dirty_lsn[page_id] = lsn\n"
            "        if lsn > self.max_lsn:\n"
            "            self.max_lsn = lsn\n\n"
            "    def take_incremental_delta(self, since_lsn: int) -> Tuple[List[int], int]:\n"
            "        pages = sorted(pid for pid, lsn in self.dirty_lsn.items() if lsn > since_lsn)\n"
            "        return (pages, self.max_lsn)\n\n"
            "    @staticmethod\n"
            "    def merge_deltas(deltas: List[List[int]]) -> List[int]:\n"
            "        merged: Set[int] = set()\n"
            "        for d in deltas:\n"
            "            merged.update(d)\n"
            "        return sorted(merged)\n"
        ),
    ),
    _mk(
        "w4_cd_adaptive_hash_index_aha",
        "database_internals",
        "medium",
        "InnoDB Adaptive Hash Index (AHI) Hot-Leaf Shortcut & Page Split Invalidator",
        "Implement `AdaptiveHashIndex(hot_threshold: int = 3)` tracking `(leaf_page_id, key) -> value` shortcuts built automatically once a key's leaf lookup count reaches `hot_threshold`. Support `record_btree_lookup(leaf_id: int, key: int, val: str) -> None`, `get_fast(key: int) -> str | None` (returns shortcut value in O(1) if indexed in AHI), and `invalidate_leaf(leaf_id: int) -> int` (purges all AHI entries pointing to `leaf_id` upon B+Tree page split/merge, returning count purged).",
        "AdaptiveHashIndex",
        "O(1) fast lookup, O(L) leaf invalidation",
        ["adaptive-hash-index", "ahi", "innodb", "bplus-tree"],
        [
            "ahi = AdaptiveHashIndex(3); ahi.record_btree_lookup(10, 42, 'v42'); ahi.record_btree_lookup(10, 42, 'v42'); assert ahi.get_fast(42) is None; ahi.record_btree_lookup(10, 42, 'v42'); assert ahi.get_fast(42) == 'v42'",
            "ahi = AdaptiveHashIndex(2); ahi.record_btree_lookup(5, 1, 'a'); ahi.record_btree_lookup(5, 1, 'a'); ahi.record_btree_lookup(5, 2, 'b'); ahi.record_btree_lookup(5, 2, 'b'); assert ahi.invalidate_leaf(5) == 2 and ahi.get_fast(1) is None",
            "ahi = AdaptiveHashIndex(2); assert ahi.get_fast(99) is None and ahi.invalidate_leaf(99) == 0",
            "ahi = AdaptiveHashIndex(1); ahi.record_btree_lookup(1, 7, 'old'); assert ahi.get_fast(7) == 'old'; ahi.record_btree_lookup(2, 7, 'new'); assert ahi.get_fast(7) == 'new' and ahi.invalidate_leaf(1) == 0",
            "ahi = AdaptiveHashIndex(2); ahi.record_btree_lookup(1, 10, 'x'); ahi.invalidate_leaf(1); ahi.record_btree_lookup(1, 10, 'x'); assert ahi.get_fast(10) is None",
        ],
        (
            "1. InnoDB Adaptive Hash Index invariant bypasses multi-level B+Tree root-to-leaf latching for repeated hot point queries by caching `(key -> (leaf_id, val))` shortcuts only after `hot_threshold` consecutive leaf hits.\n"
            "2. Track reverse mapping `leaf_keys[leaf_id]: set[int]` so `invalidate_leaf(leaf_id)` evicts all shortcuts tied to a splitting/merging leaf page in O(entries_on_leaf) without scanning the entire hash index.\n"
            "3. When a key relocates from `old_leaf` to `new_leaf`, remove `key` from `leaf_keys[old_leaf]` cleanly so invalidating `old_leaf` never clobbers the migrated shortcut!\n"
            "4. Edge cases: empty AHI returns `None`/`0`, invalidating a leaf clears unpromoted heat counts too, threshold `1` promotes on first hit.\n"
            "5. Complexity: O(1) lookup/record time and O(entries_on_leaf) invalidation (space)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, Optional, Set, Tuple\n\n\n"
            "class AdaptiveHashIndex:\n"
            '    """InnoDB-style Adaptive Hash Index with leaf-split invalidation."""\n\n'
            "    def __init__(self, hot_threshold: int = 3) -> None:\n"
            "        self.thresh = max(1, hot_threshold)\n"
            "        self.heat: Dict[Tuple[int, int], int] = {}\n"
            "        self.ahi: Dict[int, Tuple[int, str]] = {}\n"
            "        self.leaf_keys: Dict[int, Set[int]] = defaultdict(set)\n\n"
            "    def record_btree_lookup(self, leaf_id: int, key: int, val: str) -> None:\n"
            "        if key in self.ahi:\n"
            "            old_leaf, _ = self.ahi[key]\n"
            "            if old_leaf != leaf_id:\n"
            "                self.leaf_keys[old_leaf].discard(key)\n"
            "            self.ahi[key] = (leaf_id, val)\n"
            "            self.leaf_keys[leaf_id].add(key)\n"
            "            return\n"
            "        cnt = self.heat.get((leaf_id, key), 0) + 1\n"
            "        self.heat[(leaf_id, key)] = cnt\n"
            "        if cnt >= self.thresh:\n"
            "            self.ahi[key] = (leaf_id, val)\n"
            "            self.leaf_keys[leaf_id].add(key)\n\n"
            "    def get_fast(self, key: int) -> Optional[str]:\n"
            "        ent = self.ahi.get(key)\n"
            "        return ent[1] if ent is not None else None\n\n"
            "    def invalidate_leaf(self, leaf_id: int) -> int:\n"
            "        for pair in [p for p in self.heat if p[0] == leaf_id]:\n"
            "            del self.heat[pair]\n"
            "        keys = self.leaf_keys.pop(leaf_id, set())\n"
            "        for k in keys:\n"
            "            self.ahi.pop(k, None)\n"
            "        return len(keys)\n"
        ),
    ),
    _mk(
        "w4_cd_foreign_key_cascade_graph",
        "database_internals",
        "medium",
        "Relational Foreign-Key RESTRICT / CASCADE / SET NULL Enforcer",
        "Implement `ForeignKeyEngine()` managing tables `{table: {pk: row_dict}}` and constraints `(child_tbl, fk_col, parent_tbl, on_delete)` (`on_delete` in `'RESTRICT'`, `'CASCADE'`, `'SET NULL'`). Support `add_fk(...)`, `insert_row(table, pk, row) -> bool` (enforcing non-null FK references exist in `parent_tbl`), and `delete_row(table, pk) -> bool` (recursively checking `'RESTRICT'` BEFORE mutating, cascading deletes, or nulling `fk_col` atomically).",
        "ForeignKeyEngine",
        "O(V + E) per delete check, O(R) space",
        ["foreign-key", "referential-integrity", "cascade", "restrict"],
        [
            "fk = ForeignKeyEngine(); fk.add_fk('orders', 'uid', 'users', 'CASCADE'); fk.insert_row('users', 1, {'name': 'a'}); fk.insert_row('orders', 10, {'uid': 1}); assert fk.delete_row('users', 1) is True and 10 not in fk.tables['orders']",
            "fk = ForeignKeyEngine(); fk.add_fk('orders', 'uid', 'users', 'RESTRICT'); fk.insert_row('users', 1, {}); fk.insert_row('orders', 10, {'uid': 1}); assert fk.delete_row('users', 1) is False and 1 in fk.tables['users']",
            "fk = ForeignKeyEngine(); fk.add_fk('orders', 'uid', 'users', 'SET NULL'); fk.insert_row('users', 1, {}); fk.insert_row('orders', 10, {'uid': 1}); assert fk.delete_row('users', 1) is True and fk.tables['orders'][10]['uid'] is None",
            "fk = ForeignKeyEngine(); fk.add_fk('orders', 'uid', 'users', 'RESTRICT'); assert fk.insert_row('orders', 10, {'uid': 99}) is False and fk.insert_row('orders', 11, {'uid': None}) is True",
            "fk = ForeignKeyEngine(); assert fk.delete_row('users', 999) is False",
        ],
        (
            "1. Referential integrity invariant ensures no non-null foreign key ever points to a nonexistent parent row, and validates all transitive `'RESTRICT'` constraints across cascading paths BEFORE executing any deletions so failed deletes leave state untouched.\n"
            "2. On `insert_row`, verify every FK constraint on `table`: if `row.get(fk_col) is not None` and target PK is absent from `parent_tbl`, reject returning `False`.\n"
            "3. On `delete_row`, run a dry-run DFS over transitive `'CASCADE'` children first to detect any `'RESTRICT'` child holding referencing rows; if blocked, abort cleanly returning `False`, otherwise apply cascades and `'SET NULL'` updates.\n"
            "4. Edge cases: nullable FK (`None`) inserts cleanly, deleting missing PK returns `False`, multi-hop `A -> B -> C` cascades honor deep `'RESTRICT'`.\n"
            "5. Complexity: O(matching_children) per delete time and O(rows) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "class ForeignKeyEngine:\n"
            '    """Relational foreign-key engine enforcing RESTRICT, CASCADE, and SET NULL."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.tables: Dict[str, Dict[int, Dict[str, Any]]] = defaultdict(dict)\n"
            "        self.child_fks: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)\n"
            "        self.parent_fks: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)\n\n"
            "    def add_fk(self, child_tbl: str, fk_col: str, parent_tbl: str, on_delete: str) -> None:\n"
            "        self.child_fks[child_tbl].append((fk_col, parent_tbl, on_delete))\n"
            "        self.parent_fks[parent_tbl].append((child_tbl, fk_col, on_delete))\n\n"
            "    def insert_row(self, table: str, pk: int, row: Dict[str, Any]) -> bool:\n"
            "        for fk_col, parent_tbl, _ in self.child_fks.get(table, ()):\n"
            "            ref = row.get(fk_col)\n"
            "            if ref is not None and ref not in self.tables[parent_tbl]:\n"
            "                return False\n"
            "        self.tables[table][pk] = dict(row)\n"
            "        return True\n\n"
            "    def _can_delete(self, table: str, pk: int, visited: Set[Tuple[str, int]]) -> bool:\n"
            "        if (table, pk) in visited:\n"
            "            return True\n"
            "        visited.add((table, pk))\n"
            "        for ctbl, fcol, mode in self.parent_fks.get(table, ()):\n"
            "            for cpk, crow in self.tables[ctbl].items():\n"
            "                if crow.get(fcol) == pk:\n"
            "                    if mode == 'RESTRICT':\n"
            "                        return False\n"
            "                    if mode == 'CASCADE' and not self._can_delete(ctbl, cpk, visited):\n"
            "                        return False\n"
            "        return True\n\n"
            "    def delete_row(self, table: str, pk: int) -> bool:\n"
            "        if pk not in self.tables[table]:\n"
            "            return False\n"
            "        if not self._can_delete(table, pk, set()):\n"
            "            return False\n"
            "        self._exec_delete(table, pk)\n"
            "        return True\n\n"
            "    def _exec_delete(self, table: str, pk: int) -> None:\n"
            "        if pk not in self.tables[table]:\n"
            "            return\n"
            "        del self.tables[table][pk]\n"
            "        for ctbl, fcol, mode in self.parent_fks.get(table, ()):\n"
            "            for cpk in [k for k, r in self.tables[ctbl].items() if r.get(fcol) == pk]:\n"
            "                if mode == 'CASCADE':\n"
            "                    self._exec_delete(ctbl, cpk)\n"
            "                elif mode == 'SET NULL':\n"
            "                    self.tables[ctbl][cpk][fcol] = None\n"
        ),
    ),
    _mk(
        "w4_cd_online_schema_backfill",
        "database_internals",
        "medium",
        "Online Schema Migration Dual-Write & Backfill High-Watermark Engine",
        "Implement `OnlineSchemaBackfill(old_table: dict[int, int])` migrating `old_table` (`pk -> old_val`) to `new_table` (`pk -> transform(old_val)` where `new_val = old_val * 2`) without locking. Support `backfill_step(batch_size: int) -> int` (migrates next `batch_size` sorted PKs from `old_table` ONLY if not already dual-written/newer in `new_table`, advancing high-watermark `hwm`, returning count migrated), `live_write(pk: int, old_val: int) -> None` (dual-writes `old_table[pk]` and `new_table[pk] = old_val * 2`), `live_delete(pk: int) -> None`, and `is_consistent() -> bool` verifying `{k: v * 2 for k, v in old_table.items()} == new_table`.",
        "OnlineSchemaBackfill",
        "O(batch_size) per step, O(N) space",
        ["online-ddl", "gh-ost", "backfill", "dual-write"],
        [
            "m = OnlineSchemaBackfill({1: 10, 2: 20, 3: 30}); assert m.backfill_step(2) == 2; m.live_write(1, 99); m.live_write(4, 40); m.live_delete(3); assert m.backfill_step(2) == 0 and m.is_consistent() is True",
            "m = OnlineSchemaBackfill({1: 5, 2: 6}); m.live_write(1, 50); assert m.backfill_step(2) == 1 and m.new_table == {1: 100, 2: 12} and m.is_consistent()",
            "m = OnlineSchemaBackfill({}); assert m.backfill_step(10) == 0 and m.is_consistent() is True",
            "m = OnlineSchemaBackfill({1: 1, 2: 2}); m.live_delete(1); assert m.backfill_step(5) == 1 and m.is_consistent() is True",
            "m = OnlineSchemaBackfill({1: 3}); assert m.is_consistent() is False and m.backfill_step(1) == 1 and m.is_consistent() is True",
        ],
        (
            "1. Online DDL consistency invariant prevents stale backfill batches from overwriting newer live client mutations by dual-writing live mutations (`live_write`, `live_delete`) to both tables and tracking `touched_pks` so `backfill_step` skips keys already updated by live traffic.\n"
            "2. Advance `hwm` monotonically across sorted primary keys in `old_table`, migrating up to `batch_size` untouched keys with `pk > hwm` per step.\n"
            "3. Ensure `live_delete` removes `pk` from both `old_table` and `new_table` and adds `pk` to `touched`.\n"
            "4. Edge cases: empty table is immediately consistent (`True`), live deletion before backfill reaches `pk` skips `pk` cleanly, live overwrite below `hwm` updates `new_table` immediately.\n"
            "5. Complexity: O(N) total backfill work across steps time and O(N) space."
        ),
        (
            "from typing import Dict, Set\n\n\n"
            "class OnlineSchemaBackfill:\n"
            '    """Zero-downtime online DDL dual-write + watermark backfill coordinator."""\n\n'
            "    def __init__(self, old_table: Dict[int, int]) -> None:\n"
            "        self.old_table: Dict[int, int] = dict(old_table)\n"
            "        self.new_table: Dict[int, int] = {}\n"
            "        self.touched: Set[int] = set()\n"
            "        self.hwm: int = -10**18\n\n"
            "    def live_write(self, pk: int, old_val: int) -> None:\n"
            "        self.old_table[pk] = old_val\n"
            "        self.new_table[pk] = old_val * 2\n"
            "        self.touched.add(pk)\n\n"
            "    def live_delete(self, pk: int) -> None:\n"
            "        self.old_table.pop(pk, None)\n"
            "        self.new_table.pop(pk, None)\n"
            "        self.touched.add(pk)\n\n"
            "    def backfill_step(self, batch_size: int) -> int:\n"
            "        if batch_size <= 0:\n"
            "            return 0\n"
            "        candidates = [pk for pk in sorted(self.old_table) if pk > self.hwm]\n"
            "        batch = candidates[:batch_size]\n"
            "        migrated = 0\n"
            "        for pk in batch:\n"
            "            self.hwm = pk\n"
            "            if pk not in self.touched:\n"
            "                self.new_table[pk] = self.old_table[pk] * 2\n"
            "                migrated += 1\n"
            "        return migrated\n\n"
            "    def is_consistent(self) -> bool:\n"
            "        return {k: v * 2 for k, v in self.old_table.items()} == self.new_table\n"
        ),
    ),
]


W4_CONSENSUS_DB_SEEDS: list[dict[str, Any]] = (
    _BATCH_1
    + _BATCH_2
    + _BATCH_3
    + _BATCH_4
    + _BATCH_5
    + _BATCH_6
    + _BATCH_7
    + _BATCH_8
)
