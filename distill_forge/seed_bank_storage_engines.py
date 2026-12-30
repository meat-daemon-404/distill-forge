"""Curated Database Internals, Storage Engines & Advanced SQLite3 CoT seeds."""

from __future__ import annotations

from typing import Any


def _mk_db(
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


STORAGE_ENGINE_SEEDS: list[dict[str, Any]] = [
    _mk_db(
        "db_lsm_memtable_sstable_compaction",
        "storage_engines",
        "hard",
        "LSM-Tree Memtable Flush, Tombstone Shadowing & Bottom-Level Purge",
        "Implement `LSMStore(mem_limit: int)` supporting `put(k, v)`, `delete(k)`, `get(k) -> str | None` (querying memtable then newest-to-oldest immutable SSTables, stopping on tombstone!), and `compact_all()` merging all SSTables while dropping tombstones once compacted to bottommost level.",
        "LSMStore",
        "O(L log K) get and O(N log N) full compaction",
        ["storage", "lsm-tree", "sstable", "compaction"],
        [
            "lsm = LSMStore(2); lsm.put('a', '1'); lsm.put('b', '2'); lsm.put('a', '3'); assert lsm.get('a') == '3' and lsm.get('b') == '2'",
            "lsm = LSMStore(2); lsm.put('k', 'v'); lsm.put('m', '1'); lsm.delete('k'); assert lsm.get('k') is None",
            "lsm = LSMStore(2); lsm.put('k', 'v'); lsm.put('m', '1'); lsm.delete('k'); lsm.compact_all(); assert lsm.get('k') is None and len(lsm.sstables) <= 1",
            "lsm = LSMStore(3); assert lsm.get('missing') is None",
        ],
        (
            "1. Keep active mutable `memtable: dict[str, str | None]` (`None` marks a deletion tombstone) and flush sorted key-value tables into `sstables` newest-last whenever `len(memtable) >= mem_limit`.\n"
            "2. Read-path invariant: check `memtable` first, then scan `reversed(sstables)` via binary search (`bisect_left`); the FIRST hit wins (whether live value or `None` tombstone, shadowing older levels!).\n"
            "3. Bottom-level `compact_all()` folds oldest-to-newest SSTables, then purges all `None` tombstones since no older data exists below!\n"
            "4. Complexity: O(num_tables * log N) get and O(N log N) compaction space/time."
        ),
        (
            "import bisect\nfrom typing import Dict, List, Optional, Tuple\n\n\n"
            "class LSMStore:\n"
            '    """In-memory LSM-Tree simulator with memtable flush, tombstones, and major compaction."""\n\n'
            "    def __init__(self, mem_limit: int = 4) -> None:\n"
            "        self.mem_limit = max(1, mem_limit)\n"
            "        self.mem: Dict[str, Optional[str]] = {}\n"
            "        self.sstables: List[Tuple[List[str], List[Optional[str]]]] = []\n\n"
            "    def _flush(self) -> None:\n"
            "        if not self.mem:\n"
            "            return\n"
            "        items = sorted(self.mem.items())\n"
            "        self.sstables.append(([k for k, _ in items], [v for _, v in items]))\n"
            "        self.mem.clear()\n\n"
            "    def put(self, key: str, val: str) -> None:\n"
            "        self.mem[key] = val\n"
            "        if len(self.mem) >= self.mem_limit:\n"
            "            self._flush()\n\n"
            "    def delete(self, key: str) -> None:\n"
            "        self.mem[key] = None\n"
            "        if len(self.mem) >= self.mem_limit:\n"
            "            self._flush()\n\n"
            "    def get(self, key: str) -> Optional[str]:\n"
            "        if key in self.mem:\n"
            "            return self.mem[key]\n"
            "        for keys, vals in reversed(self.sstables):\n"
            "            idx = bisect.bisect_left(keys, key)\n"
            "            if idx < len(keys) and keys[idx] == key:\n"
            "                return vals[idx]\n"
            "        return None\n\n"
            "    def compact_all(self) -> None:\n"
            "        self._flush()\n"
            "        merged: Dict[str, Optional[str]] = {}\n"
            "        for keys, vals in self.sstables:\n"
            "            for k, v in zip(keys, vals):\n"
            "                merged[k] = v\n"
            "        live = sorted((k, v) for k, v in merged.items() if v is not None)\n"
            "        self.sstables = [([k for k, _ in live], [v for _, v in live])] if live else []\n"
        ),
    ),
    _mk_db(
        "db_bplustree_insert_split_range",
        "storage_engines",
        "hard",
        "B+Tree Ordered Index with Node Splitting & Linked Leaf Range Scan",
        "Implement an order-`m` (`max_keys = m - 1 >= 3`) `BPlusTree` supporting `insert(key, val)`, `search(key) -> val | None`, and `range_query(lo, hi) -> list[tuple[int, Any]]` by splitting full leaves (`[0:mid]` and `[mid:]` keeping promoted copy in parent!) and splitting full internal nodes (`[0:mid]`, push `mid`, `[mid+1:]`).",
        "BPlusTree",
        "O(log_m N) insert/search, O(log_m N + K) range scan",
        ["storage", "b-plus-tree", "indexing"],
        [
            "bt = BPlusTree(4); [bt.insert(k, k*10) for k in [10,20,5,6,12,30,7,17]]; assert bt.search(12) == 120 and bt.search(99) is None",
            "bt = BPlusTree(4); [bt.insert(i, str(i)) for i in range(1, 20)]; assert [k for k, _ in bt.range_query(5, 11)] == [5,6,7,8,9,10,11]",
            "bt = BPlusTree(4); bt.insert(5, 'a'); bt.insert(5, 'b'); assert bt.search(5) == 'b'",
            "assert BPlusTree(4).range_query(0, 10) == []",
        ],
        (
            "1. Store keys+values exclusively in leaves linked via `.nxt` pointers for O(log N + K) sequential range scans.\n"
            "2. Split invariant: splitting a full leaf copies `right.keys[0]` up into the parent separator while keeping all keys in leaves; splitting a full internal node pushes the middle separator key up WITHOUT keeping a duplicate!\n"
            "3. In-place value overwrite if inserting an existing key.\n"
            "4. Complexity: O(log_m N) search/insert and O(log_m N + K) range scan."
        ),
        (
            "import bisect\nfrom typing import Any, List, Optional, Tuple\n\n\n"
            "class _Node:\n"
            "    def __init__(self, leaf: bool) -> None:\n"
            "        self.leaf = leaf\n"
            "        self.keys: List[int] = []\n"
            "        self.vals: List[Any] = []\n"
            "        self.children: List['_Node'] = []\n"
            "        self.nxt: Optional['_Node'] = None\n\n\n"
            "class BPlusTree:\n"
            '    """B+Tree with leaf-linked sequential range scans and proactive child splitting."""\n\n'
            "    def __init__(self, order: int = 4) -> None:\n"
            "        self.max_keys = max(3, order - 1)\n"
            "        self.root = _Node(leaf=True)\n\n"
            "    def _find_leaf(self, key: int) -> Tuple[_Node, List[Tuple[_Node, int]]]:\n"
            "        path: List[Tuple[_Node, int]] = []\n"
            "        cur = self.root\n"
            "        while not cur.leaf:\n"
            "            idx = bisect.bisect_right(cur.keys, key)\n"
            "            path.append((cur, idx))\n"
            "            cur = cur.children[idx]\n"
            "        return cur, path\n\n"
            "    def search(self, key: int) -> Optional[Any]:\n"
            "        leaf, _ = self._find_leaf(key)\n"
            "        idx = bisect.bisect_left(leaf.keys, key)\n"
            "        if idx < len(leaf.keys) and leaf.keys[idx] == key:\n"
            "            return leaf.vals[idx]\n"
            "        return None\n\n"
            "    def insert(self, key: int, val: Any) -> None:\n"
            "        leaf, path = self._find_leaf(key)\n"
            "        idx = bisect.bisect_left(leaf.keys, key)\n"
            "        if idx < len(leaf.keys) and leaf.keys[idx] == key:\n"
            "            leaf.vals[idx] = val\n"
            "            return\n"
            "        leaf.keys.insert(idx, key)\n"
            "        leaf.vals.insert(idx, val)\n"
            "        if len(leaf.keys) <= self.max_keys:\n"
            "            return\n"
            "        mid = len(leaf.keys) // 2\n"
            "        right = _Node(leaf=True)\n"
            "        right.keys = leaf.keys[mid:]\n"
            "        right.vals = leaf.vals[mid:]\n"
            "        leaf.keys = leaf.keys[:mid]\n"
            "        leaf.vals = leaf.vals[:mid]\n"
            "        right.nxt = leaf.nxt\n"
            "        leaf.nxt = right\n"
            "        up_key, new_child = right.keys[0], right\n"
            "        while path:\n"
            "            par, cidx = path.pop()\n"
            "            par.keys.insert(cidx, up_key)\n"
            "            par.children.insert(cidx + 1, new_child)\n"
            "            if len(par.keys) <= self.max_keys:\n"
            "                return\n"
            "            pmid = len(par.keys) // 2\n"
            "            up_key = par.keys[pmid]\n"
            "            rpar = _Node(leaf=False)\n"
            "            rpar.keys = par.keys[pmid + 1:]\n"
            "            rpar.children = par.children[pmid + 1:]\n"
            "            par.keys = par.keys[:pmid]\n"
            "            par.children = par.children[:pmid + 1]\n"
            "            new_child = rpar\n"
            "        nroot = _Node(leaf=False)\n"
            "        nroot.keys = [up_key]\n"
            "        nroot.children = [self.root, new_child]\n"
            "        self.root = nroot\n\n"
            "    def range_query(self, lo: int, hi: int) -> List[Tuple[int, Any]]:\n"
            "        if lo > hi:\n"
            "            return []\n"
            "        leaf, _ = self._find_leaf(lo)\n"
            "        out: List[Tuple[int, Any]] = []\n"
            "        while leaf is not None:\n"
            "            for k, v in zip(leaf.keys, leaf.vals):\n"
            "                if k > hi:\n"
            "                    return out\n"
            "                if k >= lo:\n"
            "                    out.append((k, v))\n"
            "            leaf = leaf.nxt\n"
            "        return out\n"
        ),
    ),
    _mk_db(
        "db_aries_wal_crash_recovery",
        "storage_engines",
        "hard",
        "ARIES-Style WAL Analysis, Redo & Loser-Undo Crash Recovery",
        "Given WAL records `(lsn, tx_id, kind, key, old_val, new_val)` (`kind` in `'BEGIN'|'UPDATE'|'COMMIT'|'ABORT'`), recover post-crash storage state starting from empty disk `{}`: replay ALL `'UPDATE'` records in LSN order (Redo history), then undo `'UPDATE'` records of uncommitted transactions (neither `COMMIT` nor `ABORT` recorded) in strict reverse LSN order!",
        "recover_wal_state",
        "O(W) time and O(W + K) space",
        ["storage", "wal", "aries", "crash-recovery"],
        [
            "wal = [(1,1,'BEGIN','','',''),(2,1,'UPDATE','a','','x'),(3,2,'BEGIN','','',''),(4,2,'UPDATE','a','x','y'),(5,1,'COMMIT','','','')]; assert recover_wal_state(wal) == ({'a': 'x'}, [2])",
            "wal = [(1,1,'BEGIN','','',''),(2,1,'UPDATE','k','','v'),(3,1,'COMMIT','','','')]; assert recover_wal_state(wal) == ({'k': 'v'}, [])",
            "wal = [(1,1,'BEGIN','','',''),(2,1,'UPDATE','k','','temp')]; assert recover_wal_state(wal) == ({}, [1])",
            "assert recover_wal_state([]) == ({}, [])",
        ],
        (
            "1. Analysis pass: track `active_txns` (add on `BEGIN`, remove on `COMMIT` or `ABORT`).\n"
            "2. Repeating-history Redo invariant: apply every `UPDATE` forward in ascending `lsn` order (`state[key] = new_val`), reconstructing the exact crash-instant state!\n"
            "3. Undo pass: walk `reversed(wal)` rolling back every `UPDATE` belonging to surviving `active_txns` (losers) by restoring `old_val` (or deleting key if `old_val == ''`), returning `(state, sorted_losers)`.\n"
            "4. Complexity: O(W) time and O(W + K) space."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def recover_wal_state(\n"
            "    wal: List[Tuple[int, int, str, str, str, str]]\n"
            ") -> Tuple[Dict[str, str], List[int]]:\n"
            '    """Simulate ARIES Analysis -> Repeating-History Redo -> Loser Undo recovery."""\n'
            "    ordered = sorted(wal, key=lambda r: r[0])\n"
            "    losers: Set[int] = set()\n"
            "    state: Dict[str, str] = {}\n"
            "    for _lsn, tx, kind, key, _old, new in ordered:\n"
            "        if kind == 'BEGIN':\n"
            "            losers.add(tx)\n"
            "        elif kind in ('COMMIT', 'ABORT'):\n"
            "            losers.discard(tx)\n"
            "        elif kind == 'UPDATE':\n"
            "            state[key] = new\n"
            "    for _lsn, tx, kind, key, old, _new in reversed(ordered):\n"
            "        if kind == 'UPDATE' and tx in losers:\n"
            "            if old == '':\n"
            "                state.pop(key, None)\n"
            "            else:\n"
            "                state[key] = old\n"
            "    return state, sorted(losers)\n"
        ),
    ),
    _mk_db(
        "db_mvcc_snapshot_visibility",
        "storage_engines",
        "hard",
        "PostgreSQL-Style MVCC Tuple Visibility (`xmin`, `xmax`, Snapshot)",
        "Given tuple `(xmin, xmax: int | None, val)` and reader snapshot `(snap_xmin, snap_xmax, active_txns: set[int])` plus `committed_txns: set[int]` (`my_tx: int` is reader's own txn), determine whether the tuple version is visible: created by `my_tx` (unless deleted by `my_tx`) OR created by a committed txn `xmin < snap_xmax and xmin not in active_txns` and NOT deleted by a visible committed txn!",
        "is_mvcc_tuple_visible",
        "O(1) time and O(1) space",
        ["storage", "mvcc", "snapshot-isolation"],
        [
            "assert is_mvcc_tuple_visible(10, None, 12, (5, 15, {11}), {10}, set()) is True",
            "assert is_mvcc_tuple_visible(11, None, 12, (5, 15, {11}), {10, 11}, set()) is False",
            "assert is_mvcc_tuple_visible(10, 12, 13, (5, 15, set()), {10, 12}, set()) is False",
            "assert is_mvcc_tuple_visible(12, None, 12, (5, 12, set()), set(), set()) is True",
        ],
        (
            "1. Define helper `tx_visible(tx)`: True iff `tx == my_tx` OR (`tx in committed_txns` AND `tx not in active_txns` AND `tx < snap_xmax` AND `tx not in aborted`).\n"
            "2. Snapshot visibility invariant: tuple creation (`xmin`) MUST be visible to snapshot, AND tuple deletion (`xmax`) MUST be either `None` OR NOT visible to this snapshot!\n"
            "3. Notice aborted writers (not in `committed_txns` and not `my_tx`) remain cleanly invisible.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional, Set, Tuple\n\n\n"
            "def is_mvcc_tuple_visible(\n"
            "    xmin: int,\n"
            "    xmax: Optional[int],\n"
            "    my_tx: int,\n"
            "    snapshot: Tuple[int, int, Set[int]],\n"
            "    committed_txns: Set[int],\n"
            "    aborted_txns: Set[int],\n"
            ") -> bool:\n"
            '    """Evaluate PostgreSQL-style MVCC tuple visibility against a transaction snapshot."""\n'
            "    _smin, smax, active = snapshot\n"
            "    def created_visible(tx: int) -> bool:\n"
            "        if tx == my_tx:\n"
            "            return True\n"
            "        return tx in committed_txns and tx not in aborted_txns and tx < smax and tx not in active\n"
            "    if not created_visible(xmin):\n"
            "        return False\n"
            "    if xmax is not None and created_visible(xmax):\n"
            "        return False\n"
            "    return True\n"
        ),
    ),
    _mk_db(
        "db_clock_sweep_buffer_pool",
        "storage_engines",
        "medium",
        "Clock-Sweep (Second-Chance) Buffer Pool Page Replacement",
        "Implement `ClockBufferPool(capacity: int)` tracking page IDs in circular slots with `(page_id, ref_bit)` and hand pointer `clock_hand`: `access(page_id) -> bool` (returns True on hit setting `ref_bit = 1`; on miss, sweeps hand clearing `ref_bit` from `1 -> 0` until finding `ref_bit == 0` to evict and load `page_id` with `ref_bit = 1`, returning False).",
        "ClockBufferPool",
        "O(capacity) worst-case eviction, O(1) amortized hit",
        ["storage", "buffer-pool", "clock-sweep"],
        [
            "bp = ClockBufferPool(3); bp.access(1); bp.access(2); bp.access(3); bp.access(4); bp.access(3); bp.access(5); assert 3 in bp.pages() and 2 not in bp.pages()",
            "bp = ClockBufferPool(2); bp.access(1); bp.access(2); bp.access(1); bp.access(3); assert set(bp.pages()) == {3, 2}",
            "bp = ClockBufferPool(1); assert not bp.access(10) and bp.access(10) and not bp.access(20) and bp.pages() == [20]",
            "bp = ClockBufferPool(2); assert bp.pages() == []",
        ],
        (
            "1. Map `page_id -> frame_idx` in `page_map` alongside circular `frames = [[page_id, ref_bit]]`.\n"
            "2. Second-chance invariant: on miss when full, advance `hand = (hand + 1) % cap` clearing `ref_bit = 0` on referenced frames and evicting the first frame encountered with `ref_bit == 0`!\n"
            "3. Update `hand = (victim + 1) % cap` after replacement so subsequent misses continue scanning fairly.\n"
            "4. Complexity: O(1) hit, O(cap) worst-case miss, O(cap) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "class ClockBufferPool:\n"
            '    """Clock-sweep second-chance buffer pool page replacement policy."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self.cap = max(1, capacity)\n"
            "        self.frames: List[List[int]] = []\n"
            "        self.index: Dict[int, int] = {}\n"
            "        self.hand = 0\n\n"
            "    def access(self, page_id: int) -> bool:\n"
            "        if page_id in self.index:\n"
            "            self.frames[self.index[page_id]][1] = 1\n"
            "            return True\n"
            "        if len(self.frames) < self.cap:\n"
            "            self.index[page_id] = len(self.frames)\n"
            "            self.frames.append([page_id, 1])\n"
            "            return False\n"
            "        while True:\n"
            "            pid, ref = self.frames[self.hand]\n"
            "            if ref == 0:\n"
            "                del self.index[pid]\n"
            "                self.frames[self.hand] = [page_id, 1]\n"
            "                self.index[page_id] = self.hand\n"
            "                self.hand = (self.hand + 1) % self.cap\n"
            "                return False\n"
            "            self.frames[self.hand][1] = 0\n"
            "            self.hand = (self.hand + 1) % self.cap\n\n"
            "    def pages(self) -> List[int]:\n"
            "        return [p for p, _ in self.frames]\n"
        ),
    ),
    _mk_db(
        "db_slotted_page_layout",
        "storage_engines",
        "medium",
        "PostgreSQL-Style Slotted Page Allocator & In-Page Defragmentation",
        "Implement `SlottedPage(page_bytes: int, header_bytes: int = 8, slot_bytes: int = 4)` tracking `(offset, length)` tuple slots growing downward from `header` while payload bytes grow upward from `page_bytes`. Support `insert(payload_len) -> int | None` (slot ID), `delete(slot_id)` (marking tombstone `length=0`), and automatic `compact()` when fragmented free space can fit the record!",
        "SlottedPage",
        "O(1) insert (O(S) on compaction) and O(S) space",
        ["storage", "slotted-page", "heap-file"],
        [
            "sp = SlottedPage(100, 8, 4); s0 = sp.insert(30); s1 = sp.insert(30); assert s0 == 0 and s1 == 1 and sp.insert(30) is None",
            "sp = SlottedPage(100, 8, 4); s0 = sp.insert(30); s1 = sp.insert(30); sp.delete(s0); s2 = sp.insert(25); assert s2 == 2",
            "sp = SlottedPage(64, 8, 4); assert sp.insert(100) is None",
            "sp = SlottedPage(64, 8, 4); s0 = sp.insert(20); sp.delete(s0); assert sp.free_contiguous() < 52; s1 = sp.insert(40); assert s1 == 1",
        ],
        (
            "1. Maintain `free_lo = header + len(slots) * slot_bytes` growing upward and `free_hi` (initially `page_bytes`) growing downward.\n"
            "2. Fragmentation recovery invariant: if contiguous gap `free_hi - free_lo < need`, sum live tuple bytes; if `page_bytes - header - len(slots)*slot_bytes - live_bytes >= need`, run `compact()` packing live payloads tightly from `page_bytes` downward without changing existing slot IDs!\n"
            "3. Guard zero-length or oversized inserts cleanly.\n"
            "4. Complexity: O(1) fast-path insert, O(S) compaction."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "class SlottedPage:\n"
            '    """Fixed-size database heap page managing bidirectional slots and compaction."""\n\n'
            "    def __init__(self, page_bytes: int, header_bytes: int = 8, slot_bytes: int = 4) -> None:\n"
            "        self.page_bytes = page_bytes\n"
            "        self.header = header_bytes\n"
            "        self.slot_bytes = slot_bytes\n"
            "        self.free_hi = page_bytes\n"
            "        self.slots: List[List[int]] = []\n\n"
            "    def free_contiguous(self) -> int:\n"
            "        free_lo = self.header + len(self.slots) * self.slot_bytes\n"
            "        return self.free_hi - free_lo\n\n"
            "    def compact(self) -> None:\n"
            "        hi = self.page_bytes\n"
            "        for sl in self.slots:\n"
            "            if sl[1] > 0:\n"
            "                hi -= sl[1]\n"
            "                sl[0] = hi\n"
            "        self.free_hi = hi\n\n"
            "    def insert(self, payload_len: int) -> Optional[int]:\n"
            "        need = payload_len + self.slot_bytes\n"
            "        if self.free_contiguous() < need:\n"
            "            live = sum(ln for _off, ln in self.slots if ln > 0)\n"
            "            future_lo = self.header + (len(self.slots) + 1) * self.slot_bytes\n"
            "            if self.page_bytes - future_lo - live < payload_len:\n"
            "                return None\n"
            "            self.compact()\n"
            "        if self.free_contiguous() < need:\n"
            "            return None\n"
            "        self.free_hi -= payload_len\n"
            "        sid = len(self.slots)\n"
            "        self.slots.append([self.free_hi, payload_len])\n"
            "        return sid\n\n"
            "    def delete(self, slot_id: int) -> None:\n"
            "        if 0 <= slot_id < len(self.slots):\n"
            "            self.slots[slot_id][1] = 0\n"
        ),
    ),
    _mk_db(
        "db_two_pl_deadlock_wait_for_graph",
        "storage_engines",
        "medium",
        "2PL Lock-Manager Wait-For Graph Deadlock Cycle Detector",
        "Given lock requests `[(tx_id, resource, mode)]` (`mode` in `'S'|'X'`) processed in arrival order against an in-memory lock table (`S` shares with `S`; `X` conflicts with any other holder!), build the directed wait-for graph `waiter -> blocker` whenever a transaction must wait behind existing holder(s) and return `(deadlocked: bool, sorted_cycle_nodes)`.",
        "detect_lock_deadlock",
        "O(R + T + E) time and O(T + E) space",
        ["storage", "2pl", "deadlock", "wait-for-graph"],
        [
            "res = detect_lock_deadlock([(1,'A','X'),(2,'B','X'),(1,'B','S'),(2,'A','S')]); assert res[0] is True and set(res[1]) == {1, 2}",
            "res = detect_lock_deadlock([(1,'A','S'),(2,'A','S'),(3,'B','X')]); assert res == (False, [])",
            "res = detect_lock_deadlock([(1,'A','S'),(1,'A','X'),(2,'A','S')]); assert res[0] is False",
            "assert detect_lock_deadlock([]) == (False, [])",
        ],
        (
            "1. Track per-resource lock holders `{resource: {tx: mode}}`; `S` conflicts only with other txns holding `X`, while `X` conflicts with any other txn holding `S` or `X`.\n"
            "2. Wait-for invariant: if `tx` conflicts with existing holders on `resource`, add directed edges `tx -> holder` (`holder != tx`) without granting the lock; otherwise record lock grant (`X` upgrades `S`)!\n"
            "3. Run 3-color DFS (`0=unvisited, 1=visiting, 2=done`) to extract any cycle cleanly.\n"
            "4. Complexity: O(R * H + T + E) time and O(T + E) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, Dict, List, Set, Tuple\n\n\n"
            "def detect_lock_deadlock(\n"
            "    requests: List[Tuple[int, str, str]]\n"
            ") -> Tuple[bool, List[int]]:\n"
            '    """Build 2PL wait-for graph from lock trace and detect deadlock cycles."""\n'
            "    holders: DefaultDict[str, Dict[int, str]] = defaultdict(dict)\n"
            "    wfg: DefaultDict[int, Set[int]] = defaultdict(set)\n"
            "    nodes: Set[int] = set()\n"
            "    for tx, res, mode in requests:\n"
            "        nodes.add(tx)\n"
            "        cur = holders[res]\n"
            "        blockers = [\n"
            "            htx for htx, hmode in cur.items()\n"
            "            if htx != tx and (mode == 'X' or hmode == 'X')\n"
            "        ]\n"
            "        if blockers:\n"
            "            for b in blockers:\n"
            "                wfg[tx].add(b)\n"
            "        else:\n"
            "            prev = cur.get(tx)\n"
            "            cur[tx] = 'X' if (prev == 'X' or mode == 'X') else 'S'\n"
            "    color: Dict[int, int] = {u: 0 for u in nodes}\n"
            "    stack: List[int] = []\n"
            "    for start in sorted(nodes):\n"
            "        if color[start] != 0:\n"
            "            continue\n"
            "        def dfs(u: int) -> List[int]:\n"
            "            color[u] = 1\n"
            "            stack.append(u)\n"
            "            for v in sorted(wfg.get(u, ())):\n"
            "                if color[v] == 1:\n"
            "                    idx = stack.index(v)\n"
            "                    return sorted(stack[idx:])\n"
            "                if color[v] == 0:\n"
            "                    cyc = dfs(v)\n"
            "                    if cyc:\n"
            "                        return cyc\n"
            "            stack.pop()\n"
            "            color[u] = 2\n"
            "            return []\n"
            "        cyc = dfs(start)\n"
            "        if cyc:\n"
            "            return True, cyc\n"
            "    return False, []\n"
        ),
    ),
    _mk_db(
        "db_varint_leb128_zigzag_codec",
        "storage_engines",
        "medium",
        "Protobuf / SQLite Varint (Unsigned LEB128 + Signed ZigZag) Codec",
        "Implement `encode_signed_varints(nums: list[int]) -> bytes` and `decode_signed_varints(raw: bytes) -> list[int]` combining ZigZag mapping (`(n << 1) ^ (n >> 63)` for 64-bit signed ints or `(n * 2)` / `(-2*n - 1)`) with unsigned LEB128 7-bit continuation encoding, raising `ValueError` on truncated streams.",
        "roundtrip_signed_varints",
        "O(N * bytes_per_int) time and space",
        ["storage", "varint", "leb128", "zigzag"],
        [
            "assert roundtrip_signed_varints([0, -1, 1, -2, 127, -128, 10**9, -10**9]) == [0, -1, 1, -2, 127, -128, 10**9, -10**9]",
            "assert roundtrip_signed_varints([]) == []",
            "assert roundtrip_signed_varints([-(1 << 30), (1 << 30) - 1]) == [-(1 << 30), (1 << 30) - 1]",
            "assert roundtrip_signed_varints([42]) == [42]",
        ],
        (
            "1. ZigZag invariant maps negative numbers small: `u = 2 * n` if `n >= 0` else `-2 * n - 1` (bijective across arbitrary-precision Python ints!), and inverse `n = (u >> 1) ^ -(u & 1)`.\n"
            "2. LEB128 emits 7-bit chunks LSB-first setting high bit `0x80` on all non-final bytes.\n"
            "3. Guard truncated varints (`0x80` set at end of stream) by raising `ValueError`.\n"
            "4. Complexity: O(N * bytes_per_int) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def roundtrip_signed_varints(nums: List[int]) -> List[int]:\n"
            '    """Encode signed integers with ZigZag + LEB128 and decode them back."""\n'
            "    buf = bytearray()\n"
            "    for n in nums:\n"
            "        u = (n * 2) if n >= 0 else (-2 * n - 1)\n"
            "        while True:\n"
            "            byte = u & 0x7F\n"
            "            u >>= 7\n"
            "            if u:\n"
            "                buf.append(byte | 0x80)\n"
            "            else:\n"
            "                buf.append(byte)\n"
            "                break\n"
            "    out: List[int] = []\n"
            "    i = 0\n"
            "    while i < len(buf):\n"
            "        val = 0\n"
            "        shift = 0\n"
            "        while True:\n"
            "            if i >= len(buf):\n"
            "                raise ValueError('truncated varint')\n"
            "            b = buf[i]\n"
            "            i += 1\n"
            "            val |= (b & 0x7F) << shift\n"
            "            if not (b & 0x80):\n"
            "                break\n"
            "            shift += 7\n"
            "        out.append((val >> 1) ^ -(val & 1))\n"
            "    return out\n"
        ),
    ),
    _mk_db(
        "db_columnar_rle_delta_codec",
        "storage_engines",
        "easy",
        "Columnar Time-Series Delta-Encoding + Run-Length Compression",
        "Encode sorted integer timestamps `ts: list[int]` into `(first_val, [(delta, run_count)])` via Delta + RLE, then implement `decompress_timestamps(encoded)` reconstructing the exact original list.",
        "roundtrip_delta_rle",
        "O(N) time and O(runs) space",
        ["storage", "columnar", "rle", "compression"],
        [
            "assert roundtrip_delta_rle([100, 110, 120, 130, 135, 140]) == [100, 110, 120, 130, 135, 140]",
            "assert roundtrip_delta_rle([]) == []",
            "assert roundtrip_delta_rle([42]) == [42]",
            "assert roundtrip_delta_rle([10, 10, 10, 20, 30]) == [10, 10, 10, 20, 30]",
        ],
        (
            "1. Store `first = ts[0]` and successive differences `d_i = ts[i] - ts[i - 1]` grouped into `(delta, count)` runs.\n"
            "2. Compression invariant: uniform periodic telemetry `(100, 110, 120, ...)` collapses `N` entries into a SINGLE `(10, N - 1)` run while decoding recovers every point bit-exactly via cumulative summation!\n"
            "3. Handle empty `[]` and singleton `[42]` cleanly.\n"
            "4. Complexity: O(N) time and O(runs) compressed space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def roundtrip_delta_rle(ts: List[int]) -> List[int]:\n"
            '    """Compress sorted integer column via Delta + Run-Length Encoding and decode back."""\n'
            "    if not ts:\n"
            "        return []\n"
            "    first = ts[0]\n"
            "    runs: List[Tuple[int, int]] = []\n"
            "    for i in range(1, len(ts)):\n"
            "        d = ts[i] - ts[i - 1]\n"
            "        if runs and runs[-1][0] == d:\n"
            "            runs[-1] = (d, runs[-1][1] + 1)\n"
            "        else:\n"
            "            runs.append((d, 1))\n"
            "    out = [first]\n"
            "    cur = first\n"
            "    for d, cnt in runs:\n"
            "        for _ in range(cnt):\n"
            "            cur += d\n"
            "            out.append(cur)\n"
            "    return out\n"
        ),
    ),
    _mk_db(
        "db_external_kway_merge_sort",
        "storage_engines",
        "medium",
        "External K-Way Sorted Run Merger with Deduplication Option",
        "Given `k` pre-sorted integer runs `runs: list[list[int]]` and `dedup: bool = False`, merge all runs into a single ascending list in `O(N log K)` time using `heapq` (skipping empty runs safely!).",
        "kway_merge_runs",
        "O(N log K) time and O(K + N) space",
        ["storage", "external-sort", "k-way-merge"],
        [
            "assert kway_merge_runs([[1, 4, 7], [], [2, 4, 8], [0]]) == [0, 1, 2, 4, 4, 7, 8]",
            "assert kway_merge_runs([[1, 4], [1, 2, 4]], dedup=True) == [1, 2, 4]",
            "assert kway_merge_runs([[], []]) == []",
            "assert kway_merge_runs([]) == []",
        ],
        (
            "1. Seed min-heap with `(run[0], run_idx, 0)` ONLY for non-empty runs.\n"
            "2. Heap invariant: pop smallest `(val, r_i, idx)`, append `val` (unless `dedup` and `out[-1] == val`), and push `(runs[r_i][idx + 1], r_i, idx + 1)` if next element exists!\n"
            "3. Handle arbitrary empty sublists without index errors.\n"
            "4. Complexity: O(N log K) time and O(K + N) space."
        ),
        (
            "import heapq\nfrom typing import List, Tuple\n\n\n"
            "def kway_merge_runs(runs: List[List[int]], dedup: bool = False) -> List[int]:\n"
            '    """Merge K sorted runs using an O(N log K) min-heap."""\n'
            "    heap: List[Tuple[int, int, int]] = [\n"
            "        (r[0], ri, 0) for ri, r in enumerate(runs) if r\n"
            "    ]\n"
            "    heapq.heapify(heap)\n"
            "    out: List[int] = []\n"
            "    while heap:\n"
            "        val, ri, idx = heapq.heappop(heap)\n"
            "        if not dedup or not out or out[-1] != val:\n"
            "            out.append(val)\n"
            "        nxt = idx + 1\n"
            "        if nxt < len(runs[ri]):\n"
            "            heapq.heappush(heap, (runs[ri][nxt], ri, nxt))\n"
            "    return out\n"
        ),
    ),
    _mk_db(
        "db_hash_join_volcano_pipeline",
        "storage_engines",
        "medium",
        "Volcano Hash-Join + Filter + Top-K Projection Pipeline",
        "Given `left_rows: list[dict]`, `right_rows: list[dict]`, `join_key: str`, `min_amount: int`, and `limit: int`, build a hash table on the smaller relation's `join_key`, perform inner equi-join filtering `row['amount'] >= min_amount`, sort descending by `(amount, id)`, and return top `limit` projected `(id, name, amount)` tuples.",
        "execute_hash_join_topk",
        "O(|L| + |R| + M log M) time and O(min(|L|,|R|) + M) space",
        ["storage", "hash-join", "query-engine"],
        [
            "L = [{'id':1,'uid':10,'amount':50},{'id':2,'uid':20,'amount':90}]; R = [{'uid':10,'name':'A'},{'uid':20,'name':'B'}]; assert execute_hash_join_topk(L, R, 'uid', 60, 5) == [(2, 'B', 90)]",
            "assert execute_hash_join_topk([], [{'uid':1,'name':'A'}], 'uid', 0, 5) == []",
            "L = [{'id':1,'uid':1,'amount':10},{'id':2,'uid':1,'amount':10}]; R = [{'uid':1,'name':'X'}]; assert execute_hash_join_topk(L, R, 'uid', 0, 1) == [(2, 'X', 10)]",
            "L = [{'id':1,'uid':9,'amount':100}]; R = [{'uid':2,'name':'Y'}]; assert execute_hash_join_topk(L, R, 'uid', 0, 5) == []",
        ],
        (
            "1. Build hash bucket index `buckets[key]` on the `right_rows` dimension relation (preserving duplicates for M:N joins!).\n"
            "2. Push selection predicate `row['amount'] >= min_amount` BEFORE probing buckets to cut join probing cost!\n"
            "3. Project `(id, name, amount)`, sort by `(-amount, -id)`, and truncate to `limit`.\n"
            "4. Complexity: O(|L| + |R| + M log M) time and O(|R| + M) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import Any, DefaultDict, Dict, List, Tuple\n\n\n"
            "def execute_hash_join_topk(\n"
            "    left_rows: List[Dict[str, Any]],\n"
            "    right_rows: List[Dict[str, Any]],\n"
            "    join_key: str,\n"
            "    min_amount: int,\n"
            "    limit: int,\n"
            ") -> List[Tuple[int, str, int]]:\n"
            '    """Execute inner hash join with pushed filter and top-k sort."""\n'
            "    if limit <= 0 or not left_rows or not right_rows:\n"
            "        return []\n"
            "    ht: DefaultDict[Any, List[Dict[str, Any]]] = defaultdict(list)\n"
            "    for r in right_rows:\n"
            "        if join_key in r:\n"
            "            ht[r[join_key]].append(r)\n"
            "    matched: List[Tuple[int, str, int]] = []\n"
            "    for l in left_rows:\n"
            "        amt = int(l.get('amount', 0))\n"
            "        if amt < min_amount:\n"
            "            continue\n"
            "        for r in ht.get(l.get(join_key), ()):\n"
            "            matched.append((int(l['id']), str(r['name']), amt))\n"
            "    matched.sort(key=lambda t: (-t[2], -t[0]))\n"
            "    return matched[:limit]\n"
        ),
    ),
    _mk_db(
        "db_ssi_rw_antidependency_cycle",
        "storage_engines",
        "hard",
        "Serializable Snapshot Isolation (SSI) Read-Write Antidependency Cycle Detector",
        "Given committed/committing transaction read-sets `reads[tx]`, write-sets `writes[tx]`, and concurrent snapshot overlaps `concurrent_pairs: set[tuple[int, int]]`, construct directed `rw`-antidependency edges (`t1 -> t2` when `t1` reads key `k` written concurrently by `t2`!) and detect dangerous two-consecutive `rw` pivots or cycles returning `(serializable: bool, sorted_conflict_edges)`.",
        "check_ssi_serializability",
        "O(T^2 * K) time and O(T^2) space",
        ["storage", "ssi", "serializability", "concurrency-control"],
        [
            "res = check_ssi_serializability({1:{'x'}, 2:{'y'}}, {1:{'y'}, 2:{'x'}}, {(1,2),(2,1)}); assert not res[0] and (1,2) in res[1] and (2,1) in res[1]",
            "res = check_ssi_serializability({1:{'x'}}, {2:{'x'}}, {(1,2)}); assert res[0] is True and res[1] == [(1, 2)]",
            "res = check_ssi_serializability({1:{'x'}, 2:{'y'}}, {1:{'y'}, 2:{'z'}}, {(2,1)}); assert res == (True, [(2, 1)])",
            "assert check_ssi_serializability({}, {}, set()) == (True, [])",
        ],
        (
            "1. An `rw`-antidependency edge `t1 -rw-> t2` arises whenever `t1` and `t2` run concurrently (`(t1, t2) in concurrent_pairs`) and `reads[t1] & writes[t2]` is non-empty!\n"
            "2. Cahill SSI dangerous-structure invariant: under Snapshot Isolation, non-serializable anomalies ALWAYS require a cycle (and specifically two adjacent `rw` edges `t1 -> t2 -> t3` or cycle `t1 -> ... -> t1` in the `rw` serialization graph!). Here check exact directed cycle existence in the `rw` graph.\n"
            "3. Return `(no_cycle, sorted(rw_edges))`.\n"
            "4. Complexity: O(T^2 * |keys|) time and O(T^2) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, Dict, List, Set, Tuple\n\n\n"
            "def check_ssi_serializability(\n"
            "    reads: Dict[int, Set[str]],\n"
            "    writes: Dict[int, Set[str]],\n"
            "    concurrent_pairs: Set[Tuple[int, int]],\n"
            ") -> Tuple[bool, List[Tuple[int, int]]]:\n"
            '    """Detect rw-antidependency cycles among concurrent MVCC transactions."""\n'
            "    edges: Set[Tuple[int, int]] = set()\n"
            "    adj: DefaultDict[int, List[int]] = defaultdict(list)\n"
            "    for t1, t2 in concurrent_pairs:\n"
            "        if t1 != t2 and (reads.get(t1, set()) & writes.get(t2, set())):\n"
            "            edges.add((t1, t2))\n"
            "            adj[t1].append(t2)\n"
            "    state: Dict[int, int] = {}\n"
            "    def has_cycle(u: int) -> bool:\n"
            "        state[u] = 1\n"
            "        for v in adj.get(u, ()):\n"
            "            if state.get(v, 0) == 1:\n"
            "                return True\n"
            "            if state.get(v, 0) == 0 and has_cycle(v):\n"
            "                return True\n"
            "        state[u] = 2\n"
            "        return False\n"
            "    cyclic = any(state.get(t, 0) == 0 and has_cycle(t) for t in list(adj))\n"
            "    return (not cyclic), sorted(edges)\n"
        ),
    ),
    _mk_db(
        "db_lruk_cache_evictor",
        "storage_engines",
        "medium",
        "LRU-K (`K = 2`) Scan-Resistant Buffer Cache Evictor",
        "Implement `LRU2Cache(capacity: int)` tracking up to the last `2` access timestamps per key: a sequential one-hit scan page has only 1 history entry (`k2_dist = -1`), so when evicting at full capacity, evict the resident key with the SMALLEST `2nd-most-recent` timestamp (`-1` for single-touch pages, tie-breaking by oldest single-touch timestamp!).",
        "LRU2Cache",
        "O(1) access/get (O(C) scan eviction) and O(C) space",
        ["storage", "lru-k", "scan-resistance"],
        [
            "c = LRU2Cache(2); c.put(1, 1); c.put(1, 1); c.put(2, 2); c.put(3, 3); assert c.get(1) == 1 and c.get(2) is None",
            "c = LRU2Cache(2); c.put(1, 10); c.put(2, 20); assert c.get(1) == 10 and c.get(2) == 20",
            "c = LRU2Cache(2); c.put(1, 1); c.put(1, 1); c.put(2, 2); c.put(2, 2); c.put(3, 3); assert c.get(1) is None and c.get(2) == 2",
            "assert LRU2Cache(1).get(99) is None",
        ],
        (
            "1. Store `history[key] -> deque(maxlen=2)` of monotonic logical tick numbers across `get` and `put`.\n"
            "2. Scan-resistance invariant: when full, rank resident keys by `(history[k][-2] if len(history[k]) == 2 else -1, history[k][-1])`; single-access scan pages (`-1`) are always evicted BEFORE hot pages with `>= 2` accesses!\n"
            "3. Handle cache hit updates and capacity 1 cleanly.\n"
            "4. Complexity: O(1) hit and O(C) eviction scan, O(C) space."
        ),
        (
            "from collections import deque\nfrom typing import Deque, Dict, Optional\n\n\n"
            "class LRU2Cache:\n"
            '    """Scan-resistant LRU-2 buffer pool cache prioritizing 2nd-last access recency."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self.cap = max(1, capacity)\n"
            "        self.data: Dict[int, int] = {}\n"
            "        self.hist: Dict[int, Deque[int]] = {}\n"
            "        self.tick = 0\n\n"
            "    def _touch(self, key: int) -> None:\n"
            "        self.tick += 1\n"
            "        dq = self.hist.setdefault(key, deque(maxlen=2))\n"
            "        dq.append(self.tick)\n\n"
            "    def get(self, key: int) -> Optional[int]:\n"
            "        if key not in self.data:\n"
            "            return None\n"
            "        self._touch(key)\n"
            "        return self.data[key]\n\n"
            "    def put(self, key: int, val: int) -> None:\n"
            "        if key in self.data:\n"
            "            self.data[key] = val\n"
            "            self._touch(key)\n"
            "            return\n"
            "        if len(self.data) >= self.cap:\n"
            "            victim = min(\n"
            "                self.data,\n"
            "                key=lambda k: (self.hist[k][0] if len(self.hist[k]) == 2 else -1, self.hist[k][-1]),\n"
            "            )\n"
            "            del self.data[victim]\n"
            "            self.hist.pop(victim, None)\n"
            "        self.data[key] = val\n"
            "        self._touch(key)\n"
        ),
    ),
    _mk_db(
        "db_inverted_index_phrase_near",
        "storage_engines",
        "medium",
        "Positional Inverted Index Supporting Ordered `NEAR/k` Phrase Queries",
        "Build a positional inverted index from `docs: dict[int, list[str]]` and implement `search_ordered_near(docs, word_a, word_b, max_gap) -> list[int]` returning sorted `doc_id`s where `word_b` appears at position `pos_b` after `word_a` (`1 <= pos_b - pos_a <= max_gap + 1`, so `max_gap=0` is exact adjacent phrase `'word_a word_b'`).",
        "search_ordered_near",
        "O(total_tokens + |P_a| + |P_b|) time and O(total_tokens) space",
        ["storage", "inverted-index", "phrase-search"],
        [
            "docs = {1: ['fast','kv','store'], 2: ['fast','distributed','kv','store'], 3: ['kv','fast']}; assert search_ordered_near(docs, 'fast', 'kv', 0) == [1]",
            "docs = {1: ['fast','kv','store'], 2: ['fast','distributed','kv','store'], 3: ['kv','fast']}; assert search_ordered_near(docs, 'fast', 'kv', 1) == [1, 2]",
            "assert search_ordered_near({}, 'a', 'b', 2) == []",
            "docs = {10: ['x','a','b'], 11: ['a','y','z','b']}; assert search_ordered_near(docs, 'a', 'b', 2) == [10, 11]",
        ],
        (
            "1. Index sorted positional occurrence lists `index[token][doc_id] = [pos0, pos1, ...]`.\n"
            "2. Two-pointer merge invariant: intersect candidate `doc_id`s present in BOTH postings lists, then advance pointers `(i, j)` over sorted positions `pa` and `pb` checking `1 <= pb[j] - pa[i] <= max_gap + 1` in linear time!\n"
            "3. Notice `word_a == word_b` works cleanly because `pb[j] - pa[i] >= 1` forbids matching a token with itself.\n"
            "4. Complexity: O(total_tokens) build and O(|P_a| + |P_b|) query."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, Dict, List\n\n\n"
            "def search_ordered_near(\n"
            "    docs: Dict[int, List[str]], word_a: str, word_b: str, max_gap: int\n"
            ") -> List[int]:\n"
            '    """Find documents where word_b follows word_a within max_gap intervening words."""\n'
            "    inv: DefaultDict[str, DefaultDict[int, List[int]]] = defaultdict(lambda: defaultdict(list))\n"
            "    for did, toks in docs.items():\n"
            "        for pos, tok in enumerate(toks):\n"
            "            inv[tok][did].append(pos)\n"
            "    pa_docs = inv.get(word_a, {})\n"
            "    pb_docs = inv.get(word_b, {})\n"
            "    hits: List[int] = []\n"
            "    for did in sorted(set(pa_docs) & set(pb_docs)):\n"
            "        la, lb = pa_docs[did], pb_docs[did]\n"
            "        i = j = 0\n"
            "        while i < len(la) and j < len(lb):\n"
            "            diff = lb[j] - la[i]\n"
            "            if 1 <= diff <= max_gap + 1:\n"
            "                hits.append(did)\n"
            "                break\n"
            "            if diff < 1:\n"
            "                j += 1\n"
            "            else:\n"
            "                i += 1\n"
            "    return hits\n"
        ),
    ),
    _mk_db(
        "db_sort_merge_join_ranges",
        "storage_engines",
        "medium",
        "Sort-Merge Join Executor Handling Duplicate Join Keys Safely",
        "Implement `sort_merge_join(left: list[tuple[int, str]], right: list[tuple[int, str]]) -> list[tuple[int, str, str]]` sorting both relations by `key` and performing a two-pointer merge join emitting the Cartesian product `(k, lv, rv)` for matching key groups, sorted deterministically.",
        "sort_merge_join",
        "O(L log L + R log R + out) time and space",
        ["storage", "sort-merge-join", "query-engine"],
        [
            "assert sort_merge_join([(2,'b'),(1,'a1'),(1,'a2')], [(1,'x'),(1,'y'),(3,'z')]) == [(1,'a1','x'),(1,'a1','y'),(1,'a2','x'),(1,'a2','y')]",
            "assert sort_merge_join([], [(1,'x')]) == []",
            "assert sort_merge_join([(1,'a')], [(2,'b')]) == []",
            "assert sort_merge_join([(5,'q')], [(5,'p')]) == [(5,'q','p')]",
        ],
        (
            "1. Sort `left` and `right` lexicographically by `(key, val)`.\n"
            "2. Group-block invariant: whenever `sl[i][0] == sr[j][0]`, advance `i2` across all `left` rows with equal key and `j2` across all `right` rows with equal key, emit `sl[i:i2] x sr[j:j2]`, then jump `i = i2, j = j2` (never quadratic when keys are unique, exact Cartesian block on duplicates!).\n"
            "3. Handle empty inputs and zero-match runs cleanly.\n"
            "4. Complexity: O(L log L + R log R + output) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def sort_merge_join(\n"
            "    left: List[Tuple[int, str]], right: List[Tuple[int, str]]\n"
            ") -> List[Tuple[int, str, str]]:\n"
            '    """Execute sort-merge inner join handling duplicate-key runs accurately."""\n'
            "    sl = sorted(left)\n"
            "    sr = sorted(right)\n"
            "    out: List[Tuple[int, str, str]] = []\n"
            "    i = j = 0\n"
            "    while i < len(sl) and j < len(sr):\n"
            "        if sl[i][0] < sr[j][0]:\n"
            "            i += 1\n"
            "        elif sl[i][0] > sr[j][0]:\n"
            "            j += 1\n"
            "        else:\n"
            "            k = sl[i][0]\n"
            "            i2 = i\n"
            "            while i2 < len(sl) and sl[i2][0] == k:\n"
            "                i2 += 1\n"
            "            j2 = j\n"
            "            while j2 < len(sr) and sr[j2][0] == k:\n"
            "                j2 += 1\n"
            "            for a in range(i, i2):\n"
            "                for b in range(j, j2):\n"
            "                    out.append((k, sl[a][1], sr[b][1]))\n"
            "            i, j = i2, j2\n"
            "    return out\n"
        ),
    ),
    _mk_db(
        "db_selinger_dp_join_order",
        "storage_engines",
        "hard",
        "Selinger Style DP Join-Order Optimizer Minimizing Intermediate Cardinality",
        "Given `n` relations (`0..n-1`) with base sizes `card[i]` and symmetric join selectivities `sel[i][j]` (`0 < sel <= 1.0`, `1.0` if cross-join), use bitmask DP over subsets `1..(1<<n)-1` (`cost(S) = min_{A|B=S} (cost(A) + cost(B) + est_size(A)*est_size(B))` where `est_size(S) = est_size(A)*est_size(B)*prod_{a in A, b in B} sel[a][b]`) to return `(min_join_cost, optimal_size)`.",
        "optimize_join_order",
        "O(3^N) time and O(2^N) space",
        ["storage", "query-optimizer", "selinger-dp"],
        [
            "c, sz = optimize_join_order([1000, 10, 1000], [[1.0, 0.01, 1.0], [0.01, 1.0, 0.01], [1.0, 0.01, 1.0]]); assert abs(c - 110000.0) < 1e-6 and abs(sz - 1000.0) < 1e-6",
            "c, sz = optimize_join_order([100], [[1.0]]); assert c == 0.0 and sz == 100.0",
            "assert optimize_join_order([], []) == (0.0, 0.0)",
            "c, sz = optimize_join_order([10, 20], [[1.0, 0.5], [0.5, 1.0]]); assert c == 200.0 and sz == 100.0",
        ],
        (
            "1. Precompute exact output cardinality `size[mask]` for every subset `mask`: `prod_{i in mask} card[i] * prod_{i < j in mask} sel[i][j]`.\n"
            "2. Bushy Selinger DP recurrence: enumerate non-empty proper submasks `sub = (mask - 1) & mask` (`3^N` total transitions) checking `cost[mask] = min(cost[sub] + cost[mask ^ sub] + size[sub] * size[mask ^ sub])` (halving symmetry by requiring `sub < (mask ^ sub)`!).\n"
            "3. Base singletons have `cost = 0.0` (scan cost excluded to isolate join plan comparison).\n"
            "4. Complexity: O(3^N) time and O(2^N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def optimize_join_order(\n"
            "    card: List[float], sel: List[List[float]]\n"
            ") -> Tuple[float, float]:\n"
            '    """Find minimum-cost bushy join plan via subset Selinger DP."""\n'
            "    n = len(card)\n"
            "    if n == 0:\n"
            "        return 0.0, 0.0\n"
            "    full = 1 << n\n"
            "    size = [1.0] * full\n"
            "    for mask in range(1, full):\n"
            "        bits = [i for i in range(n) if (mask >> i) & 1]\n"
            "        s = 1.0\n"
            "        for i in bits:\n"
            "            s *= card[i]\n"
            "        for idx, i in enumerate(bits):\n"
            "            for j in bits[idx + 1:]:\n"
            "                s *= sel[i][j]\n"
            "        size[mask] = s\n"
            "    dp = [float('inf')] * full\n"
            "    for i in range(n):\n"
            "        dp[1 << i] = 0.0\n"
            "    for mask in range(1, full):\n"
            "        if mask & (mask - 1) == 0:\n"
            "            continue\n"
            "        sub = (mask - 1) & mask\n"
            "        while sub > 0:\n"
            "            other = mask ^ sub\n"
            "            if sub < other:\n"
            "                cand = dp[sub] + dp[other] + size[sub] * size[other]\n"
            "                if cand < dp[mask]:\n"
            "                    dp[mask] = cand\n"
            "            sub = (sub - 1) & mask\n"
            "    return round(dp[full - 1], 4), round(size[full - 1], 4)\n"
        ),
    ),
    _mk_db(
        "db_skip_list_deterministic_levels",
        "storage_engines",
        "hard",
        "Hash-Seeded SkipList Supporting `insert`, `search` & `range_scan`",
        "Implement a `SkipList` (max level 16) deriving each key's deterministic tower height from trailing zero bits of `sha256(str(key))` (`1..max_level`), supporting `insert(key, val)`, `search(key) -> val | None`, and `range_scan(lo, hi) -> list[tuple[int, Any]]`.",
        "SkipList",
        "O(log N) expected search/insert and O(log N + K) range scan",
        ["storage", "skiplist", "memtable"],
        [
            "sl = SkipList(); [sl.insert(k, k*2) for k in [5,1,9,3,7]]; assert sl.search(3) == 6 and sl.search(4) is None",
            "sl = SkipList(); [sl.insert(k, str(k)) for k in range(20)]; assert [k for k, _ in sl.range_scan(8, 12)] == [8,9,10,11,12]",
            "sl = SkipList(); sl.insert(10, 'a'); sl.insert(10, 'b'); assert sl.search(10) == 'b'",
            "assert SkipList().range_scan(0, 10) == []",
        ],
        (
            "1. Keep sentinel `_SkipNode` head with `max_level` forward pointers initialized to `None`.\n"
            "2. Search-path invariant: descend from top level `cur_level - 1` down to `0`, stepping forward while `nxt.key < key` and recording `update[lvl] = cur` so inserts splice cleanly in one pass without global locking!\n"
            "3. Deterministic height via `sha256` zero-bit count guarantees reproducible tests without global RNG state.\n"
            "4. Complexity: O(log N) expected search/insert and O(log N + K) range scan."
        ),
        (
            "import hashlib\nfrom typing import Any, List, Optional, Tuple\n\n\n"
            "class _SLNode:\n"
            "    def __init__(self, key: int, val: Any, lvl: int) -> None:\n"
            "        self.key = key\n"
            "        self.val = val\n"
            "        self.fwd: List[Optional['_SLNode']] = [None] * lvl\n\n\n"
            "class SkipList:\n"
            '    """Deterministic-height SkipList supporting O(log N) point and range queries."""\n\n'
            "    def __init__(self, max_level: int = 16) -> None:\n"
            "        self.max_level = max_level\n"
            "        self.level = 1\n"
            "        self.head = _SLNode(-10**18, None, max_level)\n\n"
            "    def _height(self, key: int) -> int:\n"
            "        h = int.from_bytes(hashlib.sha256(str(key).encode()).digest()[:4], 'big')\n"
            "        lvl = 1\n"
            "        while lvl < self.max_level and (h & 1) == 0:\n"
            "            lvl += 1\n"
            "            h >>= 1\n"
            "        return lvl\n\n"
            "    def search(self, key: int) -> Optional[Any]:\n"
            "        cur = self.head\n"
            "        for i in range(self.level - 1, -1, -1):\n"
            "            while cur.fwd[i] is not None and cur.fwd[i].key < key:\n"
            "                cur = cur.fwd[i]\n"
            "        cand = cur.fwd[0]\n"
            "        return cand.val if (cand is not None and cand.key == key) else None\n\n"
            "    def insert(self, key: int, val: Any) -> None:\n"
            "        upd: List[Optional[_SLNode]] = [None] * self.max_level\n"
            "        cur = self.head\n"
            "        for i in range(self.level - 1, -1, -1):\n"
            "            while cur.fwd[i] is not None and cur.fwd[i].key < key:\n"
            "                cur = cur.fwd[i]\n"
            "            upd[i] = cur\n"
            "        cand = cur.fwd[0]\n"
            "        if cand is not None and cand.key == key:\n"
            "            cand.val = val\n"
            "            return\n"
            "        lvl = self._height(key)\n"
            "        if lvl > self.level:\n"
            "            for i in range(self.level, lvl):\n"
            "                upd[i] = self.head\n"
            "            self.level = lvl\n"
            "        node = _SLNode(key, val, lvl)\n"
            "        for i in range(lvl):\n"
            "            prev = upd[i]\n"
            "            node.fwd[i] = prev.fwd[i]\n"
            "            prev.fwd[i] = node\n\n"
            "    def range_scan(self, lo: int, hi: int) -> List[Tuple[int, Any]]:\n"
            "        cur = self.head\n"
            "        for i in range(self.level - 1, -1, -1):\n"
            "            while cur.fwd[i] is not None and cur.fwd[i].key < lo:\n"
            "                cur = cur.fwd[i]\n"
            "        cur = cur.fwd[0]\n"
            "        out: List[Tuple[int, Any]] = []\n"
            "        while cur is not None and cur.key <= hi:\n"
            "            out.append((cur.key, cur.val))\n"
            "            cur = cur.fwd[0]\n"
            "        return out\n"
        ),
    ),
    _mk_db(
        "db_roaring_container_intersect",
        "storage_engines",
        "medium",
        "Roaring-Style Hybrid Sorted-Array & Bitset Posting List Intersection",
        "Implement `intersect_sorted_arrays(a: list[int], b: list[int]) -> list[int]` choosing between two-pointer scan when sizes are balanced (`len_a * 8 >= len_b` and vice versa) vs galloping binary search (`bisect_left` over the larger list) when skewed (`min_len << max_len`), returning sorted common IDs without duplicates.",
        "intersect_sorted_arrays",
        "O(min(A,B) * log(max/min)) galloping or O(A+B)",
        ["storage", "roaring-bitmap", "galloping-search"],
        [
            "assert intersect_sorted_arrays([1, 2, 2, 5, 9], [2, 3, 5, 10]) == [2, 5]",
            "assert intersect_sorted_arrays([5, 500], list(range(1000))) == [5, 500]",
            "assert intersect_sorted_arrays([], [1, 2, 3]) == []",
            "assert intersect_sorted_arrays([1, 3, 5], [2, 4, 6]) == []",
        ],
        (
            "1. Order `small, large` so `len(small) <= len(large)`.\n"
            "2. Adaptive galloping invariant: when `len(large) > 8 * len(small)`, advance `lo = bisect_left(large, x, lo)` for each distinct `x in small` (`O(|small| log |large|)` vs linear scan!), otherwise run two-pointer merge!\n"
            "3. Deduplicate repeated IDs cleanly in the output.\n"
            "4. Complexity: O(min(|A|, |B|) log(|A|+|B|)) worst-case and O(|A|+|B|) balanced time."
        ),
        (
            "import bisect\nfrom typing import List\n\n\n"
            "def intersect_sorted_arrays(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Intersect two sorted integer lists adaptively via galloping or two-pointer merge."""\n'
            "    if not a or not b:\n"
            "        return []\n"
            "    small, large = (a, b) if len(a) <= len(b) else (b, a)\n"
            "    out: List[int] = []\n"
            "    if len(large) > 8 * len(small):\n"
            "        lo = 0\n"
            "        for x in small:\n"
            "            if out and out[-1] == x:\n"
            "                continue\n"
            "            idx = bisect.bisect_left(large, x, lo)\n"
            "            if idx < len(large) and large[idx] == x:\n"
            "                out.append(x)\n"
            "            lo = idx\n"
            "        return out\n"
            "    i = j = 0\n"
            "    while i < len(small) and j < len(large):\n"
            "        if small[i] < large[j]:\n"
            "            i += 1\n"
            "        elif small[i] > large[j]:\n"
            "            j += 1\n"
            "        else:\n"
            "            if not out or out[-1] != small[i]:\n"
            "                out.append(small[i])\n"
            "            i += 1\n"
            "            j += 1\n"
            "    return out\n"
        ),
    ),
    _mk_db(
        "db_wal_checkpoint_truncation",
        "storage_engines",
        "medium",
        "ARIES Checkpoint Dirty-Page Table `recLSN` Safe WAL Truncation Point",
        "Given `dirty_page_rec_lsns: list[int]`, `active_tx_first_lsns: list[int]`, `last_lsn: int`, and WAL segments `[(min_lsn, max_lsn)]`, compute `safe_lsn = min(dirty_page_rec_lsns + active_tx_first_lsns, default=last_lsn + 1)` and return segments eligible for deletion (`max_lsn < safe_lsn`).",
        "find_reclaimable_wal_segments",
        "O(D + T + S) time and O(S) space",
        ["storage", "wal", "checkpoint", "rec-lsn"],
        [
            "assert find_reclaimable_wal_segments([15, 30], [20], 40, [(1,10),(11,25),(26,40)]) == [(1, 10)]",
            "assert find_reclaimable_wal_segments([], [], 40, [(1,20),(21,40)]) == [(1,20),(21,40)]",
            "assert find_reclaimable_wal_segments([5], [], 40, [(1,10),(11,40)]) == []",
            "assert find_reclaimable_wal_segments([], [12], 40, [(1,10),(11,20)]) == [(1, 10)]",
        ],
        (
            "1. ARIES Redo/Undo low-water mark invariant: recovery needs every WAL record from `min(min_recLSN, min_firstLSN)` forward — deleting earlier segments risks unrecoverable dirty pages or un-undoable active transactions!\n"
            "2. When BOTH lists are empty (clean quiescent checkpoint), every segment up to `last_lsn` is reclaimable (`safe_lsn = last_lsn + 1`).\n"
            "3. Only drop segments with `max_lsn < safe_lsn`.\n"
            "4. Complexity: O(D + T + S) time and O(S) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_reclaimable_wal_segments(\n"
            "    dirty_rec_lsns: List[int],\n"
            "    active_first_lsns: List[int],\n"
            "    last_lsn: int,\n"
            "    segments: List[Tuple[int, int]],\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Identify WAL segments safely reclaimable below ARIES Redo/Undo low-water mark."""\n'
            "    bounds = dirty_rec_lsns + active_first_lsns\n"
            "    safe_lsn = min(bounds) if bounds else (last_lsn + 1)\n"
            "    return [seg for seg in segments if seg[1] < safe_lsn]\n"
        ),
    ),

    # ==================== ADVANCED SQLITE3 (FTS5, TRIGGERS, JSON1, EXPLAIN, CTE, WINDOWS) ====================
    _mk_db(
        "sql_fts5_bm25_phrase_snippet",
        "sqlite_data",
        "medium",
        "SQLite FTS5 Full-Text Search with BM25 Ranking & Prefix Match",
        "Create an in-memory SQLite FTS5 virtual table `docs_fts(doc_id UNINDEXED, title, body)`, populate `docs: list[tuple[int, str, str]]`, and execute `MATCH ?` query ordered by built-in `bm25(docs_fts)` ascending (FTS5 `bm25` returns negative scores where more negative = better!) returning `[(doc_id, title)]`.",
        "sqlite_fts5_search",
        "O(N + hits log hits) time and O(N) SQLite FTS5 index",
        ["sqlite3", "fts5", "bm25", "full-text-search"],
        [
            "docs = [(1, 'SQLite Guide', 'FTS5 full text search engine'), (2, 'Python Async', 'asyncio event loop tasks'), (3, 'SQLite Tuning', 'WAL mode and FTS5 ranking')]; res = sqlite_fts5_search(docs, 'FTS5'); assert [d for d, _ in res] == [1, 3] or set(d for d, _ in res) == {1, 3}",
            "docs = [(1, 'Rust', 'memory safety'), (2, 'Rust Async', 'tokio runtime safety rust')]; res = sqlite_fts5_search(docs, 'rust'); assert res[0][0] == 2",
            "assert sqlite_fts5_search([(1, 'Hi', 'world')], 'missing') == []",
            "assert sqlite_fts5_search([], 'anything') == []",
        ],
        (
            "1. Create `CREATE VIRTUAL TABLE docs_fts USING fts5(doc_id UNINDEXED, title, body)` and insert corpus safely with parameterized `?` bindings.\n"
            "2. FTS5 invariant: `bm25(docs_fts)` returns NEGATIVE relevance scores (smaller = better match), so `ORDER BY bm25(docs_fts) ASC, doc_id ASC` places highest-relevance hits first!\n"
            "3. Guard empty queries or empty corpus cleanly and close connection.\n"
            "4. Complexity: O(N + hits log hits) inside SQLite C FTS5 engine."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_fts5_search(\n"
            "    docs: List[Tuple[int, str, str]], query: str\n"
            ") -> List[Tuple[int, str]]:\n"
            '    """Index documents in SQLite FTS5 and rank matches by built-in bm25()."""\n'
            "    if not docs or not query.strip():\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE VIRTUAL TABLE docs_fts USING fts5(doc_id UNINDEXED, title, body)')\n"
            "        conn.executemany('INSERT INTO docs_fts(doc_id, title, body) VALUES (?, ?, ?)', docs)\n"
            "        rows = conn.execute(\n"
            "            'SELECT doc_id, title FROM docs_fts WHERE docs_fts MATCH ? ORDER BY bm25(docs_fts) ASC, doc_id ASC',\n"
            "            (query,),\n"
            "        ).fetchall()\n"
            "        return [(int(r[0]), str(r[1])) for r in rows]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_trigger_balance_invariant_audit",
        "sqlite_data",
        "medium",
        "SQLite `BEFORE UPDATE` Trigger Rejecting Negative Balance + `AFTER UPDATE` Audit Log",
        "Initialize `accounts(id INTEGER PRIMARY KEY, bal INTEGER NOT NULL)` and `audit(acc_id, old_bal, new_bal)` with two SQLite triggers: `BEFORE UPDATE` executing `SELECT RAISE(ABORT, 'negative_balance') WHERE NEW.bal < 0`, and `AFTER UPDATE` inserting audit deltas. Process transfers `(from_id, to_id, amt)` inside per-transfer SAVEPOINT/ROLLBACK so failed overdrafts leave zero partial mutations!",
        "sqlite_trigger_transfers",
        "O(T) SQLite statements and O(A + T) space",
        ["sqlite3", "triggers", "raise-abort", "audit"],
        [
            "bal, log = sqlite_trigger_transfers({1: 100, 2: 50}, [(1, 2, 40), (1, 2, 80)]); assert bal == {1: 60, 2: 90} and log == [(1, 100, 60), (2, 50, 90)]",
            "bal, log = sqlite_trigger_transfers({1: 10, 2: 10}, [(1, 2, 20)]); assert bal == {1: 10, 2: 10} and log == []",
            "bal, log = sqlite_trigger_transfers({1: 50, 2: 50}, [(1, 2, 50)]); assert bal == {1: 0, 2: 100} and len(log) == 2",
            "assert sqlite_trigger_transfers({}, []) == ({}, [])",
        ],
        (
            "1. Install SQLite `BEFORE UPDATE ON accounts WHEN NEW.bal < 0 BEGIN SELECT RAISE(ABORT, 'negative_balance'); END;` so overdraft protection lives inside the database engine itself!\n"
            "2. Atomicity invariant: wrap each transfer `(debit, credit)` inside a `SAVEPOINT` (or `with conn:`) catching `sqlite3.IntegrityError` to roll back BOTH debit and audit rows on abort.\n"
            "3. Handle zero-account inputs and exact drain (`bal == 0`) cleanly.\n"
            "4. Complexity: O(accounts + transfers) time and space."
        ),
        (
            "import sqlite3\nfrom typing import Dict, List, Tuple\n\n\n"
            "def sqlite_trigger_transfers(\n"
            "    initial_balances: Dict[int, int], transfers: List[Tuple[int, int, int]]\n"
            ") -> Tuple[Dict[int, int], List[Tuple[int, int, int]]]:\n"
            '    """Enforce non-negative balances via SQLite BEFORE/AFTER triggers and atomic savepoints."""\n'
            "    if not initial_balances:\n"
            "        return {}, []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.executescript('''\n"
            "            CREATE TABLE accounts (id INTEGER PRIMARY KEY, bal INTEGER NOT NULL);\n"
            "            CREATE TABLE audit (seq INTEGER PRIMARY KEY AUTOINCREMENT, acc_id INTEGER, old_bal INTEGER, new_bal INTEGER);\n"
            "            CREATE TRIGGER trg_no_neg BEFORE UPDATE ON accounts WHEN NEW.bal < 0 BEGIN\n"
            "                SELECT RAISE(ABORT, 'negative_balance');\n"
            "            END;\n"
            "            CREATE TRIGGER trg_audit AFTER UPDATE ON accounts BEGIN\n"
            "                INSERT INTO audit(acc_id, old_bal, new_bal) VALUES (OLD.id, OLD.bal, NEW.bal);\n"
            "            END;\n"
            "        ''')\n"
            "        conn.executemany('INSERT INTO accounts(id, bal) VALUES (?, ?)', sorted(initial_balances.items()))\n"
            "        conn.commit()\n"
            "        for src, dst, amt in transfers:\n"
            "            try:\n"
            "                conn.execute('SAVEPOINT sp_tx')\n"
            "                conn.execute('UPDATE accounts SET bal = bal - ? WHERE id = ?', (amt, src))\n"
            "                conn.execute('UPDATE accounts SET bal = bal + ? WHERE id = ?', (amt, dst))\n"
            "                conn.execute('RELEASE sp_tx')\n"
            "            except sqlite3.IntegrityError:\n"
            "                conn.execute('ROLLBACK TO sp_tx')\n"
            "                conn.execute('RELEASE sp_tx')\n"
            "        bals = {int(r[0]): int(r[1]) for r in conn.execute('SELECT id, bal FROM accounts ORDER BY id')}\n"
            "        aud = [(int(r[0]), int(r[1]), int(r[2])) for r in conn.execute('SELECT acc_id, old_bal, new_bal FROM audit ORDER BY seq')]\n"
            "        return bals, aud\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_json1_each_tag_rollup",
        "sqlite_data",
        "medium",
        "SQLite JSON1 (`json_each` + `json_extract` + `json_group_array`) Tag Aggregation",
        "Given `(event_id, payload_json)` rows where `payload_json` has `{\"service\": str, \"latency_ms\": int, \"tags\": [str, ...]}`, unnest `tags` inside SQLite using `json_each(payload_json, '$.tags')` and aggregate `(tag, event_count, avg_latency_rounded)` ordered by `event_count DESC, tag ASC`.",
        "sqlite_json_tag_stats",
        "O(rows * avg_tags log tags) in SQLite JSON1",
        ["sqlite3", "json1", "json_each", "analytics"],
        [
            "rows = [(1, '{\"service\":\"api\",\"latency_ms\":10,\"tags\":[\"fast\",\"prod\"]}'), (2, '{\"service\":\"db\",\"latency_ms\":30,\"tags\":[\"prod\"]}')]; assert sqlite_json_tag_stats(rows) == [('prod', 2, 20.0), ('fast', 1, 10.0)]",
            "assert sqlite_json_tag_stats([(1, '{\"service\":\"x\",\"latency_ms\":5,\"tags\":[]}')]) == []",
            "assert sqlite_json_tag_stats([]) == []",
            "rows = [(1, '{\"latency_ms\":10,\"tags\":[\"b\",\"a\"]}')]; assert sqlite_json_tag_stats(rows) == [('a', 1, 10.0), ('b', 1, 10.0)]",
        ],
        (
            "1. Store JSON payloads in `events(id INTEGER PRIMARY KEY, payload TEXT NOT NULL)`.\n"
            "2. Relational-JSON bridge invariant: `CROSS JOIN json_each(events.payload, '$.tags') AS j` unnests array elements directly inside SQLite alongside `CAST(json_extract(payload, '$.latency_ms') AS REAL)`!\n"
            "3. Group by `j.value`, averaging latencies rounded to 2 decimals and sorting deterministically.\n"
            "4. Complexity: O(total_tags log unique_tags) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_json_tag_stats(\n"
            "    rows: List[Tuple[int, str]]\n"
            ") -> List[Tuple[str, int, float]]:\n"
            '    """Unnest JSON arrays with SQLite json_each and compute per-tag latency rollups."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE events (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)')\n"
            "        conn.executemany('INSERT INTO events(id, payload) VALUES (?, ?)', rows)\n"
            "        q = '''\n"
            "            SELECT j.value AS tag,\n"
            "                   COUNT(*) AS cnt,\n"
            "                   ROUND(AVG(CAST(json_extract(e.payload, '$.latency_ms') AS REAL)), 2) AS avg_ms\n"
            "            FROM events e, json_each(e.payload, '$.tags') j\n"
            "            GROUP BY j.value\n"
            "            ORDER BY cnt DESC, tag ASC\n"
            "        '''\n"
            "        return [(str(r[0]), int(r[1]), float(r[2])) for r in conn.execute(q).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_explain_query_plan_covering_index",
        "sqlite_data",
        "medium",
        "SQLite `EXPLAIN QUERY PLAN` Covering-Index Proof & Lookup",
        "Create `metrics(tenant TEXT NOT NULL, ts INTEGER NOT NULL, val REAL NOT NULL)` with covering index `idx_t_ts_val ON metrics(tenant, ts, val)` and run BOTH `EXPLAIN QUERY PLAN` and the range query `SELECT ts, val FROM metrics WHERE tenant = ? AND ts >= ? ORDER BY ts ASC`, returning `{'uses_covering_index': bool, 'plan': list[str], 'rows': list[tuple[int, float]]}`.",
        "sqlite_covering_index_query",
        "O(log N + K) index-only scan",
        ["sqlite3", "explain-query-plan", "covering-index"],
        [
            "res = sqlite_covering_index_query([('t1', 1, 1.5), ('t1', 5, 2.5), ('t2', 3, 9.0)], 't1', 2); assert res['uses_covering_index'] is True and res['rows'] == [(5, 2.5)]",
            "res = sqlite_covering_index_query([('t1', 10, 4.0)], 't1', 0); assert res['uses_covering_index'] is True and 'COVERING INDEX' in ' '.join(res['plan']).upper()",
            "res = sqlite_covering_index_query([], 't1', 0); assert res['uses_covering_index'] is True and res['rows'] == []",
            "res = sqlite_covering_index_query([('a', 1, 1.0), ('a', 2, 2.0)], 'a', 1); assert res['rows'] == [(1, 1.0), (2, 2.0)]",
        ],
        (
            "1. Define composite index `(tenant, ts, val)` so ALL `WHERE` predicates, `ORDER BY ts`, and `SELECT ts, val` columns live inside the B-Tree index without touching the main heap table!\n"
            "2. Verification invariant: run `EXPLAIN QUERY PLAN` on the exact SQL query and assert SQLite planner reports `COVERING INDEX`!\n"
            "3. Return plan lines alongside ordered query rows.\n"
            "4. Complexity: O(log N + K) index-only scan."
        ),
        (
            "import sqlite3\nfrom typing import Any, Dict, List, Tuple\n\n\n"
            "def sqlite_covering_index_query(\n"
            "    rows: List[Tuple[str, int, float]], tenant: str, min_ts: int\n"
            ") -> Dict[str, Any]:\n"
            '    """Verify SQLite COVERING INDEX plan via EXPLAIN QUERY PLAN and run range scan."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE metrics (tenant TEXT NOT NULL, ts INTEGER NOT NULL, val REAL NOT NULL)')\n"
            "        conn.execute('CREATE INDEX idx_t_ts_val ON metrics(tenant, ts, val)')\n"
            "        conn.executemany('INSERT INTO metrics(tenant, ts, val) VALUES (?, ?, ?)', rows)\n"
            "        sql = 'SELECT ts, val FROM metrics WHERE tenant = ? AND ts >= ? ORDER BY ts ASC'\n"
            "        plan = [str(r[3]) for r in conn.execute('EXPLAIN QUERY PLAN ' + sql, (tenant, min_ts)).fetchall()]\n"
            "        out_rows = [(int(r[0]), float(r[1])) for r in conn.execute(sql, (tenant, min_ts)).fetchall()]\n"
            "        return {\n"
            "            'uses_covering_index': any('COVERING INDEX' in p.upper() for p in plan),\n"
            "            'plan': plan,\n"
            "            'rows': out_rows,\n"
            "        }\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_upsert_on_conflict_atomic_counter",
        "sqlite_data",
        "easy",
        "SQLite `ON CONFLICT DO UPDATE` Idempotent Event Counter Rollup",
        "Ingest `(bucket_key: str, delta: int)` increments into `counters(key TEXT PRIMARY KEY, total INTEGER NOT NULL, updates INTEGER NOT NULL)` using SQLite `INSERT ... ON CONFLICT(key) DO UPDATE SET total = counters.total + excluded.total, updates = counters.updates + 1`, returning sorted `(key, total, updates)`.",
        "sqlite_upsert_counters",
        "O(E log K) time inside SQLite",
        ["sqlite3", "upsert", "on-conflict"],
        [
            "assert sqlite_upsert_counters([('hits', 5), ('err', 1), ('hits', 3)]) == [('err', 1, 1), ('hits', 8, 2)]",
            "assert sqlite_upsert_counters([]) == []",
            "assert sqlite_upsert_counters([('a', 0), ('a', 0)]) == [('a', 0, 2)]",
            "assert sqlite_upsert_counters([('k', -2), ('k', 5)]) == [('k', 3, 2)]",
        ],
        (
            "1. Define `key TEXT PRIMARY KEY` enforcing single-row uniqueness per counter key.\n"
            "2. Atomic UPSERT invariant: `ON CONFLICT(key) DO UPDATE SET total = counters.total + excluded.total, updates = counters.updates + 1` avoids check-then-insert races cleanly!\n"
            "3. Handle empty event batches and signed deltas cleanly.\n"
            "4. Complexity: O(E log K) in SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_upsert_counters(events: List[Tuple[str, int]]) -> List[Tuple[str, int, int]]:\n"
            '    """Aggregate counter increments atomically via SQLite ON CONFLICT DO UPDATE."""\n'
            "    if not events:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE counters (key TEXT PRIMARY KEY, total INTEGER NOT NULL, updates INTEGER NOT NULL)')\n"
            "        conn.executemany(\n"
            "            'INSERT INTO counters(key, total, updates) VALUES (?, ?, 1) '\n"
            "            'ON CONFLICT(key) DO UPDATE SET total = counters.total + excluded.total, updates = counters.updates + 1',\n"
            "            events,\n"
            "        )\n"
            "        return [(str(r[0]), int(r[1]), int(r[2])) for r in conn.execute('SELECT key, total, updates FROM counters ORDER BY key').fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_recursive_cte_shortest_hops",
        "sqlite_data",
        "medium",
        "SQLite `WITH RECURSIVE` Cycle-Safe Graph Shortest-Hop Reachability",
        "Given directed edges `[(src, dst)]` and `start_node`, execute a SQLite `WITH RECURSIVE` CTE computing shortest hop distance `0..N` from `start_node` to every reachable node (avoiding infinite loops on cyclic graphs using SQLite `UNION` deduplication or explicit path/depth cap!), returning sorted `(node, min_hops)`.",
        "sqlite_cte_shortest_hops",
        "O((V + E) * max_depth) inside SQLite CTE",
        ["sqlite3", "recursive-cte", "graph-bfs"],
        [
            "assert sqlite_cte_shortest_hops([(1, 2), (2, 3), (3, 1), (1, 3)], 1) == [(1, 0), (2, 1), (3, 1)]",
            "assert sqlite_cte_shortest_hops([(1, 2), (3, 4)], 1) == [(1, 0), (2, 1)]",
            "assert sqlite_cte_shortest_hops([], 5) == [(5, 0)]",
            "assert sqlite_cte_shortest_hops([(0, 1), (1, 2), (2, 3)], 0) == [(0, 0), (1, 1), (2, 2), (3, 3)]",
        ],
        (
            "1. Store directed edges in `edges(src, dst)` and write recursive CTE `(node, depth, path)` guarding `instr(path, ',' || e.dst || ',') = 0` so cycles terminate immediately!\n"
            "2. Aggregate `SELECT node, MIN(depth) FROM reach GROUP BY node ORDER BY node` to obtain exact shortest hop distance per reachable node.\n"
            "3. Handle cycles (`1->2->3->1`) and isolated `start_node` cleanly.\n"
            "4. Complexity: O(simple paths up to V) inside SQLite CTE."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_cte_shortest_hops(edges: List[Tuple[int, int]], start_node: int) -> List[Tuple[int, int]]:\n"
            '    """Compute cycle-safe shortest hop distances via SQLite WITH RECURSIVE CTE."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE edges (src INTEGER NOT NULL, dst INTEGER NOT NULL)')\n"
            "        conn.executemany('INSERT INTO edges(src, dst) VALUES (?, ?)', edges)\n"
            "        q = '''\n"
            "            WITH RECURSIVE reach(node, depth, path) AS (\n"
            "                SELECT ?, 0, ',' || ? || ','\n"
            "                UNION ALL\n"
            "                SELECT e.dst, r.depth + 1, r.path || e.dst || ','\n"
            "                FROM reach r\n"
            "                JOIN edges e ON e.src = r.node\n"
            "                WHERE instr(r.path, ',' || e.dst || ',') = 0\n"
            "            )\n"
            "            SELECT node, MIN(depth) FROM reach GROUP BY node ORDER BY node ASC\n"
            "        '''\n"
            "        rows = conn.execute(q, (start_node, start_node)).fetchall()\n"
            "        return [(int(r[0]), int(r[1])) for r in rows]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_window_frame_rolling_median_like",
        "sqlite_data",
        "medium",
        "SQLite Window Frame `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` & `FIRST_VALUE`",
        "Given `(dept, day, revenue)` rows, query SQLite using window functions to compute per-row `(dept, day, revenue, moving_avg_3d, dept_first_day_rev)` using `ROUND(AVG(revenue) OVER (PARTITION BY dept ORDER BY day ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2)` and `FIRST_VALUE(revenue) OVER (PARTITION BY dept ORDER BY day)`.",
        "sqlite_window_moving_metrics",
        "O(N log N) inside SQLite window planner",
        ["sqlite3", "window-functions", "frames"],
        [
            "rows = [('eng', 1, 10.0), ('eng', 2, 20.0), ('eng', 3, 30.0), ('eng', 4, 40.0)]; assert sqlite_window_moving_metrics(rows) == [('eng',1,10.0,10.0,10.0), ('eng',2,20.0,15.0,10.0), ('eng',3,30.0,20.0,10.0), ('eng',4,40.0,30.0,10.0)]",
            "rows = [('a', 1, 5.0), ('b', 1, 9.0)]; assert sqlite_window_moving_metrics(rows) == [('a',1,5.0,5.0,5.0), ('b',1,9.0,9.0,9.0)]",
            "assert sqlite_window_moving_metrics([]) == []",
            "rows = [('a', 1, 10.0), ('a', 5, 20.0)]; assert sqlite_window_moving_metrics(rows)[1][3] == 15.0",
        ],
        (
            "1. Load `(dept, day, rev)` into indexed SQLite table.\n"
            "2. Physical-frame invariant: `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` bounds the sliding average to the last 3 physical rows regardless of gaps in `day`, while `FIRST_VALUE` captures the baseline day-1 figure per department!\n"
            "3. Sort deterministically by `(dept, day)`.\n"
            "4. Complexity: O(N log N) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_window_moving_metrics(\n"
            "    rows: List[Tuple[str, int, float]]\n"
            ") -> List[Tuple[str, int, float, float, float]]:\n"
            '    """Compute 3-row rolling averages and department baselines using SQLite window frames."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE rev (dept TEXT, day INTEGER, amount REAL)')\n"
            "        conn.executemany('INSERT INTO rev(dept, day, amount) VALUES (?, ?, ?)', rows)\n"
            "        q = '''\n"
            "            SELECT dept, day, amount,\n"
            "                   ROUND(AVG(amount) OVER (\n"
            "                       PARTITION BY dept ORDER BY day ASC\n"
            "                       ROWS BETWEEN 2 PRECEDING AND CURRENT ROW\n"
            "                   ), 2),\n"
            "                   FIRST_VALUE(amount) OVER (PARTITION BY dept ORDER BY day ASC)\n"
            "            FROM rev\n"
            "            ORDER BY dept ASC, day ASC\n"
            "        '''\n"
            "        return [(str(r[0]), int(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in conn.execute(q).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_without_rowid_clustered_range",
        "sqlite_data",
        "easy",
        "SQLite `WITHOUT ROWID` Composite PK Clustering + Partial Index Lookup",
        "Create a `WITHOUT ROWID` table `kv(ns TEXT NOT NULL, k TEXT NOT NULL, v TEXT NOT NULL, deleted INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(ns, k))` plus partial index `CREATE INDEX idx_live_ns ON kv(ns, k) WHERE deleted = 0`, insert `(ns, k, v, deleted)` rows, and return live `(k, v)` pairs for `target_ns`.",
        "sqlite_without_rowid_live_keys",
        "O(log N + K) clustered index scan",
        ["sqlite3", "without-rowid", "partial-index"],
        [
            "assert sqlite_without_rowid_live_keys([('app','b','2',0),('app','a','1',0),('app','c','3',1),('sys','x','9',0)], 'app') == [('a','1'),('b','2')]",
            "assert sqlite_without_rowid_live_keys([('app','a','1',1)], 'app') == []",
            "assert sqlite_without_rowid_live_keys([], 'app') == []",
            "assert sqlite_without_rowid_live_keys([('z','k','v',0)], 'z') == [('k','v')]",
        ],
        (
            "1. `WITHOUT ROWID` clusters rows directly in the `(ns, k)` B-Tree eliminating the extra rowid indirection lookup!\n"
            "2. Partial index `WHERE deleted = 0` skips soft-deleted tombstones cleanly.\n"
            "3. Query `WHERE ns = ? AND deleted = 0 ORDER BY k ASC` with parameterized bindings.\n"
            "4. Complexity: O(log N + K) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_without_rowid_live_keys(\n"
            "    rows: List[Tuple[str, str, str, int]], target_ns: str\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Query live clustered keys from a SQLite WITHOUT ROWID + partial-index table."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.executescript('''\n"
            "            CREATE TABLE kv (\n"
            "                ns TEXT NOT NULL, k TEXT NOT NULL, v TEXT NOT NULL, deleted INTEGER NOT NULL DEFAULT 0,\n"
            "                PRIMARY KEY(ns, k)\n"
            "            ) WITHOUT ROWID;\n"
            "            CREATE INDEX idx_live_ns ON kv(ns, k) WHERE deleted = 0;\n"
            "        ''')\n"
            "        conn.executemany('INSERT INTO kv(ns, k, v, deleted) VALUES (?, ?, ?, ?)', rows)\n"
            "        res = conn.execute('SELECT k, v FROM kv WHERE ns = ? AND deleted = 0 ORDER BY k ASC', (target_ns,)).fetchall()\n"
            "        return [(str(r[0]), str(r[1])) for r in res]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_generated_stored_column_check",
        "sqlite_data",
        "easy",
        "SQLite Generated Column (`GENERATED ALWAYS AS`) & `CHECK` Constraint Filter",
        "Create `orders(id INTEGER PRIMARY KEY, qty INTEGER CHECK(qty > 0), unit_cents INTEGER CHECK(unit_cents >= 0), total_cents INTEGER GENERATED ALWAYS AS (qty * unit_cents) STORED)`, bulk-insert candidate rows skipping constraint violations via `INSERT OR IGNORE`, and return sorted `(id, total_cents)`.",
        "sqlite_generated_col_orders",
        "O(N log N) inside SQLite",
        ["sqlite3", "generated-column", "constraints"],
        [
            "assert sqlite_generated_col_orders([(1, 3, 250), (2, 0, 500), (3, 2, -10), (4, 5, 100)]) == [(1, 750), (4, 500)]",
            "assert sqlite_generated_col_orders([]) == []",
            "assert sqlite_generated_col_orders([(1, -1, 10)]) == []",
            "assert sqlite_generated_col_orders([(10, 4, 0)]) == [(10, 0)]",
        ],
        (
            "1. Use SQLite 3.31+ `GENERATED ALWAYS AS (qty * unit_cents) STORED` alongside `CHECK` constraints so computed totals stay consistent with base columns!\n"
            "2. `INSERT OR IGNORE` cleanly rejects rows violating `qty > 0` or `unit_cents >= 0` without aborting the valid batch.\n"
            "3. Query sorted by `id ASC`.\n"
            "4. Complexity: O(N log N) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_generated_col_orders(rows: List[Tuple[int, int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Store valid orders using SQLite CHECK constraints and STORED generated columns."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('''\n"
            "            CREATE TABLE orders (\n"
            "                id INTEGER PRIMARY KEY,\n"
            "                qty INTEGER NOT NULL CHECK(qty > 0),\n"
            "                unit_cents INTEGER NOT NULL CHECK(unit_cents >= 0),\n"
            "                total_cents INTEGER GENERATED ALWAYS AS (qty * unit_cents) STORED\n"
            "            )\n"
            "        ''')\n"
            "        conn.executemany('INSERT OR IGNORE INTO orders(id, qty, unit_cents) VALUES (?, ?, ?)', rows)\n"
            "        return [(int(r[0]), int(r[1])) for r in conn.execute('SELECT id, total_cents FROM orders ORDER BY id ASC').fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_foreign_key_cascade_audit",
        "sqlite_data",
        "easy",
        "SQLite `PRAGMA foreign_keys = ON` + `ON DELETE CASCADE` Cleanup",
        "Enable `PRAGMA foreign_keys = ON` in SQLite, create `users(id PRIMARY KEY)` and `sessions(id PRIMARY KEY, user_id REFERENCES users(id) ON DELETE CASCADE)`, load users, sessions, and `delete_user_ids`, delete those users, and return remaining sorted session IDs.",
        "sqlite_fk_cascade_delete",
        "O(U + S) inside SQLite",
        ["sqlite3", "foreign-keys", "cascade"],
        [
            "assert sqlite_fk_cascade_delete([1, 2], [(10, 1), (11, 1), (12, 2)], [1]) == [12]",
            "assert sqlite_fk_cascade_delete([1], [(10, 1)], [1]) == []",
            "assert sqlite_fk_cascade_delete([], [], [1]) == []",
            "assert sqlite_fk_cascade_delete([1, 2], [(10, 1), (12, 2)], []) == [10, 12]",
        ],
        (
            "1. Execute `PRAGMA foreign_keys = ON` (off by default in SQLite!) BEFORE creating or mutating tables.\n"
            "2. Cascade invariant: deleting parent `users.id` automatically deletes dependent `sessions` rows atomically without orphan sessions!\n"
            "3. Handle empty inputs and empty delete lists cleanly.\n"
            "4. Complexity: O(U + S) in SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_fk_cascade_delete(\n"
            "    users: List[int], sessions: List[Tuple[int, int]], delete_users: List[int]\n"
            ") -> List[int]:\n"
            '    """Delete users with PRAGMA foreign_keys=ON verifying ON DELETE CASCADE cleanup."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('PRAGMA foreign_keys = ON')\n"
            "        conn.executescript('''\n"
            "            CREATE TABLE users (id INTEGER PRIMARY KEY);\n"
            "            CREATE TABLE sessions (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE);\n"
            "        ''')\n"
            "        conn.executemany('INSERT INTO users(id) VALUES (?)', [(u,) for u in users])\n"
            "        conn.executemany('INSERT INTO sessions(id, user_id) VALUES (?, ?)', sessions)\n"
            "        conn.executemany('DELETE FROM users WHERE id = ?', [(u,) for u in delete_users])\n"
            "        return [int(r[0]) for r in conn.execute('SELECT id FROM sessions ORDER BY id ASC').fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_json_group_array_nested_rollup",
        "sqlite_data",
        "medium",
        "SQLite `json_group_array` + `json_object` Nested Department Report Builder",
        "Given `(dept: str, emp: str, salary: int)` rows, build per-department JSON arrays of `{\"emp\": emp, \"salary\": salary}` ordered by `(salary DESC, emp ASC)` inside SQLite using a sorted CTE/subquery piped into `json_group_array(json_object(...))`, returning `{dept: parsed_list}`.",
        "sqlite_json_dept_rollup",
        "O(N log N) inside SQLite JSON1",
        ["sqlite3", "json1", "json-group-array"],
        [
            "res = sqlite_json_dept_rollup([('eng','bob',120),('eng','alice',150),('ops','zed',90)]); assert res == {'eng':[{'emp':'alice','salary':150},{'emp':'bob','salary':120}], 'ops':[{'emp':'zed','salary':90}]}",
            "assert sqlite_json_dept_rollup([]) == {}",
            "res = sqlite_json_dept_rollup([('eng','b',100),('eng','a',100)]); assert [x['emp'] for x in res['eng']] == ['a', 'b']",
            "res = sqlite_json_dept_rollup([('hr','kim',80)]); assert res == {'hr': [{'emp': 'kim', 'salary': 80}]}",
        ],
        (
            "1. Pre-sort rows inside a subquery (`ORDER BY dept ASC, salary DESC, emp ASC`) BEFORE aggregating with `json_group_array(json_object('emp', emp, 'salary', salary))` so SQLite builds ordered JSON arrays directly!\n"
            "2. Parse JSON strings via `json.loads` on readout for deterministic Python comparison.\n"
            "3. Handle empty lists and salary ties cleanly.\n"
            "4. Complexity: O(N log N) in SQLite."
        ),
        (
            "import json\nimport sqlite3\nfrom typing import Any, Dict, List, Tuple\n\n\n"
            "def sqlite_json_dept_rollup(\n"
            "    rows: List[Tuple[str, str, int]]\n"
            ") -> Dict[str, List[Dict[str, Any]]]:\n"
            '    """Assemble nested per-department employee JSON arrays directly inside SQLite JSON1."""\n'
            "    if not rows:\n"
            "        return {}\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE staff (dept TEXT, emp TEXT, salary INTEGER)')\n"
            "        conn.executemany('INSERT INTO staff(dept, emp, salary) VALUES (?, ?, ?)', rows)\n"
            "        q = '''\n"
            "            SELECT dept, json_group_array(json_object('emp', emp, 'salary', salary))\n"
            "            FROM (SELECT dept, emp, salary FROM staff ORDER BY dept ASC, salary DESC, emp ASC)\n"
            "            GROUP BY dept\n"
            "            ORDER BY dept ASC\n"
            "        '''\n"
            "        return {str(r[0]): json.loads(r[1]) for r in conn.execute(q).fetchall()}\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_ntile_percent_rank_buckets",
        "sqlite_data",
        "medium",
        "SQLite `NTILE(k)` Quartile Bucketing & `PERCENT_RANK()` Analytics",
        "Given `(user_id, score)` rows and bucket count `k >= 1`, query SQLite computing `(user_id, score, ntile_bucket, round(percent_rank, 4))` ordered by `score ASC, user_id ASC`.",
        "sqlite_ntile_percent_rank",
        "O(N log N) inside SQLite",
        ["sqlite3", "ntile", "percent-rank", "window-functions"],
        [
            "res = sqlite_ntile_percent_rank([(1, 10), (2, 20), (3, 30), (4, 40)], 2); assert res == [(1,10,1,0.0),(2,20,1,0.3333),(3,30,2,0.6667),(4,40,2,1.0)]",
            "assert sqlite_ntile_percent_rank([(1, 50)], 4) == [(1, 50, 1, 0.0)]",
            "assert sqlite_ntile_percent_rank([], 3) == []",
            "res = sqlite_ntile_percent_rank([(1, 10), (2, 10), (3, 30)], 3); assert res[1][3] == 0.0 and res[2][3] == 1.0",
        ],
        (
            "1. Compute `NTILE(?) OVER (ORDER BY score ASC, user_id ASC)` for deterministic equal-sized quantiles.\n"
            "2. Compute `ROUND(PERCENT_RANK() OVER (ORDER BY score ASC), 4)` (note `ORDER BY score ASC` alone gives tied scores identical `PERCENT_RANK`!).\n"
            "3. Handle singleton rows (`PERCENT_RANK == 0.0`) and empty lists cleanly.\n"
            "4. Complexity: O(N log N) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_ntile_percent_rank(\n"
            "    rows: List[Tuple[int, int]], k: int\n"
            ") -> List[Tuple[int, int, int, float]]:\n"
            '    """Compute NTILE(k) buckets and PERCENT_RANK() quantiles in SQLite."""\n'
            "    if not rows or k <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE scores (user_id INTEGER, score INTEGER)')\n"
            "        conn.executemany('INSERT INTO scores(user_id, score) VALUES (?, ?)', rows)\n"
            "        q = '''\n"
            "            SELECT user_id, score,\n"
            "                   NTILE(?) OVER (ORDER BY score ASC, user_id ASC),\n"
            "                   ROUND(PERCENT_RANK() OVER (ORDER BY score ASC), 4)\n"
            "            FROM scores\n"
            "            ORDER BY score ASC, user_id ASC\n"
            "        '''\n"
            "        return [(int(r[0]), int(r[1]), int(r[2]), float(r[3])) for r in conn.execute(q, (k,)).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "db_bitmap_index_filter_and",
        "storage_engines",
        "easy",
        "Columnar Bitmap Index Predicate Pushdown (`AND` / `OR` / `NOT` Bitmasks)",
        "Given `N` rows and boolean/categorical column value maps `col_bitmaps: dict[str, dict[str, int]]` (where `int` is an `N`-bit mask with bit `i` set iff row `i` matches), evaluate boolean query `(col1 == v1) AND ((col2 == v2) OR NOT (col3 == v3))` using bitwise `&`, `|`, and `full_mask ^ mask` returning matching row IDs.",
        "eval_bitmap_query",
        "O(N / 64 + matches) bitwise time",
        ["storage", "bitmap-index", "columnar"],
        [
            "bm = {'env': {'prod': 0b1011}, 'tier': {'gold': 0b0010}, 'flag': {'bad': 0b0001}}; assert eval_bitmap_query(4, bm, ('env','prod'), ('tier','gold'), ('flag','bad')) == [1, 3]",
            "assert eval_bitmap_query(0, {}, ('a','1'), ('b','2'), ('c','3')) == []",
            "bm = {'env': {'prod': 0b11}, 'tier': {}, 'flag': {'bad': 0b01}}; assert eval_bitmap_query(2, bm, ('env','prod'), ('tier','x'), ('flag','bad')) == [1]",
            "bm = {'env': {'prod': 0b00}, 'tier': {'g': 0b11}, 'flag': {}}; assert eval_bitmap_query(2, bm, ('env','prod'), ('tier','g'), ('flag','x')) == []",
        ],
        (
            "1. Mask universe `full = (1 << n_rows) - 1` so bitwise NOT over `n_rows` is exact `full ^ m` (no infinite sign-extension!).\n"
            "2. Bitwise invariant: combine predicates using Python arbitrary-precision integers `m1 & (m2 | (full ^ m3))`, scanning only set bits via `res & -res` (`lsb.bit_length() - 1`)!\n"
            "3. Handle missing values cleanly as `0` mask.\n"
            "4. Complexity: O(N / word_size + matches) time and O(matches) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def eval_bitmap_query(\n"
            "    n_rows: int,\n"
            "    bitmaps: Dict[str, Dict[str, int]],\n"
            "    c1: Tuple[str, str],\n"
            "    c2: Tuple[str, str],\n"
            "    c3: Tuple[str, str],\n"
            ") -> List[int]:\n"
            '    """Evaluate (c1 AND (c2 OR NOT c3)) over N-bit columnar bitmap masks."""\n'
            "    if n_rows <= 0:\n"
            "        return []\n"
            "    full = (1 << n_rows) - 1\n"
            "    m1 = bitmaps.get(c1[0], {}).get(c1[1], 0)\n"
            "    m2 = bitmaps.get(c2[0], {}).get(c2[1], 0)\n"
            "    m3 = bitmaps.get(c3[0], {}).get(c3[1], 0)\n"
            "    res = (m1 & (m2 | (full ^ m3))) & full\n"
            "    rows: List[int] = []\n"
            "    while res:\n"
            "        lsb = res & -res\n"
            "        rows.append(lsb.bit_length() - 1)\n"
            "        res ^= lsb\n"
            "    return rows\n"
        ),
    ),
    _mk_db(
        "db_wal_lsm_bloom_sstable_stats",
        "storage_engines",
        "medium",
        "LSM Leveled Compaction Picker Choosing Most-Overlapping L(k+1) SSTables",
        "Given an `L_k` SSTable key range `(k_min, k_max)` and sorted disjoint `L_{k+1}` SSTable ranges `[(start, end, size)]`, select ALL `L_{k+1}` SSTables whose closed interval overlaps `[k_min, k_max]` (`not (end < k_min or start > k_max)`) and return `(overlapping_indices, total_bytes_to_rewrite)`.",
        "pick_leveled_compaction_targets",
        "O(S) time and O(S) space",
        ["storage", "lsm-tree", "leveled-compaction"],
        [
            "assert pick_leveled_compaction_targets((10, 30), [(1, 5, 100), (8, 15, 200), (25, 40, 300), (50, 60, 100)]) == ([1, 2], 500)",
            "assert pick_leveled_compaction_targets((10, 20), [(1, 9, 50), (21, 30, 50)]) == ([], 0)",
            "assert pick_leveled_compaction_targets((10, 10), [(10, 20, 40)]) == ([0], 40)",
            "assert pick_leveled_compaction_targets((1, 5), []) == ([], 0)",
        ],
        (
            "1. Closed-interval overlap invariant: two sorted key ranges `[a, b]` and `[c, d]` overlap iff `not (b < c or d < a)`, equivalently `max(a, c) <= min(b, d)`!\n"
            "2. Collect matching indices and sum their `size` fields to quantify write amplification.\n"
            "3. Handle point ranges `(k, k)` touching boundary endpoints cleanly.\n"
            "4. Complexity: O(S) time and O(S) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def pick_leveled_compaction_targets(\n"
            "    upper_range: Tuple[int, int], lower_tables: List[Tuple[int, int, int]]\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Identify overlapping L_{k+1} SSTables and total rewrite bytes for leveled compaction."""\n'
            "    umin, umax = upper_range\n"
            "    idxs: List[int] = []\n"
            "    total = 0\n"
            "    for i, (s, e, sz) in enumerate(lower_tables):\n"
            "        if max(umin, s) <= min(umax, e):\n"
            "            idxs.append(i)\n"
            "            total += sz\n"
            "    return idxs, total\n"
        ),
    ),
    _mk_db(
        "db_dictionary_encoding_column",
        "storage_engines",
        "easy",
        "Parquet-Style Dictionary Encoding + Bit-Packed Code Roundtrip",
        "Encode low-cardinality string column `vals: list[str]` into `(sorted_dict: list[str], codes: list[int])` where `codes[i]` is the index of `vals[i]` in the sorted unique dictionary, and implement decoder reconstructing the exact string list.",
        "roundtrip_dict_column",
        "O(N log U) time and O(N + U) space",
        ["storage", "parquet", "dictionary-encoding"],
        [
            "d, orig = roundtrip_dict_column(['us', 'eu', 'us', 'ap', 'eu']); assert d == ['ap', 'eu', 'us'] and orig == ['us', 'eu', 'us', 'ap', 'eu']",
            "assert roundtrip_dict_column([]) == ([], [])",
            "d, orig = roundtrip_dict_column(['x', 'x', 'x']); assert d == ['x'] and orig == ['x', 'x', 'x']",
            "d, orig = roundtrip_dict_column(['b', 'a']); assert d == ['a', 'b'] and orig == ['b', 'a']",
        ],
        (
            "1. Extract unique vocabulary `vocab = sorted(set(vals))` and build reverse map `tok -> idx`.\n"
            "2. Encode `codes = [tok_to_id[v] for v in vals]` and verify lossless roundtrip `[vocab[c] for c in codes]`.\n"
            "3. Sorting `vocab` ensures deterministic dictionary layout across runs.\n"
            "4. Complexity: O(U log U + N) time and O(U + N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def roundtrip_dict_column(vals: List[str]) -> Tuple[List[str], List[str]]:\n"
            '    """Dictionary-encode a string column with sorted codebook and verify lossless decode."""\n'
            "    if not vals:\n"
            "        return [], []\n"
            "    vocab = sorted(set(vals))\n"
            "    idx = {tok: i for i, tok in enumerate(vocab)}\n"
            "    codes = [idx[v] for v in vals]\n"
            "    decoded = [vocab[c] for c in codes]\n"
            "    return vocab, decoded\n"
        ),
    ),
    _mk_db(
        "sql_cte_materialized_hierarchy_rollups",
        "sqlite_data",
        "medium",
        "SQLite Hierarchical Org-Tree Recursive Subtree Salary Budget Rollup",
        "Given `(emp_id, manager_id_or_None, salary)` rows, use a SQLite `WITH RECURSIVE` CTE expanding `(ancestor, descendant)` transitive pairs and aggregate `(emp_id, subtree_headcount, subtree_salary_sum)` ordered by `emp_id ASC`.",
        "sqlite_org_subtree_budgets",
        "O(N * depth) inside SQLite CTE",
        ["sqlite3", "recursive-cte", "hierarchy"],
        [
            "rows = [(1, None, 100), (2, 1, 80), (3, 1, 70), (4, 2, 50)]; assert sqlite_org_subtree_budgets(rows) == [(1, 4, 300), (2, 2, 130), (3, 1, 70), (4, 1, 50)]",
            "assert sqlite_org_subtree_budgets([(1, None, 50)]) == [(1, 1, 50)]",
            "assert sqlite_org_subtree_budgets([]) == []",
            "rows = [(1, None, 10), (2, 1, 20), (3, 2, 30)]; assert sqlite_org_subtree_budgets(rows) == [(1, 3, 60), (2, 2, 50), (3, 1, 30)]",
        ],
        (
            "1. Seed reflexive ancestor pairs `(id, id)` in `sub(root_id, node_id)` and recursively join `employees e ON e.manager_id = sub.node_id`.\n"
            "2. Aggregation invariant: joining `sub` back to `employees` on `node_id` sums EVERY descendant salary (including self) in one SQL pass!\n"
            "3. Guard cycles defensively with path check or depth bound if malformed, and handle empty input cleanly.\n"
            "4. Complexity: O(N * height) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Optional, Tuple\n\n\n"
            "def sqlite_org_subtree_budgets(\n"
            "    rows: List[Tuple[int, Optional[int], int]]\n"
            ") -> List[Tuple[int, int, int]]:\n"
            '    """Compute transitive subtree headcount and salary totals via SQLite recursive CTE."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE emp (id INTEGER PRIMARY KEY, mgr INTEGER, sal INTEGER NOT NULL)')\n"
            "        conn.executemany('INSERT INTO emp(id, mgr, sal) VALUES (?, ?, ?)', rows)\n"
            "        q = '''\n"
            "            WITH RECURSIVE sub(root_id, node_id) AS (\n"
            "                SELECT id, id FROM emp\n"
            "                UNION\n"
            "                SELECT s.root_id, e.id FROM sub s JOIN emp e ON e.mgr = s.node_id\n"
            "            )\n"
            "            SELECT s.root_id, COUNT(*), SUM(e.sal)\n"
            "            FROM sub s JOIN emp e ON e.id = s.node_id\n"
            "            GROUP BY s.root_id\n"
            "            ORDER BY s.root_id ASC\n"
            "        '''\n"
            "        return [(int(r[0]), int(r[1]), int(r[2])) for r in conn.execute(q).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "sql_sessionization_gap_and_island",
        "sqlite_data",
        "medium",
        "SQLite User Sessionization via `LAG()` + Running `SUM(is_new_session)` Window",
        "Given `(user_id: str, ts_sec: int)` events and inactivity threshold `gap_sec`, use SQLite `LAG(ts)` + cumulative `SUM(CASE WHEN prev_ts IS NULL OR ts - prev_ts > ? THEN 1 ELSE 0 END) OVER (...)` to assign per-user session IDs (`1, 2, ...`) and return `[(user_id, session_id, start_ts, end_ts, event_count)]` ordered by `(user_id, session_id)`.",
        "sqlite_sessionize_events",
        "O(N log N) inside SQLite",
        ["sqlite3", "sessionization", "lag", "gap-and-island"],
        [
            "ev = [('u1', 10), ('u1', 25), ('u1', 100), ('u1', 110), ('u2', 5)]; assert sqlite_sessionize_events(ev, 30) == [('u1',1,10,25,2), ('u1',2,100,110,2), ('u2',1,5,5,1)]",
            "assert sqlite_sessionize_events([], 30) == []",
            "ev = [('u1', 0), ('u1', 30)]; assert sqlite_sessionize_events(ev, 30) == [('u1', 1, 0, 30, 2)]",
            "ev = [('u1', 0), ('u1', 31)]; assert sqlite_sessionize_events(ev, 30) == [('u1', 1, 0, 0, 1), ('u1', 2, 31, 31, 1)]",
        ],
        (
            "1. Stage 1 CTE computes `prev_ts = LAG(ts) OVER (PARTITION BY user_id ORDER BY ts ASC)`.\n"
            "2. Gap-and-island invariant: flag `is_new = 1` when `prev_ts IS NULL OR ts - prev_ts > gap_sec`, then run `SUM(is_new) OVER (PARTITION BY user_id ORDER BY ts ASC ROWS UNBOUNDED PRECEDING)` to assign 1-based monotonic session IDs!\n"
            "3. Stage 3 groups by `(user_id, session_id)` computing `MIN(ts)`, `MAX(ts)`, and `COUNT(*)`.\n"
            "4. Complexity: O(N log N) inside SQLite."
        ),
        (
            "import sqlite3\nfrom typing import List, Tuple\n\n\n"
            "def sqlite_sessionize_events(\n"
            "    events: List[Tuple[str, int]], gap_sec: int\n"
            ") -> List[Tuple[str, int, int, int, int]]:\n"
            '    """Group user clickstream events into inactivity-bounded sessions in pure SQLite."""\n'
            "    if not events:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        conn.execute('CREATE TABLE ev (uid TEXT NOT NULL, ts INTEGER NOT NULL)')\n"
            "        conn.executemany('INSERT INTO ev(uid, ts) VALUES (?, ?)', events)\n"
            "        q = '''\n"
            "            WITH lagged AS (\n"
            "                SELECT uid, ts,\n"
            "                       LAG(ts) OVER (PARTITION BY uid ORDER BY ts ASC) AS prev_ts\n"
            "                FROM ev\n"
            "            ),\n"
            "            flagged AS (\n"
            "                SELECT uid, ts,\n"
            "                       SUM(CASE WHEN prev_ts IS NULL OR (ts - prev_ts) > ? THEN 1 ELSE 0 END)\n"
            "                       OVER (PARTITION BY uid ORDER BY ts ASC ROWS UNBOUNDED PRECEDING) AS sid\n"
            "                FROM lagged\n"
            "            )\n"
            "            SELECT uid, sid, MIN(ts), MAX(ts), COUNT(*)\n"
            "            FROM flagged\n"
            "            GROUP BY uid, sid\n"
            "            ORDER BY uid ASC, sid ASC\n"
            "        '''\n"
            "        return [(str(r[0]), int(r[1]), int(r[2]), int(r[3]), int(r[4])) for r in conn.execute(q, (gap_sec,)).fetchall()]\n"
            "    finally:\n"
            "        conn.close()\n"
        ),
    ),
    _mk_db(
        "db_lsm_bloom_key_range_skip",
        "storage_engines",
        "easy",
        "SSTable Min-Max Fence Pointer & Prefix Binary Search Lookup",
        "Given SSTable metadata blocks `[(min_k, max_k, block_id)]` sorted disjointly, locate which `block_id` can hold `key` using `bisect_right` in `O(log B)` without reading any data block when `key` falls between SSTable bounds.",
        "locate_sstable_block",
        "O(log B) time and O(B) space",
        ["storage", "sstable", "fence-pointers"],
        [
            "blocks = [(10, 20, 0), (30, 40, 1), (50, 60, 2)]; assert locate_sstable_block(blocks, 35) == 1 and locate_sstable_block(blocks, 25) is None",
            "blocks = [(10, 20, 0)]; assert locate_sstable_block(blocks, 10) == 0 and locate_sstable_block(blocks, 20) == 0",
            "assert locate_sstable_block([], 15) is None",
            "blocks = [(10, 20, 0)]; assert locate_sstable_block(blocks, 5) is None and locate_sstable_block(blocks, 25) is None",
        ],
        (
            "1. Extract `mins = [b[0] for b in blocks]` and run `idx = bisect_right(mins, key) - 1`.\n"
            "2. Fence-pointer invariant: `idx >= 0` guarantees `min_k <= key`; confirm `key <= max_k` before returning `block_id`, otherwise return `None` with zero block I/O!\n"
            "3. Handle inclusive endpoints `[min_k, max_k]` and empty tables cleanly.\n"
            "4. Complexity: O(log B) lookup time and O(B) fence index space."
        ),
        (
            "import bisect\nfrom typing import List, Optional, Tuple\n\n\n"
            "def locate_sstable_block(\n"
            "    blocks: List[Tuple[int, int, int]], key: int\n"
            ") -> Optional[int]:\n"
            '    """Binary-search SSTable fence pointers to locate candidate block_id or None."""\n'
            "    if not blocks:\n"
            "        return None\n"
            "    mins = [b[0] for b in blocks]\n"
            "    idx = bisect.bisect_right(mins, key) - 1\n"
            "    if idx < 0:\n"
            "        return None\n"
            "    _mn, mx, bid = blocks[idx]\n"
            "    return bid if key <= mx else None\n"
        ),
    ),
]
