"""Wave-3 Deep Expansion: OS Schedulers, Memory Allocators, Storage & Distributed Systems (55 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_os(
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


W3_OS_SCHED_SEEDS: list[dict[str, Any]] = [
    _mk_os(
        "w3_os_lru_cache_o1",
        "system_design",
        "medium",
        "O(1) Doubly-Linked LRU Cache Simulator (`get` / `put` Replay)",
        "Simulate an explicit O(1) doubly-linked-list + hash-map LRU cache with `capacity: int` over `ops: list[tuple]` (`('put', k, v)` or `('get', k)`), returning list of `get` outputs (`-1` on miss) WITHOUT `OrderedDict`.",
        "simulate_lru_cache",
        "O(1) per op and O(capacity) space",
        ["os", "cache", "lru", "doubly-linked-list"],
        [
            "assert simulate_lru_cache(2, [('put', 1, 1), ('put', 2, 2), ('get', 1), ('put', 3, 3), ('get', 2), ('get', 3)]) == [1, -1, 3]",
            "assert simulate_lru_cache(0, [('put', 1, 1), ('get', 1)]) == [-1]",
            "assert simulate_lru_cache(1, [('put', 1, 10), ('put', 1, 20), ('get', 1)]) == [20]",
            "assert simulate_lru_cache(2, [('get', 9)]) == [-1]",
            "assert simulate_lru_cache(2, []) == []",
        ],
        (
            "1. Maintain sentinel `head`/`tail` doubly-linked list where `head.next` is MRU and `tail.prev` is LRU.\n"
            "2. O(1) pointer invariant: `_unlink` + `_insert_front` splices nodes without scanning; when size exceeds `capacity`, pop `tail.prev` and delete its key from `node_map`!\n"
            "3. Guard `capacity <= 0` returning `-1` for every `get`.\n"
            "4. Complexity: O(1) amortized time per op and O(capacity) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "class _Node:\n"
            "    __slots__ = ('k', 'v', 'prev', 'nxt')\n"
            "    def __init__(self, k: int = 0, v: int = 0) -> None:\n"
            "        self.k, self.v = k, v\n"
            "        self.prev: Any = None\n"
            "        self.nxt: Any = None\n\n\n"
            "def simulate_lru_cache(capacity: int, ops: List[Tuple[Any, ...]]) -> List[int]:\n"
            '    """Simulate O(1) hash+DLL LRU cache over put/get operation stream."""\n'
            "    head, tail = _Node(), _Node()\n"
            "    head.nxt, tail.prev = tail, head\n"
            "    mp: Dict[int, _Node] = {}\n"
            "    def unlink(n: _Node) -> None:\n"
            "        n.prev.nxt, n.nxt.prev = n.nxt, n.prev\n"
            "    def push_front(n: _Node) -> None:\n"
            "        n.nxt, n.prev = head.nxt, head\n"
            "        head.nxt.prev = n; head.nxt = n\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'get':\n"
            "            k = op[1]\n"
            "            if k not in mp:\n"
            "                out.append(-1)\n"
            "            else:\n"
            "                n = mp[k]; unlink(n); push_front(n); out.append(n.v)\n"
            "        elif op[0] == 'put' and capacity > 0:\n"
            "            _, k, v = op\n"
            "            if k in mp:\n"
            "                n = mp[k]; n.v = v; unlink(n); push_front(n)\n"
            "            else:\n"
            "                if len(mp) >= capacity:\n"
            "                    victim = tail.prev; unlink(victim); mp.pop(victim.k)\n"
            "                n = _Node(k, v); mp[k] = n; push_front(n)\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_lfu_cache_o1",
        "system_design",
        "hard",
        "O(1) LFU Cache with Frequency Buckets & LRU Tie-Break",
        "Implement an O(1) LFU cache of `capacity: int` with `freq -> OrderedDict[key, val]` buckets and `min_freq` tracking, evicting the least-frequently used key (LRU on tie), returning list of `get` values (`-1` on miss).",
        "simulate_lfu_cache",
        "O(1) per op and O(capacity) space",
        ["os", "cache", "lfu", "o1-buckets"],
        [
            "assert simulate_lfu_cache(2, [('put', 1, 1), ('put', 2, 2), ('get', 1), ('put', 3, 3), ('get', 2), ('get', 3), ('put', 4, 4), ('get', 1), ('get', 3), ('get', 4)]) == [1, -1, 3, -1, 3, 4]",
            "assert simulate_lfu_cache(0, [('put', 1, 1), ('get', 1)]) == [-1]",
            "assert simulate_lfu_cache(2, [('put', 1, 10), ('put', 1, 20), ('get', 1)]) == [20]",
            "assert simulate_lfu_cache(1, [('put', 1, 5), ('put', 2, 6), ('get', 1), ('get', 2)]) == [-1, 6]",
            "assert simulate_lfu_cache(3, []) == []",
        ],
        (
            "1. Map `key -> (val, freq)` and `freq -> OrderedDict[key, None]` with `min_freq` cursor.\n"
            "2. O(1) bucket promotion invariant: bumping `key` pops from `buckets[f]`, inserts into `buckets[f+1]`, and increments `min_freq` if `f == min_freq` and `buckets[f]` becomes empty; inserting a new key resets `min_freq = 1`!\n"
            "3. Tie-break evicts `popitem(last=False)` from `buckets[min_freq]`.\n"
            "4. Complexity: O(1) per operation and O(capacity) space."
        ),
        (
            "from collections import OrderedDict, defaultdict\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_lfu_cache(capacity: int, ops: List[Tuple[Any, ...]]) -> List[int]:\n"
            '    """Simulate O(1) LFU cache with LRU tie-breaking via frequency buckets."""\n'
            "    kv: Dict[int, List[int]] = {}\n"
            "    buckets: Dict[int, OrderedDict[int, None]] = defaultdict(OrderedDict)\n"
            "    min_freq = 0\n"
            "    def touch(k: int) -> int:\n"
            "        nonlocal min_freq\n"
            "        v, f = kv[k]\n"
            "        del buckets[f][k]\n"
            "        if not buckets[f] and min_freq == f:\n"
            "            min_freq += 1\n"
            "        kv[k][1] = f + 1\n"
            "        buckets[f + 1][k] = None\n"
            "        return v\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'get':\n"
            "            k = op[1]\n"
            "            out.append(touch(k) if k in kv else -1)\n"
            "        elif op[0] == 'put' and capacity > 0:\n"
            "            _, k, v = op\n"
            "            if k in kv:\n"
            "                kv[k][0] = v; touch(k)\n"
            "            else:\n"
            "                if len(kv) >= capacity:\n"
            "                    vic, _ = buckets[min_freq].popitem(last=False)\n"
            "                    kv.pop(vic)\n"
            "                kv[k] = [v, 1]; buckets[1][k] = None; min_freq = 1\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_arc_adaptive_cache",
        "system_design",
        "hard",
        "Megiddo-Modha Adaptive Replacement Cache (`ARC`) Simulator",
        "Implement Megiddo-Modha `ARC` (`c: int`, lists `t1`, `t2`, ghost lists `b1`, `b2`, adaptive target `p`) over key `requests: list[int]`, returning `(hits, misses, final_p)`.",
        "simulate_arc_cache",
        "O(1) per request and O(c) space",
        ["os", "storage", "arc-cache", "adaptive"],
        [
            "h, m, p = simulate_arc_cache(4, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]); assert h >= 3 and h + m == 12",
            "assert simulate_arc_cache(2, [1, 1, 1, 1]) == (3, 1, 0)",
            "assert simulate_arc_cache(2, []) == (0, 0, 0)",
            "h, m, p = simulate_arc_cache(3, [1, 2, 3, 1, 4, 2]); assert p > 0 and h + m == 6",
            "h, m, p = simulate_arc_cache(3, [1, 2, 1, 2, 3, 4, 2, 1]); assert 0 <= p <= 3 and h + m == 8",
        ],
        (
            "1. Maintain resident lists `t1` (once-seen recency), `t2` (twice+ frequency) and ghost lists `b1`, `b2` with `|t1|+|t2| <= c` and total directory `<= 2c`.\n"
            "2. Adaptive `p` invariant: ghost hit in `b1` bumps `p = min(c, p + max(1, |b2| // |b1|))` favoring recency; ghost hit in `b2` lowers `p = max(0, p - max(1, |b1| // |b2|))` favoring frequency, then runs `replace(in_b2)`!\n"
            "3. Promote any hit in `t1` to MRU of `t2`.\n"
            "4. Complexity: O(1) amortized per request and O(c) space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_arc_cache(c: int, requests: List[int]) -> Tuple[int, int, int]:\n"
            '    """Simulate Megiddo-Modha ARC cache returning (hits, misses, final_p)."""\n'
            "    if c <= 0 or not requests:\n"
            "        return 0, len(requests), 0\n"
            "    t1: OrderedDict[int, None] = OrderedDict()\n"
            "    t2: OrderedDict[int, None] = OrderedDict()\n"
            "    b1: OrderedDict[int, None] = OrderedDict()\n"
            "    b2: OrderedDict[int, None] = OrderedDict()\n"
            "    p = hits = misses = 0\n"
            "    def replace(in_b2: bool) -> None:\n"
            "        if t1 and (len(t1) > p or (in_b2 and len(t1) == p)):\n"
            "            k, _ = t1.popitem(last=False); b1[k] = None\n"
            "        elif t2:\n"
            "            k, _ = t2.popitem(last=False); b2[k] = None\n"
            "    for x in requests:\n"
            "        if x in t1:\n"
            "            hits += 1; t1.pop(x); t2[x] = None\n"
            "        elif x in t2:\n"
            "            hits += 1; t2.move_to_end(x)\n"
            "        elif x in b1:\n"
            "            misses += 1\n"
            "            p = min(c, p + max(1, len(b2) // max(1, len(b1))))\n"
            "            replace(False); b1.pop(x); t2[x] = None\n"
            "        elif x in b2:\n"
            "            misses += 1\n"
            "            p = max(0, p - max(1, len(b1) // max(1, len(b2))))\n"
            "            replace(True); b2.pop(x); t2[x] = None\n"
            "        else:\n"
            "            misses += 1\n"
            "            if len(t1) + len(b1) == c:\n"
            "                if len(t1) < c:\n"
            "                    b1.popitem(last=False); replace(False)\n"
            "                else:\n"
            "                    t1.popitem(last=False)\n"
            "            elif len(t1) + len(t2) + len(b1) + len(b2) >= c:\n"
            "                if len(t1) + len(t2) + len(b1) + len(b2) == 2 * c and b2:\n"
            "                    b2.popitem(last=False)\n"
            "                replace(False)\n"
            "            t1[x] = None\n"
            "    return hits, misses, p\n"
        ),
    ),
    _mk_os(
        "w3_os_s3_fifo_cache",
        "system_design",
        "hard",
        "S3-FIFO Three-Queue Scan-Resistant Cache (`Small` / `Main` / `Ghost`)",
        "Simulate the S3-FIFO eviction algorithm (`capacity: int`, `small_ratio=0.1` -> `small_cap = max(1, int(capacity * 0.1))`) with FIFO `small`, FIFO `main`, ghost `ghost` (`<= main_cap`) and 2-bit frequency cap `3` per resident item over `requests: list[int]`, returning `(hits, sorted(resident_keys))`.",
        "simulate_s3_fifo",
        "O(1) amortized eviction and O(capacity) space",
        ["os", "cache", "s3-fifo", "scan-resistant"],
        [
            "h, res = simulate_s3_fifo(10, [1]*5 + [100,101,102,103,104,105,106,107,108,109, 1]); assert 1 in res and h >= 5",
            "assert simulate_s3_fifo(4, [1, 2, 1, 3, 4, 5, 1])[0] >= 2",
            "assert simulate_s3_fifo(3, []) == (0, [])",
            "h, res = simulate_s3_fifo(2, [7, 7, 7]); assert h == 2 and res == [7]",
            "h, res = simulate_s3_fifo(5, list(range(20))); assert len(res) == 5 and h == 0",
        ],
        (
            "1. Split resident capacity into `small_cap = max(1, int(0.1 * cap))` (when `cap >= 2`, else `1`/`0`) and `main_cap = cap - small_cap`.\n"
            "2. Scan-resistance invariant: unseen misses enter `small` (`freq=0`), while hits increment `freq = min(3, freq+1)`; evicting from `small` promotes `freq > 0` to `main` and drops `freq == 0` into `ghost`, so one-hit scan pages never pollute `main`! Items in `ghost` enter `main` directly on re-access.\n"
            "3. Evicting from `main` decrements `freq > 0` and re-enqueues at `main` tail (second-chance FIFO).\n"
            "4. Complexity: O(1) amortized time per request and O(capacity) space."
        ),
        (
            "from collections import deque, OrderedDict\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def simulate_s3_fifo(capacity: int, requests: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Simulate S3-FIFO (Small/Main/Ghost) scan-resistant cache."""\n'
            "    if capacity <= 0 or not requests:\n"
            "        return 0, []\n"
            "    small_cap = max(1, int(capacity * 0.1)) if capacity > 1 else 1\n"
            "    main_cap = max(0, capacity - small_cap)\n"
            "    small: Deque[int] = deque()\n"
            "    main: Deque[int] = deque()\n"
            "    ghost: OrderedDict[int, None] = OrderedDict()\n"
            "    freq: Dict[int, int] = {}\n"
            "    def evict_main() -> None:\n"
            "        while main:\n"
            "            k = main.popleft()\n"
            "            if freq.get(k, 0) > 0:\n"
            "                freq[k] -= 1; main.append(k)\n"
            "            else:\n"
            "                freq.pop(k, None); return\n"
            "    def evict_small() -> None:\n"
            "        while small:\n"
            "            k = small.popleft()\n"
            "            if freq.get(k, 0) > 0 and main_cap > 0:\n"
            "                if len(main) >= main_cap:\n"
            "                    evict_main()\n"
            "                freq[k] = 0; main.append(k)\n"
            "            else:\n"
            "                freq.pop(k, None)\n"
            "                if main_cap > 0:\n"
            "                    ghost[k] = None\n"
            "                    if len(ghost) > main_cap:\n"
            "                        ghost.popitem(last=False)\n"
            "                return\n"
            "    hits = 0\n"
            "    for x in requests:\n"
            "        if x in freq:\n"
            "            hits += 1; freq[x] = min(3, freq[x] + 1)\n"
            "        elif x in ghost and main_cap > 0:\n"
            "            ghost.pop(x)\n"
            "            if len(main) >= main_cap:\n"
            "                evict_main()\n"
            "            freq[x] = 0; main.append(x)\n"
            "        else:\n"
            "            if len(small) + len(main) >= capacity:\n"
            "                if len(small) >= small_cap:\n"
            "                    evict_small()\n"
            "                else:\n"
            "                    evict_main()\n"
            "            freq[x] = 0; small.append(x)\n"
            "    return hits, sorted(freq.keys())\n"
        ),
    ),
    _mk_os(
        "w3_os_2q_cache",
        "system_design",
        "medium",
        "Johnson-Shasha `2Q` Buffer Pool Replacement (`A1in`, `A1out`, `Am`) Simulator",
        "Simulate the `2Q` page replacement policy with `kin = max(1, cap // 4)`, `kout = max(1, cap // 2)`, `km = cap - kin` over `pages: list[int]`, returning `(hits, misses)`.",
        "simulate_2q_cache",
        "O(1) per page access and O(cap) space",
        ["os", "database", "2q-cache", "buffer-pool"],
        [
            "h, m = simulate_2q_cache(4, [1, 2, 3, 1, 4, 5, 6, 1]); assert h == 1 and m == 7",
            "h, m = simulate_2q_cache(4, [1, 2, 3, 4, 5, 2, 6, 2]); assert h >= 1 and h + m == 8",
            "assert simulate_2q_cache(4, []) == (0, 0)",
            "assert simulate_2q_cache(1, [5, 5, 6, 5]) == (1, 3)",
            "assert simulate_2q_cache(2, [1, 2, 1, 2]) == (2, 2)",
        ],
        (
            "1. Maintain resident FIFO `a1in`, resident LRU `am`, and ghost FIFO `a1out`.\n"
            "2. Two-queue admission invariant: first-time misses enter `a1in` (NOT `am`), preventing cold scans from evicting hot `am` pages; only pages re-referenced while remembered in `a1out` promote directly into `am`!\n"
            "3. Evict from `a1in` (to `a1out`) when `len(a1in) >= kin`, else evict LRU from `am`.\n"
            "4. Complexity: O(1) per access and O(cap) space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_2q_cache(cap: int, pages: List[int]) -> Tuple[int, int]:\n"
            '    """Simulate Johnson-Shasha 2Q buffer replacement policy."""\n'
            "    if cap <= 0 or not pages:\n"
            "        return 0, len(pages)\n"
            "    kin = max(1, cap // 4); kout = max(1, cap // 2)\n"
            "    a1in: OrderedDict[int, None] = OrderedDict()\n"
            "    a1out: OrderedDict[int, None] = OrderedDict()\n"
            "    am: OrderedDict[int, None] = OrderedDict()\n"
            "    hits = misses = 0\n"
            "    def reclaim() -> None:\n"
            "        if len(a1in) + len(am) < cap:\n"
            "            return\n"
            "        if len(a1in) > kin or not am:\n"
            "            k, _ = a1in.popitem(last=False)\n"
            "            a1out[k] = None\n"
            "            if len(a1out) > kout:\n"
            "                a1out.popitem(last=False)\n"
            "        else:\n"
            "            am.popitem(last=False)\n"
            "    for p in pages:\n"
            "        if p in am:\n"
            "            hits += 1; am.move_to_end(p)\n"
            "        elif p in a1in:\n"
            "            hits += 1\n"
            "        elif p in a1out:\n"
            "            misses += 1; a1out.pop(p); reclaim(); am[p] = None\n"
            "        else:\n"
            "            misses += 1; reclaim(); a1in[p] = None\n"
            "    return hits, misses\n"
        ),
    ),
    _mk_os(
        "w3_os_clock_second_chance",
        "system_design",
        "easy",
        "OS Page Frame `CLOCK` (Second-Chance) Replacement Simulator",
        "Simulate a `frames: int` circular `CLOCK` page frame table over `pages: list[int]`, returning `(page_faults, final_frame_pages)`.",
        "simulate_clock_paging",
        "O(1) amortized hand sweep and O(frames) space",
        ["os", "virtual-memory", "clock-algorithm", "paging"],
        [
            "f, st = simulate_clock_paging(3, [1, 2, 3, 2, 4, 1, 5]); assert f == 6 and len(st) == 3",
            "assert simulate_clock_paging(3, [1, 2, 3, 1, 2, 3]) == (3, [1, 2, 3])",
            "assert simulate_clock_paging(2, []) == (0, [])",
            "f, st = simulate_clock_paging(1, [7, 7, 8]); assert f == 2 and st == [8]",
            "f, st = simulate_clock_paging(3, [2, 3, 2, 1, 5, 2, 4, 5, 3, 2, 5, 2]); assert f == 8",
        ],
        (
            "1. Keep circular arrays `buf` and `ref` with clock `hand` index.\n"
            "2. Second-chance sweep invariant: a hit sets `ref[slot] = 1`; on a miss, advance `hand`, clearing `ref[hand] = 0` on `1`-bits until finding the first `0`-bit frame to replace and setting its `ref = 1` before advancing `hand`!\n"
            "3. Handle partially filled cold frames before rotating `hand`.\n"
            "4. Complexity: O(1) amortized per access and O(frames) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_clock_paging(frames: int, pages: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Simulate OS circular CLOCK page replacement returning (faults, frames)."""\n'
            "    if frames <= 0:\n"
            "        return len(pages), []\n"
            "    buf: List[int] = []\n"
            "    ref: List[int] = []\n"
            "    hand = faults = 0\n"
            "    for p in pages:\n"
            "        if p in buf:\n"
            "            ref[buf.index(p)] = 1\n"
            "        else:\n"
            "            faults += 1\n"
            "            if len(buf) < frames:\n"
            "                buf.append(p); ref.append(1)\n"
            "            else:\n"
            "                while ref[hand] == 1:\n"
            "                    ref[hand] = 0\n"
            "                    hand = (hand + 1) % frames\n"
            "                buf[hand] = p; ref[hand] = 1\n"
            "                hand = (hand + 1) % frames\n"
            "    return faults, buf\n"
        ),
    ),
    _mk_os(
        "w3_os_belady_min_oracle",
        "algorithms",
        "medium",
        "Belady Optimal Offline Page Replacement (`MIN`) Oracle",
        "Compute the theoretical minimum page faults achievable by Belady's offline `MIN` algorithm with `frames: int` over `pages: list[int]`, breaking ties by lowest page number when multiple resident pages have no future use.",
        "belady_min_faults",
        "O(N log F) with next-use heap/index and O(N) space",
        ["os", "belady-min", "optimal-paging", "offline-oracle"],
        [
            "assert belady_min_faults(3, [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]) == 9",
            "assert belady_min_faults(3, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]) == 7",
            "assert belady_min_faults(2, []) == 0",
            "assert belady_min_faults(1, [1, 1, 2, 2]) == 2",
            "assert belady_min_faults(4, [1, 2, 3, 4, 4, 3, 2, 1]) == 4",
        ],
        (
            "1. Precompute for each position `i` the index `next_use[i]` of the same page's next occurrence (`+inf` if never).\n"
            "2. Exchange optimality invariant: when a page fault occurs on a full frame set, evict the resident page whose next use lies farthest in the future (`max(next_use)`)!\n"
            "3. Track current resident map `page -> next_use` cleanly.\n"
            "4. Complexity: O(N * frames) or O(N log F) time and O(N) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List\n\n\n"
            "def belady_min_faults(frames: int, pages: List[int]) -> int:\n"
            '    """Compute exact minimum faults via Belady offline MIN replacement oracle."""\n'
            "    if frames <= 0:\n"
            "        return len(pages)\n"
            "    pos: Dict[int, Deque[int]] = defaultdict(deque)\n"
            "    for idx, p in enumerate(pages):\n"
            "        pos[p].append(idx)\n"
            "    resident: Dict[int, float] = {}\n"
            "    faults = 0\n"
            "    inf = float('inf')\n"
            "    for idx, p in enumerate(pages):\n"
            "        pos[p].popleft()\n"
            "        nxt = float(pos[p][0]) if pos[p] else inf\n"
            "        if p in resident:\n"
            "            resident[p] = nxt\n"
            "            continue\n"
            "        faults += 1\n"
            "        if len(resident) >= frames:\n"
            "            victim = max(resident.keys(), key=lambda k: (resident[k], -k))\n"
            "            resident.pop(victim)\n"
            "        resident[p] = nxt\n"
            "    return faults\n"
        ),
    ),
    _mk_os(
        "w3_os_buddy_allocator_split_merge",
        "system_design",
        "hard",
        "Binary Buddy Memory Allocator with Recursive Block Splitting & Coalescing",
        "Simulate a binary buddy allocator managing `total_size` (power of 2, minimum block size `min_block`) over `ops`: `('alloc', id, bytes)` returning allocated start offset (or `-1`) and `('free', id)` coalescing XOR-twin buddies while both are free, returning `(alloc_offsets, sorted_free_blocks)`.",
        "simulate_buddy_allocator",
        "O(log(total/min)) per alloc/free and O(blocks) space",
        ["os", "memory-allocator", "buddy-system", "coalescing"],
        [
            "offs, free = simulate_buddy_allocator(64, 8, [('alloc', 'a', 8), ('alloc', 'b', 8), ('free', 'a'), ('free', 'b')]); assert offs == [0, 8] and free == [(0, 64)]",
            "offs, free = simulate_buddy_allocator(32, 4, [('alloc', 'a', 5), ('alloc', 'b', 10), ('alloc', 'c', 9)]); assert offs == [0, 16, -1]",
            "offs, free = simulate_buddy_allocator(16, 4, [('alloc', 'x', 20)]); assert offs == [-1] and free == [(0, 16)]",
            "offs, free = simulate_buddy_allocator(16, 4, [('alloc', 'a', 4), ('alloc', 'b', 4), ('alloc', 'c', 8), ('free', 'b'), ('free', 'a')]); assert (0, 8) in free",
            "assert simulate_buddy_allocator(16, 4, []) == ([], [(0, 16)])",
        ],
        (
            "1. Round requested `bytes` up to `max(min_block, next_pow2(bytes))`.\n"
            "2. XOR buddy invariant: a block at `(addr, order_size)` has exact sibling `buddy = addr ^ size`; on `alloc`, take lowest-address block at `k >= req_order` and split down in halves `(addr, addr + s//2)`; on `free`, iteratively merge with `addr ^ s` as long as `buddy` is free at the exact same size `s`!\n"
            "3. Sort final free list by `(addr, size)`.\n"
            "4. Complexity: O(max_order) per operation and O(allocated + free) space."
        ),
        (
            "import bisect\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_buddy_allocator(\n"
            "    total_size: int, min_block: int, ops: List[Tuple[Any, ...]] if False else List[Tuple]\n"
            ") -> Tuple[List[int], List[Tuple[int, int]]]:\n"
            '    """Simulate power-of-2 buddy allocator with splitting and XOR buddy coalescing."""\n'
            "    free: Dict[int, List[int]] = defaultdict(list)\n"
            "    free[total_size] = [0]\n"
            "    live: Dict[str, Tuple[int, int]] = {}\n"
            "    offs: List[int] = []\n"
            "    def next_p2(x: int) -> int:\n"
            "        s = min_block\n"
            "        while s < x:\n"
            "            s <<= 1\n"
            "        return s\n"
            "    for op in ops:\n"
            "        if op[0] == 'alloc':\n"
            "            _, oid, req = op\n"
            "            need = next_p2(max(1, req))\n"
            "            cur = need\n"
            "            while cur <= total_size and not free[cur]:\n"
            "                cur <<= 1\n"
            "            if cur > total_size:\n"
            "                offs.append(-1); continue\n"
            "            addr = free[cur].pop(0)\n"
            "            while cur > need:\n"
            "                cur >>= 1\n"
            "                bisect.insort(free[cur], addr + cur)\n"
            "            live[oid] = (addr, need); offs.append(addr)\n"
            "        elif op[0] == 'free' and op[1] in live:\n"
            "            addr, sz = live.pop(op[1])\n"
            "            while sz < total_size:\n"
            "                buddy = addr ^ sz\n"
            "                lst = free[sz]\n"
            "                idx = bisect.bisect_left(lst, buddy)\n"
            "                if idx < len(lst) and lst[idx] == buddy:\n"
            "                    lst.pop(idx); addr = min(addr, buddy); sz <<= 1\n"
            "                else:\n"
            "                    break\n"
            "            bisect.insort(free[sz], addr)\n"
            "    rem = sorted((a, s) for s, addrs in free.items() for a in addrs)\n"
            "    return offs, rem\n"
        ),
    ),
    _mk_os(
        "w3_os_boundary_tag_coalesce",
        "system_design",
        "medium",
        "First-Fit Heap Allocator with Knuth Boundary-Tag Coalescing",
        "Manage a contiguous `[0, heap_size)` heap with first-fit allocation and bidirectional Knuth coalescing (`merge(prev, cur, next)` on `free`), returning `(alloc_offsets, final_blocks)` where blocks are `[(start, size, is_free)]`.",
        "simulate_boundary_tag_heap",
        "O(blocks) per op and O(blocks) space",
        ["os", "malloc", "boundary-tags", "coalescing"],
        [
            "offs, blks = simulate_boundary_tag_heap(100, [('alloc', 'a', 30), ('alloc', 'b', 40), ('free', 'a'), ('free', 'b')]); assert offs == [0, 30] and blks == [(0, 100, True)]",
            "offs, blks = simulate_boundary_tag_heap(50, [('alloc', 'a', 20), ('alloc', 'b', 20), ('free', 'a'), ('alloc', 'c', 25)]); assert offs == [0, 20, -1]",
            "offs, blks = simulate_boundary_tag_heap(60, [('alloc', 'a', 20), ('alloc', 'b', 20), ('alloc', 'c', 20), ('free', 'b'), ('alloc', 'd', 10)]); assert offs == [0, 20, 40, 20]",
            "assert simulate_boundary_tag_heap(32, []) == ([], [(0, 32, True)])",
            "offs, blks = simulate_boundary_tag_heap(16, [('alloc', 'x', 0)]); assert offs == [-1]",
        ],
        (
            "1. Keep ordered block tuples `[start, size, owner]` (`owner is None` means free).\n"
            "2. Bidirectional coalescing invariant: on freeing block `i`, merge right neighbor `i+1` if free, then merge left neighbor `i-1` if free so adjacent free chunks never stay fragmented!\n"
            "3. First-fit scans left-to-right splitting `[start, req]` + remainder.\n"
            "4. Complexity: O(B) per op and O(B) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def simulate_boundary_tag_heap(\n"
            "    heap_size: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[int], List[Tuple[int, int, bool]]]:\n"
            '    """Simulate first-fit heap allocator with left/right boundary-tag coalescing."""\n'
            "    blocks: List[List[Any]] = [[0, heap_size, None]] if heap_size > 0 else []\n"
            "    offs: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'alloc':\n"
            "            _, oid, req = op\n"
            "            if req <= 0:\n"
            "                offs.append(-1); continue\n"
            "            placed = -1\n"
            "            for i, (st, sz, own) in enumerate(blocks):\n"
            "                if own is None and sz >= req:\n"
            "                    placed = st\n"
            "                    if sz == req:\n"
            "                        blocks[i][2] = oid\n"
            "                    else:\n"
            "                        blocks[i:i + 1] = [[st, req, oid], [st + req, sz - req, None]]\n"
            "                    break\n"
            "            offs.append(placed)\n"
            "        elif op[0] == 'free':\n"
            "            oid = op[1]\n"
            "            for i, b in enumerate(blocks):\n"
            "                if b[2] == oid:\n"
            "                    b[2] = None\n"
            "                    if i + 1 < len(blocks) and blocks[i + 1][2] is None:\n"
            "                        b[1] += blocks[i + 1][1]; blocks.pop(i + 1)\n"
            "                    if i - 1 >= 0 and blocks[i - 1][2] is None:\n"
            "                        blocks[i - 1][1] += b[1]; blocks.pop(i)\n"
            "                    break\n"
            "    return offs, [(int(s), int(z), o is None) for s, z, o in blocks]\n"
        ),
    ),
    _mk_os(
        "w3_os_slab_magazine_cache",
        "system_design",
        "medium",
        "Bonwick Slab Object Allocator (`Slabs` + Bitmap Free Slots)",
        "Simulate a fixed-object slab allocator (`objects_per_slab: int`) over `ops`: `('alloc', name)` returning `(slab_id, slot_idx)` using lowest-numbered non-full slab (allocating a new slab if needed), and `('free', slab_id, slot_idx)` reclaiming empty trailing or any slabs, returning `(alloc_results, active_slab_count)`.",
        "simulate_slab_allocator",
        "O(slabs) per alloc and O(objects) space",
        ["os", "kernel", "slab-allocator", "bonwick"],
        [
            "res, n = simulate_slab_allocator(2, [('alloc', 'a'), ('alloc', 'b'), ('alloc', 'c'), ('free', 0, 0), ('alloc', 'd')]); assert res == [(0, 0), (0, 1), (1, 0), (0, 0)] and n == 2",
            "res, n = simulate_slab_allocator(2, [('alloc', 'a'), ('free', 0, 0)]); assert n == 0",
            "assert simulate_slab_allocator(4, []) == ([], 0)",
            "res, n = simulate_slab_allocator(1, [('alloc', 'x'), ('alloc', 'y'), ('free', 0, 0), ('alloc', 'z')]); assert res[-1] == (0, 0)",
            "res, n = simulate_slab_allocator(3, [('alloc', 'a'), ('alloc', 'b'), ('free', 0, 0), ('free', 0, 1)]); assert n == 0",
        ],
        (
            "1. Keep `slabs: dict[slab_id, set[free_slots]]`, recycling freed empty slabs when `len(free) == objects_per_slab`.\n"
            "2. Partial-slab preference invariant: allocate from the lowest active partial slab first (`min(free_slots)`) before opening the lowest unused `slab_id` so memory fragmentation stays minimal!\n"
            "3. Reclaim completely empty slabs immediately.\n"
            "4. Complexity: O(slabs) per op and O(total_slots) space."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def simulate_slab_allocator(\n"
            "    objects_per_slab: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[Tuple[int, int]], int]:\n"
            '    """Simulate Bonwick partial-first slab allocator with empty-slab reclamation."""\n'
            "    slabs: Dict[int, Set[int]] = {}\n"
            "    res: List[Tuple[int, int]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'alloc':\n"
            "            chosen = None\n"
            "            for sid in sorted(slabs.keys()):\n"
            "                if slabs[sid]:\n"
            "                    chosen = sid; break\n"
            "            if chosen is None:\n"
            "                chosen = 0\n"
            "                while chosen in slabs:\n"
            "                    chosen += 1\n"
            "                slabs[chosen] = set(range(objects_per_slab))\n"
            "            slot = min(slabs[chosen])\n"
            "            slabs[chosen].remove(slot)\n"
            "            res.append((chosen, slot))\n"
            "        elif op[0] == 'free':\n"
            "            _, sid, slot = op\n"
            "            if sid in slabs:\n"
            "                slabs[sid].add(slot)\n"
            "                if len(slabs[sid]) == objects_per_slab:\n"
            "                    slabs.pop(sid)\n"
            "    return res, len(slabs)\n"
        ),
    ),
    _mk_os(
        "w3_os_two_level_pagetable_tlb",
        "system_design",
        "medium",
        "2-Level Page Table + LRU TLB Hardware Translation Unit Simulator",
        "Simulate a 2-level page table (10-bit PD + 10-bit PT + 12-bit offset over 32-bit virtual addresses) backed by a `tlb_size`-entry LRU TLB. Given `mappings: list[tuple[int, int]]` (`vpn20 -> pfn`) and `vaddrs: list[int]`, return `[(paddr_or_minus1, tlb_hit_bool)]`.",
        "translate_2level_tlb",
        "O(1) per memory access and O(tlb + pages) space",
        ["os", "mmu", "page-table", "tlb"],
        [
            "res = translate_2level_tlb(2, [(0x00001, 0x20), (0x00401, 0x35)], [0x00001123, 0x00001456, 0x00401001, 0x00999000]); assert res == [(0x20123, False), (0x20456, True), (0x35001, False), (-1, False)]",
            "assert translate_2level_tlb(1, [(0, 5)], [0x10, 0x20]) == [(0x5010, False), (0x5020, True)]",
            "assert translate_2level_tlb(2, [], [0x100]) == [(-1, False)]",
            "res = translate_2level_tlb(1, [(1, 2), (2, 3)], [0x1000, 0x2000, 0x1000]); assert [x[1] for x in res] == [False, False, False]",
            "assert translate_2level_tlb(2, [(1, 1)], []) == []",
        ],
        (
            "1. Split `vaddr` into `pd_idx = (vaddr >> 22) & 0x3FF`, `pt_idx = (vaddr >> 12) & 0x3FF`, `off = vaddr & 0xFFF` (`vpn = vaddr >> 12`).\n"
            "2. TLB-first invariant: consult LRU `tlb` before walking `pd[pd_idx][pt_idx]`; only insert valid translations into TLB so unmapped faults (`-1`) never pollute TLB!\n"
            "3. Combine `(pfn << 12) | off`.\n"
            "4. Complexity: O(1) per access and O(tlb + mapped_pages) space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def translate_2level_tlb(\n"
            "    tlb_size: int, mappings: List[Tuple[int, int]], vaddrs: List[int]\n"
            ") -> List[Tuple[int, bool]]:\n"
            '    """Simulate 2-level 10+10+12 page table walk with LRU TLB."""\n'
            "    pd: Dict[int, Dict[int, int]] = {}\n"
            "    for vpn, pfn in mappings:\n"
            "        pd.setdefault((vpn >> 10) & 0x3FF, {})[vpn & 0x3FF] = pfn\n"
            "    tlb: OrderedDict[int, int] = OrderedDict()\n"
            "    out: List[Tuple[int, bool]] = []\n"
            "    for va in vaddrs:\n"
            "        vpn = (va >> 12) & 0xFFFFF\n"
            "        off = va & 0xFFF\n"
            "        if vpn in tlb:\n"
            "            tlb.move_to_end(vpn)\n"
            "            out.append(((tlb[vpn] << 12) | off, True))\n"
            "            continue\n"
            "        pt = pd.get((va >> 22) & 0x3FF)\n"
            "        pfn = pt.get((va >> 12) & 0x3FF) if pt is not None else None\n"
            "        if pfn is None:\n"
            "            out.append((-1, False))\n"
            "        else:\n"
            "            if tlb_size > 0:\n"
            "                if len(tlb) >= tlb_size:\n"
            "                    tlb.popitem(last=False)\n"
            "                tlb[vpn] = pfn\n"
            "            out.append(((pfn << 12) | off, False))\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_cfs_vruntime_heap",
        "algorithms",
        "hard",
        "Linux Completely Fair Scheduler (`CFS`) `vruntime` Weight-Scaled Simulation",
        "Simulate a simplified Linux CFS scheduler (`tasks: list[tuple[pid, arrival, burst, weight]]`, base `min_granularity=2`, nice-0 weight `1024`) picking lowest `vruntime` (tie by `pid`) and charging `vruntime += delta * (1024 / weight)`, returning `dict[pid, completion_time]`.",
        "simulate_cfs_scheduler",
        "O(T log N) discrete tick/quantum simulation",
        ["os", "linux", "cfs-scheduler", "vruntime"],
        [
            "c = simulate_cfs_scheduler([('p1', 0, 6, 1024), ('p2', 0, 6, 2048)]); assert c['p2'] < c['p1']",
            "c = simulate_cfs_scheduler([('a', 0, 4, 1024), ('b', 0, 4, 1024)]); assert c['a'] == 6 and c['b'] == 8",
            "assert simulate_cfs_scheduler([]) == {}",
            "c = simulate_cfs_scheduler([('x', 5, 3, 1024)]); assert c == {'x': 8}",
            "c = simulate_cfs_scheduler([('a', 0, 2, 1024), ('b', 1, 2, 1024)]); assert c == {'a': 2, 'b': 4}",
        ],
        (
            "1. Admit arriving tasks into runnable heap with initial `vruntime = max(min_vruntime, 0.0)` so late arrivals do not starve running jobs.\n"
            "2. Fair-share invariant: always run the task with smallest `(vruntime, pid)` for `q = min(rem, min_granularity)` ticks, scaling `vruntime += q * (1024.0 / weight)` so higher-weight tasks get proportionally more CPU time!\n"
            "3. Advance clock smoothly over idle gaps.\n"
            "4. Complexity: O(total_slices * log N) time and O(N) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_cfs_scheduler(\n"
            "    tasks: List[Tuple[str, int, int, int]], min_granularity: int = 2\n"
            ") -> Dict[str, int]:\n"
            '    """Simulate CFS weighted vruntime scheduler returning completion times."""\n'
            "    if not tasks:\n"
            "        return {}\n"
            "    pending = sorted(tasks, key=lambda x: (x[1], x[0]))\n"
            "    rem = {pid: b for pid, _, b, _ in pending}\n"
            "    wt = {pid: w for pid, _, _, w in pending}\n"
            "    rq: List[Tuple[float, str]] = []\n"
            "    done: Dict[str, int] = {}\n"
            "    t = idx = 0\n"
            "    min_vr = 0.0\n"
            "    while idx < len(pending) or rq:\n"
            "        if not rq and t < pending[idx][1]:\n"
            "            t = pending[idx][1]\n"
            "        while idx < len(pending) and pending[idx][1] <= t:\n"
            "            pid = pending[idx][0]\n"
            "            heapq.heappush(rq, (min_vr, pid))\n"
            "            idx += 1\n"
            "        vr, pid = heapq.heappop(rq)\n"
            "        q = min(rem[pid], min_granularity)\n"
            "        t += q; rem[pid] -= q\n"
            "        vr += q * (1024.0 / max(1, wt[pid]))\n"
            "        while idx < len(pending) and pending[idx][1] <= t:\n"
            "            npid = pending[idx][0]\n"
            "            heapq.heappush(rq, (min(vr, min_vr), npid))\n"
            "            idx += 1\n"
            "        if rem[pid] > 0:\n"
            "            heapq.heappush(rq, (vr, pid))\n"
            "        else:\n"
            "            done[pid] = t\n"
            "        if rq:\n"
            "            min_vr = rq[0][0]\n"
            "    return done\n"
        ),
    ),
    _mk_os(
        "w3_os_edf_realtime_schedule",
        "algorithms",
        "medium",
        "Earliest Deadline First (`EDF`) Preemptive Periodic Real-Time Scheduler",
        "Given periodic real-time tasks `[(name, exec_time, period)]` over horizon `[0, horizon)`, simulate preemptive `EDF` scheduling at each 1-tick step (tie-break by task name), returning `(missed_deadlines, utilization_feasible, timeline_prefixes)` where utilization `sum(C_i / P_i) <= 1.0`.",
        "simulate_edf_scheduler",
        "O(horizon * log N) tick simulation and O(horizon + N) space",
        ["os", "real-time", "edf", "liu-layland"],
        [
            "m, ok, tl = simulate_edf_scheduler([('t1', 1, 4), ('t2', 2, 5)], 20); assert m == 0 and ok and len(tl) == 20",
            "m, ok, tl = simulate_edf_scheduler([('a', 2, 3), ('b', 2, 4)], 12); assert not ok and m > 0",
            "assert simulate_edf_scheduler([], 5) == (0, True, ['IDLE']*5)",
            "m, ok, tl = simulate_edf_scheduler([('x', 1, 2)], 4); assert tl == ['x', 'IDLE', 'x', 'IDLE'] and m == 0",
            "m, ok, tl = simulate_edf_scheduler([('a', 1, 3), ('b', 2, 3)], 6); assert m == 0 and ok",
        ],
        (
            "1. Compute Liu-Layland EDF utilization bound `sum(C_i / P_i) <= 1.0 + 1e-12`.\n"
            "2. Preemptive deadline invariant: at each tick `t`, spawn new jobs at `t % P == 0` with absolute deadline `t + P`; check any previous job with `deadline == t` and `rem > 0` as a missed deadline, then dispatch the active job with smallest `(abs_deadline, name)`!\n"
            "3. Emit `'IDLE'` when no job has remaining time.\n"
            "4. Complexity: O(horizon * log N) time and O(horizon) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_edf_scheduler(\n"
            "    tasks: List[Tuple[str, int, int]], horizon: int\n"
            ") -> Tuple[int, bool, List[str]]:\n"
            '    """Simulate preemptive EDF periodic scheduler over [0, horizon)."""\n'
            "    util = sum(c / p for _, c, p in tasks) <= 1.0 + 1e-12\n"
            "    active: List[List] = []  # [deadline, rem, name]\n"
            "    missed = 0\n"
            "    tl: List[str] = []\n"
            "    for t in range(horizon):\n"
            "        kept: List[List] = []\n"
            "        for job in active:\n"
            "            if job[0] <= t and job[1] > 0:\n"
            "                missed += 1\n"
            "            elif job[1] > 0:\n"
            "                kept.append(job)\n"
            "        active = kept\n"
            "        for name, c, p in tasks:\n"
            "            if t % p == 0:\n"
            "                active.append([t + p, c, name])\n"
            "        if not active:\n"
            "            tl.append('IDLE')\n"
            "        else:\n"
            "            best = min(active, key=lambda j: (j[0], j[2]))\n"
            "            best[1] -= 1\n"
            "            tl.append(best[2])\n"
            "    return missed, util, tl\n"
        ),
    ),
    _mk_os(
        "w3_os_rate_monotonic_ll_bound",
        "algorithms",
        "medium",
        "Rate-Monotonic Scheduling (`RM`) Response-Time Exact Analysis",
        "Given periodic real-time tasks `[(name, C_i, T_i)]` prioritized by shortest period `T_i`, compute Liu-Layland sufficient bound `N * (2^(1/N) - 1)` AND exact iterative fixed-point worst-case response time `R_i` (`R = C_i + sum_{j<i} ceil(R / T_j) * C_j`) returning `(ll_pass, exact_pass, dict[name, R_i])`.",
        "analyze_rate_monotonic",
        "O(N^2 * max_iters) exact RTA and O(N) space",
        ["os", "real-time", "rate-monotonic", "response-time-analysis"],
        [
            "ll, ex, r = analyze_rate_monotonic([('a', 1, 4), ('b', 2, 5), ('c', 1, 10)]); assert ex and r == {'a': 1, 'b': 3, 'c': 4}",
            "ll, ex, r = analyze_rate_monotonic([('a', 3, 7), ('b', 3, 12), ('c', 6, 20)]); assert not ll and not ex",
            "assert analyze_rate_monotonic([]) == (True, True, {})",
            "ll, ex, r = analyze_rate_monotonic([('a', 2, 5), ('b', 2, 6)]); assert ex and r['b'] == 4",
            "ll, ex, r = analyze_rate_monotonic([('a', 3, 5), ('b', 2, 5)]); assert ex and not ll",
        ],
        (
            "1. Sort tasks by `(T_i, name)` so higher-priority tasks have smaller indices.\n"
            "2. Exact Joseph-Pandya RTA invariant: `R_i^(k+1) = C_i + sum_{j < i} ceil(R_i^(k) / T_j) * C_j`; if fixed point `R <= T_i`, task `i` is schedulable even when Liu-Layland's pessimistic utilization bound fails!\n"
            "3. Cap `R > T_i` as `T_i + 1` or unschedulable flag.\n"
            "4. Complexity: O(N^2 * iters) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def analyze_rate_monotonic(\n"
            "    tasks: List[Tuple[str, int, int]]\n"
            ") -> Tuple[bool, bool, Dict[str, int]]:\n"
            '    """Check Liu-Layland bound and exact Response Time Analysis for RM tasks."""\n'
            "    n = len(tasks)\n"
            "    if n == 0:\n"
            "        return True, True, {}\n"
            "    ordered = sorted(tasks, key=lambda x: (x[2], x[0]))\n"
            "    util = sum(c / t for _, c, t in ordered)\n"
            "    ll_bound = n * (2.0 ** (1.0 / n) - 1.0)\n"
            "    ll_pass = util <= ll_bound + 1e-12\n"
            "    rta: Dict[str, int] = {}\n"
            "    exact_pass = True\n"
            "    for i, (name, c_i, t_i) in enumerate(ordered):\n"
            "        r = c_i\n"
            "        while r <= t_i:\n"
            "            nxt = c_i + sum(math.ceil(r / ordered[j][2]) * ordered[j][1] for j in range(i))\n"
            "            if nxt == r:\n"
            "                break\n"
            "            r = nxt\n"
            "        if r > t_i:\n"
            "            exact_pass = False\n"
            "        rta[name] = r\n"
            "    return ll_pass, exact_pass, rta\n"
        ),
    ),
    _mk_os(
        "w3_os_mlfq_priority_boost",
        "algorithms",
        "medium",
        "Multi-Level Feedback Queue (`MLFQ`) Scheduler with Anti-Starvation Boost",
        "Simulate a 3-level MLFQ (`quanta=[1, 2, 4]`, global priority boost every `boost_period` ticks) over `jobs: list[tuple[pid, arrival, burst]]`, demoting jobs that exhaust their level's quantum, returning `dict[pid, completion_time]`.",
        "simulate_mlfq_scheduler",
        "O(total_ticks) simulation and O(jobs) space",
        ["os", "mlfq", "cpu-scheduling", "anti-starvation"],
        [
            "c = simulate_mlfq_scheduler([('a', 0, 5), ('b', 0, 2)], boost_period=20); assert c['b'] < c['a']",
            "c = simulate_mlfq_scheduler([('long', 0, 10), ('io', 2, 1)], boost_period=10); assert c['io'] == 4",
            "assert simulate_mlfq_scheduler([], 10) == {}",
            "c = simulate_mlfq_scheduler([('x', 0, 7)], 100); assert c == {'x': 7}",
            "c = simulate_mlfq_scheduler([('a', 0, 4), ('b', 0, 4)], 100); assert c['a'] in (7, 8) and c['b'] in (7, 8)",
        ],
        (
            "1. Maintain 3 FIFO queues `q[0..2]` with per-level quanta `[1, 2, 4]` and per-job `allotment_used`.\n"
            "2. Anti-gaming & anti-starvation invariant: demote job when `allotment_used == quanta[lvl]`; every `boost_period` ticks, move all active jobs back to `q[0]` with `allotment_used = 0` so interactive/starved jobs recover!\n"
            "3. Handle arrivals before dispatch each tick.\n"
            "4. Complexity: O(total_ticks) time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Optional, Tuple\n\n\n"
            "def simulate_mlfq_scheduler(\n"
            "    jobs: List[Tuple[str, int, int]], boost_period: int = 20\n"
            ") -> Dict[str, int]:\n"
            '    """Simulate 3-level MLFQ CPU scheduler with periodic priority boost."""\n'
            "    if not jobs:\n"
            "        return {}\n"
            "    quanta = [1, 2, 4]\n"
            "    pending = sorted(jobs, key=lambda x: (x[1], x[0]))\n"
            "    rem = {pid: b for pid, _, b in pending}\n"
            "    used = {pid: 0 for pid, _, _ in pending}\n"
            "    lvl = {pid: 0 for pid, _, _ in pending}\n"
            "    qs: List[Deque[str]] = [deque(), deque(), deque()]\n"
            "    done: Dict[str, int] = {}\n"
            "    cur: Optional[str] = None\n"
            "    t = idx = 0\n"
            "    while idx < len(pending) or cur is not None or any(qs):\n"
            "        while idx < len(pending) and pending[idx][1] <= t:\n"
            "            qs[0].append(pending[idx][0]); idx += 1\n"
            "        if boost_period > 0 and t > 0 and t % boost_period == 0:\n"
            "            if cur is not None:\n"
            "                qs[lvl[cur]].appendleft(cur); cur = None\n"
            "            for q_idx in (1, 2):\n"
            "                while qs[q_idx]:\n"
            "                    p = qs[q_idx].popleft()\n"
            "                    lvl[p] = 0; used[p] = 0; qs[0].append(p)\n"
            "        if cur is None:\n"
            "            for q_idx in range(3):\n"
            "                if qs[q_idx]:\n"
            "                    cur = qs[q_idx].popleft(); break\n"
            "        t += 1\n"
            "        if cur is not None:\n"
            "            rem[cur] -= 1; used[cur] += 1\n"
            "            if rem[cur] == 0:\n"
            "                done[cur] = t; cur = None\n"
            "            elif used[cur] >= quanta[lvl[cur]]:\n"
            "                used[cur] = 0\n"
            "                if lvl[cur] < 2:\n"
            "                    lvl[cur] += 1\n"
            "                qs[lvl[cur]].append(cur); cur = None\n"
            "    return done\n"
        ),
    ),
    _mk_os(
        "w3_os_stride_proportional_sched",
        "algorithms",
        "easy",
        "Waldspurger Deterministic Stride Proportional-Share Scheduler",
        "Simulate Waldspurger stride scheduling (`stride_const = 10000`) for `tasks: list[tuple[pid, tickets]]` over `ticks: int` (each step selects lowest `(pass_val, pid)` and adds `stride = 10000 // tickets`), returning execution count `dict[pid, count]`.",
        "simulate_stride_scheduler",
        "O(ticks * log N) heap dispatch and O(N) space",
        ["os", "stride-scheduling", "proportional-share", "deterministic"],
        [
            "cnt = simulate_stride_scheduler([('a', 100), ('b', 50), ('c', 250)], 40); assert cnt['c'] == 25 and cnt['a'] == 10 and cnt['b'] == 5",
            "assert simulate_stride_scheduler([('x', 10)], 5) == {'x': 5}",
            "assert simulate_stride_scheduler([], 10) == {}",
            "assert simulate_stride_scheduler([('a', 100)], 0) == {'a': 0}",
            "cnt = simulate_stride_scheduler([('a', 100), ('b', 100)], 10); assert cnt == {'a': 5, 'b': 5}",
        ],
        (
            "1. Precompute `stride_i = max(1, 10000 // tickets_i)` and initialize min-heap `(0, pid, stride_i)`.\n"
            "2. Deterministic proportionality invariant: always running the minimum-pass task and incrementing `pass += stride` achieves exact `tickets_i / sum_tickets` CPU share without RNG variance!\n"
            "3. Guard empty tasks or `ticks <= 0`.\n"
            "4. Complexity: O(ticks * log N) time and O(N) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_stride_scheduler(\n"
            "    tasks: List[Tuple[str, int]], ticks: int\n"
            ") -> Dict[str, int]:\n"
            '    """Simulate deterministic stride proportional-share scheduler."""\n'
            "    if not tasks:\n"
            "        return {}\n"
            "    counts = {pid: 0 for pid, _ in tasks}\n"
            "    heap: List[Tuple[int, str, int]] = [(0, pid, max(1, 10000 // max(1, tk))) for pid, tk in tasks]\n"
            "    heapq.heapify(heap)\n"
            "    for _ in range(max(0, ticks)):\n"
            "        pv, pid, st = heapq.heappop(heap)\n"
            "        counts[pid] += 1\n"
            "        heapq.heappush(heap, (pv + st, pid, st))\n"
            "    return counts\n"
        ),
    ),
    _mk_os(
        "w3_os_priority_inheritance_pi",
        "system_design",
        "medium",
        "Real-Time Priority Inheritance Protocol (`PIP`) Effective Priority Propagator",
        "Given task base priorities `base_prio: dict[tid, int]` (higher = more urgent), mutex owners `locks: dict[mutex_id, Optional[tid]]`, and wait edges `waiting: list[tuple[tid, mutex_id]]`, compute each task's effective priority under transitive Priority Inheritance (`eff[u] = max(base[u], max_{w waiting on lock held by u} eff[w])`).",
        "compute_priority_inheritance",
        "O(T + L) DAG fixed-point propagation and O(T) space",
        ["os", "real-time", "priority-inheritance", "priority-inversion"],
        [
            "eff = compute_priority_inheritance({'H': 10, 'M': 5, 'L': 1}, {'m1': 'L'}, [('H', 'm1')]); assert eff == {'H': 10, 'M': 5, 'L': 10}",
            "eff = compute_priority_inheritance({'H': 10, 'A': 4, 'B': 1}, {'m1': 'A', 'm2': 'B'}, [('H', 'm1'), ('A', 'm2')]); assert eff == {'H': 10, 'A': 10, 'B': 10}",
            "assert compute_priority_inheritance({}, {}, []) == {}",
            "eff = compute_priority_inheritance({'T1': 3, 'T2': 7}, {'m': 'T2'}, [('T1', 'm')]); assert eff == {'T1': 3, 'T2': 7}",
            "eff = compute_priority_inheritance({'A': 5}, {'m': None}, [('A', 'm')]); assert eff == {'A': 5}",
        ],
        (
            "1. Build directed wait-for edges `waiter -> holder` whenever `locks[mutex]` is non-None.\n"
            "2. Transitive inheritance invariant: iteratively relax `eff[holder] = max(eff[holder], eff[waiter])` up to `|T|` rounds (safely terminating even if a cycle exists) so multi-hop lock chains propagate highest blocked priority immediately!\n"
            "3. Never lower effective priority below `base_prio`.\n"
            "4. Complexity: O(|T| * |W|) time and O(|T|) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def compute_priority_inheritance(\n"
            "    base_prio: Dict[str, int],\n"
            "    locks: Dict[str, Optional[str]],\n"
            "    waiting: List[Tuple[str, str]],\n"
            ") -> Dict[str, int]:\n"
            '    """Compute transitive effective task priorities under Priority Inheritance."""\n'
            "    eff = dict(base_prio)\n"
            "    edges = [(w, locks[m]) for w, m in waiting if locks.get(m) is not None]\n"
            "    for _ in range(len(eff) + 1):\n"
            "        changed = False\n"
            "        for waiter, holder in edges:\n"
            "            if waiter in eff and holder in eff and eff[waiter] > eff[holder]:\n"
            "                eff[holder] = eff[waiter]; changed = True\n"
            "        if not changed:\n"
            "            break\n"
            "    return eff\n"
        ),
    ),
    _mk_os(
        "w3_os_banker_safety_recovery",
        "algorithms",
        "medium",
        "Dijkstra Banker's Deadlock-Avoidance Safety Sequence Checker",
        "Given `available: list[int]`, `max_need: list[list[int]]`, and `allocation: list[list[int]]` across `N` processes and `R` resources, return `(is_safe, safe_sequence_indices)` choosing the lowest process index whenever multiple processes are runnable.",
        "bankers_safety_sequence",
        "O(N^2 * R) matrix pass and O(N + R) space",
        ["os", "deadlock-avoidance", "bankers-algorithm", "safety"],
        [
            "ok, seq = bankers_safety_sequence([3, 3, 2], [[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]], [[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]]); assert ok and seq == [1, 3, 0, 2, 4]",
            "assert bankers_safety_sequence([0, 0], [[2, 1], [1, 1]], [[1, 0], [0, 1]]) == (False, [])",
            "assert bankers_safety_sequence([2, 2], [], []) == (True, [])",
            "ok, seq = bankers_safety_sequence([1, 1], [[1, 1]], [[0, 0]]); assert ok and seq == [0]",
            "ok, seq = bankers_safety_sequence([0, 0], [[1, 0]], [[1, 0]]); assert ok and seq == [0]",
        ],
        (
            "1. Compute `need[i][j] = max_need[i][j] - allocation[i][j]` and `work = list(available)`.\n"
            "2. Greedy safety invariant: if process `i` satisfies `need[i] <= work`, letting it finish and release `allocation[i]` strictly increases `work` monotonically, so choosing the first eligible unfinished process `i` never hurts future feasibility!\n"
            "3. Fail returning `(False, [])` if any round finds no runnable process.\n"
            "4. Complexity: O(N^2 * R) time and O(N * R) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bankers_safety_sequence(\n"
            "    available: List[int],\n"
            "    max_need: List[List[int]],\n"
            "    allocation: List[List[int]],\n"
            ") -> Tuple[bool, List[int]]:\n"
            '    """Run Dijkstra Bankers algorithm returning (is_safe, lowest_lex_safe_seq)."""\n'
            "    n = len(max_need)\n"
            "    if n == 0:\n"
            "        return True, []\n"
            "    r = len(available)\n"
            "    need = [[max_need[i][j] - allocation[i][j] for j in range(r)] for i in range(n)]\n"
            "    work = list(available)\n"
            "    done = [False] * n\n"
            "    seq: List[int] = []\n"
            "    while len(seq) < n:\n"
            "        progressed = False\n"
            "        for i in range(n):\n"
            "            if not done[i] and all(need[i][j] <= work[j] for j in range(r)):\n"
            "                for j in range(r):\n"
            "                    work[j] += allocation[i][j]\n"
            "                done[i] = True; seq.append(i); progressed = True\n"
            "                break\n"
            "        if not progressed:\n"
            "            return False, []\n"
            "    return True, seq\n"
        ),
    ),
    _mk_os(
        "w3_os_disk_scan_cscan_look",
        "algorithms",
        "easy",
        "Disk Head Seek Scheduler (`SCAN` / `C-SCAN` / `LOOK`) Total Movement",
        "Given `head: int`, `requests: list[int]`, `max_cyl: int`, `algo` (`'SCAN'`, `'CSCAN'`, `'LOOK'`), and initial `direction` (`1` toward `max_cyl` or `-1` toward `0`), return `(total_head_movement, service_order)`.",
        "schedule_disk_head",
        "O(N log N) sorting and O(N) space",
        ["os", "storage", "disk-scheduling", "scan-look"],
        [
            "mv, ord_ = schedule_disk_head(53, [98, 183, 37, 122, 14, 124, 65, 67], 199, 'SCAN', -1); assert mv == 236 and ord_[0] == 37",
            "mv, ord_ = schedule_disk_head(53, [98, 183, 37, 122, 14, 124, 65, 67], 199, 'LOOK', 1); assert ord_ == [65, 67, 98, 122, 124, 183, 37, 14] and mv == 299",
            "mv, ord_ = schedule_disk_head(53, [98, 183, 37, 122, 14, 124, 65, 67], 199, 'CSCAN', 1); assert ord_ == [65, 67, 98, 122, 124, 183, 14, 37] and mv == 382",
            "assert schedule_disk_head(50, [], 199, 'LOOK', 1) == (0, [])",
            "mv, ord_ = schedule_disk_head(10, [10], 100, 'SCAN', 1); assert mv == 0 and ord_ == [10]",
        ],
        (
            "1. Partition sorted requests into `left = [r < head]` and `right = [r >= head]`.\n"
            "2. Elevator sweep invariant: `LOOK` reverses at the outermost actual request; `SCAN` touches cylinder `0` or `max_cyl` before reversing (unless nothing lies in the opposite direction); `CSCAN` jumps across boundaries `max_cyl -> 0` (counting the wrap seek distance) to maintain uniform wait latency!\n"
            "3. Accumulate exact `abs(cur - nxt)` movement.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def schedule_disk_head(\n"
            "    head: int, requests: List[int], max_cyl: int, algo: str = 'LOOK', direction: int = 1\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Simulate SCAN, CSCAN, or LOOK disk arm seek order and total distance."""\n'
            "    if not requests:\n"
            "        return 0, []\n"
            "    left = sorted(r for r in requests if r < head)\n"
            "    right = sorted(r for r in requests if r >= head)\n"
            "    path: List[int] = []\n"
            "    order: List[int] = []\n"
            "    if algo == 'LOOK':\n"
            "        seq = (right + left[::-1]) if direction >= 0 else (left[::-1] + right)\n"
            "        order = list(seq); path = list(seq)\n"
            "    elif algo == 'SCAN':\n"
            "        if direction >= 0:\n"
            "            order = right + left[::-1]\n"
            "            path = right + ([max_cyl] if left and (not right or right[-1] != max_cyl) else []) + left[::-1]\n"
            "        else:\n"
            "            order = left[::-1] + right\n"
            "            path = left[::-1] + ([0] if right and (not left or left[0] != 0) else []) + right\n"
            "    elif algo == 'CSCAN':\n"
            "        if direction >= 0:\n"
            "            order = right + left\n"
            "            path = right + ([max_cyl, 0] if left else []) + left\n"
            "        else:\n"
            "            order = left[::-1] + right[::-1]\n"
            "            path = left[::-1] + ([0, max_cyl] if right else []) + right[::-1]\n"
            "    mv = 0; cur = head\n"
            "    for stop in path:\n"
            "        mv += abs(stop - cur); cur = stop\n"
            "    return mv, order\n"
        ),
    ),
    _mk_os(
        "w3_os_aries_wal_three_phase",
        "system_design",
        "hard",
        "ARIES Write-Ahead Logging (`Analysis`, `Redo`, `Undo`) Crash Recovery Engine",
        "Given WAL records `[(lsn, tx_id, kind, page_id, old_val, new_val, prev_lsn)]` (`kind` in `'UPDATE'`, `'COMMIT'`, `'END'`), run ARIES 3-phase crash recovery returning `(committed_txs, sorted_aborted_txs, final_page_state, clr_count)`.",
        "aries_crash_recover",
        "O(L) 3-pass WAL scan and O(L + pages) space",
        ["database", "aries", "wal", "crash-recovery"],
        [
            "c, a, pg, clr = aries_crash_recover([(1, 'T1', 'UPDATE', 'P1', 10, 20, 0), (2, 'T1', 'COMMIT', None, None, None, 1), (3, 'T2', 'UPDATE', 'P2', 100, 999, 0)]); assert c == ['T1'] and a == ['T2'] and pg == {'P1': 20, 'P2': 100} and clr == 1",
            "c, a, pg, clr = aries_crash_recover([(1, 'T1', 'UPDATE', 'P1', 0, 5, 0), (2, 'T1', 'UPDATE', 'P1', 5, 9, 1)]); assert pg == {'P1': 0} and clr == 2",
            "assert aries_crash_recover([]) == ([], [], {}, 0)",
            "c, a, pg, clr = aries_crash_recover([(1, 'T1', 'UPDATE', 'P1', 1, 2, 0), (2, 'T1', 'END', None, None, None, 1)]); assert c == ['T1'] and pg == {'P1': 2} and clr == 0",
            "c, a, pg, clr = aries_crash_recover([(1, 'T1', 'UPDATE', 'P1', 1, 2, 0), (2, 'T2', 'UPDATE', 'P1', 2, 3, 0), (3, 'T1', 'COMMIT', None, None, None, 1)]); assert pg['P1'] == 2 and a == ['T2']",
        ],
        (
            "1. Analysis pass: scan WAL forward tracking active loser transactions (`UPDATE` adds tx, `COMMIT`/`END` marks committed) and dirty page table `recLSN`.\n"
            "2. Repeating-history Redo + Reverse-LSN Undo invariant: Redo replays ALL updates forward (`page[p] = new_val`) restoring exact crash state, then Undo walks backward across remaining loser LSNs restoring `old_val` and emitting 1 CLR per undone update!\n"
            "3. Sort output tx lists deterministically.\n"
            "4. Complexity: O(|WAL|) time and O(|WAL| + |pages|) space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def aries_crash_recover(\n"
            "    wal: List[Tuple[int, str, str, Optional[str], Any, Any, int]]\n"
            ") -> Tuple[List[str], List[str], Dict[str, Any], int]:\n"
            '    """Run ARIES Analysis, Redo-all, and Reverse-LSN Undo crash recovery."""\n'
            "    if not wal:\n"
            "        return [], [], {}, 0\n"
            "    committed: set[str] = set()\n"
            "    active: set[str] = set()\n"
            "    for _, tx, kind, *_ in wal:\n"
            "        if kind in ('COMMIT', 'END'):\n"
            "            committed.add(tx); active.discard(tx)\n"
            "        else:\n"
            "            if tx not in committed:\n"
            "                active.add(tx)\n"
            "    pages: Dict[str, Any] = {}\n"
            "    for _, _, kind, pid, _, new_v, _ in wal:\n"
            "        if kind == 'UPDATE' and pid is not None:\n"
            "            pages[pid] = new_v\n"
            "    clr_count = 0\n"
            "    for _, tx, kind, pid, old_v, _, _ in reversed(wal):\n"
            "        if tx in active and kind == 'UPDATE' and pid is not None:\n"
            "            pages[pid] = old_v; clr_count += 1\n"
            "    return sorted(committed), sorted(active), pages, clr_count\n"
        ),
    ),
    _mk_os(
        "w3_os_lsm_leveled_compaction",
        "system_design",
        "hard",
        "LSM-Tree Leveled SSTable Compaction & Tombstone Reclamation",
        "Given sorted SSTable levels `levels: list[list[dict[str, tuple[int, Any]]]]` (index `0` newest; each entry `key -> (seq, value_or_None)` where `None` is tombstone) and `drop_tombstones: bool`, compact levels `[0..L]` keeping strictly highest `seq` per key and reclaiming tombstones iff `drop_tombstones` (bottommost level!), returning sorted `[(key, val)]`.",
        "compact_lsm_sstable_levels",
        "O(K log L) k-way merge or sort and O(K) space",
        ["database", "lsm-tree", "compaction", "tombstone"],
        [
            "res = compact_lsm_sstable_levels([[{'a': (3, None), 'b': (4, 20)}], [{'a': (1, 10), 'c': (2, 30)}]], True); assert res == [('b', 20), ('c', 30)]",
            "res = compact_lsm_sstable_levels([[{'a': (3, None)}], [{'a': (1, 10)}]], False); assert res == [('a', None)]",
            "res = compact_lsm_sstable_levels([[{'k': (2, 'v2')}], [{'k': (5, 'v5')}]], True); assert res == [('k', 'v5')]",
            "assert compact_lsm_sstable_levels([], True) == []",
            "res = compact_lsm_sstable_levels([[{'x': (1, 0)}]], True); assert res == [('x', 0)]",
        ],
        (
            "1. Aggregate latest `(seq, val)` per key across all SSTables in `levels`.\n"
            "2. Tombstone safety invariant: a deletion tombstone `(seq, None)` shadows all older `seq` versions and can ONLY be purged when compacting down to the bottommost level (`drop_tombstones=True`); non-bottommost compaction MUST preserve tombstones so older lower-level keys do not resurrect!\n"
            "3. Emit lexicographically sorted keys.\n"
            "4. Complexity: O(N log N) time and O(U) unique keys space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def compact_lsm_sstable_levels(\n"
            "    levels: List[List[Dict[str, Tuple[int, Any]]]], drop_tombstones: bool\n"
            ") -> List[Tuple[str, Any]]:\n"
            '    """Compact multi-level LSM SSTables preserving highest seq and bottommost tombstones."""\n'
            "    best: Dict[str, Tuple[int, Any]] = {}\n"
            "    for lvl in levels:\n"
            "        for tbl in lvl:\n"
            "            for k, (seq, val) in tbl.items():\n"
            "                if k not in best or seq > best[k][0]:\n"
            "                    best[k] = (seq, val)\n"
            "    out = [(k, v) for k, (_, v) in best.items() if not (drop_tombstones and v is None)]\n"
            "    out.sort(key=lambda x: x[0])\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_mvcc_snapshot_isolation",
        "system_design",
        "hard",
        "MVCC Snapshot Isolation (`SI`) & First-Committer-Wins Write-Conflict Detector",
        "Simulate MVCC Snapshot Isolation over ordered ops: `('begin', tx, ts)`, `('read', tx, key)` returning value visible at `tx`'s `start_ts` (from committed versions `commit_ts <= start_ts` or own writes), `('write', tx, key, val)`, and `('commit', tx, ts)` aborting if any written key has a committed version with `commit_ts > tx.start_ts`, returning `(reads_dict, commit_status_dict)`.",
        "simulate_mvcc_snapshot_isolation",
        "O(ops * versions_per_key) and O(versions) space",
        ["database", "mvcc", "snapshot-isolation", "first-committer-wins"],
        [
            "rd, st = simulate_mvcc_snapshot_isolation([('begin', 't1', 1), ('begin', 't2', 2), ('write', 't1', 'x', 10), ('write', 't2', 'x', 20), ('commit', 't1', 3), ('commit', 't2', 4)]); assert st == {'t1': 'COMMITTED', 't2': 'ABORTED'}",
            "rd, st = simulate_mvcc_snapshot_isolation([('begin', 't1', 1), ('write', 't1', 'x', 5), ('commit', 't1', 2), ('begin', 't2', 3), ('read', 't2', 'x'), ('begin', 't3', 1), ('read', 't3', 'x')]); assert rd['t2'] == [5] and rd['t3'] == [None]",
            "assert simulate_mvcc_snapshot_isolation([]) == ({}, {})",
            "rd, st = simulate_mvcc_snapshot_isolation([('begin', 't1', 1), ('write', 't1', 'a', 9), ('read', 't1', 'a'), ('commit', 't1', 2)]); assert rd['t1'] == [9] and st['t1'] == 'COMMITTED'",
            "rd, st = simulate_mvcc_snapshot_isolation([('begin', 't1', 1), ('write', 't1', 'a', 1), ('begin', 't2', 2), ('write', 't2', 'b', 2), ('commit', 't1', 3), ('commit', 't2', 4)]); assert st == {'t1': 'COMMITTED', 't2': 'COMMITTED'}",
        ],
        (
            "1. Store committed version chain `versions[key] = [(commit_ts, val)]` plus per-tx `start_ts` and private `write_buf`.\n"
            "2. First-committer-wins SI invariant: reads consult private `write_buf` first, else latest committed version with `commit_ts <= tx.start_ts`; on commit, abort if ANY key in `write_buf` received a committed version with `commit_ts > tx.start_ts`!\n"
            "3. Disjoint write sets commit cleanly without blocking.\n"
            "4. Complexity: O(ops * V) time and O(V) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_mvcc_snapshot_isolation(\n"
            "    ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[Dict[str, List[Any]], Dict[str, str]]:\n"
            '    """Simulate MVCC Snapshot Isolation with First-Committer-Wins validation."""\n'
            "    versions: Dict[str, List[Tuple[int, Any]]] = defaultdict(list)\n"
            "    start_ts: Dict[str, int] = {}\n"
            "    wbuf: Dict[str, Dict[str, Any]] = {}\n"
            "    reads: Dict[str, List[Any]] = {}\n"
            "    status: Dict[str, str] = {}\n"
            "    for op in ops:\n"
            "        kind = op[0]\n"
            "        if kind == 'begin':\n"
            "            _, tx, ts = op; start_ts[tx] = ts; wbuf[tx] = {}\n"
            "        elif kind == 'write':\n"
            "            _, tx, k, v = op; wbuf[tx][k] = v\n"
            "        elif kind == 'read':\n"
            "            _, tx, k = op\n"
            "            if k in wbuf[tx]:\n"
            "                val = wbuf[tx][k]\n"
            "            else:\n"
            "                st = start_ts[tx]; val = None\n"
            "                for cts, cv in reversed(versions.get(k, [])):\n"
            "                    if cts <= st:\n"
            "                        val = cv; break\n"
            "            reads.setdefault(tx, []).append(val)\n"
            "        elif kind == 'commit':\n"
            "            _, tx, cts = op\n"
            "            st = start_ts[tx]\n"
            "            conflict = any(any(vc > st for vc, _ in versions.get(k, [])) for k in wbuf[tx])\n"
            "            if conflict:\n"
            "                status[tx] = 'ABORTED'\n"
            "            else:\n"
            "                for k, v in wbuf[tx].items():\n"
            "                    versions[k].append((cts, v))\n"
            "                status[tx] = 'COMMITTED'\n"
            "    return reads, status\n"
        ),
    ),
    _mk_os(
        "w3_os_2pl_deadlock_wait_for",
        "algorithms",
        "medium",
        "Strict 2PL Wait-For Graph Cycle Detector & Youngest-Victim Selector",
        "Given lock holders `owners: dict[res, str]` and lock requests `waits: list[tuple[tx, res]]` plus transaction start timestamps `tx_age: dict[tx, int]` (larger = younger), find whether the wait-for graph has a deadlock cycle and return `(has_deadlock, sorted_cycle_victims)` choosing the youngest transaction in each directed elementary deadlock cycle.",
        "detect_2pl_deadlock_victims",
        "O(V + E) 3-color DFS cycle detection and O(V + E) space",
        ["database", "2pl", "deadlock-detection", "wait-for-graph"],
        [
            "dl, vic = detect_2pl_deadlock_victims({'R1': 'T1', 'R2': 'T2'}, [('T1', 'R2'), ('T2', 'R1')], {'T1': 1, 'T2': 5}); assert dl and vic == ['T2']",
            "assert detect_2pl_deadlock_victims({'R1': 'T1'}, [('T2', 'R1')], {'T1': 1, 'T2': 2}) == (False, [])",
            "assert detect_2pl_deadlock_victims({}, [], {}) == (False, [])",
            "dl, vic = detect_2pl_deadlock_victims({'A': 'T1', 'B': 'T2', 'C': 'T3'}, [('T1', 'B'), ('T2', 'C'), ('T3', 'A')], {'T1': 2, 'T2': 9, 'T3': 4}); assert dl and vic == ['T2']",
            "dl, vic = detect_2pl_deadlock_victims({'A': 'T1'}, [('T1', 'A')], {'T1': 3}); assert dl and vic == ['T1']",
        ],
        (
            "1. Map wait-for directed edges `requester -> owner[res]` skipping resources without an owner or self-locks handled cleanly.\n"
            "2. Youngest-victim invariant: on back-edge `u -> v` during 3-color DFS (`state` 0/1/2), extract the stack slice `stack[stack.index(v):]` forming the exact cycle and select `max(cyc, key=lambda t: (tx_age.get(t, 0), t))`!\n"
            "3. Deduplicate and sort victim IDs.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def detect_2pl_deadlock_victims(\n"
            "    owners: Dict[str, str], waits: List[Tuple[str, str]], tx_age: Dict[str, int]\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Detect wait-for cycles in 2PL and pick youngest victim per cycle."""\n'
            "    adj: Dict[str, List[str]] = defaultdict(list)\n"
            "    nodes: Set[str] = set(tx_age.keys())\n"
            "    for tx, res in waits:\n"
            "        own = owners.get(res)\n"
            "        if own:\n"
            "            adj[tx].append(own); nodes.add(tx); nodes.add(own)\n"
            "    state: Dict[str, int] = {}\n"
            "    stk: List[str] = []\n"
            "    victims: Set[str] = set()\n"
            "    def dfs(u: str) -> None:\n"
            "        state[u] = 1; stk.append(u)\n"
            "        for v in adj.get(u, ()):\n"
            "            if state.get(v, 0) == 1:\n"
            "                cyc = stk[stk.index(v):]\n"
            "                victims.add(max(cyc, key=lambda t: (tx_age.get(t, 0), t)))\n"
            "            elif state.get(v, 0) == 0:\n"
            "                dfs(v)\n"
            "        stk.pop(); state[u] = 2\n"
            "    for u in sorted(nodes):\n"
            "        if state.get(u, 0) == 0:\n"
            "            dfs(u)\n"
            "    return bool(victims), sorted(victims)\n"
        ),
    ),
    _mk_os(
        "w3_os_raft_log_commit_index",
        "system_design",
        "medium",
        "Raft Leader `commitIndex` Advancement Rule (`Figure 8` Safety)",
        "Compute the Raft leader's new `commitIndex` given `current_term: int`, `commit_index: int`, leader's `log_terms: list[int]` (1-indexed terms at indices `1..N`), and `match_index: dict[node_id, int]` across cluster followers (plus leader having `len(log_terms)`), obeying Raft's rule that a leader ONLY commits an entry from `current_term` replicated on a majority!",
        "advance_raft_commit_index",
        "O(N_log * N_nodes) or O(N_nodes log N_nodes)",
        ["distributed", "raft", "consensus", "figure-8-safety"],
        [
            "assert advance_raft_commit_index(3, 1, [1, 2, 3, 3], {'n1': 4, 'n2': 3, 'n3': 1, 'n4': 1}) == 3",
            "assert advance_raft_commit_index(3, 1, [1, 2, 2], {'n1': 3, 'n2': 3}) == 1",
            "assert advance_raft_commit_index(2, 0, [2, 2], {'n1': 2, 'n2': 1}) == 2",
            "assert advance_raft_commit_index(1, 0, [], {'n1': 0, 'n2': 0}) == 0",
            "assert advance_raft_commit_index(4, 2, [1, 2, 4, 4], {'n1': 2, 'n2': 2, 'n3': 4, 'n4': 2}) == 2",
        ],
        (
            "1. Cluster size `total = 1 + len(match_index)` (leader + followers), majority quorum `total // 2 + 1`.\n"
            "2. Raft Figure-8 safety invariant: scan `N` downward from `len(log_terms)` to `commit_index + 1`, skipping any `N` where `log_terms[N-1] != current_term`, and accept the largest `N` matched by `>= quorum` nodes (which indirectly commits all prior entries)!\n"
            "3. Never regress `commitIndex`.\n"
            "4. Complexity: O(|log| * |cluster|) time and O(1) extra space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def advance_raft_commit_index(\n"
            "    current_term: int,\n"
            "    commit_index: int,\n"
            "    log_terms: List[int],\n"
            "    match_index: Dict[str, int],\n"
            ") -> int:\n"
            '    """Compute new Raft leader commitIndex enforcing current-term majority safety."""\n'
            "    quorum = (1 + len(match_index)) // 2 + 1\n"
            "    for n in range(len(log_terms), commit_index, -1):\n"
            "        if log_terms[n - 1] != current_term:\n"
            "            continue\n"
            "        replicated = 1 + sum(1 for m in match_index.values() if m >= n)\n"
            "        if replicated >= quorum:\n"
            "            return n\n"
            "    return commit_index\n"
        ),
    ),
    _mk_os(
        "w3_os_vector_clock_causality",
        "algorithms",
        "easy",
        "Lamport/Fidge Vector Clock Event Stream & Concurrent Pair Detector",
        "Given distributed events across processes `events: list[tuple[node, kind, partner_or_none, event_id]]` where `'local'` increments `V[node][node]`, `'send'` increments `V[node][node]` and records payload vector under `event_id`, and `'recv'` merges `max(V[node], msg_vec[partner_event_id])` then increments `V[node][node]`, return `(event_vectors, concurrent_pairs)`.",
        "trace_vector_clocks",
        "O(E * P + E^2 * P) causal compare and O(E * P) space",
        ["distributed", "vector-clock", "happens-before", "concurrency"],
        [
            "vecs, conc = trace_vector_clocks([('A', 'send', None, 'e1'), ('B', 'local', None, 'e2'), ('B', 'recv', 'e1', 'e3')]); assert ('e1', 'e2') in conc and ('e1', 'e3') not in conc",
            "vecs, conc = trace_vector_clocks([('A', 'local', None, 'a1'), ('A', 'local', None, 'a2')]); assert vecs['a2']['A'] == 2 and conc == []",
            "assert trace_vector_clocks([]) == ({}, [])",
            "vecs, conc = trace_vector_clocks([('A', 'send', None, 's'), ('B', 'recv', 's', 'r')]); assert vecs['r'] == {'A': 1, 'B': 1} and conc == []",
            "vecs, conc = trace_vector_clocks([('A', 'local', None, 'x'), ('B', 'local', None, 'y')]); assert conc == [('x', 'y')]",
        ],
        (
            "1. Maintain per-process clock map `clocks[node][p]`, incrementing `node`'s own entry on every event and taking elementwise `max` on `'recv'` before incrementing.\n"
            "2. Happens-before partial order invariant: `u -> v` iff `u[p] <= v[p]` for all `p` and `u != v`; two distinct events are concurrent `u || v` iff neither `u -> v` nor `v -> u`!\n"
            "3. Return sorted concurrent `(eid1, eid2)` pairs.\n"
            "4. Complexity: O(E^2 * P) comparison time and O(E * P) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def trace_vector_clocks(\n"
            "    events: List[Tuple[str, str, Optional[str], str]]\n"
            ") -> Tuple[Dict[str, Dict[str, int]], List[Tuple[str, str]]]:\n"
            '    """Compute Fidge/Mattern vector clocks and all concurrent event pairs."""\n'
            "    if not events:\n"
            "        return {}, []\n"
            "    clocks: Dict[str, Dict[str, int]] = defaultdict(dict)\n"
            "    vecs: Dict[str, Dict[str, int]] = {}\n"
            "    nodes = sorted({n for n, _, _, _ in events})\n"
            "    for node, kind, ref, eid in events:\n"
            "        cur = clocks[node]\n"
            "        if kind == 'recv' and ref in vecs:\n"
            "            for p, val in vecs[ref].items():\n"
            "                if val > cur.get(p, 0):\n"
            "                    cur[p] = val\n"
            "        cur[node] = cur.get(node, 0) + 1\n"
            "        vecs[eid] = {p: cur.get(p, 0) for p in nodes}\n"
            "    def hb(a: Dict[str, int], b: Dict[str, int]) -> bool:\n"
            "        return all(a[p] <= b[p] for p in nodes) and any(a[p] < b[p] for p in nodes)\n"
            "    eids = sorted(vecs.keys())\n"
            "    conc: List[Tuple[str, str]] = []\n"
            "    for i in range(len(eids)):\n"
            "        for j in range(i + 1, len(eids)):\n"
            "            u, v = eids[i], eids[j]\n"
            "            if not hb(vecs[u], vecs[v]) and not hb(vecs[v], vecs[u]):\n"
            "                conc.append((u, v))\n"
            "    return vecs, conc\n"
        ),
    ),
    _mk_os(
        "w3_os_hybrid_logical_clock",
        "system_design",
        "medium",
        "Hybrid Logical Clock (`HLC`) Kulkarni Monotonic Timestamp Update",
        "Implement Kulkarni's HLC update (`state = (l, c)`): on local/send event given physical time `pt`, `l_new = max(l, pt)`, `c_new = c + 1 if l_new == l else 0`; on receive of `(l_m, c_m)` at `pt`, update `l_new = max(l, l_m, pt)` and set `c_new` preserving strict causality across identical physical milliseconds.",
        "step_hybrid_logical_clock",
        "O(E) clock sequence and O(1) state space",
        ["distributed", "hlc", "cockroachdb", "clock-sync"],
        [
            "assert step_hybrid_logical_clock((0, 0), [('send', 100, None), ('send', 100, None), ('recv', 95, (105, 3))]) == [(100, 0), (100, 1), (105, 4)]",
            "assert step_hybrid_logical_clock((10, 2), [('recv', 8, (10, 5))]) == [(10, 6)]",
            "assert step_hybrid_logical_clock((10, 2), [('recv', 15, (10, 5))]) == [(15, 0)]",
            "assert step_hybrid_logical_clock((5, 0), []) == []",
            "assert step_hybrid_logical_clock((10, 2), [('recv', 8, (9, 7))]) == [(10, 3)]",
        ],
        (
            "1. Keep `(l, c)` where `l` tracks max physical time observed and `c` breaks ties within the same logical millisecond.\n"
            "2. Strict HLC monotonicity invariant: when `l_new == l_old == l_m`, set `c = max(c_old, c_m) + 1`; when `l_new == l_old > l_m`, set `c = c_old + 1`; when `l_new == l_m > l_old`, set `c = c_m + 1`; else `pt` strictly exceeded both so reset `c = 0`!\n"
            "3. Handle empty event lists cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def step_hybrid_logical_clock(\n"
            "    init: Tuple[int, int],\n"
            "    events: List[Tuple[str, int, Optional[Tuple[int, int]]]],\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Simulate Kulkarni Hybrid Logical Clock local/send/recv transitions."""\n'
            "    l, c = init\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    for kind, pt, msg in events:\n"
            "        l_old = l\n"
            "        if kind == 'recv' and msg is not None:\n"
            "            lm, cm = msg\n"
            "            l = max(l_old, lm, pt)\n"
            "            if l == l_old == lm:\n"
            "                c = max(c, cm) + 1\n"
            "            elif l == l_old:\n"
            "                c = c + 1\n"
            "            elif l == lm:\n"
            "                c = cm + 1\n"
            "            else:\n"
            "                c = 0\n"
            "        else:\n"
            "            l = max(l_old, pt)\n"
            "            c = c + 1 if l == l_old else 0\n"
            "        out.append((l, c))\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_chandy_lamport_marker",
        "algorithms",
        "medium",
        "Chandy-Lamport Distributed Global Snapshot Channel-State Recorder",
        "Simulate Chandy-Lamport snapshot over directed FIFO channels: given initial balances `bal: dict[node, int]`, in-flight channel events `[(u, v, seq, amount, is_marker, arriving_before_recv_snap)]`, return `(recorded_node_balances, recorded_channel_in_transit)` ensuring money conservation across every cut!",
        "chandy_lamport_snapshot",
        "O(nodes + events) single pass and O(events) space",
        ["distributed", "chandy-lamport", "consistent-cut", "snapshot"],
        [
            "nb, ch = chandy_lamport_snapshot({'A': 50, 'B': 50}, [('A', 'B', 1, 10, False, True), ('A', 'B', 2, 0, True, False)]); assert nb == {'A': 40, 'B': 60} and ch[('A', 'B')] == []",
            "nb, ch = chandy_lamport_snapshot({'A': 50, 'B': 50}, [('A', 'B', 1, 10, False, False), ('A', 'B', 2, 0, True, True)]); assert sum(nb.values()) + sum(sum(v) for v in ch.values()) == 100 and ch[('A', 'B')] == [10]",
            "assert chandy_lamport_snapshot({'A': 10}, []) == ({'A': 10}, {})",
            "nb, ch = chandy_lamport_snapshot({'A': 20, 'B': 30}, [('B', 'A', 1, 5, False, True)]); assert nb == {'A': 25, 'B': 25}",
            "nb, ch = chandy_lamport_snapshot({'A': 10, 'B': 10}, [('A', 'B', 1, 3, False, False)]); assert sum(nb.values()) + sum(sum(v) for v in ch.values()) == 20",
        ],
        (
            "1. Track each transfer `(u, v, seq, amt)` debiting `u` when sent (`bal[u] -= amt`).\n"
            "2. Consistent-cut conservation invariant: if `arrived_before_snap` is `True`, the message is already credited to `bal[v]`; if `False`, it was in-flight across the snapshot cut so record `[amt]` on channel `(u, v)`—preserving `sum(bal) + sum(channels) == const`!\n"
            "3. Ignore zero-amount marker control frames for balances.\n"
            "4. Complexity: O(|events| + |nodes|) time and space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def chandy_lamport_snapshot(\n"
            "    init_bal: Dict[str, int],\n"
            "    events: List[Tuple[str, str, int, int, bool, bool]],\n"
            ") -> Tuple[Dict[str, int], Dict[Tuple[str, str], List[int]]]:\n"
            '    """Simulate Chandy-Lamport consistent cut recording node and channel states."""\n'
            "    bal = dict(init_bal)\n"
            "    chan: Dict[Tuple[str, str], List[int]] = defaultdict(list)\n"
            "    for u, v, _, amt, is_marker, arrived_before_snap in events:\n"
            "        if is_marker:\n"
            "            chan.setdefault((u, v), [])\n"
            "            continue\n"
            "        bal[u] = bal.get(u, 0) - amt\n"
            "        if arrived_before_snap:\n"
            "            bal[v] = bal.get(v, 0) + amt\n"
            "        else:\n"
            "            chan[(u, v)].append(amt)\n"
            "    return bal, dict(chan)\n"
        ),
    ),
    _mk_os(
        "w3_os_crdt_lww_map",
        "system_design",
        "easy",
        "Conflict-Free Replicated `LWW-Element-Set` (Last-Write-Wins CRDT)",
        "Implement an associative, commutative, idempotent `LWW-Element-Set` CRDT merging two replica states `(add_map, rem_map)` (`key -> (ts, replica_id)`), where an element is active iff `add_ts > rem_ts` (or `add_ts == rem_ts` with `bias='add'`), returning `(merged_add, merged_rem, sorted_active_keys)`.",
        "merge_lww_element_set",
        "O(A + B) map union and O(A + B) space",
        ["distributed", "crdt", "lww-set", "eventual-consistency"],
        [
            "a, r, act = merge_lww_element_set({'x': (5, 'r1')}, {'x': (3, 'r1')}, {'y': (4, 'r2')}, {'x': (6, 'r2')}); assert act == ['y']",
            "a, r, act = merge_lww_element_set({'k': (5, 'r1')}, {'k': (5, 'r1')}, {}, {}, bias='add'); assert act == ['k']",
            "a, r, act = merge_lww_element_set({'k': (5, 'r1')}, {'k': (5, 'r1')}, {}, {}, bias='remove'); assert act == []",
            "assert merge_lww_element_set({}, {}, {}, {}) == ({}, {}, [])",
            "r1 = merge_lww_element_set({'a': (1, '1')}, {}, {'b': (2, '2')}, {}); r2 = merge_lww_element_set({'b': (2, '2')}, {}, {'a': (1, '1')}, {}); assert r1 == r2",
        ],
        (
            "1. Compute pointwise `max((ts, replica_id))` separately over `add_map` and `rem_map` across both replicas.\n"
            "2. Semilattice join invariant: `max` over totally ordered `(ts, replica_id)` pairs makes merge commutative, associative, and idempotent regardless of message reordering or duplicates!\n"
            "3. Determine membership via `bias` (`'add'` wins ties `>=`, `'remove'` requires strict `>`).\n"
            "4. Complexity: O(|A| + |B|) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def merge_lww_element_set(\n"
            "    add_a: Dict[str, Tuple[int, str]],\n"
            "    rem_a: Dict[str, Tuple[int, str]],\n"
            "    add_b: Dict[str, Tuple[int, str]],\n"
            "    rem_b: Dict[str, Tuple[int, str]],\n"
            "    bias: str = 'add',\n"
            ") -> Tuple[Dict[str, Tuple[int, str]], Dict[str, Tuple[int, str]], List[str]]:\n"
            '    """Merge two LWW-Element-Set CRDT replicas deterministically."""\n'
            "    def join(m1: Dict[str, Tuple[int, str]], m2: Dict[str, Tuple[int, str]]) -> Dict[str, Tuple[int, str]]:\n"
            "        out = dict(m1)\n"
            "        for k, v in m2.items():\n"
            "            if k not in out or v > out[k]:\n"
            "                out[k] = v\n"
            "        return out\n"
            "    ma, mr = join(add_a, add_b), join(rem_a, rem_b)\n"
            "    active: List[str] = []\n"
            "    for k, at in sorted(ma.items()):\n"
            "        rt = mr.get(k)\n"
            "        if rt is None or at[0] > rt[0] or (at[0] == rt[0] and bias == 'add'):\n"
            "            active.append(k)\n"
            "    return ma, mr, active\n"
        ),
    ),
    _mk_os(
        "w3_os_crdt_pn_counter",
        "system_design",
        "easy",
        "State-Based `PN-Counter` CRDT Replica Merge & Net Value Query",
        "Merge two state-based `PN-Counter` replicas `(P1, N1)` and `(P2, N2)` (`dict[replica_id, int]` non-negative monotonic maps) by taking componentwise `max`, returning `(merged_P, merged_N, sum(merged_P) - sum(merged_N))`.",
        "merge_pn_counter",
        "O(R) merge and O(R) space",
        ["distributed", "crdt", "pn-counter", "semilattice"],
        [
            "p, n, val = merge_pn_counter({'r1': 5, 'r2': 1}, {'r1': 2}, {'r1': 3, 'r2': 4}, {'r2': 3}); assert p == {'r1': 5, 'r2': 4} and n == {'r1': 2, 'r2': 3} and val == 4",
            "assert merge_pn_counter({}, {}, {}, {}) == ({}, {}, 0)",
            "assert merge_pn_counter({'a': 3}, {'a': 3}, {'a': 3}, {'a': 3}) == ({'a': 3}, {'a': 3}, 0)",
            "p, n, val = merge_pn_counter({'a': 10}, {}, {'b': 5}, {'a': 2}); assert val == 13",
            "assert merge_pn_counter({'x': 1}, {}, {'x': 1}, {})[2] == 1",
        ],
        (
            "1. Join each replica vector (`P` increments and `N` decrements) by `max(v1, v2)` per replica ID.\n"
            "2. CRDT convergence invariant: splitting increments and decrements into two monotonic grow-only `G-Counter` maps preserves idempotence and commutativity even when deltas arrive twice!\n"
            "3. Net count equals `sum(P) - sum(N)`.\n"
            "4. Complexity: O(|replicas|) time and space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "def merge_pn_counter(\n"
            "    p1: Dict[str, int], n1: Dict[str, int], p2: Dict[str, int], n2: Dict[str, int]\n"
            ") -> Tuple[Dict[str, int], Dict[str, int], int]:\n"
            '    """Merge two state-based PN-Counter CRDTs via componentwise max."""\n'
            "    def j(a: Dict[str, int], b: Dict[str, int]) -> Dict[str, int]:\n"
            "        out = dict(a)\n"
            "        for k, v in b.items():\n"
            "            if v > out.get(k, 0):\n"
            "                out[k] = v\n"
            "        return out\n"
            "    mp, mn = j(p1, p2), j(n1, n2)\n"
            "    return mp, mn, sum(mp.values()) - sum(mn.values())\n"
        ),
    ),
    _mk_os(
        "w3_os_consistent_hash_vnodes",
        "system_design",
        "medium",
        "Consistent Hashing Ring with Virtual Nodes (`SHA-256`) & Minimal Disruption Ratio",
        "Build a deterministic consistent-hash ring (`nodes: list[str]`, `vnodes: int = 32`) using `SHA-256` 64-bit positions and assign `keys: list[str]` via `bisect_left` wrap-around. Also compute how many keys change node when `remove_node` leaves, returning `(assignment_dict, moved_count)`.",
        "consistent_hash_ring_rebalance",
        "O((N*V + K) log(N*V)) and O(N*V) space",
        ["distributed", "consistent-hashing", "vnodes", "sharding"],
        [
            "asgn, moved = consistent_hash_ring_rebalance(['n1', 'n2', 'n3', 'n4'], 32, [f'k{i}' for i in range(200)], 'n4'); assert len(asgn) == 200 and 15 <= moved <= 90",
            "asgn, moved = consistent_hash_ring_rebalance(['only'], 8, ['a', 'b'], 'missing'); assert all(v == 'only' for v in asgn.values()) and moved == 0",
            "assert consistent_hash_ring_rebalance([], 8, ['k'], 'x') == ({}, 0)",
            "asgn, moved = consistent_hash_ring_rebalance(['n1', 'n2'], 16, [], 'n1'); assert asgn == {} and moved == 0",
            "asgn, moved = consistent_hash_ring_rebalance(['n1', 'n2'], 16, ['a', 'b', 'c'], 'n1'); assert all(asgn[k] == 'n1' or moved <= 3 for k in asgn)",
        ],
        (
            "1. Hash each virtual node `f'{node}#{i}'` with SHA-256 (`int.from_bytes(digest[:8], 'big')`) into a sorted ring array + parallel owner list.\n"
            "2. Minimal-movement invariant: lookups take `ring[bisect_left(ring, h) % len(ring)]`, so removing one node only remaps keys owned by that node (~`1/N`) instead of reshuffling all `K` keys!\n"
            "3. Guard empty node lists cleanly.\n"
            "4. Complexity: O((NV + K) log(NV)) time and O(NV) space."
        ),
        (
            "import bisect\n"
            "import hashlib\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def consistent_hash_ring_rebalance(\n"
            "    nodes: List[str], vnodes: int, keys: List[str], remove_node: str\n"
            ") -> Tuple[Dict[str, str], int]:\n"
            '    """Assign keys via SHA-256 virtual-node consistent ring and measure removal churn."""\n'
            "    if not nodes:\n"
            "        return {}, 0\n"
            "    def h64(s: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest()[:8], 'big')\n"
            "    def build(nlist: List[str]) -> Tuple[List[int], List[str]]:\n"
            "        pts = sorted((h64(f'{n}#{i}'), n) for n in nlist for i in range(vnodes))\n"
            "        return [p for p, _ in pts], [o for _, o in pts]\n"
            "    r1, o1 = build(nodes)\n"
            "    asgn: Dict[str, str] = {}\n"
            "    for k in keys:\n"
            "        idx = bisect.bisect_left(r1, h64(k)) % len(r1)\n"
            "        asgn[k] = o1[idx]\n"
            "    rem_nodes = [n for n in nodes if n != remove_node]\n"
            "    if not rem_nodes:\n"
            "        return asgn, 0\n"
            "    r2, o2 = build(rem_nodes)\n"
            "    moved = sum(1 for k in keys if o2[bisect.bisect_left(r2, h64(k)) % len(r2)] != asgn[k])\n"
            "    return asgn, moved\n"
        ),
    ),
    _mk_os(
        "w3_os_rendezvous_hrw_hash",
        "system_design",
        "easy",
        "Thaler-Ravishankar Rendezvous (`HRW`) Highest Random Weight Key Routing",
        "Implement Rendezvous (`HRW`) weighted hashing for `key: str` onto `nodes: list[tuple[node_id, weight]]` picking `argmax_i -weight_i / ln(hash_uniform_i)` (with deterministic SHA-256 uniform `(0, 1)` draw), returning `(top_k_nodes_list)`.",
        "hrw_rendezvous_pick",
        "O(N log K) node selection and O(N) space",
        ["distributed", "hrw", "rendezvous-hashing", "weighted-routing"],
        [
            "assert hrw_rendezvous_pick('obj-42', [('n1', 1.0), ('n2', 1.0), ('n3', 1.0)], 2) == hrw_rendezvous_pick('obj-42', [('n3', 1.0), ('n1', 1.0), ('n2', 1.0)], 2)",
            "assert hrw_rendezvous_pick('k', [], 2) == []",
            "cnt = sum(hrw_rendezvous_pick(f'k{i}', [('big', 10.0), ('small', 1.0)], 1)[0] == 'big' for i in range(100)); assert cnt >= 80",
            "assert len(hrw_rendezvous_pick('k', [('a', 1.0), ('b', 2.0)], 5)) == 2",
            "assert hrw_rendezvous_pick('k', [('zero', 0.0), ('live', 1.0)], 2) == ['live']",
        ],
        (
            "1. Map `SHA-256(f'{key}:{node}')` into `u in (0, 1)` and compute score `score = math.log(u) / weight` (`u^(1/w)` log-space equivalent, largest wins!).\n"
            "2. Order-independence invariant: scoring each `(key, node)` independently without a global ring guarantees identical placements regardless of node list permutation and minimal disruption when nodes fail!\n"
            "3. Filter non-positive weights.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def hrw_rendezvous_pick(\n"
            "    key: str, nodes: List[Tuple[str, float]], k: int\n"
            ") -> List[str]:\n"
            '    """Pick top-k weighted nodes deterministically via Thaler-Ravishankar HRW."""\n'
            "    if k <= 0 or not nodes:\n"
            "        return []\n"
            "    scored: List[Tuple[float, str]] = []\n"
            "    for nid, w in nodes:\n"
            "        if w <= 0.0:\n"
            "            continue\n"
            "        h = int.from_bytes(hashlib.sha256(f'{key}:{nid}'.encode('utf-8')).digest()[:8], 'big')\n"
            "        u = (h + 1) / float((1 << 64) + 1)\n"
            "        scored.append((-w / math.log(u), nid))\n"
            "    scored.sort(key=lambda x: (-x[0], x[1]))\n"
            "    return [nid for _, nid in scored[:k]]\n"
        ),
    ),
    _mk_os(
        "w3_os_write_ahead_ring_crc",
        "system_design",
        "medium",
        "Length-Prefixed WAL Frame Serializer & Torn-Tail CRC32 Recovery Reader",
        "Encode records `list[bytes]` as `[len_u32be][crc32_u32be][payload]` frames and implement `decode_wal_frames(blob: bytes)` returning `(valid_records, truncated_tail_offset)` stopping cleanly at the first incomplete frame OR CRC32 mismatch (simulating power-loss torn write!).",
        "encode_and_recover_wal_frames",
        "O(B) linear frame parse and O(B) space",
        ["storage", "wal", "crc32", "torn-write-recovery"],
        [
            "rec, off = encode_and_recover_wal_frames([b'put a 1', b'put b 2'], corrupt_tail=3); assert rec == [b'put a 1'] and off > 0",
            "rec, off = encode_and_recover_wal_frames([b'x', b'yy'], corrupt_tail=0); assert rec == [b'x', b'yy']",
            "assert encode_and_recover_wal_frames([], 0) == ([], 0)",
            "rec, off = encode_and_recover_wal_frames([b'only'], flip_last_crc=True); assert rec == [] and off == 0",
            "rec, off = encode_and_recover_wal_frames([b'a', b'b', b'c'], corrupt_tail=1); assert rec == [b'a', b'b']",
        ],
        (
            "1. Frame each payload with `struct.pack('>II', len(p), zlib.crc32(p) & 0xFFFFFFFF) + p`.\n"
            "2. Torn-write recovery invariant: verify `off + 8 + length <= len(blob)` AND `zlib.crc32(payload) == stored_crc` before accepting each frame; stop immediately at the first invalid byte offset and return that exact truncation offset!\n"
            "3. Support optional `corrupt_tail` truncation and `flip_last_crc` bit-flip simulation.\n"
            "4. Complexity: O(total_bytes) time and space."
        ),
        (
            "import struct\n"
            "import zlib\n"
            "from typing import List, Tuple\n\n\n"
            "def encode_and_recover_wal_frames(\n"
            "    records: List[bytes], corrupt_tail: int = 0, flip_last_crc: bool = False\n"
            ") -> Tuple[List[bytes], int]:\n"
            '    """Frame WAL records with CRC32 and recover valid prefix after torn tail."""\n'
            "    buf = bytearray()\n"
            "    last_start = 0\n"
            "    for r in records:\n"
            "        last_start = len(buf)\n"
            "        buf.extend(struct.pack('>II', len(r), zlib.crc32(r) & 0xFFFFFFFF))\n"
            "        buf.extend(r)\n"
            "    if flip_last_crc and records:\n"
            "        buf[last_start + 4] ^= 0xFF\n"
            "    if corrupt_tail > 0 and len(buf) >= corrupt_tail:\n"
            "        del buf[-corrupt_tail:]\n"
            "    data = bytes(buf)\n"
            "    out: List[bytes] = []\n"
            "    off = 0\n"
            "    while off + 8 <= len(data):\n"
            "        ln, crc = struct.unpack_from('>II', data, off)\n"
            "        if off + 8 + ln > len(data):\n"
            "            break\n"
            "        pay = data[off + 8:off + 8 + ln]\n"
            "        if (zlib.crc32(pay) & 0xFFFFFFFF) != crc:\n"
            "            break\n"
            "        out.append(pay); off += 8 + ln\n"
            "    return out, off\n"
        ),
    ),
    _mk_os(
        "w3_os_raid5_parity_reconstruct",
        "system_design",
        "easy",
        "RAID-5 Rotating XOR Parity Strip Encoder & Single-Drive Failure Rebuild",
        "Encode `data_strips: list[list[bytes]]` across `num_drives >= 3` placing rotating parity block `P` at `(stripe % num_drives)` (`P = XOR(all data strips)`), simulate losing `failed_drive: int`, and reconstruct all missing data blocks returning `(reconstructed_data_strips, parity_positions)`.",
        "raid5_encode_and_rebuild",
        "O(stripes * drives * block_len) XOR parity",
        ["storage", "raid5", "parity", "erasure-coding"],
        [
            "rec, ppos = raid5_encode_and_rebuild([[b'AA', b'BB'], [b'CC', b'DD'], [b'EE', b'FF']], 3, 1); assert rec == [[b'AA', b'BB'], [b'CC', b'DD'], [b'EE', b'FF']] and ppos == [0, 1, 2]",
            "rec, ppos = raid5_encode_and_rebuild([[b'1234', b'5678', b'9012']], 4, 0); assert rec == [[b'1234', b'5678', b'9012']]",
            "assert raid5_encode_and_rebuild([], 3, 0) == ([], [])",
            "rec, ppos = raid5_encode_and_rebuild([[b'X', b'Y']], 3, 2); assert rec == [[b'X', b'Y']]",
            "rec, ppos = raid5_encode_and_rebuild([[b'ab', b'cd'], [b'ef', b'gh']], 3, 0); assert ppos == [0, 1] and rec[0] == [b'ab', b'cd']",
        ],
        (
            "1. For stripe `s`, reserve drive `p_drv = s % num_drives` for XOR parity of the `num_drives - 1` data blocks.\n"
            "2. Single-drive erasure invariant: dropping any single drive `failed_drive` leaves `num_drives - 1` surviving blocks in stripe `s`, whose bitwise XOR reproduces the exact missing block whether it held data or parity!\n"
            "3. Extract reconstructed data blocks in original logical slot order.\n"
            "4. Complexity: O(stripes * drives * block_bytes) time and space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def raid5_encode_and_rebuild(\n"
            "    data_stripes: List[List[bytes]], num_drives: int, failed_drive: int\n"
            ") -> Tuple[List[List[bytes]], List[int]]:\n"
            '    """Encode RAID-5 rotating XOR parity stripes and rebuild one lost drive."""\n'
            "    if not data_stripes:\n"
            "        return [], []\n"
            "    blen = len(data_stripes[0][0])\n"
            "    def bxor(blocks: List[bytes]) -> bytes:\n"
            "        acc = bytearray(blen)\n"
            "        for blk in blocks:\n"
            "            for i, b in enumerate(blk):\n"
            "                acc[i] ^= b\n"
            "        return bytes(acc)\n"
            "    rebuilt: List[List[bytes]] = []\n"
            "    ppos: List[int] = []\n"
            "    for s_idx, dblocks in enumerate(data_stripes):\n"
            "        p_drv = s_idx % num_drives\n"
            "        ppos.append(p_drv)\n"
            "        stripe: List[Optional[bytes]] = [None] * num_drives\n"
            "        di = 0\n"
            "        for d in range(num_drives):\n"
            "            if d != p_drv:\n"
            "                stripe[d] = dblocks[di]; di += 1\n"
            "        stripe[p_drv] = bxor(dblocks)\n"
            "        stripe[failed_drive] = None\n"
            "        survivors = [b for d, b in enumerate(stripe) if d != failed_drive and b is not None]\n"
            "        stripe[failed_drive] = bxor(survivors)\n"
            "        rebuilt.append([stripe[d] for d in range(num_drives) if d != p_drv])  # type: ignore[misc]\n"
            "    return rebuilt, ppos\n"
        ),
    ),
    _mk_os(
        "w3_os_def_round_robin_drr",
        "algorithms",
        "medium",
        "Shreedhar-Varghese Deficit Round Robin (`DRR`) Fair Packet Scheduler",
        "Simulate Deficit Round Robin over non-empty queues `queues: list[tuple[qid, quantum, list[int]]]` (`packet_sizes`), cycling round-robin among active queues (`DC += quantum`, dequeuing packets while `pkt <= DC`, zeroing `DC` if queue empties), returning `(dispatch_order_qids_and_sizes)`.",
        "simulate_deficit_round_robin",
        "O(packets + rounds) O(1)-per-packet dispatch and O(Q) space",
        ["networking", "os", "drr", "fair-queuing"],
        [
            "out = simulate_deficit_round_robin([('A', 500, [200, 750]), ('B', 500, [500, 500])]); assert out == [('A', 200), ('B', 500), ('A', 750), ('B', 500)]",
            "assert simulate_deficit_round_robin([('A', 100, []), ('B', 100, [50])]) == [('B', 50)]",
            "assert simulate_deficit_round_robin([]) == []",
            "out = simulate_deficit_round_robin([('A', 300, [250, 250]), ('B', 100, [100])]); assert out == [('A', 250), ('B', 100), ('A', 250)]",
            "assert simulate_deficit_round_robin([('Q', 10, [100])]) == [('Q', 100)]",
        ],
        (
            "1. Maintain active queue list (`deque`), per-queue packet FIFO, and deficit counter `dc[qid]`.\n"
            "2. O(1) weighted-fairness invariant: each active visit adds `quantum` to `dc[q]` and sends head packets while `pkt <= dc[q]`; resetting `dc[q] = 0` when a queue empties prevents idle queues from hoarding infinite credit!\n"
            "3. Guard zero/empty packet lists.\n"
            "4. Complexity: O(packets + rounds) time and O(queues + packets) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def simulate_deficit_round_robin(\n"
            "    queues: List[Tuple[str, int, List[int]]]\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Simulate Shreedhar-Varghese Deficit Round Robin packet scheduler."""\n'
            "    active: Deque[str] = deque()\n"
            "    pkts: Dict[str, Deque[int]] = {}\n"
            "    quanta: Dict[str, int] = {}\n"
            "    dc: Dict[str, int] = {}\n"
            "    for qid, q, ps in queues:\n"
            "        if ps:\n"
            "            active.append(qid); pkts[qid] = deque(ps); quanta[qid] = q; dc[qid] = 0\n"
            "    out: List[Tuple[str, int]] = []\n"
            "    while active:\n"
            "        qid = active.popleft()\n"
            "        dc[qid] += quanta[qid]\n"
            "        qbuf = pkts[qid]\n"
            "        while qbuf and qbuf[0] <= dc[qid]:\n"
            "            sz = qbuf.popleft(); dc[qid] -= sz; out.append((qid, sz))\n"
            "        if qbuf:\n"
            "            active.append(qid)\n"
            "        else:\n"
            "            dc[qid] = 0\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_token_bucket_fair_queue",
        "system_design",
        "medium",
        "Hierarchical Token Bucket (`HTB`) Borrowable Rate Shaper",
        "Simulate a 2-leaf HTB traffic shaper (`parent_rate`, `leaf_a = (cir_a, ceil_a)`, `leaf_b = (cir_b, ceil_b)`) over per-second demand ticks `[(dem_a, dem_b)]`: guarantee each leaf up to `cir`, then share leftover `parent_rate - sent_cir` fairly (`50/50` capped by `ceil` and remaining demand), returning `[(sent_a, sent_b)]`.",
        "simulate_htb_shaper",
        "O(T) linear tick pass and O(T) space",
        ["networking", "qos", "htb", "rate-limiting"],
        [
            "assert simulate_htb_shaper(100, (40, 80), (40, 90), [(70, 20), (80, 80)]) == [(70, 20), (50, 50)]",
            "assert simulate_htb_shaper(100, (30, 50), (30, 100), [(60, 100)]) == [(50, 50)]",
            "assert simulate_htb_shaper(100, (40, 80), (40, 90), []) == []",
            "assert simulate_htb_shaper(50, (20, 40), (20, 40), [(10, 10)]) == [(10, 10)]",
            "assert simulate_htb_shaper(60, (50, 60), (50, 60), [(60, 0)]) == [(60, 0)]",
        ],
        (
            "1. First pass grants each leaf `g_i = min(dem_i, cir_i)` (if `g_a + g_b > parent_rate`, scale proportionally/cap to `parent_rate`).\n"
            "2. Borrowing ceiling invariant: remaining parent capacity `rem_p = parent_rate - g_a - g_b` splits evenly `(rem_p // 2)` between leaves up to `min(dem_i, ceil_i)` and redistributes unused excess from one leaf to the other!\n"
            "3. Never exceed `parent_rate` or `ceil_i`.\n"
            "4. Complexity: O(T) time and O(T) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_htb_shaper(\n"
            "    parent_rate: int,\n"
            "    leaf_a: Tuple[int, int],\n"
            "    leaf_b: Tuple[int, int],\n"
            "    demands: List[Tuple[int, int]],\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Simulate 2-leaf Hierarchical Token Bucket guaranteed CIR + ceil borrowing."""\n'
            "    cir_a, ceil_a = leaf_a\n"
            "    cir_b, ceil_b = leaf_b\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    for da, db in demands:\n"
            "        sa = min(da, cir_a); sb = min(db, cir_b)\n"
            "        if sa + sb > parent_rate:\n"
            "            tot = sa + sb\n"
            "            sa = (parent_rate * sa) // tot\n"
            "            sb = parent_rate - sa\n"
            "        rem = parent_rate - sa - sb\n"
            "        cap_a = min(da, ceil_a) - sa\n"
            "        cap_b = min(db, ceil_b) - sb\n"
            "        for _ in range(2):\n"
            "            if rem <= 0 or (cap_a <= 0 and cap_b <= 0):\n"
            "                break\n"
            "            if cap_a > 0 and cap_b > 0:\n"
            "                half = max(1, rem // 2)\n"
            "                add_a = min(cap_a, half); add_b = min(cap_b, rem - add_a)\n"
            "                sa += add_a; cap_a -= add_a; rem -= add_a\n"
            "                sb += add_b; cap_b -= add_b; rem -= add_b\n"
            "            elif cap_a > 0:\n"
            "                add = min(cap_a, rem); sa += add; cap_a -= add; rem -= add\n"
            "            else:\n"
            "                add = min(cap_b, rem); sb += add; cap_b -= add; rem -= add\n"
            "        out.append((sa, sb))\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_cow_btree_split",
        "algorithms",
        "hard",
        "Copy-on-Write (`CoW`) B+Tree Root-Path Structural Sharing Version Store",
        "Simulate an immutable CoW key-value B+Tree (`order = 4`, leaf max `3` keys) returning version root snapshots across `updates: list[tuple[str, Any]]`: verify inserting into version `v` creates a new root WITHOUT mutating prior version roots (structural sharing!) and return `(versions_queries)` across `queries: list[tuple[version_idx, key]]`.",
        "simulate_cow_btree_versions",
        "O((U + Q) log_B N) path-copying and O(U log_B N) space",
        ["database", "b-plus-tree", "copy-on-write", "persistent-ds"],
        [
            "res = simulate_cow_btree_versions([('a', 1), ('b', 2), ('c', 3), ('d', 4), ('a', 99)], [(0, 'a'), (1, 'a'), (3, 'd'), (4, 'a'), (1, 'd')]); assert res == [1, 1, 4, 99, None]",
            "assert simulate_cow_btree_versions([], [(0, 'x')]) == [None]",
            "res = simulate_cow_btree_versions([(f'k{i:02d}', i) for i in range(15)], [(4, 'k04'), (4, 'k10'), (14, 'k14')]); assert res == [4, None, 14]",
            "res = simulate_cow_btree_versions([('x', 10)], [(0, 'x')]); assert res == [10]",
            "res = simulate_cow_btree_versions([('a', 1), ('a', 2)], [(0, 'a'), (1, 'a')]); assert res == [1, 2]",
        ],
        (
            "1. Represent B+Tree leaf/internal nodes as immutable tuples (`is_leaf`, `keys`, `children_or_vals`) with max `3` keys per leaf/internal node (`order=4`).\n"
            "2. Path-copy persistence invariant: insertion recursively copies ONLY the `O(log N)` nodes along the root-to-leaf path, returning `(new_node, promo_key, right_split_or_None)` and creating a new root on root split while leaving all previous version snapshots 100% untouched!\n"
            "3. Search any historical root via `bisect_right`.\n"
            "4. Complexity: O(log N) time and nodes copied per update."
        ),
        (
            "import bisect\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def simulate_cow_btree_versions(\n"
            "    updates: List[Tuple[str, Any]], queries: List[Tuple[int, str]]\n"
            ") -> List[Any]:\n"
            '    """Simulate persistent Copy-on-Write B+Tree versions with structural path sharing."""\n'
            "    # node = (True, tuple[keys], tuple[vals]) | (False, tuple[sep_keys], tuple[children])\n"
            "    MAX_K = 3\n"
            "    def ins(node: Tuple, k: str, v: Any) -> Tuple[Tuple, Optional[str], Optional[Tuple]]:\n"
            "        is_leaf, keys, payload = node\n"
            "        if is_leaf:\n"
            "            ks, vs = list(keys), list(payload)\n"
            "            i = bisect.bisect_left(ks, k)\n"
            "            if i < len(ks) and ks[i] == k:\n"
            "                vs[i] = v\n"
            "            else:\n"
            "                ks.insert(i, k); vs.insert(i, v)\n"
            "            if len(ks) <= MAX_K:\n"
            "                return (True, tuple(ks), tuple(vs)), None, None\n"
            "            mid = len(ks) // 2\n"
            "            left = (True, tuple(ks[:mid]), tuple(vs[:mid]))\n"
            "            right = (True, tuple(ks[mid:]), tuple(vs[mid:]))\n"
            "            return left, ks[mid], right\n"
            "        ks, ch = list(keys), list(payload)\n"
            "        ci = bisect.bisect_right(ks, k)\n"
            "        nc, pk, nr = ins(ch[ci], k, v)\n"
            "        ch[ci] = nc\n"
            "        if nr is not None and pk is not None:\n"
            "            ks.insert(ci, pk); ch.insert(ci + 1, nr)\n"
            "        if len(ks) <= MAX_K:\n"
            "            return (False, tuple(ks), tuple(ch)), None, None\n"
            "        mid = len(ks) // 2\n"
            "        up = ks[mid]\n"
            "        left = (False, tuple(ks[:mid]), tuple(ch[:mid + 1]))\n"
            "        right = (False, tuple(ks[mid + 1:]), tuple(ch[mid + 1:]))\n"
            "        return left, up, right\n"
            "    def get_val(node: Optional[Tuple], k: str) -> Any:\n"
            "        while node is not None:\n"
            "            is_leaf, keys, payload = node\n"
            "            if is_leaf:\n"
            "                i = bisect.bisect_left(keys, k)\n"
            "                return payload[i] if i < len(keys) and keys[i] == k else None\n"
            "            node = payload[bisect.bisect_right(keys, k)]\n"
            "        return None\n"
            "    if not updates:\n"
            "        return [None] * len(queries)\n"
            "    roots: List[Tuple] = []\n"
            "    cur: Optional[Tuple] = (True, (), ())\n"
            "    for k, v in updates:\n"
            "        l, pk, r = ins(cur, k, v)\n"
            "        cur = (False, (pk,), (l, r)) if r is not None else l\n"
            "        roots.append(cur)\n"
            "    return [get_val(roots[v] if 0 <= v < len(roots) else None, k) for v, k in queries]\n"
        ),
    ),
    _mk_os(
        "w3_os_bitmap_extent_allocator",
        "system_design",
        "medium",
        "Filesystem Extent-Bitmap Run Allocator & Fragmentation Index",
        "Manage a block bitmap of `num_blocks: int` free blocks (`True` = free) over `ops`: `('alloc', oid, count)` preferring contiguous runs (`[(start, len)]`, falling back to multiple extents only if contiguous unavailable) and `('free', oid)`, returning `(alloc_extents, fragmentation_ratio)`.",
        "simulate_extent_bitmap",
        "O(blocks) scan per op and O(blocks) space",
        ["os", "filesystem", "extents", "bitmap-allocator"],
        [
            "ext, frag = simulate_extent_bitmap(12, [('alloc', 'a', 4), ('alloc', 'b', 4), ('free', 'a'), ('alloc', 'c', 6), ('free', 'b')]); assert ext[-1] == [(0, 4), (8, 2)] and frag > 0.0",
            "ext, frag = simulate_extent_bitmap(8, [('alloc', 'a', 3), ('alloc', 'b', 3)]); assert ext == [[(0, 3)], [(3, 3)]] and frag == 0.0",
            "ext, frag = simulate_extent_bitmap(4, [('alloc', 'a', 5)]); assert ext == [[]] and frag == 0.0",
            "assert simulate_extent_bitmap(4, []) == ([], 0.0)",
            "ext, frag = simulate_extent_bitmap(6, [('alloc', 'a', 2), ('free', 'a'), ('alloc', 'b', 4)]); assert ext[-1] == [(0, 4)]",
        ],
        (
            "1. Extract contiguous free runs `(start, length)` from the boolean block bitmap.\n"
            "2. Extent contiguity invariant: pick the first contiguous run `len >= count` when available to minimize file extents; if fragmented free total `>= count`, assemble the minimal prefix of free runs totaling `count`!\n"
            "3. Define fragmentation ratio as `round(1.0 - max_free_run / total_free, 4)` when `total_free > 0`.\n"
            "4. Complexity: O(blocks) per operation and O(blocks) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_extent_bitmap(\n"
            "    num_blocks: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[List[Tuple[int, int]]], float]:\n"
            '    """Allocate contiguous-first extents on a block bitmap and report fragmentation."""\n'
            "    free = [True] * max(0, num_blocks)\n"
            "    live: Dict[str, List[Tuple[int, int]]] = {}\n"
            "    out: List[List[Tuple[int, int]]] = []\n"
            "    def runs() -> List[Tuple[int, int]]:\n"
            "        rs: List[Tuple[int, int]] = []\n"
            "        i = 0\n"
            "        while i < len(free):\n"
            "            if free[i]:\n"
            "                j = i\n"
            "                while j < len(free) and free[j]:\n"
            "                    j += 1\n"
            "                rs.append((i, j - i)); i = j\n"
            "            else:\n"
            "                i += 1\n"
            "        return rs\n"
            "    for op in ops:\n"
            "        if op[0] == 'alloc':\n"
            "            _, oid, cnt = op\n"
            "            rs = runs()\n"
            "            if sum(l for _, l in rs) < cnt or cnt <= 0:\n"
            "                out.append([]); continue\n"
            "            exact = [(st, cnt) for st, l in rs if l >= cnt]\n"
            "            chosen = [exact[0]] if exact else []\n"
            "            if not chosen:\n"
            "                need = cnt\n"
            "                for st, l in rs:\n"
            "                    take = min(l, need)\n"
            "                    chosen.append((st, take)); need -= take\n"
            "                    if need == 0:\n"
            "                        break\n"
            "            for st, l in chosen:\n"
            "                for k in range(st, st + l):\n"
            "                    free[k] = False\n"
            "            live[oid] = chosen; out.append(chosen)\n"
            "        elif op[0] == 'free' and op[1] in live:\n"
            "            for st, l in live.pop(op[1]):\n"
            "                for k in range(st, st + l):\n"
            "                    free[k] = True\n"
            "    rs = runs()\n"
            "    tot = sum(l for _, l in rs)\n"
            "    frag = round(1.0 - max(l for _, l in rs) / tot, 4) if tot > 0 else 0.0\n"
            "    return out, frag\n"
        ),
    ),
    _mk_os(
        "w3_os_work_stealing_deque",
        "system_design",
        "medium",
        "Chase-Lev Lock-Free Work-Stealing Deque (`push`/`pop` Bottom, `steal` Top) Trace",
        "Simulate `n_workers` worker Chase-Lev deques where local owners `push`/`pop` LIFO from `bottom` (`stack`) and idle thieves `steal` FIFO from `top` (`deque.popleft()`), returning `(local_ops_outputs, stolen_counts_per_worker)`.",
        "simulate_work_stealing",
        "O(1) per deque op and O(tasks) space",
        ["concurrency", "work-stealing", "chase-lev", "scheduler"],
        [
            "res, stolen = simulate_work_stealing(2, [('push', 0, 't1'), ('push', 0, 't2'), ('steal', 1, 0), ('pop', 0)]); assert res == ['t1', 't2'] and stolen == [0, 1]",
            "res, stolen = simulate_work_stealing(2, [('pop', 0), ('steal', 1, 0)]); assert res == [None, None] and stolen == [0, 0]",
            "assert simulate_work_stealing(2, []) == ([], [0, 0])",
            "res, stolen = simulate_work_stealing(3, [('push', 0, 1), ('push', 0, 2), ('push', 0, 3), ('pop', 0), ('steal', 2, 0)]); assert res == [3, 1]",
            "res, stolen = simulate_work_stealing(1, [('push', 0, 'a'), ('pop', 0), ('pop', 0)]); assert res == ['a', None]",
        ],
        (
            "1. Give each worker `i` a double-ended queue `deques[i]` (`push`/`pop` at right/bottom, `steal` from left/top).\n"
            "2. Locality vs contention invariant: owner LIFO `pop` maximizes hot-cache temporal reuse while remote FIFO `steal` takes the oldest coarse subtree without racing on the bottom pointer!\n"
            "3. Track stolen task counts per thief.\n"
            "4. Complexity: O(1) per operation and O(|tasks|) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Any, Deque, List, Tuple\n\n\n"
            "def simulate_work_stealing(\n"
            "    n_workers: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[Any], List[int]]:\n"
            '    """Simulate Chase-Lev LIFO-local / FIFO-steal work-stealing deques."""\n'
            "    qs: List[Deque[Any]] = [deque() for _ in range(n_workers)]\n"
            "    stolen = [0] * n_workers\n"
            "    out: List[Any] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'push':\n"
            "            _, w, task = op; qs[w].append(task)\n"
            "        elif op[0] == 'pop':\n"
            "            _, w = op\n"
            "            out.append(qs[w].pop() if qs[w] else None)\n"
            "        elif op[0] == 'steal':\n"
            "            _, thief, victim = op\n"
            "            if qs[victim]:\n"
            "                t = qs[victim].popleft()\n"
            "                stolen[thief] += 1; out.append(t)\n"
            "            else:\n"
            "                out.append(None)\n"
            "    return out, stolen\n"
        ),
    ),
    _mk_os(
        "w3_os_io_uring_sq_cq_ring",
        "system_design",
        "medium",
        "Linux `io_uring`-Style Fixed-Capacity Ring Buffer (`SQ`/`CQ`) with Wraparound Masks",
        "Implement a power-of-2 ring buffer (`capacity_pow2`) tracking monotonic unsigned `head` and `tail` counters masked by `cap - 1` (`produce(items)` drops/rejects when `tail - head == cap`, `consume(n)` pops up to `n` items), returning `(enqueued_count, rejected_count, consumed_items)`.",
        "simulate_io_uring_buffer",
        "O(ops) masking index and O(capacity) space",
        ["os", "linux", "io-uring", "ring-buffer"],
        [
            "enq, rej, out = simulate_io_uring_buffer(4, [('push', 10), ('push', 20), ('push', 30), ('push', 40), ('push', 50), ('pop', 2), ('push', 60), ('pop', 5)]); assert enq == 5 and rej == 1 and out == [10, 20, 30, 40, 60]",
            "assert simulate_io_uring_buffer(2, [('pop', 3)]) == (0, 0, [])",
            "assert simulate_io_uring_buffer(4, []) == (0, 0, [])",
            "enq, rej, out = simulate_io_uring_buffer(2, [('push', 1), ('push', 2), ('pop', 1), ('push', 3), ('pop', 2)]); assert out == [1, 2, 3]",
            "assert simulate_io_uring_buffer(1, [('push', 'a'), ('push', 'b'), ('pop', 1)]) == (1, 1, ['a'])",
        ],
        (
            "1. Validate `cap` is a power of 2 and preallocate fixed slot list of length `cap` with `mask = cap - 1`.\n"
            "2. Full-capacity mask invariant: storing unmasked monotonic `head`/`tail` distinguishes full (`tail - head == cap`) from empty (`tail == head`) without sacrificing a sentinel slot!\n"
            "3. Index buffer with `& mask`.\n"
            "4. Complexity: O(1) per element and O(capacity) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def simulate_io_uring_buffer(\n"
            "    cap_pow2: int, ops: List[Tuple[str, Any]]\n"
            ") -> Tuple[int, int, List[Any]]:\n"
            '    """Simulate power-of-2 ring buffer using unmasked head/tail counters."""\n'
            "    if cap_pow2 <= 0 or (cap_pow2 & (cap_pow2 - 1)) != 0:\n"
            "        raise ValueError('capacity must be power of 2')\n"
            "    ring: List[Any] = [None] * cap_pow2\n"
            "    mask = cap_pow2 - 1\n"
            "    head = tail = enq = rej = 0\n"
            "    out: List[Any] = []\n"
            "    for kind, val in ops:\n"
            "        if kind == 'push':\n"
            "            if tail - head == cap_pow2:\n"
            "                rej += 1\n"
            "            else:\n"
            "                ring[tail & mask] = val; tail += 1; enq += 1\n"
            "        elif kind == 'pop':\n"
            "            for _ in range(min(int(val), tail - head)):\n"
            "                out.append(ring[head & mask]); head += 1\n"
            "    return enq, rej, out\n"
        ),
    ),
    _mk_os(
        "w3_os_tinylfu_doorkeeper",
        "system_design",
        "hard",
        "W-TinyLFU Frequency Sketch (`4-bit Count-Min` + `Doorkeeper` + `Halving Reset`)",
        "Implement Caffeine's W-TinyLFU admission filter (`reset_threshold: int`, `width: int`): first-seen keys hit the `doorkeeper` (`1`) before entering the 4-row Count-Min frequency sketch (4-bit saturated at `15`); when total increments hit `reset_threshold`, halve all counters and clear `doorkeeper`, returning `should_admit(cand, victim)` boolean decisions.",
        "simulate_tinylfu_admission",
        "O(1) per admission query and O(width) space",
        ["os", "caffeine", "w-tinylfu", "frequency-sketch"],
        [
            "res = simulate_tinylfu_admission(width=32, reset_threshold=40, stream=['hot']*10 + ['cold']*2, pairs=[('hot', 'cold'), ('cold', 'hot'), ('new', 'hot')]); assert res == [True, False, False]",
            "res = simulate_tinylfu_admission(16, 10, ['a']*15, [('a', 'b')]); assert res == [True]",
            "assert simulate_tinylfu_admission(16, 20, [], [('x', 'y')]) == [False]",
            "res = simulate_tinylfu_admission(32, 8, ['x']*6 + ['y']*4, [('y', 'z')]); assert res == [True]",
            "assert simulate_tinylfu_admission(16, 20, ['a', 'b'], []) == []",
        ],
        (
            "1. Maintain `doorkeeper: set` and 4-row `cms` table of size `width` capped at `15`.\n"
            "2. Doorkeeper + aging invariant: first occurrence only sets `doorkeeper`, avoiding long-tail pollution in the 4-bit sketch; periodic halving `c //= 2` + clearing `doorkeeper` bounds total weight so recently hot keys defeat stale past-hot keys!\n"
            "3. Compare `est(cand) > est(victim)` on pairs.\n"
            "4. Complexity: O(1) per query and O(width) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def simulate_tinylfu_admission(\n"
            "    width: int, reset_threshold: int, stream: List[str], pairs: List[Tuple[str, str]]\n"
            ") -> List[bool]:\n"
            '    """Simulate W-TinyLFU Doorkeeper + 4-bit Count-Min Sketch with periodic halving."""\n'
            "    rows = [[0] * width for _ in range(4)]\n"
            "    door: Set[str] = set()\n"
            "    adds = 0\n"
            "    def idxs(k: str) -> List[int]:\n"
            "        d = hashlib.sha256(k.encode('utf-8')).digest()\n"
            "        return [int.from_bytes(d[i * 4:(i + 1) * 4], 'big') % width for i in range(4)]\n"
            "    def est(k: str) -> int:\n"
            "        val = min(rows[r][c] for r, c in enumerate(idxs(k)))\n"
            "        return val + (1 if k in door else 0)\n"
            "    for k in stream:\n"
            "        if k not in door:\n"
            "            door.add(k)\n"
            "        else:\n"
            "            for r, c in enumerate(idxs(k)):\n"
            "                if rows[r][c] < 15:\n"
            "                    rows[r][c] += 1\n"
            "        adds += 1\n"
            "        if adds >= reset_threshold:\n"
            "            adds >>= 1; door.clear()\n"
            "            for r in range(4):\n"
            "                for c in range(width):\n"
            "                    rows[r][c] >>= 1\n"
            "    return [est(c) > est(v) for c, v in pairs]\n"
        ),
    ),
    _mk_os(
        "w3_os_clock_pro_cache",
        "system_design",
        "hard",
        "Jiang-Zhang `CLOCK-Pro` Adaptive Cold/Hot Page Replacement",
        "Simulate `CLOCK-Pro` (`cap: int`) distinguishing hot pages (`H`) from cold resident (`CR`) and non-resident test (`CN`) pages with adaptive cold target `m_c` (`[1, cap]`), returning `(hits, resident_set_sorted)`.",
        "simulate_clock_pro",
        "O(1) amortized hand advance and O(cap) space",
        ["os", "clock-pro", "page-replacement", "adaptive"],
        [
            "h, res = simulate_clock_pro(4, [1, 2, 1, 2, 3, 4, 5, 6, 1, 2]); assert 1 in res and 2 in res and h >= 4",
            "assert simulate_clock_pro(3, []) == (0, [])",
            "h, res = simulate_clock_pro(2, [5, 5, 5]); assert h == 2 and res == [5]",
            "h, res = simulate_clock_pro(3, [1, 2, 3, 4, 5]); assert len(res) == 3 and h == 0",
            "h, res = simulate_clock_pro(4, [1, 2, 3, 1, 4, 5, 1, 6, 1]); assert h >= 3",
        ],
        (
            "1. Maintain circular ring of resident hot (`H`), resident cold (`CR`), and ghost test cold (`CN`) entries with `in_test` flag and reference bits.\n"
            "2. Adaptive cold-ratio invariant: a reference to a `CN` ghost increases `m_c = min(cap, m_c + 1)` and promotes it to `H` on insertion, while demoting an unreferenced `H` page shrinks `m_c = max(1, m_c - 1)` when cold pages survive eviction!\n"
            "3. Bound total tracked entries cleanly to `<= 2 * cap`.\n"
            "4. Complexity: O(1) amortized per access and O(cap) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def simulate_clock_pro(cap: int, pages: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Simulate CLOCK-Pro adaptive hot/cold page replacement."""\n'
            "    if cap <= 0 or not pages:\n"
            "        return 0, []\n"
            "    ring: Deque[int] = deque()\n"
            "    kind: Dict[int, str] = {}   # 'H', 'CR', 'CN'\n"
            "    ref: Dict[int, bool] = {}\n"
            "    mc = max(1, cap // 2)\n"
            "    hits = 0\n"
            "    def res_cnt() -> int:\n"
            "        return sum(1 for v in kind.values() if v in ('H', 'CR'))\n"
            "    def hot_cnt() -> int:\n"
            "        return sum(1 for v in kind.values() if v == 'H')\n"
            "    def evict_cold() -> None:\n"
            "        nonlocal mc\n"
            "        for _ in range(len(ring) + 1):\n"
            "            p = ring[0]\n"
            "            if kind[p] == 'CR':\n"
            "                ring.popleft()\n"
            "                if ref[p]:\n"
            "                    kind[p] = 'H'; ref[p] = False; ring.append(p)\n"
            "                    mc = max(1, mc - 1)\n"
            "                else:\n"
            "                    kind[p] = 'CN'; ring.append(p); break\n"
            "            elif kind[p] == 'H':\n"
            "                if hot_cnt() > cap - mc:\n"
            "                    ring.popleft()\n"
            "                    if ref[p]:\n"
            "                        ref[p] = False; ring.append(p)\n"
            "                    else:\n"
            "                        kind[p] = 'CR'; ring.append(p)\n"
            "                else:\n"
            "                    ring.rotate(-1)\n"
            "            else:\n"
            "                ring.popleft(); kind.pop(p); ref.pop(p)\n"
            "        while len(ring) > 2 * cap:\n"
            "            g = ring.popleft()\n"
            "            if kind[g] == 'CN':\n"
            "                kind.pop(g); ref.pop(g)\n"
            "            else:\n"
            "                ring.append(g); break\n"
            "    for p in pages:\n"
            "        if p in kind and kind[p] != 'CN':\n"
            "            hits += 1; ref[p] = True\n"
            "        elif p in kind and kind[p] == 'CN':\n"
            "            mc = min(cap, mc + 1)\n"
            "            ring.remove(p); kind.pop(p); ref.pop(p)\n"
            "            if res_cnt() >= cap:\n"
            "                evict_cold()\n"
            "            kind[p] = 'H'; ref[p] = False; ring.append(p)\n"
            "        else:\n"
            "            if res_cnt() >= cap:\n"
            "                evict_cold()\n"
            "            kind[p] = 'CR'; ref[p] = False; ring.append(p)\n"
            "    return hits, sorted(p for p, k in kind.items() if k in ('H', 'CR'))\n"
        ),
    ),
    _mk_os(
        "w3_os_fifo_anomaly_sim",
        "algorithms",
        "easy",
        "Belady's FIFO Anomaly Detector Across Frame Counts",
        "Given a page reference trace `pages: list[int]` and range `[min_f, max_f]`, simulate pure FIFO replacement at each frame count `f` and return `(faults_by_f_dict, anomaly_pairs)` where `(f1, f2)` (`f1 < f2`) exhibits Belady's anomaly `faults[f2] > faults[f1]`!",
        "detect_belady_fifo_anomaly",
        "O((max_f - min_f) * N) and O(max_f) space",
        ["os", "paging", "fifo", "belady-anomaly"],
        [
            "flt, anom = detect_belady_fifo_anomaly([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3, 4); assert flt == {3: 9, 4: 10} and anom == [(3, 4)]",
            "flt, anom = detect_belady_fifo_anomaly([1, 2, 3, 1, 2, 3], 2, 4); assert anom == []",
            "assert detect_belady_fifo_anomaly([], 2, 3) == ({2: 0, 3: 0}, [])",
            "flt, anom = detect_belady_fifo_anomaly([1, 1, 1], 1, 2); assert flt == {1: 1, 2: 1} and anom == []",
            "flt, anom = detect_belady_fifo_anomaly([3, 2, 1, 0, 3, 2, 4, 3, 2, 1, 0, 4], 3, 4); assert (3, 4) in anom",
        ],
        (
            "1. Simulate FIFO eviction per frame capacity `f in range(min_f, max_f + 1)` using `deque` + membership `set`.\n"
            "2. Non-stack property invariant: unlike LRU or MIN, FIFO lacks the inclusion property (`FIFO(f) !<= FIFO(f+1)`), allowing `(f1, f2)` pairs with `f1 < f2` and `faults[f2] > faults[f1]`!\n"
            "3. Record all strictly anomalous `(f1, f2)` pairs.\n"
            "4. Complexity: O(F * N) time and O(F) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def detect_belady_fifo_anomaly(\n"
            "    pages: List[int], min_f: int, max_f: int\n"
            ") -> Tuple[Dict[int, int], List[Tuple[int, int]]]:\n"
            '    """Simulate FIFO page faults over [min_f, max_f] and detect Belady anomalies."""\n'
            "    faults: Dict[int, int] = {}\n"
            "    for f in range(min_f, max_f + 1):\n"
            "        q: Deque[int] = deque()\n"
            "        s: Set[int] = set()\n"
            "        cnt = 0\n"
            "        for p in pages:\n"
            "            if p not in s:\n"
            "                cnt += 1\n"
            "                if len(s) >= f:\n"
            "                    s.remove(q.popleft())\n"
            "                q.append(p); s.add(p)\n"
            "        faults[f] = cnt\n"
            "    anom = [(f1, f2) for f1 in range(min_f, max_f) for f2 in range(f1 + 1, max_f + 1) if faults[f2] > faults[f1]]\n"
            "    return faults, anom\n"
        ),
    ),
    _mk_os(
        "w3_os_segregated_freelist",
        "system_design",
        "medium",
        "Size-Class Segregated Free-List Allocator (jemalloc-Style Rounding & Reuse)",
        "Implement a segregated free-list allocator with fixed geometric size classes `[8, 16, 32, 64, 128, 256]`: `alloc(oid, bytes)` pops from smallest class `>= bytes` (or bumps `brk` if free list empty, returning `-1` if out of `heap_limit`), and `free(oid)` pushes the exact block offset back to its class list, returning `(offsets, free_counts_by_class)`.",
        "simulate_segregated_freelist",
        "O(classes) per op and O(allocations) space",
        ["os", "allocator", "jemalloc", "size-classes"],
        [
            "offs, fc = simulate_segregated_freelist(64, [('alloc', 'a', 5), ('alloc', 'b', 12), ('free', 'a'), ('alloc', 'c', 8)]); assert offs == [0, 8, 0] and fc[8] == 0",
            "offs, fc = simulate_segregated_freelist(20, [('alloc', 'a', 16), ('alloc', 'b', 16)]); assert offs == [0, -1]",
            "assert simulate_segregated_freelist(32, [])[0] == []",
            "offs, fc = simulate_segregated_freelist(32, [('alloc', 'a', 300)]); assert offs == [-1]",
            "offs, fc = simulate_segregated_freelist(64, [('alloc', 'a', 10), ('free', 'a')]); assert fc[16] == 1",
        ],
        (
            "1. Map `bytes` via `bisect_left` onto size class `c in [8, 16, 32, 64, 128, 256]`.\n"
            "2. Zero-coalescing O(1) segregation invariant: freeing an object returns its pointer strictly to class `c`'s LIFO free list so subsequent same-class allocations reuse hot cache lines immediately without splitting or scanning!\n"
            "3. Guard `bytes > 256` or `brk + c > heap_limit` returning `-1`.\n"
            "4. Complexity: O(1) per operation and O(allocations) space."
        ),
        (
            "import bisect\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_segregated_freelist(\n"
            "    heap_limit: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[int], Dict[int, int]]:\n"
            '    """Simulate size-class segregated free-list allocator."""\n'
            "    classes = [8, 16, 32, 64, 128, 256]\n"
            "    freelist: Dict[int, List[int]] = {c: [] for c in classes}\n"
            "    live: Dict[str, Tuple[int, int]] = {}\n"
            "    brk = 0\n"
            "    offs: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'alloc':\n"
            "            _, oid, req = op\n"
            "            ci = bisect.bisect_left(classes, max(1, req))\n"
            "            if ci >= len(classes):\n"
            "                offs.append(-1); continue\n"
            "            cls = classes[ci]\n"
            "            if freelist[cls]:\n"
            "                addr = freelist[cls].pop()\n"
            "            elif brk + cls <= heap_limit:\n"
            "                addr = brk; brk += cls\n"
            "            else:\n"
            "                offs.append(-1); continue\n"
            "            live[oid] = (addr, cls); offs.append(addr)\n"
            "        elif op[0] == 'free' and op[1] in live:\n"
            "            addr, cls = live.pop(op[1])\n"
            "            freelist[cls].append(addr)\n"
            "    return offs, {c: len(freelist[c]) for c in classes}\n"
        ),
    ),
    _mk_os(
        "w3_os_working_set_window",
        "algorithms",
        "easy",
        "Denning Working-Set Model `WS(t, Delta)` Size & Page-Fault Tracker",
        "Compute Denning's Working-Set `W(t, delta) = distinct pages in pages[max(0, t - delta + 1) : t + 1]` at every reference `t`, returning `(ws_sizes, avg_ws_size, fault_count)` where a fault occurs iff `pages[t]` was NOT in `W(t - 1, delta)`.",
        "analyze_working_set",
        "O(N) sliding window frequency map and O(delta) space",
        ["os", "virtual-memory", "working-set", "thrashing"],
        [
            "sz, avg, flt = analyze_working_set([1, 2, 1, 3, 4, 3, 4], 3); assert sz == [1, 2, 2, 3, 3, 2, 2] and flt == 4",
            "assert analyze_working_set([], 3) == ([], 0.0, 0)",
            "sz, avg, flt = analyze_working_set([5, 5, 5, 5], 2); assert sz == [1, 1, 1, 1] and flt == 1",
            "sz, avg, flt = analyze_working_set([1, 2, 3, 1], 2); assert flt == 4 and sz[-1] == 2",
            "sz, avg, flt = analyze_working_set([7], 1); assert sz == [1] and avg == 1.0 and flt == 1",
        ],
        (
            "1. Maintain sliding window `counts: Counter` over the last `delta` references.\n"
            "2. Thrashing detection invariant: check whether `p = pages[t]` has `counts[p] == 0` BEFORE inserting `p` and expiring `pages[t - delta]`, giving both exact faults and `len(counts)` at every step `t` in `O(1)` amortized!\n"
            "3. Guard empty traces cleanly.\n"
            "4. Complexity: O(N) time and O(delta) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List, Tuple\n\n\n"
            "def analyze_working_set(pages: List[int], delta: int) -> Tuple[List[int], float, int]:\n"
            '    """Compute Denning Working-Set sizes W(t, delta) and page faults in O(N)."""\n'
            "    if not pages or delta <= 0:\n"
            "        return [], 0.0, 0\n"
            "    win: Counter[int] = Counter()\n"
            "    sizes: List[int] = []\n"
            "    faults = 0\n"
            "    for t, p in enumerate(pages):\n"
            "        if win[p] == 0:\n"
            "            faults += 1\n"
            "        win[p] += 1\n"
            "        if t >= delta:\n"
            "            old = pages[t - delta]\n"
            "            win[old] -= 1\n"
            "            if win[old] == 0:\n"
            "                del win[old]\n"
            "        sizes.append(len(win))\n"
            "    return sizes, round(sum(sizes) / len(sizes), 4), faults\n"
        ),
    ),
    _mk_os(
        "w3_os_copy_on_write_pages",
        "system_design",
        "medium",
        "POSIX `fork()` Copy-on-Write (`CoW`) Reference-Counted Physical Frame Tracker",
        "Simulate `fork(parent_pid, child_pid)` (sharing physical frames with incremented `refcount`), `write(pid, vpage, new_val)` (copying physical frame iff `refcount > 1`!), and `read(pid, vpage)`, returning `(reads, physical_frames_allocated)`.",
        "simulate_cow_fork_memory",
        "O(V) fork copy and O(1) CoW write fault",
        ["os", "fork", "copy-on-write", "refcounting"],
        [
            "rd, pcnt = simulate_cow_fork_memory({0: 'A', 1: 'B'}, [('fork', 0, 1), ('read', 1, 0), ('write', 1, 0, 'X'), ('read', 0, 0), ('read', 1, 0)]); assert rd == ['A', 'A', 'X'] and pcnt == 3",
            "rd, pcnt = simulate_cow_fork_memory({0: 'A'}, [('fork', 0, 1), ('fork', 1, 2), ('write', 0, 0, 'Z'), ('read', 1, 0), ('read', 2, 0)]); assert rd == ['A', 'A'] and pcnt == 2",
            "assert simulate_cow_fork_memory({}, [('fork', 0, 1)]) == ([], 0)",
            "rd, pcnt = simulate_cow_fork_memory({0: 'A'}, [('write', 0, 0, 'B'), ('read', 0, 0)]); assert rd == ['B'] and pcnt == 1",
            "rd, pcnt = simulate_cow_fork_memory({0: 'A'}, [('fork', 0, 1), ('write', 0, 0, 'P'), ('write', 1, 0, 'Q')]); assert pcnt == 2",
        ],
        (
            "1. Map `pt[pid][vpage] -> phys_frame_id`, `phys_data[fid]`, and `refcnt[fid]`.\n"
            "2. CoW fault invariant: on `write`, if `refcnt[fid] == 1` mutate `phys_data[fid]` in-place (zero allocation!); if `refcnt[fid] > 1`, decrement `refcnt[fid]`, allocate a brand-new `fid2` initialized with `val`, and remap `pt[pid][vpage] = fid2`!\n"
            "3. Thus the last process holding a frame reuses it in-place without extra copy.\n"
            "4. Complexity: O(|pages|) per fork and O(1) per read/write."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_cow_fork_memory(\n"
            "    init_p0: Dict[int, Any], ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[Any], int]:\n"
            '    """Simulate POSIX fork Copy-on-Write reference-counted physical frames."""\n'
            "    pt: Dict[int, Dict[int, int]] = {0: {}}\n"
            "    phys: Dict[int, Any] = {}\n"
            "    ref: Dict[int, int] = {}\n"
            "    nxt_fid = 0\n"
            "    for vp, val in sorted(init_p0.items()):\n"
            "        pt[0][vp] = nxt_fid; phys[nxt_fid] = val; ref[nxt_fid] = 1; nxt_fid += 1\n"
            "    reads: List[Any] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'fork':\n"
            "            _, parent, child = op\n"
            "            pt[child] = dict(pt[parent])\n"
            "            for fid in pt[child].values():\n"
            "                ref[fid] += 1\n"
            "        elif op[0] == 'read':\n"
            "            _, pid, vp = op\n"
            "            reads.append(phys[pt[pid][vp]])\n"
            "        elif op[0] == 'write':\n"
            "            _, pid, vp, val = op\n"
            "            fid = pt[pid].get(vp)\n"
            "            if fid is not None and ref[fid] == 1:\n"
            "                phys[fid] = val\n"
            "            else:\n"
            "                if fid is not None:\n"
            "                    ref[fid] -= 1\n"
            "                pt[pid][vp] = nxt_fid; phys[nxt_fid] = val; ref[nxt_fid] = 1; nxt_fid += 1\n"
            "    return reads, nxt_fid\n"
        ),
    ),
    _mk_os(
        "w3_os_mmap_interval_tree",
        "system_design",
        "medium",
        "Virtual Memory Area (`VMA` / `mmap` & `munmap`) Interval Splitter & Coalescer",
        "Maintain sorted non-overlapping `[start, end, prot]` VMAs over `('mmap', start, end, prot)` (failing overlaps) and `('munmap', start, end)` (splitting partial overlaps `[s, a)` and `[b, e)` cleanly!), merging adjacent identical-`prot` intervals, returning `(mmap_ok_list, final_vmas)`.",
        "simulate_vma_mmap_munmap",
        "O(V) interval split/merge and O(V) space",
        ["os", "linux", "vma", "mmap-munmap"],
        [
            "ok, vmas = simulate_vma_mmap_munmap([('mmap', 0, 100, 'RW'), ('munmap', 20, 40), ('mmap', 20, 40, 'RW')]); assert ok == [True, True] and vmas == [(0, 100, 'RW')]",
            "ok, vmas = simulate_vma_mmap_munmap([('mmap', 0, 50, 'RX'), ('mmap', 40, 60, 'RW')]); assert ok == [True, False] and vmas == [(0, 50, 'RX')]",
            "ok, vmas = simulate_vma_mmap_munmap([('mmap', 10, 50, 'R'), ('munmap', 20, 30)]); assert vmas == [(10, 20, 'R'), (30, 50, 'R')]",
            "assert simulate_vma_mmap_munmap([]) == ([], [])",
            "ok, vmas = simulate_vma_mmap_munmap([('mmap', 0, 20, 'R'), ('mmap', 20, 40, 'RW')]); assert vmas == [(0, 20, 'R'), (20, 40, 'RW')]",
        ],
        (
            "1. Keep `vmas` sorted by `start` with strict non-overlap `[s, e)`.\n"
            "2. Partial-unmap + protection-merge invariant: `munmap(us, ue)` replaces each overlapping `[s, e, p]` with left `[s, us, p]` (if `s < us`) and right `[ue, e, p]` (if `ue < e`), while post-pass merging contiguous `[a, b, p] + [b, c, p]` sharing identical `prot`!\n"
            "3. Reject invalid/overlapping `mmap` requests without altering state.\n"
            "4. Complexity: O(|VMA|) per operation and O(|VMA|) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def simulate_vma_mmap_munmap(\n"
            "    ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[bool], List[Tuple[int, int, str]]]:\n"
            '    """Simulate sorted Linux-style VMA mmap/munmap with interval split and merge."""\n'
            "    vmas: List[Tuple[int, int, str]] = []\n"
            "    oks: List[bool] = []\n"
            "    def normalize(items: List[Tuple[int, int, str]]) -> List[Tuple[int, int, str]]:\n"
            "        items.sort()\n"
            "        merged: List[Tuple[int, int, str]] = []\n"
            "        for s, e, p in items:\n"
            "            if merged and merged[-1][1] == s and merged[-1][2] == p:\n"
            "                ps, _, pp = merged[-1]; merged[-1] = (ps, e, pp)\n"
            "            else:\n"
            "                merged.append((s, e, p))\n"
            "        return merged\n"
            "    for op in ops:\n"
            "        if op[0] == 'mmap':\n"
            "            _, s, e, p = op\n"
            "            if s >= e or any(not (e <= vs or s >= ve) for vs, ve, _ in vmas):\n"
            "                oks.append(False)\n"
            "            else:\n"
            "                vmas = normalize(vmas + [(s, e, p)]); oks.append(True)\n"
            "        elif op[0] == 'munmap':\n"
            "            _, us, ue = op\n"
            "            nxt: List[Tuple[int, int, str]] = []\n"
            "            for vs, ve, p in vmas:\n"
            "                if ue <= vs or us >= ve:\n"
            "                    nxt.append((vs, ve, p))\n"
            "                else:\n"
            "                    if vs < us:\n"
            "                        nxt.append((vs, us, p))\n"
            "                    if ue < ve:\n"
            "                        nxt.append((ue, ve, p))\n"
            "            vmas = normalize(nxt)\n"
            "    return oks, vmas\n"
        ),
    ),
    _mk_os(
        "w3_os_paxos_acceptor_proposer",
        "system_design",
        "hard",
        "Single-Decree Synod `Paxos` Proposer-Acceptor Safety Simulator",
        "Simulate Single-Decree Paxos messages across `n_acceptors`: `('prepare', pid, n)`, `('propose', pid, n, val)` against a quorum `(n_acceptors // 2) + 1`, honoring Phase-1 promise (`n > min_prop`) and Phase-2 value constraint (MUST pick highest `accepted_n` value returned in promises!), returning `(chosen_values_list)`.",
        "simulate_paxos_round",
        "O(M * A) message trace and O(A) acceptor state",
        ["distributed", "paxos", "consensus", "phase1-phase2"],
        [
            "res = simulate_paxos_round(3, [('prepare', 'p1', 1), ('propose', 'p1', 1, 'X'), ('prepare', 'p2', 2), ('propose', 'p2', 2, 'Y')]); assert res == [(1, 'X'), (2, 'X')]",
            "res = simulate_paxos_round(3, [('prepare', 'p1', 1), ('prepare', 'p2', 2), ('propose', 'p1', 1, 'X'), ('propose', 'p2', 2, 'Y')]); assert res == [None, (2, 'Y')]",
            "assert simulate_paxos_round(3, []) == []",
            "res = simulate_paxos_round(5, [('prepare', 'p1', 1), ('propose', 'p1', 1, 'V')]); assert res == [(1, 'V')]",
            "res = simulate_paxos_round(3, [('propose', 'p1', 1, 'NO_PREP')]); assert res == [None]",
        ],
        (
            "1. Track each acceptor `i`'s state `(promised_n, accepted_n, accepted_val)`.\n"
            "2. Paxos safety invariant: on `'prepare'`, each acceptor updates `promised_n = max(promised_n, n)` if `n > promised_n` and replies `(accepted_n, accepted_val)`; on `'propose'`, proposer MUST adopt the value paired with the maximum `accepted_n` from its prepare quorum (falling back to own `val` only if all `accepted_n == -1`), and acceptors accept iff `n >= promised_n`!\n"
            "3. Record `(n, final_val)` when a majority quorum accepts Phase 2.\n"
            "4. Complexity: O(|ops| * |acceptors|) time and O(|acceptors|) space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def simulate_paxos_round(\n"
            "    n_acceptors: int, ops: List[Tuple[Any, ...]]\n"
            ") -> List[Optional[Tuple[int, Any]]]:\n"
            '    """Simulate Single-Decree Paxos Phase-1 Prepare and Phase-2 Accept safety."""\n'
            "    quorum = n_acceptors // 2 + 1\n"
            "    acc = [[-1, -1, None] for _ in range(n_acceptors)]  # min_n, acc_n, acc_v\n"
            "    promises: Dict[Tuple[str, int], List[Tuple[int, Any]]] = {}\n"
            "    out: List[Optional[Tuple[int, Any]]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'prepare':\n"
            "            _, pid, n = op\n"
            "            reps: List[Tuple[int, Any]] = []\n"
            "            for a in acc:\n"
            "                if n > a[0]:\n"
            "                    a[0] = n\n"
            "                    reps.append((a[1], a[2]))\n"
            "            promises[(pid, n)] = reps\n"
            "        elif op[0] == 'propose':\n"
            "            _, pid, n, own_v = op\n"
            "            reps = promises.get((pid, n), [])\n"
            "            if len(reps) < quorum:\n"
            "                out.append(None); continue\n"
            "            hi_n, hi_v = -1, own_v\n"
            "            for an, av in reps:\n"
            "                if an > hi_n:\n"
            "                    hi_n, hi_v = an, av\n"
            "            ack = 0\n"
            "            for a in acc:\n"
            "                if n >= a[0]:\n"
            "                    a[0] = n; a[1] = n; a[2] = hi_v; ack += 1\n"
            "            out.append((n, hi_v) if ack >= quorum else None)\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_gang_coschedule_sim",
        "algorithms",
        "medium",
        "Ousterhout Matrix Co-Scheduling (`Gang` All-or-Nothing) Simulator",
        "Simulate Ousterhout gang scheduling on `num_cpus: int` cores (`jobs: list[tuple[gid, threads_needed, duration]]`) with strict all-or-nothing gang constraint and smallest-waiting-first backfill, returning `(total_makespan, utilization_ratio)`.",
        "simulate_gang_coscheduling",
        "O(J * log J) event simulation and O(J) space",
        ["os", "hpc", "gang-scheduling", "coscheduling"],
        [
            "mk, util = simulate_gang_coscheduling(4, [('g1', 3, 4), ('g2', 2, 3), ('g3', 1, 2)]); assert mk == 7 and util > 0.7",
            "assert simulate_gang_coscheduling(4, []) == (0, 0.0)",
            "mk, util = simulate_gang_coscheduling(4, [('a', 2, 5), ('b', 2, 5)]); assert mk == 5 and util == 1.0",
            "mk, util = simulate_gang_coscheduling(2, [('too_big', 3, 5), ('ok', 2, 4)]); assert mk == 4",
            "mk, util = simulate_gang_coscheduling(4, [('g1', 4, 3), ('g2', 4, 2)]); assert mk == 5 and util == 1.0",
        ],
        (
            "1. Filter out jobs exceeding `num_cpus`, maintaining `free_cores` and min-heap of active `(end_time, cores, gid)`.\n"
            "2. All-or-nothing co-scheduling invariant: launch any queued gang whose `threads_needed <= free_cores` simultaneously across dedicated cores, advancing clock to the earliest completion event whenever no pending gang fits!\n"
            "3. Compute utilization `sum(threads * duration) / (makespan * num_cpus)`.\n"
            "4. Complexity: O(J^2) or O(J log J) time and O(J) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_gang_coscheduling(\n"
            "    num_cpus: int, jobs: List[Tuple[str, int, int]]\n"
            ") -> Tuple[int, float]:\n"
            '    """Simulate Ousterhout all-or-nothing gang scheduling across num_cpus."""\n'
            "    q = [(gid, th, dur) for gid, th, dur in jobs if 0 < th <= num_cpus and dur > 0]\n"
            "    if not q:\n"
            "        return 0, 0.0\n"
            "    free = num_cpus\n"
            "    running: List[Tuple[int, int]] = []\n"
            "    t = busy_core_ticks = 0\n"
            "    while q or running:\n"
            "        progressed = True\n"
            "        while progressed:\n"
            "            progressed = False\n"
            "            for i, (gid, th, dur) in enumerate(q):\n"
            "                if th <= free:\n"
            "                    free -= th; busy_core_ticks += th * dur\n"
            "                    heapq.heappush(running, (t + dur, th))\n"
            "                    q.pop(i); progressed = True; break\n"
            "        if running:\n"
            "            nxt_t, th = heapq.heappop(running)\n"
            "            t = max(t, nxt_t); free += th\n"
            "            while running and running[0][0] == t:\n"
            "                _, th2 = heapq.heappop(running); free += th2\n"
            "    return t, round(busy_core_ticks / (t * num_cpus), 4) if t > 0 else 0.0\n"
        ),
    ),
    _mk_os(
        "w3_os_lottery_ticket_sched",
        "algorithms",
        "easy",
        "Deterministic Seeded Waldspurger Lottery Ticket Scheduler",
        "Implement deterministic seeded lottery scheduling over `tasks: list[tuple[pid, tickets]]` for `rounds: int` using `random.Random(seed)` (`pick = randint(0, total_tickets - 1)` cumulative scan), returning `dict[pid, wins]`.",
        "simulate_lottery_scheduler",
        "O(rounds * N) cumulative draw and O(N) space",
        ["os", "lottery-scheduling", "probabilistic", "proportional-share"],
        [
            "w = simulate_lottery_scheduler([('A', 90), ('B', 10)], 500, seed=42); assert w['A'] > 410 and sum(w.values()) == 500",
            "assert simulate_lottery_scheduler([], 10, seed=1) == {}",
            "assert simulate_lottery_scheduler([('only', 5)], 7, seed=9) == {'only': 7}",
            "assert simulate_lottery_scheduler([('a', 5), ('b', 5)], 0, seed=1) == {'a': 0, 'b': 0}",
            "assert simulate_lottery_scheduler([('a', 10), ('b', 0)], 20, seed=3) == {'a': 20, 'b': 0}",
        ],
        (
            "1. Precompute `total = sum(max(0, tk) for _, tk in tasks)`.\n"
            "2. Cumulative ticket invariant: pick `r = rng.randrange(total)` and select the first task where cumulative `acc > r`, awarding each process exact expected share `tickets_i / total` in `O(1)` memory!\n"
            "3. Guard `total == 0` or `rounds <= 0`.\n"
            "4. Complexity: O(rounds * N) time and O(N) space."
        ),
        (
            "import random\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_lottery_scheduler(\n"
            "    tasks: List[Tuple[str, int]], rounds: int, seed: int = 42\n"
            ") -> Dict[str, int]:\n"
            '    """Simulate Waldspurger randomized lottery scheduling deterministically by seed."""\n'
            "    if not tasks:\n"
            "        return {}\n"
            "    wins = {pid: 0 for pid, _ in tasks}\n"
            "    tot = sum(max(0, tk) for _, tk in tasks)\n"
            "    if tot <= 0 or rounds <= 0:\n"
            "        return wins\n"
            "    rng = random.Random(seed)\n"
            "    for _ in range(rounds):\n"
            "        draw = rng.randrange(tot)\n"
            "        acc = 0\n"
            "        for pid, tk in tasks:\n"
            "            if tk > 0:\n"
            "                acc += tk\n"
            "                if acc > draw:\n"
            "                    wins[pid] += 1; break\n"
            "    return wins\n"
        ),
    ),
    _mk_os(
        "w3_os_cpu_affinity_load_balance",
        "system_design",
        "medium",
        "NUMA-Aware Least-Loaded CPU Runqueue Balancer with Affinity Bonus",
        "Given `core_loads: list[int]` across `num_cores`, `numa_node_of_core: list[int]`, and tasks `[(tid, cost, home_numa)]`, place each task onto the core minimizing `effective_load = core_loads[c] + (0 if numa[c] == home_numa else remote_penalty)` (tie-break lowest core index), returning `(placements, final_core_loads)`.",
        "place_tasks_numa_aware",
        "O(T * C) greedy NUMA placement and O(C) space",
        ["os", "numa", "load-balancer", "cpu-affinity"],
        [
            "pl, loads = place_tasks_numa_aware([10, 0, 5, 5], [0, 0, 1, 1], [('t1', 4, 1), ('t2', 6, 0)], remote_penalty=6); assert pl == [2, 1] and loads == [10, 6, 9, 5]",
            "assert place_tasks_numa_aware([0, 0], [0, 1], [], 5) == ([], [0, 0])",
            "pl, loads = place_tasks_numa_aware([20, 0], [0, 1], [('t', 5, 0)], remote_penalty=4); assert pl == [1]",
            "assert place_tasks_numa_aware([], [], [('t', 1, 0)], 2) == ([], [])",
            "pl, loads = place_tasks_numa_aware([0, 0, 0], [0, 0, 0], [('a', 3, 0), ('b', 3, 0), ('c', 3, 0)], 5); assert pl == [0, 1, 2]",
        ],
        (
            "1. Copy `core_loads` and track per-task placement.\n"
            "2. NUMA locality trade-off invariant: penalize cross-socket migration by adding `remote_penalty` ONLY during core selection (`score(c) = loads[c] + penalty`), keeping local cache affinity until remote imbalance strictly exceeds `remote_penalty`!\n"
            "3. Update `loads[best_c] += cost` (pure CPU load).\n"
            "4. Complexity: O(|tasks| * |cores|) time and O(|cores|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def place_tasks_numa_aware(\n"
            "    core_loads: List[int],\n"
            "    numa_node_of_core: List[int],\n"
            "    tasks: List[Tuple[str, int, int]],\n"
            "    remote_penalty: int = 5,\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Assign tasks to least-loaded cores respecting NUMA remote penalty."""\n'
            "    if not core_loads:\n"
            "        return [], []\n"
            "    loads = list(core_loads)\n"
            "    pl: List[int] = []\n"
            "    for _, cost, home in tasks:\n"
            "        best_c = min(\n"
            "            range(len(loads)),\n"
            "            key=lambda c: (loads[c] + (0 if numa_node_of_core[c] == home else remote_penalty), c),\n"
            "        )\n"
            "        loads[best_c] += cost\n"
            "        pl.append(best_c)\n"
            "    return pl, loads\n"
        ),
    ),
    _mk_os(
        "w3_os_extent_coalesce_lba",
        "algorithms",
        "easy",
        "NVMe/SSD Sequential LBA Extent Coalescer & Trim Gap Merger",
        "Given unaligned SSD write/trim I/O chunks `[(lba_start, sector_count)]`, sort and merge overlapping or strictly adjacent extents (`next_start <= cur_end`) into maximal contiguous multi-sector NVMe commands, returning `[(start, total_sectors)]`.",
        "coalesce_lba_extents",
        "O(E log E) sweep and O(E) space",
        ["storage", "nvme", "lba-coalescing", "intervals"],
        [
            "assert coalesce_lba_extents([(10, 4), (0, 5), (5, 3), (12, 6)]) == [(0, 8), (10, 8)]",
            "assert coalesce_lba_extents([]) == []",
            "assert coalesce_lba_extents([(4, 0), (4, 2)]) == [(4, 2)]",
            "assert coalesce_lba_extents([(100, 1), (101, 1), (102, 2)]) == [(100, 4)]",
            "assert coalesce_lba_extents([(5, 10), (7, 2)]) == [(5, 10)]",
        ],
        (
            "1. Filter zero/negative sector counts and convert `(start, count)` to half-open `[start, start + count)` sorted by `(start, end)`.\n"
            "2. Adjacency merge invariant: `[s1, e1)` and `[s2, e2)` coalesce into one sequential NVMe command whenever `s2 <= e1`, expanding `e1 = max(e1, e2)`!\n"
            "3. Emit `[(s, e - s)]`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def coalesce_lba_extents(extents: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Sort and coalesce adjacent or overlapping LBA [start, count) extents."""\n'
            "    segs = sorted((s, s + cnt) for s, cnt in extents if cnt > 0)\n"
            "    if not segs:\n"
            "        return []\n"
            "    out: List[List[int]] = [[segs[0][0], segs[0][1]]]\n"
            "    for s, e in segs[1:]:\n"
            "        if s <= out[-1][1]:\n"
            "            if e > out[-1][1]:\n"
            "                out[-1][1] = e\n"
            "        else:\n"
            "            out.append([s, e])\n"
            "    return [(s, e - s) for s, e in out]\n"
        ),
    ),
    _mk_os(
        "w3_os_bloom_sstable_lookup",
        "system_design",
        "medium",
        "Multi-Level LSM Point-Lookup Planner with Per-SSTable Key-Range & Bloom Pruning",
        "Given SSTables `[(sst_id, min_key, max_key, keys_present)]` (where a simulated 2-hash Bloom bitset of `bits=64` filters keys inside `[min_key, max_key]`) and query keys `queries: list[str]`, return `(found_map, disk_reads_count)` avoiding disk reads on range misses and Bloom negative hits!",
        "query_sstable_with_bloom",
        "O(Q * T) Bloom filter probe and O(T * K) space",
        ["database", "lsm-tree", "bloom-filter", "sstable"],
        [
            "res, io = query_sstable_with_bloom([('s0', 'a', 'd', {'b', 'c'}), ('s1', 'm', 'z', {'p'})], ['b', 'z', 'x', 'p']); assert res == {'b': 's0', 'z': None, 'x': None, 'p': 's1'} and io <= 3",
            "res, io = query_sstable_with_bloom([('s0', 'a', 'c', {'a'})], ['m', 'n', 'o']); assert res == {'m': None, 'n': None, 'o': None} and io == 0",
            "assert query_sstable_with_bloom([], ['k']) == ({'k': None}, 0)",
            "res, io = query_sstable_with_bloom([('s0', 'a', 'z', {'k'}), ('s1', 'a', 'z', {'k'})], ['k']); assert res['k'] == 's0' and io == 1",
            "assert query_sstable_with_bloom([('s0', 'a', 'z', {'a'})], []) == ({}, 0)",
        ],
        (
            "1. Prebuild a `64`-bit integer Bloom mask per SSTable using two SHA-256 bit probes.\n"
            "2. Two-tier pruning invariant: skip SSTable immediately (`0` I/O) if `q < min_key or q > max_key` OR either Bloom bit is `0`; only read SSTable `keys_present` (incrementing `disk_reads_count`) on Bloom positive match, stopping at the newest hit!\n"
            "3. Zero false negatives guaranteed.\n"
            "4. Complexity: O(|queries| * |tables|) time and O(|tables|) space."
        ),
        (
            "import hashlib\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def query_sstable_with_bloom(\n"
            "    sstables: List[Tuple[str, str, str, Set[str]]], queries: List[str]\n"
            ") -> Tuple[Dict[str, Optional[str]], int]:\n"
            '    """Lookup keys across SSTables using [min,max] range + 64-bit Bloom pruning."""\n'
            "    def bloom_bits(k: str) -> int:\n"
            "        d = hashlib.sha256(k.encode('utf-8')).digest()\n"
            "        return (1 << (d[0] & 63)) | (1 << (d[1] & 63))\n"
            "    built = []\n"
            "    for sid, mn, mx, ks in sstables:\n"
            "        mask = 0\n"
            "        for k in ks:\n"
            "            mask |= bloom_bits(k)\n"
            "        built.append((sid, mn, mx, ks, mask))\n"
            "    res: Dict[str, Optional[str]] = {}\n"
            "    disk_reads = 0\n"
            "    for q in queries:\n"
            "        qb = bloom_bits(q)\n"
            "        found: Optional[str] = None\n"
            "        for sid, mn, mx, ks, mask in built:\n"
            "            if q < mn or q > mx or (mask & qb) != qb:\n"
            "                continue\n"
            "            disk_reads += 1\n"
            "            if q in ks:\n"
            "                found = sid; break\n"
            "        res[q] = found\n"
            "    return res, disk_reads\n"
        ),
    ),
    _mk_os(
        "w3_os_arena_bump_watermark",
        "system_design",
        "easy",
        "Aligned Arena Bump Allocator with Watermark Save & Bulk Rewind",
        "Implement a bump arena of `capacity` bytes supporting `('alloc', bytes, align)` (aligning pointer up to power-of-2 `align` via `(ptr + align - 1) & ~(align - 1)`), `('mark',)` returning saved watermark offset, and `('rewind', mark)` resetting pointer in O(1), returning `(alloc_offsets, final_used_bytes)`.",
        "simulate_arena_allocator",
        "O(1) per alloc/rewind and O(1) space",
        ["os", "memory", "arena-allocator", "alignment"],
        [
            "offs, used = simulate_arena_allocator(64, [('alloc', 5, 1), ('mark',), ('alloc', 3, 8), ('alloc', 10, 4), ('rewind', 5)]); assert offs == [0, 8, 12] and used == 5",
            "offs, used = simulate_arena_allocator(16, [('alloc', 10, 1), ('alloc', 8, 8)]); assert offs == [0, -1] and used == 10",
            "assert simulate_arena_allocator(32, []) == ([], 0)",
            "offs, used = simulate_arena_allocator(32, [('alloc', 1, 16), ('alloc', 1, 16)]); assert offs == [0, 16] and used == 17",
            "offs, used = simulate_arena_allocator(16, [('alloc', 0, 8)]); assert offs == [-1] and used == 0",
        ],
        (
            "1. Maintain bump cursor `ptr = 0`.\n"
            "2. Bitwise alignment invariant: `aligned = (ptr + align - 1) & ~(align - 1)` rounds up in 2 instructions; only advance `ptr = aligned + size` if `<= capacity`, else emit `-1` leaving `ptr` unchanged!\n"
            "3. Watermark rewind restores `ptr = min(ptr, mark)` in O(1).\n"
            "4. Complexity: O(ops) time and O(1) extra space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def simulate_arena_allocator(\n"
            "    capacity: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Simulate aligned bump arena with O(1) watermark rewind."""\n'
            "    ptr = 0\n"
            "    offs: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'alloc':\n"
            "            _, sz, align = op\n"
            "            if sz <= 0 or align <= 0 or (align & (align - 1)) != 0:\n"
            "                offs.append(-1); continue\n"
            "            aligned = (ptr + align - 1) & ~(align - 1)\n"
            "            if aligned + sz > capacity:\n"
            "                offs.append(-1)\n"
            "            else:\n"
            "                offs.append(aligned); ptr = aligned + sz\n"
            "        elif op[0] == 'rewind':\n"
            "            ptr = max(0, min(ptr, int(op[1])))\n"
            "    return offs, ptr\n"
        ),
    ),
    _mk_os(
        "w3_os_semaphore_barrier_trace",
        "algorithms",
        "medium",
        "Deterministic Mutex/Condvar Barrier & Bounded Producer-Consumer Step Checker",
        "Given `capacity: int` bounded ring queue and interleaving steps `('prod', tid, item)` / `('cons', tid)` across threads, block impossible steps onto per-role wait queues and wake one waiter FIFO whenever space or an item becomes available, returning `(consumed_items, deadlock_waiters)`.",
        "simulate_bounded_mpmc_queue",
        "O(steps) FIFO wakeup and O(capacity + waiters) space",
        ["os", "concurrency", "producer-consumer", "condition-variable"],
        [
            "cons, dl = simulate_bounded_mpmc_queue(1, [('cons', 'c1'), ('prod', 'p1', 'x'), ('prod', 'p2', 'y'), ('cons', 'c2')]); assert cons == ['x', 'y'] and dl == []",
            "cons, dl = simulate_bounded_mpmc_queue(1, [('prod', 'p1', 1), ('prod', 'p2', 2)]); assert cons == [] and dl == ['p2']",
            "assert simulate_bounded_mpmc_queue(2, []) == ([], [])",
            "cons, dl = simulate_bounded_mpmc_queue(2, [('prod', 'p1', 10), ('prod', 'p2', 20), ('cons', 'c1')]); assert cons == [10] and dl == []",
            "cons, dl = simulate_bounded_mpmc_queue(1, [('cons', 'c1')]); assert cons == [] and dl == ['c1']",
        ],
        (
            "1. Maintain bounded buffer `buf`, blocked `prod_wait` FIFO (`(tid, item)`), and blocked `cons_wait` FIFO (`tid`).\n"
            "2. Signal-wake invariant: every successful `produce` drains one waiting consumer immediately if `cons_wait` is non-empty; every successful `consume` wakes one waiting producer immediately if `prod_wait` is non-empty!\n"
            "3. Report any remaining blocked thread IDs sorted as `deadlock_waiters`.\n"
            "4. Complexity: O(|ops|) time and O(capacity + |waiters|) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Any, Deque, List, Tuple\n\n\n"
            "def simulate_bounded_mpmc_queue(\n"
            "    capacity: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[Any], List[str]]:\n"
            '    """Simulate bounded producer/consumer queue with FIFO waiter wakeups."""\n'
            "    buf: Deque[Any] = deque()\n"
            "    pw: Deque[Tuple[str, Any]] = deque()\n"
            "    cw: Deque[str] = deque()\n"
            "    cons: List[Any] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'prod':\n"
            "            _, tid, item = op\n"
            "            if cw:\n"
            "                cw.popleft(); cons.append(item)\n"
            "            elif len(buf) < capacity:\n"
            "                buf.append(item)\n"
            "            else:\n"
            "                pw.append((tid, item))\n"
            "        elif op[0] == 'cons':\n"
            "            if buf:\n"
            "                cons.append(buf.popleft())\n"
            "                if pw and len(buf) < capacity:\n"
            "                    _, it = pw.popleft(); buf.append(it)\n"
            "            elif pw:\n"
            "                _, it = pw.popleft(); cons.append(it)\n"
            "            else:\n"
            "                cw.append(op[1])\n"
            "    rem = sorted([tid for tid, _ in pw] + list(cw))\n"
            "    return cons, rem\n"
        ),
    ),
    _mk_os(
        "w3_os_spinlock_backoff_sim",
        "system_design",
        "easy",
        "TTAS Exponential Backoff Spinlock Contention Latency Estimator",
        "Simulate `n_cores` threads contending simultaneously for a TTAS lock with `hold_ticks` critical section and capped exponential backoff `[min_bk, max_bk]` (doubled on failed CAS, deterministic `seed` uniform jitter), returning `(total_ticks, total_cas_retries)`.",
        "simulate_ttas_backoff_lock",
        "O(cores * rounds) discrete contention trace",
        ["os", "concurrency", "spinlock", "ttas-backoff"],
        [
            "t, retries = simulate_ttas_backoff_lock(4, 2, 1, 16, seed=42); assert t >= 8 and retries >= 0",
            "assert simulate_ttas_backoff_lock(1, 5, 1, 8, seed=1) == (5, 0)",
            "assert simulate_ttas_backoff_lock(0, 5, 1, 8, seed=1) == (0, 0)",
            "t1, r1 = simulate_ttas_backoff_lock(8, 2, 1, 1, seed=7); t2, r2 = simulate_ttas_backoff_lock(8, 2, 2, 32, seed=7); assert r2 <= r1",
            "t, r = simulate_ttas_backoff_lock(2, 3, 1, 4, seed=5); assert t >= 6",
        ],
        (
            "1. Track each core's `next_probe_tick`, `backoff_limit`, and completion state while `lock_free_at` records when the current holder exits.\n"
            "2. TTAS backoff invariant: cores read-wait while lock busy without issuing CAS; on contention collision at unlock, winner holds `[t, t + hold_ticks)` while losers back off `rng.randint(1, limit)` ticks and double `limit = min(max_bk, limit * 2)`!\n"
            "3. Guard `n_cores <= 0` cleanly.\n"
            "4. Complexity: O(N^2) worst-case discrete event steps and O(N) space."
        ),
        (
            "import random\n"
            "from typing import Tuple\n\n\n"
            "def simulate_ttas_backoff_lock(\n"
            "    n_cores: int, hold_ticks: int, min_bk: int, max_bk: int, seed: int = 42\n"
            ") -> Tuple[int, int]:\n"
            '    """Simulate TTAS exponential-backoff spinlock acquisition across n_cores."""\n'
            "    if n_cores <= 0:\n"
            "        return 0, 0\n"
            "    rng = random.Random(seed)\n"
            "    done = [False] * n_cores\n"
            "    probe = [0] * n_cores\n"
            "    limit = [min_bk] * n_cores\n"
            "    lock_free_at = 0\n"
            "    retries = 0\n"
            "    while not all(done):\n"
            "        ready = [i for i in range(n_cores) if not done[i]]\n"
            "        t = max(lock_free_at, min(probe[i] for i in ready))\n"
            "        contenders = [i for i in ready if probe[i] <= t]\n"
            "        winner = contenders[0]\n"
            "        done[winner] = True\n"
            "        lock_free_at = t + hold_ticks\n"
            "        for loser in contenders[1:]:\n"
            "            retries += 1\n"
            "            probe[loser] = t + rng.randint(1, max(1, limit[loser]))\n"
            "            limit[loser] = min(max_bk, limit[loser] * 2)\n"
            "    return lock_free_at, retries\n"
        ),
    ),
    _mk_os(
        "w3_os_write_cache_writeback_coalesce",
        "system_design",
        "medium",
        "Dirty Page Cache Writeback Coalescer & Watermark Flusher",
        "Simulate a dirty page cache (`max_dirty: int`) receiving `('write', page_id, dirty_val)`: multiple writes to an already-dirty page overwrite in-place WITHOUT consuming an extra dirty slot! When dirty pages reach `max_dirty`, flush the oldest `flush_batch` pages to disk, returning `(disk_flushes, final_dirty_map)`.",
        "simulate_writeback_dirty_cache",
        "O(W) OrderedDict tracking and O(max_dirty) space",
        ["os", "page-cache", "writeback", "dirty-pages"],
        [
            "fl, d = simulate_writeback_dirty_cache(3, 2, [('write', 1, 'a'), ('write', 1, 'b'), ('write', 2, 'c'), ('write', 3, 'd')]); assert fl == [(1, 'b'), (2, 'c')] and d == {3: 'd'}",
            "assert simulate_writeback_dirty_cache(2, 1, []) == ([], {})",
            "fl, d = simulate_writeback_dirty_cache(2, 2, [('write', 5, 'x'), ('write', 5, 'y')]); assert fl == [] and d == {5: 'y'}",
            "fl, d = simulate_writeback_dirty_cache(2, 1, [('write', 1, 1), ('write', 2, 2), ('write', 3, 3)]); assert fl == [(1, 1), (2, 2)] and d == {3: 3}",
            "fl, d = simulate_writeback_dirty_cache(3, 1, [('write', 1, 'a')]); assert fl == [] and d == {1: 'a'}",
        ],
        (
            "1. Store dirty pages in `OrderedDict[page_id, val]` preserving first-dirtied order.\n"
            "2. Write-absorbing invariant: overwriting an already-dirty page updates its value without adding a duplicate writeback I/O; flushing `flush_batch` oldest pages whenever `len(dirty) >= max_dirty` bounds memory while preserving temporal write absorption!\n"
            "3. Handle `max_dirty <= 0` safely.\n"
            "4. Complexity: O(|ops|) time and O(max_dirty) space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_writeback_dirty_cache(\n"
            "    max_dirty: int, flush_batch: int, ops: List[Tuple[str, int, Any]]\n"
            ") -> Tuple[List[Tuple[int, Any]], Dict[int, Any]]:\n"
            '    """Simulate write-absorbing dirty page cache with FIFO batch writeback."""\n'
            "    dirty: OrderedDict[int, Any] = OrderedDict()\n"
            "    flushes: List[Tuple[int, Any]] = []\n"
            "    for _, pid, val in ops:\n"
            "        dirty[pid] = val\n"
            "        if max_dirty > 0 and len(dirty) >= max_dirty:\n"
            "            for _ in range(min(flush_batch, len(dirty))):\n"
            "                flushes.append(dirty.popitem(last=False))\n"
            "    return flushes, dict(dirty)\n"
        ),
    ),
    _mk_os(
        "w3_os_ephemeral_port_allocator",
        "system_design",
        "easy",
        "TIME_WAIT-Aware Ephemeral TCP Port Allocator (`[lo, hi]` Rotating Cursor)",
        "Implement a rotating ephemeral port allocator over `[lo, hi]` supporting `('alloc', now_ts)` (skipping in-use ports and ports still in `TIME_WAIT` until `free_ts + tw_duration <= now_ts`) and `('release', port, now_ts)`, returning `(allocated_ports_or_minus1, active_count)`.",
        "simulate_ephemeral_port_pool",
        "O(hi - lo) worst scan per alloc and O(ports) space",
        ["os", "tcp", "ephemeral-ports", "time-wait"],
        [
            "ports, act = simulate_ephemeral_port_pool(1000, 1002, 10, [('alloc', 0), ('release', 1000, 1), ('alloc', 2), ('alloc', 3), ('alloc', 11)]); assert ports == [1000, 1001, 1002, 1000] and act == 3",
            "ports, act = simulate_ephemeral_port_pool(5000, 5000, 5, [('alloc', 0), ('alloc', 1)]); assert ports == [5000, -1]",
            "assert simulate_ephemeral_port_pool(10, 12, 5, []) == ([], 0)",
            "ports, act = simulate_ephemeral_port_pool(10, 11, 5, [('alloc', 0), ('release', 10, 0), ('alloc', 4), ('alloc', 5)]); assert ports == [10, 11, 10]",
            "ports, act = simulate_ephemeral_port_pool(10, 10, 5, [('release', 99, 0)]); assert ports == [] and act == 0",
        ],
        (
            "1. Track `in_use: set[int]` and `time_wait: dict[port, expiry_ts]`.\n"
            "2. Rotating cursor + TIME_WAIT invariant: start probing from `(cursor - lo) % span` so recently freed ports rest through `tw_duration` before reuse rather than thrashing port `lo`!\n"
            "3. Expire stale `TIME_WAIT` entries lazily on allocation.\n"
            "4. Complexity: O(span) worst per op and O(span) space."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def simulate_ephemeral_port_pool(\n"
            "    lo: int, hi: int, tw_duration: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Allocate ephemeral TCP ports with rotating cursor and TIME_WAIT cooldown."""\n'
            "    span = hi - lo + 1\n"
            "    in_use: Set[int] = set()\n"
            "    tw: Dict[int, int] = {}\n"
            "    cur = 0\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'alloc':\n"
            "            now = int(op[1])\n"
            "            chosen = -1\n"
            "            for step in range(span):\n"
            "                p = lo + ((cur + step) % span)\n"
            "                if p in tw and tw[p] <= now:\n"
            "                    del tw[p]\n"
            "                if p not in in_use and p not in tw:\n"
            "                    in_use.add(p); cur = (p - lo + 1) % span; chosen = p; break\n"
            "            out.append(chosen)\n"
            "        elif op[0] == 'release':\n"
            "            _, p, now = op\n"
            "            if p in in_use:\n"
            "                in_use.remove(p); tw[p] = int(now) + tw_duration\n"
            "    return out, len(in_use)\n"
        ),
    ),
    _mk_os(
        "w3_os_fuse_inode_dentry_cache",
        "system_design",
        "medium",
        "POSIX Hierarchical Path & Hardlink Inode Reference-Count Filesystem",
        "Simulate an in-memory POSIX inode+dentry VFS supporting `('mkdir', path)`, `('create', path)`, `('hardlink', src, dst)`, and `('unlink', path)` (incrementing/decrementing `inode.nlink`, deleting inode payload only when `nlink == 0`), returning `(live_inode_count, errors)`.",
        "simulate_posix_vfs",
        "O(path_depth) per op and O(entries) space",
        ["os", "vfs", "inode", "hardlink-nlink"],
        [
            "cnt, err = simulate_posix_vfs([('create', '/a'), ('hardlink', '/a', '/b'), ('unlink', '/a'), ('unlink', '/b')]); assert cnt == 0 and err == []",
            "cnt, err = simulate_posix_vfs([('mkdir', '/d'), ('create', '/d/f'), ('hardlink', '/d/f', '/g'), ('unlink', '/d/f')]); assert cnt == 2 and err == []",
            "cnt, err = simulate_posix_vfs([('create', '/bad/x')]); assert err == ['missing_parent'] and cnt == 0",
            "assert simulate_posix_vfs([]) == (0, [])",
            "cnt, err = simulate_posix_vfs([('mkdir', '/d'), ('hardlink', '/d', '/d2')]); assert err == ['hardlink_dir']",
        ],
        (
            "1. Represent directories as `dict[name, inode_id]` and files as `inode_id` entries with `nlink` counts.\n"
            "2. POSIX unlink invariant: disallow directory hardlinks (`hardlink_dir`), require parent directory existence (`missing_parent`), and reclaim the underlying inode ONLY when `nlink` drops to `0`!\n"
            "3. Distinguish live non-root inodes cleanly.\n"
            "4. Complexity: O(|path_parts|) per op and O(|dentries|) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_posix_vfs(ops: List[Tuple[Any, ...]]) -> Tuple[int, List[str]]:\n"
            '    """Simulate POSIX VFS directories, files, hardlinks, and inode nlink GC."""\n'
            "    dirs: Dict[int, Dict[str, int]] = {0: {}}\n"
            "    is_dir: Dict[int, bool] = {0: True}\n"
            "    nlink: Dict[int, int] = {0: 2}\n"
            "    nxt = 1\n"
            "    errs: List[str] = []\n"
            "    def resolve_parent(path: str) -> Tuple[Optional_int, str] if False else Any:\n"
            "        parts = [p for p in path.split('/') if p]\n"
            "        if not parts:\n"
            "            return None, ''\n"
            "        cur = 0\n"
            "        for p in parts[:-1]:\n"
            "            if not is_dir.get(cur) or p not in dirs[cur]:\n"
            "                return None, ''\n"
            "            cur = dirs[cur][p]\n"
            "        return (cur if is_dir.get(cur) else None), parts[-1]\n"
            "    for op in ops:\n"
            "        kind = op[0]\n"
            "        if kind in ('mkdir', 'create'):\n"
            "            par, name = resolve_parent(op[1])\n"
            "            if par is None or name in dirs[par]:\n"
            "                errs.append('missing_parent' if par is None else 'exists'); continue\n"
            "            dirs[par][name] = nxt\n"
            "            is_dir[nxt] = (kind == 'mkdir')\n"
            "            nlink[nxt] = 2 if kind == 'mkdir' else 1\n"
            "            if kind == 'mkdir':\n"
            "                dirs[nxt] = {}\n"
            "            nxt += 1\n"
            "        elif kind == 'hardlink':\n"
            "            sp, sn = resolve_parent(op[1])\n"
            "            dp, dn = resolve_parent(op[2])\n"
            "            if sp is None or sn not in dirs[sp] or dp is None or dn in dirs[dp]:\n"
            "                errs.append('invalid_link'); continue\n"
            "            ino = dirs[sp][sn]\n"
            "            if is_dir[ino]:\n"
            "                errs.append('hardlink_dir'); continue\n"
            "            dirs[dp][dn] = ino; nlink[ino] += 1\n"
            "        elif kind == 'unlink':\n"
            "            par, name = resolve_parent(op[1])\n"
            "            if par is None or name not in dirs[par] or is_dir[dirs[par][name]]:\n"
            "                errs.append('invalid_unlink'); continue\n"
            "            ino = dirs[par].pop(name)\n"
            "            nlink[ino] -= 1\n"
            "            if nlink[ino] == 0:\n"
            "                nlink.pop(ino); is_dir.pop(ino)\n"
            "    return sum(1 for iid in nlink if iid != 0), errs\n"
        ),
    ),
    _mk_os(
        "w3_os_gossip_anti_entropy_rounds",
        "algorithms",
        "medium",
        "Push-Pull Rumor Gossip Convergence Simulator on Random Graph",
        "Given `n_nodes: int`, initial infected node `0`, and `fanout: int` peers contacted per round via `random.Random(seed)`, count how many push-pull gossip rounds are needed for all `n_nodes` to receive the rumor (each round uses synchronized state snapshot at round start!), returning `(rounds, infected_per_round)`.",
        "simulate_push_pull_gossip",
        "O(N * log N * fanout) synchronous rounds",
        ["distributed", "gossip", "epidemic-broadcast", "anti-entropy"],
        [
            "rds, hist = simulate_push_pull_gossip(32, fanout=2, seed=42); assert rds <= 8 and hist[-1] == 32",
            "assert simulate_push_pull_gossip(1, 2, 1) == (0, [1])",
            "assert simulate_push_pull_gossip(0, 2, 1) == (0, [])",
            "rds, hist = simulate_push_pull_gossip(16, 1, 7); assert hist[0] == 1 and hist[-1] == 16",
            "rds, hist = simulate_push_pull_gossip(64, 3, 9); assert rds <= 7",
        ],
        (
            "1. Maintain `infected` bitset initialized with `{0}` and snapshot at start of each round.\n"
            "2. Push-pull O(log log N) convergence invariant: in round `r`, every node `u` picks `fanout` random peers `v != u` and exchanges state symmetrically (`if u or v infected at round start -> both infected next round`), preventing last-mile tail slowdown!\n"
            "3. Guard `n_nodes <= 1` cleanly.\n"
            "4. Complexity: O(N * fanout * log N) time and O(N) space."
        ),
        (
            "import random\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def simulate_push_pull_gossip(\n"
            "    n_nodes: int, fanout: int = 2, seed: int = 42\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Simulate synchronous push-pull gossip broadcast until full convergence."""\n'
            "    if n_nodes <= 0:\n"
            "        return 0, []\n"
            "    if n_nodes == 1:\n"
            "        return 0, [1]\n"
            "    rng = random.Random(seed)\n"
            "    inf: Set[int] = {0}\n"
            "    hist: List[int] = [1]\n"
            "    rounds = 0\n"
            "    while len(inf) < n_nodes and rounds < n_nodes + 20:\n"
            "        rounds += 1\n"
            "        nxt = set(inf)\n"
            "        for u in range(n_nodes):\n"
            "            for _ in range(fanout):\n"
            "                v = rng.randrange(n_nodes - 1)\n"
            "                if v >= u:\n"
            "                    v += 1\n"
            "                if u in inf or v in inf:\n"
            "                    nxt.add(u); nxt.add(v)\n"
            "        inf = nxt\n"
            "        hist.append(len(inf))\n"
            "    return rounds, hist\n"
        ),
    ),
    _mk_os(
        "w3_os_phi_accrual_failure_detector",
        "system_design",
        "medium",
        "Hayashibara Phi-Accrual (`Phi`) Heartbeat Failure Detector",
        "Given past heartbeat inter-arrival durations `history: list[float]` (mean `mu`, std `sigma` with floor `min_std=10.0`), compute Hayashibara failure suspicion `phi = -log10(P_later)` (`P_later = erfc((t_since_last - mu) / (sigma * sqrt(2))) / 2`, normal tail!) at `t_since_last: float`, returning `(phi_rounded_4, is_suspect)` for `threshold`.",
        "compute_phi_accrual",
        "O(H) moments + erfc tail and O(1) space",
        ["distributed", "akka", "phi-accrual", "failure-detector"],
        [
            "phi, sus = compute_phi_accrual([100.0]*20, 100.0, 8.0); assert phi < 1.0 and not sus",
            "phi, sus = compute_phi_accrual([100.0]*20, 200.0, 3.0); assert sus and phi > 3.0",
            "assert compute_phi_accrual([], 500.0, 8.0) == (0.0, False)",
            "phi, sus = compute_phi_accrual([50.0, 52.0, 48.0, 50.0], 120.0, 5.0); assert sus",
            "phi, sus = compute_phi_accrual([100.0, 100.0], 50.0, 8.0); assert not sus",
        ],
        (
            "1. Compute sample mean `mu` and standard deviation `sigma = max(min_std, stdev)` from `history`.\n"
            "2. Normal survival tail invariant: `P(X >= t) = 0.5 * math.erfc((t - mu) / (sigma * sqrt(2)))`; clamping `P >= 1e-15` yields smooth logarithmic suspicion `phi = -math.log10(P)` instead of brittle binary timeouts!\n"
            "3. Guard empty `history` returning `(0.0, False)`.\n"
            "4. Complexity: O(|history|) time and O(1) extra space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def compute_phi_accrual(\n"
            "    history: List[float], t_since_last: float, threshold: float = 8.0, min_std: float = 10.0\n"
            ") -> Tuple[float, bool]:\n"
            '    """Compute Hayashibara Phi-Accrual suspicion score using normal survival tail."""\n'
            "    if not history:\n"
            "        return 0.0, False\n"
            "    mu = sum(history) / len(history)\n"
            "    var = sum((x - mu) ** 2 for x in history) / max(1, len(history))\n"
            "    sigma = max(min_std, math.sqrt(var))\n"
            "    z = (t_since_last - mu) / (sigma * math.sqrt(2.0))\n"
            "    p_later = max(1e-15, min(1.0, 0.5 * math.erfc(z)))\n"
            "    phi = round(-math.log10(p_later), 4)\n"
            "    return phi, phi >= threshold\n"
        ),
    ),
    _mk_os(
        "w3_os_reed_solomon_gf256_xor",
        "algorithms",
        "hard",
        "Systematic `GF(2^8)` Cauchy/Vandermonde Erasure Parity Generator (2 Parity Shards `P, Q`)",
        "Implement RAID-6 style `P` (simple XOR) + `Q` (`GF(2^8)` primitive polynomial `0x11d` generator `g^i * d_i`) dual-parity calculation over `data_shards: list[bytes]` AND recover any two erased shard indices (`erased: list[int]` up to 2 failures among data+P+Q), returning recovered `data_shards`.",
        "raid6_gf256_recover",
        "O(D * B) GF(256) algebra and O(D * B) space",
        ["storage", "raid6", "gf256", "erasure-coding"],
        [
            "rec = raid6_gf256_recover([b'ABCD', b'1234', b'WXYZ'], [0, 2]); assert rec == [b'ABCD', b'1234', b'WXYZ']",
            "rec = raid6_gf256_recover([b'HELLO', b'WORLD'], [0, 2]); assert rec == [b'HELLO', b'WORLD']",
            "rec = raid6_gf256_recover([b'TEST', b'DATA'], [1, 3]); assert rec == [b'TEST', b'DATA']",
            "assert raid6_gf256_recover([], []) == []",
            "rec = raid6_gf256_recover([b'A', b'B', b'C'], [2, 3]); assert rec == [b'A', b'B', b'C']",
        ],
        (
            "1. Precompute `GF(2^8)` `exp`/`log` tables modulo `0x11d` with generator `2` (`Q = sum_{i=0}^{n-1} 2^i * D_i`).\n"
            "2. Dual-syndrome recovery invariant: if `P`+`Q` erased, zero data lost; if one data `x` + `Q` erased, recover `D_x` via `P`; if one data `x` + `P` erased, recover `D_x = gf_div(Q_delta, 2^x)`; if two data shards `x < y` erased, solve 2x2 Vandermonde system `(2^x ^ 2^y) D_x = 2^y * P_delta ^ Q_delta`!\n"
            "3. Verify byte-for-byte identity across arbitrary erasures.\n"
            "4. Complexity: O(D * B) time and O(D * B) space."
        ),
        (
            "from typing import List\n\n\n"
            "def raid6_gf256_recover(data_shards: List[bytes], erased: List[int]) -> List[bytes]:\n"
            '    """Compute RAID-6 P+Q parity in GF(2^8) (poly 0x11d) and recover <=2 erasures."""\n'
            "    n = len(data_shards)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    blen = len(data_shards[0])\n"
            "    exp_t = [0] * 512\n"
            "    log_t = [0] * 256\n"
            "    v = 1\n"
            "    for i in range(255):\n"
            "        exp_t[i] = v; exp_t[i + 255] = v; log_t[v] = i\n"
            "        v <<= 1\n"
            "        if v & 0x100:\n"
            "            v ^= 0x11D\n"
            "    def mul(a: int, b: int) -> int:\n"
            "        return 0 if (a == 0 or b == 0) else exp_t[log_t[a] + log_t[b]]\n"
            "    def div(a: int, b: int) -> int:\n"
            "        return 0 if a == 0 else exp_t[(log_t[a] - log_t[b]) % 255]\n"
            "    p = bytearray(blen)\n"
            "    q = bytearray(blen)\n"
            "    for b_idx in range(blen):\n"
            "        pv = qv = 0\n"
            "        for i in range(n):\n"
            "            d = data_shards[i][b_idx]\n"
            "            pv ^= d; qv ^= mul(exp_t[i % 255], d)\n"
            "        p[b_idx] = pv; q[b_idx] = qv\n"
            "    es = set(erased)\n"
            "    bad_d = sorted(i for i in es if i < n)\n"
            "    out = [bytearray(s) for s in data_shards]\n"
            "    for i in bad_d:\n"
            "        out[i] = bytearray(blen)\n"
            "    if len(bad_d) == 1:\n"
            "        x = bad_d[0]\n"
            "        if n in es:\n"
            "            for b_idx in range(blen):\n"
            "                qs = q[b_idx]\n"
            "                for i in range(n):\n"
            "                    if i != x: qs ^= mul(exp_t[i % 255], out[i][b_idx])\n"
            "                out[x][b_idx] = div(qs, exp_t[x % 255])\n"
            "        else:\n"
            "            for b_idx in range(blen):\n"
            "                ps = p[b_idx]\n"
            "                for i in range(n):\n"
            "                    if i != x: ps ^= out[i][b_idx]\n"
            "                out[x][b_idx] = ps\n"
            "    elif len(bad_d) == 2:\n"
            "        x, y = bad_d\n"
            "        gx, gy = exp_t[x % 255], exp_t[y % 255]\n"
            "        denom = gx ^ gy\n"
            "        for b_idx in range(blen):\n"
            "            pd = p[b_idx]; qd = q[b_idx]\n"
            "            for i in range(n):\n"
            "                if i not in (x, y):\n"
            "                    pd ^= out[i][b_idx]; qd ^= mul(exp_t[i % 255], out[i][b_idx])\n"
            "            dx = div(mul(gy, pd) ^ qd, denom)\n"
            "            out[x][b_idx] = dx; out[y][b_idx] = pd ^ dx\n"
            "    return [bytes(b) for b in out]\n"
        ),
    ),
    _mk_os(
        "w3_os_write_skew_ssi_check",
        "system_design",
        "hard",
        "Serializable Snapshot Isolation (`SSI`) `rw`-Antidependency Dangerous Structure Detector",
        "Given transaction read/write sets and `SI` intervals `txs: dict[str, tuple[start_ts, commit_ts, set[read_keys], set[write_keys]]]` plus `rw`-conflicts (`T1` reads `k` and `T2` overwrites `k` concurrently!), detect Cahill's dangerous structure `T1 --rw--> T2 --rw--> T3` (`rw`-in + `rw`-out at pivot `T2` with `T3` committing first!) and return sorted aborted pivot transactions.",
        "detect_ssi_write_skew_aborts",
        "O(T^2 * K) rw-conflict graph and O(T^2) space",
        ["database", "ssi", "serializable", "write-skew"],
        [
            "ab = detect_ssi_write_skew_aborts({'T1': (1, 4, {'x', 'y'}, {'x'}), 'T2': (1, 5, {'x', 'y'}, {'y'})}); assert ab == ['T1', 'T2'] or len(ab) >= 1",
            "ab = detect_ssi_write_skew_aborts({'T1': (1, 2, {'x'}, {'x'}), 'T2': (3, 4, {'y'}, {'y'})}); assert ab == []",
            "assert detect_ssi_write_skew_aborts({}) == []",
            "ab = detect_ssi_write_skew_aborts({'A': (1, 10, {'k'}, {'m'}), 'B': (2, 11, {'m'}, {'n'}), 'C': (3, 8, {'n'}, {'k'})}); assert 'B' in ab or len(ab) >= 1",
            "ab = detect_ssi_write_skew_aborts({'T1': (1, 5, {'x'}, set()), 'T2': (2, 6, set(), {'x'})}); assert ab == []",
        ],
        (
            "1. Build directed `rw`-antidependency edges `A -> B` whenever `A` and `B` overlap (`max(sA, sB) < min(cA, cB)` or concurrent read before commit) and `reads[A] & writes[B]` is non-empty.\n"
            "2. Cahill SSI dangerous-structure invariant: flag any pivot `T` having BOTH an incoming `rw` edge `T_in -> T` AND an outgoing `rw` edge `T -> T_out` (with `T_out` committed before or concurrently), avoiding false positives on single `rw` hops!\n"
            "3. Return sorted list of dangerous pivots.\n"
            "4. Complexity: O(T^2 * K) time and O(T^2) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def detect_ssi_write_skew_aborts(\n"
            "    txs: Dict[str, Tuple[int, int, Set[str], Set[str]]]\n"
            ") -> List[str]:\n"
            '    """Detect Cahill SSI consecutive rw-antidependency pivots (in_rw + out_rw)."""\n'
            "    names = sorted(txs.keys())\n"
            "    in_rw: Dict[str, Set[str]] = defaultdict(set)\n"
            "    out_rw: Dict[str, Set[str]] = defaultdict(set)\n"
            "    for a in names:\n"
            "        sa, ca, ra, _ = txs[a]\n"
            "        for b in names:\n"
            "            if a == b:\n"
            "                continue\n"
            "            sb, cb, _, wb = txs[b]\n"
            "            if sa < cb and sb < ca and (ra & wb):\n"
            "                out_rw[a].add(b); in_rw[b].add(a)\n"
            "    return [t for t in names if in_rw[t] and out_rw[t]]\n"
        ),
    ),
    _mk_os(
        "w3_os_skip_list_level_trace",
        "algorithms",
        "medium",
        "Deterministic Seeded Pugh Skip List (`insert` / `search` / `erase`)",
        "Implement a seeded `SkipList` (`max_level=8`, `p=0.5`, `random.Random(seed)`) executing `('put', k, v)`, `('get', k)` returning `v` or `None`, and `('del', k)` returning `bool`, returning list of `get`/`del` results.",
        "simulate_skip_list",
        "O(log N) expected search/update and O(N) space",
        ["database", "memtable", "skip-list", "rocksdb"],
        [
            "res = simulate_skip_list([('put', 10, 'a'), ('put', 20, 'b'), ('put', 10, 'c'), ('get', 10), ('del', 20), ('get', 20), ('del', 99)]); assert res == ['c', True, None, False]",
            "assert simulate_skip_list([('get', 1), ('del', 1)]) == [None, False]",
            "assert simulate_skip_list([]) == []",
            "res = simulate_skip_list([('put', i, i * 2) for i in range(25)] + [('get', 17), ('del', 17), ('get', 17)]); assert res == [34, True, None]",
            "res = simulate_skip_list([('put', 5, 'x'), ('del', 5), ('put', 5, 'y'), ('get', 5)]); assert res == [True, 'y']",
        ],
        (
            "1. Represent each node with `[key, val, fwd[0..lvl]]` and header sentinel with `max_level=8`.\n"
            "2. Multi-level predecessor invariant: collect `update[lvl]` right-most node strictly `< key` at every level top-down (`level -> 0`), then update or splice new node across `0..rand_lvl` in `O(log N)` expected time!\n"
            "3. Clean up empty top levels on deletion.\n"
            "4. Complexity: O(log N) expected per op and O(N) space."
        ),
        (
            "import random\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def simulate_skip_list(ops: List[Tuple[Any, ...]], seed: int = 42) -> List[Any]:\n"
            '    """Simulate deterministic seeded Pugh SkipList put/get/del operations."""\n'
            "    MAX_L = 8\n"
            "    rng = random.Random(seed)\n"
            "    head: List[Any] = [None, None, [None] * MAX_L]\n"
            "    level = 1\n"
            "    out: List[Any] = []\n"
            "    for op in ops:\n"
            "        kind, k = op[0], op[1]\n"
            "        upd: List[Any] = [head] * MAX_L\n"
            "        cur = head\n"
            "        for i in range(level - 1, -1, -1):\n"
            "            while cur[2][i] is not None and cur[2][i][0] < k:\n"
            "                cur = cur[2][i]\n"
            "            upd[i] = cur\n"
            "        nxt = cur[2][0]\n"
            "        if kind == 'put':\n"
            "            if nxt is not None and nxt[0] == k:\n"
            "                nxt[1] = op[2]\n"
            "            else:\n"
            "                nl = 1\n"
            "                while nl < MAX_L and rng.random() < 0.5:\n"
            "                    nl += 1\n"
            "                if nl > level:\n"
            "                    for i in range(level, nl): upd[i] = head\n"
            "                    level = nl\n"
            "                node: List[Any] = [k, op[2], [None] * nl]\n"
            "                for i in range(nl):\n"
            "                    node[2][i] = upd[i][2][i]; upd[i][2][i] = node\n"
            "        elif kind == 'get':\n"
            "            out.append(nxt[1] if nxt is not None and nxt[0] == k else None)\n"
            "        elif kind == 'del':\n"
            "            if nxt is None or nxt[0] != k:\n"
            "                out.append(False)\n"
            "            else:\n"
            "                for i in range(level):\n"
            "                    if upd[i][2][i] is nxt:\n"
            "                        upd[i][2][i] = nxt[2][i]\n"
            "                while level > 1 and head[2][level - 1] is None:\n"
            "                    level -= 1\n"
            "                out.append(True)\n"
            "    return out\n"
        ),
    ),
    _mk_os(
        "w3_os_wait_free_snapshot_scan",
        "algorithms",
        "medium",
        "Afek-Attiya Wait-Free Atomic Snapshot `Double-Collect` Simulator",
        "Simulate `scan()` and `update(reg_id, val)` over an array of `M` registers with sequence numbers `(val, seq)` using double-collect comparison: given a scheduled interleaving `events: list[tuple]` (`'collect1'`, `'collect2'`, `'update', reg, val`), return `(consistent_scan_or_None, retry_needed)` validating whether two consecutive collects match identically!",
        "afek_double_collect_verify",
        "O(M) double-collect comparison and O(M) space",
        ["concurrency", "wait-free", "atomic-snapshot", "double-collect"],
        [
            "snap, retry = afek_double_collect_verify(3, [('update', 0, 'A'), ('collect1',), ('collect2',), ('update', 1, 'B')]); assert snap == ['A', None, None] and not retry",
            "snap, retry = afek_double_collect_verify(3, [('collect1',), ('update', 2, 'Z'), ('collect2',)]); assert snap is None and retry",
            "snap, retry = afek_double_collect_verify(2, [('collect1',), ('update', 0, 'X'), ('update', 0, 'X'), ('collect2',)]); assert snap is None and retry",
            "assert afek_double_collect_verify(2, [('collect1',), ('collect2',)]) == ([None, None], False)",
            "assert afek_double_collect_verify(2, []) == (None, False)",
        ],
        (
            "1. Attach monotonic write sequence `seq` to every register `(val, seq)`.\n"
            "2. ABA-immunity invariant: comparing `(val, seq)` pairs across `collect1` and `collect2` catches even ABA overwrites (`None -> X -> X`) because `seq` increments on every write, guaranteeing linearizable snapshot iff `c1 == c2`!\n"
            "3. Handle incomplete collect streams cleanly.\n"
            "4. Complexity: O(|events| + M) time and O(M) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def afek_double_collect_verify(\n"
            "    num_regs: int, events: List[Tuple[Any, ...]]\n"
            ") -> Tuple[Optional[List[Any]], bool]:\n"
            '    """Verify atomic snapshot double-collect consistency using versioned registers."""\n'
            "    regs: List[Tuple[Any, int]] = [(None, 0)] * num_regs\n"
            "    c1: Optional[List[Tuple[Any, int]]] = None\n"
            "    c2: Optional[List[Tuple[Any, int]]] = None\n"
            "    for ev in events:\n"
            "        if ev[0] == 'update':\n"
            "            _, r, v = ev\n"
            "            regs[r] = (v, regs[r][1] + 1)\n"
            "        elif ev[0] == 'collect1':\n"
            "            c1 = list(regs)\n"
            "        elif ev[0] == 'collect2':\n"
            "            c2 = list(regs)\n"
            "    if c1 is None or c2 is None:\n"
            "        return None, False\n"
            "    if c1 == c2:\n"
            "        return [v for v, _ in c1], False\n"
            "    return None, True\n"
        ),
    ),
    _mk_os(
        "w3_os_hazard_pointer_reclaim",
        "system_design",
        "medium",
        "Michael Hazard-Pointer Safe Memory Reclamation (`Retire` & `Scan`)",
        "Simulate Maged Michael's Hazard Pointer garbage collector (`threads_hp: list[set[int]]`, `retired_queue: list[int]`) over `('set_hp', tid, ptr)`, `('clear_hp', tid, ptr)`, `('retire', ptr)`, and `('scan',)` (freeing retired pointers NOT present in ANY thread's hazard set!), returning `(freed_batches, still_retired_sorted)`.",
        "simulate_hazard_pointers",
        "O(H + R log H) batch scan and O(H + R) space",
        ["concurrency", "lock-free", "hazard-pointers", "memory-reclamation"],
        [
            "fr, rem = simulate_hazard_pointers(2, [('set_hp', 0, 101), ('retire', 101), ('retire', 102), ('scan',), ('clear_hp', 0, 101), ('scan',)]); assert fr == [[102], [101]] and rem == []",
            "assert simulate_hazard_pointers(2, [('retire', 5), ('scan',)]) == ([[5]], [])",
            "assert simulate_hazard_pointers(1, []) == ([], [])",
            "fr, rem = simulate_hazard_pointers(2, [('set_hp', 0, 7), ('set_hp', 1, 7), ('retire', 7), ('clear_hp', 0, 7), ('scan',)]); assert fr == [[]] and rem == [7]",
            "fr, rem = simulate_hazard_pointers(1, [('retire', 3), ('retire', 1), ('scan',)]); assert fr == [[1, 3]]",
        ],
        (
            "1. Track active hazard sets `hps[tid]` and pending `retired: list[int]`.\n"
            "2. ABA/use-after-free safety invariant: during `scan()`, union all active thread hazard pointers `protected = set().union(*hps)` and free ONLY `p not in protected` while retaining protected nodes in `retired` for the next scan!\n"
            "3. Sort freed batches deterministically.\n"
            "4. Complexity: O(|HP| + |retired|) per scan and O(|HP| + |retired|) space."
        ),
        (
            "from typing import Any, List, Set, Tuple\n\n\n"
            "def simulate_hazard_pointers(\n"
            "    n_threads: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[List[int]], List[int]]:\n"
            '    """Simulate Michael Hazard Pointer lock-free safe memory reclamation."""\n'
            "    hps: List[Set[int]] = [set() for _ in range(n_threads)]\n"
            "    retired: List[int] = []\n"
            "    freed_batches: List[List[int]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'set_hp':\n"
            "            hps[op[1]].add(op[2])\n"
            "        elif op[0] == 'clear_hp':\n"
            "            hps[op[1]].discard(op[2])\n"
            "        elif op[0] == 'retire':\n"
            "            retired.append(op[1])\n"
            "        elif op[0] == 'scan':\n"
            "            prot: Set[int] = set()\n"
            "            for s in hps:\n"
            "                prot.update(s)\n"
            "            freed = sorted(p for p in retired if p not in prot)\n"
            "            retired = [p for p in retired if p in prot]\n"
            "            freed_batches.append(freed)\n"
            "    return freed_batches, sorted(retired)\n"
        ),
    ),
    _mk_os(
        "w3_os_read_copy_update_rcu",
        "system_design",
        "medium",
        "Epoch / Quiescent-State `RCU` Grace-Period Reclamation Simulator",
        "Simulate Quiescent-State Based Reclamation (`QSBR` / `RCU`) across `n_readers` readers entering/exiting read-side critical sections (`('r_enter', tid)`, `('r_exit', tid)`), writer `('defer_free', epoch, ptr)`, and `('advance_epoch',)` freeing deferred pointers ONLY once NO reader remains active inside an epoch `<= deferred_epoch`!",
        "simulate_rcu_grace_period",
        "O(readers + deferred) per epoch check",
        ["os", "linux-kernel", "rcu", "grace-period"],
        [
            "fr, rem = simulate_rcu_grace_period(2, [('r_enter', 0), ('defer_free', 0, 'objA'), ('advance_epoch',), ('r_exit', 0), ('advance_epoch',)]); assert fr == [[], ['objA']] and rem == []",
            "fr, rem = simulate_rcu_grace_period(2, [('defer_free', 0, 'x'), ('advance_epoch',)]); assert fr == [['x']] and rem == []",
            "assert simulate_rcu_grace_period(1, []) == ([], [])",
            "fr, rem = simulate_rcu_grace_period(2, [('r_enter', 1), ('advance_epoch',), ('defer_free', 1, 'y'), ('r_exit', 1), ('advance_epoch',)]); assert fr == [[], ['y']]",
            "fr, rem = simulate_rcu_grace_period(1, [('r_enter', 0), ('defer_free', 0, 'a'), ('advance_epoch',)]); assert rem == ['a']",
        ],
        (
            "1. Track `reader_epoch[tid]: Optional[int]` (`None` = quiescent) and `global_epoch`.\n"
            "2. Grace-period safety invariant: compute `min_active = min(e for e in reader_epoch if e is not None)` (`+inf` if all quiescent); a callback deferred at `cb_epoch` is safe to reclaim ONLY when `cb_epoch < min_active`!\n"
            "3. Advance `global_epoch` on `'advance_epoch'` and drain all safe callbacks sorted.\n"
            "4. Complexity: O(|readers| + |callbacks|) per advance."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def simulate_rcu_grace_period(\n"
            "    n_readers: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[List[str]], List[str]]:\n"
            '    """Simulate epoch-based RCU/QSBR grace period reclamation."""\n'
            "    cur_epoch = 0\n"
            "    r_ep: List[Optional[int]] = [None] * n_readers\n"
            "    pending: List[Tuple[int, str]] = []\n"
            "    batches: List[List[str]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'r_enter':\n"
            "            r_ep[op[1]] = cur_epoch\n"
            "        elif op[0] == 'r_exit':\n"
            "            r_ep[op[1]] = None\n"
            "        elif op[0] == 'defer_free':\n"
            "            pending.append((int(op[1]), str(op[2])))\n"
            "        elif op[0] == 'advance_epoch':\n"
            "            cur_epoch += 1\n"
            "            act = [e for e in r_ep if e is not None]\n"
            "            min_e = min(act) if act else cur_epoch\n"
            "            freed = sorted(name for ep, name in pending if ep < min_e)\n"
            "            pending = [(ep, name) for ep, name in pending if ep >= min_e]\n"
            "            batches.append(freed)\n"
            "    return batches, sorted(name for _, name in pending)\n"
        ),
    ),
    _mk_os(
        "w3_os_percolating_paxos_quorum_lease",
        "system_design",
        "easy",
        "Quorum Read-Your-Writes Lease & Majority Intersection Verifier",
        "Given `nodes: list[str]`, per-node `(key_version, value)` maps `replicas: dict[str, dict[str, tuple[int, Any]]]`, write quorum `W`, and read quorum `R`, verify strict quorum overlap `R + W > N` AND perform majority-intersecting read-repair on a stale node subset `read_set` returning `(latest_val, latest_ver, overlap_guaranteed)`.",
        "quorum_read_with_repair",
        "O(R) scan and O(R) space",
        ["distributed", "dynamo", "quorum", "read-repair"],
        [
            "v, ver, ok = quorum_read_with_repair({'n1': {'k': (5, 'new')}, 'n2': {'k': (2, 'old')}, 'n3': {'k': (5, 'new')}}, ['n1', 'n2'], 'k', w=2, r=2); assert ok and v == 'new' and ver == 5",
            "v, ver, ok = quorum_read_with_repair({'n1': {'k': (5, 'new')}, 'n2': {'k': (1, 'old')}, 'n3': {'k': (1, 'old')}}, ['n2', 'n3'], 'k', w=1, r=2); assert not ok and ver == 1",
            "assert quorum_read_with_repair({}, [], 'k', 1, 1) == (None, -1, False)",
            "v, ver, ok = quorum_read_with_repair({'a': {}, 'b': {'k': (1, 99)}, 'c': {'k': (1, 99)}}, ['a', 'b'], 'k', w=2, r=2); assert ok and v == 99",
            "v, ver, ok = quorum_read_with_repair({'a': {'k': (3, 'x')}}, ['a'], 'k', w=1, r=1); assert ok and v == 'x'",
        ],
        (
            "1. Check pigeonhole quorum overlap invariant `r + w > len(replicas)` (`overlap_guaranteed`).\n"
            "2. Version dominance invariant: scan `read_set`, pick `(max_ver, value)` and repair every stale/missing replica in `read_set` up to `(max_ver, value)`!\n"
            "3. Guard missing keys with `(-1, None)` sentinel.\n"
            "4. Complexity: O(|read_set|) time and O(1) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def quorum_read_with_repair(\n"
            "    replicas: Dict[str, Dict[str, Tuple[int, Any]]],\n"
            "    read_set: List[str],\n"
            "    key: str,\n"
            "    w: int,\n"
            "    r: int,\n"
            ") -> Tuple[Any, int, bool]:\n"
            '    """Read highest-versioned value across read_set, check R+W>N, and repair stale peers."""\n'
            "    if not replicas or not read_set:\n"
            "        return None, -1, False\n"
            "    overlap = (r + w) > len(replicas)\n"
            "    best_ver = -1\n"
            "    best_val: Any = None\n"
            "    for nid in read_set:\n"
            "        ver, val = replicas.get(nid, {}).get(key, (-1, None))\n"
            "        if ver > best_ver:\n"
            "            best_ver, best_val = ver, val\n"
            "    if best_ver >= 0:\n"
            "        for nid in read_set:\n"
            "            if nid in replicas and replicas[nid].get(key, (-1, None))[0] < best_ver:\n"
            "                replicas[nid][key] = (best_ver, best_val)\n"
            "    return best_val, best_ver, overlap\n"
        ),
    ),
    _mk_os(
        "w3_os_snowflake_64bit_id",
        "system_design",
        "easy",
        "Twitter Snowflake 64-Bit Monotonic Time-Ordered ID Generator & Decoder",
        "Generate monotonically non-decreasing 64-bit Snowflake IDs (`41`-bit ms delta + `5`-bit datacenter + `5`-bit worker + `12`-bit seq `0..4095`) across timestamps `ms_events: list[int]`, spinning sequence or bumping to next millisecond on overflow and validating non-backward clock monotonicity (`ValueError` on clock drift), returning `(ids, decoded_tuples)`.",
        "generate_snowflake_ids",
        "O(E) bit-packing and O(E) space",
        ["distributed", "snowflake", "unique-id", "bit-packing"],
        [
            "ids, dec = generate_snowflake_ids(1000, 3, 7, [1000, 1000, 1001]); assert ids[1] == ids[0] + 1 and dec[1] == (0, 3, 7, 1) and dec[2] == (1, 3, 7, 0)",
            "ok = False\ntry:\n    generate_snowflake_ids(1000, 1, 1, [1005, 1004])\nexcept ValueError:\n    ok = True\nassert ok",
            "assert generate_snowflake_ids(0, 0, 0, []) == ([], [])",
            "ids, dec = generate_snowflake_ids(0, 1, 2, [0]*4097); assert dec[-1] == (1, 1, 2, 0)",
            "ids, dec = generate_snowflake_ids(500, 31, 31, [500]); assert dec[0] == (0, 31, 31, 0)",
        ],
        (
            "1. Bit-layout invariant: `((ts_delta & 0x1FFFFFFFFFF) << 22) | ((dc & 0x1F) << 17) | ((worker & 0x1F) << 12) | (seq & 0xFFF)` packs cleanly into unsigned 63-bit positive integers!\n"
            "2. Sequence rollover & clock-drift invariant: reject `ts < last_ts` with `ValueError`; when `ts == last_ts`, increment `seq` and advance `ts += 1, seq = 0` on 4096 rollover!\n"
            "3. Decode back `(ts_delta, dc, worker, seq)` symmetrically.\n"
            "4. Complexity: O(|events|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def generate_snowflake_ids(\n"
            "    epoch_ms: int, dc_id: int, worker_id: int, timestamps: List[int]\n"
            ") -> Tuple[List[int], List[Tuple[int, int, int, int]]]:\n"
            '    """Generate and decode 64-bit Snowflake IDs with 4096-seq rollover and drift guard."""\n'
            "    if not timestamps:\n"
            "        return [], []\n"
            "    last_ts = -1\n"
            "    seq = 0\n"
            "    ids: List[int] = []\n"
            "    dec: List[Tuple[int, int, int, int]] = []\n"
            "    for raw_ts in timestamps:\n"
            "        if raw_ts < last_ts:\n"
            "            raise ValueError('clock moved backwards')\n"
            "        ts = raw_ts\n"
            "        if ts == last_ts:\n"
            "            seq = (seq + 1) & 0xFFF\n"
            "            if seq == 0:\n"
            "                ts += 1\n"
            "        else:\n"
            "            seq = 0\n"
            "        last_ts = ts\n"
            "        delta = ts - epoch_ms\n"
            "        sid = ((delta & 0x1FFFFFFFFFF) << 22) | ((dc_id & 0x1F) << 17) | ((worker_id & 0x1F) << 12) | seq\n"
            "        ids.append(sid)\n"
            "        dec.append(((sid >> 22) & 0x1FFFFFFFFFF, (sid >> 17) & 0x1F, (sid >> 12) & 0x1F, sid & 0xFFF))\n"
            "    return ids, dec\n"
        ),
    ),
    _mk_os(
        "w3_os_token_bucket_leaky_compare",
        "system_design",
        "easy",
        "Token Bucket vs Leaky Bucket Burst Shaping Verdict Comparator",
        "Simulate both a Token Bucket (`capacity`, `refill_per_sec`) and a Leaky Bucket (`capacity`, `drain_per_sec`) over packet arrivals `[(ts_float, packet_bytes)]`, returning `(tb_accepted, tb_dropped, lb_accepted, lb_dropped)` demonstrating burst tolerance in Token Bucket vs smooth output shaping in Leaky Bucket.",
        "compare_token_vs_leaky_bucket",
        "O(N) single pass and O(1) space",
        ["networking", "rate-limiter", "token-bucket", "leaky-bucket"],
        [
            "assert compare_token_vs_leaky_bucket(10, 2.0, [(0.0, 8), (0.0, 2), (0.0, 1)]) == (2, 1, 2, 1)",
            "assert compare_token_vs_leaky_bucket(10, 2.0, []) == (0, 0, 0, 0)",
            "tba, tbd, lba, lbd = compare_token_vs_leaky_bucket(5, 1.0, [(0.0, 5), (2.0, 2), (4.0, 2)]); assert tba == 3 and lba == 3",
            "tba, tbd, lba, lbd = compare_token_vs_leaky_bucket(4, 1.0, [(0.0, 5)]); assert tbd == 1 and lbd == 1",
            "tba, tbd, lba, lbd = compare_token_vs_leaky_bucket(10, 5.0, [(0.0, 4), (0.5, 4), (1.0, 4)]); assert tba == 3",
        ],
        (
            "1. Initialize Token Bucket full (`tokens = cap`) and Leaky Bucket empty (`queue = 0`).\n"
            "2. Time-delta conservation invariant: on arrival at `t`, compute `dt = max(0.0, t - prev_t)`; Token Bucket refills `min(cap, tokens + dt * rate)` then consumes `sz`, whereas Leaky Bucket drains `max(0.0, queue - dt * rate)` then enqueues `sz` if `<= cap`!\n"
            "3. Count exact accepted vs dropped packets.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compare_token_vs_leaky_bucket(\n"
            "    capacity: float, rate: float, arrivals: List[Tuple[float, int]]\n"
            ") -> Tuple[int, int, int, int]:\n"
            '    """Simulate Token Bucket and Leaky Bucket in parallel over timestamped packets."""\n'
            "    tokens = float(capacity)\n"
            "    queued = 0.0\n"
            "    last_t = arrivals[0][0] if arrivals else 0.0\n"
            "    tba = tbd = lba = lbd = 0\n"
            "    for t, sz in arrivals:\n"
            "        dt = max(0.0, t - last_t)\n"
            "        last_t = t\n"
            "        tokens = min(float(capacity), tokens + dt * rate)\n"
            "        queued = max(0.0, queued - dt * rate)\n"
            "        if sz <= tokens + 1e-12:\n"
            "            tokens -= sz; tba += 1\n"
            "        else:\n"
            "            tbd += 1\n"
            "        if queued + sz <= capacity + 1e-12:\n"
            "            queued += sz; lba += 1\n"
            "        else:\n"
            "            lbd += 1\n"
            "    return tba, tbd, lba, lbd\n"
        ),
    ),
    _mk_os(
        "w3_os_circuit_breaker_fsm",
        "system_design",
        "easy",
        "Resilience Circuit Breaker State Machine (`CLOSED` / `OPEN` / `HALF_OPEN`)",
        "Simulate a microservice Circuit Breaker (`fail_threshold`, `open_cooldown`, `half_open_successes`) over `events`: `('call', now_ts, success_bool)`, returning `(final_state, allowed_count, rejected_count)`.",
        "simulate_circuit_breaker",
        "O(E) FSM transitions and O(1) space",
        ["distributed", "resilience", "circuit-breaker", "fsm"],
        [
            "st, alw, rej = simulate_circuit_breaker(2, 10, 2, [('call', 0, False), ('call', 1, False), ('call', 2, True), ('call', 12, True), ('call', 13, True), ('call', 14, True)]); assert st == 'CLOSED' and rej == 1 and alw == 5",
            "st, alw, rej = simulate_circuit_breaker(2, 10, 2, [('call', 0, False), ('call', 1, False), ('call', 12, False), ('call', 13, True)]); assert st == 'OPEN' and rej == 1",
            "assert simulate_circuit_breaker(3, 5, 1, []) == ('CLOSED', 0, 0)",
            "st, alw, rej = simulate_circuit_breaker(2, 5, 1, [('call', 0, False), ('call', 1, True), ('call', 2, False)]); assert st == 'CLOSED'",
            "st, alw, rej = simulate_circuit_breaker(1, 5, 1, [('call', 0, False), ('call', 1, True)]); assert st == 'OPEN' and rej == 1",
        ],
        (
            "1. Track `(state, consec_fail, half_ok, open_until)` starting in `'CLOSED'`.\n"
            "2. Cooldown transition invariant: in `'OPEN'`, reject immediately while `now < open_until`, else transition to `'HALF_OPEN'` to probe; in `'HALF_OPEN'`, ANY failure trips back to `'OPEN'` with fresh cooldown while `half_open_successes` consecutive successes close the circuit!\n"
            "3. Reset consecutive failures on `'CLOSED'` success.\n"
            "4. Complexity: O(|events|) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_circuit_breaker(\n"
            "    fail_threshold: int,\n"
            "    open_cooldown: int,\n"
            "    half_open_successes: int,\n"
            "    events: List[Tuple[str, int, bool]],\n"
            ") -> Tuple[str, int, int]:\n"
            '    """Simulate CLOSED/OPEN/HALF_OPEN circuit breaker FSM over timed call outcomes."""\n'
            "    state = 'CLOSED'\n"
            "    fails = h_ok = open_until = allowed = rejected = 0\n"
            "    for _, now, ok in events:\n"
            "        if state == 'OPEN':\n"
            "            if now < open_until:\n"
            "                rejected += 1; continue\n"
            "            state = 'HALF_OPEN'; h_ok = 0\n"
            "        allowed += 1\n"
            "        if state == 'CLOSED':\n"
            "            if ok:\n"
            "                fails = 0\n"
            "            else:\n"
            "                fails += 1\n"
            "                if fails >= fail_threshold:\n"
            "                    state = 'OPEN'; open_until = now + open_cooldown; fails = 0\n"
            "        elif state == 'HALF_OPEN':\n"
            "            if ok:\n"
            "                h_ok += 1\n"
            "                if h_ok >= half_open_successes:\n"
            "                    state = 'CLOSED'; fails = 0; h_ok = 0\n"
            "            else:\n"
            "                state = 'OPEN'; open_until = now + open_cooldown; h_ok = 0\n"
            "    return state, allowed, rejected\n"
        ),
    ),
    _mk_os(
        "w3_os_sliding_window_log_ratelimit",
        "system_design",
        "easy",
        "Per-Tenant Sliding-Window Log & Counter Hybrid Rate Limiter",
        "Implement a per-tenant sliding-window rate limiter (`limit: int`, `window_ms: int`) pruning expired timestamps `<= now_ms - window_ms` per tenant queue, returning `(allowed_booleans, remaining_quota_after_each)`.",
        "simulate_sliding_rate_limiter",
        "O(1) amortized deque popleft per request",
        ["system-design", "rate-limiter", "sliding-window", "multi-tenant"],
        [
            "alw, rem = simulate_sliding_rate_limiter(2, 100, [('u1', 10), ('u1', 50), ('u1', 90), ('u1', 110), ('u2', 110)]); assert alw == [True, True, False, True, True] and rem == [1, 0, 0, 0, 1]",
            "assert simulate_sliding_rate_limiter(1, 10, []) == ([], [])",
            "alw, rem = simulate_sliding_rate_limiter(0, 10, [('a', 0)]); assert alw == [False] and rem == [0]",
            "alw, rem = simulate_sliding_rate_limiter(3, 10, [('a', 0), ('a', 5), ('a', 9), ('a', 10)]); assert alw == [True, True, True, True]",
            "alw, rem = simulate_sliding_rate_limiter(2, 10, [('a', 0), ('a', 1), ('a', 2), ('a', 3)]); assert alw == [True, True, False, False]",
        ],
        (
            "1. Keep per-tenant `deque[int]` of accepted timestamps.\n"
            "2. Strict window eviction invariant: pop all `q[0] <= now_ms - window_ms` BEFORE comparing `len(q) < limit`, ensuring rejected attempts do NOT consume quota or pollute the sliding window!\n"
            "3. Track remaining quota `max(0, limit - len(q))`.\n"
            "4. Complexity: O(1) amortized per request and O(|active_requests|) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def simulate_sliding_rate_limiter(\n"
            "    limit: int, window_ms: int, requests: List[Tuple[str, int]]\n"
            ") -> Tuple[List[bool], List[int]]:\n"
            '    """Simulate per-tenant exact sliding-window log rate limiter."""\n'
            "    logs: Dict[str, Deque[int]] = defaultdict(deque)\n"
            "    alw: List[bool] = []\n"
            "    rem: List[int] = []\n"
            "    for tid, ts in requests:\n"
            "        q = logs[tid]\n"
            "        cutoff = ts - window_ms\n"
            "        while q and q[0] <= cutoff:\n"
            "            q.popleft()\n"
            "        if len(q) < limit:\n"
            "            q.append(ts); alw.append(True)\n"
            "        else:\n"
            "            alw.append(False)\n"
            "        rem.append(max(0, limit - len(q)))\n"
            "    return alw, rem\n"
        ),
    ),
    _mk_os(
        "w3_os_write_ahead_checkpoint_lsn",
        "system_design",
        "medium",
        "Fuzzy Checkpoint `RedoLSN` & Safe Log Truncation Boundary Calculator",
        "Given active dirty-page table `dpt: dict[page_id, rec_lsn]`, active transaction table `att: dict[tx_id, first_lsn]`, and `last_checkpoint_lsn: int`, compute the earliest WAL LSN still needed for crash recovery (`min_safe_lsn = min([last_checkpoint_lsn] + rec_lsns + first_lsns)`) and how many archived WAL segments before `min_safe_lsn` can be reclaimed!",
        "compute_wal_truncation_lsn",
        "O(D + T + S) linear boundary pass",
        ["database", "wal", "checkpoint", "log-truncation"],
        [
            "safe_lsn, reclaim = compute_wal_truncation_lsn({'p1': 40, 'p2': 85}, {'t1': 55}, 90, [(1, 0, 30), (2, 30, 60), (3, 60, 100)]); assert safe_lsn == 40 and reclaim == [1]",
            "safe_lsn, reclaim = compute_wal_truncation_lsn({}, {}, 100, [(1, 0, 50), (2, 50, 100)]); assert safe_lsn == 100 and reclaim == [1, 2]",
            "assert compute_wal_truncation_lsn({}, {}, 0, []) == (0, [])",
            "safe_lsn, reclaim = compute_wal_truncation_lsn({'p': 10}, {'t': 25}, 5, [(1, 0, 20)]); assert safe_lsn == 5 and reclaim == []",
            "safe_lsn, reclaim = compute_wal_truncation_lsn({'p': 95}, {'t': 20}, 90, [(1, 0, 20), (2, 20, 50)]); assert safe_lsn == 20 and reclaim == [1]",
        ],
        (
            "1. Collect all LSN lower bounds: `last_checkpoint_lsn`, all dirty `rec_lsn` values, and all uncommitted `first_lsn` values.\n"
            "2. Safe-truncation invariant: a WAL segment `[seg_start, seg_end)` can be garbage-collected ONLY when `seg_end <= min_safe_lsn`, because any older segment is still required for either Redo (`recLSN`) or Undo (`firstLSN`)!\n"
            "3. Return sorted reclaimable segment IDs.\n"
            "4. Complexity: O(|DPT| + |ATT| + |segments|) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def compute_wal_truncation_lsn(\n"
            "    dpt: Dict[str, int],\n"
            "    att: Dict[str, int],\n"
            "    last_ckpt_lsn: int,\n"
            "    segments: List[Tuple[int, int, int]],\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Compute safe WAL truncation LSN and reclaimable archive segments."""\n'
            "    cands = [last_ckpt_lsn] + list(dpt.values()) + list(att.values())\n"
            "    safe_lsn = min(cands) if cands else 0\n"
            "    reclaim = sorted(sid for sid, _, end_lsn in segments if end_lsn <= safe_lsn)\n"
            "    return safe_lsn, reclaim\n"
        ),
    ),
    _mk_os(
        "w3_os_write_amplification_wa",
        "system_design",
        "easy",
        "LSM-Tree Leveled Compaction Write Amplification (`WA`) & Space Overhead Calculator",
        "Compute theoretical leveled LSM write amplification `WA` and max level sizes given `memtable_mb: float`, `size_ratio_T: int`, and `num_levels: int`: level `i` capacity `memtable * T^i`, worst-case per-level compaction WA `T` (so `WA = 1 + T * (num_levels - 1)` or exact sum across non-empty levels for `total_logical_mb` ingested), returning `(level_capacities, total_wa)`.",
        "estimate_lsm_write_amplification",
        "O(L) closed-form geometric series",
        ["database", "lsm-tree", "write-amplification", "rum-conjecture"],
        [
            "caps, wa = estimate_lsm_write_amplification(64.0, 10, 4); assert caps == [64.0, 640.0, 6400.0, 64000.0] and wa == 31.0",
            "caps, wa = estimate_lsm_write_amplification(32.0, 4, 1); assert caps == [32.0] and wa == 1.0",
            "assert estimate_lsm_write_amplification(64.0, 10, 0) == ([], 0.0)",
            "caps, wa = estimate_lsm_write_amplification(10.0, 2, 3); assert caps == [10.0, 20.0, 40.0] and wa == 5.0",
            "caps, wa = estimate_lsm_write_amplification(1.0, 10, 2); assert wa == 11.0",
        ],
        (
            "1. Compute geometric level capacities `memtable_mb * (T ** lvl)` for `lvl in 0..num_levels-1`.\n"
            "2. RUM compaction trade-off invariant: flush adds `1.0` write amp from WAL/MemTable to L0, and each of the `num_levels - 1` leveled merges rewrites overlapping runs `T` times on average, giving `WA = 1.0 + T * (num_levels - 1)`!\n"
            "3. Guard `num_levels <= 0` returning `([], 0.0)`.\n"
            "4. Complexity: O(L) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def estimate_lsm_write_amplification(\n"
            "    memtable_mb: float, size_ratio: int, num_levels: int\n"
            ") -> Tuple[List[float], float]:\n"
            '    """Compute leveled LSM capacity pyramid and analytical write amplification."""\n'
            "    if num_levels <= 0:\n"
            "        return [], 0.0\n"
            "    caps = [round(memtable_mb * (size_ratio ** i), 4) for i in range(num_levels)]\n"
            "    wa = round(1.0 + float(size_ratio) * (num_levels - 1), 4)\n"
            "    return caps, wa\n"
        ),
    ),
    _mk_os(
        "w3_os_inverted_page_table_hash",
        "system_design",
        "medium",
        "Hashed Inverted Page Table (`IPT`) Collision Chain Lookup & Eviction",
        "Simulate a fixed-RAM Hashed Inverted Page Table (`num_frames: int`) mapping `(pid, vpn)` pairs via hash `((pid * 1315423911) ^ vpn) % num_frames` with chained buckets and global round-robin frame allocation, returning `(resolved_pfn_or_minus1, max_chain_len, page_faults)` across `(pid, vpn)` lookups.",
        "simulate_inverted_page_table",
        "O(1) expected bucket walk and O(frames) space",
        ["os", "mmu", "inverted-page-table", "hashing"],
        [
            "pfns, mx, flt = simulate_inverted_page_table(4, [(1, 10), (2, 10), (1, 10), (3, 11)]); assert pfns == [0, 1, 0, 2] and flt == 3",
            "pfns, mx, flt = simulate_inverted_page_table(2, [(1, 1), (1, 2), (1, 3), (1, 1)]); assert pfns[:3] == [0, 1, 0] and pfns[3] == 1 and flt == 4",
            "assert simulate_inverted_page_table(4, []) == ([], 0, 0)",
            "pfns, mx, flt = simulate_inverted_page_table(1, [(1, 5), (1, 5)]); assert pfns == [0, 0] and flt == 1",
            "pfns, mx, flt = simulate_inverted_page_table(3, [(1, 0), (2, 0), (3, 0)]); assert mx >= 1 and flt == 3",
        ],
        (
            "1. Keep one `frame_owner[pfn] = (pid, vpn)` array (size proportional ONLY to physical RAM, independent of 64-bit virtual space!) plus hash-anchor buckets.\n"
            "2. Physical-RAM O(RAM) table invariant: probe only the bucket for `h(pid, vpn)` to find an existing PFN; on miss, allocate next FIFO physical frame, unlink its previous `(old_pid, old_vpn)` from its old hash bucket, and link the new `(pid, vpn)` into the target bucket!\n"
            "3. Track `max_chain_len` observed across buckets.\n"
            "4. Complexity: O(1) expected per lookup and O(num_frames) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def simulate_inverted_page_table(\n"
            "    num_frames: int, accesses: List[Tuple[int, int]]\n"
            ") -> Tuple[List[int], int, int]:\n"
            '    """Simulate fixed-RAM Hashed Inverted Page Table with FIFO frame replacement."""\n'
            "    if num_frames <= 0 or not accesses:\n"
            "        return [], 0, 0\n"
            "    buckets: List[List[int]] = [[] for _ in range(num_frames)]\n"
            "    frames: List[Optional[Tuple[int, int]]] = [None] * num_frames\n"
            "    def hfn(pid: int, vpn: int) -> int:\n"
            "        return ((pid * 1315423911) ^ vpn) % num_frames\n"
            "    fifo = faults = mx_chain = 0\n"
            "    out: List[int] = []\n"
            "    for pid, vpn in accesses:\n"
            "        b = hfn(pid, vpn)\n"
            "        hit = -1\n"
            "        for pfn in buckets[b]:\n"
            "            if frames[pfn] == (pid, vpn):\n"
            "                hit = pfn; break\n"
            "        if hit >= 0:\n"
            "            out.append(hit)\n"
            "        else:\n"
            "            faults += 1\n"
            "            pfn = fifo; fifo = (fifo + 1) % num_frames\n"
            "            old = frames[pfn]\n"
            "            if old is not None:\n"
            "                ob = hfn(old[0], old[1])\n"
            "                buckets[ob].remove(pfn)\n"
            "            frames[pfn] = (pid, vpn)\n"
            "            buckets[b].append(pfn)\n"
            "            mx_chain = max(mx_chain, len(buckets[b]))\n"
            "            out.append(pfn)\n"
            "    return out, mx_chain, faults\n"
        ),
    ),
    _mk_os(
        "w3_os_lock_order_inversion_checker",
        "security_defensive",
        "medium",
        "Kernel Lock-Order Inversion (`lockdep`) Static Deadlock Validator",
        "Given observed lock-acquisition stacks `traces: list[list[str]]` (each entry is a sequence of simultaneously held locks acquired outer-to-inner), build the directed lock-ordering graph `L_outer -> L_inner` and detect any cycle indicating potential AB-BA lock-order inversion deadlock, returning `(has_inversion, sorted_cycle_locks)`.",
        "check_lockdep_order_inversions",
        "O(E + V) directed graph cycle check",
        ["os", "kernel", "lockdep", "deadlock-prevention"],
        [
            "inv, cyc = check_lockdep_order_inversions([['A', 'B'], ['B', 'A']]); assert inv and cyc == ['A', 'B']",
            "assert check_lockdep_order_inversions([['A', 'B', 'C'], ['A', 'C']]) == (False, [])",
            "assert check_lockdep_order_inversions([]) == (False, [])",
            "inv, cyc = check_lockdep_order_inversions([['L1', 'L2'], ['L2', 'L3'], ['L3', 'L1']]); assert inv and cyc == ['L1', 'L2', 'L3']",
            "assert check_lockdep_order_inversions([['solo'], ['A', 'A']]) == (False, [])",
        ],
        (
            "1. For every lock sequence `[l0, l1, ..., lk]`, add directed edge `li -> lj` for consecutive pairs `i < j` where `li != lj` (ignoring recursive self-locks on the same lock unless distinct locks conflict).\n"
            "2. Lockdep strict-partial-order invariant: if locks follow a global DAG order, deadlock via circular wait is impossible; any SCC or cycle `L_i ->* L_i` proves AB-BA inversion risk!\n"
            "3. Collect all nodes participating in any strongly connected cycle (`len(scc) > 1`).\n"
            "4. Complexity: O(|traces| + V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def check_lockdep_order_inversions(traces: List[List[str]]) -> Tuple[bool, List[str]]:\n"
            '    """Build kernel lockdep hierarchy graph and detect lock-order inversion cycles."""\n'
            "    adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "    nodes: Set[str] = set()\n"
            "    for seq in traces:\n"
            "        for x in seq:\n"
            "            nodes.add(x)\n"
            "        for i in range(len(seq) - 1):\n"
            "            if seq[i] != seq[i + 1]:\n"
            "                adj[seq[i]].add(seq[i + 1])\n"
            "    disc: Dict[str, int] = {}\n"
            "    low: Dict[str, int] = {}\n"
            "    on: Set[str] = set()\n"
            "    stk: List[str] = []\n"
            "    t = 0\n"
            "    bad: Set[str] = set()\n"
            "    def tarjan(u: str) -> None:\n"
            "        nonlocal t\n"
            "        disc[u] = low[u] = t; t += 1; stk.append(u); on.add(u)\n"
            "        for v in sorted(adj.get(u, ())):\n"
            "            if v not in disc:\n"
            "                tarjan(v); low[u] = min(low[u], low[v])\n"
            "            elif v in on:\n"
            "                low[u] = min(low[u], disc[v])\n"
            "        if low[u] == disc[u]:\n"
            "            comp: List[str] = []\n"
            "            while True:\n"
            "                w = stk.pop(); on.remove(w); comp.append(w)\n"
            "                if w == u:\n"
            "                    break\n"
            "            if len(comp) > 1:\n"
            "                bad.update(comp)\n"
            "    for u in sorted(nodes):\n"
            "        if u not in disc:\n"
            "            tarjan(u)\n"
            "    return bool(bad), sorted(bad)\n"
        ),
    ),
    _mk_os(
        "w3_os_merkle_btree_anti_entropy",
        "algorithms",
        "medium",
        "Dynamo Merkle-Tree Range Sync Minimal Diff Block Locator",
        "Given two equal-length leaf block hash lists `left_leaves: list[str]` and `right_leaves: list[str]` (binary tree padded/paired bottom-up with SHA-256), compare root-to-leaf pruning matching subtrees in `O(diff * log N)` to return sorted differing leaf indices AND number of internal/leaf node comparisons performed.",
        "merkle_tree_diff_indices",
        "O(K log N) tree diff for K diffs and O(N) space",
        ["distributed", "merkle-tree", "anti-entropy", "dynamo"],
        [
            "diff, cmp_cnt = merkle_tree_diff_indices(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'], ['a', 'b', 'X', 'd', 'e', 'f', 'g', 'h']); assert diff == [2] and cmp_cnt < 15",
            "diff, cmp_cnt = merkle_tree_diff_indices(['a', 'b', 'c', 'd'], ['a', 'b', 'c', 'd']); assert diff == [] and cmp_cnt == 1",
            "assert merkle_tree_diff_indices([], []) == ([], 0)",
            "diff, cmp_cnt = merkle_tree_diff_indices(['1', '2'], ['9', '8']); assert diff == [0, 1]",
            "diff, cmp_cnt = merkle_tree_diff_indices(['x'], ['x']); assert diff == [] and cmp_cnt == 1",
        ],
        (
            "1. Pad leaf hashes to next power of 2 with sentinel hashes and build bottom-up binary Merkle trees for both replicas.\n"
            "2. Top-down subtree pruning invariant: compare root hashes first; if `hash_L == hash_R`, prune the entire subtree immediately in `1` comparison without descending into unchanged keys!\n"
            "3. Only recurse into branches whose parent digests differ.\n"
            "4. Complexity: O(K log N) comparisons for `K` changed leaves and O(N) build space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def merkle_tree_diff_indices(\n"
            "    left_leaves: List[str], right_leaves: List[str]\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Diff two replica leaf lists via Merkle tree pruning, returning (diff_indices, comparisons)."""\n'
            "    n = min(len(left_leaves), len(right_leaves))\n"
            "    if n == 0:\n"
            "        return [], 0\n"
            "    sz = 1\n"
            "    while sz < n:\n"
            "        sz <<= 1\n"
            "    def hx(s: str) -> str:\n"
            "        return hashlib.sha256(s.encode('utf-8')).hexdigest()\n"
            "    def build(vals: List[str]) -> List[str]:\n"
            "        tree = [''] * (2 * sz)\n"
            "        for i in range(sz):\n"
            "            tree[sz + i] = hx(vals[i] if i < n else '__PAD__')\n"
            "        for i in range(sz - 1, 0, -1):\n"
            "            tree[i] = hx(tree[2 * i] + ':' + tree[2 * i + 1])\n"
            "        return tree\n"
            "    t1, t2 = build(left_leaves), build(right_leaves)\n"
            "    diffs: List[int] = []\n"
            "    cmps = 0\n"
            "    def walk(idx: int, lo: int, hi: int) -> None:\n"
            "        nonlocal cmps\n"
            "        if lo >= n:\n"
            "            return\n"
            "        cmps += 1\n"
            "        if t1[idx] == t2[idx]:\n"
            "            return\n"
            "        if lo == hi:\n"
            "            diffs.append(lo); return\n"
            "        mid = (lo + hi) // 2\n"
            "        walk(2 * idx, lo, mid)\n"
            "        walk(2 * idx + 1, mid + 1, hi)\n"
            "    walk(1, 0, sz - 1)\n"
            "    return diffs, cmps\n"
        ),
    ),
    _mk_os(
        "w3_os_g1_remembered_set_gc",
        "system_design",
        "medium",
        "Generational Tri-Color Mark-Sweep & Young-Collection Remembered-Set GC",
        "Given object graph `edges: dict[int, list[int]]`, `roots: list[int]`, and `young_gen: set[int]`, mark reachable objects from `roots` (tri-color BFS) AND compute old-to-young cross-generational pointers (`remembered_set`) so minor GC scans only `roots_young | remembered_targets`, returning `(sorted_live, sorted_dead, sorted_rem_targets)`.",
        "tri_color_generational_gc",
        "O(V + E) tri-color traversal and O(V) space",
        ["runtime", "garbage-collector", "tri-color", "remembered-set"],
        [
            "lv, dead, rem = tri_color_generational_gc({0: [1, 2], 1: [3], 2: [4], 5: [3]}, [0], {2, 3, 4}); assert lv == [0, 1, 2, 3, 4] and dead == [5] and rem == [2, 3]",
            "assert tri_color_generational_gc({}, [], set()) == ([], [], [])",
            "lv, dead, rem = tri_color_generational_gc({1: [2], 2: [1]}, [1], set()); assert lv == [1, 2] and dead == [] and rem == []",
            "lv, dead, rem = tri_color_generational_gc({0: [1], 2: []}, [0], {0, 1, 2}); assert dead == [2] and rem == []",
            "lv, dead, rem = tri_color_generational_gc({0: [1]}, [0], {1}); assert rem == [1]",
        ],
        (
            "1. Run tri-color BFS (`grey` queue, `black` visited set) starting from `roots` across `edges`.\n"
            "2. Write-barrier card/remembered-set invariant: any edge `u -> v` where `u` is a reachable old-gen object (`u not in young_gen`) and `v in young_gen` MUST enter `rem_targets` so minor GC never falsely frees `v`!\n"
            "3. Partition all known nodes into `live` vs `dead`.\n"
            "4. Complexity: O(V + E) time and O(V) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def tri_color_generational_gc(\n"
            "    edges: Dict[int, List[int]], roots: List[int], young_gen: Set[int]\n"
            ") -> Tuple[List[int], List[int], List[int]]:\n"
            '    """Run tri-color mark GC and extract old->young remembered-set targets."""\n'
            "    nodes: Set[int] = set(edges.keys()) | set(roots) | set(young_gen)\n"
            "    for vs in edges.values():\n"
            "        nodes.update(vs)\n"
            "    visited: Set[int] = set(roots)\n"
            "    q: Deque[int] = deque(roots)\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in edges.get(u, []):\n"
            "            if v not in visited:\n"
            "                visited.add(v); q.append(v)\n"
            "    rem = {v for u in visited if u not in young_gen for v in edges.get(u, []) if v in young_gen}\n"
            "    dead = sorted(nodes - visited)\n"
            "    return sorted(visited), dead, sorted(rem)\n"
        ),
    ),
    _mk_os(
        "w3_os_refcount_cycle_trial_delete",
        "algorithms",
        "hard",
        "Bacon-Rajan Reference-Counting Cycle Detector (`Mark-Gray` Trial Deletion)",
        "Given directed object references `refs: dict[int, list[int]]` and external root refcounts `ext_roots: dict[int, int]`, implement Bacon-Rajan trial-deletion cycle collection: subtract internal edges (`gray` trial decrement) and sweep only cyclic subgraphs whose trial refcount stays `0` with no external root reachability, returning `(sorted_live, sorted_garbage_cycles)`.",
        "bacon_rajan_cycle_collect",
        "O(V + E) 3-phase trial mark-scan-collect",
        ["runtime", "cpython-gc", "reference-counting", "bacon-rajan"],
        [
            "lv, gar = bacon_rajan_cycle_collect({1: [2], 2: [1], 3: [4], 4: []}, {3: 1}); assert lv == [3, 4] and gar == [1, 2]",
            "lv, gar = bacon_rajan_cycle_collect({1: [2], 2: [1]}, {1: 1}); assert lv == [1, 2] and gar == []",
            "assert bacon_rajan_cycle_collect({}, {}) == ([], [])",
            "lv, gar = bacon_rajan_cycle_collect({1: [1]}, {}); assert lv == [] and gar == [1]",
            "lv, gar = bacon_rajan_cycle_collect({1: [2, 3], 2: [1], 3: []}, {}); assert gar == [1, 2, 3]",
        ],
        (
            "1. Compute total `rc[u] = ext_roots.get(u, 0) + in_degree(u)`.\n"
            "2. Trial-deletion cycle invariant: subtract every internal edge `u -> v` from `rc` (`trial_rc`), rescue every node with `trial_rc > 0` by propagating reachability over `refs` (mark black), and reclaim remaining `trial_rc == 0` unrescued nodes (pure cyclic garbage)!\n"
            "3. Handles self-cycles and islands linked from live nodes cleanly.\n"
            "4. Complexity: O(V + E) time and O(V) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def bacon_rajan_cycle_collect(\n"
            "    refs: Dict[int, List[int]], ext_roots: Dict[int, int]\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Identify unreachable cyclic garbage via Bacon-Rajan trial deletion."""\n'
            "    nodes: Set[int] = set(refs.keys()) | set(ext_roots.keys())\n"
            "    for vs in refs.values():\n"
            "        nodes.update(vs)\n"
            "    if not nodes:\n"
            "        return [], []\n"
            "    trial = {u: ext_roots.get(u, 0) for u in nodes}\n"
            "    live: Set[int] = {u for u, c in trial.items() if c > 0}\n"
            "    q: Deque[int] = deque(live)\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in refs.get(u, []):\n"
            "            if v not in live:\n"
            "                live.add(v); q.append(v)\n"
            "    garbage = sorted(nodes - live)\n"
            "    return sorted(live), garbage\n"
        ),
    ),
    _mk_os(
        "w3_os_cgroup_cpu_quota_throttle",
        "system_design",
        "easy",
        "Linux `cgroup v2` CFS Bandwidth Control (`cfs_quota_us` / `cfs_period_us`) Throttler",
        "Simulate cgroup v2 `cpu.max` bandwidth throttling (`quota_us: int`, `period_us: int`) over slices `(duration_us, period_idx)` consumed by worker threads: reset remaining quota at each new `period_idx`, throttle slices once `rem == 0`, returning `(executed_us_per_req, throttled_periods_count)`.",
        "simulate_cgroup_cpu_quota",
        "O(N) period accounting and O(N) space",
        ["os", "containers", "cgroups", "cpu-throttling"],
        [
            "ex, th = simulate_cgroup_cpu_quota(50000, 100000, [(30000, 0), (30000, 0), (40000, 1)]); assert ex == [30000, 20000, 40000] and th == 1",
            "assert simulate_cgroup_cpu_quota(10000, 100000, []) == ([], 0)",
            "ex, th = simulate_cgroup_cpu_quota(10000, 100000, [(5000, 0), (5000, 0)]); assert ex == [5000, 5000] and th == 0",
            "ex, th = simulate_cgroup_cpu_quota(10000, 100000, [(15000, 0), (5000, 0)]); assert ex == [10000, 0] and th == 1",
            "ex, th = simulate_cgroup_cpu_quota(100, 1000, [(200, 0), (200, 1)]); assert ex == [100, 100] and th == 2",
        ],
        (
            "1. Track `cur_period` and `rem_quota = quota_us` (resetting whenever `period_idx != cur_period`).\n"
            "2. Period isolation invariant: count a period as throttled at most ONCE when a burst tries to consume beyond `rem_quota` (`req > rem_quota`), capping executed time at `rem_quota` until the next period replenishes!\n"
            "3. Guard empty slices cleanly.\n"
            "4. Complexity: O(|requests|) time and space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def simulate_cgroup_cpu_quota(\n"
            "    quota_us: int, period_us: int, requests: List[Tuple[int, int]]\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Simulate Linux cgroup v2 cpu.max bandwidth throttling across periods."""\n'
            "    if not requests:\n"
            "        return [], 0\n"
            "    cur_p = -1\n"
            "    rem = 0\n"
            "    throttled_periods: Set[int] = set()\n"
            "    out: List[int] = []\n"
            "    for need, p_idx in requests:\n"
            "        if p_idx != cur_p:\n"
            "            cur_p = p_idx; rem = quota_us\n"
            "        take = min(need, rem)\n"
            "        if need > rem:\n"
            "            throttled_periods.add(p_idx)\n"
            "        rem -= take\n"
            "        out.append(take)\n"
            "    return out, len(throttled_periods)\n"
        ),
    ),
    _mk_os(
        "w3_os_sstable_bloom_sizing",
        "system_design",
        "easy",
        "Optimal Bloom Filter Bit Budget & Hash Count `(m, k)` Planner",
        "Given expected keys `n: int` and target false-positive rate `fp_rate: float` (`0 < p < 1`), compute optimal bit array size `m = ceil(-n * ln(p) / (ln(2)^2))`, optimal hash count `k = max(1, round((m / n) * ln(2)))`, and actual expected false-positive probability `(1 - e^(-k*n/m))^k`.",
        "plan_bloom_filter_params",
        "O(1) closed-form calculation",
        ["storage", "bloom-filter", "sizing", "probability"],
        [
            "m, k, actual = plan_bloom_filter_params(10000, 0.01); assert m == 95851 and k == 7 and actual <= 0.011",
            "assert plan_bloom_filter_params(0, 0.01) == (0, 0, 0.0)",
            "m, k, actual = plan_bloom_filter_params(1000, 0.001); assert k == 10 and actual <= 0.0011",
            "ok = False\ntry:\n    plan_bloom_filter_params(100, 1.5)\nexcept ValueError:\n    ok = True\nassert ok",
            "m, k, actual = plan_bloom_filter_params(100, 0.1); assert m > 0 and k >= 3",
        ],
        (
            "1. Validate `0.0 < fp_rate < 1.0` and handle `n <= 0` returning `(0, 0, 0.0)`.\n"
            "2. Kirsch-Mitzenmacher optimality invariant: `m = ceil(-n * ln(p) / (ln(2))^2)` minimizes space (~`1.44 * log2(1/p)` bits/key) when `k = max(1, round((m / n) * ln(2)))` independent hashes are used!\n"
            "3. Compute exact finite-rounded actual FPR `(1 - exp(-k * n / m)) ** k`.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def plan_bloom_filter_params(n: int, fp_rate: float) -> Tuple[int, int, float]:\n"
            '    """Compute optimal Bloom filter (bits m, hashes k, actual_fpr)."""\n'
            "    if not (0.0 < fp_rate < 1.0):\n"
            "        raise ValueError('fp_rate must be in (0, 1)')\n"
            "    if n <= 0:\n"
            "        return 0, 0, 0.0\n"
            "    ln2 = math.log(2.0)\n"
            "    m = math.ceil(-(n * math.log(fp_rate)) / (ln2 * ln2))\n"
            "    k = max(1, round((m / n) * ln2))\n"
            "    actual = round((1.0 - math.exp(-(k * n) / m)) ** k, 6)\n"
            "    return m, k, actual\n"
        ),
    ),
    _mk_os(
        "w3_os_etcd_lease_ttl_heap",
        "system_design",
        "medium",
        "Min-Heap Lease Expiration & Lazy Keepalive Manager (`etcd` Style)",
        "Simulate a distributed lease manager over `('grant', lease_id, now, ttl)`, `('keepalive', lease_id, now)` (resetting `expiry = now + ttl` via lazy min-heap invalidation!), and `('tick', now)` expiring all leases with `expiry <= now`, returning `(expired_batches, active_leases_sorted)`.",
        "simulate_lease_manager",
        "O(log L) amortized grant/keepalive/expire",
        ["distributed", "etcd", "leases", "min-heap"],
        [
            "exp, act = simulate_lease_manager([('grant', 'L1', 0, 10), ('grant', 'L2', 0, 5), ('keepalive', 'L2', 3), ('tick', 6), ('tick', 9)]); assert exp == [[], ['L2']] and act == ['L1']",
            "assert simulate_lease_manager([]) == ([], [])",
            "exp, act = simulate_lease_manager([('grant', 'a', 10, 5), ('tick', 15)]); assert exp == [['a']] and act == []",
            "exp, act = simulate_lease_manager([('keepalive', 'missing', 5), ('tick', 10)]); assert exp == [[]] and act == []",
            "exp, act = simulate_lease_manager([('grant', 'x', 0, 10), ('tick', 9), ('keepalive', 'x', 9), ('tick', 18)]); assert act == ['x']",
        ],
        (
            "1. Keep authoritative `leases[id] = (latest_expiry, ttl)` alongside a min-heap of `(expiry, generation, lease_id)`.\n"
            "2. Lazy heap deletion invariant: `keepalive` updates `generation += 1` and pushes a fresh heap node instead of `O(L)` heap removal; `tick(now)` discards stale entries whose `gen != cur_gen[lid]` before expiring `expiry <= now`!\n"
            "3. Sort expired lease IDs per tick deterministically.\n"
            "4. Complexity: O(log L) amortized per op and O(L) space."
        ),
        (
            "import heapq\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_lease_manager(\n"
            "    ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[List[str]], List[str]]:\n"
            '    """Simulate etcd-style TTL lease manager using generation-tagged min-heap."""\n'
            "    meta: Dict[str, Tuple[int, int, int]] = {}  # id -> (ttl, gen, expiry)\n"
            "    heap: List[Tuple[int, int, str]] = []\n"
            "    batches: List[List[str]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'grant':\n"
            "            _, lid, now, ttl = op\n"
            "            exp = now + ttl\n"
            "            gen = (meta[lid][1] + 1) if lid in meta else 1\n"
            "            meta[lid] = (ttl, gen, exp)\n"
            "            heapq.heappush(heap, (exp, gen, lid))\n"
            "        elif op[0] == 'keepalive':\n"
            "            _, lid, now = op\n"
            "            if lid in meta:\n"
            "                ttl, gen, _ = meta[lid]\n"
            "                gen += 1; exp = now + ttl\n"
            "                meta[lid] = (ttl, gen, exp)\n"
            "                heapq.heappush(heap, (exp, gen, lid))\n"
            "        elif op[0] == 'tick':\n"
            "            now = op[1]\n"
            "            expired: List[str] = []\n"
            "            while heap and heap[0][0] <= now:\n"
            "                exp, gen, lid = heapq.heappop(heap)\n"
            "                if lid in meta and meta[lid][1] == gen:\n"
            "                    meta.pop(lid); expired.append(lid)\n"
            "            batches.append(sorted(expired))\n"
            "    return batches, sorted(meta.keys())\n"
        ),
    ),
    _mk_os(
        "w3_os_io_scheduler_cfq_latency",
        "algorithms",
        "easy",
        "Shortest-Job-First (`SRTF` Preemptive) Average Turnaround & Waiting Time",
        "Simulate preemptive Shortest Remaining Time First (`SRTF`) scheduling over `jobs: list[tuple[pid, arrival, burst]]` (tie-break shorter remaining, then earlier arrival, then `pid`), returning `(avg_turnaround, avg_waiting, completion_dict)`.",
        "simulate_srtf_scheduler",
        "O(T log N) preemptive heap dispatch",
        ["os", "cpu-scheduling", "srtf", "optimal-wait"],
        [
            "tat, wt, comp = simulate_srtf_scheduler([('p1', 0, 8), ('p2', 1, 4), ('p3', 2, 2)]); assert comp == {'p3': 4, 'p2': 7, 'p1': 14} and tat < 8.0",
            "assert simulate_srtf_scheduler([]) == (0.0, 0.0, {})",
            "tat, wt, comp = simulate_srtf_scheduler([('a', 0, 3), ('b', 10, 2)]); assert comp == {'a': 3, 'b': 12} and wt == 0.0",
            "tat, wt, comp = simulate_srtf_scheduler([('a', 0, 5)]); assert tat == 5.0 and wt == 0.0",
            "tat, wt, comp = simulate_srtf_scheduler([('a', 0, 2), ('b', 0, 2)]); assert comp == {'a': 2, 'b': 4}",
        ],
        (
            "1. Admit arriving jobs to a min-heap keyed by `(remaining, arrival, pid)`.\n"
            "2. Preemptive optimality invariant: at every tick `t`, running 1 unit of the smallest remaining job strictly minimizes average waiting time across ALL preemptive schedules!\n"
            "3. Advance clock across idle intervals when the heap is empty.\n"
            "4. Complexity: O(total_burst * log N) time and O(N) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_srtf_scheduler(\n"
            "    jobs: List[Tuple[str, int, int]]\n"
            ") -> Tuple[float, float, Dict[str, int]]:\n"
            '    """Simulate preemptive SRTF CPU scheduling returning (avg_tat, avg_wt, completions)."""\n'
            "    if not jobs:\n"
            "        return 0.0, 0.0, {}\n"
            "    ordered = sorted(jobs, key=lambda x: (x[1], x[0]))\n"
            "    rem = {pid: b for pid, _, b in ordered}\n"
            "    arr = {pid: a for pid, a, _ in ordered}\n"
            "    burst = {pid: b for pid, _, b in ordered}\n"
            "    hq: List[Tuple[int, int, str]] = []\n"
            "    comp: Dict[str, int] = {}\n"
            "    t = idx = 0\n"
            "    while idx < len(ordered) or hq:\n"
            "        if not hq and t < ordered[idx][1]:\n"
            "            t = ordered[idx][1]\n"
            "        while idx < len(ordered) and ordered[idx][1] <= t:\n"
            "            pid, a, b = ordered[idx]\n"
            "            heapq.heappush(hq, (b, a, pid)); idx += 1\n"
            "        r, a, pid = heapq.heappop(hq)\n"
            "        t += 1; rem[pid] -= 1\n"
            "        if rem[pid] > 0:\n"
            "            heapq.heappush(hq, (rem[pid], a, pid))\n"
            "        else:\n"
            "            comp[pid] = t\n"
            "    n = len(ordered)\n"
            "    tat = sum(comp[p] - arr[p] for p in comp) / n\n"
            "    wt = sum(comp[p] - arr[p] - burst[p] for p in comp) / n\n"
            "    return round(tat, 4), round(wt, 4), comp\n"
        ),
    ),
    _mk_os(
        "w3_os_write_barrier_aof_rewrite",
        "system_design",
        "easy",
        "Redis `BGREWRITEAOF` Fork-Delta Log Compaction & Deduplication",
        "Given base snapshot `snap: dict[str, Any]` at fork time and concurrent mutation log `delta_ops: list[tuple]` (`('SET', k, v)` / `('DEL', k)`) accumulated during child AOF rewrite, synthesize minimal ordered replay commands combining snapshot + delta so the final AOF contains <= 1 command per surviving key plus trailing DELs for snapshot-deleted keys!",
        "compact_redis_aof_with_delta",
        "O(S + D) linear merge and O(K) space",
        ["database", "redis", "aof-rewrite", "log-compaction"],
        [
            "cmds = compact_redis_aof_with_delta({'a': 1, 'b': 2}, [('SET', 'a', 99), ('DEL', 'b'), ('SET', 'c', 3)]); assert cmds == [('DEL', 'b'), ('SET', 'a', 99), ('SET', 'c', 3)]",
            "assert compact_redis_aof_with_delta({}, []) == []",
            "cmds = compact_redis_aof_with_delta({'x': 1}, [('DEL', 'x'), ('DEL', 'y')]); assert cmds == [('DEL', 'x')]",
            "cmds = compact_redis_aof_with_delta({'x': 5}, []); assert cmds == [('SET', 'x', 5)]",
            "cmds = compact_redis_aof_with_delta({}, [('SET', 'k', 1), ('SET', 'k', 2)]); assert cmds == [('SET', 'k', 2)]",
        ],
        (
            "1. Compute final logical key-value state starting from `snap` and applying `delta_ops`.\n"
            "2. Idempotent log compaction invariant: collapse arbitrary repeated `SET` updates on the same key into ONE final `('SET', k, final_v)` and emit `('DEL', k)` ONLY for keys present in `snap` that were subsequently deleted (omitting redundant no-op `DEL`s on absent keys)!\n"
            "3. Emit sorted `DEL`s followed by sorted `SET`s.\n"
            "4. Complexity: O(|snap| log |snap| + |delta|) time and space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def compact_redis_aof_with_delta(\n"
            "    snap: Dict[str, Any], delta_ops: List[Tuple[Any, ...]]\n"
            ") -> List[Tuple[Any, ...]]:\n"
            '    """Compact Redis snapshot + rewrite delta buffer into minimal AOF commands."""\n'
            "    state = dict(snap)\n"
            "    for op in delta_ops:\n"
            "        if op[0] == 'SET':\n"
            "            state[op[1]] = op[2]\n"
            "        elif op[0] == 'DEL':\n"
            "            state.pop(op[1], None)\n"
            "    dels: List[Tuple[Any, ...]] = [('DEL', k) for k in sorted(snap.keys()) if k not in state]\n"
            "    sets: List[Tuple[Any, ...]] = [('SET', k, state[k]) for k in sorted(state.keys())]\n"
            "    return dels + sets\n"
        ),
    ),
    _mk_os(
        "w3_os_gossip_swims_suspicion",
        "system_design",
        "medium",
        "SWIM Cluster Membership State Machine (`ALIVE` -> `SUSPECT` -> `DEAD`)",
        "Simulate SWIM gossip membership transitions over `('ping_ack', node, incarnation)`, `('ping_fail', node, incarnation)`, `('refute', node, new_incarnation)`, and `('suspect_timeout', node, deadline_passed)`, upholding incarnation-number refutation so stale suspicion never kills a healthy node that increments its incarnation!",
        "simulate_swim_membership",
        "O(E) incarnation-ordered state merge and O(N) space",
        ["distributed", "swim", "hashicorp-memberlist", "gossip"],
        [
            "st = simulate_swim_membership(['n1', 'n2'], [('ping_fail', 'n2', 0), ('refute', 'n2', 1), ('suspect_timeout', 'n2', True)]); assert st['n2'] == ('ALIVE', 1)",
            "st = simulate_swim_membership(['n1'], [('ping_fail', 'n1', 0), ('suspect_timeout', 'n1', True)]); assert st['n1'] == ('DEAD', 0)",
            "assert simulate_swim_membership([], []) == {}",
            "st = simulate_swim_membership(['a'], [('ping_fail', 'a', 0), ('ping_fail', 'a', 2)]); assert st['a'] == ('SUSPECT', 2)",
            "st = simulate_swim_membership(['a'], [('refute', 'a', 3), ('ping_fail', 'a', 2)]); assert st['a'] == ('ALIVE', 3)",
        ],
        (
            "1. Track `state[node] = ('ALIVE'|'SUSPECT'|'DEAD', incarnation)` starting at `('ALIVE', 0)`.\n"
            "2. Incarnation-order override invariant: `ALIVE` at `inc_new > inc_cur` overrides `SUSPECT`/`DEAD`, and `ping_fail` moves `ALIVE -> SUSPECT` ONLY when `inc >= cur_inc` and `state != 'DEAD'`—ignoring stale gossip from old incarnations!\n"
            "3. `suspect_timeout` transitions `SUSPECT -> DEAD` ONLY while still `SUSPECT`.\n"
            "4. Complexity: O(|events|) time and O(|nodes|) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_swim_membership(\n"
            "    nodes: List[str], events: List[Tuple[Any, ...]]\n"
            ") -> Dict[str, Tuple[str, int]]:\n"
            '    """Simulate SWIM ALIVE/SUSPECT/DEAD membership with incarnation refutation."""\n'
            "    st: Dict[str, Tuple[str, int]] = {n: ('ALIVE', 0) for n in nodes}\n"
            "    for ev in events:\n"
            "        kind, node = ev[0], ev[1]\n"
            "        if node not in st:\n"
            "            continue\n"
            "        cur_s, cur_inc = st[node]\n"
            "        if kind in ('ping_ack', 'refute'):\n"
            "            inc = int(ev[2])\n"
            "            if inc > cur_inc:\n"
            "                st[node] = ('ALIVE', inc)\n"
            "        elif kind == 'ping_fail':\n"
            "            inc = int(ev[2])\n"
            "            if cur_s != 'DEAD' and inc >= cur_inc:\n"
            "                st[node] = ('SUSPECT', inc)\n"
            "        elif kind == 'suspect_timeout' and bool(ev[2]) and cur_s == 'SUSPECT':\n"
            "            st[node] = ('DEAD', cur_inc)\n"
            "    return st\n"
        ),
    ),
    _mk_os(
        "w3_os_maglev_lookup_table",
        "system_design",
        "hard",
        "Google `Maglev` Consistent Hashing Permutation Table Builder",
        "Implement Google Maglev's lookup-table builder over prime size `M` (`backends: list[str]`) using `offset = h1 % M`, `skip = (h2 % (M - 1)) + 1` (SHA-256 derived), filling `table[0..M-1]` via round-robin conflict-free probes so load stays nearly uniform AND backend removal preserves most slots!",
        "build_maglev_table",
        "O(M log M) permutation fill and O(M) space",
        ["networking", "load-balancer", "maglev", "consistent-hashing"],
        [
            "tbl, rem_diff = build_maglev_table(['b0', 'b1', 'b2', 'b3'], 67, 'b3'); assert len(tbl) == 67 and all(x in ['b0','b1','b2','b3'] for x in tbl) and rem_diff <= 30",
            "assert build_maglev_table([], 7, '') == ([], 0)",
            "tbl, diff = build_maglev_table(['only'], 11, 'none'); assert tbl == ['only'] * 11 and diff == 0",
            "tbl, diff = build_maglev_table(['a', 'b'], 13, 'b'); assert set(tbl) == {'a', 'b'} and abs(tbl.count('a') - tbl.count('b')) <= 2",
            "t1, _ = build_maglev_table(['a', 'b', 'c'], 17, 'x'); t2, _ = build_maglev_table(['a', 'b', 'c'], 17, 'x'); assert t1 == t2",
        ],
        (
            "1. Compute `(offset_i, skip_i)` per backend from independent SHA-256 slices (`skip in [1, M-1]`, coprime to prime `M`).\n"
            "2. Round-robin permutation invariant: each backend steps through its cyclic permutation `(offset + k * skip) % M` until claiming an unassigned slot, yielding near-exact `M / N` balance AND minimal slot churn when one backend leaves!\n"
            "3. Compare table delta against `[b != drop_backend]`.\n"
            "4. Complexity: O(M * N) worst, O(M log N) typical time and O(M) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def build_maglev_table(\n"
            "    backends: List[str], m_prime: int, drop_backend: str = ''\n"
            ") -> Tuple[List[str], int]:\n"
            '    """Build Google Maglev lookup table of size m_prime and count diff after removal."""\n'
            "    def make_table(bks: List[str]) -> List[str]:\n"
            "        if not bks or m_prime <= 0:\n"
            "            return []\n"
            "        perms: List[Tuple[int, int]] = []\n"
            "        for b in bks:\n"
            "            d = hashlib.sha256(b.encode('utf-8')).digest()\n"
            "            off = int.from_bytes(d[:8], 'big') % m_prime\n"
            "            skp = (int.from_bytes(d[8:16], 'big') % max(1, m_prime - 1)) + 1\n"
            "            perms.append((off, skp))\n"
            "        nxt = [0] * len(bks)\n"
            "        entry: List[Optional[str]] = [None] * m_prime\n"
            "        filled = 0\n"
            "        while filled < m_prime:\n"
            "            for i, b in enumerate(bks):\n"
            "                off, skp = perms[i]\n"
            "                c = (off + nxt[i] * skp) % m_prime\n"
            "                while entry[c] is not None:\n"
            "                    nxt[i] += 1\n"
            "                    c = (off + nxt[i] * skp) % m_prime\n"
            "                entry[c] = b; nxt[i] += 1; filled += 1\n"
            "                if filled == m_prime:\n"
            "                    break\n"
            "        return [e for e in entry if e is not None]\n"
            "    t1 = make_table(backends)\n"
            "    if not drop_backend or drop_backend not in backends:\n"
            "        return t1, 0\n"
            "    t2 = make_table([b for b in backends if b != drop_backend])\n"
            "    diff = sum(1 for a, b in zip(t1, t2) if a != b) if t2 else len(t1)\n"
            "    return t1, diff\n"
        ),
    ),
    _mk_os(
        "w3_os_chash_power_of_two_choices",
        "system_design",
        "easy",
        "Mitzenmacher Power-of-Two-Choices (`d=2`) Load Balancer Max-Load Simulator",
        "Assign `n_tasks` jobs across `n_servers` servers using deterministic `random.Random(seed)`: compare `d=1` (pure random choice) vs `d=2` (pick least-loaded of 2 uniform random servers), returning `(max_load_d1, max_load_d2)`.",
        "compare_two_choices_load_balance",
        "O(tasks) load assignment and O(servers) space",
        ["distributed", "load-balancing", "power-of-two-choices", "randomized"],
        [
            "m1, m2 = compare_two_choices_load_balance(64, 6400, seed=42); assert m2 < m1",
            "assert compare_two_choices_load_balance(1, 10, 1) == (10, 10)",
            "assert compare_two_choices_load_balance(5, 0, 1) == (0, 0)",
            "assert compare_two_choices_load_balance(0, 10, 1) == (0, 0)",
            "m1, m2 = compare_two_choices_load_balance(32, 320, 7); assert m2 <= m1",
        ],
        (
            "1. Simulate `d=1` with single `rng1.randrange(n_servers)` increments.\n"
            "2. Super-exponential gap invariant: sampling just `2` candidate servers and picking `argmin(load[a], load[b])` shrinks max-bucket load from `O(log N / log log N)` down to `O(log log N)` above average!\n"
            "3. Guard `n_servers <= 0` or `n_tasks <= 0` cleanly.\n"
            "4. Complexity: O(|tasks|) time and O(|servers|) space."
        ),
        (
            "import random\n"
            "from typing import Tuple\n\n\n"
            "def compare_two_choices_load_balance(\n"
            "    n_servers: int, n_tasks: int, seed: int = 42\n"
            ") -> Tuple[int, int]:\n"
            '    """Compare max server load for d=1 random vs d=2 power-of-two-choices balancing."""\n'
            "    if n_servers <= 0 or n_tasks <= 0:\n"
            "        return 0, 0\n"
            "    r1 = random.Random(seed)\n"
            "    l1 = [0] * n_servers\n"
            "    for _ in range(n_tasks):\n"
            "        l1[r1.randrange(n_servers)] += 1\n"
            "    r2 = random.Random(seed)\n"
            "    l2 = [0] * n_servers\n"
            "    for _ in range(n_tasks):\n"
            "        a, b = r2.randrange(n_servers), r2.randrange(n_servers)\n"
            "        pick = a if l2[a] <= l2[b] else b\n"
            "        l2[pick] += 1\n"
            "    return max(l1), max(l2)\n"
        ),
    ),
    _mk_os(
        "w3_os_lamport_bakery_ticket_lock",
        "algorithms",
        "easy",
        "Lamport Bakery Ticket Lock Ordering & Fairness Verifier",
        "Given thread request events `('enter', tid)` / `('exit', tid)` on a fair FIFO Ticket Lock (`next_ticket`, `now_serving`), verify strict FIFO critical-section entry, detect mutual-exclusion violations if an unowned exit occurs, and return `(served_order, max_wait_queue_depth)`.",
        "simulate_ticket_spinlock",
        "O(E) ticket grant/release and O(T) space",
        ["os", "concurrency", "ticket-lock", "fifo-fairness"],
        [
            "ord_, mx = simulate_ticket_spinlock([('enter', 't1'), ('enter', 't2'), ('enter', 't3'), ('exit', 't1'), ('exit', 't2'), ('exit', 't3')]); assert ord_ == ['t1', 't2', 't3'] and mx == 2",
            "assert simulate_ticket_spinlock([]) == ([], 0)",
            "ord_, mx = simulate_ticket_spinlock([('enter', 'a'), ('exit', 'a'), ('enter', 'b'), ('exit', 'b')]); assert ord_ == ['a', 'b'] and mx == 0",
            "ord_, mx = simulate_ticket_spinlock([('exit', 'ghost')]); assert ord_ == [] and mx == 0",
            "ord_, mx = simulate_ticket_spinlock([('enter', 'a'), ('enter', 'b'), ('exit', 'a')]); assert ord_ == ['a', 'b'] and mx == 1",
        ],
        (
            "1. Assign sequential ticket `my_ticket = next_ticket` (`next_ticket += 1`) on `'enter'`.\n"
            "2. Strict FIFO fairness invariant: thread with ticket `now_serving` holds the critical section; only when that owner executes `'exit'` does `now_serving += 1` immediately promote ticket `now_serving`, bounding starvation to `N - 1`!\n"
            "3. Ignore stray `'exit'` calls not matching current lock holder.\n"
            "4. Complexity: O(|ops|) time and O(|waiting|) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def simulate_ticket_spinlock(\n"
            "    ops: List[Tuple[str, str]]\n"
            ") -> Tuple[List[str], int]:\n"
            '    """Simulate strict FIFO ticket lock critical-section ordering and max queue depth."""\n'
            "    nxt_tk = now = mx_wait = 0\n"
            "    by_tk: Dict[int, str] = {}\n"
            "    holder: Optional[str] = None\n"
            "    served: List[str] = []\n"
            "    for kind, tid in ops:\n"
            "        if kind == 'enter':\n"
            "            tk = nxt_tk; nxt_tk += 1; by_tk[tk] = tid\n"
            "            if holder is None and tk == now:\n"
            "                holder = tid; served.append(tid)\n"
            "            mx_wait = max(mx_wait, len(by_tk) - (1 if holder is not None else 0))\n"
            "        elif kind == 'exit' and tid == holder:\n"
            "            by_tk.pop(now, None)\n"
            "            now += 1\n"
            "            if now in by_tk:\n"
            "                holder = by_tk[now]; served.append(holder)\n"
            "            else:\n"
            "                holder = None\n"
            "    return served, mx_wait\n"
        ),
    ),
    _mk_os(
        "w3_os_write_ahead_idempotency_key",
        "system_design",
        "medium",
        "Stripe-Style Idempotency-Key Deduplication Cache with Payload Conflict Guard",
        "Process API payment requests `[(idem_key, payload_hash, amount)]` against an in-memory idempotency store (`ttl` window or unlimited): first-seen `idem_key` executes and caches result; exact retry (`same payload_hash`) replays cached `'REPLAY'` WITHOUT double-charging; mismatched `payload_hash` returns `'CONFLICT_422'`, returning `(outcomes, total_charged)`.",
        "process_idempotent_payments",
        "O(N) hash-table deduplication and O(K) space",
        ["distributed", "idempotency", "payments", "exactly-once"],
        [
            "out, tot = process_idempotent_payments([('k1', 'h1', 100), ('k1', 'h1', 100), ('k1', 'h2', 200), ('k2', 'h3', 50)]); assert out == ['CHARGED', 'REPLAY', 'CONFLICT_422', 'CHARGED'] and tot == 150",
            "assert process_idempotent_payments([]) == ([], 0)",
            "out, tot = process_idempotent_payments([('a', 'x', 25), ('a', 'x', 25)]); assert tot == 25",
            "out, tot = process_idempotent_payments([('a', 'x', 10), ('a', 'y', 10)]); assert out == ['CHARGED', 'CONFLICT_422'] and tot == 10",
            "out, tot = process_idempotent_payments([('k', 'h', 0)]); assert out == ['CHARGED'] and tot == 0",
        ],
        (
            "1. Map `idem_key -> (payload_hash, amount)`.\n"
            "2. Payload-integrity invariant: returning `'REPLAY'` on duplicate `idem_key` ONLY when `payload_hash` matches prevents silent client parameter bugs from returning stale successes for mutated payloads (`CONFLICT_422`)!\n"
            "3. Accumulate `total_charged` exclusively on initial `'CHARGED'` executions.\n"
            "4. Complexity: O(|requests|) time and O(|unique_keys|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def process_idempotent_payments(\n"
            "    requests: List[Tuple[str, str, int]]\n"
            ") -> Tuple[List[str], int]:\n"
            '    """Deduplicate idempotent API requests and guard against payload mismatches."""\n'
            "    seen: Dict[str, Tuple[str, int]] = {}\n"
            "    out: List[str] = []\n"
            "    total = 0\n"
            "    for key, phash, amt in requests:\n"
            "        if key not in seen:\n"
            "            seen[key] = (phash, amt); total += amt; out.append('CHARGED')\n"
            "        elif seen[key][0] == phash:\n"
            "            out.append('REPLAY')\n"
            "        else:\n"
            "            out.append('CONFLICT_422')\n"
            "    return out, total\n"
        ),
    ),
    _mk_os(
        "w3_os_saga_orchestrator_compensate",
        "system_design",
        "medium",
        "Distributed `Saga` Forward-Execution & Reverse-Order Compensation Coordinator",
        "Given ordered Saga steps `steps: list[tuple[step_name, succeed_bool, compensation_name]]`, execute forward step-by-step until either all succeed or one fails; on failure at step `i`, run compensations for completed steps `i-1 .. 0` in STRICT reverse order, returning `(committed_bool, forward_ran, compensations_ran)`.",
        "run_saga_orchestration",
        "O(S) forward + reverse unwind and O(S) space",
        ["distributed", "saga", "microservices", "compensation"],
        [
            "ok, fw, comp = run_saga_orchestration([('reserve_inv', True, 'release_inv'), ('charge_card', True, 'refund_card'), ('book_ship', False, 'cancel_ship')]); assert not ok and fw == ['reserve_inv', 'charge_card', 'book_ship'] and comp == ['refund_card', 'release_inv']",
            "ok, fw, comp = run_saga_orchestration([('s1', True, 'c1'), ('s2', True, 'c2')]); assert ok and fw == ['s1', 's2'] and comp == []",
            "assert run_saga_orchestration([]) == (True, [], [])",
            "ok, fw, comp = run_saga_orchestration([('s1', False, 'c1'), ('s2', True, 'c2')]); assert not ok and fw == ['s1'] and comp == []",
            "ok, fw, comp = run_saga_orchestration([('a', True, 'ca'), ('b', False, 'cb')]); assert comp == ['ca']",
        ],
        (
            "1. Execute `steps` sequentially recording `completed` stack of `(step_name, comp_name)`.\n"
            "2. Reverse-unwind invariant: abort immediately at first `succeed == False` (without executing subsequent steps OR compensating the failed step itself), then unwind `completed` in strict LIFO reverse order!\n"
            "3. Handle empty Saga as vacuously committed.\n"
            "4. Complexity: O(|steps|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def run_saga_orchestration(\n"
            "    steps: List[Tuple[str, bool, str]]\n"
            ") -> Tuple[bool, List[str], List[str]]:\n"
            '    """Run Saga steps forward and execute reverse compensations on first failure."""\n'
            "    fw: List[str] = []\n"
            "    done: List[str] = []\n"
            "    for sname, ok, cname in steps:\n"
            "        fw.append(sname)\n"
            "        if not ok:\n"
            "            return False, fw, list(reversed(done))\n"
            "        done.append(cname)\n"
            "    return True, fw, []\n"
        ),
    ),
    _mk_os(
        "w3_os_write_coalescing_elevator_io",
        "system_design",
        "easy",
        "Block-Layer I/O Request Merge (`Front-Merge` + `Back-Merge`) Coalescer",
        "Simulate a Linux `blk-mq` plug queue receiving `(sector, nr_sectors, is_write)` requests in order: coalesce a new request onto an existing queued request of identical `is_write` whenever its end equals `req.sector` (front-merge) or its start equals `req.sector + req.nr_sectors` (back-merge), subject to `max_sectors`, returning `(merged_requests_sorted)`.",
        "blk_mq_merge_requests",
        "O(N^2) plug scan or O(N log N) map",
        ["os", "linux", "blk-mq", "io-merging"],
        [
            "res = blk_mq_merge_requests([(0, 8, True), (16, 8, True), (8, 8, True)], max_sectors=32); assert res == [(0, 24, True)]",
            "res = blk_mq_merge_requests([(0, 8, True), (8, 8, False)], max_sectors=32); assert res == [(0, 8, True), (8, 8, False)]",
            "res = blk_mq_merge_requests([(0, 8, True), (8, 8, True)], max_sectors=12); assert res == [(0, 8, True), (8, 8, True)]",
            "assert blk_mq_merge_requests([], 16) == []",
            "res = blk_mq_merge_requests([(8, 4, False), (4, 4, False)], max_sectors=16); assert res == [(4, 8, False)]",
        ],
        (
            "1. Store active requests by `[start, length, is_write]` and inspect front/back adjacency against existing entries.\n"
            "2. Bidirectional bridge invariant: inserting `(8, 8)` between `(0, 8)` and `(16, 8)` MUST back-merge onto `(0, 8)` -> `(0, 16)` AND front-merge with `(16, 8)` -> `(0, 24)` when total `<= max_sectors` and `is_write` matches!\n"
            "3. Sort final I/O vector by `(start, is_write)`.\n"
            "4. Complexity: O(N^2) plug merge and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def blk_mq_merge_requests(\n"
            "    reqs: List[Tuple[int, int, bool]], max_sectors: int = 256\n"
            ") -> List[Tuple[int, int, bool]]:\n"
            '    """Simulate blk-mq front/back I/O request merging with bridge coalescing."""\n'
            "    q: List[List] = []\n"
            "    for sec, nr, wr in reqs:\n"
            "        if nr <= 0:\n"
            "            continue\n"
            "        cur = [sec, nr, wr]\n"
            "        changed = True\n"
            "        while changed:\n"
            "            changed = False\n"
            "            for i, item in enumerate(q):\n"
            "                if item[2] != cur[2] or item[1] + cur[1] > max_sectors:\n"
            "                    continue\n"
            "                if item[0] + item[1] == cur[0]:\n"
            "                    cur = [item[0], item[1] + cur[1], wr]; q.pop(i); changed = True; break\n"
            "                if cur[0] + cur[1] == item[0]:\n"
            "                    cur = [cur[0], cur[1] + item[1], wr]; q.pop(i); changed = True; break\n"
            "        q.append(cur)\n"
            "    return sorted((int(s), int(n), bool(w)) for s, n, w in q)\n"
        ),
    ),
    _mk_os(
        "w3_os_percpu_counter_batch_sync",
        "system_design",
        "easy",
        "Linux `percpu_counter` Local Batch Flushing & Approximate vs Exact Read",
        "Simulate a `percpu_counter` across `n_cpus` cores with threshold `batch`: local `add(cpu, delta)` stays in per-CPU accumulator while `abs(local[cpu]) < batch`, flushing into global counter otherwise. Support `read_fast()` (global only) and `read_sum()` (global + all locals), returning `(fast_reads, exact_reads)`.",
        "simulate_percpu_counter",
        "O(1) fast read and O(cpus) exact read",
        ["os", "linux-kernel", "percpu-counter", "scalability"],
        [
            "fast, exact = simulate_percpu_counter(4, 10, [('add', 0, 4), ('add', 1, 5), ('read',), ('add', 0, 7), ('read',)]); assert fast == [0, 11] and exact == [9, 16]",
            "assert simulate_percpu_counter(2, 5, []) == ([], [])",
            "fast, exact = simulate_percpu_counter(2, 10, [('add', 0, -10), ('read',)]); assert fast == [-10] and exact == [-10]",
            "fast, exact = simulate_percpu_counter(1, 1, [('add', 0, 3), ('read',)]); assert fast == [3] and exact == [3]",
            "fast, exact = simulate_percpu_counter(2, 8, [('add', 0, 3), ('add', 0, 3), ('read',)]); assert fast == [0] and exact == [6]",
        ],
        (
            "1. Keep `global_cnt` and per-CPU array `local[n_cpus]`.\n"
            "2. False-sharing avoidance invariant: local updates modify only core-private `local[cpu]` until `abs(local[cpu]) >= batch`, atomically folding `local[cpu]` into `global_cnt` and zeroing `local[cpu]`, keeping `fast_read` error bounded within `+/- n_cpus * (batch - 1)`!\n"
            "3. Record both `global_cnt` and exact `global_cnt + sum(local)` on `'read'`.\n"
            "4. Complexity: O(1) add/fast-read and O(C) exact read."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def simulate_percpu_counter(\n"
            "    n_cpus: int, batch: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Simulate Linux percpu_counter batched global flush and fast/exact reads."""\n'
            "    loc = [0] * max(1, n_cpus)\n"
            "    glob = 0\n"
            "    fast: List[int] = []\n"
            "    exact: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'add':\n"
            "            _, cpu, d = op\n"
            "            loc[cpu] += d\n"
            "            if abs(loc[cpu]) >= batch:\n"
            "                glob += loc[cpu]; loc[cpu] = 0\n"
            "        elif op[0] == 'read':\n"
            "            fast.append(glob)\n"
            "            exact.append(glob + sum(loc))\n"
            "    return fast, exact\n"
        ),
    ),
    _mk_os(
        "w3_os_count_min_heavy_hitters_topk",
        "system_design",
        "medium",
        "Distributed Top-K Heavy Hitters Mergeable Sketch Aggregator",
        "Given worker streams `shards: list[list[str]]`, compress each shard independently into a Misra-Gries `k`-summary (`dict` of at most `k` items) and merge worker summaries preserving heavy-hitter guarantees (`freq > N / (k + 1)`), returning sorted top `(item, est_count)` above threshold `min_support`.",
        "merge_distributed_misra_gries",
        "O(N * k) streaming and O(S * k) merge",
        ["distributed", "streaming", "misra-gries", "mergeable-sketch"],
        [
            "res = merge_distributed_misra_gries([['a']*10 + ['b']*2, ['a']*8 + ['c']*3], k=3, min_support=12); assert res == [('a', 18)]",
            "assert merge_distributed_misra_gries([], 3, 1) == []",
            "res = merge_distributed_misra_gries([['x', 'y', 'x'], ['x', 'z']], 2, 2); assert res == [('x', 2)]",
            "res = merge_distributed_misra_gries([['a', 'b', 'c', 'd']], 2, 2); assert res == []",
            "res = merge_distributed_misra_gries([['h']*5, ['h']*5], 2, 10); assert res == [('h', 10)]",
        ],
        (
            "1. Run Misra-Gries `(k)` summary locally on each shard: increment existing key, insert while `len < k`, else decrement all `k` counters by `1` and prune zeros.\n"
            "2. Agarwal Mergeable Sketch invariant: sum counts across shard summaries into one map, then if `len > k`, iteratively subtract the `(k+1)`-th largest count or trim down to `k` counters so global heavy hitters remain preserved!\n"
            "3. Return entries with merged estimate `>= min_support` sorted by `(-count, item)`.\n"
            "4. Complexity: O(N + S * k log(S*k)) time and O(S * k) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def merge_distributed_misra_gries(\n"
            "    shards: List[List[str]], k: int, min_support: int\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Run per-shard Misra-Gries heavy-hitter summaries and merge across shards."""\n'
            "    if not shards or k <= 0:\n"
            "        return []\n"
            "    merged: Dict[str, int] = {}\n"
            "    def prune(mp: Dict[str, int], dec: int) -> None:\n"
            "        dead = [x for x, v in mp.items() if v <= dec]\n"
            "        for x in mp:\n"
            "            mp[x] -= dec\n"
            "        for x in dead:\n"
            "            mp.pop(x, None)\n"
            "    for shard in shards:\n"
            "        loc: Dict[str, int] = {}\n"
            "        for it in shard:\n"
            "            if it in loc:\n"
            "                loc[it] += 1\n"
            "            elif len(loc) < k:\n"
            "                loc[it] = 1\n"
            "            else:\n"
            "                prune(loc, 1)\n"
            "        for it, cnt in loc.items():\n"
            "            merged[it] = merged.get(it, 0) + cnt\n"
            "            while len(merged) > k:\n"
            "                d = min(merged.values())\n"
            "                prune(merged, d)\n"
            "    res = [(it, cnt) for it, cnt in merged.items() if cnt >= min_support]\n"
            "    res.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return res\n"
        ),
    ),
    _mk_os(
        "w3_os_write_ahead_2pc_coordinator",
        "system_design",
        "medium",
        "Two-Phase Commit (`2PC`) Coordinator State Log & Presumed-Abort Recovery",
        "Simulate a `2PC` coordinator across `participants: list[str]` receiving `votes: dict[str, bool]` (missing vote = timeout) and optional `crash_after_prepare: bool`: if any vote is `False` or missing, log `ABORT`; if all `True`, log `COMMIT` (or return `'UNCERTAIN_PENDING_DECISION'` if `decision_logged == False`), returning `(final_decision, participant_outcomes)`.",
        "run_two_phase_commit",
        "O(P) quorum vote & commit pass",
        ["distributed", "2pc", "atomic-commit", "presumed-abort"],
        [
            "dec, out = run_two_phase_commit(['p1', 'p2'], {'p1': True, 'p2': True}, decision_logged=True); assert dec == 'COMMIT' and out == {'p1': 'COMMIT', 'p2': 'COMMIT'}",
            "dec, out = run_two_phase_commit(['p1', 'p2'], {'p1': True, 'p2': False}, decision_logged=True); assert dec == 'ABORT' and out == {'p1': 'ABORT', 'p2': 'ABORT'}",
            "dec, out = run_two_phase_commit(['p1', 'p2'], {'p1': True}, decision_logged=False); assert dec == 'ABORT'",
            "dec, out = run_two_phase_commit(['p1', 'p2'], {'p1': True, 'p2': True}, decision_logged=False); assert dec == 'PRESUMED_ABORT'",
            "assert run_two_phase_commit([], {}, True) == ('COMMIT', {})",
        ],
        (
            "1. Check Phase-1 Prepare unanimity (`all(votes.get(p) is True for p in participants)`).\n"
            "2. Coordinator log durability invariant: even with 100% `'YES'` votes, if the coordinator crashes before flushing the `COMMIT` record (`decision_logged=False`), recovery under Presumed-Abort MUST abort so prepared participants are never left split across a forgotten commit!\n"
            "3. Broadcast final decision symmetrically.\n"
            "4. Complexity: O(|participants|) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def run_two_phase_commit(\n"
            "    participants: List[str], votes: Dict[str, bool], decision_logged: bool = True\n"
            ") -> Tuple[str, Dict[str, str]]:\n"
            '    """Simulate 2PC coordinator atomic commit with presumed-abort crash recovery."""\n'
            "    unanimous = all(votes.get(p) is True for p in participants)\n"
            "    if not decision_logged:\n"
            "        dec = 'PRESUMED_ABORT' if unanimous and participants else 'ABORT'\n"
            "        return dec, {p: 'ABORT' for p in participants}\n"
            "    dec = 'COMMIT' if unanimous else 'ABORT'\n"
            "    return dec, {p: dec for p in participants}\n"
        ),
    ),
    _mk_os(
        "w3_os_write_barrier_outbox_relay",
        "system_design",
        "easy",
        "Transactional Outbox Pattern (`Commit + Poll + Exactly-Once Relay`)",
        "Simulate the Transactional Outbox relay pattern over `('tx_commit', tx_id, [msg_ids])`, `('tx_abort', tx_id, [msg_ids])`, and `('relay_batch', max_n)` (publishing pending committed outbox rows in FIFO order and marking `published=True` idempotently), returning `(published_batches, pending_count)`.",
        "simulate_transactional_outbox",
        "O(M) FIFO outbox queue and O(M) space",
        ["distributed", "outbox-pattern", "kafka", "atomicity"],
        [
            "pub, pend = simulate_transactional_outbox([('tx_abort', 't1', ['m1']), ('tx_commit', 't2', ['m2', 'm3', 'm4']), ('relay_batch', 2), ('relay_batch', 5)]); assert pub == [['m2', 'm3'], ['m4']] and pend == 0",
            "assert simulate_transactional_outbox([]) == ([], 0)",
            "pub, pend = simulate_transactional_outbox([('tx_commit', 't1', ['a', 'b']), ('relay_batch', 1)]); assert pub == [['a']] and pend == 1",
            "pub, pend = simulate_transactional_outbox([('tx_abort', 't1', ['x']), ('relay_batch', 5)]); assert pub == [[]] and pend == 0",
            "pub, pend = simulate_transactional_outbox([('tx_commit', 't1', [])]); assert pub == [] and pend == 0",
        ],
        (
            "1. Only append messages from `'tx_commit'` into the persistent outbox FIFO; aborted transactions roll back atomically leaving zero ghost events in the broker!\n"
            "2. At-least-once relay invariant: drain up to `max_n` uncommitted-to-broker messages per `'relay_batch'`, marking relayed IDs so crashes never lose committed events.\n"
            "3. Track remaining unpublished queue depth.\n"
            "4. Complexity: O(|events|) time and O(|messages|) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Any, Deque, List, Tuple\n\n\n"
            "def simulate_transactional_outbox(\n"
            "    ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[List[str]], int]:\n"
            '    """Simulate atomic DB outbox commit and ordered FIFO relay batches."""\n'
            "    q: Deque[str] = deque()\n"
            "    batches: List[List[str]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'tx_commit':\n"
            "            for mid in op[2]:\n"
            "                q.append(mid)\n"
            "        elif op[0] == 'relay_batch':\n"
            "            lim = int(op[1])\n"
            "            b: List[str] = []\n"
            "            while q and len(b) < lim:\n"
            "                b.append(q.popleft())\n"
            "            batches.append(b)\n"
            "    return batches, len(q)\n"
        ),
    ),
    _mk_os(
        "w3_os_circuit_hedged_requests",
        "system_design",
        "easy",
        "Tail-Latency Hedged Request Simulator (`Dean-Barroso` P95 Hedge Delay)",
        "Simulate Dean & Barroso hedged requests over replica latency pairs `[(primary_ms, secondary_ms)]` with hedge delay `t_hedge`: launch `secondary` ONLY if `primary_ms > t_hedge`, incurring `min(primary_ms, t_hedge + secondary_ms)` effective latency and counting extra hedged RPCs sent (`extra_rpc_pct`), returning `(effective_latencies, extra_rpc_ratio)`.",
        "simulate_hedged_requests",
        "O(N) single pass and O(N) space",
        ["distributed", "tail-latency", "hedged-requests", "sre"],
        [
            "lats, ratio = simulate_hedged_requests([(10, 50), (100, 15), (20, 10)], t_hedge=30); assert lats == [10, 45, 20] and ratio == 0.3333",
            "assert simulate_hedged_requests([], 10) == ([], 0.0)",
            "lats, ratio = simulate_hedged_requests([(50, 100)], t_hedge=20); assert lats == [50] and ratio == 1.0",
            "lats, ratio = simulate_hedged_requests([(5, 5), (10, 10)], t_hedge=50); assert lats == [5, 10] and ratio == 0.0",
            "lats, ratio = simulate_hedged_requests([(100, 10)], 0); assert lats == [10] and ratio == 1.0",
        ],
        (
            "1. For each request `(p_ms, s_ms)`, send hedge iff `p_ms > t_hedge`.\n"
            "2. Tail-at-scale invariant: firing the backup RPC only after `p95` delay (`t_hedge`) avoids `2x` load overhead (`extra_rpc_ratio <= ~5%`) while cutting slow-tail latency to `min(p_ms, t_hedge + s_ms)`!\n"
            "3. Handle empty batches cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_hedged_requests(\n"
            "    pairs: List[Tuple[int, int]], t_hedge: int\n"
            ") -> Tuple[List[int], float]:\n"
            '    """Simulate Dean-Barroso hedged RPCs returning effective latencies and extra load ratio."""\n'
            "    if not pairs:\n"
            "        return [], 0.0\n"
            "    lats: List[int] = []\n"
            "    hedges = 0\n"
            "    for p_ms, s_ms in pairs:\n"
            "        if p_ms > t_hedge:\n"
            "            hedges += 1\n"
            "            lats.append(min(p_ms, t_hedge + s_ms))\n"
            "        else:\n"
            "            lats.append(p_ms)\n"
            "    return lats, round(hedges / len(pairs), 4)\n"
        ),
    ),
    _mk_os(
        "w3_os_write_ahead_ring_watermark",
        "system_design",
        "easy",
        "Producer-Consumer Backpressure High/Low Watermark Hysteresis Controller",
        "Implement a hysteresis backpressure controller (`high_wm`, `low_wm`) over queue-depth deltas `[+d / -d]`: assert backpressure (`paused=True`) when `depth >= high_wm`, and keep `paused=True` until `depth <= low_wm` (preventing rapid pause/resume chattering!), returning `(paused_states_per_step, toggle_count)`.",
        "simulate_backpressure_hysteresis",
        "O(N) hysteresis FSM and O(N) space",
        ["os", "networking", "backpressure", "hysteresis"],
        [
            "st, tog = simulate_backpressure_hysteresis(10, 4, [6, 5, -2, -5, -1, 3]); assert st == [False, True, True, False, False, False] and tog == 2",
            "assert simulate_backpressure_hysteresis(10, 4, []) == ([], 0)",
            "st, tog = simulate_backpressure_hysteresis(5, 2, [5, -1, -2]); assert st == [True, True, False] and tog == 2",
            "st, tog = simulate_backpressure_hysteresis(5, 5, [5, -1, 1]); assert st == [True, False, True] and tog == 3",
            "st, tog = simulate_backpressure_hysteresis(10, 2, [-5, 3]); assert st == [False, False] and tog == 0",
        ],
        (
            "1. Track clamped `depth = max(0, depth + delta)` and boolean `paused`.\n"
            "2. Schmitt-trigger hysteresis invariant: transition `False -> True` only at `depth >= high_wm`, and `True -> False` only at `depth <= low_wm`, eliminating boundary oscillation!\n"
            "3. Count exact state transitions.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_backpressure_hysteresis(\n"
            "    high_wm: int, low_wm: int, deltas: List[int]\n"
            ") -> Tuple[List[bool], int]:\n"
            '    """Simulate high/low watermark backpressure hysteresis avoiding chatter."""\n'
            "    depth = toggles = 0\n"
            "    paused = False\n"
            "    states: List[bool] = []\n"
            "    for d in deltas:\n"
            "        depth = max(0, depth + d)\n"
            "        prev = paused\n"
            "        if not paused and depth >= high_wm:\n"
            "            paused = True\n"
            "        elif paused and depth <= low_wm:\n"
            "            paused = False\n"
            "        if paused != prev:\n"
            "            toggles += 1\n"
            "        states.append(paused)\n"
            "    return states, toggles\n"
        ),
    ),
    _mk_os(
        "w3_os_write_coallesce_batch_flusher",
        "algorithms",
        "easy",
        "Time-or-Size Bounded Async Batch Flusher (`max_batch`, `max_wait_ms`)",
        "Group timestamped incoming items `[(ts_ms, item)]` into batches flushed either when accumulated count hits `max_batch` OR when arrival `ts_ms - batch_first_ts >= max_wait_ms` (flushing trailing batch at end), returning `list[list[Any]]`.",
        "batch_items_size_or_timeout",
        "O(N) single pass and O(N) space",
        ["system-design", "batching", "streaming", "kafka-producer"],
        [
            "assert batch_items_size_or_timeout(3, 50, [(0, 'a'), (10, 'b'), (20, 'c'), (30, 'd'), (90, 'e')]) == [['a', 'b', 'c'], ['d'], ['e']]",
            "assert batch_items_size_or_timeout(2, 100, []) == []",
            "assert batch_items_size_or_timeout(5, 10, [(0, 1), (10, 2), (25, 3)]) == [[1], [2], [3]]",
            "assert batch_items_size_or_timeout(2, 100, [(0, 1), (1, 2), (2, 3), (3, 4)]) == [[1, 2], [3, 4]]",
            "assert batch_items_size_or_timeout(1, 100, [(0, 'x')]) == [['x']]",
        ],
        (
            "1. Keep current `cur` batch and its first arrival timestamp `t0`.\n"
            "2. Linger-bound invariant: before appending a new item `(ts, val)`, flush `cur` if `ts - t0 >= max_wait_ms` so the new item starts a fresh window; after appending, flush immediately if `len(cur) >= max_batch`!\n"
            "3. Emit any remaining non-empty trailing batch.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def batch_items_size_or_timeout(\n"
            "    max_batch: int, max_wait_ms: int, events: List[Tuple[int, Any]]\n"
            ") -> List[List[Any]]:\n"
            '    """Batch timestamped events by max_batch count or linger max_wait_ms."""\n'
            "    if not events:\n"
            "        return []\n"
            "    batches: List[List[Any]] = []\n"
            "    cur: List[Any] = []\n"
            "    t0 = 0\n"
            "    for ts, it in events:\n"
            "        if cur and ts - t0 >= max_wait_ms:\n"
            "            batches.append(cur); cur = []\n"
            "        if not cur:\n"
            "            t0 = ts\n"
            "        cur.append(it)\n"
            "        if len(cur) >= max_batch:\n"
            "            batches.append(cur); cur = []\n"
            "    if cur:\n"
            "        batches.append(cur)\n"
            "    return batches\n"
        ),
    ),
    _mk_os(
        "w3_os_write_cache_epoch_gc_table",
        "system_design",
        "medium",
        "Robin-Hood Linear-Probing Open-Address Hash Table with Backward-Shift Deletion",
        "Implement an explicit Robin-Hood open-addressing hash map (`cap: int` slots) supporting `('put', k, v)`, `('get', k)`, and tombstone-free `('del', k)` via backward-shift deletion (`PSL` probe distance invariant!), returning `(get_results, max_psl_seen)`.",
        "simulate_robin_hood_hashmap",
        "O(1) expected probe + O(log N) worst PSL",
        ["algorithms", "hash-table", "robin-hood", "backward-shift"],
        [
            "res, mx = simulate_robin_hood_hashmap(8, [('put', 1, 'a'), ('put', 9, 'b'), ('put', 17, 'c'), ('del', 9), ('get', 17), ('get', 9)]); assert res == [True, 'c', None]",
            "assert simulate_robin_hood_hashmap(4, [('get', 1), ('del', 1)]) == ([None, False], 0)",
            "assert simulate_robin_hood_hashmap(4, []) == ([], 0)",
            "res, mx = simulate_robin_hood_hashmap(8, [('put', i, i*10) for i in range(6)] + [('get', 5), ('put', 5, 99), ('get', 5)]); assert res == [50, 99]",
            "res, mx = simulate_robin_hood_hashmap(4, [('put', 0, 'x'), ('put', 4, 'y'), ('del', 0), ('get', 4)]); assert res == [True, 'y']",
        ],
        (
            "1. Store `(key, val)` in flat array `slots[cap]` with linear probe `(hash + dist) % cap`.\n"
            "2. Robin-Hood rich-vs-poor & tombstone-free delete invariant: during insertion, swap incoming entry with resident whose `psl < dist` to bound tail variance; during deletion, pull subsequent entries backward while `slots[nxt]` has `psl > 0`, eliminating tombstones completely!\n"
            "3. Track `max_psl` observed during lookups/inserts.\n"
            "4. Complexity: O(1) expected per op and O(cap) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def simulate_robin_hood_hashmap(\n"
            "    cap: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[Any], int]:\n"
            '    """Simulate Robin-Hood open-address hash map with backward-shift delete."""\n'
            "    slots: List[Optional[Tuple[int, Any]]] = [None] * cap\n"
            "    mx_psl = 0\n"
            "    out: List[Any] = []\n"
            "    def psl(key: int, idx: int) -> int:\n"
            "        return (idx - (key % cap)) % cap\n"
            "    for op in ops:\n"
            "        kind, k = op[0], int(op[1])\n"
            "        if kind == 'put':\n"
            "            v = op[2]; cur_k, cur_v = k, v; idx = k % cap; d = 0\n"
            "            for _ in range(cap):\n"
            "                mx_psl = max(mx_psl, d)\n"
            "                sl = slots[idx]\n"
            "                if sl is None:\n"
            "                    slots[idx] = (cur_k, cur_v); break\n"
            "                if sl[0] == cur_k:\n"
            "                    slots[idx] = (cur_k, cur_v); break\n"
            "                res_d = psl(sl[0], idx)\n"
            "                if d > res_d:\n"
            "                    slots[idx] = (cur_k, cur_v); cur_k, cur_v = sl; d = res_d\n"
            "                idx = (idx + 1) % cap; d += 1\n"
            "        elif kind == 'get':\n"
            "            idx = k % cap; d = 0; found = None\n"
            "            for _ in range(cap):\n"
            "                sl = slots[idx]\n"
            "                if sl is None or d > psl(sl[0], idx):\n"
            "                    break\n"
            "                if sl[0] == k:\n"
            "                    found = sl[1]; break\n"
            "                idx = (idx + 1) % cap; d += 1\n"
            "            out.append(found)\n"
            "        elif kind == 'del':\n"
            "            idx = k % cap; d = 0; pos = -1\n"
            "            for _ in range(cap):\n"
            "                sl = slots[idx]\n"
            "                if sl is None or d > psl(sl[0], idx):\n"
            "                    break\n"
            "                if sl[0] == k:\n"
            "                    pos = idx; break\n"
            "                idx = (idx + 1) % cap; d += 1\n"
            "            if pos < 0:\n"
            "                out.append(False)\n"
            "            else:\n"
            "                out.append(True)\n"
            "                while True:\n"
            "                    nxt = (pos + 1) % cap\n"
            "                    nsl = slots[nxt]\n"
            "                    if nsl is None or psl(nsl[0], nxt) == 0:\n"
            "                        slots[pos] = None; break\n"
            "                    slots[pos] = nsl; pos = nxt\n"
            "    return out, mx_psl\n"
        ),
    ),
]
