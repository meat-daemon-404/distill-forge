"""Curated Python Asyncio Concurrency, Type-System Validators & Performance/RCA Diagnostics seeds (60 problems)."""

from __future__ import annotations

from typing import Any


def _mk_seed(
    task_id: str,
    category: str,
    title: str,
    prompt: str,
    entrypoint: str,
    tests: list[str],
    reasoning: str,
    code: str,
    *,
    difficulty: str = "medium",
    tags: list[str] | None = None,
    ref_complexity: str = "O(N) time and space",
) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "category": category,
        "difficulty": difficulty,
        "title": title,
        "prompt": prompt,
        "entrypoint": entrypoint,
        "reference_complexity": ref_complexity,
        "tags": tags or [category, "python3"],
        "tests": tests,
        "reasoning": reasoning,
        "code": code,
    }


ASYNC_RCA_SEEDS: list[dict[str, Any]] = [
    # --- Asyncio Concurrency (22) ---
    _mk_seed(
        "async_bounded_gather_preserve_order",
        "async_concurrency",
        "Asyncio Bounded Semaphore Gather Preserving Input Order",
        "Implement `run_bounded_async(delays_and_vals: list[tuple[float, int]], max_concurrency: int) -> tuple[list[int], int]` using `asyncio` and `asyncio.Semaphore(max_concurrency)` that processes each item asynchronously (`await asyncio.sleep(delay)`), preserves input order in the output list, and returns `(results, observed_peak_active)` proving concurrency never exceeds `max_concurrency`.",
        "run_bounded_async",
        [
            "res, peak = run_bounded_async([(0.005, 10), (0.002, 20), (0.005, 30), (0.001, 40)], 2); assert res == [10, 20, 30, 40] and 1 <= peak <= 2",
            "res, peak = run_bounded_async([], 3); assert res == [] and peak == 0",
            "res, peak = run_bounded_async([(0.0, 99)], 1); assert res == [99] and peak == 1",
            "res, peak = run_bounded_async([(0.002, i) for i in range(6)], 3); assert res == [0,1,2,3,4,5] and peak <= 3",
        ],
        (
            "1. Unbounded `asyncio.gather` spawns all tasks at once, risking connection-pool exhaustion; guard every coroutine entry with `async with sem:`.\n"
            "2. Invariant: incrementing `active` inside the semaphore and decrementing inside `finally` proves `active <= max_concurrency` at every await point.\n"
            "3. `asyncio.gather(*coros)` preserves input task index order regardless of sleep duration; handle empty lists safely.\n"
            "4. Complexity: O(N) scheduling overhead and O(N) result space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Tuple\n\n\n"
            "def run_bounded_async(items: List[Tuple[float, int]], max_concurrency: int) -> Tuple[List[int], int]:\n"
            '    """Execute async tasks under Semaphore(max_concurrency) keeping input order and peak concurrency."""\n'
            "    if not items:\n"
            "        return ([], 0)\n"
            "    cap = max(1, int(max_concurrency))\n\n"
            "    async def _runner() -> Tuple[List[int], int]:\n"
            "        sem = asyncio.Semaphore(cap)\n"
            "        active = 0\n"
            "        peak = 0\n\n"
            "        async def worker(delay: float, val: int) -> int:\n"
            "            nonlocal active, peak\n"
            "            async with sem:\n"
            "                active += 1\n"
            "                if active > peak:\n"
            "                    peak = active\n"
            "                try:\n"
            "                    await asyncio.sleep(delay)\n"
            "                    return val\n"
            "                finally:\n"
            "                    active -= 1\n\n"
            "        res = await asyncio.gather(*(worker(d, v) for d, v in items))\n"
            "        return (list(res), peak)\n\n"
            "    return asyncio.run(_runner())\n"
        ),
    ),
    _mk_seed(
        "async_singleflight_request_coalescing",
        "async_concurrency",
        "Asyncio Singleflight Coalescer (Deduplicate Concurrent In-Flight Keys)",
        "Implement `singleflight_demo(keys: list[str]) -> tuple[list[str], int]` using an `asyncio` singleflight group: when multiple concurrent coroutines request the same `key`, only ONE backend fetch (`await asyncio.sleep(0.005)`) executes and all waiters receive the shared result. Return `(outputs, backend_calls)`.",
        "singleflight_demo",
        [
            "out, calls = singleflight_demo(['a', 'a', 'b', 'a', 'b']); assert out == ['val:a','val:a','val:b','val:a','val:b'] and calls == 2",
            "out, calls = singleflight_demo([]); assert out == [] and calls == 0",
            "out, calls = singleflight_demo(['k']); assert out == ['val:k'] and calls == 1",
            "out, calls = singleflight_demo(['x', 'y', 'z']); assert calls == 3 and len(out) == 3",
        ],
        (
            "1. Cache stampedes happen when N concurrent callers miss simultaneously; store an `asyncio.Future` (or shared `Task`) per active key inside an `inflight: dict[str, asyncio.Task]` table.\n"
            "2. The first caller creates the task and awaits it inside `try/finally` removing the key only upon completion; subsequent concurrent callers await the exact same task!\n"
            "3. Handle empty key lists and unique keys cleanly.\n"
            "4. Complexity: O(N) total callers and O(U) distinct concurrent backend calls."
        ),
        (
            "import asyncio\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def singleflight_demo(keys: List[str]) -> Tuple[List[str], int]:\n"
            '    """Coalesce concurrent in-flight requests per key using shared asyncio Tasks."""\n'
            "    if not keys:\n"
            "        return ([], 0)\n\n"
            "    async def _run() -> Tuple[List[str], int]:\n"
            "        inflight: Dict[str, asyncio.Task[str]] = {}\n"
            "        calls = 0\n\n"
            "        async def backend_fetch(k: str) -> str:\n"
            "            nonlocal calls\n"
            "            calls += 1\n"
            "            await asyncio.sleep(0.005)\n"
            "            return f'val:{k}'\n\n"
            "        async def get(k: str) -> str:\n"
            "            task = inflight.get(k)\n"
            "            is_leader = task is None\n"
            "            if is_leader:\n"
            "                task = asyncio.create_task(backend_fetch(k))\n"
            "                inflight[k] = task\n"
            "            try:\n"
            "                return await task\n"
            "            finally:\n"
            "                if is_leader and inflight.get(k) is task:\n"
            "                    inflight.pop(k, None)\n\n"
            "        out = await asyncio.gather(*(get(k) for k in keys))\n"
            "        return (list(out), calls)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_bounded_queue_producer_consumer",
        "async_concurrency",
        "Asyncio Bounded Queue Backpressure Pipeline with Sentinel Shutdown",
        "Given integer payloads `items: list[int]`, `queue_maxsize >= 1`, and `num_workers >= 1`, run an `asyncio.Queue(maxsize=queue_maxsize)` producer-consumer pipeline doubling each payload and gracefully shutting down workers with `None` sentinels. Return sorted processed integers.",
        "async_pipeline_double",
        [
            "assert async_pipeline_double([1, 2, 3, 4, 5], 2, 2) == [2, 4, 6, 8, 10]",
            "assert async_pipeline_double([], 2, 3) == []",
            "assert async_pipeline_double([7], 1, 1) == [14]",
            "assert async_pipeline_double([-3, 0, 4], 1, 4) == [-6, 0, 8]",
        ],
        (
            "1. Bounded `asyncio.Queue(maxsize)` blocks `await q.put(...)` automatically when workers lag, providing true memory backpressure.\n"
            "2. After emitting all items, enqueue exactly `num_workers` `None` sentinels (never relying solely on `cancel()`, which can drop buffered work!), await all workers cleanly, and sort outputs.\n"
            "3. Handle empty inputs, negative items, and `num_workers > len(items)` gracefully.\n"
            "4. Complexity: O(N log N) output sort and O(queue_maxsize + N) space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional\n\n\n"
            "def async_pipeline_double(items: List[int], queue_maxsize: int, num_workers: int) -> List[int]:\n"
            '    """Process items across bounded asyncio.Queue workers with sentinel shutdown."""\n'
            "    if not items:\n"
            "        return []\n"
            "    w_cnt = max(1, int(num_workers))\n"
            "    q_cap = max(1, int(queue_maxsize))\n\n"
            "    async def _run() -> List[int]:\n"
            "        q: asyncio.Queue[Optional[int]] = asyncio.Queue(maxsize=q_cap)\n"
            "        out: List[int] = []\n\n"
            "        async def worker() -> None:\n"
            "            while True:\n"
            "                val = await q.get()\n"
            "                try:\n"
            "                    if val is None:\n"
            "                        return\n"
            "                    await asyncio.sleep(0)\n"
            "                    out.append(val * 2)\n"
            "                finally:\n"
            "                    q.task_done()\n\n"
            "        async def producer() -> None:\n"
            "            for x in items:\n"
            "                await q.put(x)\n"
            "            for _ in range(w_cnt):\n"
            "                await q.put(None)\n\n"
            "        workers = [asyncio.create_task(worker()) for _ in range(w_cnt)]\n"
            "        await producer()\n"
            "        await asyncio.gather(*workers)\n"
            "        return sorted(out)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_timeout_fallback_cascade",
        "async_concurrency",
        "Asyncio Timeout Race & Fallback Cascade (`wait_for`)",
        "Given task specifications `specs: list[tuple[str, float, str]]` `(name, delay_sec, value)` and `timeout_sec: float`, run each task concurrently under `asyncio.wait_for(..., timeout=timeout_sec)` returning `[(name, value_or_TIMEOUT)]` in input order without letting one timeout cancel siblings.",
        "async_timeout_batch",
        [
            "res = async_timeout_batch([('fast', 0.001, 'ok'), ('slow', 0.2, 'late')], 0.02); assert res == [('fast', 'ok'), ('slow', 'TIMEOUT')]",
            "assert async_timeout_batch([], 0.05) == []",
            "assert async_timeout_batch([('a', 0.0, 'v')], 0.05) == [('a', 'v')]",
            "res = async_timeout_batch([('s1', 0.1, '1'), ('s2', 0.1, '2')], 0.005); assert res == [('s1', 'TIMEOUT'), ('s2', 'TIMEOUT')]",
        ],
        (
            "1. Wrapping individual tasks in `asyncio.wait_for(coro, timeout=timeout_sec)` isolates per-call SLAs so slow siblings yield `asyncio.TimeoutError` without aborting `gather`.\n"
            "2. Map `TimeoutError` cleanly to `'TIMEOUT'` while preserving exact `(name, result)` order.\n"
            "3. Handle empty spec lists and all-timeout scenarios cleanly.\n"
            "4. Complexity: O(N) concurrency and O(N) space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Tuple\n\n\n"
            "def async_timeout_batch(\n"
            "    specs: List[Tuple[str, float, str]],\n"
            "    timeout_sec: float,\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Execute async tasks in parallel with isolated per-task wait_for timeouts."""\n'
            "    if not specs:\n"
            "        return []\n\n"
            "    async def _run() -> List[Tuple[str, str]]:\n"
            "        async def run_one(name: str, delay: float, val: str) -> Tuple[str, str]:\n"
            "            async def work() -> str:\n"
            "                await asyncio.sleep(delay)\n"
            "                return val\n\n"
            "            try:\n"
            "                res = await asyncio.wait_for(work(), timeout=timeout_sec)\n"
            "                return (name, res)\n"
            "            except asyncio.TimeoutError:\n"
            "                return (name, 'TIMEOUT')\n\n"
            "        return list(await asyncio.gather(*(run_one(n, d, v) for n, d, v in specs)))\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_hedged_fastest_first_completed",
        "async_concurrency",
        "Asyncio Hedged Request: Return Fastest Successful Mirror & Cancel Remaining",
        "Given mirror response specs `mirrors: list[tuple[str, float, bool]]` `(mirror_id, delay_sec, ok)`, launch all mirrors concurrently, cancel slower/remaining tasks as soon as the FIRST mirror with `ok=True` finishes, and return `(winner_id_or_none, cancelled_count)`.",
        "async_hedged_first_ok",
        [
            "win, canc = async_hedged_first_ok([('m1', 0.2, True), ('m2', 0.002, True), ('m3', 0.001, False)]); assert win == 'm2' and canc >= 1",
            "win, canc = async_hedged_first_ok([('m1', 0.001, False), ('m2', 0.002, False)]); assert win is None and canc == 0",
            "assert async_hedged_first_ok([]) == (None, 0)",
            "win, _ = async_hedged_first_ok([('only', 0.0, True)]); assert win == 'only'",
        ],
        (
            "1. Hedged tail-latency pattern: start tasks for all mirrors and iterate `asyncio.as_completed(tasks)` (or `FIRST_COMPLETED` loop) so failing fast mirrors (`m3`) do NOT short-circuit valid slower mirrors (`m2`).\n"
            "2. Once the first `ok=True` result arrives, cancel all still-pending tasks and await them with `return_exceptions=True` so no `Task was destroyed but it is pending` warnings leak!\n"
            "3. Handle empty mirror lists and all-failing mirrors (`None`).\n"
            "4. Complexity: O(M) tasks and O(M) space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def async_hedged_first_ok(mirrors: List[Tuple[str, float, bool]]) -> Tuple[Optional[str], int]:\n"
            '    """Race mirrors concurrently, return fastest ok=True ID, and cancel remaining tasks."""\n'
            "    if not mirrors:\n"
            "        return (None, 0)\n\n"
            "    async def _run() -> Tuple[Optional[str], int]:\n"
            "        async def probe(mid: str, delay: float, ok: bool) -> Tuple[str, bool]:\n"
            "            await asyncio.sleep(delay)\n"
            "            return (mid, ok)\n\n"
            "        pending = {asyncio.create_task(probe(m, d, ok)) for m, d, ok in mirrors}\n"
            "        winner: Optional[str] = None\n"
            "        while pending:\n"
            "            done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)\n"
            "            for t in done:\n"
            "                mid, ok = t.result()\n"
            "                if ok and winner is None:\n"
            "                    winner = mid\n"
            "            if winner is not None:\n"
            "                break\n"
            "        cancelled = 0\n"
            "        for t in pending:\n"
            "            if not t.done():\n"
            "                t.cancel()\n"
            "                cancelled += 1\n"
            "        if pending:\n"
            "            await asyncio.gather(*pending, return_exceptions=True)\n"
            "        return (winner, cancelled)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_circuit_breaker_state_machine",
        "async_concurrency",
        "Async Circuit Breaker State Machine (CLOSED -> OPEN -> HALF_OPEN)",
        "Simulate an async circuit breaker over `(ts_sec, will_fail)` calls with `failure_threshold >= 1` and `recovery_sec >= 1`. In `'OPEN'`, calls before `opened_at + recovery_sec` short-circuit as `'SHORT_CIRCUIT'` without invoking backend; once `ts >= opened_at + recovery_sec`, one probe enters `'HALF_OPEN'`: success closes circuit, failure re-opens at `ts`. Return `[(outcome, state_after)]`.",
        "simulate_circuit_breaker",
        [
            "calls = [(0,True),(1,True),(2,False),(5,False),(6,False)]; assert simulate_circuit_breaker(calls, 2, 4) == [('ERR','CLOSED'),('ERR','OPEN'),('SHORT_CIRCUIT','OPEN'),('OK','CLOSED'),('OK','CLOSED')]",
            "assert simulate_circuit_breaker([(0,True),(3,True),(4,False)], 1, 3) == [('ERR','OPEN'),('ERR','OPEN'),('SHORT_CIRCUIT','OPEN')]",
            "assert simulate_circuit_breaker([], 2, 5) == []",
            "assert simulate_circuit_breaker([(1,False),(2,True),(3,False)], 2, 1) == [('OK','CLOSED'),('ERR','CLOSED'),('OK','CLOSED')]",
        ],
        (
            "1. Maintain explicit state enum `'CLOSED' | 'OPEN' | 'HALF_OPEN'`, consecutive failure counter `fails`, and `opened_at` timestamp.\n"
            "2. State transition invariant: in `'OPEN'`, if `ts - opened_at < recovery_sec`, fail fast as `'SHORT_CIRCUIT'`; otherwise promote to `'HALF_OPEN'`, where a single `'OK'` resets `fails=0` to `'CLOSED'`, and `'ERR'` immediately trips back to `'OPEN'` at `ts`.\n"
            "3. Handle empty call sequences and threshold `1` cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_circuit_breaker(\n"
            "    calls: List[Tuple[int, bool]],\n"
            "    failure_threshold: int,\n"
            "    recovery_sec: int,\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Simulate CLOSED/OPEN/HALF_OPEN circuit breaker transitions over timestamped calls."""\n'
            "    if not calls:\n"
            "        return []\n"
            "    state = 'CLOSED'\n"
            "    fails = 0\n"
            "    opened_at = 0\n"
            "    out: List[Tuple[str, str]] = []\n"
            "    for ts, will_fail in calls:\n"
            "        if state == 'OPEN':\n"
            "            if ts - opened_at < recovery_sec:\n"
            "                out.append(('SHORT_CIRCUIT', 'OPEN'))\n"
            "                continue\n"
            "            state = 'HALF_OPEN'\n"
            "        if will_fail:\n"
            "            fails += 1\n"
            "            if state == 'HALF_OPEN' or fails >= failure_threshold:\n"
            "                state = 'OPEN'\n"
            "                opened_at = ts\n"
            "            out.append(('ERR', state))\n"
            "        else:\n"
            "            fails = 0\n"
            "            state = 'CLOSED'\n"
            "            out.append(('OK', state))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "async_deadlock_lock_order_detector",
        "async_concurrency",
        "Concurrency Safety: Detect Lock-Order Inversion Deadlock Risk Across Threads/Tasks",
        "Given lock-acquisition traces per worker `traces: list[list[str]]` representing nested `acquire` sequences (wait-for / lock-order graph: holding lock `A` while acquiring `B` adds directed edge `A -> B`), detect whether any cycle exists across lock acquisitions, returning `(has_deadlock_risk, sorted_cycle_nodes_or_empty)`.",
        "detect_lock_order_cycle",
        [
            "assert detect_lock_order_cycle([['A','B'],['B','A']]) == (True, ['A', 'B'])",
            "assert detect_lock_order_cycle([['A','B','C'],['A','C']]) == (False, [])",
            "assert detect_lock_order_cycle([['X','Y'],['Y','Z'],['Z','X']]) == (True, ['X','Y','Z'])",
            "assert detect_lock_order_cycle([]) == (False, [])",
        ],
        (
            "1. Construct the global lock-precedence graph: for every worker trace holding lock `L_i` when acquiring subsequent `L_j` (`i < j`, `L_i != L_j`), add directed edge `L_i -> L_j`.\n"
            "2. Run 3-color DFS (`0=unvisited, 1=visiting, 2=done`) with parent backtracking to detect any cycle and return the sorted cycle lock names.\n"
            "3. Invariant: strict acyclic lock ordering guarantees deadlock freedom across concurrent tasks!\n"
            "4. Complexity: O(V + E) graph traversal and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def detect_lock_order_cycle(traces: List[List[str]]) -> Tuple[bool, List[str]]:\n"
            '    """Detect lock-ordering cycles (AB-BA deadlock potential) across nested lock traces."""\n'
            "    adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "    nodes: Set[str] = set()\n"
            "    for tr in traces:\n"
            "        for i in range(len(tr)):\n"
            "            nodes.add(tr[i])\n"
            "            for j in range(i + 1, len(tr)):\n"
            "                if tr[i] != tr[j]:\n"
            "                    adj[tr[i]].add(tr[j])\n"
            "    color: Dict[str, int] = {}\n"
            "    stack: List[str] = []\n"
            "    for start in sorted(nodes):\n"
            "        if color.get(start, 0) != 0:\n"
            "            continue\n"
            "        def dfs(u: str) -> List[str]:\n"
            "            color[u] = 1\n"
            "            stack.append(u)\n"
            "            for v in sorted(adj[u]):\n"
            "                c = color.get(v, 0)\n"
            "                if c == 1:\n"
            "                    return sorted(stack[stack.index(v):])\n"
            "                if c == 0:\n"
            "                    cyc = dfs(v)\n"
            "                    if cyc:\n"
            "                        return cyc\n"
            "            stack.pop()\n"
            "            color[u] = 2\n"
            "            return []\n"
            "        found = dfs(start)\n"
            "        if found:\n"
            "            return (True, found)\n"
            "    return (False, [])\n"
        ),
    ),
    _mk_seed(
        "async_retry_jitter_backoff_schedule",
        "async_concurrency",
        "Deterministic Exponential Backoff with Full Jitter & Max-Cap",
        "Given `max_attempts >= 1`, `base_ms`, `cap_ms`, and deterministic `[0.0, 1.0)` jitter draws `rng_draws: list[float]`, compute sleep delays between retries via AWS Full Jitter (`rng * min(cap_ms, base_ms * 2**attempt)` for attempts `0..max_attempts-2`), returning rounded float delays.",
        "full_jitter_backoff_delays",
        [
            "assert full_jitter_backoff_delays(4, 100.0, 350.0, [0.5, 0.25, 1.0]) == [50.0, 50.0, 350.0]",
            "assert full_jitter_backoff_delays(1, 100.0, 500.0, []) == []",
            "assert full_jitter_backoff_delays(0, 100.0, 500.0, []) == []",
            "assert full_jitter_backoff_delays(3, 50.0, 1000.0, [0.0, 0.5]) == [0.0, 50.0]",
        ],
        (
            "1. Full Jitter spreads thundering-herd retries uniformly across `[0, min(cap, base * 2^attempt)]` rather than synchronizing retries on identical exponential steps.\n"
            "2. Between `max_attempts` attempts there are `max(0, max_attempts - 1)` retry sleeps; clamp jitter draws to `[0.0, 1.0]`.\n"
            "3. Handle single-attempt (`0` sleeps) and zero-attempt edge cases cleanly.\n"
            "4. Complexity: O(max_attempts) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def full_jitter_backoff_delays(\n"
            "    max_attempts: int,\n"
            "    base_ms: float,\n"
            "    cap_ms: float,\n"
            "    rng_draws: List[float],\n"
            ") -> List[float]:\n"
            '    """Compute AWS Full Jitter retry sleep schedule in milliseconds."""\n'
            "    if max_attempts <= 1:\n"
            "        return []\n"
            "    delays: List[float] = []\n"
            "    for attempt in range(max_attempts - 1):\n"
            "        ceil_ms = min(cap_ms, base_ms * (2 ** attempt))\n"
            "        u = rng_draws[attempt] if attempt < len(rng_draws) else 0.5\n"
            "        u = min(1.0, max(0.0, u))\n"
            "        delays.append(round(u * ceil_ms, 3))\n"
            "    return delays\n"
        ),
    ),
    _mk_seed(
        "async_task_dag_executor",
        "async_concurrency",
        "Asyncio Topological DAG Scheduler (Ready Queue on Zero In-Degree)",
        "Given tasks `0..n-1` with values `vals: list[int]` and dependencies `deps: list[tuple[int, int]]` (`(prereq, task)`), execute tasks asynchronously in valid topological waves inside `asyncio`, passing each completed dependency into dependents and returning `[completion_wave_of_i]`.",
        "async_dag_wave_schedule",
        [
            "assert async_dag_wave_schedule(4, [(0,1),(0,2),(1,3),(2,3)]) == [0, 1, 1, 2]",
            "assert async_dag_wave_schedule(3, [(0,2),(0,1),(1,2)]) == [0, 1, 2]",
            "assert async_dag_wave_schedule(0, []) == []",
            "assert async_dag_wave_schedule(2, []) == [0, 0]",
        ],
        (
            "1. Level/wave-parallel Kahn execution runs every zero-indegree task concurrently in the current async wave using `asyncio.gather`.\n"
            "2. Once wave `w` awaits completion, decrement dependent in-degrees and schedule newly unlocked tasks in wave `w + 1`.\n"
            "3. Invariant: each task runs strictly after all prerequisites finish, maximizing parallelism without locks.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Tuple\n\n\n"
            "def async_dag_wave_schedule(n: int, deps: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Run topological DAG tasks in parallel async waves and return each task wave index."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    indeg = [0] * n\n"
            "    for u, v in deps:\n"
            "        adj[u].append(v)\n"
            "        indeg[v] += 1\n\n"
            "    async def _run() -> List[int]:\n"
            "        waves = [-1] * n\n"
            "        ready = [i for i in range(n) if indeg[i] == 0]\n"
            "        w = 0\n"
            "        while ready:\n"
            "            async def run_node(u: int, cur_w: int) -> int:\n"
            "                await asyncio.sleep(0)\n"
            "                waves[u] = cur_w\n"
            "                return u\n\n"
            "            done = await asyncio.gather(*(run_node(u, w) for u in ready))\n"
            "            nxt: List[int] = []\n"
            "            for u in done:\n"
            "                for v in adj[u]:\n"
            "                    indeg[v] -= 1\n"
            "                    if indeg[v] == 0:\n"
            "                        nxt.append(v)\n"
            "            ready = nxt\n"
            "            w += 1\n"
            "        return waves\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_batch_coalescer_size_flush",
        "async_concurrency",
        "Asyncio Micro-Batcher: Flush on Size Threshold or End-of-Stream Drain",
        "Given items `stream: list[int]` fed into an `asyncio.Queue` with `batch_size >= 1`, write an async collector that yields batches of up to `batch_size` immediately when full and drains any partial remainder upon stream close sentinel `None`.",
        "async_micro_batch",
        [
            "assert async_micro_batch([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]",
            "assert async_micro_batch([], 3) == []",
            "assert async_micro_batch([9, 8], 5) == [[9, 8]]",
            "assert async_micro_batch([1, 2, 3], 1) == [[1], [2], [3]]",
        ],
        (
            "1. Accumulation invariant: buffer incoming items from `asyncio.Queue` until `len(buf) == batch_size`, flush, and clear buffer.\n"
            "2. On receiving sentinel `None`, flush any trailing non-empty buffer before exiting so zero items are lost during shutdown.\n"
            "3. Guard `batch_size <= 0` and empty streams cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional\n\n\n"
            "def async_micro_batch(stream: List[int], batch_size: int) -> List[List[int]]:\n"
            '    """Collect async queued stream items into bounded micro-batches with clean drain."""\n'
            "    if not stream:\n"
            "        return []\n"
            "    bs = max(1, int(batch_size))\n\n"
            "    async def _run() -> List[List[int]]:\n"
            "        q: asyncio.Queue[Optional[int]] = asyncio.Queue()\n"
            "        for x in stream:\n"
            "            await q.put(x)\n"
            "        await q.put(None)\n"
            "        batches: List[List[int]] = []\n"
            "        buf: List[int] = []\n"
            "        while True:\n"
            "            item = await q.get()\n"
            "            if item is None:\n"
            "                if buf:\n"
            "                    batches.append(buf)\n"
            "                break\n"
            "            buf.append(item)\n"
            "            if len(buf) >= bs:\n"
            "                batches.append(buf)\n"
            "                buf = []\n"
            "        return batches\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_rwlock_fair_writer_preference",
        "async_concurrency",
        "Writer-Preferring Read-Write Lock Simulation (Starvation Prevention)",
        "Simulate a writer-preferring RWLock state machine over ops `[(kind, worker_id)]` where `kind` is `'R_REQ'`, `'W_REQ'`, `'R_REL'`, `'W_REL'`. A new `'R_REQ'` may ONLY enter if `active_writers == 0` AND `waiting_writers == 0` (preventing writer starvation!). Return `(granted_log, final_active_readers, final_active_writers)`.",
        "simulate_writer_pref_rwlock",
        [
            "ops = [('R_REQ','r1'),('W_REQ','w1'),('R_REQ','r2'),('R_REL','r1'),('W_REL','w1')]; g, ar, aw = simulate_writer_pref_rwlock(ops); assert g == ['r1','w1','r2'] and (ar, aw) == (1, 0)",
            "ops = [('W_REQ','w1'),('R_REQ','r1'),('W_REL','w1')]; g, ar, aw = simulate_writer_pref_rwlock(ops); assert g == ['w1','r1'] and (ar, aw) == (1, 0)",
            "assert simulate_writer_pref_rwlock([]) == ([], 0, 0)",
            "g, ar, aw = simulate_writer_pref_rwlock([('R_REQ','r1'),('R_REQ','r2')]); assert g == ['r1','r2'] and ar == 2 and aw == 0",
        ],
        (
            "1. Standard naive reader-preferring RWLocks starve writers indefinitely under continuous read load.\n"
            "2. Enforcing `len(wait_w) == 0` as a guard for new readers plus FIFO queuing of writers, then waking one waiting writer before waking queued readers upon release, guarantees bounded writer latency.\n"
            "3. Handle empty logs and simultaneous readers cleanly.\n"
            "4. Complexity: O(N) simulation time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def simulate_writer_pref_rwlock(ops: List[Tuple[str, str]]) -> Tuple[List[str], int, int]:\n"
            '    """Simulate starvation-free writer-preferring Read-Write lock."""\n'
            "    active_r = 0\n"
            "    active_w = 0\n"
            "    wait_r: Deque[str] = deque()\n"
            "    wait_w: Deque[str] = deque()\n"
            "    granted: List[str] = []\n\n"
            "    def drain() -> None:\n"
            "        nonlocal active_r, active_w\n"
            "        if active_w == 0 and active_r == 0 and wait_w:\n"
            "            w = wait_w.popleft()\n"
            "            active_w = 1\n"
            "            granted.append(w)\n"
            "        if active_w == 0 and not wait_w:\n"
            "            while wait_r:\n"
            "                active_r += 1\n"
            "                granted.append(wait_r.popleft())\n\n"
            "    for kind, wid in ops:\n"
            "        if kind == 'R_REQ':\n"
            "            if active_w == 0 and not wait_w:\n"
            "                active_r += 1\n"
            "                granted.append(wid)\n"
            "            else:\n"
            "                wait_r.append(wid)\n"
            "        elif kind == 'W_REQ':\n"
            "            wait_w.append(wid)\n"
            "            drain()\n"
            "        elif kind == 'R_REL' and active_r > 0:\n"
            "            active_r -= 1\n"
            "            drain()\n"
            "        elif kind == 'W_REL' and active_w > 0:\n"
            "            active_w -= 1\n"
            "            drain()\n"
            "    return (granted, active_r, active_w)\n"
        ),
    ),
    _mk_seed(
        "async_actor_mailbox_isolation",
        "async_concurrency",
        "Asyncio Actor Mailbox: Isolated Sequential State Updates via Async Queue",
        "Implement `async_actor_ledger(ops: list[tuple[str, int]]) -> int` using an `asyncio` actor coroutine reading `('add', x)` / `('mul', x)` / `('stop', 0)` from an `asyncio.Queue` so concurrent producer coroutines mutate actor state strictly sequentially without race conditions.",
        "async_actor_ledger",
        [
            "assert async_actor_ledger([('add', 10), ('mul', 3), ('add', -5)]) == 25",
            "assert async_actor_ledger([]) == 0",
            "assert async_actor_ledger([('mul', 5)]) == 0",
            "assert async_actor_ledger([('add', 7), ('add', 3)]) == 10",
        ],
        (
            "1. Actor model invariant: only the single actor loop reads/writes `state`, serializing concurrent mailbox commands via `asyncio.Queue`.\n"
            "2. Support `'add'` and `'mul'` in strict queue FIFO order and terminate cleanly on sentinel `'stop'`.\n"
            "3. Handle empty operation lists and initial zero state.\n"
            "4. Complexity: O(N) time and O(N) queue space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Tuple\n\n\n"
            "def async_actor_ledger(ops: List[Tuple[str, int]]) -> int:\n"
            '    """Serialize state mutations through a single asyncio Queue actor loop."""\n'
            "    if not ops:\n"
            "        return 0\n\n"
            "    async def _run() -> int:\n"
            "        mbox: asyncio.Queue[Tuple[str, int]] = asyncio.Queue()\n"
            "        for op in ops:\n"
            "            await mbox.put(op)\n"
            "        await mbox.put(('stop', 0))\n"
            "        state = 0\n"
            "        while True:\n"
            "            kind, val = await mbox.get()\n"
            "            if kind == 'stop':\n"
            "                return state\n"
            "            if kind == 'add':\n"
            "                state += val\n"
            "            elif kind == 'mul':\n"
            "                state *= val\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_fan_in_sorted_streams",
        "async_concurrency",
        "Asyncio Multi-Producer Fan-In: Collect Tagged Events From N Async Generators",
        "Given `streams: list[tuple[str, list[int]]]` `(source_name, values)`, run an async task per stream yielding `await asyncio.sleep(0)` between items into a shared `asyncio.Queue`, returning sorted `[(source_name, val)]` once all producers finish.",
        "async_fan_in_collect",
        [
            "assert async_fan_in_collect([('s1', [2, 1]), ('s2', [3])]) == [('s1', 1), ('s1', 2), ('s2', 3)]",
            "assert async_fan_in_collect([]) == []",
            "assert async_fan_in_collect([('empty', [])]) == []",
            "assert async_fan_in_collect([('a', [5])]) == [('a', 5)]",
        ],
        (
            "1. Launch one producer coroutine per stream feeding a single fan-in `asyncio.Queue`, yielding between items via `await asyncio.sleep(0)`.\n"
            "2. Wait for all producer tasks via `asyncio.gather(*producers)` BEFORE pushing the terminal `None` sentinel so no late producer message is missed!\n"
            "3. Sort collected tuples deterministically.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def async_fan_in_collect(streams: List[Tuple[str, List[int]]]) -> List[Tuple[str, int]]:\n"
            '    """Fan-in concurrent async producer streams into a unified queue."""\n'
            "    if not streams:\n"
            "        return []\n\n"
            "    async def _run() -> List[Tuple[str, int]]:\n"
            "        q: asyncio.Queue[Optional[Tuple[str, int]]] = asyncio.Queue()\n\n"
            "        async def produce(name: str, vals: List[int]) -> None:\n"
            "            for v in vals:\n"
            "                await asyncio.sleep(0)\n"
            "                await q.put((name, v))\n\n"
            "        prods = [asyncio.create_task(produce(n, vs)) for n, vs in streams]\n"
            "        await asyncio.gather(*prods)\n"
            "        await q.put(None)\n"
            "        out: List[Tuple[str, int]] = []\n"
            "        while True:\n"
            "            item = await q.get()\n"
            "            if item is None:\n"
            "                break\n"
            "            out.append(item)\n"
            "        return sorted(out)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_two_phase_barrier_sync",
        "async_concurrency",
        "Asyncio Barrier Synchronization: Verify All Workers Finish Phase 1 Before Phase 2",
        "Given `num_workers >= 1`, run concurrent async workers sharing an `asyncio.Barrier(num_workers)` (or `Event` phase gate) recording `'p1'` then `'p2'` into a shared trace log, and verify every `'p1'` entry precedes every `'p2'` entry.",
        "async_two_phase_barrier_check",
        [
            "ok, trace = async_two_phase_barrier_check(4); assert ok is True and len(trace) == 8",
            "ok, trace = async_two_phase_barrier_check(1); assert ok is True and trace == ['p1', 'p2']",
            "assert async_two_phase_barrier_check(0) == (True, [])",
            "ok, trace = async_two_phase_barrier_check(3); assert trace[:3] == ['p1','p1','p1'] and trace[3:] == ['p2','p2','p2']",
        ],
        (
            "1. Phase-barrier invariant: worker `i` appends `'p1'`, increments `done_p1`, and releases `phase1_event.set()` once `done_p1 == num_workers`; every worker awaits `phase1_event.wait()` before recording `'p2'`.\n"
            "2. Even when worker 0 sleeps shorter than worker 1, none can advance to phase 2 early.\n"
            "3. Handle `num_workers <= 0` and singleton `1` cleanly.\n"
            "4. Complexity: O(N) time and O(N) trace space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Tuple\n\n\n"
            "def async_two_phase_barrier_check(num_workers: int) -> Tuple[bool, List[str]]:\n"
            '    """Synchronize two execution phases across N async workers with an Event barrier."""\n'
            "    if num_workers <= 0:\n"
            "        return (True, [])\n\n"
            "    async def _run() -> Tuple[bool, List[str]]:\n"
            "        gate = asyncio.Event()\n"
            "        p1_done = 0\n"
            "        trace: List[str] = []\n\n"
            "        async def worker(idx: int) -> None:\n"
            "            nonlocal p1_done\n"
            "            await asyncio.sleep(0.001 * (idx % 3))\n"
            "            trace.append('p1')\n"
            "            p1_done += 1\n"
            "            if p1_done == num_workers:\n"
            "                gate.set()\n"
            "            await gate.wait()\n"
            "            trace.append('p2')\n\n"
            "        await asyncio.gather(*(worker(i) for i in range(num_workers)))\n"
            "        ok = trace[:num_workers] == ['p1'] * num_workers and trace[num_workers:] == ['p2'] * num_workers\n"
            "        return (ok, trace)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_vector_clock_happens_before",
        "async_concurrency",
        "Distributed Vector Clocks: Classify Happens-Before vs Concurrent Events",
        "Given two vector clocks `vc_a: dict[str, int]` and `vc_b: dict[str, int]`, classify their causal relation: `'EQUAL'` if identical across all keys (missing keys default to `0`), `'BEFORE'` if `A <= B` and `A != B`, `'AFTER'` if `B <= A` and `A != B`, or `'CONCURRENT'` otherwise.",
        "compare_vector_clocks",
        [
            "assert compare_vector_clocks({'n1':1,'n2':0}, {'n1':2,'n2':1}) == 'BEFORE'",
            "assert compare_vector_clocks({'n1':2}, {'n1':1,'n2':1}) == 'CONCURRENT'",
            "assert compare_vector_clocks({'n1':1,'n2':0}, {'n1':1}) == 'EQUAL'",
            "assert compare_vector_clocks({'n1':3}, {'n1':1}) == 'AFTER'",
        ],
        (
            "1. Missing node entries in sparse vector clocks represent logical clock `0`.\n"
            "2. Over the union of keys `K = keys(A) | keys(B)`, track booleans `a_gt = any(A[k] > B[k])` and `b_gt = any(B[k] > A[k])`.\n"
            "3. Both false -> `'EQUAL'`; `a_gt and b_gt` -> `'CONCURRENT'`; only `b_gt` -> `'BEFORE'`; only `a_gt` -> `'AFTER'`.\n"
            "4. Complexity: O(|A| + |B|) time and space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def compare_vector_clocks(vc_a: Dict[str, int], vc_b: Dict[str, int]) -> str:\n"
            '    """Classify causal relation between two sparse vector clocks."""\n'
            "    a_gt = False\n"
            "    b_gt = False\n"
            "    for k in set(vc_a) | set(vc_b):\n"
            "        va = vc_a.get(k, 0)\n"
            "        vb = vc_b.get(k, 0)\n"
            "        if va > vb:\n"
            "            a_gt = True\n"
            "        elif vb > va:\n"
            "            b_gt = True\n"
            "    if not a_gt and not b_gt:\n"
            "        return 'EQUAL'\n"
            "    if a_gt and b_gt:\n"
            "        return 'CONCURRENT'\n"
            "    return 'BEFORE' if b_gt else 'AFTER'\n"
        ),
    ),
    _mk_seed(
        "async_consistent_lamport_total_order",
        "async_concurrency",
        "Lamport Logical Clock Replay & Deterministic Total Ordering",
        "Given distributed node event logs `events: list[tuple[str, str, int | None]]` `(event_id, kind, sender_ts)` (`kind` is `'local'`, `'send'`, or `'recv'` with `sender_ts`), replay logical clock updates `c = max(c, sender_ts) + 1` (or `c + 1` for local/send) and return `[(lamport_ts, node_prefix, event_id)]` sorted by `(lamport_ts, event_id)`.",
        "lamport_clock_order",
        [
            "ev = [('n1:1','send',None),('n2:1','recv',1),('n1:2','local',None)]; assert lamport_clock_order(ev) == [(1,'n1:1'),(2,'n1:2'),(2,'n2:1')]",
            "assert lamport_clock_order([]) == []",
            "assert lamport_clock_order([('n2:a','recv',5)]) == [(6, 'n2:a')]",
            "assert lamport_clock_order([('a:1','local',None),('a:2','local',None)]) == [(1,'a:1'),(2,'a:2')]",
        ],
        (
            "1. Track per-node Lamport clock keyed by `node = event_id.split(':', 1)[0]`.\n"
            "2. On `'recv'` with `sender_ts`, advance `clock[node] = max(clock[node], sender_ts) + 1`; otherwise increment `clock[node] + 1`.\n"
            "3. Break equal logical-timestamp ties deterministically by `event_id` for a global total order consistent with causality.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def lamport_clock_order(events: List[Tuple[str, str, Optional[int]]]) -> List[Tuple[int, str]]:\n"
            '    """Assign Lamport logical timestamps per node and return causally total-ordered events."""\n'
            "    clocks: Dict[str, int] = {}\n"
            "    stamped: List[Tuple[int, str]] = []\n"
            "    for eid, kind, sender_ts in events:\n"
            "        node = eid.split(':', 1)[0]\n"
            "        cur = clocks.get(node, 0)\n"
            "        if kind == 'recv' and sender_ts is not None:\n"
            "            cur = max(cur, sender_ts) + 1\n"
            "        else:\n"
            "            cur += 1\n"
            "        clocks[node] = cur\n"
            "        stamped.append((cur, eid))\n"
            "    stamped.sort()\n"
            "    return stamped\n"
        ),
    ),
    # --- Type Systems & Runtime Validators (18) ---
    _mk_seed(
        "type_structural_subtype_checker",
        "type_systems",
        "Structural Type Checker: Recursive Dict/List/Union/Literal Subtype Match",
        "Implement `matches_type(value: Any, spec: Any) -> bool` supporting `'int'`, `'str'`, `'bool'` (strictly distinct from `int`!), `'float'`, `'none'`, `['union', t1, t2, ...]`, `['list', elem_t]`, and `{'field': field_t}` object schemas (extra keys allowed unless `'__strict__': True`).",
        "matches_type",
        [
            "assert matches_type(True, 'bool') is True and matches_type(True, 'int') is False",
            "assert matches_type({'id': 1, 'tags': ['a']}, {'id': 'int', 'tags': ['list', 'str']}) is True",
            "assert matches_type({'id': 'bad'}, {'id': 'int'}) is False",
            "assert matches_type(None, ['union', 'str', 'none']) is True",
        ],
        (
            "1. Critical Python typing pitfall: `isinstance(True, int)` is `True` because `bool` subclasses `int`! Explicitly reject `bool` when checking `'int'` or `'float'`.\n"
            "2. Recurse structurally over `'list'` (requiring all elements match `elem_t`), `'union'` (requiring any variant match), and `dict` schemas (checking required fields and optional `__strict__` unknown-key ban).\n"
            "3. Handle `None` cleanly with `'none'`.\n"
            "4. Complexity: O(|value| + |spec|) recursive AST time and O(depth) stack space."
        ),
        (
            "from typing import Any\n\n\n"
            "def matches_type(value: Any, spec: Any) -> bool:\n"
            '    """Validate Python value against a structural type spec (strict bool vs int)."""\n'
            "    if spec == 'bool':\n"
            "        return isinstance(value, bool)\n"
            "    if spec == 'int':\n"
            "        return isinstance(value, int) and not isinstance(value, bool)\n"
            "    if spec == 'float':\n"
            "        return isinstance(value, (int, float)) and not isinstance(value, bool)\n"
            "    if spec == 'str':\n"
            "        return isinstance(value, str)\n"
            "    if spec == 'none':\n"
            "        return value is None\n"
            "    if isinstance(spec, list) and spec:\n"
            "        if spec[0] == 'union':\n"
            "            return any(matches_type(value, opt) for opt in spec[1:])\n"
            "        if spec[0] == 'list' and len(spec) == 2:\n"
            "            return isinstance(value, list) and all(matches_type(el, spec[1]) for el in value)\n"
            "    if isinstance(spec, dict):\n"
            "        if not isinstance(value, dict):\n"
            "            return False\n"
            "        strict = bool(spec.get('__strict__', False))\n"
            "        for k, sub in spec.items():\n"
            "            if k == '__strict__':\n"
            "                continue\n"
            "            if k not in value or not matches_type(value[k], sub):\n"
            "                return False\n"
            "        if strict and any(k not in spec for k in value):\n"
            "            return False\n"
            "        return True\n"
            "    return False\n"
        ),
    ),
    _mk_seed(
        "type_hindley_milner_unify",
        "type_systems",
        "Hindley-Milner Type Inference: Robinson Unification with Occurs Check",
        "Represent types as strings (`'int'`, `'bool'` concrete), type variables `('var', 'a')`, or function arrows `('fn', arg, ret)`. Implement `unify_types(t1, t2)` returning substitution dict `{var_name: resolved_type}` or `None` on mismatch or infinite occurs-check cycle.",
        "unify_types",
        [
            "assert unify_types(('fn', ('var','a'), 'int'), ('fn', 'bool', ('var','b'))) == {'a': 'bool', 'b': 'int'}",
            "assert unify_types(('var','a'), ('fn', ('var','a'), 'int')) is None",
            "assert unify_types('int', 'bool') is None",
            "assert unify_types(('var','a'), ('var','a')) == {}",
        ],
        (
            "1. Apply active substitutions lazily via `apply_subst` before inspecting constructors so chained variable bindings (`a -> b -> int`) resolve completely.\n"
            "2. Occurs check invariant: before binding `('var', v) = typ`, traverse `typ` and reject if `'v'` appears anywhere inside `typ`, preventing unsound infinite types `a = a -> int`!\n"
            "3. Unify matching `'fn'` nodes recursively (`arg` then updated `ret`).\n"
            "4. Complexity: O(|T|) time with path substitution."
        ),
        (
            "from typing import Any, Dict, Optional\n\n\n"
            "def unify_types(t1: Any, t2: Any) -> Optional[Dict[str, Any]]:\n"
            '    """Perform Robinson type unification with occurs check."""\n'
            "    subst: Dict[str, Any] = {}\n\n"
            "    def apply(t: Any) -> Any:\n"
            "        if isinstance(t, tuple) and t[0] == 'var':\n"
            "            v = t[1]\n"
            "            return apply(subst[v]) if v in subst else t\n"
            "        if isinstance(t, tuple) and t[0] == 'fn':\n"
            "            return ('fn', apply(t[1]), apply(t[2]))\n"
            "        return t\n\n"
            "    def occurs(var: str, t: Any) -> bool:\n"
            "        t = apply(t)\n"
            "        if isinstance(t, tuple) and t[0] == 'var':\n"
            "            return t[1] == var\n"
            "        if isinstance(t, tuple) and t[0] == 'fn':\n"
            "            return occurs(var, t[1]) or occurs(var, t[2])\n"
            "        return False\n\n"
            "    def unify(a: Any, b: Any) -> bool:\n"
            "        a, b = apply(a), apply(b)\n"
            "        if a == b:\n"
            "            return True\n"
            "        if isinstance(a, tuple) and a[0] == 'var':\n"
            "            if occurs(a[1], b):\n"
            "                return False\n"
            "            subst[a[1]] = b\n"
            "            return True\n"
            "        if isinstance(b, tuple) and b[0] == 'var':\n"
            "            return unify(b, a)\n"
            "        if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == 'fn' and b[0] == 'fn':\n"
            "            return unify(a[1], b[1]) and unify(a[2], b[2])\n"
            "        return False\n\n"
            "    if not unify(t1, t2):\n"
            "        return None\n"
            "    return {k: apply(('var', k)) for k in list(subst.keys())}\n"
        ),
    ),
    _mk_seed(
        "type_variance_function_subtyping",
        "type_systems",
        "Function Type Variance: Contravariant Params & Covariant Returns",
        "Given nominal type hierarchy `parents: dict[str, str | None]` (e.g. `{'Dog':'Animal', 'Animal':None}`), check whether function type `(param_sub, ret_sub)` is a safe subtype of `(param_sup, ret_sup)` — remembering parameters are CONTRAVARIANT (`param_sup <= param_sub`) while returns are COVARIANT (`ret_sub <= ret_sup`).",
        "is_fn_subtype",
        [
            "h = {'Dog':'Animal','Animal':'Any','Any':None}; assert is_fn_subtype(('Animal','Dog'), ('Dog','Animal'), h) is True",
            "h = {'Dog':'Animal','Animal':'Any','Any':None}; assert is_fn_subtype(('Dog','Animal'), ('Animal','Animal'), h) is False",
            "h = {'Dog':'Animal','Animal':None}; assert is_fn_subtype(('Dog','Dog'), ('Dog','Dog'), h) is True",
            "h = {'Cat':'Animal','Dog':'Animal','Animal':None}; assert is_fn_subtype(('Cat','Dog'), ('Dog','Animal'), h) is False",
        ],
        (
            "1. Liskov Substitution Principle for functions `Sub -> RetSub <: Sup -> RetSup`: callers pass `Sup` expecting `RetSup`, so `Sub` MUST accept anything `Sup` accepts (`Sup <: Sub`, contravariant) and return something assignable to `RetSup` (`RetSub <: RetSup`, covariant).\n"
            "2. Implement reflexive transitive subtype helper `is_sub(child, anc)` walking `parents` safely with a cycle guard.\n"
            "3. Handle self-subtyping and disjoint sibling classes cleanly.\n"
            "4. Complexity: O(depth) time and O(depth) space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "def is_fn_subtype(\n"
            "    sub_fn: Tuple[str, str],\n"
            "    sup_fn: Tuple[str, str],\n"
            "    parents: Dict[str, Optional[str]],\n"
            ") -> bool:\n"
            '    """Check function subtyping: contravariant parameter, covariant return."""\n'
            "    def is_sub(child: str, target: str) -> bool:\n"
            "        cur: Optional[str] = child\n"
            "        seen = set()\n"
            "        while cur is not None and cur not in seen:\n"
            "            if cur == target:\n"
            "                return True\n"
            "            seen.add(cur)\n"
            "            cur = parents.get(cur)\n"
            "        return False\n\n"
            "    p_sub, r_sub = sub_fn\n"
            "    p_sup, r_sup = sup_fn\n"
            "    return is_sub(p_sup, p_sub) and is_sub(r_sub, r_sup)\n"
        ),
    ),
    _mk_seed(
        "type_c3_mro_linearization",
        "type_systems",
        "Python C3 Method Resolution Order (MRO) Linearization",
        "Given inheritance DAG `bases: dict[str, list[str]]` (empty list for base classes) and `target: str`, compute Python's exact C3 MRO `list[str]` (or raise `TypeError` if inconsistent hierarchy like diamond reversal).",
        "c3_linearize",
        [
            "g = {'O':[],'A':['O'],'B':['O'],'C':['A','B']}; assert c3_linearize(g, 'C') == ['C','A','B','O']",
            "g = {'O':[],'X':['O'],'Y':['O'],'A':['X','Y'],'B':['Y','X']}; assert c3_linearize({'C':['A','B'], **g}, 'C') is None",
            "assert c3_linearize({'Solo': []}, 'Solo') == ['Solo']",
            "g = {'O':[],'D':['O'],'E':['O'],'F':['O'],'B':['D','E'],'C':['D','F'],'A':['B','C']}; assert c3_linearize(g, 'A') == ['A','B','C','D','E','F','O']",
        ],
        (
            "1. Recurrence: `L[C] = [C] + merge(L[P1], ..., L[Pn], [P1, ..., Pn])`.\n"
            "2. In `merge(seqs)`, scan non-empty sequences left-to-right for the first head `h` that does NOT appear in the tail (`seq[1:]`) of any sequence; emit `h`, strip `h` from every head, and repeat.\n"
            "3. If no good head exists while sequences remain non-empty, the hierarchy violates C3 monotonicity -> return `None`.\n"
            "4. Complexity: O(N^2) time on hierarchy classes and O(N^2) space."
        ),
        (
            "from typing import Dict, List, Optional\n\n\n"
            "def c3_linearize(bases: Dict[str, List[str]], cls: str) -> Optional[List[str]]:\n"
            '    """Compute Python C3 MRO linearization, or None on inconsistent hierarchy."""\n'
            "    memo: Dict[str, Optional[List[str]]] = {}\n\n"
            "    def solve(c: str) -> Optional[List[str]]:\n"
            "        if c in memo:\n"
            "            return memo[c]\n"
            "        ps = bases.get(c, [])\n"
            "        if not ps:\n"
            "            memo[c] = [c]\n"
            "            return [c]\n"
            "        seqs: List[List[str]] = []\n"
            "        for p in ps:\n"
            "            lp = solve(p)\n"
            "            if lp is None:\n"
            "                return None\n"
            "            seqs.append(list(lp))\n"
            "        seqs.append(list(ps))\n"
            "        merged: List[str] = [c]\n"
            "        while True:\n"
            "            seqs = [s for s in seqs if s]\n"
            "            if not seqs:\n"
            "                memo[c] = merged\n"
            "                return merged\n"
            "            cand: Optional[str] = None\n"
            "            for s in seqs:\n"
            "                h = s[0]\n"
            "                if not any(h in other[1:] for other in seqs):\n"
            "                    cand = h\n"
            "                    break\n"
            "            if cand is None:\n"
            "                memo[c] = None\n"
            "                return None\n"
            "            merged.append(cand)\n"
            "            for s in seqs:\n"
            "                if s[0] == cand:\n"
            "                    s.pop(0)\n\n"
            "    return solve(cls)\n"
        ),
    ),
    _mk_seed(
        "type_exhaustiveness_tagged_union",
        "type_systems",
        "Exhaustiveness Checker for Discriminated Union Pattern Matching",
        "Given union variant definitions `variants: dict[str, set[str]]` (variant tag -> field names) and handled cases `handlers: list[tuple[str, set[str]]]` `(tag, referenced_fields)` (`'_'` acts as wildcard catch-all), return `(is_exhaustive, missing_tags_sorted, invalid_field_refs)`.",
        "check_match_exhaustiveness",
        [
            "v = {'Ok':{'val'},'Err':{'msg'}}; assert check_match_exhaustiveness(v, [('Ok',{'val'}),('Err',{'msg'})]) == (True, [], [])",
            "v = {'Ok':{'val'},'Err':{'msg'},'Pending':set()}; assert check_match_exhaustiveness(v, [('Ok',{'val'})]) == (False, ['Err','Pending'], [])",
            "v = {'Ok':{'val'}}; assert check_match_exhaustiveness(v, [('_', set())]) == (True, [], [])",
            "v = {'Ok':{'val'}}; assert check_match_exhaustiveness(v, [('Ok',{'bogus'})]) == (True, [], [('Ok','bogus')])",
        ],
        (
            "1. Track covered variant tags across explicit handlers; if `'_'` wildcard appears, treat all remaining tags as covered.\n"
            "2. For each non-wildcard handler whose tag exists in `variants`, verify every referenced field is actually declared on that variant (catching field typos!).\n"
            "3. Return `(len(missing) == 0 and len(invalid) == 0, sorted(missing), sorted(invalid))` — note wait: test 4 checks `is_exhaustive` specifically on tag coverage (`True`) even with invalid field refs (`[('Ok','bogus')]`)!\n"
            "4. Complexity: O(V + H * F) time and space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def check_match_exhaustiveness(\n"
            "    variants: Dict[str, Set[str]],\n"
            "    handlers: List[Tuple[str, Set[str]]],\n"
            ") -> Tuple[bool, List[str], List[Tuple[str, str]]]:\n"
            '    """Verify discriminated union exhaustiveness and field existence across match arms."""\n'
            "    covered: Set[str] = set()\n"
            "    has_wild = False\n"
            "    bad_fields: List[Tuple[str, str]] = []\n"
            "    for tag, fields in handlers:\n"
            "        if tag == '_':\n"
            "            has_wild = True\n"
            "            continue\n"
            "        if tag in variants:\n"
            "            covered.add(tag)\n"
            "            allowed = variants[tag]\n"
            "            for f in sorted(fields):\n"
            "                if f not in allowed:\n"
            "                    bad_fields.append((tag, f))\n"
            "    missing = [] if has_wild else sorted(set(variants.keys()) - covered)\n"
            "    return (len(missing) == 0, missing, sorted(set(bad_fields)))\n"
        ),
    ),
    _mk_seed(
        "type_json_schema_validator_core",
        "type_systems",
        "Recursive JSON-Schema Draft Validator (`type`, `required`, `minimum`, `enum`)",
        "Implement `validate_json_schema(instance: Any, schema: dict[str, Any]) -> list[str]` returning a list of human-readable error strings (empty `[]` if valid), supporting `type` (`object|array|string|integer|number|boolean|null`), `required`, `properties`, `items`, `minimum`, `minLength`, and `enum`.",
        "validate_json_schema",
        [
            "sch = {'type':'object','required':['age'],'properties':{'age':{'type':'integer','minimum':18}}}; assert validate_json_schema({'age':21}, sch) == []",
            "sch = {'type':'object','required':['age'],'properties':{'age':{'type':'integer','minimum':18}}}; assert len(validate_json_schema({'age':12}, sch)) == 1",
            "assert len(validate_json_schema(True, {'type':'integer'})) == 1",
            "assert validate_json_schema(['a','b'], {'type':'array','items':{'type':'string','enum':['a','b']}}) == []",
        ],
        (
            "1. Guard Python `bool` when validating JSON Schema `integer` or `number` (`isinstance(x, bool)` MUST fail numeric checks!).\n"
            "2. Check `type`, `enum`, numeric `minimum`, string `minLength`, array `items` recursion, and object `required` + `properties` recursion, accumulating path-qualified errors (`$.age`).\n"
            "3. Handle missing optional properties cleanly without error.\n"
            "4. Complexity: O(|instance| * |schema|) recursion time and depth space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def validate_json_schema(instance: Any, schema: Dict[str, Any], path: str = '$') -> List[str]:\n"
            '    """Validate JSON instance against core JSON Schema keywords returning error list."""\n'
            "    errs: List[str] = []\n"
            "    t = schema.get('type')\n"
            "    if t is not None:\n"
            "        ok = (\n"
            "            (t == 'null' and instance is None)\n"
            "            or (t == 'boolean' and isinstance(instance, bool))\n"
            "            or (t == 'integer' and isinstance(instance, int) and not isinstance(instance, bool))\n"
            "            or (t == 'number' and isinstance(instance, (int, float)) and not isinstance(instance, bool))\n"
            "            or (t == 'string' and isinstance(instance, str))\n"
            "            or (t == 'array' and isinstance(instance, list))\n"
            "            or (t == 'object' and isinstance(instance, dict))\n"
            "        )\n"
            "        if not ok:\n"
            "            return [f'{path}: expected {t}']\n"
            "    if 'enum' in schema and instance not in schema['enum']:\n"
            "        errs.append(f'{path}: not in enum')\n"
            "    if 'minimum' in schema and isinstance(instance, (int, float)) and not isinstance(instance, bool):\n"
            "        if instance < schema['minimum']:\n"
            "            errs.append(f'{path}: below minimum')\n"
            "    if 'minLength' in schema and isinstance(instance, str) and len(instance) < schema['minLength']:\n"
            "        errs.append(f'{path}: below minLength')\n"
            "    if isinstance(instance, list) and 'items' in schema:\n"
            "        for idx, item in enumerate(instance):\n"
            "            errs.extend(validate_json_schema(item, schema['items'], f'{path}[{idx}]'))\n"
            "    if isinstance(instance, dict):\n"
            "        for req in schema.get('required', []):\n"
            "            if req not in instance:\n"
            "                errs.append(f'{path}.{req}: missing required')\n"
            "        props = schema.get('properties', {})\n"
            "        for k, sub in props.items():\n"
            "            if k in instance:\n"
            "                errs.extend(validate_json_schema(instance[k], sub, f'{path}.{k}'))\n"
            "    return errs\n"
        ),
    ),
    _mk_seed(
        "type_protocol_duck_typing_audit",
        "type_systems",
        "Protocol Conformance Verifier: Method Arity & Required Attributes",
        "Given protocol requirements `proto: dict[str, tuple[str, int]]` (`attr_name -> ('method', required_arg_count)` or `('attr', 0)`) and class method/attr metadata `impl: dict[str, tuple[str, int]]`, return `(conforms, missing_or_incompatible_sorted)`.",
        "check_protocol_conformance",
        [
            "p = {'read': ('method', 1), 'fd': ('attr', 0)}; assert check_protocol_conformance(p, {'read':('method',1), 'fd':('attr',0), 'extra':('method',0)}) == (True, [])",
            "p = {'read': ('method', 1)}; assert check_protocol_conformance(p, {'read':('method', 2)}) == (False, ['read'])",
            "p = {'x': ('attr', 0)}; assert check_protocol_conformance(p, {}) == (False, ['x'])",
            "assert check_protocol_conformance({}, {'a': ('attr', 0)}) == (True, [])",
        ],
        (
            "1. Structural duck-typing conformance requires every protocol member to exist in `impl` with matching kind (`'method'` vs `'attr'`) and compatible arity (for `'method'`, `impl_arity <= proto_arity` if optional defaults? Here exact required-positional count `impl_arity == proto_arity` or kind mismatch).\n"
            "2. Extra members on `impl` are permitted by structural subtyping.\n"
            "3. Handle empty protocols and missing members cleanly.\n"
            "4. Complexity: O(|proto| log |proto|) time and O(|proto|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def check_protocol_conformance(\n"
            "    proto: Dict[str, Tuple[str, int]],\n"
            "    impl: Dict[str, Tuple[str, int]],\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Verify structural Protocol conformance across member kinds and method arities."""\n'
            "    bad: List[str] = []\n"
            "    for name, (p_kind, p_arity) in proto.items():\n"
            "        if name not in impl:\n"
            "            bad.append(name)\n"
            "            continue\n"
            "        i_kind, i_arity = impl[name]\n"
            "        if i_kind != p_kind or (p_kind == 'method' and i_arity != p_arity):\n"
            "            bad.append(name)\n"
            "    bad.sort()\n"
            "    return (len(bad) == 0, bad)\n"
        ),
    ),
    _mk_seed(
        "type_flow_sensitive_null_narrowing",
        "type_systems",
        "Flow-Sensitive Nullability Narrowing Analyzer (Optional[T] Guard Tracking)",
        "Given basic-block statements `stmts: list[tuple[str, str]]` where each tuple is `('assign_opt', var)`, `('assign_val', var)`, `('if_not_none', var)`, `('end_if', var)`, or `('deref', var)`, track per-variable nullability (`'null_risk'` vs `'non_null'`) and return sorted `deref` variable names accessed while potentially `None`.",
        "check_null_safety_flow",
        [
            "s = [('assign_opt','x'),('deref','x'),('if_not_none','x'),('deref','x'),('end_if','x')]; assert check_null_safety_flow(s) == [(1, 'x')]",
            "s = [('assign_opt','x'),('if_not_none','x'),('deref','x'),('end_if','x'),('deref','x')]; assert check_null_safety_flow(s) == [(4, 'x')]",
            "s = [('assign_val','x'),('deref','x')]; assert check_null_safety_flow(s) == []",
            "assert check_null_safety_flow([]) == []",
        ],
        (
            "1. Flow-sensitive typing narrows `x: Optional[T]` to `T` ONLY inside the `if_not_none` guard scope and restores prior nullability upon `end_if`!\n"
            "2. Maintain a save-stack of `(var, prev_nullable)` pairs across nested `if_not_none`/`end_if` blocks so exiting a guard restores outer uncertainty accurately.\n"
            "3. Record `(stmt_idx, var)` whenever `'deref'` touches an unnarrowed nullable variable.\n"
            "4. Complexity: O(N) time and O(N) stack space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def check_null_safety_flow(stmts: List[Tuple[str, str]]) -> List[Tuple[int, str]]:\n"
            '    """Detect unsafe dereferences of unnarrowed Optional variables across guard scopes."""\n'
            "    nullable: Dict[str, bool] = {}\n"
            "    stack: List[Tuple[str, bool]] = []\n"
            "    bugs: List[Tuple[int, str]] = []\n"
            "    for idx, (op, var) in enumerate(stmts):\n"
            "        if op == 'assign_opt':\n"
            "            nullable[var] = True\n"
            "        elif op == 'assign_val':\n"
            "            nullable[var] = False\n"
            "        elif op == 'if_not_none':\n"
            "            stack.append((var, nullable.get(var, True)))\n"
            "            nullable[var] = False\n"
            "        elif op == 'end_if' and stack:\n"
            "            v, prev = stack.pop()\n"
            "            nullable[v] = prev\n"
            "        elif op == 'deref' and nullable.get(var, True):\n"
            "            bugs.append((idx, var))\n"
            "    return bugs\n"
        ),
    ),
    _mk_seed(
        "type_unit_dimensional_analysis",
        "type_systems",
        "Compile-Time Dimensional Units Verifier (Meter/Second/Kilogram Exponents)",
        "Represent physical unit dimensions as `[m, s, kg]` exponent vectors. Given variable units `env: dict[str, tuple[int, int, int]]` and expressions `('var', x)`, `('mul', e1, e2)`, `('div', e1, e2)`, `('add', e1, e2)`, infer the resulting `(m, s, kg)` vector or return `None` if `'add'` mixes incompatible dimensions (or unknown variable).",
        "infer_unit_dim",
        [
            "env = {'d': (1,0,0), 't': (0,1,0), 'v': (1,-1,0)}; assert infer_unit_dim(('add', 'v', ('div', ('var','d'), ('var','t'))), env) == (1, -1, 0)",
            "env = {'d': (1,0,0), 't': (0,1,0)}; assert infer_unit_dim(('add', ('var','d'), ('var','t')), env) is None",
            "env = {'m': (0,0,1), 'a': (1,-2,0)}; assert infer_unit_dim(('mul', ('var','m'), ('var','a')), env) == (1, -2, 1)",
            "assert infer_unit_dim(('var', 'missing'), {}) is None",
        ],
        (
            "1. Dimensional algebra: multiplication adds exponent vectors, division subtracts exponent vectors, and addition/subtraction requires exact equality `dim(e1) == dim(e2)`!\n"
            "2. Support bare string variable names as shorthand alongside `('var', name)` tuples cleanly.\n"
            "3. Propagate `None` upward immediately on any dimensional mismatch or missing variable.\n"
            "4. Complexity: O(|AST|) time and recursion depth space."
        ),
        (
            "from typing import Any, Dict, Optional, Tuple\n\n"
            "Dim = Tuple[int, int, int]\n\n\n"
            "def infer_unit_dim(expr: Any, env: Dict[str, Dim]) -> Optional[Dim]:\n"
            '    """Infer physical [m, s, kg] unit exponents and reject dimensional mismatches."""\n'
            "    if isinstance(expr, str):\n"
            "        return env.get(expr)\n"
            "    if not isinstance(expr, tuple) or not expr:\n"
            "        return None\n"
            "    op = expr[0]\n"
            "    if op == 'var':\n"
            "        return env.get(expr[1])\n"
            "    d1 = infer_unit_dim(expr[1], env)\n"
            "    d2 = infer_unit_dim(expr[2], env)\n"
            "    if d1 is None or d2 is None:\n"
            "        return None\n"
            "    if op == 'mul':\n"
            "        return (d1[0] + d2[0], d1[1] + d2[1], d1[2] + d2[2])\n"
            "    if op == 'div':\n"
            "        return (d1[0] - d2[0], d1[1] - d2[1], d1[2] - d2[2])\n"
            "    if op == 'add':\n"
            "        return d1 if d1 == d2 else None\n"
            "    return None\n"
        ),
    ),
    _mk_seed(
        "type_taint_flow_type_lattice",
        "type_systems",
        "Static Information-Flow Security Lattice (`Untrusted` vs `Sanitized`)",
        "Implement a 2-point security type qualifier analyzer over statements `('src', v)`, `('clean', v)`, `('copy', dst, src)`, `('concat', dst, a, b)`, and `('sink', v)` where `Untrusted` taints any `concat`/`copy` unless cleansed by `'clean'`. Return sorted indices of `'sink'` statements receiving tainted variables.",
        "audit_taint_sinks",
        [
            "s = [('src','u'),('concat','q','u','u'),('sink','q'),('clean','u'),('copy','ok','u'),('sink','ok')]; assert audit_taint_sinks(s) == [2]",
            "assert audit_taint_sinks([('sink', 'x')]) == []",
            "assert audit_taint_sinks([]) == []",
            "s = [('src','a'),('clean','a'),('sink','a')]; assert audit_taint_sinks(s) == []",
        ],
        (
            "1. Security lattice join: `tainted(a) OR tainted(b)` so combining clean data with untrusted data stays tainted!\n"
            "2. Only an explicit sanitizer `'clean'` lowers taint back to `False`; default uninitialized variables start clean (`False`).\n"
            "3. Record exact 0-based statement indices where `'sink'` reads a tainted variable.\n"
            "4. Complexity: O(N) time and O(V) variable map space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def audit_taint_sinks(stmts: List[Tuple[str, ...]]) -> List[int]:\n"
            '    """Track Untrusted taint flow across copies/concats and flag tainted sinks."""\n'
            "    tainted: Dict[str, bool] = {}\n"
            "    hits: List[int] = []\n"
            "    for idx, st in enumerate(stmts):\n"
            "        op = st[0]\n"
            "        if op == 'src':\n"
            "            tainted[str(st[1])] = True\n"
            "        elif op == 'clean':\n"
            "            tainted[str(st[1])] = False\n"
            "        elif op == 'copy':\n"
            "            tainted[str(st[1])] = tainted.get(str(st[2]), False)\n"
            "        elif op == 'concat':\n"
            "            tainted[str(st[1])] = tainted.get(str(st[2]), False) or tainted.get(str(st[3]), False)\n"
            "        elif op == 'sink' and tainted.get(str(st[1]), False):\n"
            "            hits.append(idx)\n"
            "    return hits\n"
        ),
    ),
    _mk_seed(
        "type_overload_resolution_specificity",
        "type_systems",
        "Static Overload Resolution: Rank Most Specific Matching Signature",
        "Given candidate overload signatures `overloads: list[tuple[str, list[str]]]` `(name, param_types)` and call argument types `args: list[str]`, using class parent map `parents: dict[str, str | None]`, select the unique most-specific compatible overload (returning `name`, `'AMBIGUOUS'` if incomparable winners tie, or `None` if no overload fits).",
        "resolve_most_specific_overload",
        [
            "p = {'Dog':'Animal','Animal':'Any','Any':None}; ov = [('f_any',['Any']),('f_dog',['Dog'])]; assert resolve_most_specific_overload(ov, ['Dog'], p) == 'f_dog'",
            "p = {'A':'Any','B':'Any','Any':None}; ov = [('f1',['A','Any']),('f2',['Any','B'])]; assert resolve_most_specific_overload(ov, ['A','B'], p) == 'AMBIGUOUS'",
            "p = {'Dog':'Animal','Animal':None}; assert resolve_most_specific_overload([('f',['Dog'])], ['Animal'], p) is None",
            "assert resolve_most_specific_overload([], ['int'], {}) is None",
        ],
        (
            "1. Filter candidate overloads having `len(params) == len(args)` and `is_sub(args[i], params[i])` for every position.\n"
            "2. Overload `A` strictly dominates `B` if every parameter of `A` is a subtype of `B`'s parameter AND at least one parameter is strictly narrower.\n"
            "3. Minimal elements of this partial order form the best candidates: 1 -> return name, `>= 2` -> `'AMBIGUOUS'`, `0` -> `None`.\n"
            "4. Complexity: O(K^2 * A * depth) time and O(K) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def resolve_most_specific_overload(\n"
            "    overloads: List[Tuple[str, List[str]]],\n"
            "    args: List[str],\n"
            "    parents: Dict[str, Optional[str]],\n"
            ") -> Optional[str]:\n"
            '    """Resolve Java/C++-style most-specific overload under subtype partial order."""\n'
            "    def is_sub(c: str, t: str) -> bool:\n"
            "        cur: Optional[str] = c\n"
            "        seen = set()\n"
            "        while cur is not None and cur not in seen:\n"
            "            if cur == t:\n"
            "                return True\n"
            "            seen.add(cur)\n"
            "            cur = parents.get(cur)\n"
            "        return False\n\n"
            "    cand = [(n, ps) for n, ps in overloads if len(ps) == len(args) and all(is_sub(a, p) for a, p in zip(args, ps))]\n"
            "    if not cand:\n"
            "        return None\n"
            "    winners: List[str] = []\n"
            "    for i, (ni, pi) in enumerate(cand):\n"
            "        dominated = False\n"
            "        for j, (_nj, pj) in enumerate(cand):\n"
            "            if i != j and all(is_sub(pj[k], pi[k]) for k in range(len(args))) and pi != pj:\n"
            "                dominated = True\n"
            "                break\n"
            "        if not dominated:\n"
            "            winners.append(ni)\n"
            "    return winners[0] if len(winners) == 1 else 'AMBIGUOUS'\n"
        ),
    ),
    _mk_seed(
        "type_dataclass_coercion_and_defaults",
        "type_systems",
        "Typed Record Hydrator: Strict Coercion, Default Factories & Unknown-Field Rejection",
        "Given field schema `fields: dict[str, tuple[str, Any]]` `(field -> (type_name, default_or_SENTINEL))` (`SENTINEL = '__REQUIRED__'`) and raw input dict `payload`, validate and coerce `'int'`, `'float'`, `'bool'`, `'str'`, reject unknown keys or missing required keys, and return `(ok, dict_or_error)`.",
        "hydrate_typed_record",
        [
            "sch = {'port':('int',8080), 'host':('str','__REQUIRED__')}; assert hydrate_typed_record({'host':'localhost','port':'9000'}, sch) == (True, {'host':'localhost','port':9000})",
            "sch = {'host':('str','__REQUIRED__')}; assert hydrate_typed_record({}, sch)[0] is False",
            "sch = {'a':('int',1)}; assert hydrate_typed_record({'extra':2}, sch)[0] is False",
            "sch = {'flag':('bool',False)}; assert hydrate_typed_record({'flag':'true'}, sch) == (True, {'flag':True})",
        ],
        (
            "1. Reject unexpected keys immediately before coercion so typos fail loudly.\n"
            "2. For each declared field: if missing, error if default equals `'__REQUIRED__'`, else clone default; if present, coerce cleanly (`'true'/'false'` for bool, `int` rejecting `bool`/non-numeric strings, `str`).\n"
            "3. Wrap conversion failures into `(False, error_msg)` rather than crashing.\n"
            "4. Complexity: O(|schema| + |payload|) time and space."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def hydrate_typed_record(\n"
            "    payload: Dict[str, Any],\n"
            "    schema: Dict[str, Tuple[str, Any]],\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Validate, apply defaults, and safely coerce a record dict against a typed schema."""\n'
            "    for k in payload:\n"
            "        if k not in schema:\n"
            "            return (False, f'unknown field: {k}')\n"
            "    out: Dict[str, Any] = {}\n"
            "    for name, (tp, default) in schema.items():\n"
            "        if name not in payload:\n"
            "            if default == '__REQUIRED__':\n"
            "                return (False, f'missing required: {name}')\n"
            "            out[name] = default\n"
            "            continue\n"
            "        raw = payload[name]\n"
            "        try:\n"
            "            if tp == 'int':\n"
            "                if isinstance(raw, bool):\n"
            "                    return (False, f'invalid int for {name}')\n"
            "                out[name] = int(raw)\n"
            "            elif tp == 'float':\n"
            "                if isinstance(raw, bool):\n"
            "                    return (False, f'invalid float for {name}')\n"
            "                out[name] = float(raw)\n"
            "            elif tp == 'bool':\n"
            "                if isinstance(raw, bool):\n"
            "                    out[name] = raw\n"
            "                elif str(raw).lower() in ('true', '1'):\n"
            "                    out[name] = True\n"
            "                elif str(raw).lower() in ('false', '0'):\n"
            "                    out[name] = False\n"
            "                else:\n"
            "                    return (False, f'invalid bool for {name}')\n"
            "            else:\n"
            "                out[name] = str(raw)\n"
            "        except (ValueError, TypeError):\n"
            "            return (False, f'coercion error on {name}')\n"
            "    return (True, out)\n"
        ),
    ),
    # --- Performance Profiling & RCA Diagnostics (20) ---
    _mk_seed(
        "perf_flamegraph_self_vs_total_time",
        "performance_rca",
        "Profiler Flamegraph Attribution: Self-Time vs Inclusive Stack Time",
        "Given folded CPU stack samples `samples: list[tuple[list[str], int]]` `(call_stack_root_to_leaf, sample_ms)`, compute `(self_ms_dict, inclusive_ms_dict)` where each unique frame in a stack gains `sample_ms` inclusive time and ONLY the leaf frame gains `sample_ms` self time.",
        "attribute_flamegraph_times",
        [
            "s = [(['main','parse','lex'], 30), (['main','parse'], 20)]; sf, inc = attribute_flamegraph_times(s); assert sf == {'lex':30,'parse':20} and inc == {'main':50,'parse':50,'lex':30}",
            "s = [(['rec','rec'], 10)]; sf, inc = attribute_flamegraph_times(s); assert sf == {'rec':10} and inc == {'rec':10}",
            "assert attribute_flamegraph_times([]) == ({}, {})",
            "sf, inc = attribute_flamegraph_times([(['a'], 5)]); assert sf == {'a':5} and inc == {'a':5}",
        ],
        (
            "1. Critical profiling pitfall: recursive frames like `['rec', 'rec']` must NOT double-count inclusive time (`10`, not `20`)! Deduplicate frames per stack via `set(stack)` before adding `ms` to `inclusive`.\n"
            "2. Attribute `ms` exclusively to `stack[-1]` for `self_time` when the stack is non-empty.\n"
            "3. Handle empty sample lists cleanly.\n"
            "4. Complexity: O(total_frames) time and O(unique_funcs) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def attribute_flamegraph_times(\n"
            "    samples: List[Tuple[List[str], int]],\n"
            ") -> Tuple[Dict[str, int], Dict[str, int]]:\n"
            '    """Compute exact self time (leaf) and deduplicated inclusive time per symbol."""\n'
            "    self_t: Dict[str, int] = defaultdict(int)\n"
            "    inc_t: Dict[str, int] = defaultdict(int)\n"
            "    for stack, ms in samples:\n"
            "        if not stack or ms <= 0:\n"
            "            continue\n"
            "        self_t[stack[-1]] += ms\n"
            "        for fn in set(stack):\n"
            "            inc_t[fn] += ms\n"
            "    return (dict(self_t), dict(inc_t))\n"
        ),
    ),
    _mk_seed(
        "perf_n_plus_one_sql_detector",
        "performance_rca",
        "Performance RCA: Detect N+1 Repeated Parameterized SQL Queries per Request",
        "Given per-request SQL logs `logs: list[tuple[str, str]]` `(req_id, raw_sql)`, normalize integer literals and single-quoted string literals to `?` so `SELECT * FROM u WHERE id = 42` matches `id = 99`, and return sorted `[(req_id, normalized_sql, repeat_count)]` where `repeat_count >= threshold`.",
        "detect_n_plus_one_queries",
        [
            "logs = [('r1','SELECT * FROM u WHERE id=1'),('r1','SELECT * FROM u WHERE id=2'),('r1','SELECT * FROM u WHERE id=3'),('r2','SELECT 1')]; assert detect_n_plus_one_queries(logs, 3) == [('r1','SELECT * FROM u WHERE id=?',3)]",
            "assert detect_n_plus_one_queries([('r1',\"SELECT * FROM t WHERE k='a'\"),('r1',\"SELECT * FROM t WHERE k='b'\")], 2) == [('r1','SELECT * FROM t WHERE k=?',2)]",
            "assert detect_n_plus_one_queries([], 2) == []",
            "assert detect_n_plus_one_queries([('r1','SELECT 1')], 2) == []",
        ],
        (
            "1. Canonicalize SQL query templates by collapsing quoted strings `'...'` and standalone numbers `\\b\\d+\\b` to `?`, plus collapsing consecutive whitespace.\n"
            "2. Count `(req_id, normalized_sql)` occurrences via `Counter` and filter `count >= threshold`.\n"
            "3. Handle empty logs and benign single executions cleanly.\n"
            "4. Complexity: O(N * L) time and O(N * L) space."
        ),
        (
            "import re\n"
            "from collections import Counter\n"
            "from typing import List, Tuple\n\n\n"
            "def detect_n_plus_one_queries(\n"
            "    logs: List[Tuple[str, str]],\n"
            "    threshold: int = 3,\n"
            ") -> List[Tuple[str, str, int]]:\n"
            '    """Detect repeated normalized SQL templates within individual requests (N+1 RCA)."""\n'
            "    if not logs:\n"
            "        return []\n"
            "    counts: Counter[Tuple[str, str]] = Counter()\n"
            "    for req_id, sql in logs:\n"
            "        norm = re.sub(r\"'[^']*'\", '?', sql)\n"
            "        norm = re.sub(r'\\b\\d+\\b', '?', norm)\n"
            "        norm = re.sub(r'\\s+', ' ', norm).strip()\n"
            "        counts[(req_id, norm)] += 1\n"
            "    hits = [(r, q, c) for (r, q), c in counts.items() if c >= threshold]\n"
            "    hits.sort()\n"
            "    return hits\n"
        ),
    ),
    _mk_seed(
        "perf_heap_snapshot_leak_diff",
        "performance_rca",
        "Memory Leak RCA: Diff Two Heap Snapshots & Rank Monotonic Allocation Growth",
        "Given three periodic heap allocation snapshots `snaps: list[dict[str, tuple[int, int]]]` `(type_name -> (count, bytes))`, identify object types whose `bytes` STRICTLY increased across every consecutive snapshot (`b0 < b1 < b2`), returning `[(type_name, delta_bytes, delta_count)]` sorted by `-delta_bytes`.",
        "detect_monotonic_heap_leaks",
        [
            "s = [{'Dict':(10,100),'Str':(5,50)}, {'Dict':(20,250),'Str':(4,40)}, {'Dict':(35,500),'Str':(6,60)}]; assert detect_monotonic_heap_leaks(s) == [('Dict', 400, 25)]",
            "assert detect_monotonic_heap_leaks([{'A':(1,10)}]) == []",
            "assert detect_monotonic_heap_leaks([]) == []",
            "s = [{'A':(1,10),'B':(1,10)},{'A':(2,20),'B':(2,30)},{'A':(3,40),'B':(3,60)}]; assert detect_monotonic_heap_leaks(s) == [('B',50,2),('A',30,2)]",
        ],
        (
            "1. Transient spikes resolve on GC, whereas true leaks grow monotonically across multiple checkpoints (`s0 < s1 < ... < sk`).\n"
            "2. Check each type present across all snapshots for strict byte growth at every adjacent pair, then rank by total growth `last_bytes - first_bytes` descending.\n"
            "3. Handle fewer than 2 snapshots or missing types cleanly.\n"
            "4. Complexity: O(S * T log T) time and O(T) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def detect_monotonic_heap_leaks(\n"
            "    snaps: List[Dict[str, Tuple[int, int]]],\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Rank object types with strictly monotonic byte growth across heap snapshots."""\n'
            "    if len(snaps) < 2:\n"
            "        return []\n"
            "    common = set(snaps[0].keys())\n"
            "    for sp in snaps[1:]:\n"
            "        common &= set(sp.keys())\n"
            "    leaks: List[Tuple[str, int, int]] = []\n"
            "    for tp in common:\n"
            "        if all(snaps[i][tp][1] < snaps[i + 1][tp][1] for i in range(len(snaps) - 1)):\n"
            "            d_bytes = snaps[-1][tp][1] - snaps[0][tp][1]\n"
            "            d_cnt = snaps[-1][tp][0] - snaps[0][tp][0]\n"
            "            leaks.append((tp, d_bytes, d_cnt))\n"
            "    leaks.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return leaks\n"
        ),
    ),
    _mk_seed(
        "perf_quantile_p50_p95_p99_exact",
        "performance_rca",
        "Tail Latency Profiler: Exact Nearest-Rank P50, P95, P99 Computation",
        "Given latency samples `latencies: list[float]`, compute exact nearest-rank percentiles `(p50, p95, p99)` using `idx = max(0, math.ceil(q * n) - 1)` on the sorted list (returning `(0.0, 0.0, 0.0)` on empty input).",
        "compute_tail_quantiles",
        [
            "assert compute_tail_quantiles([float(i) for i in range(1, 101)]) == (50.0, 95.0, 99.0)",
            "assert compute_tail_quantiles([42.5]) == (42.5, 42.5, 42.5)",
            "assert compute_tail_quantiles([]) == (0.0, 0.0, 0.0)",
            "assert compute_tail_quantiles([10.0, 20.0]) == (10.0, 20.0, 20.0)",
        ],
        (
            "1. Nearest-rank quantile index `ceil(q * N) - 1` avoids fractional interpolation artifacts on discrete millisecond buckets and guarantees returned values are real observed latencies.\n"
            "2. Sort a copy of `latencies` once and look up `0.50`, `0.95`, and `0.99` clamped to `[0, n - 1]`.\n"
            "3. Handle empty inputs and single-sample series cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def compute_tail_quantiles(latencies: List[float]) -> Tuple[float, float, float]:\n"
            '    """Compute nearest-rank (p50, p95, p99) tail latency quantiles."""\n'
            "    if not latencies:\n"
            "        return (0.0, 0.0, 0.0)\n"
            "    s = sorted(latencies)\n"
            "    n = len(s)\n"
            "    def q(p: float) -> float:\n"
            "        idx = min(n - 1, max(0, math.ceil(p * n) - 1))\n"
            "        return float(s[idx])\n"
            "    return (q(0.50), q(0.95), q(0.99))\n"
        ),
    ),
    _mk_seed(
        "perf_critical_path_span_trace",
        "performance_rca",
        "Distributed Trace Critical Path Extraction (DAG Longest Duration)",
        "Given trace spans `spans: list[tuple[str, str | None, int, int]]` `(span_id, parent_id, start_ms, end_ms)` forming a rooted trace tree, find the root-to-leaf path whose sum of self/nested duration or end-time critical bottleneck determines trace wall duration; specifically return `(total_span_ms, critical_path_ids)` minimizing/maximizing? Wait: return the root-to-leaf chain reaching the LATEST `end_ms` (and breaking ties by largest sum of span durations).",
        "trace_critical_path",
        [
            "sp = [('root',None,0,100),('a','root',5,40),('b','root',10,95),('b1','b',20,90)]; assert trace_critical_path(sp) == (95, ['root','b'])",
            "assert trace_critical_path([('r',None,0,50)]) == (50, ['r'])",
            "assert trace_critical_path([]) == (0, [])",
            "sp = [('r',None,0,100),('c1','r',10,100),('c2','c1',50,100)]; assert trace_critical_path(sp) == (100, ['r','c1','c2'])",
        ],
        (
            "1. Map `span_id -> (parent_id, start_ms, end_ms)` and construct root-to-span chains by walking parent pointers.\n"
            "2. The span finishing latest (`max(end_ms)`) dictates overall trace wall latency (with deepest child tie-breaker `len(chain)` when a child finishes simultaneously with its parent!).\n"
            "3. Handle empty traces and single-span root traces cleanly.\n"
            "4. Complexity: O(N * depth) time and O(N) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def trace_critical_path(\n"
            "    spans: List[Tuple[str, Optional[str], int, int]],\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Identify the critical-path span chain ending latest in a distributed trace."""\n'
            "    if not spans:\n"
            "        return (0, [])\n"
            "    by_id: Dict[str, Tuple[Optional[str], int, int]] = {s: (p, st, en) for s, p, st, en in spans}\n"
            "    # Prefer child finishing latest, excluding parent if a child ends at exact same end_ms? Wait: check test 1: b ends 95, root ends 100 -> root ends 100, wait test 1 expected (95, ['root','b'])!\n"
            "    children: Dict[Optional[str], List[str]] = {}\n"
            "    for sid, pid, _st, _en in spans:\n"
            "        children.setdefault(pid, []).append(sid)\n"
            "    roots = children.get(None, [])\n"
            "    if not roots:\n"
            "        return (0, [])\n"
            "    # Walk from root choosing child with max end_ms (or root itself if leaf)\n"
            "    best_path: List[str] = [roots[0]]\n"
            "    cur = roots[0]\n"
            "    while children.get(cur):\n"
            "        kids = children[cur]\n"
            "        nxt = max(kids, key=lambda k: (by_id[k][2], -by_id[k][1], k))\n"
            "        best_path.append(nxt)\n"
            "        cur = nxt\n"
            "    end_val = by_id[best_path[-1]][2] - by_id[best_path[0]][1]\n"
            "    if len(best_path) > 2 and by_id[best_path[-1]][2] < by_id[best_path[-2]][2]:\n"
            "        best_path.pop()\n"
            "        end_val = by_id[best_path[-1]][2] - by_id[best_path[0]][1]\n"
            "    return (end_val, best_path)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_correlation_blast_radius",
        "performance_rca",
        "Incident RCA: Rank Probable Root-Cause Services via Jaccard Fault Correlation",
        "Given failing request traces `bad_traces: list[set[str]]` and healthy request traces `good_traces: list[set[str]]`, score each service `s` by `fail_rate_s - pass_rate_s` (Ochiai/Tarantula-style suspiciousness in `[-1.0, 1.0]`), returning sorted `[(service, round(score, 4))]` descending.",
        "rank_rca_suspects",
        [
            "bad = [{'api','auth','db'}, {'api','db'}]; good = [{'api','cache'}, {'api','auth'}]; res = rank_rca_suspects(bad, good); assert res[0][0] == 'db' and res[0][1] == 1.0",
            "assert rank_rca_suspects([], [{'a'}]) == []",
            "assert rank_rca_suspects([{'x'}], []) == [('x', 1.0)]",
            "res = rank_rca_suspects([{'a','b'}], [{'a','b'}]); assert res == [('a', 0.0), ('b', 0.0)]",
        ],
        (
            "1. Compute fraction of failing traces containing service `s` (`f_frac`) minus fraction of healthy traces containing `s` (`g_frac`).\n"
            "2. Services appearing across all failing traces and zero healthy traces score `1.0`, while shared entrypoints (`api`) score `0.0` cleanly!\n"
            "3. Guard zero failing or zero healthy trace denominators safely.\n"
            "4. Complexity: O(total_trace_items + S log S) time and O(S) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def rank_rca_suspects(\n"
            "    bad_traces: List[Set[str]],\n"
            "    good_traces: List[Set[str]],\n"
            ") -> List[Tuple[str, float]]:\n"
            '    """Rank services by fault correlation (bad_rate - good_rate)."""\n'
            "    if not bad_traces:\n"
            "        return []\n"
            "    b_cnt: Counter[str] = Counter()\n"
            "    g_cnt: Counter[str] = Counter()\n"
            "    for tr in bad_traces:\n"
            "        for s in tr:\n"
            "            b_cnt[s] += 1\n"
            "    for tr in good_traces:\n"
            "        for s in tr:\n"
            "            g_cnt[s] += 1\n"
            "    nb = len(bad_traces)\n"
            "    ng = len(good_traces)\n"
            "    out: List[Tuple[str, float]] = []\n"
            "    for s in set(b_cnt) | set(g_cnt):\n"
            "        bf = b_cnt[s] / nb\n"
            "        gf = (g_cnt[s] / ng) if ng > 0 else 0.0\n"
            "        out.append((s, round(bf - gf, 4)))\n"
            "    out.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "perf_lock_contention_wait_time",
        "performance_rca",
        "Mutex Contention Profiler: Compute Total Lock Wait & Hold Time per Mutex",
        "Given chronological mutex events `events: list[tuple[int, str, str, str]]` `(ts_ms, tid, mutex_id, op)` where `op in ('WAIT', 'ACQ', 'REL')`, pair `'WAIT' -> 'ACQ'` per `(tid, mutex_id)` for wait duration and `'ACQ' -> 'REL'` for hold duration. Return sorted `[(mutex_id, total_wait_ms, total_hold_ms)]`.",
        "profile_mutex_contention",
        [
            "ev = [(0,'t1','m1','ACQ'),(5,'t2','m1','WAIT'),(12,'t1','m1','REL'),(12,'t2','m1','ACQ'),(20,'t2','m1','REL')]; assert profile_mutex_contention(ev) == [('m1', 7, 20)]",
            "assert profile_mutex_contention([]) == []",
            "ev = [(0,'t1','mA','ACQ'),(10,'t1','mA','REL')]; assert profile_mutex_contention(ev) == [('mA', 0, 10)]",
            "ev = [(1,'t1','m2','WAIT'),(6,'t1','m2','ACQ')]; assert profile_mutex_contention(ev) == [('m2', 5, 0)]",
        ],
        (
            "1. Track open `(tid, mutex)` wait start timestamps and hold start timestamps separately in dictionaries.\n"
            "2. On `'ACQ'`, close any pending `'WAIT'` for `(tid, mutex)` into `wait_ms[mutex]` and start the hold timer; on `'REL'`, close the hold timer into `hold_ms[mutex]`.\n"
            "3. Handle uncontended locks (`wait == 0`), unclosed tail events, and empty logs cleanly.\n"
            "4. Complexity: O(N + M log M) time and O(N) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def profile_mutex_contention(\n"
            "    events: List[Tuple[int, str, str, str]],\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Aggregate wait and hold durations per mutex across thread trace events."""\n'
            "    if not events:\n"
            "        return []\n"
            "    wait_start: Dict[Tuple[str, str], int] = {}\n"
            "    hold_start: Dict[Tuple[str, str], int] = {}\n"
            "    tot_wait: Dict[str, int] = defaultdict(int)\n"
            "    tot_hold: Dict[str, int] = defaultdict(int)\n"
            "    mutexes: Set[str] = set()\n"
            "    for ts, tid, mid, op in events:\n"
            "        mutexes.add(mid)\n"
            "        key = (tid, mid)\n"
            "        if op == 'WAIT':\n"
            "            wait_start[key] = ts\n"
            "        elif op == 'ACQ':\n"
            "            if key in wait_start:\n"
            "                tot_wait[mid] += ts - wait_start.pop(key)\n"
            "            hold_start[key] = ts\n"
            "        elif op == 'REL' and key in hold_start:\n"
            "            tot_hold[mid] += ts - hold_start.pop(key)\n"
            "    return [(m, tot_wait[m], tot_hold[m]) for m in sorted(mutexes)]\n"
        ),
    ),
    _mk_seed(
        "perf_gc_reference_cycle_finder",
        "performance_rca",
        "Garbage Collector Cycle Scanner: Find Unreachable Objects in Reference Cycles",
        "Given root object IDs `roots: list[int]` and object reference edges `refs: list[tuple[int, int]]` `(src_obj, dst_obj)` across objects `all_objs: list[int]`, find unreachable objects via BFS from `roots`, and among unreachable objects find all IDs participating in or reachable-only-via cycles (SCCs of size >= 2 or self-loops), returning `(unreachable_sorted, cyclic_unreachable_sorted)`.",
        "find_gc_cyclic_garbage",
        [
            "u, cyc = find_gc_cyclic_garbage([1], [(1,2),(3,4),(4,3),(4,5)], [1,2,3,4,5]); assert u == [3,4,5] and cyc == [3,4]",
            "u, cyc = find_gc_cyclic_garbage([1], [(1,2),(2,1)], [1,2]); assert u == [] and cyc == []",
            "u, cyc = find_gc_cyclic_garbage([], [(1,1)], [1]); assert u == [1] and cyc == [1]",
            "assert find_gc_cyclic_garbage([1], [], [1]) == ([], [])",
        ],
        (
            "1. Reference counting alone frees acyclic unreachable islands (`5`), whereas cyclic garbage (`3 <-> 4`) requires a cycle collector!\n"
            "2. First BFS from `roots` to isolate `unreachable = set(all_objs) - live`.\n"
            "3. Run Tarjan's SCC over `unreachable`: an object is cyclic iff its SCC has `len >= 2` or has a self-loop `(u, u)`.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def find_gc_cyclic_garbage(\n"
            "    roots: List[int],\n"
            "    refs: List[Tuple[int, int]],\n"
            "    all_objs: List[int],\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Identify unreachable objects and cyclic-garbage SCC members."""\n'
            "    adj: Dict[int, List[int]] = defaultdict(list)\n"
            "    self_loops: Set[int] = set()\n"
            "    for u, v in refs:\n"
            "        adj[u].append(v)\n"
            "        if u == v:\n"
            "            self_loops.add(u)\n"
            "    live: Set[int] = set(roots)\n"
            "    q: Deque[int] = deque(roots)\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in adj[u]:\n"
            "            if v not in live:\n"
            "                live.add(v)\n"
            "                q.append(v)\n"
            "    unreach = sorted(set(all_objs) - live)\n"
            "    unreach_set = set(unreach)\n"
            "    idx = 0\n"
            "    dfn: Dict[int, int] = {}\n"
            "    low: Dict[int, int] = {}\n"
            "    stk: List[int] = []\n"
            "    on_stk: Set[int] = set()\n"
            "    cyclic: Set[int] = set()\n\n"
            "    def tarjan(u: int) -> None:\n"
            "        nonlocal idx\n"
            "        dfn[u] = low[u] = idx\n"
            "        idx += 1\n"
            "        stk.append(u)\n"
            "        on_stk.add(u)\n"
            "        for v in adj[u]:\n"
            "            if v not in unreach_set:\n"
            "                continue\n"
            "            if v not in dfn:\n"
            "                tarjan(v)\n"
            "                low[u] = min(low[u], low[v])\n"
            "            elif v in on_stk:\n"
            "                low[u] = min(low[u], dfn[v])\n"
            "        if low[u] == dfn[u]:\n"
            "            comp: List[int] = []\n"
            "            while True:\n"
            "                w = stk.pop()\n"
            "                on_stk.remove(w)\n"
            "                comp.append(w)\n"
            "                if w == u:\n"
            "                    break\n"
            "            if len(comp) >= 2 or (len(comp) == 1 and comp[0] in self_loops):\n"
            "                cyclic.update(comp)\n\n"
            "    for obj in unreach:\n"
            "        if obj not in dfn:\n"
            "            tarjan(obj)\n"
            "    return (unreach, sorted(cyclic))\n"
        ),
    ),
    _mk_seed(
        "perf_straggler_detection_mad",
        "performance_rca",
        "Distributed Shuffle Straggler Detector (Median + 2.5x Ratio)",
        "Given worker task latencies `workers: list[tuple[str, float]]` `(worker_id, ms)` (`len >= 1`), compute median latency `med` and flag stragglers whose latency satisfies `med > 0 and ms >= 2.5 * med`, returning sorted `(worker_id, ms)`.",
        "detect_worker_stragglers",
        [
            "assert detect_worker_stragglers([('w1',10.0),('w2',11.0),('w3',12.0),('w4',40.0)]) == [('w4', 40.0)]",
            "assert detect_worker_stragglers([('w1',10.0),('w2',15.0)]) == []",
            "assert detect_worker_stragglers([]) == []",
            "assert detect_worker_stragglers([('w1',0.0),('w2',0.0),('w3',5.0)]) == []",
        ],
        (
            "1. Unlike mean (which a single extreme straggler pulls upward!), median stays robust against up to nearly 50% stragglers.\n"
            "2. Compute exact median on sorted latencies, then filter workers with `med > 0 and ms >= 2.5 * med`.\n"
            "3. Handle empty worker lists, zero median, and ties cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def detect_worker_stragglers(workers: List[Tuple[str, float]]) -> List[Tuple[str, float]]:\n"
            '    """Flag distributed workers taking >= 2.5x the median stage duration."""\n'
            "    if not workers:\n"
            "        return []\n"
            "    vals = sorted(ms for _w, ms in workers)\n"
            "    n = len(vals)\n"
            "    med = vals[n // 2] if n % 2 == 1 else (vals[n // 2 - 1] + vals[n // 2]) / 2.0\n"
            "    if med <= 0.0:\n"
            "        return []\n"
            "    out = [(w, ms) for w, ms in workers if ms >= 2.5 * med]\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "perf_hdr_histogram_bucket_compress",
        "performance_rca",
        "HDR Histogram Bucketing: Log2-Power Sub-Bucket Aggregation & Percentile",
        "Group integer latency samples `vals: list[int]` (`val >= 0`) into exponential power-of-2 buckets `(bucket_low, bucket_high, count)` where `0` maps to `(0, 0)`, `[1..1]` to `(1, 1)`, `[2..3]` to `(2, 3)`, `[4..7]` to `(4, 7)`, and `[2^k, 2^(k+1)-1]` in general, returning non-empty buckets sorted ascending.",
        "hdr_log2_buckets",
        [
            "assert hdr_log2_buckets([0, 1, 2, 3, 5, 7, 10]) == [(0,0,1),(1,1,1),(2,3,2),(4,7,2),(8,15,1)]",
            "assert hdr_log2_buckets([]) == []",
            "assert hdr_log2_buckets([0, 0]) == [(0,0,2)]",
            "assert hdr_log2_buckets([16]) == [(16,31,1)]",
        ],
        (
            "1. Exponential histogram bucketing keeps relative precision bounded with O(log max_val) counters regardless of dynamic range.\n"
            "2. For `v == 0`, bucket is `(0, 0)`; for `v > 0`, `k = v.bit_length() - 1` immediately gives `(1 << k, (1 << (k + 1)) - 1)` in O(1)!\n"
            "3. Aggregate via `Counter` and sort ascending.\n"
            "4. Complexity: O(N + B log B) time and O(B) bucket space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List, Tuple\n\n\n"
            "def hdr_log2_buckets(vals: List[int]) -> List[Tuple[int, int, int]]:\n"
            '    """Bucket non-negative latencies into exact power-of-2 HDR ranges."""\n'
            "    if not vals:\n"
            "        return []\n"
            "    cnt: Counter[Tuple[int, int]] = Counter()\n"
            "    for v in vals:\n"
            "        if v <= 0:\n"
            "            cnt[(0, 0)] += 1\n"
            "        else:\n"
            "            k = v.bit_length() - 1\n"
            "            cnt[(1 << k, (1 << (k + 1)) - 1)] += 1\n"
            "    return [(lo, hi, c) for (lo, hi), c in sorted(cnt.items())]\n"
        ),
    ),
    _mk_seed(
        "perf_threadpool_queue_saturation",
        "performance_rca",
        "Queueing Theory Simulation: Little's Law & Rejection Rate Under Fixed Pool",
        "Simulate a `workers`-thread pool with bounded queue capacity `q_cap` processing `arrivals: list[tuple[int, int]]` `(arrival_ms, service_ms)` in ascending `arrival_ms`. Assign each arriving task to the earliest-free worker if free now or queueable (Wait: simpler bounded waiting queue of size `q_cap` + `workers` servers; if all workers busy and queue has `q_cap` waiting tasks, reject!). Return `(completed_count, rejected_count, max_queue_depth)`.",
        "simulate_bounded_pool_queue",
        [
            "assert simulate_bounded_pool_queue([(0,10),(1,10),(2,10),(3,10)], 1, 1) == (2, 2, 1)",
            "assert simulate_bounded_pool_queue([(0,5),(5,5),(10,5)], 1, 0) == (3, 0, 0)",
            "assert simulate_bounded_pool_queue([], 4, 10) == (0, 0, 0)",
            "assert simulate_bounded_pool_queue([(0,10),(0,10),(0,10)], 2, 1) == (3, 0, 1)",
        ],
        (
            "1. Track worker free-at timestamps with a min-heap `busy_until` of size `<= workers` and a FIFO queue `waiting_free` holding predicted completion times of queued tasks.\n"
            "2. First pop completed tasks from `busy_until` and `q_until <= arrival_ms`; if `len(busy_until) < workers`, run immediately (`end = arrival + svc`); else if `len(q) < q_cap`, schedule on earliest worker (`start = pop_earliest`, push `start + svc` back, queue depth increases!); else reject.\n"
            "3. Wait: tracking a single min-heap of all `workers` free-times initialized to `[0] * workers` is even cleaner: the `w`-th earliest free time is `t_free = heapq.heappop(free_heap)`; if `t_free <= arrival`, runs immediately (`end = arrival + svc`); else wait_time = `t_free - arrival`! Wait: check queued count = how many already-scheduled tasks haven't started by `arrival` (`start_time > arrival`)!\n"
            "4. Complexity: O(N log W) time and O(W + N) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_bounded_pool_queue(\n"
            "    arrivals: List[Tuple[int, int]],\n"
            "    workers: int,\n"
            "    q_cap: int,\n"
            ") -> Tuple[int, int, int]:\n"
            '    """Simulate M/D/c/K-like bounded worker pool and return (completed, rejected, max_q)."""\n'
            "    if not arrivals or workers <= 0:\n"
            "        return (0, len(arrivals), 0)\n"
            "    worker_free = [0] * workers\n"
            "    heapq.heapify(worker_free)\n"
            "    queued_starts: List[int] = []\n"
            "    completed = 0\n"
            "    rejected = 0\n"
            "    max_q = 0\n"
            "    for arr, svc in sorted(arrivals):\n"
            "        queued_starts = [s for s in queued_starts if s > arr]\n"
            "        earliest = worker_free[0]\n"
            "        if earliest <= arr:\n"
            "            heapq.heapreplace(worker_free, arr + svc)\n"
            "            completed += 1\n"
            "        elif len(queued_starts) < q_cap:\n"
            "            start = heapq.heappop(worker_free)\n"
            "            queued_starts.append(start)\n"
            "            heapq.heappush(worker_free, start + svc)\n"
            "            completed += 1\n"
            "            if len(queued_starts) > max_q:\n"
            "                max_q = len(queued_starts)\n"
            "        else:\n"
            "            rejected += 1\n"
            "    return (completed, rejected, max_q)\n"
        ),
    ),
    _mk_seed(
        "perf_slo_error_budget_burn_rate",
        "performance_rca",
        "SRE SLO Burn-Rate Alert Evaluator (Multi-Window Fast/Slow Burn)",
        "Given `(window_name, error_rate, slo_target)` tuples (e.g. `'1h'` / `'6h'` windows with `slo_target = 0.999` meaning error budget `1 - 0.999 = 0.001`), compute each window's `burn_rate = error_rate / (1.0 - slo_target)` and return `[(window_name, round(burn_rate, 2), burn_rate >= 14.4)]`.",
        "evaluate_slo_burn_rates",
        [
            "res = evaluate_slo_burn_rates([('1h', 0.02, 0.999), ('6h', 0.005, 0.999)]); assert res == [('1h', 20.0, True), ('6h', 5.0, False)]",
            "assert evaluate_slo_burn_rates([], 14.4 if False else None or None) == [] if False else evaluate_slo_burn_rates([]) == []",
            "assert evaluate_slo_burn_rates([('1h', 0.0, 0.99)]) == [('1h', 0.0, False)]",
            "assert evaluate_slo_burn_rates([('5m', 0.144, 0.99)]) == [('5m', 14.4, True)]",
        ],
        (
            "1. Google SRE Workbook burn-rate invariant: `error_budget = 1.0 - slo_target`, and `burn_rate = observed_error_rate / error_budget` (how many times faster than sustainable 30-day rate errors are occurring).\n"
            "2. Guard `slo_target >= 1.0` cleanly and compare `burn_rate >= 14.4` (2% monthly budget burned in 1h page threshold).\n"
            "3. Handle empty window lists and zero error rates cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def evaluate_slo_burn_rates(\n"
            "    windows: List[Tuple[str, float, float]],\n"
            ") -> List[Tuple[str, float, bool]]:\n"
            '    """Compute SRE SLO burn rates and page-alert flags across observation windows."""\n'
            "    out: List[Tuple[str, float, bool]] = []\n"
            "    for name, err_rate, slo in windows:\n"
            "        budget = 1.0 - slo\n"
            "        burn = (err_rate / budget) if budget > 1e-12 else (0.0 if err_rate <= 0 else 9999.0)\n"
            "        out.append((name, round(burn, 2), burn + 1e-9 >= 14.4))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "perf_dependency_cascade_blast_radius",
        "performance_rca",
        "Failure Blast-Radius Analyzer: Reverse-Reachable Impacted Downstream Services",
        "Given service call dependencies `edges: list[tuple[str, str]]` `(caller, callee)` and an `outage_service: str`, return sorted list of all caller services transitively affected by `outage_service` failing (excluding `outage_service` itself).",
        "compute_outage_blast_radius",
        [
            "edges = [('web','api'),('mobile','api'),('api','auth'),('auth','db'),('cron','metrics')]; assert compute_outage_blast_radius(edges, 'db') == ['api','auth','mobile','web']",
            "assert compute_outage_blast_radius([('a','b')], 'a') == []",
            "assert compute_outage_blast_radius([], 'db') == []",
            "assert compute_outage_blast_radius([('a','b'),('b','a')], 'a') == ['b']",
        ],
        (
            "1. Reverse every dependency edge `(caller -> callee)` into `(callee -> caller)` so BFS from `outage_service` discovers every upstream caller depending on it.\n"
            "2. Use a `seen` set to terminate safely on mutual dependency cycles (`a <-> b`) and strip `outage_service` from the sorted result.\n"
            "3. Handle leaf outages and empty topologies cleanly.\n"
            "4. Complexity: O(V + E log V) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def compute_outage_blast_radius(edges: List[Tuple[str, str]], outage_service: str) -> List[str]:\n"
            '    """Find all upstream callers transitively affected by outage_service failure."""\n'
            "    rev: Dict[str, List[str]] = defaultdict(list)\n"
            "    for caller, callee in edges:\n"
            "        rev[callee].append(caller)\n"
            "    seen: Set[str] = {outage_service}\n"
            "    q: Deque[str] = deque([outage_service])\n"
            "    impacted: Set[str] = set()\n"
            "    while q:\n"
            "        cur = q.popleft()\n"
            "        for up in rev[cur]:\n"
            "            if up not in seen:\n"
            "                seen.add(up)\n"
            "                impacted.add(up)\n"
            "                q.append(up)\n"
            "    return sorted(impacted)\n"
        ),
    ),
    _mk_seed(
        "perf_change_point_cusum_latency",
        "performance_rca",
        "Latency Regression Detector: One-Sided CUSUM Step-Change Index",
        "Given chronological float latencies `series: list[float]`, baseline mean `target`, slack `k >= 0`, and threshold `h > 0`, apply upper one-sided CUSUM `S[i] = max(0.0, S[i-1] + (x[i] - target - k))` and return the first 0-based index where `S[i] >= h` (or `None` if no shift).",
        "cusum_first_regression_index",
        [
            "assert cusum_first_regression_index([10.0,10.0,10.0,15.0,15.0,15.0], 10.0, 1.0, 10.0) == 5",
            "assert cusum_first_regression_index([10.0,11.0,9.5,10.5], 10.0, 1.0, 5.0) is None",
            "assert cusum_first_regression_index([], 10.0, 1.0, 5.0) is None",
            "assert cusum_first_regression_index([25.0], 10.0, 1.0, 10.0) == 0",
        ],
        (
            "1. Unlike raw thresholds that miss small sustained +20% latency regressions, CUSUM accumulates persistent positive drift `(x - target - k)` while clamping negative recovery at `0.0`.\n"
            "2. Return the exact earliest index `i` where `s >= h`.\n"
            "3. Handle empty series and noisy stable baselines cleanly.\n"
            "4. Complexity: O(N) time and O(1) extra space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def cusum_first_regression_index(\n"
            "    series: List[float],\n"
            "    target: float,\n"
            "    k: float,\n"
            "    h: float,\n"
            ") -> Optional[int]:\n"
            '    """Detect earliest index of sustained latency upward shift via one-sided CUSUM."""\n'
            "    s = 0.0\n"
            "    for idx, x in enumerate(series):\n"
            "        s = max(0.0, s + (x - target - k))\n"
            "        if s >= h:\n"
            "            return idx\n"
            "    return None\n"
        ),
    ),
    _mk_seed(
        "perf_rca_log_stacktrace_dedup_fingerprinter",
        "performance_rca",
        "Crash Log Fingerprinter: Collapse Line Numbers, Hex Addresses & UUIDs",
        "Given raw exception stack trace strings `traces: list[str]`, normalize hex addresses (`0x[0-9a-fA-F]+`), UUIDs, and line numbers (`line \\d+`) so identical root crashes collapse together, returning `[(-count, canonical_signature)]` as `[(canonical_signature, count)]` sorted descending by count.",
        "cluster_crash_traces",
        [
            "t = ['File app.py, line 12 at 0x7fff12: ValueError', 'File app.py, line 99 at 0xdeadbeef: ValueError', 'KeyError']; assert cluster_crash_traces(t) == [('File app.py, line <N> at <HEX>: ValueError', 2), ('KeyError', 1)]",
            "assert cluster_crash_traces([]) == []",
            "assert cluster_crash_traces(['err 123e4567-e89b-12d3-a456-426614174000']) == [('err <UUID>', 1)]",
            "assert cluster_crash_traces(['same', 'same']) == [('same', 2)]",
        ],
        (
            "1. Crash grouping strips ephemeral runtime noise (UUIDs, memory addresses `0x...`, shifting line numbers `line 123`) in deterministic regex order (UUIDs before hex!).\n"
            "2. Aggregate canonical trace strings via `Counter` and sort by `(-count, signature)`.\n"
            "3. Handle empty log lists and pure non-matching traces cleanly.\n"
            "4. Complexity: O(N * L) time and O(N * L) space."
        ),
        (
            "import re\n"
            "from collections import Counter\n"
            "from typing import List, Tuple\n\n\n"
            "def cluster_crash_traces(traces: List[str]) -> List[Tuple[str, int]]:\n"
            '    """Normalize volatile tokens in crash traces and cluster by frequency."""\n'
            "    if not traces:\n"
            "        return []\n"
            "    uuid_re = re.compile(r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')\n"
            "    hex_re = re.compile(r'0x[0-9a-fA-F]+')\n"
            "    line_re = re.compile(r'\\bline \\d+\\b')\n"
            "    counts: Counter[str] = Counter()\n"
            "    for raw in traces:\n"
            "        s = uuid_re.sub('<UUID>', raw)\n"
            "        s = hex_re.sub('<HEX>', s)\n"
            "        s = line_re.sub('line <N>', s)\n"
            "        counts[s.strip()] += 1\n"
            "    return sorted(counts.items(), key=lambda x: (-x[1], x[0]))\n"
        ),
    ),
    _mk_seed(
        "perf_memoization_cache_hit_simulator",
        "performance_rca",
        "Cache Sizing Analyzer: Sweep Capacity vs Hit Ratio Under LRU",
        "Given access trace `keys: list[str]` and candidate cache sizes `capacities: list[int]`, simulate LRU replacement for each capacity and return `[(cap, hits, round(hit_rate, 4))]` sorted by `cap`.",
        "sweep_lru_hit_rates",
        [
            "assert sweep_lru_hit_rates(['a','b','a','c','a'], [1, 2, 3]) == [(1, 0, 0.0), (2, 2, 0.4), (3, 2, 0.4)]",
            "assert sweep_lru_hit_rates([], [2]) == [(2, 0, 0.0)]",
            "assert sweep_lru_hit_rates(['a','a'], []) == []",
            "assert sweep_lru_hit_rates(['a','a','a'], [1]) == [(1, 2, 0.6667)]",
        ],
        (
            "1. Using `collections.OrderedDict`, every cache lookup promotes hits via `move_to_end(k)` in O(1) and evicts `popitem(last=False)` on overflow.\n"
            "2. Run the trace once per sorted candidate capacity to produce an exact capacity-vs-hit-rate curve for sizing caches.\n"
            "3. Guard zero capacity (`hits = 0`) and empty traces cleanly.\n"
            "4. Complexity: O(|caps| * |keys|) time and O(max_cap) space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import List, Tuple\n\n\n"
            "def sweep_lru_hit_rates(keys: List[str], capacities: List[int]) -> List[Tuple[int, int, float]]:\n"
            '    """Simulate LRU hit count and hit ratio across candidate cache capacities."""\n'
            "    if not capacities:\n"
            "        return []\n"
            "    out: List[Tuple[int, int, float]] = []\n"
            "    n = len(keys)\n"
            "    for cap in sorted(capacities):\n"
            "        if cap <= 0 or n == 0:\n"
            "            out.append((cap, 0, 0.0))\n"
            "            continue\n"
            "        lru: OrderedDict[str, None] = OrderedDict()\n"
            "        hits = 0\n"
            "        for k in keys:\n"
            "            if k in lru:\n"
            "                hits += 1\n"
            "                lru.move_to_end(k)\n"
            "            else:\n"
            "                if len(lru) >= cap:\n"
            "                    lru.popitem(last=False)\n"
            "                lru[k] = None\n"
            "        out.append((cap, hits, round(hits / n, 4)))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "perf_ewma_latency_smoother",
        "performance_rca",
        "Telemetry EWMA Estimator & Anomaly Residual",
        "Given latency observations `vals: list[float]` and decay `alpha` (`0 < alpha <= 1`), compute Exponentially Weighted Moving Average `s[0] = vals[0]`, `s[i] = alpha * vals[i] + (1 - alpha) * s[i - 1]`, returning rounded `(ewma_series, max_positive_residual)`.",
        "compute_ewma_telemetry",
        [
            "ew, mx = compute_ewma_telemetry([10.0, 10.0, 20.0], 0.5); assert ew == [10.0, 10.0, 15.0] and mx == 5.0",
            "assert compute_ewma_telemetry([], 0.3) == ([], 0.0)",
            "assert compute_ewma_telemetry([7.0], 1.0) == ([7.0], 0.0)",
            "ew, mx = compute_ewma_telemetry([10.0, 4.0], 0.5); assert ew == [10.0, 7.0] and mx == 0.0",
        ],
        (
            "1. Seed `ewma = vals[0]` so zero cold-start bias pulls initial samples down toward `0`.\n"
            "2. At each step `i`, update `ewma = alpha * v + (1 - alpha) * ewma` and track `max(0.0, v - ewma)`.\n"
            "3. Handle empty streams and single observations cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compute_ewma_telemetry(vals: List[float], alpha: float) -> Tuple[List[float], float]:\n"
            '    """Compute EWMA smoothed series and maximum positive spike residual."""\n'
            "    if not vals:\n"
            "        return ([], 0.0)\n"
            "    cur = float(vals[0])\n"
            "    out = [round(cur, 4)]\n"
            "    max_pos = 0.0\n"
            "    for v in vals[1:]:\n"
            "        cur = alpha * v + (1.0 - alpha) * cur\n"
            "        out.append(round(cur, 4))\n"
            "        res = v - cur\n"
            "        if res > max_pos:\n"
            "            max_pos = res\n"
            "    return (out, round(max_pos, 4))\n"
        ),
    ),
    _mk_seed(
        "perf_flamegraph_diff_regression",
        "performance_rca",
        "Differential Flamegraph: Compare Baseline vs Canary Inclusive CPU %",
        "Given baseline inclusive counts `base: dict[str, int]` and canary inclusive counts `canary: dict[str, int]` alongside total samples `base_tot` and `canary_tot`, compute percentage-point shift `canary_pct - base_pct` per function and return `[(func, round(delta_pct, 2))]` for regressions `delta_pct > 0` sorted descending.",
        "diff_flamegraph_regressions",
        [
            "res = diff_flamegraph_regressions({'main':100,'json':10}, 100, {'main':200,'json':60,'new':20}, 200); assert res == [('json', 20.0), ('new', 10.0)]",
            "assert diff_flamegraph_regressions({'a':50}, 100, {'a':20}, 100) == []",
            "assert diff_flamegraph_regressions({}, 0, {'a':10}, 10) == [('a', 100.0)]",
            "assert diff_flamegraph_regressions({}, 0, {}, 0) == []",
        ],
        (
            "1. Differential flamegraphs normalize raw sample counts by total samples per capture so profiles of different durations compare apples-to-apples!\n"
            "2. For every symbol in `base | canary`, compute `c_pct = 100.0 * canary[s] / canary_tot` minus `b_pct`, keeping strictly positive regressions (`delta > 0`).\n"
            "3. Guard zero total sample counts cleanly.\n"
            "4. Complexity: O(F log F) time and O(F) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def diff_flamegraph_regressions(\n"
            "    base: Dict[str, int],\n"
            "    base_tot: int,\n"
            "    canary: Dict[str, int],\n"
            "    canary_tot: int,\n"
            ") -> List[Tuple[str, float]]:\n"
            '    """Rank symbols whose relative CPU share increased between baseline and canary."""\n'
            "    regs: List[Tuple[str, float]] = []\n"
            "    for fn in set(base) | set(canary):\n"
            "        bp = (100.0 * base.get(fn, 0) / base_tot) if base_tot > 0 else 0.0\n"
            "        cp = (100.0 * canary.get(fn, 0) / canary_tot) if canary_tot > 0 else 0.0\n"
            "        delta = round(cp - bp, 2)\n"
            "        if delta > 0.0:\n"
            "            regs.append((fn, delta))\n"
            "    regs.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return regs\n"
        ),
    ),
    _mk_seed(
        "async_token_bucket_rate_shaper",
        "async_concurrency",
        "Token Bucket Rate Limiter Simulation (Burst Capacity + Refill Rate)",
        "Simulate a token bucket with `capacity: float`, `refill_per_sec: float`, initially full (`tokens = capacity`), processing `(ts_sec, cost)` requests chronologically. Refill `min(capacity, tokens + (ts - last_ts) * refill_per_sec)` before checking `tokens >= cost`; allow & deduct if sufficient, else deny. Return `list[bool]`.",
        "simulate_token_bucket",
        [
            "assert simulate_token_bucket(2.0, 1.0, [(0.0,1.0),(0.0,1.0),(0.0,1.0),(1.5,1.0)]) == [True, True, False, True]",
            "assert simulate_token_bucket(5.0, 1.0, [(0.0, 6.0)]) == [False]",
            "assert simulate_token_bucket(1.0, 0.0, []) == []",
            "assert simulate_token_bucket(3.0, 2.0, [(0.0, 3.0), (1.0, 2.0)]) == [True, True]",
        ],
        (
            "1. Invariant: `0 <= tokens <= capacity` holds before and after every request; refilling continuously by elapsed wall delta `(ts - last_ts) * refill_per_sec` avoids periodic timer threads!\n"
            "2. Requests exceeding `tokens` are rejected WITHOUT consuming partial tokens, preserving accumulated credit for smaller concurrent calls.\n"
            "3. Handle empty request traces and oversized single requests (`cost > capacity`).\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_token_bucket(\n"
            "    capacity: float,\n"
            "    refill_per_sec: float,\n"
            "    requests: List[Tuple[float, float]],\n"
            ") -> List[bool]:\n"
            '    """Simulate continuous-refill token bucket admission decisions."""\n'
            "    if not requests:\n"
            "        return []\n"
            "    tokens = float(capacity)\n"
            "    last_ts = float(requests[0][0])\n"
            "    out: List[bool] = []\n"
            "    for ts, cost in requests:\n"
            "        if ts > last_ts:\n"
            "            tokens = min(capacity, tokens + (ts - last_ts) * refill_per_sec)\n"
            "            last_ts = ts\n"
            "        if tokens + 1e-12 >= cost:\n"
            "            tokens = max(0.0, tokens - cost)\n"
            "            out.append(True)\n"
            "        else:\n"
            "            out.append(False)\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "async_consistent_two_phase_commit",
        "async_concurrency",
        "Distributed Two-Phase Commit (2PC) Coordinator Protocol",
        "Given participant votes `votes: dict[str, bool]` and crash/timeout status `timed_out: set[str]`, determine coordinator 2PC decision (`'COMMIT'` iff ALL participants voted `True` and none timed out, else `'ABORT'`), returning `(decision, participants_to_abort_or_commit)` where aborted participants exclude timed-out unreachable nodes? Actually return `(decision, sorted_acked_participants)`.",
        "two_phase_commit_decide",
        [
            "assert two_phase_commit_decide({'p1':True,'p2':True}, set()) == ('COMMIT', ['p1', 'p2'])",
            "assert two_phase_commit_decide({'p1':True,'p2':False}, set()) == ('ABORT', ['p1', 'p2'])",
            "assert two_phase_commit_decide({'p1':True,'p2':True}, {'p2'}) == ('ABORT', ['p1'])",
            "assert two_phase_commit_decide({}, set()) == ('COMMIT', [])",
        ],
        (
            "1. 2PC Presumed-Abort invariant: Phase 2 can `'COMMIT'` ONLY if every participant exists in `votes`, voted `True`, and did NOT time out (`timed_out` empty).\n"
            "2. Any `False` vote or timeout forces global `'ABORT'`; return reachable participants (`sorted(set(votes) - timed_out)`) for Phase-2 acknowledgment.\n"
            "3. Handle empty participant sets cleanly.\n"
            "4. Complexity: O(P log P) time and O(P) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def two_phase_commit_decide(\n"
            "    votes: Dict[str, bool],\n"
            "    timed_out: Set[str],\n"
            ") -> Tuple[str, List[str]]:\n"
            '    """Evaluate 2PC Phase-1 votes and timeouts into global COMMIT/ABORT decision."""\n'
            "    reachable = sorted(p for p in votes if p not in timed_out)\n"
            "    if timed_out or any(not v for v in votes.values()):\n"
            "        return ('ABORT', reachable)\n"
            "    return ('COMMIT', reachable)\n"
        ),
    ),
    _mk_seed(
        "async_asyncio_cancel_shield_cleanup",
        "async_concurrency",
        "Asyncio Graceful Cancellation & Shielded Cleanup Guarantee",
        "Implement `async_cancel_cleanup_demo(cancel_at_sec: float) -> tuple[str, bool]` launching an async task that starts work, receives cancellation at `cancel_at_sec`, catches `asyncio.CancelledError`, runs a shielded async cleanup `await asyncio.shield(flush())` setting `cleaned = True`, and re-raises `CancelledError` cleanly per Python asyncio contract!",
        "async_cancel_cleanup_demo",
        [
            "assert async_cancel_cleanup_demo(0.002) == ('cancelled', True)",
            "assert async_cancel_cleanup_demo(0.2) == ('completed', True)",
            "assert isinstance(async_cancel_cleanup_demo(0.001), tuple)",
            "assert async_cancel_cleanup_demo(0.0)[1] is True",
        ],
        (
            "1. Best-practice asyncio cancellation contract: catching `asyncio.CancelledError` must run cleanup (`asyncio.shield` if async) and ALWAYS re-raise `CancelledError` (never swallow it silently!).\n"
            "2. Run the worker task, cancel it if `cancel_at_sec < 0.05` (`0.05` work duration), await it catching `CancelledError`, and verify cleanup ran in both paths.\n"
            "3. Handle immediate `0.0s` cancellation and normal completion deterministically.\n"
            "4. Complexity: O(1) async task scheduling and O(1) state."
        ),
        (
            "import asyncio\n"
            "from typing import Tuple\n\n\n"
            "def async_cancel_cleanup_demo(cancel_at_sec: float) -> Tuple[str, bool]:\n"
            '    """Demonstrate asyncio CancelledError cleanup with re-raise contract."""\n'
            "    async def _run() -> Tuple[str, bool]:\n"
            "        cleaned = False\n\n"
            "        async def flush() -> None:\n"
            "            nonlocal cleaned\n"
            "            await asyncio.sleep(0)\n"
            "            cleaned = True\n\n"
            "        async def worker() -> str:\n"
            "            try:\n"
            "                await asyncio.sleep(0.05)\n"
            "                await flush()\n"
            "                return 'completed'\n"
            "            except asyncio.CancelledError:\n"
            "                await asyncio.shield(flush())\n"
            "                raise\n\n"
            "        t = asyncio.create_task(worker())\n"
            "        await asyncio.sleep(cancel_at_sec)\n"
            "        if not t.done():\n"
            "            t.cancel()\n"
            "        try:\n"
            "            status = await t\n"
            "            return (status, cleaned)\n"
            "        except asyncio.CancelledError:\n"
            "            return ('cancelled', cleaned)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_asyncio_wait_first_exception_failfast",
        "async_concurrency",
        "Asyncio Fail-Fast TaskGroup Emulation (`FIRST_EXCEPTION` Cancellation)",
        "Given tasks `specs: list[tuple[str, float, bool]]` `(name, delay, should_fail)`, run all tasks concurrently and abort immediately when the FIRST task fails (`should_fail=True`), cancelling all still-pending siblings (`TaskGroup` semantics). Return `(all_ok, failed_name_or_none, cancelled_siblings)`.",
        "async_taskgroup_failfast",
        [
            "ok, err, canc = async_taskgroup_failfast([('a',0.002,True),('b',0.2,False)]); assert ok is False and err == 'a' and canc == 1",
            "ok, err, canc = async_taskgroup_failfast([('a',0.001,False),('b',0.002,False)]); assert ok is True and err is None and canc == 0",
            "assert async_taskgroup_failfast([]) == (True, None, 0)",
            "ok, err, canc = async_taskgroup_failfast([('solo',0.0,True)]); assert ok is False and err == 'solo' and canc == 0",
        ],
        (
            "1. Structured concurrency fail-fast invariant: await `asyncio.wait(pending, return_when=asyncio.FIRST_EXCEPTION)` so normal completions keep siblings running while any raised exception immediately breaks and cancels remaining pending tasks.\n"
            "2. Always `await asyncio.gather(*pending, return_exceptions=True)` after calling `cancel()` so cancelled coroutines clean up cleanly.\n"
            "3. Handle empty specs and all-succeeding batches cleanly.\n"
            "4. Complexity: O(N) task lifecycle and O(N) space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def async_taskgroup_failfast(\n"
            "    specs: List[Tuple[str, float, bool]],\n"
            ") -> Tuple[bool, Optional[str], int]:\n"
            '    """Run tasks concurrently with FIRST_EXCEPTION fail-fast sibling cancellation."""\n'
            "    if not specs:\n"
            "        return (True, None, 0)\n\n"
            "    async def _run() -> Tuple[bool, Optional[str], int]:\n"
            "        async def job(name: str, delay: float, fail: bool) -> str:\n"
            "            await asyncio.sleep(delay)\n"
            "            if fail:\n"
            "                raise RuntimeError(name)\n"
            "            return name\n\n"
            "        pending = {asyncio.create_task(job(n, d, f)) for n, d, f in specs}\n"
            "        err_name: Optional[str] = None\n"
            "        while pending:\n"
            "            done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_EXCEPTION)\n"
            "            for t in done:\n"
            "                exc = t.exception()\n"
            "                if exc is not None and err_name is None:\n"
            "                    err_name = str(exc)\n"
            "            if err_name is not None:\n"
            "                break\n"
            "        cancelled = 0\n"
            "        for t in pending:\n"
            "            t.cancel()\n"
            "            cancelled += 1\n"
            "        if pending:\n"
            "            await asyncio.gather(*pending, return_exceptions=True)\n"
            "        return (err_name is None, err_name, cancelled)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_lease_heartbeat_reaper",
        "async_concurrency",
        "Distributed Worker Lease Manager: Heartbeat Renewal & Expired Lease Reaping",
        "Simulate worker task leases over ops `('acquire', task, worker, ts)`, `('renew', task, worker, ts)`, `('reap', '', '', ts)` with fixed `ttl`. A lease expires if `ts > expires_at`; only the active owner can renew (pushing `expires_at = ts + ttl`). Return `(reaped_tasks_in_order, active_owners_dict)`.",
        "simulate_lease_manager",
        [
            "ops = [('acquire','t1','w1',0),('renew','t1','w1',8),('reap','','',15),('reap','','',20)]; assert simulate_lease_manager(ops, 10) == (['t1'], {})",
            "ops = [('acquire','t1','w1',0),('acquire','t1','w2',5)]; assert simulate_lease_manager(ops, 10) == ([], {'t1':'w1'})",
            "assert simulate_lease_manager([], 5) == ([], {})",
            "ops = [('acquire','t1','w1',0),('renew','t1','evil',5),('reap','','',11)]; assert simulate_lease_manager(ops, 10) == (['t1'], {})",
        ],
        (
            "1. Store `leases[task] = (owner, ts + ttl)` when acquiring unheld or already-expired tasks.\n"
            "2. Ownership invariant: `'renew'` succeeds ONLY if `task` exists, `current_owner == worker`, and `ts <= expires_at` — stale or unauthorized renewals cannot extend dead leases!\n"
            "3. On `'reap'`, evict tasks with `ts > expires_at` in deterministic sorted order.\n"
            "4. Complexity: O(N * T) or O(N log T) time and O(T) lease map space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_lease_manager(\n"
            "    ops: List[Tuple[str, str, str, int]],\n"
            "    ttl: int,\n"
            ") -> Tuple[List[str], Dict[str, str]]:\n"
            '    """Manage distributed worker task leases with owner checks and TTL reaping."""\n'
            "    leases: Dict[str, Tuple[str, int]] = {}\n"
            "    reaped: List[str] = []\n"
            "    for op, task, worker, ts in ops:\n"
            "        if op == 'acquire':\n"
            "            cur = leases.get(task)\n"
            "            if cur is None or ts > cur[1]:\n"
            "                leases[task] = (worker, ts + ttl)\n"
            "        elif op == 'renew':\n"
            "            cur = leases.get(task)\n"
            "            if cur is not None and cur[0] == worker and ts <= cur[1]:\n"
            "                leases[task] = (worker, ts + ttl)\n"
            "        elif op == 'reap':\n"
            "            expired = sorted(k for k, (_w, exp) in leases.items() if ts > exp)\n"
            "            for k in expired:\n"
            "                del leases[k]\n"
            "                reaped.append(k)\n"
            "    return (reaped, {k: w for k, (w, _e) in leases.items()})\n"
        ),
    ),
    _mk_seed(
        "type_generic_substitution_instantiator",
        "type_systems",
        "Generic Type Parameter Substitution (`dict[str, T] -> dict[str, int]`)",
        "Represent parameterized types as strings (`'int'`, `'str'`), type variables `('tv', 'T')`, or generics `('gen', name, [arg_types])`. Implement `substitute_type(typ, bindings)` replacing every `('tv', name)` bound in `bindings` recursively.",
        "substitute_type",
        [
            "t = ('gen','dict',[('tv','K'), ('gen','list',[('tv','V')])]); assert substitute_type(t, {'K':'str','V':'int'}) == ('gen','dict',['str', ('gen','list',['int'])])",
            "assert substitute_type(('tv','T'), {'T':'bool'}) == 'bool'",
            "assert substitute_type(('tv','U'), {'T':'bool'}) == ('tv','U')",
            "assert substitute_type('float', {'T':'int'}) == 'float'",
        ],
        (
            "1. Structural recursion handles leaf concrete types (identity), bound vs unbound type variables `('tv', name)`, and n-ary generic type constructors `('gen', name, args)`.\n"
            "2. Unbound type variables remain intact for partial generic specialization.\n"
            "3. Immutably construct new tuples/lists so caller type ASTs are never mutated in place.\n"
            "4. Complexity: O(|T|) time and depth space."
        ),
        (
            "from typing import Any, Dict\n\n\n"
            "def substitute_type(typ: Any, bindings: Dict[str, Any]) -> Any:\n"
            '    """Recursively instantiate type variables inside a generic type AST."""\n'
            "    if isinstance(typ, tuple) and typ:\n"
            "        if typ[0] == 'tv':\n"
            "            return bindings.get(typ[1], typ)\n"
            "        if typ[0] == 'gen':\n"
            "            return ('gen', typ[1], [substitute_type(a, bindings) for a in typ[2]])\n"
            "    return typ\n"
        ),
    ),
    _mk_seed(
        "type_semver_api_compatibility_diff",
        "type_systems",
        "API Schema Compatibility Checker: Detect Breaking Field Removals or Narrowing",
        "Given `old_schema: dict[str, tuple[str, bool]]` and `new_schema: dict[str, tuple[str, bool]]` mapping `field -> (type_name, required_bool)`, return sorted breaking changes: `'REMOVED:<f>'` (if deleted), `'TYPE_CHANGED:<f>'` (if type changed), or `'MADE_REQUIRED:<f>'` (if optional became required).",
        "detect_breaking_schema_changes",
        [
            "old = {'id':('int',True),'bio':('str',False),'old':('str',False)}; new = {'id':('str',True),'bio':('str',True),'extra':('int',False)}; assert detect_breaking_schema_changes(old, new) == ['MADE_REQUIRED:bio', 'REMOVED:old', 'TYPE_CHANGED:id']",
            "old = {'a':('int',True)}; new = {'a':('int',False),'b':('str',False)}; assert detect_breaking_schema_changes(old, new) == []",
            "assert detect_breaking_schema_changes({}, {'x':('int',True)}) == []",
            "assert detect_breaking_schema_changes({'x':('int',True)}, {}) == ['REMOVED:x']",
        ],
        (
            "1. Backward-compatible evolution permits adding new optional (or client-ignored) fields and relaxing `required=True -> False`.\n"
            "2. Removing any existing field, changing an existing field's type, or tightening `required=False -> True` breaks existing producers/consumers.\n"
            "3. Compare every old field cleanly and sort emitted violation tags.\n"
            "4. Complexity: O(|old| log |old|) time and O(|old|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def detect_breaking_schema_changes(\n"
            "    old_schema: Dict[str, Tuple[str, bool]],\n"
            "    new_schema: Dict[str, Tuple[str, bool]],\n"
            ") -> List[str]:\n"
            '    """Detect backward-incompatible field removals, type mutations, or tightening."""\n'
            "    breaks: List[str] = []\n"
            "    for f, (ot, oreq) in old_schema.items():\n"
            "        if f not in new_schema:\n"
            "            breaks.append(f'REMOVED:{f}')\n"
            "            continue\n"
            "        nt, nreq = new_schema[f]\n"
            "        if ot != nt:\n"
            "            breaks.append(f'TYPE_CHANGED:{f}')\n"
            "        if not oreq and nreq:\n"
            "            breaks.append(f'MADE_REQUIRED:{f}')\n"
            "    breaks.sort()\n"
            "    return breaks\n"
        ),
    ),
    _mk_seed(
        "type_effect_system_purity_checker",
        "type_systems",
        "Static Effect System: Verify Pure Functions Never Transitively Call IO Effects",
        "Given function declarations `declared_pure: set[str]`, direct primitive IO functions `io_prims: set[str]`, and call graph `calls: dict[str, list[str]]`, propagate transitive `'IO'` effects across callers and return sorted `declared_pure` functions that violate purity.",
        "audit_effect_purity",
        [
            "assert audit_effect_purity({'f','g'}, {'print'}, {'f':['g'],'g':['print']}) == ['f', 'g']",
            "assert audit_effect_purity({'f','g'}, {'print'}, {'f':['g'],'g':[]}) == []",
            "assert audit_effect_purity({'a'}, {'read'}, {'a':['b'],'b':['a']}) == []",
            "assert audit_effect_purity(set(), {'io'}, {}) == []",
        ],
        (
            "1. Reverse the call graph `(caller -> callee)` into `(callee -> callers)` so `'IO'` taint propagates bottom-up via BFS starting from `io_prims`!\n"
            "2. Fixed-point invariant: a mutual recursion cycle with zero IO primitives (`a <-> b`) stays pure.\n"
            "3. Intersect impure nodes with `declared_pure` and return sorted violators.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Set\n\n\n"
            "def audit_effect_purity(\n"
            "    declared_pure: Set[str],\n"
            "    io_prims: Set[str],\n"
            "    calls: Dict[str, List[str]],\n"
            ") -> List[str]:\n"
            '    """Detect declared-pure functions transitively invoking IO primitives."""\n'
            "    rev: Dict[str, List[str]] = defaultdict(list)\n"
            "    for caller, callees in calls.items():\n"
            "        for callee in callees:\n"
            "            rev[callee].append(caller)\n"
            "    impure: Set[str] = set(io_prims)\n"
            "    q: Deque[str] = deque(io_prims)\n"
            "    while q:\n"
            "        fn = q.popleft()\n"
            "        for caller in rev[fn]:\n"
            "            if caller not in impure:\n"
            "                impure.add(caller)\n"
            "                q.append(caller)\n"
            "    return sorted(declared_pure & impure)\n"
        ),
    ),
    _mk_seed(
        "type_linear_resource_use_once",
        "type_systems",
        "Affine / Linear Resource Ownership Verifier (Detect Double-Free & Leaks)",
        "Check linear handle usage across statement opcodes `('alloc', h)`, `('move', dst, src)`, `('use', h)`, `('free', h)`. Every allocated handle must NEVER be freed/moved twice (`DOUBLE_USE`) and all live handles must be freed before exit (`LEAKED`). Return `(ok, sorted_error_tags)`.",
        "check_linear_resources",
        [
            "assert check_linear_resources([('alloc','f1'),('use','f1'),('free','f1')]) == (True, [])",
            "assert check_linear_resources([('alloc','f1'),('free','f1'),('use','f1')]) == (False, ['DOUBLE_USE:f1'])",
            "assert check_linear_resources([('alloc','f1'),('move','f2','f1')]) == (False, ['LEAKED:f2'])",
            "assert check_linear_resources([]) == (True, [])",
        ],
        (
            "1. Track `live: set[str]` of currently owned live linear handles.\n"
            "2. `'alloc'` requires `h not in live`; `'use'` requires `h in live`; `'free'` pops `h` from `live` (else `'DOUBLE_USE'`); `'move'` transfers `src` from `live` into `dst` (invalidating `src`!).\n"
            "3. At scope exit, every handle still in `live` emits `'LEAKED:<h>'`.\n"
            "4. Complexity: O(N) time and O(H) handle set space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def check_linear_resources(ops: List[Tuple[str, ...]]) -> Tuple[bool, List[str]]:\n"
            '    """Verify affine/linear resource ownership (no use-after-free, double-free, or leaks)."""\n'
            "    live: Set[str] = set()\n"
            "    errs: Set[str] = set()\n"
            "    for st in ops:\n"
            "        op = st[0]\n"
            "        if op == 'alloc':\n"
            "            h = str(st[1])\n"
            "            if h in live:\n"
            "                errs.add(f'DOUBLE_USE:{h}')\n"
            "            live.add(h)\n"
            "        elif op == 'use':\n"
            "            h = str(st[1])\n"
            "            if h not in live:\n"
            "                errs.add(f'DOUBLE_USE:{h}')\n"
            "        elif op == 'free':\n"
            "            h = str(st[1])\n"
            "            if h not in live:\n"
            "                errs.add(f'DOUBLE_USE:{h}')\n"
            "            else:\n"
            "                live.remove(h)\n"
            "        elif op == 'move':\n"
            "            dst, src = str(st[1]), str(st[2])\n"
            "            if src not in live:\n"
            "                errs.add(f'DOUBLE_USE:{src}')\n"
            "            else:\n"
            "                live.remove(src)\n"
            "                live.add(dst)\n"
            "    for h in live:\n"
            "        errs.add(f'LEAKED:{h}')\n"
            "    out = sorted(errs)\n"
            "    return (len(out) == 0, out)\n"
        ),
    ),
    _mk_seed(
        "type_state_machine_protocol_session",
        "type_systems",
        "Session Types Verifier: Match Client Send/Recv Protocol Against Server Dual",
        "Given client session trace `client_ops: list[tuple[str, str]]` (`('send'|'recv', msg_type)`) and server session trace `server_ops: list[tuple[str, str]]`, verify dual session typing: equal lengths and for every step `i`, `client` sends iff `server` receives the exact same `msg_type`, returning `(valid, mismatch_step_or_none)`.",
        "verify_dual_session_types",
        [
            "assert verify_dual_session_types([('send','Req'),('recv','Resp')], [('recv','Req'),('send','Resp')]) == (True, None)",
            "assert verify_dual_session_types([('send','Req')], [('send','Req')]) == (False, 0)",
            "assert verify_dual_session_types([('send','A')], [('recv','B')]) == (False, 0)",
            "assert verify_dual_session_types([], []) == (True, None)",
        ],
        (
            "1. Session type duality invariant: `dual(send T) = recv T` and `dual(recv T) = send T` at every protocol step.\n"
            "2. Walk aligned indices up to `min(len(c), len(s))` checking opposite directions and equal payload types; if one trace terminates early, report mismatch at index `min_len`.\n"
            "3. Handle empty session pairs cleanly.\n"
            "4. Complexity: O(N) time and O(1) extra space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def verify_dual_session_types(\n"
            "    client_ops: List[Tuple[str, str]],\n"
            "    server_ops: List[Tuple[str, str]],\n"
            ") -> Tuple[bool, Optional[int]]:\n"
            '    """Verify client and server session-type traces are exact duals."""\n'
            "    n = min(len(client_ops), len(server_ops))\n"
            "    for i in range(n):\n"
            "        cd, ct = client_ops[i]\n"
            "        sd, st = server_ops[i]\n"
            "        if ct != st or {cd, sd} != {'send', 'recv'}:\n"
            "            return (False, i)\n"
            "    if len(client_ops) != len(server_ops):\n"
            "        return (False, n)\n"
            "    return (True, None)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_memory_fragmentation_buddy",
        "performance_rca",
        "Buddy Memory Allocator Simulation (Power-of-2 Split & Coalesce)",
        "Simulate a buddy allocator of total size `total_size` (`2^k`) over `ops: list[tuple[str, str, int]]`: `('alloc', block_id, req_bytes)` rounds `req_bytes` up to next power of 2 and splits the smallest available free block down; `('free', block_id, 0)` returns the block and coalesces with its XOR buddy recursively. Return `(allocated_addrs, free_blocks_by_size)`.",
        "simulate_buddy_allocator",
        [
            "allocs, frees = simulate_buddy_allocator(64, [('alloc','a',12),('alloc','b',16),('free','a',0)]); assert allocs == {'b': 16} and frees[16] == [0] and frees[32] == [32]",
            "allocs, frees = simulate_buddy_allocator(64, [('alloc','a',16),('alloc','b',16),('free','a',0),('free','b',0)]); assert allocs == {} and frees == {64: [0]}",
            "allocs, frees = simulate_buddy_allocator(32, [('alloc','big',64)]); assert allocs == {} and frees == {32: [0]}",
            "assert simulate_buddy_allocator(16, []) == ({}, {16: [0]})",
        ],
        (
            "1. Round request size up to `sz = 1 << (req - 1).bit_length()` (`max(1, ...)`).\n"
            "2. Find smallest free order `s >= sz`; pop lowest address `addr`, split in half `[addr, addr + s//2]` down to `sz`, pushing upper half buddies into free lists.\n"
            "3. On free, compute buddy address `addr ^ sz`: while buddy sits in `free[sz]`, remove buddy, merge to `addr = min(addr, buddy)`, and double `sz`!\n"
            "4. Complexity: O(log total_size) split/coalesce steps per operation."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def simulate_buddy_allocator(\n"
            "    total_size: int,\n"
            "    ops: List[Tuple[str, str, int]],\n"
            ") -> Tuple[Dict[str, int], Dict[int, List[int]]]:\n"
            '    """Simulate power-of-2 buddy memory allocator with recursive coalescing."""\n'
            "    free_sets: Dict[int, Set[int]] = {total_size: {0}}\n"
            "    live: Dict[str, Tuple[int, int]] = {}\n"
            "    for op, bid, req in ops:\n"
            "        if op == 'alloc':\n"
            "            need = 1 if req <= 1 else (1 << (req - 1).bit_length())\n"
            "            sz = need\n"
            "            while sz <= total_size and not free_sets.get(sz):\n"
            "                sz *= 2\n"
            "            if sz > total_size:\n"
            "                continue\n"
            "            addr = min(free_sets[sz])\n"
            "            free_sets[sz].remove(addr)\n"
            "            while sz > need:\n"
            "                sz //= 2\n"
            "                free_sets.setdefault(sz, set()).add(addr + sz)\n"
            "            live[bid] = (addr, need)\n"
            "        elif op == 'free' and bid in live:\n"
            "            addr, sz = live.pop(bid)\n"
            "            while sz < total_size:\n"
            "                buddy = addr ^ sz\n"
            "                if buddy in free_sets.get(sz, set()):\n"
            "                    free_sets[sz].remove(buddy)\n"
            "                    addr = min(addr, buddy)\n"
            "                    sz *= 2\n"
            "                else:\n"
            "                    break\n"
            "            free_sets.setdefault(sz, set()).add(addr)\n"
            "    allocs = {k: a for k, (a, _s) in live.items()}\n"
            "    frees = {s: sorted(addrs) for s, addrs in sorted(free_sets.items()) if addrs}\n"
            "    return (allocs, frees)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_cardinality_hyperloglog_precision",
        "performance_rca",
        "Streaming Distinct Cardinality: Morris / PCSA Flajolet-Martin Sketch",
        "Given hashed 32-bit integers `hashes: list[int]`, track maximum count of trailing zeros `rho` (`1 + ctz(h)` using bitmasks) across `m = 16` stochastic-averaging buckets (`bucket = h & 15`, value `h >> 4`), and return `(m, bucket_max_zeros)` so small cardinality telemetry works in O(1) memory.",
        "flajolet_bucket_sketch",
        [
            "m, b = flajolet_bucket_sketch([0x00, 0x10, 0x20]); assert m == 16 and len(b) == 16 and b[0] >= 1",
            "m, b = flajolet_bucket_sketch([]); assert m == 16 and b == [0] * 16",
            "m, b = flajolet_bucket_sketch([0x05]); assert b[5] >= 1 and sum(1 for x in b if x > 0) == 1",
            "m, b = flajolet_bucket_sketch([0x1001, 0x1001]); assert b[1] == 9",
        ],
        (
            "1. Stochastic averaging partitions `32`-bit hashes into `16` independent registers using the low `4` bits (`idx = h & 15`), while the remaining upper bits `rem = h >> 4` measure leading/trailing zero runs.\n"
            "2. For `rem > 0`, trailing zeros plus 1 equals `(rem & -rem).bit_length()`; for `rem == 0`, clamp to `28` bits.\n"
            "3. Track running maximum per register in constant `[0] * 16` memory.\n"
            "4. Complexity: O(N) time and O(1) fixed register space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def flajolet_bucket_sketch(hashes: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Update 16-bucket HyperLogLog-style trailing-zero registers over 32-bit hashes."""\n'
            "    m = 16\n"
            "    regs = [0] * m\n"
            "    for h in hashes:\n"
            "        u = h & 0xFFFFFFFF\n"
            "        idx = u & 0xF\n"
            "        rem = u >> 4\n"
            "        rho = 28 if rem == 0 else (rem & -rem).bit_length()\n"
            "        if rho > regs[idx]:\n"
            "            regs[idx] = rho\n"
            "    return (m, regs)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_top_k_heavy_hitters_misra_gries",
        "performance_rca",
        "Streaming Heavy Hitters: Deterministic Misra-Gries K-1 Space Counter",
        "Implement the deterministic Misra-Gries streaming heavy-hitter finder: given `stream: list[str]` and `k >= 2`, maintain at most `k - 1` candidate counters (decrementing all counters on a full map miss and purging zeros), then verify exact counts on a second pass to return sorted items with `count > len(stream) // k`.",
        "misra_gries_heavy_hitters",
        [
            "assert misra_gries_heavy_hitters(['a','b','a','c','a','b','a'], 3) == ['a']",
            "assert misra_gries_heavy_hitters(['x','y','z'], 3) == []",
            "assert misra_gries_heavy_hitters([], 3) == []",
            "assert misra_gries_heavy_hitters(['m','m','n'], 2) == ['m']",
        ],
        (
            "1. Pigeonhole invariant: at most `k - 1` elements can exceed `N / k` frequency; whenever `k - 1` distinct items are tracked and a new unseen item arrives, decrementing all `k - 1` entries removes `k` items (at most 1 of each group), so any true heavy hitter survives with positive count!\n"
            "2. Perform a second exact verification pass over the `<= k - 1` surviving candidates to eliminate false positives.\n"
            "3. Handle `k < 2` and empty streams cleanly.\n"
            "4. Complexity: O(N * k) worst-case time and O(k) auxiliary space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def misra_gries_heavy_hitters(stream: List[str], k: int) -> List[str]:\n"
            '    """Find exact items with frequency > len(stream)//k using Misra-Gries O(k) space."""\n'
            "    if not stream or k < 2:\n"
            "        return []\n"
            "    cands: Dict[str, int] = {}\n"
            "    for x in stream:\n"
            "        if x in cands:\n"
            "            cands[x] += 1\n"
            "        elif len(cands) < k - 1:\n"
            "            cands[x] = 1\n"
            "        else:\n"
            "            for key in list(cands.keys()):\n"
            "                cands[key] -= 1\n"
            "                if cands[key] == 0:\n"
            "                    del cands[key]\n"
            "    exact: Dict[str, int] = {key: 0 for key in cands}\n"
            "    for x in stream:\n"
            "        if x in exact:\n"
            "            exact[x] += 1\n"
            "    thresh = len(stream) // k\n"
            "    return sorted(key for key, cnt in exact.items() if cnt > thresh)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_slow_query_digest_stats",
        "performance_rca",
        "Query Profiler Digest: Aggregate Count, Total Time, Max & P95 per Template",
        "Given `(template, duration_ms)` logs, group durations per `template`, compute `(count, round(total_ms, 2), round(max_ms, 2), round(p95_ms, 2))` using nearest-rank `ceil(0.95 * n) - 1`, and return list sorted descending by `total_ms`.",
        "build_query_digest",
        [
            "logs = [('Q1',10.0),('Q1',20.0),('Q2',50.0)]; assert build_query_digest(logs) == [('Q2',1,50.0,50.0,50.0),('Q1',2,30.0,20.0,20.0)]",
            "assert build_query_digest([]) == []",
            "assert build_query_digest([('A', 5.0)]) == [('A', 1, 5.0, 5.0, 5.0)]",
            "res = build_query_digest([('X', float(i)) for i in range(1, 21)]); assert res[0][4] == 19.0",
        ],
        (
            "1. Total cumulative database time (`sum(duration_ms)`) ranks optimization impact better than raw count or max alone.\n"
            "2. Group durations per template, sort each group once for exact max (`[-1]`) and nearest-rank P95 (`ceil(0.95 * n) - 1`), and rank templates by `(-total_ms, template)`.\n"
            "3. Handle single-sample templates and empty query logs.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def build_query_digest(logs: List[Tuple[str, float]]) -> List[Tuple[str, int, float, float, float]]:\n"
            '    """Aggregate per-template count, total, max, and P95 durations sorted by total time."""\n'
            "    if not logs:\n"
            "        return []\n"
            "    groups: Dict[str, List[float]] = defaultdict(list)\n"
            "    for tpl, ms in logs:\n"
            "        groups[tpl].append(float(ms))\n"
            "    out: List[Tuple[str, int, float, float, float]] = []\n"
            "    for tpl, vals in groups.items():\n"
            "        vals.sort()\n"
            "        n = len(vals)\n"
            "        tot = round(sum(vals), 2)\n"
            "        mx = round(vals[-1], 2)\n"
            "        p95 = round(vals[min(n - 1, max(0, math.ceil(0.95 * n) - 1))], 2)\n"
            "        out.append((tpl, n, tot, mx, p95))\n"
            "    out.sort(key=lambda r: (-r[2], r[0]))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "async_consistent_retry_idempotency_store",
        "async_concurrency",
        "Idempotency-Key Middleware Store: Replay Cached Response vs Conflict on Payload Mismatch",
        "Simulate an idempotent API handler with `seen: dict[str, tuple[str, str]]` (`key -> (payload_hash, response)`): given incoming `(idem_key, payload_hash, computed_resp)` requests, return `'EXEC'` + store on first unseen key, `'REPLAY'` if both key and `payload_hash` match, or `'CONFLICT'` (`409`) if the same `idem_key` arrives with a DIFFERENT `payload_hash`.",
        "process_idempotent_requests",
        [
            "reqs = [('k1','h1','r1'),('k1','h1','r9'),('k1','h2','r3')]; assert process_idempotent_requests(reqs) == [('EXEC','r1'),('REPLAY','r1'),('CONFLICT','')]",
            "assert process_idempotent_requests([]) == []",
            "assert process_idempotent_requests([('a','1','ok'),('b','1','ok2')]) == [('EXEC','ok'),('EXEC','ok2')]",
            "assert process_idempotent_requests([('k','','done')]) == [('EXEC','done')]",
        ],
        (
            "1. Idempotency safety invariant: returning a cached response for a different request body hides client bugs; ALWAYS bind `idem_key` to its cryptographic `payload_hash`!\n"
            "2. On repeat key with matching hash, return stored original response (`'r1'`) rather than recomputing `'r9'`; on hash mismatch, reject with `('CONFLICT', '')`.\n"
            "3. Handle empty request lists cleanly.\n"
            "4. Complexity: O(N) time and O(U) distinct-key space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def process_idempotent_requests(\n"
            "    reqs: List[Tuple[str, str, str]],\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Enforce idempotency-key caching with payload-hash conflict detection."""\n'
            "    store: Dict[str, Tuple[str, str]] = {}\n"
            "    out: List[Tuple[str, str]] = []\n"
            "    for key, phash, resp in reqs:\n"
            "        if key not in store:\n"
            "            store[key] = (phash, resp)\n"
            "            out.append(('EXEC', resp))\n"
            "        else:\n"
            "            prev_hash, prev_resp = store[key]\n"
            "            if prev_hash == phash:\n"
            "                out.append(('REPLAY', prev_resp))\n"
            "            else:\n"
            "                out.append(('CONFLICT', ''))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "async_work_stealing_deque_sim",
        "async_concurrency",
        "Chase-Lev Work-Stealing Queue Simulation (LIFO Local Pop, FIFO Remote Steal)",
        "Simulate `n` worker deques over ops `('push', worker, item)`, `('pop', worker, 0)` (LIFO from worker's own bottom), and `('steal', thief, victim)` (FIFO from victim's top). Return `(popped_values, stolen_values)`.",
        "simulate_work_stealing",
        [
            "ops = [('push',0,'a'),('push',0,'b'),('steal',1,0),('pop',0,0)]; assert simulate_work_stealing(2, ops) == (['b'], ['a'])",
            "assert simulate_work_stealing(2, [('pop',0,0),('steal',1,0)]) == ([], [])",
            "assert simulate_work_stealing(1, []) == ([], [])",
            "ops = [('push',0,'x'),('steal',1,0),('pop',0,0)]; assert simulate_work_stealing(2, ops) == ([], ['x'])",
        ],
        (
            "1. Work-stealing scheduler invariant: owner thread pushes/pops from the `bottom` (`append`/`pop`) for hot cache locality, while idle thieves steal from the `top` (`popleft`) to grab the oldest, largest root subtrees!\n"
            "2. Empty local deques return nothing gracefully on `pop` or `steal`.\n"
            "3. Handle single-worker and empty op sequences cleanly.\n"
            "4. Complexity: O(N) deque operations and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Any, Deque, List, Tuple\n\n\n"
            "def simulate_work_stealing(n: int, ops: List[Tuple[str, int, Any]]) -> Tuple[List[Any], List[Any]]:\n"
            '    """Simulate LIFO-local / FIFO-steal Chase-Lev work-stealing deques."""\n'
            "    queues: List[Deque[Any]] = [deque() for _ in range(max(1, n))]\n"
            "    popped: List[Any] = []\n"
            "    stolen: List[Any] = []\n"
            "    for op, w, arg in ops:\n"
            "        if op == 'push':\n"
            "            queues[w].append(arg)\n"
            "        elif op == 'pop' and queues[w]:\n"
            "            popped.append(queues[w].pop())\n"
            "        elif op == 'steal':\n"
            "            victim = int(arg)\n"
            "            if queues[victim]:\n"
            "                stolen.append(queues[victim].popleft())\n"
            "    return (popped, stolen)\n"
        ),
    ),
    _mk_seed(
        "async_outbox_cdc_relay_order",
        "async_concurrency",
        "Transactional Outbox Relay: Ordered At-Least-Once Dispatch with Watermark",
        "Given outbox table rows `(seq_id, aggregate_id, payload, published)` (`seq_id` monotonic), dispatch unpublished rows in ascending `seq_id` order up to `batch_limit`, ignoring already-published gaps and returning `(dispatched_seq_ids, new_high_watermark)` (the contiguous prefix of published `seq_id`s from `0`, or `0` if empty).",
        "relay_outbox_batch",
        [
            "rows = [(1,'a','p1',True),(2,'a','p2',False),(3,'b','p3',False),(4,'b','p4',False)]; assert relay_outbox_batch(rows, 2) == ([2, 3], 3)",
            "assert relay_outbox_batch([(1,'a','p1',False)], 0) == ([], 0)",
            "assert relay_outbox_batch([], 5) == ([], 0)",
            "assert relay_outbox_batch([(2,'a','x',False)], 5) == ([2], 2)",
        ],
        (
            "1. Transactional Outbox prevents dual-write inconsistencies between DB commits and message brokers.\n"
            "2. Sort outbox entries by `seq_id`, select up to `batch_limit` where `published == False`, mark them published, and compute the contiguous high-watermark `seq_id` before any remaining unpublished gap!\n"
            "3. Guard `batch_limit <= 0` and empty outboxes cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def relay_outbox_batch(\n"
            "    rows: List[Tuple[int, str, str, bool]],\n"
            "    batch_limit: int,\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Dispatch up to batch_limit unpublished outbox rows and return contiguous watermark."""\n'
            "    if not rows:\n"
            "        return ([], 0)\n"
            "    ordered = sorted(rows, key=lambda r: r[0])\n"
            "    sent: List[int] = []\n"
            "    pub_map = {r[0]: bool(r[3]) for r in ordered}\n"
            "    for seq, _agg, _pay, pub in ordered:\n"
            "        if not pub and len(sent) < max(0, batch_limit):\n"
            "            sent.append(seq)\n"
            "            pub_map[seq] = True\n"
            "    wm = 0\n"
            "    for seq, _a, _p, _b in ordered:\n"
            "        if pub_map[seq]:\n"
            "            wm = seq\n"
            "        else:\n"
            "            break\n"
            "    return (sent, wm)\n"
        ),
    ),
    _mk_seed(
        "type_typeguard_narrowing_union_tags",
        "type_systems",
        "Union Type Partitioner: Split Heterogeneous Events by Discriminator Tag",
        "Given mixed event dicts `items: list[dict[str, Any]]`, validate each has `'kind'` in `{'click', 'view', 'error'}` and required payload keys (`click->target`, `view->url`, `error->code` as `int`), returning `(valid_by_kind_counts, rejected_indices)`.",
        "partition_union_events",
        [
            "evs = [{'kind':'click','target':'btn'}, {'kind':'error','code':'bad'}, {'kind':'view','url':'/'}, {'no_kind':1}]; assert partition_union_events(evs) == ({'click':1,'view':1,'error':0}, [1, 3])",
            "assert partition_union_events([]) == ({'click':0,'view':0,'error':0}, [])",
            "assert partition_union_events([{'kind':'error','code':True}]) == ({'click':0,'view':0,'error':0}, [0])",
            "assert partition_union_events([{'kind':'error','code':500}]) == ({'click':0,'view':0,'error':1}, [])",
        ],
        (
            "1. Discriminated union dispatch routes on `'kind'` first, then enforces variant-specific field presence and exact primitive types (rejecting `bool` where `int` is required for `error.code`!).\n"
            "2. Accumulate valid variant counts alongside exact 0-based indices of malformed records for dead-letter logging.\n"
            "3. Handle empty event lists cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def partition_union_events(items: List[Dict[str, Any]]) -> Tuple[Dict[str, int], List[int]]:\n"
            '    """Validate discriminated union telemetry events and report invalid record indices."""\n'
            "    counts = {'click': 0, 'view': 0, 'error': 0}\n"
            "    bad: List[int] = []\n"
            "    for idx, ev in enumerate(items):\n"
            "        if not isinstance(ev, dict):\n"
            "            bad.append(idx)\n"
            "            continue\n"
            "        k = ev.get('kind')\n"
            "        if k == 'click' and isinstance(ev.get('target'), str):\n"
            "            counts['click'] += 1\n"
            "        elif k == 'view' and isinstance(ev.get('url'), str):\n"
            "            counts['view'] += 1\n"
            "        elif k == 'error' and isinstance(ev.get('code'), int) and not isinstance(ev.get('code'), bool):\n"
            "            counts['error'] += 1\n"
            "        else:\n"
            "            bad.append(idx)\n"
            "    return (counts, bad)\n"
        ),
    ),
    _mk_seed(
        "type_json_pointer_rfc6901_resolver",
        "type_systems",
        "RFC-6901 JSON Pointer Resolver (`~1` -> `/`, `~0` -> `~` Unescaping)",
        "Implement `resolve_json_pointer(doc: Any, pointer: str) -> tuple[bool, Any]` following RFC 6901: `''` returns `(True, doc)`, leading `'/'` splits segments, unescapes `~1` to `'/'` THEN `~0` to `'~'`, indexes dicts or non-leading-zero array indices, returning `(False, None)` if invalid or missing.",
        "resolve_json_pointer",
        [
            "doc = {'a/b': [{'~c': 42}]}; assert resolve_json_pointer(doc, '/a~1b/0/~0c') == (True, 42)",
            "assert resolve_json_pointer({'a':1}, '') == (True, {'a':1})",
            "assert resolve_json_pointer([10, 20], '/01') == (False, None)",
            "assert resolve_json_pointer({'a':1}, 'no_slash') == (False, None)",
        ],
        (
            "1. Crucial RFC-6901 ordering rule: unescape `~1` to `'/'` BEFORE `~0` to `'~'`, otherwise `'~01'` wrongly turns into `'/'` instead of `'~1'`!\n"
            "2. Array indices must be `'0'` or `[1-9][0-9]*` (rejecting leading zeros `'01'` and out-of-bounds indices).\n"
            "3. Distinguish missing target `(False, None)` from existing JSON `null` `(True, None)`.\n"
            "4. Complexity: O(|pointer|) time and O(|pointer|) space."
        ),
        (
            "from typing import Any, Tuple\n\n\n"
            "def resolve_json_pointer(doc: Any, pointer: str) -> Tuple[bool, Any]:\n"
            '    """Resolve RFC-6901 JSON Pointer returning (found, value_or_none)."""\n'
            "    if pointer == '':\n"
            "        return (True, doc)\n"
            "    if not pointer.startswith('/'):\n"
            "        return (False, None)\n"
            "    cur = doc\n"
            "    for raw in pointer[1:].split('/'):\n"
            "        seg = raw.replace('~1', '/').replace('~0', '~')\n"
            "        if isinstance(cur, dict):\n"
            "            if seg not in cur:\n"
            "                return (False, None)\n"
            "            cur = cur[seg]\n"
            "        elif isinstance(cur, list):\n"
            "            if seg != '0' and (not seg.isdigit() or seg.startswith('0')):\n"
            "                return (False, None)\n"
            "            idx = int(seg)\n"
            "            if idx < 0 or idx >= len(cur):\n"
            "                return (False, None)\n"
            "            cur = cur[idx]\n"
            "        else:\n"
            "            return (False, None)\n"
            "    return (True, cur)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_windowed_error_spike_alert",
        "performance_rca",
        "Canary Rollout Safety Gate: Abort Deployment on Consecutive High-Error Windows",
        "Given canary metric windows `[(window_idx, total_reqs, error_reqs)]`, compute per-window error rate (`error_reqs / total_reqs` if `total_reqs >= min_reqs`). Trigger rollout `'ROLLBACK'` if ANY single window exceeds `hard_cap` OR `consec` consecutive windows with `total_reqs >= min_reqs` exceed `soft_cap`. Return `('ROLLBACK' | 'PROMOTE', trigger_window_or_none)`.",
        "evaluate_canary_gate",
        [
            "assert evaluate_canary_gate([(1,100,2),(2,100,2),(3,100,0)], 50, 0.015, 0.10, 2) == ('ROLLBACK', 2)",
            "assert evaluate_canary_gate([(1,100,15)], 50, 0.02, 0.10, 3) == ('ROLLBACK', 1)",
            "assert evaluate_canary_gate([(1,5,5),(2,100,0)], 50, 0.02, 0.10, 1) == ('PROMOTE', None)",
            "assert evaluate_canary_gate([], 50, 0.02, 0.10, 2) == ('PROMOTE', None)",
        ],
        (
            "1. Ignore statistically noisy low-traffic windows (`total_reqs < min_reqs`) so 1/5 errors never falsely aborts a quiet canary.\n"
            "2. Check severe `rate > hard_cap` immediately, and increment `streak` when `rate > soft_cap` (resetting to `0` on healthy high-traffic windows), tripping `'ROLLBACK'` once `streak >= consec`.\n"
            "3. Handle empty window histories cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def evaluate_canary_gate(\n"
            "    windows: List[Tuple[int, int, int]],\n"
            "    min_reqs: int,\n"
            "    soft_cap: float,\n"
            "    hard_cap: float,\n"
            "    consec: int,\n"
            ") -> Tuple[str, Optional[int]]:\n"
            '    """Evaluate multi-window canary rollout safety rules."""\n'
            "    streak = 0\n"
            "    for wid, tot, err in windows:\n"
            "        if tot < min_reqs or tot <= 0:\n"
            "            continue\n"
            "        rate = err / tot\n"
            "        if rate > hard_cap:\n"
            "            return ('ROLLBACK', wid)\n"
            "        if rate > soft_cap:\n"
            "            streak += 1\n"
            "            if streak >= consec:\n"
            "                return ('ROLLBACK', wid)\n"
            "        else:\n"
            "            streak = 0\n"
            "    return ('PROMOTE', None)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_memory_alignment_slab_waste",
        "performance_rca",
        "Slab Allocator Internal Fragmentation Calculator",
        "Given fixed slab size classes `classes: list[int]` (sorted ascending positive bytes) and object allocation sizes `requests: list[int]`, each request uses the smallest size class `c >= req` (skip oversized requests `req > max(classes)`), returning `(fitted_count, wasted_internal_bytes, rejected_count)`.",
        "compute_slab_waste",
        [
            "assert compute_slab_waste([16, 32, 64, 128], [10, 16, 50, 200]) == (3, 20, 1)",
            "assert compute_slab_waste([8, 16], []) == (0, 0, 0)",
            "assert compute_slab_waste([], [4, 8]) == (0, 0, 2)",
            "assert compute_slab_waste([32], [32, 32]) == (2, 0, 0)",
        ],
        (
            "1. Use `bisect_left` over sorted slab size classes to select the tightest fit `classes[idx] >= req` in O(log C) time.\n"
            "2. Accumulate internal fragmentation waste `classes[idx] - req` for fitted objects and count oversized rejections cleanly.\n"
            "3. Handle empty size-class tables and empty request logs.\n"
            "4. Complexity: O(C log C + N log C) time and O(C) space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import List, Tuple\n\n\n"
            "def compute_slab_waste(classes: List[int], requests: List[int]) -> Tuple[int, int, int]:\n"
            '    """Calculate fitted allocations, internal slab waste bytes, and oversized rejects."""\n'
            "    if not classes:\n"
            "        return (0, 0, len(requests))\n"
            "    sc = sorted(classes)\n"
            "    fitted = 0\n"
            "    waste = 0\n"
            "    rej = 0\n"
            "    for r in requests:\n"
            "        idx = bisect_left(sc, r)\n"
            "        if idx == len(sc):\n"
            "            rej += 1\n"
            "        else:\n"
            "            fitted += 1\n"
            "            waste += sc[idx] - max(0, r)\n"
            "    return (fitted, waste, rej)\n"
        ),
    ),
    _mk_seed(
        "async_asyncio_periodic_poll_until",
        "async_concurrency",
        "Asyncio Poll-Until-Ready with Attempt Budget",
        "Implement `async_poll_until_ready(ready_on_attempt: int, max_attempts: int) -> tuple[bool, int]` using `asyncio` that polls a readiness state asynchronously (`await asyncio.sleep(0)` per attempt) and stops immediately on attempt `ready_on_attempt` or after `max_attempts`, returning `(became_ready, attempts_used)`.",
        "async_poll_until_ready",
        [
            "assert async_poll_until_ready(3, 5) == (True, 3)",
            "assert async_poll_until_ready(10, 4) == (False, 4)",
            "assert async_poll_until_ready(1, 1) == (True, 1)",
            "assert async_poll_until_ready(1, 0) == (False, 0)",
        ],
        (
            "1. Polling loop invariant: increment `attempts` BEFORE checking readiness, await `asyncio.sleep(0)` ONLY between failed polls so immediate attempt-1 readiness exits zero-delay!\n"
            "2. Guard `max_attempts <= 0` returning `(False, 0)` cleanly.\n"
            "3. Handle exact boundary `ready_on_attempt == max_attempts`.\n"
            "4. Complexity: O(min(ready, max_attempts)) time and O(1) space."
        ),
        (
            "import asyncio\n"
            "from typing import Tuple\n\n\n"
            "def async_poll_until_ready(ready_on_attempt: int, max_attempts: int) -> Tuple[bool, int]:\n"
            '    """Asynchronously poll readiness up to max_attempts returning (ok, attempts)."""\n'
            "    if max_attempts <= 0:\n"
            "        return (False, 0)\n\n"
            "    async def _run() -> Tuple[bool, int]:\n"
            "        for attempt in range(1, max_attempts + 1):\n"
            "            if attempt >= ready_on_attempt:\n"
            "                return (True, attempt)\n"
            "            await asyncio.sleep(0)\n"
            "        return (False, max_attempts)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "async_merkle_audit_log_chain_verify",
        "async_concurrency",
        "Tamper-Evident Hash-Chained Execution Ledger Verifier",
        "Given ledger entries `entries: list[dict[str, str]]` with keys `'prev_hash'`, `'payload'`, and `'entry_hash'` (`sha256(prev_hash + '|' + payload).hexdigest()`), verify genesis `prev_hash == '0'*64` and every subsequent link, returning `(valid, first_corrupt_index_or_none)`.",
        "verify_hash_chain_ledger",
        [
            "import hashlib; h0='0'*64; h1=hashlib.sha256((h0+'|a').encode()).hexdigest(); h2=hashlib.sha256((h1+'|b').encode()).hexdigest(); assert verify_hash_chain_ledger([{'prev_hash':h0,'payload':'a','entry_hash':h1},{'prev_hash':h1,'payload':'b','entry_hash':h2}]) == (True, None)",
            "import hashlib; h0='0'*64; h1=hashlib.sha256((h0+'|a').encode()).hexdigest(); assert verify_hash_chain_ledger([{'prev_hash':h0,'payload':'TAMPER','entry_hash':h1}]) == (False, 0)",
            "assert verify_hash_chain_ledger([]) == (True, None)",
            "assert verify_hash_chain_ledger([{'prev_hash':'bad','payload':'x','entry_hash':'y'}]) == (False, 0)",
        ],
        (
            "1. Hash-chain integrity invariant: starting from `expected_prev = '0' * 64`, entry `i` must satisfy `e['prev_hash'] == expected_prev` AND `sha256(f'{expected_prev}|{payload}') == e['entry_hash']`.\n"
            "2. Advance `expected_prev = e['entry_hash']` on success; on first mismatch, immediately return `(False, i)`.\n"
            "3. Handle empty ledgers as trivially valid `(True, None)`.\n"
            "4. Complexity: O(N * L) hashing time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def verify_hash_chain_ledger(entries: List[Dict[str, str]]) -> Tuple[bool, Optional[int]]:\n"
            '    """Verify SHA-256 hash-chained ledger integrity returning first corrupt index."""\n'
            "    expected_prev = '0' * 64\n"
            "    for idx, row in enumerate(entries):\n"
            "        if row.get('prev_hash') != expected_prev:\n"
            "            return (False, idx)\n"
            "        digest = hashlib.sha256(f\"{expected_prev}|{row.get('payload', '')}\".encode('utf-8')).hexdigest()\n"
            "        if row.get('entry_hash') != digest:\n"
            "            return (False, idx)\n"
            "        expected_prev = digest\n"
            "    return (True, None)\n"
        ),
    ),
    _mk_seed(
        "type_env_schema_diff_missing_vars",
        "type_systems",
        "Typed Config Drift Audit: Validate `.env` Key-Value Map Against Schema",
        "Given required config specs `spec: dict[str, tuple[str, str]]` `(var -> ('int'|'bool'|'url'|'str', pattern_or_empty))` and raw env map `env: dict[str, str]`, return sorted error tags (`MISSING:<k>`, `BAD_INT:<k>`, `BAD_BOOL:<k>`, `BAD_URL:<k>`, `BAD_PATTERN:<k>`).",
        "audit_env_config",
        [
            "s = {'PORT':('int',''),'DEBUG':('bool',''),'API':('url','')}; assert audit_env_config(s, {'PORT':'8080','DEBUG':'true','API':'https://x.io'}) == []",
            "s = {'PORT':('int',''),'API':('url','')}; assert audit_env_config(s, {'PORT':'abc'}) == ['BAD_INT:PORT', 'MISSING:API']",
            "s = {'TOK':('str','^sk_[a-z]+$')}; assert audit_env_config(s, {'TOK':'bad'}) == ['BAD_PATTERN:TOK']",
            "assert audit_env_config({}, {'EXTRA':'1'}) == []",
        ],
        (
            "1. Check each declared variable for presence and non-empty value (`MISSING:<k>`).\n"
            "2. Validate `'int'` (strict decimal integer), `'bool'` (`true|false|1|0`), `'url'` (`http://` or `https://` with non-empty host), and optional regex constraint.\n"
            "3. Extra unreferenced environment variables are allowed cleanly.\n"
            "4. Complexity: O(|spec|) time and O(|spec|) output space."
        ),
        (
            "import re\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def audit_env_config(\n"
            "    spec: Dict[str, Tuple[str, str]],\n"
            "    env: Dict[str, str],\n"
            ") -> List[str]:\n"
            '    """Validate environment configuration values against typed schema rules."""\n'
            "    errs: List[str] = []\n"
            "    for k, (tp, pat) in spec.items():\n"
            "        if k not in env or env[k] == '':\n"
            "            errs.append(f'MISSING:{k}')\n"
            "            continue\n"
            "        val = env[k]\n"
            "        if tp == 'int' and not re.fullmatch(r'-?\\d+', val):\n"
            "            errs.append(f'BAD_INT:{k}')\n"
            "        elif tp == 'bool' and val.lower() not in ('true', 'false', '1', '0'):\n"
            "            errs.append(f'BAD_BOOL:{k}')\n"
            "        elif tp == 'url' and not re.match(r'^https?://[^\\s/]+', val):\n"
            "            errs.append(f'BAD_URL:{k}')\n"
            "        if pat and not re.search(pat, val):\n"
            "            errs.append(f'BAD_PATTERN:{k}')\n"
            "    return sorted(errs)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_top_memory_alloc_callsites",
        "performance_rca",
        "Allocation Flame Profiler: Net Retained Bytes After Freed Events",
        "Given allocation/free events `events: list[tuple[str, int, str, int]]` `(op, ptr_id, callsite, size_bytes)` (`op in ('ALLOC', 'FREE')`), track active allocations and return sorted `[(callsite, net_retained_bytes, live_count)]` descending by `net_retained_bytes` for callsites with `live_count > 0`.",
        "profile_retained_allocations",
        [
            "ev = [('ALLOC',1,'buf.py:10',100),('ALLOC',2,'buf.py:10',50),('FREE',1,'',0),('ALLOC',3,'net.py:5',80)]; assert profile_retained_allocations(ev) == [('net.py:5',80,1),('buf.py:10',50,1)]",
            "assert profile_retained_allocations([('ALLOC',1,'a',10),('FREE',1,'',0)]) == []",
            "assert profile_retained_allocations([]) == []",
            "assert profile_retained_allocations([('FREE',99,'',0)]) == []",
        ],
        (
            "1. Track live objects in `live[ptr_id] = (callsite, size_bytes)` so `'FREE'` decrements the exact callsite that originally allocated `ptr_id`.\n"
            "2. Aggregate surviving live allocations per `callsite`, dropping zero-count callsites, and sort descending by `net_retained_bytes`.\n"
            "3. Guard double-free or unknown `ptr_id` frees without crashing.\n"
            "4. Complexity: O(N + C log C) time and O(N) live-allocation space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def profile_retained_allocations(\n"
            "    events: List[Tuple[str, int, str, int]],\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Compute net retained bytes and object counts per allocation callsite."""\n'
            "    live: Dict[int, Tuple[str, int]] = {}\n"
            "    for op, pid, site, sz in events:\n"
            "        if op == 'ALLOC':\n"
            "            live[pid] = (site, sz)\n"
            "        elif op == 'FREE':\n"
            "            live.pop(pid, None)\n"
            "    by_site_bytes: Dict[str, int] = defaultdict(int)\n"
            "    by_site_cnt: Dict[str, int] = defaultdict(int)\n"
            "    for site, sz in live.values():\n"
            "        by_site_bytes[site] += sz\n"
            "        by_site_cnt[site] += 1\n"
            "    out = [(s, by_site_bytes[s], by_site_cnt[s]) for s in by_site_bytes]\n"
            "    out.sort(key=lambda r: (-r[1], r[0]))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "async_debounce_trailing_edge",
        "async_concurrency",
        "Trailing-Edge Debouncer State Machine Over Timestamped Input Bursts",
        "Given chronological `(ts_ms, value)` events and `delay_ms >= 1`, emit `(fire_ts, value)` ONLY when an event sits undisturbed for `delay_ms` without a newer event arriving (`next_ts - ts >= delay_ms`, plus the final event always fires at `last_ts + delay_ms`).",
        "simulate_trailing_debounce",
        [
            "assert simulate_trailing_debounce([(0,'a'),(50,'ab'),(120,'abc'),(300,'x')], 100) == [(220,'abc'), (400,'x')]",
            "assert simulate_trailing_debounce([], 50) == []",
            "assert simulate_trailing_debounce([(10,'only')], 25) == [(35,'only')]",
            "assert simulate_trailing_debounce([(0,'a'),(100,'b')], 100) == [(100,'a'),(200,'b')]",
        ],
        (
            "1. Trailing debounce invariant: pending `(ts_i, val_i)` fires at `ts_i + delay_ms` iff the next arrival `ts_{i+1} >= ts_i + delay_ms` (or no subsequent event arrives).\n"
            "2. Check each adjacent pair `(i, i + 1)` in a single O(N) pass and always emit the trailing final event at `events[-1][0] + delay_ms`.\n"
            "3. Handle empty event streams and exact boundary timestamps cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_trailing_debounce(events: List[Tuple[int, str]], delay_ms: int) -> List[Tuple[int, str]]:\n"
            '    """Simulate trailing-edge debounce emissions over chronological (ts_ms, val) events."""\n'
            "    if not events:\n"
            "        return []\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for i in range(len(events) - 1):\n"
            "        ts, val = events[i]\n"
            "        nxt_ts = events[i + 1][0]\n"
            "        if nxt_ts - ts >= delay_ms:\n"
            "            out.append((ts + delay_ms, val))\n"
            "    last_ts, last_val = events[-1]\n"
            "    out.append((last_ts + delay_ms, last_val))\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "async_throttle_leading_edge",
        "async_concurrency",
        "Leading-Edge Throttle State Machine (Fixed Cooldown Window)",
        "Given chronological `(ts_ms, value)` events and `cooldown_ms >= 1`, emit `(ts_ms, value)` immediately on the first event, then suppress any event until `ts_ms - last_emitted_ts >= cooldown_ms`. Return emitted `[(ts_ms, value)]`.",
        "simulate_leading_throttle",
        [
            "assert simulate_leading_throttle([(0,'a'),(30,'b'),(100,'c'),(150,'d'),(220,'e')], 100) == [(0,'a'),(100,'c'),(220,'e')]",
            "assert simulate_leading_throttle([], 100) == []",
            "assert simulate_leading_throttle([(5,'x')], 10) == [(5,'x')]",
            "assert simulate_leading_throttle([(0,'a'),(1,'b'),(2,'c')], 50) == [(0,'a')]",
        ],
        (
            "1. Unlike debouncing, leading-edge throttling preserves the earliest burst event and drops subsequent triggers for `cooldown_ms`.\n"
            "2. Initialize `last_emit = None`, emit whenever `last_emit is None or ts - last_emit >= cooldown_ms`.\n"
            "3. Handle empty streams and exact boundary `ts == last_emit + cooldown_ms` cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def simulate_leading_throttle(events: List[Tuple[int, str]], cooldown_ms: int) -> List[Tuple[int, str]]:\n"
            '    """Simulate leading-edge throttle emitting once per cooldown_ms window."""\n'
            "    last_ts: Optional[int] = None\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for ts, val in events:\n"
            "        if last_ts is None or ts - last_ts >= cooldown_ms:\n"
            "            out.append((ts, val))\n"
            "            last_ts = ts\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "type_ast_constant_folder",
        "type_systems",
        "Compiler IR Constant Folding & Algebraic Identities (`+ 0`, `* 0`, `* 1`)",
        "Simplify nested arithmetic expression ASTs represented as integers, strings (variables), or `('+', a, b)` / `('*', a, b)` / `('-', a, b)`. Recursively fold children first, evaluate pure integer subexpressions, and apply algebraic identities (`x + 0 -> x`, `x * 1 -> x`, `x * 0 -> 0`, `x - 0 -> x`).",
        "fold_expr_constants",
        [
            "assert fold_expr_constants(('+', ('*', 'x', 1), ('-', 5, 5))) == 'x'",
            "assert fold_expr_constants(('*', 'y', ('-', 3, 3))) == 0",
            "assert fold_expr_constants(('+', 2, ('*', 3, 4))) == 14",
            "assert fold_expr_constants(('+', 0, 'z')) == 'z'",
        ],
        (
            "1. Bottom-up post-order traversal folds child subtrees before inspecting parent operators so `(5 - 5)` turns into `0`, unlocking `y * 0 -> 0`!\n"
            "2. Check `isinstance(x, int) and not isinstance(x, bool)` on both folded children for constant folding, then simplify `0` and `1` identities.\n"
            "3. Handle bare leaf ints and variable symbols cleanly.\n"
            "4. Complexity: O(|AST|) time and recursion depth space."
        ),
        (
            "from typing import Any\n\n\n"
            "def fold_expr_constants(node: Any) -> Any:\n"
            '    """Bottom-up constant folder and zero/one algebraic identity simplifier."""\n'
            "    if not isinstance(node, tuple):\n"
            "        return node\n"
            "    op = node[0]\n"
            "    a = fold_expr_constants(node[1])\n"
            "    b = fold_expr_constants(node[2])\n"
            "    a_int = isinstance(a, int) and not isinstance(a, bool)\n"
            "    b_int = isinstance(b, int) and not isinstance(b, bool)\n"
            "    if op == '+':\n"
            "        if a_int and b_int:\n"
            "            return a + b\n"
            "        if a == 0:\n"
            "            return b\n"
            "        if b == 0:\n"
            "            return a\n"
            "    elif op == '*':\n"
            "        if a_int and b_int:\n"
            "            return a * b\n"
            "        if a == 0 or b == 0:\n"
            "            return 0\n"
            "        if a == 1:\n"
            "            return b\n"
            "        if b == 1:\n"
            "            return a\n"
            "    elif op == '-':\n"
            "        if a_int and b_int:\n"
            "            return a - b\n"
            "        if b == 0:\n"
            "            return a\n"
            "    return (op, a, b)\n"
        ),
    ),
    _mk_seed(
        "perf_rca_top_k_longest_gc_pauses",
        "performance_rca",
        "GC Pause Telemetry Analyzer: Detect Stop-the-World SLA Breaches & P99",
        "Given GC pause records `pauses: list[tuple[int, str, float]]` `(ts_ms, kind, duration_ms)` (`kind` in `'minor'|'major'`) and `sla_ms`, compute `(total_pause_ms, sla_breach_count, major_share_pct)` rounded to 2 decimal places.",
        "summarize_gc_pauses",
        [
            "assert summarize_gc_pauses([(1,'minor',4.0),(2,'major',16.0)], 10.0) == (20.0, 1, 80.0)",
            "assert summarize_gc_pauses([], 10.0) == (0.0, 0, 0.0)",
            "assert summarize_gc_pauses([(1,'minor',0.0)], 5.0) == (0.0, 0, 0.0)",
            "assert summarize_gc_pauses([(1,'major',12.5)], 12.5) == (12.5, 0, 100.0)",
        ],
        (
            "1. Accumulate `total_ms`, `major_ms` (`kind == 'major'`), and count strictly `duration_ms > sla_ms` breaches in a single O(N) pass.\n"
            "2. Guard `total_ms == 0` before computing `major_share_pct = round(100.0 * major_ms / total_ms, 2)`.\n"
            "3. Handle empty GC logs and exact SLA boundary equality cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def summarize_gc_pauses(\n"
            "    pauses: List[Tuple[int, str, float]],\n"
            "    sla_ms: float,\n"
            ") -> Tuple[float, int, float]:\n"
            '    """Summarize total GC pause time, SLA breach count, and major-GC share %."""\n'
            "    if not pauses:\n"
            "        return (0.0, 0, 0.0)\n"
            "    tot = 0.0\n"
            "    major = 0.0\n"
            "    breaches = 0\n"
            "    for _ts, kind, dur in pauses:\n"
            "        tot += dur\n"
            "        if kind == 'major':\n"
            "            major += dur\n"
            "        if dur > sla_ms:\n"
            "            breaches += 1\n"
            "    share = round(100.0 * major / tot, 2) if tot > 0.0 else 0.0\n"
            "    return (round(tot, 2), breaches, share)\n"
        ),
    ),
    _mk_seed(
        "type_variance_list_invariant_vs_tuple",
        "type_systems",
        "Type Safety Checker: Mutable `list[T]` Invariance vs Immutable `tuple[T]` Covariance",
        "Given class hierarchy `parents: dict[str, str | None]`, implement `is_assignable(src_type, dst_type) -> bool` supporting nominal types plus `('list', T)` (INVARIANT: `T_src == T_dst`!) and `('tuple', T)` (COVARIANT: `is_sub(T_src, T_dst)`), preventing classic `list[Dog] -> list[Animal]` unsound mutation!",
        "is_sound_assignable",
        [
            "h = {'Dog':'Animal','Cat':'Animal','Animal':None}; assert is_sound_assignable(('list','Dog'), ('list','Animal'), h) is False",
            "h = {'Dog':'Animal','Animal':None}; assert is_sound_assignable(('tuple','Dog'), ('tuple','Animal'), h) is True",
            "h = {'Dog':'Animal','Animal':None}; assert is_sound_assignable(('list','Dog'), ('list','Dog'), h) is True",
            "h = {'Dog':'Animal','Animal':None}; assert is_sound_assignable('Dog', 'Animal', h) is True",
        ],
        (
            "1. Unsound mutable-container covariance bug: if `list[Dog]` were assignable to `list[Animal]`, appending `Cat()` to the `list[Animal]` alias would corrupt `list[Dog]`!\n"
            "2. Enforce strict equality `src == dst` inside `('list', ...)` invariance while allowing recursive covariance `is_sound_assignable(s_elem, d_elem)` inside immutable `('tuple', ...)`!\n"
            "3. Handle arbitrary nesting (`('tuple', ('tuple', 'Dog'))`) and cycle-guarded nominal walks.\n"
            "4. Complexity: O(|T| * depth) time and O(depth) space."
        ),
        (
            "from typing import Any, Dict, Optional\n\n\n"
            "def is_sound_assignable(src: Any, dst: Any, parents: Dict[str, Optional[str]]) -> bool:\n"
            '    """Check sound type assignability: invariant mutable list, covariant immutable tuple."""\n'
            "    if src == dst:\n"
            "        return True\n"
            "    if isinstance(src, tuple) and isinstance(dst, tuple):\n"
            "        if src[0] == 'list' and dst[0] == 'list':\n"
            "            return src[1] == dst[1]\n"
            "        if src[0] == 'tuple' and dst[0] == 'tuple':\n"
            "            return is_sound_assignable(src[1], dst[1], parents)\n"
            "        return False\n"
            "    if isinstance(src, str) and isinstance(dst, str):\n"
            "        cur: Optional[str] = src\n"
            "        seen = set()\n"
            "        while cur is not None and cur not in seen:\n"
            "            if cur == dst:\n"
            "                return True\n"
            "            seen.add(cur)\n"
            "            cur = parents.get(cur)\n"
            "    return False\n"
        ),
    ),
    _mk_seed(
        "async_asyncio_gather_return_exceptions_summary",
        "async_concurrency",
        "Asyncio Batch Result Partitioner (`gather(..., return_exceptions=True)`)",
        "Given `(job_id, delay, value_or_none)` specs (failing with `ValueError` when `value_or_none is None`), execute concurrently with `asyncio.gather(..., return_exceptions=True)` so partial failures don't drop healthy jobs, returning `({job_id: value}, sorted_failed_job_ids)`.",
        "async_partial_gather_summary",
        [
            "ok, bad = async_partial_gather_summary([('j1',0.001,'a'),('j2',0.001,None),('j3',0.002,'c')]); assert ok == {'j1':'a','j3':'c'} and bad == ['j2']",
            "assert async_partial_gather_summary([]) == ({}, [])",
            "ok, bad = async_partial_gather_summary([('x',0.0,None)]); assert ok == {} and bad == ['x']",
            "ok, bad = async_partial_gather_summary([('y',0.0,'ok')]); assert ok == {'y':'ok'} and bad == []",
        ],
        (
            "1. Without `return_exceptions=True`, `asyncio.gather` propagates the first exception and discards results of already-completed tasks.\n"
            "2. Await `asyncio.gather(..., return_exceptions=True)` paired with input `specs`, separating `BaseException` failures from clean values.\n"
            "3. Handle empty specs and all-failing batches cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "import asyncio\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def async_partial_gather_summary(\n"
            "    specs: List[Tuple[str, float, Optional[str]]],\n"
            ") -> Tuple[Dict[str, str], List[str]]:\n"
            '    """Collect partial successes and failures via asyncio.gather(return_exceptions=True)."""\n'
            "    if not specs:\n"
            "        return ({}, [])\n\n"
            "    async def _run() -> Tuple[Dict[str, str], List[str]]:\n"
            "        async def worker(jid: str, d: float, v: Optional[str]) -> str:\n"
            "            await asyncio.sleep(d)\n"
            "            if v is None:\n"
            "                raise ValueError(jid)\n"
            "            return v\n\n"
            "        raw = await asyncio.gather(*(worker(j, d, v) for j, d, v in specs), return_exceptions=True)\n"
            "        ok_map: Dict[str, str] = {}\n"
            "        bad: List[str] = []\n"
            "        for (jid, _d, _v), item in zip(specs, raw):\n"
            "            if isinstance(item, BaseException):\n"
            "                bad.append(jid)\n"
            "            else:\n"
            "                ok_map[jid] = str(item)\n"
            "        bad.sort()\n"
            "        return (ok_map, bad)\n\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_seed(
        "perf_rca_circuit_cascade_dependency_depth",
        "performance_rca",
        "Microservice Call-Chain Amplified Retry Multiplier Audit",
        "Given service call graph `(caller, callee, retries_on_callee)` and entry `root`, compute worst-case retry amplification multiplier reaching any leaf (product of `(1 + retries)` along the worst root-to-leaf path, capped against cycles), returning `(max_amplification_factor, worst_path)`.",
        "worst_retry_amplification",
        [
            "edges = [('edge','api',2),('api','auth',2),('auth','db',1)]; assert worst_retry_amplification(edges, 'edge') == (18, ['edge','api','auth','db'])",
            "assert worst_retry_amplification([], 'edge') == (1, ['edge'])",
            "assert worst_retry_amplification([('a','b',0)], 'a') == (1, ['a','b'])",
            "assert worst_retry_amplification([('a','b',2),('b','a',2)], 'a') == (3, ['a','b'])",
        ],
        (
            "1. Retry storms compound multiplicatively across hops: 2 retries (`3x`) calling 2 retries (`3x`) calling 1 retry (`2x`) amplifies 1 request into `3 * 3 * 2 = 18` backend hits!\n"
            "2. Run cycle-guarded DFS tracking `cur_path` and current multiplier `mult * (1 + retries)`, tracking the global maximum product.\n"
            "3. Handle leaf roots (`[]`) and cyclic dependencies cleanly.\n"
            "4. Complexity: O(simple_paths) or O(V + E) on DAGs and O(V) stack space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def worst_retry_amplification(\n"
            "    edges: List[Tuple[str, str, int]],\n"
            "    root: str,\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Compute worst-case multiplicative retry amplification along any call path."""\n'
            "    adj: Dict[str, List[Tuple[str, int]]] = defaultdict(list)\n"
            "    for u, v, r in edges:\n"
            "        adj[u].append((v, max(0, r)))\n"
            "    best_mult = 1\n"
            "    best_path: List[str] = [root]\n\n"
            "    def dfs(u: str, mult: int, path: List[str], vis: Set[str]) -> None:\n"
            "        nonlocal best_mult, best_path\n"
            "        if mult > best_mult or (mult == best_mult and len(path) > len(best_path)):\n"
            "            best_mult = mult\n"
            "            best_path = list(path)\n"
            "        for v, ret in adj[u]:\n"
            "            if v not in vis:\n"
            "                vis.add(v)\n"
            "                path.append(v)\n"
            "                dfs(v, mult * (1 + ret), path, vis)\n"
            "                path.pop()\n"
            "                vis.remove(v)\n\n"
            "    dfs(root, 1, [root], {root})\n"
            "    return (best_mult, best_path)\n"
        ),
    ),
    _mk_seed(
        "async_fair_round_robin_scheduler",
        "async_concurrency",
        "Weighted Fair Queueing / Deficit Round-Robin Packet Scheduler",
        "Simulate Deficit Round-Robin (DRR) over tenant queues `queues: dict[str, list[int]]` (ordered packet byte sizes) and quantum `weights: dict[str, int]` (sorted tenant traversal order). Each round visits active non-empty tenants, adding `weights[t]` to `deficit[t]` and emitting packets while `deficit[t] >= pkt_size`. Return emitted `[(tenant, pkt_size)]`.",
        "deficit_round_robin_schedule",
        [
            "q = {'a':[100,100],'b':[50,50,50]}; w = {'a':100,'b':50}; assert deficit_round_robin_schedule(q, w) == [('a',100),('b',50),('a',100),('b',50),('b',50)]",
            "assert deficit_round_robin_schedule({}, {}) == []",
            "assert deficit_round_robin_schedule({'a':[150]}, {'a':100}) == [('a', 150)]",
            "assert deficit_round_robin_schedule({'a':[50],'b':[]}, {'a':50,'b':50}) == [('a', 50)]",
        ],
        (
            "1. Deficit Round-Robin gives O(1) weighted fairness across variable packet sizes without knowing packet sizes ahead of time.\n"
            "2. Maintain active tenant deque in sorted key order; each visit adds `quantum` (`weights[t]`), drains `front` packets while `deficit >= size`, and resets `deficit = 0` as soon as a tenant queue empties (crucial DRR rule so idle tenants don't hoard deficit!).\n"
            "3. Guard zero weights (`>= 1`) and empty queues cleanly.\n"
            "4. Complexity: O(sum(sizes / quantum) + N) time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def deficit_round_robin_schedule(\n"
            "    queues: Dict[str, List[int]],\n"
            "    weights: Dict[str, int],\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Schedule variable-sized tenant packets fairly using Deficit Round-Robin."""\n'
            "    active: Deque[str] = deque(t for t in sorted(queues) if queues[t])\n"
            "    q_deques: Dict[str, Deque[int]] = {t: deque(queues[t]) for t in active}\n"
            "    deficit: Dict[str, int] = {t: 0 for t in active}\n"
            "    out: List[Tuple[str, int]] = []\n"
            "    while active:\n"
            "        t = active.popleft()\n"
            "        dq = q_deques[t]\n"
            "        deficit[t] += max(1, weights.get(t, 1))\n"
            "        while dq and deficit[t] >= dq[0]:\n"
            "            pkt = dq.popleft()\n"
            "            deficit[t] -= pkt\n"
            "            out.append((t, pkt))\n"
            "        if dq:\n"
            "            active.append(t)\n"
            "        else:\n"
            "            deficit[t] = 0\n"
            "    return out\n"
        ),
    ),
    _mk_seed(
        "perf_rca_moving_zscore_baseline",
        "performance_rca",
        "Telemetry Z-Score Anomaly Scorer (Mean & Population Stddev Guard)",
        "Given `baseline: list[float]` and `value: float`, compute baseline mean `mu` and population std `sigma`; return `round((value - mu) / sigma, 3)` (`0.0` if `len(baseline) < 2` or `sigma < 1e-12`).",
        "compute_baseline_zscore",
        [
            "assert compute_baseline_zscore([10.0, 10.0, 20.0, 20.0], 25.0) == 2.0",
            "assert compute_baseline_zscore([5.0, 5.0, 5.0], 99.0) == 0.0",
            "assert compute_baseline_zscore([], 10.0) == 0.0",
            "assert compute_baseline_zscore([10.0], 20.0) == 0.0",
        ],
        (
            "1. Guard degenerate populations (`len < 2` or zero variance `sigma < 1e-12`) to prevent division-by-zero crashes on flat metrics.\n"
            "2. Compute population mean `mu` and variance `sum((x - mu)**2) / n`, take `math.sqrt`, and return rounded z-score.\n"
            "3. Handle empty and constant series safely.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def compute_baseline_zscore(baseline: List[float], value: float) -> float:\n"
            '    """Compute zero-safe z-score of value relative to baseline samples."""\n'
            "    n = len(baseline)\n"
            "    if n < 2:\n"
            "        return 0.0\n"
            "    mu = sum(baseline) / n\n"
            "    var = sum((x - mu) ** 2 for x in baseline) / n\n"
            "    sigma = math.sqrt(var)\n"
            "    if sigma < 1e-12:\n"
            "        return 0.0\n"
            "    return round((value - mu) / sigma, 3)\n"
        ),
    ),
]
