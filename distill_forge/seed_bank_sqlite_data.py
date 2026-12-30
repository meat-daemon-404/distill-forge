"""Curated SQLite3 window functions, recursive CTEs, EXPLAIN QUERY PLAN & data-engineering seeds (60 problems)."""

from __future__ import annotations

from typing import Any


def _mk_sqlite_seed(
    task_id: str,
    title: str,
    prompt: str,
    entrypoint: str,
    tests: list[str],
    reasoning: str,
    code: str,
    *,
    difficulty: str = "medium",
    tags: list[str] | None = None,
    ref_complexity: str = "O(N log N) SQL sort/window",
) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "category": "sqlite_data",
        "difficulty": difficulty,
        "title": title,
        "prompt": prompt,
        "entrypoint": entrypoint,
        "reference_complexity": ref_complexity,
        "tags": tags or ["sqlite3", "sql", "data-engineering"],
        "tests": tests,
        "reasoning": reasoning,
        "code": code,
    }


SQLITE_DATA_SEEDS: list[dict[str, Any]] = [
    _mk_sqlite_seed(
        "sql_top_n_per_dept_dense_rank",
        "SQLite Window Function: Top-K Distinct Salaries per Department",
        "Given `rows: list[tuple[str, str, int]]` of `(emp, dept, salary)` and `k >= 1`, load them into an in-memory SQLite table and return sorted `(dept, emp, salary)` rows whose department `DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) <= k`.",
        "top_k_salaries_per_dept",
        [
            "assert top_k_salaries_per_dept([('a','eng',100),('b','eng',120),('c','eng',120),('d','eng',90)], 1) == [('eng','b',120),('eng','c',120)]",
            "assert top_k_salaries_per_dept([('x','hr',50),('y','hr',40)], 2) == [('hr','x',50),('hr','y',40)]",
            "assert top_k_salaries_per_dept([], 3) == []",
            "assert top_k_salaries_per_dept([('a','eng',100)], 0) == []",
        ],
        (
            "1. Invariant: `DENSE_RANK()` assigns consecutive ranks without gaps on salary ties per `dept` partition, unlike `ROW_NUMBER()`.\n"
            "2. Load `(emp, dept, salary)` into an in-memory `sqlite3` table using parameterized `executemany`, evaluate a CTE with `DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC)`, and filter `rnk <= ?`.\n"
            "3. Handle edge cases such as empty input, tied top salaries, and `k <= 0` safely before querying.\n"
            "4. Complexity: O(N log N) time for partitioned sort and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def top_k_salaries_per_dept(rows: List[Tuple[str, str, int]], k: int) -> List[Tuple[str, str, int]]:\n"
            '    """Return (dept, emp, salary) for top-k distinct salaries per department using DENSE_RANK."""\n'
            "    if not rows or k <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE emp(name TEXT, dept TEXT, sal INTEGER)')\n"
            "    conn.executemany('INSERT INTO emp VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH ranked AS ('\n"
            "        '  SELECT dept, name, sal, DENSE_RANK() OVER (PARTITION BY dept ORDER BY sal DESC) AS r '\n"
            "        '  FROM emp'\n"
            "        ') SELECT dept, name, sal FROM ranked WHERE r <= ? ORDER BY dept, sal DESC, name'\n"
            "    )\n"
            "    res = conn.execute(q, (k,)).fetchall()\n"
            "    conn.close()\n"
            "    return [(str(d), str(n), int(s)) for d, n, s in res]\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_org_subtree",
        "SQLite Recursive CTE: Organization Subtree Headcount & Salary Sum",
        "Given `nodes: list[tuple[int, int | None, int]]` as `(emp_id, manager_id, salary)` and `root_id`, use a SQLite `WITH RECURSIVE` CTE to return `(headcount, total_salary)` across `root_id` and all direct/indirect reports.",
        "org_subtree_totals",
        [
            "assert org_subtree_totals([(1,None,100),(2,1,50),(3,1,60),(4,2,30),(5,99,200)], 1) == (4, 240)",
            "assert org_subtree_totals([(1,None,100),(2,1,50)], 2) == (1, 50)",
            "assert org_subtree_totals([(1,None,100)], 999) == (0, 0)",
            "assert org_subtree_totals([], 1) == (0, 0)",
        ],
        (
            "1. State transition: seed the recursive CTE anchor at `emp_id = ?`, then iteratively join direct reports where `e.manager_id = tree.emp_id`.\n"
            "2. Index `manager_id` so each recursive expansion probe runs in O(log N) rather than full table scan.\n"
            "3. Handle missing `root_id` or empty input with `COALESCE(SUM(salary), 0)` so SQL `NULL` collapses to `(0, 0)`.\n"
            "4. Complexity: O(N log N) time on tree nodes and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def org_subtree_totals(nodes: List[Tuple[int, Optional[int], int]], root_id: int) -> Tuple[int, int]:\n"
            '    """Compute (headcount, total_salary) under root_id via WITH RECURSIVE."""\n'
            "    if not nodes:\n"
            "        return (0, 0)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE org(id INTEGER PRIMARY KEY, mgr INTEGER, sal INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_org_mgr ON org(mgr)')\n"
            "    conn.executemany('INSERT INTO org VALUES (?, ?, ?)', nodes)\n"
            "    q = (\n"
            "        'WITH RECURSIVE sub(id, sal) AS ('\n"
            "        '  SELECT id, sal FROM org WHERE id = ? '\n"
            "        '  UNION ALL '\n"
            "        '  SELECT o.id, o.sal FROM org o JOIN sub s ON o.mgr = s.id'\n"
            "        ') SELECT COUNT(*), COALESCE(SUM(sal), 0) FROM sub'\n"
            "    )\n"
            "    cnt, tot = conn.execute(q, (root_id,)).fetchone()\n"
            "    conn.close()\n"
            "    return (int(cnt), int(tot))\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_lag_price_deltas",
        "SQLite Window LAG: Per-Ticker Session Price Delta",
        "Given `ticks: list[tuple[str, int, int]]` of `(ticker, ts, price)`, use SQLite `LAG(price) OVER (PARTITION BY ticker ORDER BY ts)` to return `(ticker, ts, delta_or_none)` sorted by `(ticker, ts)`.",
        "ticker_price_deltas",
        [
            "assert ticker_price_deltas([('A',2,15),('A',1,10),('B',1,50)]) == [('A',1,None),('A',2,5),('B',1,None)]",
            "assert ticker_price_deltas([('X',1,10),('X',2,10)]) == [('X',1,None),('X',2,0)]",
            "assert ticker_price_deltas([]) == []",
            "assert ticker_price_deltas([('Z',5,100),('Z',10,80),('Z',15,95)]) == [('Z',5,None),('Z',10,-20),('Z',15,15)]",
        ],
        (
            "1. Partition ticks by `ticker` and order chronologically by `ts` so `LAG(price, 1)` reads the exact preceding observation.\n"
            "2. Invariant: the earliest timestamp per ticker has no predecessor, so `price - LAG(...)` evaluates to `NULL` (`None` in Python).\n"
            "3. Handle empty streams, out-of-order input timestamps, and negative or zero deltas cleanly.\n"
            "4. Complexity: O(N log N) time for partitioned window sorting and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def ticker_price_deltas(ticks: List[Tuple[str, int, int]]) -> List[Tuple[str, int, Optional[int]]]:\n"
            '    """Compute per-ticker chronological price deltas via SQL LAG()."""\n'
            "    if not ticks:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ticks(sym TEXT, ts INTEGER, px INTEGER)')\n"
            "    conn.executemany('INSERT INTO ticks VALUES (?, ?, ?)', ticks)\n"
            "    q = (\n"
            "        'SELECT sym, ts, px - LAG(px) OVER (PARTITION BY sym ORDER BY ts) '\n"
            "        'FROM ticks ORDER BY sym, ts'\n"
            "    )\n"
            "    rows = conn.execute(q).fetchall()\n"
            "    conn.close()\n"
            "    return [(str(s), int(t), None if d is None else int(d)) for s, t, d in rows]\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_rolling_3day_sum_frame",
        "SQLite Window Frame: 3-Row Rolling Revenue Sum",
        "Given daily revenue pairs `days: list[tuple[int, int]]` `(day_idx, amount)`, use SQLite `SUM(amount) OVER (ORDER BY day_idx ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` to return `(day_idx, rolling_sum)` ordered by `day_idx`.",
        "rolling_3row_revenue",
        [
            "assert rolling_3row_revenue([(1,10),(2,20),(3,30),(4,40)]) == [(1,10),(2,30),(3,60),(4,90)]",
            "assert rolling_3row_revenue([(3,5),(1,2)]) == [(1,2),(3,7)]",
            "assert rolling_3row_revenue([]) == []",
            "assert rolling_3row_revenue([(5,100)]) == [(5,100)]",
        ],
        (
            "1. Specify `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` rather than default `RANGE` so exactly up to 3 physical sorted rows contribute regardless of day gaps.\n"
            "2. Insert unsorted `(day_idx, amount)` rows and let the ordered window scan compute cumulative prefixes for the first two boundary rows.\n"
            "3. Handle empty lists and single-row inputs deterministically.\n"
            "4. Complexity: O(N log N) time for sorting and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def rolling_3row_revenue(days: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Compute 3-row trailing revenue sum using SQLite window frame."""\n'
            "    if not days:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE rev(d INTEGER, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO rev VALUES (?, ?)', days)\n"
            "    q = (\n"
            "        'SELECT d, SUM(amt) OVER (ORDER BY d ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) '\n"
            "        'FROM rev ORDER BY d'\n"
            "    )\n"
            "    out = [(int(d), int(s)) for d, s in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_explain_query_plan_index_check",
        "SQLite EXPLAIN QUERY PLAN: Verify Covering Index Elimination of Table Scan",
        "Create an in-memory SQLite table `events(tenant TEXT, ts INTEGER, kind TEXT, payload TEXT)`, optionally create composite index `(tenant, ts, kind)`, run `EXPLAIN QUERY PLAN` for `SELECT kind FROM events WHERE tenant = ? AND ts >= ?`, and return `(uses_covering_index, plan_lines)`.",
        "verify_covering_index_plan",
        [
            "ok, lines = verify_covering_index_plan(True); assert ok is True and any('USING COVERING INDEX' in ln.upper() for ln in lines)",
            "ok, lines = verify_covering_index_plan(False); assert ok is False and any('SCAN' in ln.upper() for ln in lines)",
            "ok, _ = verify_covering_index_plan(True); assert isinstance(ok, bool)",
            "_, lines = verify_covering_index_plan(False); assert len(lines) >= 1",
        ],
        (
            "1. SQLite's query planner uses a covering index when every referenced column in `SELECT` and `WHERE` resides in the index B-tree, avoiding base-table heap lookups.\n"
            "2. Build index `(tenant, ts, kind)` conditionally so `tenant = ? AND ts >= ?` becomes an index range `SEARCH` and `kind` is served from the index payload.\n"
            "3. Inspect `EXPLAIN QUERY PLAN` detail rows for `'USING COVERING INDEX'`.\n"
            "4. Complexity: O(1) schema and query-plan inspection time and O(1) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def verify_covering_index_plan(enable_index: bool) -> Tuple[bool, List[str]]:\n"
            '    """Inspect EXPLAIN QUERY PLAN to verify covering-index optimization."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE events(tenant TEXT, ts INTEGER, kind TEXT, payload TEXT)')\n"
            "    if enable_index:\n"
            "        conn.execute('CREATE INDEX idx_ev_cov ON events(tenant, ts, kind)')\n"
            "    rows = conn.execute(\n"
            "        'EXPLAIN QUERY PLAN SELECT kind FROM events WHERE tenant = ? AND ts >= ?',\n"
            "        ('acme', 100),\n"
            "    ).fetchall()\n"
            "    conn.close()\n"
            "    lines = [str(r[-1]) for r in rows]\n"
            "    uses_cov = any('COVERING INDEX' in ln.upper() for ln in lines)\n"
            "    return (uses_cov, lines)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_gaps_and_islands_runs",
        "SQLite Gaps & Islands: Merge Consecutive Active Integer Days",
        "Given possibly unsorted duplicate integer active days `days: list[int]`, use SQLite `ROW_NUMBER()` subtraction (`day - rn`) to group consecutive runs into sorted `(start_day, end_day)` inclusive intervals.",
        "sql_consecutive_day_islands",
        [
            "assert sql_consecutive_day_islands([1,2,3,5,6,9,2]) == [(1,3),(5,6),(9,9)]",
            "assert sql_consecutive_day_islands([10]) == [(10,10)]",
            "assert sql_consecutive_day_islands([]) == []",
            "assert sql_consecutive_day_islands([-2,-1,0,2]) == [(-2,0),(2,2)]",
        ],
        (
            "1. Key invariant: after deduplicating `day` values, any contiguous streak increments both `day` and `ROW_NUMBER()` by 1 each step, so `day - ROW_NUMBER()` stays constant within each island!\n"
            "2. Deduplicate via `SELECT DISTINCT d`, assign `ROW_NUMBER() OVER (ORDER BY d)`, and aggregate `MIN(d), MAX(d)` grouped by `d - rn`.\n"
            "3. Handle negative days, duplicate timestamps, singletons, and empty input cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_consecutive_day_islands(days: List[int]) -> List[Tuple[int, int]]:\n"
            '    """Group consecutive integer days into (start, end) islands via SQLite ROW_NUMBER()."""\n'
            "    if not days:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE act(d INTEGER)')\n"
            "    conn.executemany('INSERT INTO act VALUES (?)', [(x,) for x in days])\n"
            "    q = (\n"
            "        'WITH uniq AS (SELECT DISTINCT d FROM act), '\n"
            "        'grp AS (SELECT d, d - ROW_NUMBER() OVER (ORDER BY d) AS island FROM uniq) '\n"
            "        'SELECT MIN(d), MAX(d) FROM grp GROUP BY island ORDER BY MIN(d)'\n"
            "    )\n"
            "    res = [(int(a), int(b)) for a, b in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return res\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_upsert_idempotent_inventory",
        "SQLite UPSERT ON CONFLICT: Idempotent Inventory Delta Merge",
        "Given `deltas: list[tuple[str, int]]` of `(sku, qty_delta)`, execute SQLite `INSERT INTO stock ... ON CONFLICT(sku) DO UPDATE SET qty = qty + excluded.qty` and return sorted `[(sku, final_qty)]` keeping only positive-qty SKUs if `drop_zero=True`.",
        "sql_upsert_inventory",
        [
            "assert sql_upsert_inventory([('a',5),('b',2),('a',-2),('b',-2)], True) == [('a',3)]",
            "assert sql_upsert_inventory([('a',5),('b',2),('b',-2)], False) == [('a',5),('b',0)]",
            "assert sql_upsert_inventory([], True) == []",
            "assert sql_upsert_inventory([('x',10),('x',5)], True) == [('x',15)]",
        ],
        (
            "1. Define `sku TEXT PRIMARY KEY` so `ON CONFLICT(sku) DO UPDATE SET qty = stock.qty + excluded.qty` atomically updates existing keys without read-modify-write races.\n"
            "2. Apply all `(sku, delta)` entries inside a single SQLite transaction, then optionally delete or filter `qty <= 0` when `drop_zero=True`.\n"
            "3. Handle empty updates and exact cancellation to zero gracefully.\n"
            "4. Complexity: O(N log U) time for `U` distinct SKUs and O(U) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_upsert_inventory(deltas: List[Tuple[str, int]], drop_zero: bool = True) -> List[Tuple[str, int]]:\n"
            '    """Accumulate SKU deltas atomically using SQLite ON CONFLICT DO UPDATE."""\n'
            "    if not deltas:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE stock(sku TEXT PRIMARY KEY, qty INTEGER NOT NULL)')\n"
            "    conn.executemany(\n"
            "        'INSERT INTO stock(sku, qty) VALUES (?, ?) ON CONFLICT(sku) DO UPDATE SET qty = stock.qty + excluded.qty',\n"
            "        deltas,\n"
            "    )\n"
            "    where = 'WHERE qty > 0 ' if drop_zero else ''\n"
            "    out = [(str(k), int(q)) for k, q in conn.execute(f'SELECT sku, qty FROM stock {where}ORDER BY sku').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_json_each_tag_frequency",
        "SQLite JSON1 `json_each`: Unnest Array Column & Count Tag Frequencies",
        "Given `docs: list[tuple[int, str]]` where each row is `(doc_id, json_tags_array)`, use SQLite `json_each(tags)` to count distinct documents per tag and return `[(-count, tag)]` sorted by `(-count, tag)` as `[(tag, count)]`.",
        "sql_json_tag_counts",
        [
            "assert sql_json_tag_counts([(1,'[\"py\",\"sql\",\"py\"]'),(2,'[\"sql\",\"go\"]')]) == [('sql',2),('go',1),('py',1)]",
            "assert sql_json_tag_counts([(1,'[]')]) == []",
            "assert sql_json_tag_counts([]) == []",
            "assert sql_json_tag_counts([(1,'[\"a\"]'),(2,'[\"a\"]'),(3,'[\"b\"]')]) == [('a',2),('b',1)]",
        ],
        (
            "1. Table-valued function `json_each(docs.tags)` expands each JSON array element into virtual rows `j.value`.\n"
            "2. Use `COUNT(DISTINCT docs.id)` so duplicate tags inside the same document array count only once per document!\n"
            "3. Order deterministically by `cnt DESC, tag ASC`, handling empty arrays and empty table inputs.\n"
            "4. Complexity: O(T log T) time for `T` unnested tag elements and O(T) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_json_tag_counts(docs: List[Tuple[int, str]]) -> List[Tuple[str, int]]:\n"
            '    """Count distinct document occurrences per JSON array tag using SQLite json_each."""\n'
            "    if not docs:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE docs(id INTEGER PRIMARY KEY, tags TEXT NOT NULL)')\n"
            "    conn.executemany('INSERT INTO docs VALUES (?, ?)', docs)\n"
            "    q = (\n"
            "        'SELECT j.value AS tag, COUNT(DISTINCT d.id) AS cnt '\n"
            "        'FROM docs d, json_each(d.tags) j '\n"
            "        'GROUP BY tag ORDER BY cnt DESC, tag ASC'\n"
            "    )\n"
            "    res = [(str(t), int(c)) for t, c in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return res\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_fts5_ranked_snippet_search",
        "SQLite FTS5 Virtual Table: BM25 Ranked Document Search",
        "Given `docs: list[tuple[str, str]]` of `(doc_id, body)` and an FTS5 `match_query`, load documents into an FTS5 virtual table and return matching `doc_id`s ordered by BM25 rank ascending (best match first, breaking ties by `doc_id`).",
        "sql_fts5_search",
        [
            "assert sql_fts5_search([('d1','sqlite fts5 full text search'),('d2','sqlite'), ('d3','unrelated text')], 'sqlite') in (['d2','d1'], ['d1','d2'])",
            "assert sql_fts5_search([('d1','async python queue'),('d2','sqlite window function')], 'window AND function') == ['d2']",
            "assert sql_fts5_search([], 'anything') == []",
            "assert sql_fts5_search([('d1','hello world')], '') == []",
        ],
        (
            "1. Virtual table `CREATE VIRTUAL TABLE doc_fts USING fts5(doc_id UNINDEXED, body)` indexes `body` with an inverted index while keeping `doc_id` unindexed.\n"
            "2. Query `WHERE doc_fts MATCH ? ORDER BY bm25(doc_fts), doc_id` returns exact FTS5 BM25-ranked results.\n"
            "3. Guard empty doc lists and blank `MATCH` strings (which raise `OperationalError` in FTS5).\n"
            "4. Complexity: O(N) indexing and O(M log M) query match ranking."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_fts5_search(docs: List[Tuple[str, str]], match_query: str) -> List[str]:\n"
            '    """Index documents in SQLite FTS5 and return doc_ids ordered by BM25 rank."""\n'
            "    if not docs or not match_query.strip():\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE VIRTUAL TABLE doc_fts USING fts5(doc_id UNINDEXED, body)')\n"
            "    conn.executemany('INSERT INTO doc_fts(doc_id, body) VALUES (?, ?)', docs)\n"
            "    q = 'SELECT doc_id FROM doc_fts WHERE doc_fts MATCH ? ORDER BY bm25(doc_fts), doc_id'\n"
            "    out = [str(r[0]) for r in conn.execute(q, (match_query,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_savepoint_partial_rollback",
        "SQLite Savepoints: Atomic Batch with Per-Item Rollback on Constraint Violation",
        "Create `accounts(id INTEGER PRIMARY KEY, balance INTEGER CHECK(balance >= 0))` seeded with `[(1, 100), (2, 20)]`. Process `transfers: list[tuple[int, int, int]]` `(src, dst, amt)` inside per-transfer `SAVEPOINT`s so any overdraft rolls back only that transfer without aborting valid earlier/later transfers. Return `(applied_count, balances_dict)`.",
        "sql_safe_batch_transfers",
        [
            "cnt, bal = sql_safe_batch_transfers([(1, 100), (2, 20)], [(1, 2, 30), (2, 1, 999), (1, 2, 10)]); assert cnt == 2 and bal == {1: 60, 2: 60}",
            "cnt, bal = sql_safe_batch_transfers([(1, 10)], [(1, 99, 5)]); assert cnt == 0 and bal == {1: 10}",
            "cnt, bal = sql_safe_batch_transfers([], []); assert cnt == 0 and bal == {}",
            "cnt, bal = sql_safe_batch_transfers([(1, 50), (2, 0)], [(1, 2, -5)]); assert cnt == 0 and bal == {1: 50, 2: 0}",
        ],
        (
            "1. Enforce non-negative balances natively at schema level via `CHECK(balance >= 0)`.\n"
            "2. Wrap each transfer `(src, dst, amt)` in `SAVEPOINT sp; ... RELEASE sp` after verifying `amt > 0` and both account updates hit `rowcount == 1`; on any `IntegrityError` or missing account, execute `ROLLBACK TO sp; RELEASE sp`.\n"
            "3. Invariant: failed transfers leave both `src` and `dst` untouched while keeping prior committed transfers intact.\n"
            "4. Complexity: O(A + T log A) time and O(A) space."
        ),
        (
            "import sqlite3\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def sql_safe_batch_transfers(\n"
            "    initial: List[Tuple[int, int]],\n"
            "    transfers: List[Tuple[int, int, int]],\n"
            ") -> Tuple[int, Dict[int, int]]:\n"
            '    """Execute transfers with SQLite SAVEPOINT rollback on CHECK or missing-row errors."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE acc(id INTEGER PRIMARY KEY, bal INTEGER NOT NULL CHECK(bal >= 0))')\n"
            "    conn.executemany('INSERT INTO acc VALUES (?, ?)', initial)\n"
            "    applied = 0\n"
            "    for src, dst, amt in transfers:\n"
            "        if amt <= 0 or src == dst:\n"
            "            continue\n"
            "        conn.execute('SAVEPOINT sp')\n"
            "        try:\n"
            "            c1 = conn.execute('UPDATE acc SET bal = bal - ? WHERE id = ?', (amt, src)).rowcount\n"
            "            c2 = conn.execute('UPDATE acc SET bal = bal + ? WHERE id = ?', (amt, dst)).rowcount\n"
            "            if c1 != 1 or c2 != 1:\n"
            "                conn.execute('ROLLBACK TO sp')\n"
            "            else:\n"
            "                applied += 1\n"
            "        except sqlite3.IntegrityError:\n"
            "            conn.execute('ROLLBACK TO sp')\n"
            "        conn.execute('RELEASE sp')\n"
            "    balances = {int(i): int(b) for i, b in conn.execute('SELECT id, bal FROM acc ORDER BY id').fetchall()}\n"
            "    conn.close()\n"
            "    return (applied, balances)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_sessionize_events_30min_gap",
        "SQLite Sessionization: Split User Activity into Sessions by Timeout Gap",
        "Given `events: list[tuple[str, int]]` `(user_id, ts_sec)` and `timeout_sec`, use SQLite `LAG` + cumulative `SUM` over session boundaries (`ts - prev_ts > timeout_sec`) to return sorted `(user_id, session_idx, start_ts, end_ts, event_count)`.",
        "sql_sessionize_events",
        [
            "assert sql_sessionize_events([('u1',0),('u1',100),('u1',500),('u1',550)], 300) == [('u1',1,0,100,2),('u1',2,500,550,2)]",
            "assert sql_sessionize_events([('u1',10),('u2',20)], 10) == [('u1',1,10,10,1),('u2',1,20,20,1)]",
            "assert sql_sessionize_events([], 60) == []",
            "assert sql_sessionize_events([('u1',10),('u1',20)], 10) == [('u1',1,10,20,2)]",
        ],
        (
            "1. Compute `prev_ts = LAG(ts) OVER (PARTITION BY uid ORDER BY ts)` and mark `is_new = CASE WHEN prev_ts IS NULL OR ts - prev_ts > ? THEN 1 ELSE 0 END`.\n"
            "2. A running `SUM(is_new) OVER (PARTITION BY uid ORDER BY ts ROWS UNBOUNDED PRECEDING)` assigns monotonically increasing 1-based `session_idx` per user!\n"
            "3. Aggregate `MIN(ts), MAX(ts), COUNT(*)` grouped by `(uid, session_idx)`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_sessionize_events(\n"
            "    events: List[Tuple[str, int]],\n"
            "    timeout_sec: int,\n"
            ") -> List[Tuple[str, int, int, int, int]]:\n"
            '    """Assign session IDs per user whenever idle gap exceeds timeout_sec."""\n'
            "    if not events:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ev(uid TEXT, ts INTEGER)')\n"
            "    conn.executemany('INSERT INTO ev VALUES (?, ?)', events)\n"
            "    q = (\n"
            "        'WITH lagged AS ('\n"
            "        '  SELECT uid, ts, CASE WHEN LAG(ts) OVER (PARTITION BY uid ORDER BY ts) IS NULL '\n"
            "        '    OR ts - LAG(ts) OVER (PARTITION BY uid ORDER BY ts) > ? THEN 1 ELSE 0 END AS brk '\n"
            "        '  FROM ev'\n"
            "        '), sess AS ('\n"
            "        '  SELECT uid, ts, SUM(brk) OVER (PARTITION BY uid ORDER BY ts ROWS UNBOUNDED PRECEDING) AS sid '\n"
            "        '  FROM lagged'\n"
            "        ') SELECT uid, sid, MIN(ts), MAX(ts), COUNT(*) FROM sess GROUP BY uid, sid ORDER BY uid, sid'\n"
            "    )\n"
            "    out = [(str(u), int(s), int(a), int(b), int(c)) for u, s, a, b, c in conn.execute(q, (timeout_sec,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_calendar_fill",
        "SQLite Recursive CTE: Dense Date-Range Series Generation with Left Join Zero-Fill",
        "Given sparse `(day_idx, count)` records and bounds `[start_day, end_day]`, use `WITH RECURSIVE` to generate every integer day in `[start_day, end_day]` and left-join daily counts (summing duplicate entries and defaulting missing days to `0`).",
        "sql_dense_day_series",
        [
            "assert sql_dense_day_series([(2,3),(2,2),(4,5)], 1, 5) == [(1,0),(2,5),(3,0),(4,5),(5,0)]",
            "assert sql_dense_day_series([], 3, 4) == [(3,0),(4,0)]",
            "assert sql_dense_day_series([(1,7)], 5, 3) == []",
            "assert sql_dense_day_series([(0,4)], 0, 0) == [(0,4)]",
        ],
        (
            "1. Pre-aggregate sparse events by `day_idx` (`SUM(cnt)`), while generating a contiguous spine `[start_day..end_day]` via `WITH RECURSIVE cal(d) AS (SELECT ? UNION ALL SELECT d + 1 FROM cal WHERE d < ?)`.\n"
            "2. Left-join the aggregated totals onto `cal` with `COALESCE(..., 0)`.\n"
            "3. Guard inverted bounds `start_day > end_day` upfront so recursion never triggers.\n"
            "4. Complexity: O(D + N log N) time for range length `D` and O(D + N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_dense_day_series(\n"
            "    records: List[Tuple[int, int]],\n"
            "    start_day: int,\n"
            "    end_day: int,\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Generate dense [start_day, end_day] daily counts via recursive CTE."""\n'
            "    if start_day > end_day:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE log(d INTEGER, c INTEGER)')\n"
            "    conn.executemany('INSERT INTO log VALUES (?, ?)', records)\n"
            "    q = (\n"
            "        'WITH RECURSIVE cal(d) AS ('\n"
            "        '  SELECT ? UNION ALL SELECT d + 1 FROM cal WHERE d < ?'\n"
            "        '), agg AS (SELECT d, SUM(c) AS tot FROM log GROUP BY d) '\n"
            "        'SELECT cal.d, COALESCE(agg.tot, 0) FROM cal LEFT JOIN agg ON cal.d = agg.d ORDER BY cal.d'\n"
            "    )\n"
            "    res = [(int(d), int(v)) for d, v in conn.execute(q, (start_day, end_day)).fetchall()]\n"
            "    conn.close()\n"
            "    return res\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_cohort_retention_matrix",
        "SQLite Cohort Retention: Day-0 Signup vs Active Offset Counts",
        "Given `(user_id, active_day)` pairs, derive each user's cohort `first_day = MIN(active_day)` via SQLite CTE, then return sorted `(cohort_day, day_offset, retained_users)` for `day_offset >= 0`.",
        "sql_cohort_retention",
        [
            "assert sql_cohort_retention([('u1',1),('u1',2),('u2',1),('u3',2)]) == [(1,0,2),(1,1,1),(2,0,1)]",
            "assert sql_cohort_retention([('u1',5),('u1',5)]) == [(5,0,1)]",
            "assert sql_cohort_retention([]) == []",
            "assert sql_cohort_retention([('a',0),('a',3),('b',0)]) == [(0,0,2),(0,3,1)]",
        ],
        (
            "1. Compute each user's acquisition cohort `MIN(day)` in a `cohort` CTE.\n"
            "2. Join distinct `(user_id, day)` activity pairs against `cohort`, calculate `offset = day - first_day`, and count `DISTINCT user_id` per `(first_day, offset)`.\n"
            "3. Deduplicating multiple pings on the same day guarantees `offset=0` equals cohort size.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_cohort_retention(events: List[Tuple[str, int]]) -> List[Tuple[int, int, int]]:\n"
            '    """Compute (cohort_day, day_offset, distinct_users) retention summary in SQLite."""\n'
            "    if not events:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE act(uid TEXT, d INTEGER)')\n"
            "    conn.executemany('INSERT INTO act VALUES (?, ?)', events)\n"
            "    q = (\n"
            "        'WITH coh AS (SELECT uid, MIN(d) AS cday FROM act GROUP BY uid) '\n"
            "        'SELECT c.cday, a.d - c.cday AS off, COUNT(DISTINCT a.uid) '\n"
            "        'FROM act a JOIN coh c ON a.uid = c.uid '\n"
            "        'GROUP BY c.cday, off ORDER BY c.cday, off'\n"
            "    )\n"
            "    res = [(int(c), int(o), int(n)) for c, o, n in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return res\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_fk_cascade_delete_audit",
        "SQLite Foreign Keys & Trigger Audit: Cascade Delete + Deletion Log",
        "Enable `PRAGMA foreign_keys = ON`, create `orders(id PRIMARY KEY)` and `items(id PRIMARY KEY, order_id REFERENCES orders(id) ON DELETE CASCADE)` plus an `AFTER DELETE ON items` trigger logging deleted item IDs. Delete `target_order_id` and return `(remaining_items_count, deleted_item_ids_sorted)`.",
        "sql_fk_cascade_with_audit",
        [
            "rem, dlog = sql_fk_cascade_with_audit([1,2], [(10,1),(11,1),(12,2)], 1); assert rem == 1 and dlog == [10, 11]",
            "rem, dlog = sql_fk_cascade_with_audit([1], [(10,1)], 99); assert rem == 1 and dlog == []",
            "rem, dlog = sql_fk_cascade_with_audit([], [], 1); assert rem == 0 and dlog == []",
            "rem, dlog = sql_fk_cascade_with_audit([5], [(1,5),(2,5)], 5); assert rem == 0 and dlog == [1, 2]",
        ],
        (
            "1. SQLite disables foreign-key enforcement by default per connection, so executing `PRAGMA foreign_keys = ON` is mandatory before DDL/DML.\n"
            "2. Attach an `AFTER DELETE ON items` trigger inserting `OLD.id` into `audit_log`; cascading deletes from `orders` fire child row triggers reliably.\n"
            "3. Handle missing order IDs and empty tables with zero side effects.\n"
            "4. Complexity: O(V + E) setup and O(log N + K) indexed cascade deletion."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_fk_cascade_with_audit(\n"
            "    order_ids: List[int],\n"
            "    items: List[Tuple[int, int]],\n"
            "    target_order_id: int,\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Demonstrate ON DELETE CASCADE + AFTER DELETE trigger audit in SQLite."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('PRAGMA foreign_keys = ON')\n"
            "    conn.execute('CREATE TABLE orders(id INTEGER PRIMARY KEY)')\n"
            "    conn.execute('CREATE TABLE items(id INTEGER PRIMARY KEY, oid INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE)')\n"
            "    conn.execute('CREATE TABLE audit(item_id INTEGER)')\n"
            "    conn.execute('CREATE TRIGGER trg_del AFTER DELETE ON items BEGIN INSERT INTO audit VALUES (OLD.id); END')\n"
            "    conn.executemany('INSERT INTO orders VALUES (?)', [(o,) for o in order_ids])\n"
            "    conn.executemany('INSERT INTO items VALUES (?, ?)', items)\n"
            "    conn.execute('DELETE FROM orders WHERE id = ?', (target_order_id,))\n"
            "    rem = int(conn.execute('SELECT COUNT(*) FROM items').fetchone()[0])\n"
            "    dlog = [int(r[0]) for r in conn.execute('SELECT item_id FROM audit ORDER BY item_id').fetchall()]\n"
            "    conn.close()\n"
            "    return (rem, dlog)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_scd2_point_in_time_lookup",
        "SQLite SCD Type-2: Point-in-Time Half-Open Interval Lookup",
        "Given versioned prices `(sku, valid_from, valid_to, price)` where `valid_to` may be `None` (active forever) representing `[valid_from, valid_to)`, and queries `(sku, ts)`, return `[price_or_none, ...]` using SQLite range joins.",
        "sql_scd2_lookup",
        [
            "rows = [('A',0,10,100),('A',10,None,120)]; assert sql_scd2_lookup(rows, [('A',0),('A',9),('A',10),('A',50),('B',5)]) == [100,100,120,120,None]",
            "assert sql_scd2_lookup([], [('A',1)]) == [None]",
            "assert sql_scd2_lookup([('A',5,10,50)], [('A',4),('A',10)]) == [None, None]",
            "assert sql_scd2_lookup([('X',0,None,7)], []) == []",
        ],
        (
            "1. Slowly Changing Dimension Type-2 models half-open intervals `[valid_from, valid_to)` so boundary timestamps match exactly one version.\n"
            "2. Index `(sku, valid_from)` and evaluate `q.ts >= p.vfrom AND (p.vto IS NULL OR q.ts < p.vto)`.\n"
            "3. Preserve query order via explicit `(qid, sku, ts)` rows and `LEFT JOIN` so unmatched queries return `None`.\n"
            "4. Complexity: O((N + Q) log N) time and O(N + Q) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_scd2_lookup(\n"
            "    versions: List[Tuple[str, int, Optional[int], int]],\n"
            "    queries: List[Tuple[str, int]],\n"
            ") -> List[Optional[int]]:\n"
            '    """Resolve point-in-time prices over half-open SCD2 validity intervals."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE hist(sku TEXT, vf INTEGER, vt INTEGER, px INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_hist ON hist(sku, vf)')\n"
            "    conn.execute('CREATE TABLE qry(qid INTEGER PRIMARY KEY, sku TEXT, ts INTEGER)')\n"
            "    conn.executemany('INSERT INTO hist VALUES (?, ?, ?, ?)', versions)\n"
            "    conn.executemany('INSERT INTO qry VALUES (?, ?, ?)', [(i, s, t) for i, (s, t) in enumerate(queries)])\n"
            "    q = (\n"
            "        'SELECT h.px FROM qry q '\n"
            "        'LEFT JOIN hist h ON h.sku = q.sku AND q.ts >= h.vf AND (h.vt IS NULL OR q.ts < h.vt) '\n"
            "        'ORDER BY q.qid'\n"
            "    )\n"
            "    res = [None if r[0] is None else int(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return res\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_dag_reachability",
        "SQLite Recursive CTE: Cycle-Safe Directed Graph Reachability",
        "Given directed edges `edges: list[tuple[int, int]]` (which may contain cycles) and `start_node`, use SQLite `WITH RECURSIVE` + `UNION` (distinct deduplication!) to return sorted reachable node IDs including `start_node`.",
        "sql_cycle_safe_reachability",
        [
            "assert sql_cycle_safe_reachability([(1,2),(2,3),(3,1),(3,4)], 1) == [1,2,3,4]",
            "assert sql_cycle_safe_reachability([(1,2),(3,4)], 3) == [3,4]",
            "assert sql_cycle_safe_reachability([], 7) == [7]",
            "assert sql_cycle_safe_reachability([(1,1)], 1) == [1]",
        ],
        (
            "1. Unlike `UNION ALL` (which loops forever on cycles), SQLite's `UNION` in `WITH RECURSIVE` maintains a visited set and halts as soon as no new nodes appear!\n"
            "2. Index `edges(u)` so recursive expansion traverses outgoing neighbors cleanly.\n"
            "3. Handle self-loops, disconnected components, and isolated `start_node` inputs.\n"
            "4. Complexity: O((V + E) log V) time and O(V + E) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_cycle_safe_reachability(edges: List[Tuple[int, int]], start_node: int) -> List[int]:\n"
            '    """Compute cycle-safe graph reachability in SQLite via UNION recursive CTE."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE e(u INTEGER, v INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_eu ON e(u)')\n"
            "    conn.executemany('INSERT INTO e VALUES (?, ?)', edges)\n"
            "    q = (\n"
            "        'WITH RECURSIVE reach(n) AS ('\n"
            "        '  SELECT ? '\n"
            "        '  UNION '\n"
            "        '  SELECT e.v FROM e JOIN reach r ON e.u = r.n'\n"
            "        ') SELECT n FROM reach ORDER BY n'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q, (start_node,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_percentile_ntile_quartiles",
        "SQLite Window NTILE(4): Partitioned Quartile Assignment",
        "Given `(group, item, score)` tuples, assign each row its 1-based quartile (`1..4`) within `group` ordered by `score ASC, item ASC` using SQLite `NTILE(4)`, returning sorted `(group, item, quartile)`.",
        "sql_assign_quartiles",
        [
            "assert sql_assign_quartiles([('g','a',10),('g','b',20),('g','c',30),('g','d',40)]) == [('g','a',1),('g','b',2),('g','c',3),('g','d',4)]",
            "assert sql_assign_quartiles([('g','a',1),('g','b',2)]) == [('g','a',1),('g','b',2)]",
            "assert sql_assign_quartiles([]) == []",
            "assert sql_assign_quartiles([('x','k',99),('y','m',10)]) == [('x','k',1),('y','m',1)]",
        ],
        (
            "1. `NTILE(4) OVER (PARTITION BY grp ORDER BY score ASC, item ASC)` divides each partition into up to 4 near-equal buckets.\n"
            "2. Including `item ASC` in the window `ORDER BY` guarantees deterministic bucket assignment on equal scores.\n"
            "3. Handle fewer than 4 items per group (buckets `1..N`) and empty input cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_assign_quartiles(rows: List[Tuple[str, str, int]]) -> List[Tuple[str, str, int]]:\n"
            '    """Assign per-group deterministic 1..4 quartiles using SQLite NTILE(4)."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE sc(grp TEXT, item TEXT, val INTEGER)')\n"
            "    conn.executemany('INSERT INTO sc VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'SELECT grp, item, NTILE(4) OVER (PARTITION BY grp ORDER BY val ASC, item ASC) '\n"
            "        'FROM sc ORDER BY grp, val, item'\n"
            "    )\n"
            "    res = [(str(g), str(i), int(qtile)) for g, i, qtile in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return res\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_dedup_latest_keep_newest",
        "SQLite Deduplication: Keep Latest Record per Natural Key via ROW_NUMBER",
        "Given `(key, updated_ts, seq_no, value)` event rows, keep only the newest row per `key` ordered by `(updated_ts DESC, seq_no DESC)` using `ROW_NUMBER()` and return sorted `[(key, value)]`.",
        "sql_dedup_latest_per_key",
        [
            "assert sql_dedup_latest_per_key([('k1',10,1,'old'),('k1',10,2,'new'),('k2',5,1,'only')]) == [('k1','new'),('k2','only')]",
            "assert sql_dedup_latest_per_key([('k1',20,1,'latest'),('k1',10,9,'stale')]) == [('k1','latest')]",
            "assert sql_dedup_latest_per_key([]) == []",
            "assert sql_dedup_latest_per_key([('a',1,1,'v1')]) == [('a','v1')]",
        ],
        (
            "1. Secondary tie-breaker `seq_no DESC` eliminates nondeterminism when two updates share the same timestamp.\n"
            "2. Materialize `ROW_NUMBER() OVER (PARTITION BY k ORDER BY ts DESC, seq DESC) AS rn` inside a CTE and retain `rn = 1`.\n"
            "3. Handle empty inputs and single-key histories cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_dedup_latest_per_key(rows: List[Tuple[str, int, int, str]]) -> List[Tuple[str, str]]:\n"
            '    """Keep only the latest version per key ordered by (ts DESC, seq DESC)."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE kv(k TEXT, ts INTEGER, seq INTEGER, v TEXT)')\n"
            "    conn.executemany('INSERT INTO kv VALUES (?, ?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH ranked AS ('\n"
            "        '  SELECT k, v, ROW_NUMBER() OVER (PARTITION BY k ORDER BY ts DESC, seq DESC) AS rn FROM kv'\n"
            "        ') SELECT k, v FROM ranked WHERE rn = 1 ORDER BY k'\n"
            "    )\n"
            "    out = [(str(k), str(v)) for k, v in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_partial_unique_active_index",
        "SQLite Partial Unique Index: Allow Multiple Archived Versions, One Active",
        "Create `deployments(service TEXT, env TEXT, version TEXT, is_active INTEGER)` with a partial unique index `ON deployments(service, env) WHERE is_active = 1`. Attempt to insert rows `(service, env, version, is_active)` in order, ignoring violations, and return sorted accepted `(service, env, version, is_active)`.",
        "sql_partial_unique_deployments",
        [
            "rows = [('api','prod','v1',0),('api','prod','v2',1),('api','prod','v3',1),('api','prod','v0',0)]; assert len(sql_partial_unique_deployments(rows)) == 3",
            "assert sql_partial_unique_deployments([('w','stg','v1',1),('w','prod','v1',1)]) == [('w','prod','v1',1),('w','stg','v1',1)]",
            "assert sql_partial_unique_deployments([]) == []",
            "assert sql_partial_unique_deployments([('a','p','v1',0),('a','p','v2',0)]) == [('a','p','v1',0),('a','p','v2',0)]",
        ],
        (
            "1. Partial unique index `CREATE UNIQUE INDEX ... WHERE is_active = 1` enforces at most one active deployment per `(service, env)` while allowing unlimited historical (`is_active = 0`) rows.\n"
            "2. Insert sequentially catching `sqlite3.IntegrityError` (or `INSERT OR IGNORE`) to reject conflicting active inserts.\n"
            "3. Return accepted rows sorted cleanly; handle empty input.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_partial_unique_deployments(rows: List[Tuple[str, str, str, int]]) -> List[Tuple[str, str, str, int]]:\n"
            '    """Enforce single active deployment per (service, env) via SQLite partial unique index."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE dep(svc TEXT, env TEXT, ver TEXT, active INTEGER)')\n"
            "    conn.execute('CREATE UNIQUE INDEX idx_one_active ON dep(svc, env) WHERE active = 1')\n"
            "    conn.executemany('INSERT OR IGNORE INTO dep VALUES (?, ?, ?, ?)', rows)\n"
            "    out = [(str(s), str(e), str(v), int(a)) for s, e, v, a in conn.execute('SELECT svc, env, ver, active FROM dep ORDER BY svc, env, ver').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_funnel_ordered_conversion",
        "SQLite Behavioral Funnel: Ordered 3-Step Signup -> Verify -> Purchase",
        "Given `(user_id, step_name, ts)` events, count distinct users who complete `'signup'`, `'verify'`, and `'purchase'` with strictly non-decreasing timestamps `t_signup <= t_verify <= t_purchase`. Return `(step1_users, step2_users, step3_users)`.",
        "sql_three_step_funnel",
        [
            "ev = [('u1','signup',1),('u1','verify',2),('u1','purchase',3),('u2','verify',1),('u2','signup',2),('u3','signup',1),('u3','verify',5)]; assert sql_three_step_funnel(ev) == (3, 2, 1)",
            "assert sql_three_step_funnel([('u1','purchase',10)]) == (0, 0, 0)",
            "assert sql_three_step_funnel([]) == (0, 0, 0)",
            "assert sql_three_step_funnel([('u1','signup',1),('u1','verify',1),('u1','purchase',1)]) == (1, 1, 1)",
        ],
        (
            "1. Sequential funnel invariant: step 2 counts only users with `t_verify >= first_signup_ts`, and step 3 counts only step-2 users with `t_purchase >= first_valid_verify_ts`.\n"
            "2. Chain three CTEs (`s1` min signup per user -> `s2` min verify `>= s1.t1` -> `s3` min purchase `>= s2.t2`).\n"
            "3. Handle inverted event orders, missing steps, equal timestamps, and empty logs.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_three_step_funnel(events: List[Tuple[str, str, int]]) -> Tuple[int, int, int]:\n"
            '    """Compute sequential 3-step funnel counts (signup -> verify -> purchase) in SQLite."""\n'
            "    if not events:\n"
            "        return (0, 0, 0)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE fev(uid TEXT, step TEXT, ts INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_fev ON fev(step, uid, ts)')\n"
            "    conn.executemany('INSERT INTO fev VALUES (?, ?, ?)', events)\n"
            "    q = (\n"
            "        \"WITH s1 AS (SELECT uid, MIN(ts) AS t1 FROM fev WHERE step='signup' GROUP BY uid), \"\n"
            "        \"s2 AS (SELECT s1.uid, MIN(e.ts) AS t2 FROM s1 JOIN fev e ON e.uid=s1.uid AND e.step='verify' AND e.ts >= s1.t1 GROUP BY s1.uid), \"\n"
            "        \"s3 AS (SELECT s2.uid FROM s2 JOIN fev e ON e.uid=s2.uid AND e.step='purchase' AND e.ts >= s2.t2 GROUP BY s2.uid) \"\n"
            "        'SELECT (SELECT COUNT(*) FROM s1), (SELECT COUNT(*) FROM s2), (SELECT COUNT(*) FROM s3)'\n"
            "    )\n"
            "    a, b, c = conn.execute(q).fetchone()\n"
            "    conn.close()\n"
            "    return (int(a), int(b), int(c))\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_pivot_conditional_agg",
        "SQLite Pivot Table: Quarterly Revenue Matrix via Conditional FILTER",
        "Given `(region, quarter, amount)` sales rows (`quarter` in `{'Q1','Q2','Q3','Q4'}`), use SQLite `SUM(amount) FILTER (WHERE quarter = ...)` to return sorted `[(region, q1, q2, q3, q4)]`.",
        "sql_pivot_quarterly_sales",
        [
            "assert sql_pivot_quarterly_sales([('EU','Q1',10),('EU','Q3',25),('EU','Q1',5),('US','Q4',40)]) == [('EU',15,0,25,0),('US',0,0,0,40)]",
            "assert sql_pivot_quarterly_sales([]) == []",
            "assert sql_pivot_quarterly_sales([('APAC','Q2',7)]) == [('APAC',0,7,0,0)]",
            "assert sql_pivot_quarterly_sales([('US','Q1',-5),('US','Q1',5)]) == [('US',0,0,0,0)]",
        ],
        (
            "1. SQLite supports standard SQL `SUM(amt) FILTER (WHERE qtr = 'Q1')` wrapped in `COALESCE(..., 0)` for dense zero-filled pivot columns.\n"
            "2. Group by `region` and sort alphabetically by `region`.\n"
            "3. Handle missing quarters, negative adjustments, and empty inputs cleanly.\n"
            "4. Complexity: O(N log R) time for `R` regions and O(R) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_pivot_quarterly_sales(rows: List[Tuple[str, str, int]]) -> List[Tuple[str, int, int, int, int]]:\n"
            '    """Pivot quarterly sales per region using SQLite FILTER (WHERE ...) clauses."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE sales(reg TEXT, qtr TEXT, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO sales VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        \"SELECT reg, \"\n"
            "        \"COALESCE(SUM(amt) FILTER (WHERE qtr='Q1'), 0), \"\n"
            "        \"COALESCE(SUM(amt) FILTER (WHERE qtr='Q2'), 0), \"\n"
            "        \"COALESCE(SUM(amt) FILTER (WHERE qtr='Q3'), 0), \"\n"
            "        \"COALESCE(SUM(amt) FILTER (WHERE qtr='Q4'), 0) \"\n"
            "        'FROM sales GROUP BY reg ORDER BY reg'\n"
            "    )\n"
            "    out = [(str(r), int(a), int(b), int(c), int(d)) for r, a, b, c, d in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_first_last_value_window",
        "SQLite FIRST_VALUE & LAST_VALUE: Session Entry and Exit Page per User",
        "Given `(user_id, ts, page)` pageviews, use `FIRST_VALUE` and `LAST_VALUE` with `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` to return sorted unique `[(user_id, entry_page, exit_page)]`.",
        "sql_user_entry_exit_pages",
        [
            "assert sql_user_entry_exit_pages([('u1',2,'/pricing'),('u1',1,'/'),('u1',3,'/docs'),('u2',5,'/blog')]) == [('u1','/','/docs'),('u2','/blog','/blog')]",
            "assert sql_user_entry_exit_pages([]) == []",
            "assert sql_user_entry_exit_pages([('a',1,'/x')]) == [('a','/x','/x')]",
            "assert sql_user_entry_exit_pages([('a',1,'/a'),('a',2,'/b')]) == [('a','/a','/b')]",
        ],
        (
            "1. Critical SQL trap: default window frame `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` makes `LAST_VALUE` return the current row instead of the partition's true final row!\n"
            "2. Explicitly set `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` inside both window specifications and project `SELECT DISTINCT` ordered by `uid`.\n"
            "3. Handle single-page visits and empty logs cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_user_entry_exit_pages(views: List[Tuple[str, int, str]]) -> List[Tuple[str, str, str]]:\n"
            '    """Compute entry and exit pages per user using explicit full-partition window frames."""\n'
            "    if not views:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE pv(uid TEXT, ts INTEGER, pg TEXT)')\n"
            "    conn.executemany('INSERT INTO pv VALUES (?, ?, ?)', views)\n"
            "    frame = 'OVER (PARTITION BY uid ORDER BY ts ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)'\n"
            "    q = f'SELECT DISTINCT uid, FIRST_VALUE(pg) {frame}, LAST_VALUE(pg) {frame} FROM pv ORDER BY uid'\n"
            "    out = [(str(u), str(a), str(b)) for u, a, b in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_generated_stored_column_filter",
        "SQLite Generated Columns: Indexed Normalized Domain Extraction",
        "Given email strings `emails: list[str]`, insert them into a SQLite table with `domain TEXT GENERATED ALWAYS AS (lower(substr(email, instr(email, '@') + 1))) STORED` indexed for lookup, and return sorted `(domain, count)`.",
        "sql_generated_email_domains",
        [
            "assert sql_generated_email_domains(['A@Example.COM','b@example.com','c@Foo.ORG']) == [('example.com',2),('foo.org',1)]",
            "assert sql_generated_email_domains(['bad_no_at','x@Y.io']) == [('y.io',1)]",
            "assert sql_generated_email_domains([]) == []",
            "assert sql_generated_email_domains(['u@a.b']) == [('a.b',1)]",
        ],
        (
            "1. SQLite stored generated columns (`GENERATED ALWAYS AS (...) STORED`) compute normalized expressions once on write and can be indexed natively.\n"
            "2. Filter malformed strings lacking `'@'` via `WHERE instr(email, '@') > 0` before grouping.\n"
            "3. Handle mixed-case domains, empty inputs, and malformed addresses cleanly.\n"
            "4. Complexity: O(N log D) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_generated_email_domains(emails: List[str]) -> List[Tuple[str, int]]:\n"
            '    """Count normalized email domains using a SQLite STORED generated column."""\n'
            "    if not emails:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute(\n"
            "        'CREATE TABLE users('\n"
            "        '  email TEXT NOT NULL, '\n"
            "        \"  dom TEXT GENERATED ALWAYS AS (CASE WHEN instr(email,'@')>0 THEN lower(substr(email, instr(email,'@')+1)) ELSE '' END) STORED\"\n"
            "        ')'\n"
            "    )\n"
            "    conn.execute('CREATE INDEX idx_dom ON users(dom)')\n"
            "    conn.executemany('INSERT INTO users(email) VALUES (?)', [(e,) for e in emails])\n"
            "    out = [(str(d), int(c)) for d, c in conn.execute(\"SELECT dom, COUNT(*) FROM users WHERE dom != '' GROUP BY dom ORDER BY dom\").fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_anti_join_missing_keys",
        "SQLite Anti-Join: Detect Orphan Foreign References via NOT EXISTS",
        "Given valid `parent_ids: list[int]` and `child_rows: list[tuple[int, int]]` `(child_id, parent_id)`, use SQLite `NOT EXISTS` anti-join to return sorted `child_id`s whose `parent_id` has no match in `parents`.",
        "sql_find_orphan_children",
        [
            "assert sql_find_orphan_children([1,2], [(10,1),(11,3),(12,2),(13,99)]) == [11, 13]",
            "assert sql_find_orphan_children([], [(1,1)]) == [1]",
            "assert sql_find_orphan_children([1], []) == []",
            "assert sql_find_orphan_children([1,2], [(5,1),(6,2)]) == []",
        ],
        (
            "1. Unlike `NOT IN (SELECT ...)`, which collapses to empty under SQL three-valued logic if any `NULL` exists, `NOT EXISTS` is always `NULL`-safe!\n"
            "2. Index `parents(id)` so each `NOT EXISTS` probe hits the primary B-tree in O(log P).\n"
            "3. Handle empty parents, empty children, and zero orphans cleanly.\n"
            "4. Complexity: O(P + C log P) time and O(P + C) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_find_orphan_children(parent_ids: List[int], child_rows: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Return sorted child IDs lacking a matching parent via NULL-safe NOT EXISTS."""\n'
            "    if not child_rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE parents(id INTEGER PRIMARY KEY)')\n"
            "    conn.execute('CREATE TABLE children(cid INTEGER, pid INTEGER)')\n"
            "    conn.executemany('INSERT OR IGNORE INTO parents VALUES (?)', [(p,) for p in parent_ids])\n"
            "    conn.executemany('INSERT INTO children VALUES (?, ?)', child_rows)\n"
            "    q = (\n"
            "        'SELECT c.cid FROM children c '\n"
            "        'WHERE NOT EXISTS (SELECT 1 FROM parents p WHERE p.id = c.pid) '\n"
            "        'ORDER BY c.cid'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_bom_explosion",
        "SQLite Recursive CTE: Multi-Level Bill-of-Materials Leaf Quantities",
        "Given BOM edges `bom: list[tuple[str, str, int]]` `(parent_part, child_part, qty_per_parent)` and `root_part`, multiply edge quantities recursively down to leaf raw materials (parts with no outgoing BOM edges) and return sorted `[(leaf_part, total_qty)]`.",
        "sql_bom_leaf_requirements",
        [
            "bom = [('bike','wheel',2),('bike','frame',1),('wheel','spoke',12),('wheel','rim',1)]; assert sql_bom_leaf_requirements(bom, 'bike') == [('frame',1),('rim',2),('spoke',24)]",
            "assert sql_bom_leaf_requirements([('a','b',3),('a','c',2),('b','c',4)], 'a') == [('c', 14)]",
            "assert sql_bom_leaf_requirements([], 'bolt') == [('bolt', 1)]",
            "assert sql_bom_leaf_requirements([('a','b',2)], 'unknown') == [('unknown', 1)]",
        ],
        (
            "1. State transition: seed CTE with `(root_part, 1)`, and at each step multiply `path.qty * bom.qty` for every child component.\n"
            "2. Filter the resulting exploded rows to leaf parts (`NOT EXISTS (SELECT 1 FROM bom WHERE parent = leaf)`), then `SUM(qty)` per leaf because shared subassemblies (like `'c'`) appear on multiple paths!\n"
            "3. Handle single-part raw items (`[]` BOM) cleanly.\n"
            "4. Complexity: O(E_paths log E) time and O(E_paths) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_bom_leaf_requirements(bom: List[Tuple[str, str, int]], root_part: str) -> List[Tuple[str, int]]:\n"
            '    """Explode multi-level BOM into aggregated leaf raw-material quantities via recursive CTE."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE bom(p TEXT, c TEXT, q INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_bom_p ON bom(p)')\n"
            "    conn.executemany('INSERT INTO bom VALUES (?, ?, ?)', bom)\n"
            "    query = (\n"
            "        'WITH RECURSIVE tree(part, qty) AS ('\n"
            "        '  SELECT ?, 1 '\n"
            "        '  UNION ALL '\n"
            "        '  SELECT b.c, t.qty * b.q FROM tree t JOIN bom b ON b.p = t.part'\n"
            "        ') SELECT part, SUM(qty) FROM tree '\n"
            "        'WHERE NOT EXISTS (SELECT 1 FROM bom b WHERE b.p = tree.part) '\n"
            "        'GROUP BY part ORDER BY part'\n"
            "    )\n"
            "    out = [(str(p), int(q)) for p, q in conn.execute(query, (root_part,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_cumulative_share_pct",
        "SQLite Window Ratio: Cumulative Revenue Share Percentage",
        "Given `(item, revenue)` pairs (`revenue >= 0`), aggregate per item and use `SUM(item_rev) OVER (ORDER BY item_rev DESC, item ASC)` divided by `SUM(item_rev) OVER ()` to return `[(item, round(cum_pct, 2))]` ordered descending by revenue.",
        "sql_pareto_cumulative_pct",
        [
            "assert sql_pareto_cumulative_pct([('a',50),('b',30),('c',20)]) == [('a',50.0),('b',80.0),('c',100.0)]",
            "assert sql_pareto_cumulative_pct([('a',25),('a',25),('b',50)]) == [('a',50.0),('b',100.0)]",
            "assert sql_pareto_cumulative_pct([]) == []",
            "assert sql_pareto_cumulative_pct([('x',0)]) == [('x',0.0)]",
        ],
        (
            "1. Aggregate duplicate items first in a `totals` CTE (`SUM(rev)` per item).\n"
            "2. Compute running cumulative sum with explicit `ROWS UNBOUNDED PRECEDING` and grand total with `OVER ()`, guarding division by zero when total revenue is 0.\n"
            "3. Handle ties deterministically via `ORDER BY tot DESC, item ASC`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_pareto_cumulative_pct(rows: List[Tuple[str, int]]) -> List[Tuple[str, float]]:\n"
            '    """Compute Pareto cumulative revenue share (%) per item in SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE rev(item TEXT, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO rev VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH agg AS (SELECT item, SUM(amt) AS tot FROM rev GROUP BY item) '\n"
            "        'SELECT item, CASE WHEN SUM(tot) OVER () = 0 THEN 0.0 '\n"
            "        '  ELSE ROUND(100.0 * SUM(tot) OVER (ORDER BY tot DESC, item ASC ROWS UNBOUNDED PRECEDING) / SUM(tot) OVER (), 2) END '\n"
            "        'FROM agg ORDER BY tot DESC, item ASC'\n"
            "    )\n"
            "    out = [(str(i), float(p)) for i, p in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_json_extract_nested_filter",
        "SQLite JSON1 `json_extract`: Filter & Aggregate Nested Event Payloads",
        "Given JSON event strings `payloads: list[str]` containing `{\"env\": ..., \"meta\": {\"latency_ms\": int, \"ok\": bool}}`, load into SQLite and compute per-`env` `(env, ok_count, avg_latency_rounded_2)` for all rows with `latency_ms >= 0`.",
        "sql_json_env_metrics",
        [
            "p = ['{\"env\":\"prod\",\"meta\":{\"latency_ms\":10,\"ok\":true}}', '{\"env\":\"prod\",\"meta\":{\"latency_ms\":20,\"ok\":false}}', '{\"env\":\"dev\",\"meta\":{\"latency_ms\":5,\"ok\":true}}']; assert sql_json_env_metrics(p) == [('dev',1,5.0),('prod',1,15.0)]",
            "assert sql_json_env_metrics([]) == []",
            "assert sql_json_env_metrics(['{\"env\":\"prod\",\"meta\":{\"latency_ms\":-1,\"ok\":true}}']) == []",
            "assert sql_json_env_metrics(['{\"env\":\"qa\",\"meta\":{\"latency_ms\":0,\"ok\":false}}']) == [('qa',0,0.0)]",
        ],
        (
            "1. Extract typed scalar attributes directly inside SQLite via `json_extract(doc, '$.env')` and `json_extract(doc, '$.meta.latency_ms')`.\n"
            "2. Filter invalid negative latencies (`>= 0`) and aggregate `SUM(CASE WHEN ok THEN 1 ELSE 0 END)` alongside `ROUND(AVG(lat), 2)`.\n"
            "3. Handle empty batches and zero-ok environments cleanly.\n"
            "4. Complexity: O(N log E) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_json_env_metrics(payloads: List[str]) -> List[Tuple[str, int, float]]:\n"
            '    """Aggregate nested JSON telemetry payloads in SQLite using json_extract."""\n'
            "    if not payloads:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE raw(doc TEXT NOT NULL)')\n"
            "    conn.executemany('INSERT INTO raw VALUES (?)', [(p,) for p in payloads])\n"
            "    q = (\n"
            "        'WITH parsed AS ('\n"
            "        \"  SELECT json_extract(doc, '$.env') AS env, \"\n"
            "        \"         json_extract(doc, '$.meta.latency_ms') AS lat, \"\n"
            "        \"         json_extract(doc, '$.meta.ok') AS ok \"\n"
            "        '  FROM raw'\n"
            "        ') SELECT env, SUM(CASE WHEN ok = 1 THEN 1 ELSE 0 END), ROUND(AVG(lat), 2) '\n"
            "        'FROM parsed WHERE env IS NOT NULL AND lat >= 0 GROUP BY env ORDER BY env'\n"
            "    )\n"
            "    out = [(str(e), int(ok), float(avg)) for e, ok, avg in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_strict_table_type_enforcement",
        "SQLite STRICT Tables: Reject Type Mismatches at Storage Layer",
        "Create a SQLite `STRICT` table `metrics(id INT PRIMARY KEY, name TEXT, score REAL)`, attempt to insert mixed valid/invalid candidate tuples `[(id, name, score), ...]`, count rejected `IntegrityError` rows, and return `(accepted_count, rejected_count)`.",
        "sql_strict_insert_filter",
        [
            "assert sql_strict_insert_filter([(1,'ok',9.5),('bad_int','x',1.0),(2,'good',8)]) == (2, 1)",
            "assert sql_strict_insert_filter([(1,'a',1.0),(1,'dup_pk',2.0)]) == (1, 1)",
            "assert sql_strict_insert_filter([]) == (0, 0)",
            "assert sql_strict_insert_filter([(1,'a','not_float')]) == (0, 1)",
        ],
        (
            "1. Traditional SQLite tables use dynamic type affinity, silently storing strings inside `INTEGER` columns; adding `STRICT` enforces rigid runtime type checks!\n"
            "2. Attempt individual inserts and catch `sqlite3.IntegrityError` (both type violations and PK collisions in `STRICT` mode raise `IntegrityError`).\n"
            "3. Handle empty inputs and coerceable integers into `REAL` cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def sql_strict_insert_filter(rows: List[Tuple[Any, Any, Any]]) -> Tuple[int, int]:\n"
            '    """Count accepted vs rejected inserts against a SQLite STRICT schema."""\n'
            "    if not rows:\n"
            "        return (0, 0)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE metrics(id INT PRIMARY KEY, name TEXT NOT NULL, score REAL NOT NULL) STRICT')\n"
            "    ok = 0\n"
            "    bad = 0\n"
            "    for row in rows:\n"
            "        try:\n"
            "            conn.execute('INSERT INTO metrics VALUES (?, ?, ?)', row)\n"
            "            ok += 1\n"
            "        except sqlite3.IntegrityError:\n"
            "            bad += 1\n"
            "    conn.close()\n"
            "    return (ok, bad)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_keyset_pagination_stable",
        "SQLite Keyset (Seek) Pagination: Deterministic O(log N) Cursor Scan",
        "Given `(item_id, score)` rows and a cursor `(last_score, last_id)` (`None` for page 1) plus `limit >= 1`, implement descending-score ascending-id keyset pagination (`(score < last_score) OR (score = last_score AND item_id > last_id)`) without `OFFSET`.",
        "sql_keyset_page",
        [
            "items = [(1,100),(2,100),(3,90),(4,80)]; assert sql_keyset_page(items, None, 2) == [(1,100),(2,100)]",
            "items = [(1,100),(2,100),(3,90),(4,80)]; assert sql_keyset_page(items, (100, 1), 2) == [(2,100),(3,90)]",
            "items = [(1,100),(2,100)]; assert sql_keyset_page(items, (100, 2), 5) == []",
            "assert sql_keyset_page([], None, 3) == []",
        ],
        (
            "1. Unlike `OFFSET N`, which scans and discards `N` rows and drifts under concurrent inserts, keyset pagination uses an indexed row-value predicate to jump directly to the resume point.\n"
            "2. Index `(score DESC, id ASC)` and filter `(score < ?) OR (score = ? AND id > ?)` when `cursor` is provided.\n"
            "3. Guard `limit <= 0` and empty tables cleanly.\n"
            "4. Complexity: O(N log N) setup and O(log N + K) cursor seek."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_keyset_page(\n"
            "    items: List[Tuple[int, int]],\n"
            "    cursor: Optional[Tuple[int, int]],\n"
            "    limit: int,\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Perform deterministic keyset seek pagination ordered by (score DESC, id ASC)."""\n'
            "    if not items or limit <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE board(id INTEGER PRIMARY KEY, score INTEGER NOT NULL)')\n"
            "    conn.execute('CREATE INDEX idx_board_seek ON board(score DESC, id ASC)')\n"
            "    conn.executemany('INSERT INTO board VALUES (?, ?)', items)\n"
            "    if cursor is None:\n"
            "        q = 'SELECT id, score FROM board ORDER BY score DESC, id ASC LIMIT ?'\n"
            "        rows = conn.execute(q, (limit,)).fetchall()\n"
            "    else:\n"
            "        last_score, last_id = cursor\n"
            "        q = (\n"
            "            'SELECT id, score FROM board '\n"
            "            'WHERE (score < ?) OR (score = ? AND id > ?) '\n"
            "            'ORDER BY score DESC, id ASC LIMIT ?'\n"
            "        )\n"
            "        rows = conn.execute(q, (last_score, last_score, last_id, limit)).fetchall()\n"
            "    conn.close()\n"
            "    return [(int(i), int(s)) for i, s in rows]\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_lead_next_event_duration",
        "SQLite Window LEAD: State Duration Between Transitions",
        "Given `(entity_id, ts, state)` state-change events, use `LEAD(ts) OVER (PARTITION BY entity_id ORDER BY ts)` to compute total time spent in each `state` across closed transitions (ignoring the open trailing state), returning sorted `[(state, total_duration)]`.",
        "sql_state_durations",
        [
            "ev = [('s1',0,'init'),('s1',10,'run'),('s1',35,'done'),('s2',5,'run'),('s2',15,'init')]; assert sql_state_durations(ev) == [('init',10),('run',35)]",
            "assert sql_state_durations([('s1',0,'only')]) == []",
            "assert sql_state_durations([]) == []",
            "assert sql_state_durations([('s1',10,'a'),('s1',10,'b')]) == [('a', 0)]",
        ],
        (
            "1. Compute `next_ts = LEAD(ts) OVER (PARTITION BY eid ORDER BY ts)` so each transition's dwell duration equals `next_ts - ts`.\n"
            "2. Filter `WHERE next_ts IS NOT NULL` to drop the unbounded final state, then `SUM(next_ts - ts)` grouped by `state`.\n"
            "3. Handle single-event entities (no closed duration) and zero-duration back-to-back transitions.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_state_durations(events: List[Tuple[str, int, str]]) -> List[Tuple[str, int]]:\n"
            '    """Aggregate closed dwell durations per state using SQLite LEAD()."""\n'
            "    if not events:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE st(eid TEXT, ts INTEGER, state TEXT)')\n"
            "    conn.executemany('INSERT INTO st VALUES (?, ?, ?)', events)\n"
            "    q = (\n"
            "        'WITH spans AS ('\n"
            "        '  SELECT state, LEAD(ts) OVER (PARTITION BY eid ORDER BY ts) - ts AS dur FROM st'\n"
            "        ') SELECT state, SUM(dur) FROM spans WHERE dur IS NOT NULL GROUP BY state ORDER BY state'\n"
            "    )\n"
            "    out = [(str(s), int(d)) for s, d in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_interval_overlap_join",
        "SQLite Interval Join: Find Overlapping Calendar Bookings",
        "Given closed-open bookings `bookings: list[tuple[int, int, int]]` `(booking_id, start, end)` (`start < end`), execute a SQLite self-join to return all sorted overlapping pairs `[(id1, id2)]` with `id1 < id2`.",
        "sql_overlapping_booking_pairs",
        [
            "assert sql_overlapping_booking_pairs([(1,0,10),(2,5,15),(3,10,20)]) == [(1,2),(2,3)]",
            "assert sql_overlapping_booking_pairs([(1,0,5),(2,5,10)]) == []",
            "assert sql_overlapping_booking_pairs([]) == []",
            "assert sql_overlapping_booking_pairs([(3,2,8),(1,1,9),(2,4,6)]) == [(1,2),(1,3),(2,3)]",
        ],
        (
            "1. Two half-open intervals `[a1, b1)` and `[a2, b2)` overlap iff `a1 < b2 AND a2 < b1`.\n"
            "2. Enforcing `x.id < y.id` in the self-join prevents both self-matches and symmetric `(j, i)` duplicates.\n"
            "3. Handle touching endpoints `[0, 5)` and `[5, 10)` (non-overlapping) and empty inputs.\n"
            "4. Complexity: O(N^2) worst-case join time and O(N) table space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_overlapping_booking_pairs(bookings: List[Tuple[int, int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Return sorted (id1, id2) pairs of overlapping half-open bookings via SQLite self-join."""\n'
            "    if len(bookings) < 2:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE bk(id INTEGER PRIMARY KEY, s INTEGER, e INTEGER)')\n"
            "    conn.executemany('INSERT INTO bk VALUES (?, ?, ?)', bookings)\n"
            "    q = (\n"
            "        'SELECT a.id, b.id FROM bk a JOIN bk b '\n"
            "        'ON a.id < b.id AND a.s < b.e AND b.s < a.e '\n"
            "        'ORDER BY a.id, b.id'\n"
            "    )\n"
            "    out = [(int(x), int(y)) for x, y in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_streak_longest_consecutive_wins",
        "SQLite Window Streak: Longest Winning Streak Length per Player",
        "Given `(player, match_no, won_bool)` results, identify consecutive `won=1` runs per player via `ROW_NUMBER()` difference over won vs all matches, and return sorted `[(player, max_win_streak)]` (including `0` for players with zero wins).",
        "sql_max_win_streaks",
        [
            "rows = [('p1',1,True),('p1',2,True),('p1',3,False),('p1',4,True),('p2',1,False)]; assert sql_max_win_streaks(rows) == [('p1',2),('p2',0)]",
            "assert sql_max_win_streaks([('a',1,True),('a',2,True),('a',3,True)]) == [('a',3)]",
            "assert sql_max_win_streaks([]) == []",
            "assert sql_max_win_streaks([('a',1,False)]) == [('a',0)]",
        ],
        (
            "1. Rank all matches per player (`rn_all`), and rank only winning matches (`rn_win`). Because consecutive wins advance both counters by 1, `rn_all - rn_win` stays constant across each win streak!\n"
            "2. Left-join distinct players against streak lengths with `COALESCE(MAX(len), 0)` so winless players still report `0`.\n"
            "3. Handle empty inputs and all-loss histories cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_max_win_streaks(results: List[Tuple[str, int, bool]]) -> List[Tuple[str, int]]:\n"
            '    """Compute maximum consecutive winning streak per player in SQLite."""\n'
            "    if not results:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE res(p TEXT, m INTEGER, w INTEGER)')\n"
            "    conn.executemany('INSERT INTO res VALUES (?, ?, ?)', [(p, m, 1 if w else 0) for p, m, w in results])\n"
            "    q = (\n"
            "        'WITH players AS (SELECT DISTINCT p FROM res), '\n"
            "        'numbered AS (SELECT p, m, w, ROW_NUMBER() OVER (PARTITION BY p ORDER BY m) AS rn FROM res), '\n"
            "        'wins AS (SELECT p, rn - ROW_NUMBER() OVER (PARTITION BY p ORDER BY m) AS grp FROM numbered WHERE w = 1), '\n"
            "        'streaks AS (SELECT p, COUNT(*) AS len FROM wins GROUP BY p, grp) '\n"
            "        'SELECT pl.p, COALESCE(MAX(s.len), 0) FROM players pl LEFT JOIN streaks s ON pl.p = s.p GROUP BY pl.p ORDER BY pl.p'\n"
            "    )\n"
            "    out = [(str(p), int(k)) for p, k in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_anti_merge_diff_tables",
        "SQLite Relational Diff: Detect Inserted, Deleted, and Modified Rows",
        "Given `old_rows: list[tuple[int, str]]` and `new_rows: list[tuple[int, str]]` `(pk, val)`, run a SQLite relational diff returning `(added_ids, removed_ids, changed_ids)` each sorted ascending.",
        "sql_diff_snapshots",
        [
            "assert sql_diff_snapshots([(1,'a'),(2,'b'),(3,'c')], [(2,'b'),(3,'c2'),(4,'d')]) == ([4], [1], [3])",
            "assert sql_diff_snapshots([(1,'x')], [(1,'x')]) == ([], [], [])",
            "assert sql_diff_snapshots([], [(1,'a')]) == ([1], [], [])",
            "assert sql_diff_snapshots([(1,'a')], []) == ([], [1], [])",
        ],
        (
            "1. Store `old_tbl(id PRIMARY KEY, v)` and `new_tbl(id PRIMARY KEY, v)` with B-tree primary keys.\n"
            "2. Added IDs are `new_tbl` rows with `NOT EXISTS` in `old_tbl`; removed IDs are symmetric; changed IDs are inner joins where `o.v != n.v` (`IS NOT`).\n"
            "3. Handle empty before/after snapshots and identical tables cleanly.\n"
            "4. Complexity: O((N + M) log(N + M)) time and O(N + M) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_diff_snapshots(\n"
            "    old_rows: List[Tuple[int, str]],\n"
            "    new_rows: List[Tuple[int, str]],\n"
            ") -> Tuple[List[int], List[int], List[int]]:\n"
            '    """Return sorted (added, removed, changed) primary keys between two SQLite snapshots."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE old_t(id INTEGER PRIMARY KEY, v TEXT)')\n"
            "    conn.execute('CREATE TABLE new_t(id INTEGER PRIMARY KEY, v TEXT)')\n"
            "    conn.executemany('INSERT INTO old_t VALUES (?, ?)', old_rows)\n"
            "    conn.executemany('INSERT INTO new_t VALUES (?, ?)', new_rows)\n"
            "    added = [int(r[0]) for r in conn.execute('SELECT n.id FROM new_t n WHERE NOT EXISTS (SELECT 1 FROM old_t o WHERE o.id = n.id) ORDER BY n.id').fetchall()]\n"
            "    removed = [int(r[0]) for r in conn.execute('SELECT o.id FROM old_t o WHERE NOT EXISTS (SELECT 1 FROM new_t n WHERE n.id = o.id) ORDER BY o.id').fetchall()]\n"
            "    changed = [int(r[0]) for r in conn.execute('SELECT o.id FROM old_t o JOIN new_t n ON o.id = n.id WHERE o.v IS NOT n.v ORDER BY o.id').fetchall()]\n"
            "    conn.close()\n"
            "    return (added, removed, changed)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_median_per_group_cnt",
        "SQLite Exact Group Median via Window Count & Row Ordering",
        "Given `(group, val)` integer rows, use SQLite `ROW_NUMBER()` and `COUNT() OVER (PARTITION BY group)` to compute the exact float median `(val[(n-1)//2] + val[n//2]) / 2.0` per group, returning sorted `[(group, median)]`.",
        "sql_group_medians",
        [
            "assert sql_group_medians([('a',10),('a',30),('a',20),('b',4),('b',6)]) == [('a',20.0),('b',5.0)]",
            "assert sql_group_medians([('x',7)]) == [('x',7.0)]",
            "assert sql_group_medians([]) == []",
            "assert sql_group_medians([('g',1),('g',1),('g',10),('g',10)]) == [('g',5.5)]",
        ],
        (
            "1. Assign `rn = ROW_NUMBER() OVER (PARTITION BY grp ORDER BY val)` and `cnt = COUNT(*) OVER (PARTITION BY grp)` inside a CTE.\n"
            "2. Filter rows matching the middle positions `rn IN ((cnt + 1) / 2, (cnt + 2) / 2)` (integer division in SQLite!). For odd `cnt`, both bounds select the single middle element; for even `cnt`, `AVG(val)` averages the two middle elements.\n"
            "3. Handle singletons, duplicate values, and empty tables cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_group_medians(rows: List[Tuple[str, int]]) -> List[Tuple[str, float]]:\n"
            '    """Compute exact per-group median in SQLite using ROW_NUMBER and COUNT windows."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE num(grp TEXT, val INTEGER)')\n"
            "    conn.executemany('INSERT INTO num VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH ord AS ('\n"
            "        '  SELECT grp, val, ROW_NUMBER() OVER (PARTITION BY grp ORDER BY val) AS rn, '\n"
            "        '         COUNT(*) OVER (PARTITION BY grp) AS cnt FROM num'\n"
            "        ') SELECT grp, AVG(val * 1.0) FROM ord '\n"
            "        'WHERE rn IN ((cnt + 1) / 2, (cnt + 2) / 2) GROUP BY grp ORDER BY grp'\n"
            "    )\n"
            "    out = [(str(g), float(m)) for g, m in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_moving_avg_range_between",
        "SQLite Window RANGE BETWEEN: Time-Windowed Mean Over Epoch Seconds",
        "Given `(ts_sec, value)` measurements (possibly multiple entries at the same timestamp), compute for each distinct/row timestamp `ts` the average over all measurements in `[ts - window_sec, ts]` using SQLite `RANGE BETWEEN ? PRECEDING AND CURRENT ROW`.",
        "sql_time_range_avg",
        [
            "assert sql_time_range_avg([(0,10),(5,20),(15,30)], 5) == [(0,10.0),(5,15.0),(15,30.0)]",
            "assert sql_time_range_avg([(1,10),(1,20)], 0) == [(1,15.0),(1,15.0)]",
            "assert sql_time_range_avg([], 10) == []",
            "assert sql_time_range_avg([(10,100),(12,200),(15,300)], 5) == [(10,100.0),(12,150.0),(15,200.0)]",
        ],
        (
            "1. Unlike `ROWS`, SQLite's `RANGE BETWEEN W PRECEDING AND CURRENT ROW` operates over numeric `ORDER BY ts` value offsets rather than physical row counts!\n"
            "2. Even duplicate timestamps in `[ts - W, ts]` are grouped accurately into the sliding value window.\n"
            "3. Guard negative `window_sec` and empty measurement lists cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_time_range_avg(points: List[Tuple[int, int]], window_sec: int) -> List[Tuple[int, float]]:\n"
            '    """Compute sliding time-interval mean using SQLite RANGE BETWEEN."""\n'
            "    if not points:\n"
            "        return []\n"
            "    w = max(0, int(window_sec))\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE pts(ts INTEGER, val REAL)')\n"
            "    conn.executemany('INSERT INTO pts VALUES (?, ?)', points)\n"
            "    q = f'SELECT ts, ROUND(AVG(val) OVER (ORDER BY ts RANGE BETWEEN {w} PRECEDING AND CURRENT ROW), 4) FROM pts ORDER BY ts'\n"
            "    out = [(int(t), float(a)) for t, a in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_transitive_closure",
        "SQLite Recursive CTE: Shortest Hop Count in Unweighted Directed Graph",
        "Given directed edges `edges: list[tuple[int, int]]`, `src`, and `dst`, use `WITH RECURSIVE` tracking `(node, dist)` with `MIN(dist)` (capped against `max_hops`) to return the shortest hop distance `src -> dst` or `-1` if unreachable.",
        "sql_shortest_hop_distance",
        [
            "assert sql_shortest_hop_distance([(1,2),(2,3),(3,4),(1,4)], 1, 4, 10) == 1",
            "assert sql_shortest_hop_distance([(1,2),(2,3),(3,1)], 1, 3, 10) == 2",
            "assert sql_shortest_hop_distance([(1,2)], 1, 9, 5) == -1",
            "assert sql_shortest_hop_distance([], 5, 5, 5) == 0",
        ],
        (
            "1. Bounded recursive BFS expands `(src, 0)` hop-by-hop up to `dist < max_hops` while preventing infinite cycling.\n"
            "2. Index `edges(u)` for O(log E) neighbor lookups and take `MIN(dist)` where `node = dst`.\n"
            "3. Handle `src == dst` (`0` hops), cyclic graphs, and unreachable destinations (`-1`).\n"
            "4. Complexity: O(max_hops * E log V) worst-case and O(V) distinct hop states."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_shortest_hop_distance(\n"
            "    edges: List[Tuple[int, int]],\n"
            "    src: int,\n"
            "    dst: int,\n"
            "    max_hops: int = 20,\n"
            ") -> int:\n"
            '    """Compute bounded shortest unweighted hop distance in SQLite via recursive CTE."""\n'
            "    if src == dst:\n"
            "        return 0\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE g(u INTEGER, v INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_gu ON g(u)')\n"
            "    conn.executemany('INSERT INTO g VALUES (?, ?)', edges)\n"
            "    q = (\n"
            "        'WITH RECURSIVE bfs(n, d) AS ('\n"
            "        '  SELECT ?, 0 '\n"
            "        '  UNION '\n"
            "        '  SELECT g.v, b.d + 1 FROM bfs b JOIN g ON g.u = b.n WHERE b.d < ?'\n"
            "        ') SELECT MIN(d) FROM bfs WHERE n = ?'\n"
            "    )\n"
            "    row = conn.execute(q, (src, max_hops, dst)).fetchone()\n"
            "    conn.close()\n"
            "    return -1 if row[0] is None else int(row[0])\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_json_patch_merge_update",
        "SQLite JSON1 `json_patch`: RFC-7396 Partial Configuration Merge",
        "Given base config JSON objects `rows: list[tuple[str, str]]` `(env, base_json)` and `patch_json: str`, update each row with `json_patch(cfg, ?)` inside SQLite and return sorted `(env, merged_dict)` using `json.loads`.",
        "sql_apply_json_patch",
        [
            "res = sql_apply_json_patch([('prod','{\"a\":1,\"b\":2}')], '{\"b\":9,\"c\":3}'); assert res == [('prod', {'a':1,'b':9,'c':3})]",
            "res = sql_apply_json_patch([('dev','{\"a\":1,\"drop\":true}')], '{\"drop\":null}'); assert res == [('dev', {'a':1})]",
            "assert sql_apply_json_patch([], '{}') == []",
            "res = sql_apply_json_patch([('x','{\"n\":{\"k\":1}}')], '{\"n\":{\"k\":2}}'); assert res == [('x', {'n':{'k':2}})]",
        ],
        (
            "1. SQLite's built-in `json_patch(target, patch)` implements RFC-7396 JSON Merge Patch directly in C: keys set to `null` are deleted, nested objects merge recursively, and scalars overwrite.\n"
            "2. Apply `UPDATE cfgs SET doc = json_patch(doc, ?)` inside a transaction and read back deterministic sorted results.\n"
            "3. Handle empty table inputs cleanly.\n"
            "4. Complexity: O(N * L) time for `N` configs of size `L` and O(N * L) space."
        ),
        (
            "import json\n"
            "import sqlite3\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def sql_apply_json_patch(rows: List[Tuple[str, str]], patch_json: str) -> List[Tuple[str, Dict[str, Any]]]:\n"
            '    """Apply RFC-7396 JSON Merge Patch across config rows using SQLite json_patch()."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE cfgs(env TEXT PRIMARY KEY, doc TEXT NOT NULL)')\n"
            "    conn.executemany('INSERT INTO cfgs VALUES (?, ?)', rows)\n"
            "    conn.execute('UPDATE cfgs SET doc = json_patch(doc, ?)', (patch_json,))\n"
            "    out = [(str(e), json.loads(d)) for e, d in conn.execute('SELECT env, doc FROM cfgs ORDER BY env').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_top_percent_cutoff_percent_rank",
        "SQLite PERCENT_RANK: Filter Top Quartile Outliers Without Magic Thresholds",
        "Given `(sample_id, latency_ms)` observations, compute `PERCENT_RANK() OVER (ORDER BY latency_ms DESC)` in SQLite and return sorted `sample_id`s whose `latency_ms` falls within the slowest top `pct` fraction (`percent_rank <= pct`).",
        "sql_slowest_percentile_ids",
        [
            "rows = [(1,10),(2,20),(3,30),(4,40),(5,100)]; assert sql_slowest_percentile_ids(rows, 0.25) == [4, 5]",
            "assert sql_slowest_percentile_ids([(1,50)], 0.1) == [1]",
            "assert sql_slowest_percentile_ids([], 0.5) == []",
            "assert sql_slowest_percentile_ids([(1,10),(2,20)], -0.1) == []",
        ],
        (
            "1. `PERCENT_RANK()` computes `(rank - 1) / (N - 1)` in `[0.0, 1.0]` (defaulting to `0.0` when `N == 1`).\n"
            "2. Ordering `latency_ms DESC` places the slowest outliers at `0.0` so filtering `pr <= pct` captures the exact tail slice.\n"
            "3. Guard negative `pct`, singleton populations, and empty datasets.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_slowest_percentile_ids(rows: List[Tuple[int, int]], pct: float) -> List[int]:\n"
            '    """Return sorted sample_ids within top slowest pct fraction via PERCENT_RANK()."""\n'
            "    if not rows or pct < 0.0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE lat(id INTEGER, ms INTEGER)')\n"
            "    conn.executemany('INSERT INTO lat VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH r AS (SELECT id, PERCENT_RANK() OVER (ORDER BY ms DESC) AS pr FROM lat) '\n"
            "        'SELECT id FROM r WHERE pr <= ? + 1e-9 ORDER BY id'\n"
            "    )\n"
            "    out = [int(x[0]) for x in conn.execute(q, (pct,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_conditional_running_balance_overdraft",
        "SQLite Running Balance & First Overdraft Timestamp Detection",
        "Given account ledger entries `(tx_id, ts, amount)` (`amount` signed) and starting `opening_balance`, use SQLite `SUM(amount) OVER (ORDER BY ts, tx_id ROWS UNBOUNDED PRECEDING)` to return `(final_balance, first_overdraft_ts_or_none)`.",
        "sql_detect_first_overdraft",
        [
            "assert sql_detect_first_overdraft(100, [(1,1,-40),(2,2,-70),(3,3,50)]) == (40, 2)",
            "assert sql_detect_first_overdraft(100, [(1,1,-50),(2,2,20)]) == (70, None)",
            "assert sql_detect_first_overdraft(0, []) == (0, None)",
            "assert sql_detect_first_overdraft(10, [(1,5,-10),(2,6,-1)]) == (-1, 6)",
        ],
        (
            "1. Compute running ledger balance at every row using `opening + SUM(amt) OVER (ORDER BY ts, tx_id ROWS UNBOUNDED PRECEDING)`.\n"
            "2. Query `MIN(ts)` where `running_bal < 0` to detect the earliest overdraft instant, while tracking the final chronological row for `final_balance`.\n"
            "3. Handle empty ledgers and exact-zero balances (not an overdraft).\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_detect_first_overdraft(\n"
            "    opening_balance: int,\n"
            "    txs: List[Tuple[int, int, int]],\n"
            ") -> Tuple[int, Optional[int]]:\n"
            '    """Compute final ledger balance and earliest overdraft timestamp in SQLite."""\n'
            "    if not txs:\n"
            "        return (opening_balance, None)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE led(id INTEGER, ts INTEGER, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO led VALUES (?, ?, ?)', txs)\n"
            "    q = (\n"
            "        'WITH run AS ('\n"
            "        '  SELECT ts, ? + SUM(amt) OVER (ORDER BY ts, id ROWS UNBOUNDED PRECEDING) AS bal FROM led'\n"
            "        ') SELECT (SELECT bal FROM run ORDER BY ts DESC LIMIT 1), '\n"
            "        '        (SELECT MIN(ts) FROM run WHERE bal < 0)'\n"
            "    )\n"
            "    final_bal, od_ts = conn.execute(q, (opening_balance,)).fetchone()\n"
            "    conn.close()\n"
            "    return (int(final_bal), None if od_ts is None else int(od_ts))\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_count_sliding_or_agg_having",
        "SQLite HAVING Filter: Identify Accounts Accessing >= K Distinct Scopes",
        "Given access logs `(actor, scope)` and threshold `k >= 1`, return sorted `[(actor, distinct_scope_count)]` for every actor who accessed at least `k` distinct scopes.",
        "sql_actors_with_k_scopes",
        [
            "logs = [('a','r'),('a','r'),('a','w'),('b','r')]; assert sql_actors_with_k_scopes(logs, 2) == [('a', 2)]",
            "assert sql_actors_with_k_scopes([('a','x'),('b','y')], 1) == [('a',1),('b',1)]",
            "assert sql_actors_with_k_scopes([], 1) == []",
            "assert sql_actors_with_k_scopes([('a','x')], 2) == []",
        ],
        (
            "1. Group log rows by `actor` and count `COUNT(DISTINCT scope)` so repeated accesses to the same scope are collapsed.\n"
            "2. Filter groups with `HAVING COUNT(DISTINCT scope) >= ?` and order by `actor`.\n"
            "3. Handle empty logs and thresholds exceeding all distinct scopes.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_actors_with_k_scopes(logs: List[Tuple[str, str]], k: int) -> List[Tuple[str, int]]:\n"
            '    """Find actors touching at least k distinct scopes via GROUP BY ... HAVING."""\n'
            "    if not logs or k <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE acc(actor TEXT, scope TEXT)')\n"
            "    conn.executemany('INSERT INTO acc VALUES (?, ?)', logs)\n"
            "    q = 'SELECT actor, COUNT(DISTINCT scope) AS c FROM acc GROUP BY actor HAVING c >= ? ORDER BY actor'\n"
            "    out = [(str(a), int(c)) for a, c in conn.execute(q, (k,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_cross_join_matrix_coverage",
        "SQLite CROSS JOIN Matrix: Detect Missing Metric Cells Across (Env, Region)",
        "Given `envs: list[str]`, `regions: list[str]`, and reported `(env, region)` pairs, use a SQLite `CROSS JOIN` + `LEFT JOIN ... WHERE IS NULL` to return sorted missing `[(env, region)]` combinations.",
        "sql_missing_env_region_cells",
        [
            "assert sql_missing_env_region_cells(['dev','prod'], ['us','eu'], [('dev','us'),('prod','eu')]) == [('dev','eu'),('prod','us')]",
            "assert sql_missing_env_region_cells(['a'], ['x'], [('a','x')]) == []",
            "assert sql_missing_env_region_cells([], ['x'], []) == []",
            "assert sql_missing_env_region_cells(['a','b'], ['x'], []) == [('a','x'),('b','x')]",
        ],
        (
            "1. Compute the full expected Cartesian product `envs CROSS JOIN regions` directly in SQL.\n"
            "2. Left-join observed `(env, region)` metrics and keep only unmatched rows (`obs.env IS NULL`).\n"
            "3. Handle empty dimension lists and 100%-covered matrices cleanly.\n"
            "4. Complexity: O(|E| * |R| + M log(|E|*|R|)) time and O(|E| * |R|) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_missing_env_region_cells(\n"
            "    envs: List[str],\n"
            "    regions: List[str],\n"
            "    observed: List[Tuple[str, str]],\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Detect missing (env, region) combinations via SQLite CROSS JOIN."""\n'
            "    if not envs or not regions:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE envs(e TEXT PRIMARY KEY)')\n"
            "    conn.execute('CREATE TABLE regs(r TEXT PRIMARY KEY)')\n"
            "    conn.execute('CREATE TABLE obs(e TEXT, r TEXT)')\n"
            "    conn.executemany('INSERT OR IGNORE INTO envs VALUES (?)', [(e,) for e in envs])\n"
            "    conn.executemany('INSERT OR IGNORE INTO regs VALUES (?)', [(r,) for r in regions])\n"
            "    conn.executemany('INSERT INTO obs VALUES (?, ?)', observed)\n"
            "    q = (\n"
            "        'SELECT envs.e, regs.r FROM envs CROSS JOIN regs '\n"
            "        'WHERE NOT EXISTS (SELECT 1 FROM obs WHERE obs.e = envs.e AND obs.r = regs.r) '\n"
            "        'ORDER BY envs.e, regs.r'\n"
            "    )\n"
            "    out = [(str(e), str(r)) for e, r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_parameterized_like_escape",
        "SQLite Safe Prefix Search: Escaping LIKE Wildcards (`%`, `_`, `\\`)",
        "Given `items: list[str]` and an untrusted literal `prefix: str` (which may contain `%` or `_`), perform a SQLite `LIKE ? ESCAPE '\\'` prefix search matching ONLY strings literally starting with `prefix`, sorted ascending.",
        "sql_safe_literal_prefix_search",
        [
            "assert sql_safe_literal_prefix_search(['100%_off','1000_off','100%_sale'], '100%_') == ['100%_off','100%_sale']",
            "assert sql_safe_literal_prefix_search(['a_b','axb'], 'a_b') == ['a_b']",
            "assert sql_safe_literal_prefix_search(['abc','abd'], '') == ['abc','abd']",
            "assert sql_safe_literal_prefix_search([], 'x') == []",
        ],
        (
            "1. Parameterizing a SQL `LIKE ?` query prevents SQL injection, yet `%` and `_` in user input still act as wildcards unless explicitly escaped!\n"
            "2. Escape `\\`, `%`, and `_` in `prefix`, append `'%'`, and query `WHERE val LIKE ? ESCAPE '\\'`.\n"
            "3. Set `PRAGMA case_sensitive_like = ON` so ASCII case is preserved accurately.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List\n\n\n"
            "def sql_safe_literal_prefix_search(items: List[str], prefix: str) -> List[str]:\n"
            '    """Match literal prefixes safely in SQLite LIKE by escaping %, _, and backslash."""\n'
            "    if not items:\n"
            "        return []\n"
            "    escaped = prefix.replace('\\\\', '\\\\\\\\').replace('%', '\\\\%').replace('_', '\\\\_') + '%'\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('PRAGMA case_sensitive_like = ON')\n"
            "    conn.execute('CREATE TABLE t(val TEXT)')\n"
            "    conn.executemany('INSERT INTO t VALUES (?)', [(s,) for s in items])\n"
            "    out = [str(r[0]) for r in conn.execute(\"SELECT val FROM t WHERE val LIKE ? ESCAPE '\\\\' ORDER BY val\", (escaped,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_nth_value_rank",
        "SQLite Window NTH_VALUE: Second-Fastest Time per Track",
        "Given `(track, runner, ms)` race times, use `NTH_VALUE(runner, 2) OVER (PARTITION BY track ORDER BY ms ASC, runner ASC ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)` to return sorted `[(track, runner_up_or_none)]`.",
        "sql_track_runner_up",
        [
            "assert sql_track_runner_up([('t1','b',20),('t1','a',10),('t1','c',30),('t2','solo',5)]) == [('t1','b'),('t2',None)]",
            "assert sql_track_runner_up([]) == []",
            "assert sql_track_runner_up([('t1','a',10),('t1','b',10)]) == [('t1','b')]",
            "assert sql_track_runner_up([('x','z',50),('x','y',40)]) == [('x','z')]",
        ],
        (
            "1. Specify the full partition frame `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` so `NTH_VALUE(..., 2)` never returns `NULL` on row 1.\n"
            "2. Ties on time break deterministically by `runner ASC`.\n"
            "3. Single-runner tracks yield `None` cleanly via `SELECT DISTINCT`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_track_runner_up(times: List[Tuple[str, str, int]]) -> List[Tuple[str, Optional[str]]]:\n"
            '    """Return second-fastest runner per track via SQLite NTH_VALUE."""\n'
            "    if not times:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE race(trk TEXT, run TEXT, ms INTEGER)')\n"
            "    conn.executemany('INSERT INTO race VALUES (?, ?, ?)', times)\n"
            "    frame = 'OVER (PARTITION BY trk ORDER BY ms ASC, run ASC ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)'\n"
            "    q = f'SELECT DISTINCT trk, NTH_VALUE(run, 2) {frame} FROM race ORDER BY trk'\n"
            "    out = [(str(t), None if r is None else str(r)) for t, r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_returning_clause_batch_ids",
        "SQLite INSERT ... RETURNING: Capture Auto-Assigned Primary Keys",
        "Insert `titles: list[str]` into `tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT)` using `RETURNING id, title` (skipping blank titles) and return `[(id, title)]` in insertion order.",
        "sql_insert_returning_ids",
        [
            "assert sql_insert_returning_ids(['alpha', '', 'beta']) == [(1, 'alpha'), (2, 'beta')]",
            "assert sql_insert_returning_ids([]) == []",
            "assert sql_insert_returning_ids(['   ']) == []",
            "assert sql_insert_returning_ids(['one']) == [(1, 'one')]",
        ],
        (
            "1. SQLite 3.35+ supports `INSERT INTO ... VALUES (?) RETURNING id, title`, eliminating extra `last_insert_rowid()` round-trips.\n"
            "2. Filter whitespace-only titles before executing the parameterized `INSERT ... RETURNING` statement.\n"
            "3. Handle empty lists and all-blank inputs cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_insert_returning_ids(titles: List[str]) -> List[Tuple[int, str]]:\n"
            '    """Insert non-empty task titles and capture generated IDs via RETURNING."""\n'
            "    clean = [t.strip() for t in titles if t.strip()]\n"
            "    if not clean:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL)')\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for t in clean:\n"
            "        row = conn.execute('INSERT INTO tasks(title) VALUES (?) RETURNING id, title', (t,)).fetchone()\n"
            "        out.append((int(row[0]), str(row[1])))\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_composite_index_sort_skip",
        "SQLite Query Optimization: Eliminate TEMP B-TREE Sort with Composite Index",
        "Compare `EXPLAIN QUERY PLAN` on `SELECT id FROM jobs WHERE status = ? ORDER BY priority DESC` with vs without `CREATE INDEX idx_jobs ON jobs(status, priority DESC)` and return `(plan_with_idx, sort_eliminated)`.",
        "sql_verify_index_sort_elimination",
        [
            "plan, elim = sql_verify_index_sort_elimination(); assert elim is True and not any('TEMP B-TREE' in p.upper() for p in plan)",
            "plan, _ = sql_verify_index_sort_elimination(); assert any('SEARCH' in p.upper() for p in plan)",
            "assert isinstance(sql_verify_index_sort_elimination()[0], list)",
            "assert len(sql_verify_index_sort_elimination()[0]) >= 1",
        ],
        (
            "1. Equality predicate `status = ?` followed by `ORDER BY priority DESC` matches a composite index `(status, priority DESC)` left-to-right, allowing SQLite to stream pre-sorted B-tree leaves directly.\n"
            "2. Check `EXPLAIN QUERY PLAN` to prove `USE TEMP B-TREE FOR ORDER BY` disappears.\n"
            "3. Handle cleanup deterministically before returning the plan strings.\n"
            "4. Complexity: O(1) query-plan check."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_verify_index_sort_elimination() -> Tuple[List[str], bool]:\n"
            '    """Verify composite index (status, priority DESC) removes TEMP B-TREE sorting."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE jobs(id INTEGER PRIMARY KEY, status TEXT, priority INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_jobs_sp ON jobs(status, priority DESC)')\n"
            "    rows = conn.execute('EXPLAIN QUERY PLAN SELECT id FROM jobs WHERE status = ? ORDER BY priority DESC', ('ready',)).fetchall()\n"
            "    conn.close()\n"
            "    plan = [str(r[-1]) for r in rows]\n"
            "    eliminated = not any('TEMP B-TREE' in ln.upper() for ln in plan)\n"
            "    return (plan, eliminated)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_group_concat_ordered_tags",
        "SQLite Ordered String Aggregation: Canonical CSV Tag List per Item",
        "Given `(item_id, tag)` pairs (possibly duplicated and unsorted), return sorted `[(item_id, comma_joined_unique_sorted_tags)]` using a deduplicated sorted subquery feeding `GROUP_CONCAT(tag, ',')`.",
        "sql_sorted_tag_csv",
        [
            "assert sql_sorted_tag_csv([(1,'z'),(1,'a'),(1,'z'),(2,'b')]) == [(1,'a,z'),(2,'b')]",
            "assert sql_sorted_tag_csv([]) == []",
            "assert sql_sorted_tag_csv([(5,'x')]) == [(5,'x')]",
            "assert sql_sorted_tag_csv([(2,'m'),(1,'c'),(1,'a')]) == [(1,'a,c'),(2,'m')]",
        ],
        (
            "1. Pre-deduplicate and sort `(item_id, tag)` in a subquery (`SELECT DISTINCT id, tag FROM tags ORDER BY id, tag`) before calling `GROUP_CONCAT(tag, ',')`.\n"
            "2. Because SQLite reads the ordered subquery stream sequentially, joined tags come out strictly sorted without duplicate tokens.\n"
            "3. Handle empty inputs and single-tag items cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_sorted_tag_csv(rows: List[Tuple[int, str]]) -> List[Tuple[int, str]]:\n"
            '    """Aggregate unique alphabetically sorted tags per item via SQLite GROUP_CONCAT."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE t(id INTEGER, tag TEXT)')\n"
            "    conn.executemany('INSERT INTO t VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH ord AS (SELECT DISTINCT id, tag FROM t ORDER BY id, tag) '\n"
            "        \"SELECT id, GROUP_CONCAT(tag, ',') FROM ord GROUP BY id ORDER BY id\"\n"
            "    )\n"
            "    out = [(int(i), str(s)) for i, s in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_fifo_inventory_cost_matching",
        "SQLite Window Cumulative Intervals: FIFO Inventory Batch Allocation",
        "Given chronological inventory purchase lots `(lot_id, qty, unit_cost)` and total `units_sold >= 0`, use SQLite cumulative `SUM(qty)` window boundaries to compute exact FIFO COGS `(cost_of_goods_sold, units_fulfilled)`.",
        "sql_fifo_cogs",
        [
            "assert sql_fifo_cogs([(1,10,5),(2,10,8)], 15) == (90, 15)",
            "assert sql_fifo_cogs([(1,5,10)], 20) == (50, 5)",
            "assert sql_fifo_cogs([(1,5,10)], 0) == (0, 0)",
            "assert sql_fifo_cogs([], 10) == (0, 0)",
        ],
        (
            "1. Each lot occupies a cumulative quantity interval `[prev_cum, cum)` where `cum = SUM(qty) OVER (ORDER BY lot_id)` and `prev_cum = cum - qty`.\n"
            "2. The units consumed from that lot for demand `D` equal `MAX(0, MIN(D, cum) - prev_cum)`!\n"
            "3. Sum consumed units and `consumed * unit_cost` across all lots; handle zero demand or insufficient stock gracefully.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_fifo_cogs(lots: List[Tuple[int, int, int]], units_sold: int) -> Tuple[int, int]:\n"
            '    """Compute exact FIFO cost of goods sold via SQLite cumulative interval overlap."""\n'
            "    if not lots or units_sold <= 0:\n"
            "        return (0, 0)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE lots(id INTEGER PRIMARY KEY, qty INTEGER, cost INTEGER)')\n"
            "    conn.executemany('INSERT INTO lots VALUES (?, ?, ?)', lots)\n"
            "    q = (\n"
            "        'WITH spans AS ('\n"
            "        '  SELECT qty, cost, SUM(qty) OVER (ORDER BY id) AS hi FROM lots'\n"
            "        '), alloc AS ('\n"
            "        '  SELECT cost, MAX(0, MIN(?, hi) - (hi - qty)) AS used FROM spans'\n"
            "        ') SELECT COALESCE(SUM(used * cost), 0), COALESCE(SUM(used), 0) FROM alloc'\n"
            "    )\n"
            "    cogs, used = conn.execute(q, (units_sold,)).fetchone()\n"
            "    conn.close()\n"
            "    return (int(cogs), int(used))\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_lcs_align_or_expr_eval",
        "SQLite Recursive CTE: Compound Interest & Amortization Schedule",
        "Given `principal: float`, monthly `rate: float`, `payment: float`, and `months: int`, use SQLite `WITH RECURSIVE` to simulate up to `months` payments (clamping final balance at `0.0`) and return `[(month, round(balance, 2))]`.",
        "sql_amortization_schedule",
        [
            "res = sql_amortization_schedule(1000.0, 0.01, 510.0, 3); assert len(res) == 2 and res[-1] == (2, 0.0)",
            "assert sql_amortization_schedule(100.0, 0.0, 25.0, 2) == [(1, 75.0), (2, 50.0)]",
            "assert sql_amortization_schedule(0.0, 0.05, 50.0, 5) == []",
            "assert sql_amortization_schedule(100.0, 0.0, 25.0, 0) == []",
        ],
        (
            "1. State recurrence: starting from `(0, principal)`, each month `m + 1` computes `MAX(0.0, bal * (1.0 + rate) - payment)` while `m < months` and `bal > 1e-9`.\n"
            "2. Filter `WHERE m > 0` in the outer query to return positive-month snapshots rounded to 2 decimal places.\n"
            "3. Guard zero principal or `months <= 0` upfront.\n"
            "4. Complexity: O(months) time and O(months) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_amortization_schedule(\n"
            "    principal: float,\n"
            "    rate: float,\n"
            "    payment: float,\n"
            "    months: int,\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Simulate monthly loan amortization up to payoff via SQLite WITH RECURSIVE."""\n'
            "    if principal <= 0.0 or months <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    q = (\n"
            "        'WITH RECURSIVE sched(m, bal) AS ('\n"
            "        '  SELECT 0, ? '\n"
            "        '  UNION ALL '\n"
            "        '  SELECT m + 1, MAX(0.0, bal * (1.0 + ?) - ?) FROM sched WHERE m < ? AND bal > 1e-9'\n"
            "        ') SELECT m, ROUND(bal, 2) FROM sched WHERE m > 0 ORDER BY m'\n"
            "    )\n"
            "    out = [(int(m), float(b)) for m, b in conn.execute(q, (principal, rate, payment, months)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_json_array_agg_nested_export",
        "SQLite `json_group_array` & `json_object`: Build Nested JSON Export in SQL",
        "Given `(dept, emp, role)` tuples, aggregate employees inside each department directly in SQLite using `json_group_array(json_object('name', emp, 'role', role))` (pre-sorted by `emp`), and return a parsed dict `{dept: [...]}`.",
        "sql_export_dept_json",
        [
            "res = sql_export_dept_json([('eng','bob','ic'),('eng','alice','lead'),('ops','zoe','sre')]); assert res == {'eng':[{'name':'alice','role':'lead'},{'name':'bob','role':'ic'}],'ops':[{'name':'zoe','role':'sre'}]}",
            "assert sql_export_dept_json([]) == {}",
            "assert sql_export_dept_json([('a','u','r')]) == {'a':[{'name':'u','role':'r'}]}",
            "assert list(sql_export_dept_json([('z','1','r'),('a','2','r')]).keys()) == ['a','z']",
        ],
        (
            "1. Pre-order `(dept, emp, role)` rows inside a CTE so `json_group_array(json_object(...))` emits employees in deterministic alphabetical order.\n"
            "2. SQLite builds valid RFC-8259 JSON text natively in C, eliminating N+1 post-query reshaping loops.\n"
            "3. Handle empty inputs and single-member departments cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import json\n"
            "import sqlite3\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def sql_export_dept_json(rows: List[Tuple[str, str, str]]) -> Dict[str, List[Dict[str, str]]]:\n"
            '    """Build sorted nested JSON payloads per department inside SQLite."""\n'
            "    if not rows:\n"
            "        return {}\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE staff(dept TEXT, name TEXT, role TEXT)')\n"
            "    conn.executemany('INSERT INTO staff VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH ord AS (SELECT dept, name, role FROM staff ORDER BY dept, name, role) '\n"
            "        \"SELECT dept, json_group_array(json_object('name', name, 'role', role)) \"\n"
            "        'FROM ord GROUP BY dept ORDER BY dept'\n"
            "    )\n"
            "    out = {str(d): json.loads(arr) for d, arr in conn.execute(q).fetchall()}\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_top_n_moving_anomaly_zscore",
        "SQLite Window Stats: Flag Spikes Exceeding Trailing Baseline + Threshold",
        "Given chronological `(ts, val)` integer samples, compute for each sample the prior `3`-row trailing average `AVG(val) OVER (ORDER BY ts ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING)` and return sorted `ts` values where `prior_count >= 2` and `val >= 2 * prior_avg`.",
        "sql_trailing_spike_timestamps",
        [
            "assert sql_trailing_spike_timestamps([(1,10),(2,10),(3,12),(4,25),(5,10),(6,40)]) == [4, 6]",
            "assert sql_trailing_spike_timestamps([(1,10),(2,100)]) == []",
            "assert sql_trailing_spike_timestamps([]) == []",
            "assert sql_trailing_spike_timestamps([(1,0),(2,0),(3,1)]) == [3]",
        ],
        (
            "1. Exclude the current observation from its baseline via `ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING` so a spike cannot inflate its own mean.\n"
            "2. Require `COUNT(val) OVER (...) >= 2` so cold-start points (index 0 and 1) do not trigger false alerts.\n"
            "3. Handle zero baselines (`0 * 2 == 0` -> any positive spike `>= 0` vs strict or non-zero) and short streams.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_trailing_spike_timestamps(points: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Detect timestamps spiking >= 2x over trailing 3-point SQLite baseline."""\n'
            "    if len(points) < 3:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE m(ts INTEGER, v REAL)')\n"
            "    conn.executemany('INSERT INTO m VALUES (?, ?)', points)\n"
            "    w = 'OVER (ORDER BY ts ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING)'\n"
            "    q = (\n"
            "        f'WITH base AS (SELECT ts, v, COUNT(v) {w} AS cnt, AVG(v) {w} AS mu FROM m) '\n"
            "        'SELECT ts FROM base WHERE cnt >= 2 AND v >= 2.0 * mu AND v > 0 ORDER BY ts'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_symmetric_pair_dedup_min_max",
        "SQLite Graph Edge Canonicalization: Undirected Unique Pairs & Degree",
        "Given directed interaction logs `(src, dst)` (ignoring self-loops `src == dst`), treat `(u, v)` and `(v, u)` as the same undirected link, deduplicate edges in SQLite, and return sorted `(node, undirected_degree)`.",
        "sql_undirected_degrees",
        [
            "assert sql_undirected_degrees([('a','b'),('b','a'),('a','a'),('b','c')]) == [('a',1),('b',2),('c',1)]",
            "assert sql_undirected_degrees([]) == []",
            "assert sql_undirected_degrees([('x','x')]) == []",
            "assert sql_undirected_degrees([('a','b'),('b','c'),('c','a')]) == [('a',2),('b',2),('c',2)]",
        ],
        (
            "1. Canonicalize each non-self edge into `(MIN(u, v), MAX(u, v))` (`CASE WHEN u < v THEN u ELSE v END`) and apply `DISTINCT` so `(a, b)` and `(b, a)` merge into one undirected edge.\n"
            "2. Unpivot both endpoints via `UNION ALL` and `COUNT(*)` per node.\n"
            "3. Handle self-loops and empty edge lists cleanly.\n"
            "4. Complexity: O(E log E) time and O(E) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_undirected_degrees(edges: List[Tuple[str, str]]) -> List[Tuple[str, int]]:\n"
            '    """Deduplicate symmetric edges and compute undirected node degrees in SQLite."""\n'
            "    if not edges:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE raw(u TEXT, v TEXT)')\n"
            "    conn.executemany('INSERT INTO raw VALUES (?, ?)', edges)\n"
            "    q = (\n"
            "        'WITH canon AS ('\n"
            "        '  SELECT DISTINCT CASE WHEN u < v THEN u ELSE v END AS a, '\n"
            "        '                  CASE WHEN u < v THEN v ELSE u END AS b '\n"
            "        '  FROM raw WHERE u != v'\n"
            "        '), ends AS (SELECT a AS node FROM canon UNION ALL SELECT b AS node FROM canon) '\n"
            "        'SELECT node, COUNT(*) FROM ends GROUP BY node ORDER BY node'\n"
            "    )\n"
            "    out = [(str(n), int(d)) for n, d in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_sql_injection_blocked_by_binding",
        "SQLite Parameterized Binding Immunity Against Tautology Injection",
        "Create `users(name TEXT PRIMARY KEY, role TEXT)` with `[('alice','admin'),('bob','user')]` and implement `sql_safe_role_lookup(untrusted_name: str)` using parameterized `?` placeholders (never f-string interpolation) so payloads like `'x' OR '1'='1'` return `None`.",
        "sql_safe_role_lookup",
        [
            "assert sql_safe_role_lookup('alice') == 'admin'",
            "assert sql_safe_role_lookup(\"' OR '1'='1\") is None",
            "assert sql_safe_role_lookup('alice; DROP TABLE users;--') is None",
            "assert sql_safe_role_lookup('') is None",
        ],
        (
            "1. Bind parameters pass values directly to the prepared-statement VM outside the SQL parser grammar, making tautologies (`' OR '1'='1`) or stacked queries (`; DROP TABLE`) inert literal strings.\n"
            "2. Query `SELECT role FROM users WHERE name = ?` with `(untrusted_name,)` and return `None` when no row matches.\n"
            "3. Handle empty strings, quotes, and semicolon payloads cleanly.\n"
            "4. Complexity: O(log N) indexed lookup and O(1) space."
        ),
        (
            "import sqlite3\n"
            "from typing import Optional\n\n\n"
            "def sql_safe_role_lookup(untrusted_name: str) -> Optional[str]:\n"
            '    """Lookup user role safely via parameterized SQLite query binding."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE users(name TEXT PRIMARY KEY, role TEXT NOT NULL)')\n"
            "    conn.executemany('INSERT INTO users VALUES (?, ?)', [('alice', 'admin'), ('bob', 'user')])\n"
            "    row = conn.execute('SELECT role FROM users WHERE name = ?', (untrusted_name,)).fetchone()\n"
            "    conn.close()\n"
            "    return None if row is None else str(row[0])\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_weighted_avg_and_mode",
        "SQLite Aggregate Mode & Weighted Mean per Category",
        "Given `(category, value, weight)` rows (`weight > 0`), return sorted `[(category, round(weighted_mean, 3), mode_value)]` where `mode_value` is the most frequent `value` in that category (breaking ties toward smallest `value`).",
        "sql_category_weighted_mean_and_mode",
        [
            "rows = [('c',10,1),('c',10,1),('c',20,6)]; assert sql_category_weighted_mean_and_mode(rows) == [('c', 17.5, 10)]",
            "assert sql_category_weighted_mean_and_mode([('c',5,1),('c',3,1)]) == [('c', 4.0, 3)]",
            "assert sql_category_weighted_mean_and_mode([]) == []",
            "assert sql_category_weighted_mean_and_mode([('a',7,3)]) == [('a', 7.0, 7)]",
        ],
        (
            "1. Compute weighted mean per category via `SUM(val * wt) * 1.0 / SUM(wt)` in one CTE.\n"
            "2. Compute exact mode in a second CTE by counting `(cat, val)` occurrences and ranking via `ROW_NUMBER() OVER (PARTITION BY cat ORDER BY freq DESC, val ASC)`.\n"
            "3. Join both CTEs on `cat` and handle empty tables cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_category_weighted_mean_and_mode(rows: List[Tuple[str, int, int]]) -> List[Tuple[str, float, int]]:\n"
            '    """Compute per-category weighted mean and deterministic statistical mode in SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE obs(cat TEXT, val INTEGER, wt INTEGER)')\n"
            "    conn.executemany('INSERT INTO obs VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH wm AS (SELECT cat, ROUND(SUM(val * wt) * 1.0 / SUM(wt), 3) AS mean FROM obs GROUP BY cat), '\n"
            "        'freq AS (SELECT cat, val, COUNT(*) AS f FROM obs GROUP BY cat, val), '\n"
            "        'ranked AS (SELECT cat, val, ROW_NUMBER() OVER (PARTITION BY cat ORDER BY f DESC, val ASC) AS rn FROM freq) '\n"
            "        'SELECT wm.cat, wm.mean, ranked.val FROM wm JOIN ranked ON wm.cat = ranked.cat WHERE ranked.rn = 1 ORDER BY wm.cat'\n"
            "    )\n"
            "    out = [(str(c), float(m), int(v)) for c, m, v in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_rate_limit_sliding_window_count",
        "SQLite Window COUNT: Flag Sliding-Window Request Bursts",
        "Given `(user_id, ts_sec)` API request timestamps, `window_sec`, and `max_reqs`, use SQLite `COUNT(*) OVER (PARTITION BY user_id ORDER BY ts_sec RANGE BETWEEN ? PRECEDING AND CURRENT ROW)` to return sorted `user_id`s that exceeded `max_reqs` in any window.",
        "sql_burst_users",
        [
            "assert sql_burst_users([('u1',1),('u1',2),('u1',3),('u2',1),('u2',100)], 5, 2) == ['u1']",
            "assert sql_burst_users([('u1',1),('u1',6)], 4, 1) == []",
            "assert sql_burst_users([], 10, 1) == []",
            "assert sql_burst_users([('u1',5),('u1',5),('u1',5)], 0, 2) == ['u1']",
        ],
        (
            "1. Partition by `user_id` and order by `ts_sec` using `RANGE BETWEEN {w} PRECEDING AND CURRENT ROW` so identical timestamps are counted together in `[ts - window_sec, ts]`.\n"
            "2. Select `DISTINCT user_id` where the sliding count exceeds `max_reqs`.\n"
            "3. Handle `window_sec == 0` bursts and empty request logs.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_burst_users(reqs: List[Tuple[str, int]], window_sec: int, max_reqs: int) -> List[str]:\n"
            '    """Identify users exceeding max_reqs within any sliding window_sec interval."""\n'
            "    if not reqs:\n"
            "        return []\n"
            "    w = max(0, int(window_sec))\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE req(uid TEXT, ts INTEGER)')\n"
            "    conn.executemany('INSERT INTO req VALUES (?, ?)', reqs)\n"
            "    q = (\n"
            "        f'WITH win AS (SELECT uid, COUNT(*) OVER (PARTITION BY uid ORDER BY ts RANGE BETWEEN {w} PRECEDING AND CURRENT ROW) AS cnt FROM req) '\n"
            "        'SELECT DISTINCT uid FROM win WHERE cnt > ? ORDER BY uid'\n"
            "    )\n"
            "    out = [str(r[0]) for r in conn.execute(q, (max_reqs,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_merge_overlapping_intervals_sql",
        "SQLite Window MAX: Sweep-Line Interval Union in Pure SQL",
        "Given closed-open intervals `[(start, end), ...]` (`start < end`), use SQLite `MAX(end) OVER (ORDER BY start, end ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)` to merge overlapping/touching intervals into sorted `[(start, end)]`.",
        "sql_merge_intervals",
        [
            "assert sql_merge_intervals([(1,3),(2,6),(8,10),(10,12)]) == [(1,6),(8,12)]",
            "assert sql_merge_intervals([(1,10),(2,3),(4,5)]) == [(1,10)]",
            "assert sql_merge_intervals([]) == []",
            "assert sql_merge_intervals([(5,7)]) == [(5,7)]",
        ],
        (
            "1. Sort intervals by `(start, end)` and track `prev_max_end = MAX(e) OVER (... 1 PRECEDING)`.\n"
            "2. An interval begins a brand-new merged island iff `prev_max_end IS NULL OR s > prev_max_end` (because touching `s == prev_max_end` merges!).\n"
            "3. Assign `island = SUM(is_new) OVER (...)`, then take `(MIN(s), MAX(e))` per island.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_merge_intervals(intervals: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Merge overlapping or touching intervals purely with SQLite window functions."""\n'
            "    if not intervals:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE iv(s INTEGER, e INTEGER)')\n"
            "    conn.executemany('INSERT INTO iv VALUES (?, ?)', intervals)\n"
            "    q = (\n"
            "        'WITH p AS ('\n"
            "        '  SELECT s, e, MAX(e) OVER (ORDER BY s, e ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS pe FROM iv'\n"
            "        '), b AS ('\n"
            "        '  SELECT s, e, CASE WHEN pe IS NULL OR s > pe THEN 1 ELSE 0 END AS brk FROM p'\n"
            "        '), g AS ('\n"
            "        '  SELECT s, e, SUM(brk) OVER (ORDER BY s, e ROWS UNBOUNDED PRECEDING) AS gid FROM b'\n"
            "        ') SELECT MIN(s), MAX(e) FROM g GROUP BY gid ORDER BY MIN(s)'\n"
            "    )\n"
            "    out = [(int(a), int(b)) for a, b in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_top_k_mutual_friends",
        "SQLite Relational Graph: Common Neighbors / Friend Recommendation",
        "Given undirected friendships `[(u, v), ...]` and a target `user`, find all non-friend users sorted by `(-mutual_friend_count, candidate_id)` keeping those with `>= 1` mutual friends.",
        "sql_mutual_friend_recs",
        [
            "edges = [(1,2),(2,3),(1,4),(4,3),(2,5)]; assert sql_mutual_friend_recs(edges, 1) == [(3,2),(5,1)]",
            "assert sql_mutual_friend_recs([(1,2)], 1) == []",
            "assert sql_mutual_friend_recs([], 1) == []",
            "assert sql_mutual_friend_recs([(1,2),(2,3),(1,3)], 1) == []",
        ],
        (
            "1. Symmetrize friendships into directed edges `adj(u, v)` (`DISTINCT`) so neighbor lookup works in either direction.\n"
            "2. Join `adj a1` (`a1.u = user`) to `adj a2` (`a2.u = a1.v`) to reach 2-hop candidates `a2.v`, excluding `user` itself and existing 1-hop friends via `NOT EXISTS`.\n"
            "3. Aggregate `COUNT(DISTINCT a1.v)` per candidate and sort `(-cnt, cand)`.\n"
            "4. Complexity: O(E^2) worst-case 2-hop join and O(E) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_mutual_friend_recs(edges: List[Tuple[int, int]], user: int) -> List[Tuple[int, int]]:\n"
            '    """Recommend non-friends ranked by mutual friend count in SQLite."""\n'
            "    if not edges:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE raw(u INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO raw VALUES (?, ?)', edges)\n"
            "    q = (\n"
            "        'WITH adj AS (SELECT u, v FROM raw WHERE u != v UNION SELECT v, u FROM raw WHERE u != v), '\n"
            "        'f1 AS (SELECT v AS f FROM adj WHERE u = ?) '\n"
            "        'SELECT a2.v AS cand, COUNT(DISTINCT a2.u) AS mut '\n"
            "        'FROM f1 JOIN adj a2 ON a2.u = f1.f '\n"
            "        'WHERE a2.v != ? AND NOT EXISTS (SELECT 1 FROM f1 WHERE f1.f = a2.v) '\n"
            "        'GROUP BY cand ORDER BY mut DESC, cand ASC'\n"
            "    )\n"
            "    out = [(int(c), int(m)) for c, m in conn.execute(q, (user, user)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_pascal_row",
        "SQLite Recursive CTE: Compute Row N of Pascal's Triangle via JSON Array",
        "Using only SQLite `WITH RECURSIVE` and JSON1 functions (`json_each` / `json_group_array` or string iteration), compute row `n >= 0` of Pascal's triangle and return `list[int]`.",
        "sql_pascal_row",
        [
            "assert sql_pascal_row(0) == [1]",
            "assert sql_pascal_row(1) == [1, 1]",
            "assert sql_pascal_row(4) == [1, 4, 6, 4, 1]",
            "assert sql_pascal_row(5) == [1, 5, 10, 10, 5, 1]",
        ],
        (
            "1. Rather than mutating lists in Python, build an iterative SQLite `WITH RECURSIVE` generator tracking `(r, k, val)` where `r = row_idx` and `k = col_idx` or computing `(r, c) = (r, c-1) * (r - c + 1) / c`.\n"
            "2. Wait: `val * (n - k) / (k + 1)` inside `WITH RECURSIVE` generates exact binomial coefficients `C(n, 0)..C(n, n)` in O(n) steps directly inside SQLite!\n"
            "3. Handle `n == 0` base case (`[1]`) cleanly.\n"
            "4. Complexity: O(n) time and O(n) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List\n\n\n"
            "def sql_pascal_row(n: int) -> List[int]:\n"
            '    """Compute row n of Pascal triangle directly inside a SQLite recursive CTE."""\n'
            "    if n < 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    q = (\n"
            "        'WITH RECURSIVE p(k, val) AS ('\n"
            "        '  SELECT 0, 1 '\n"
            "        '  UNION ALL '\n"
            "        '  SELECT k + 1, (val * (? - k)) / (k + 1) FROM p WHERE k < ?'\n"
            "        ') SELECT val FROM p ORDER BY k'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q, (n, n)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_check_constraint_enum_state_machine",
        "SQLite Trigger Guard: Enforce Valid Order Status State Transitions",
        "Create `orders(id INTEGER PRIMARY KEY, status TEXT CHECK(status IN ('new','paid','shipped','cancelled')))` with a `BEFORE UPDATE` trigger forbidding transitions out of `'shipped'` or `'cancelled'`, and `'new' -> 'shipped'` directly. Apply `updates: list[tuple[int, str]]`, ignoring invalid transitions, and return sorted `(id, final_status)`.",
        "sql_enforced_order_transitions",
        [
            "res = sql_enforced_order_transitions([(1,'new'),(2,'new')], [(1,'paid'),(1,'shipped'),(1,'cancelled'),(2,'shipped')]); assert res == [(1,'shipped'),(2,'new')]",
            "assert sql_enforced_order_transitions([(1,'cancelled')], [(1,'paid')]) == [(1,'cancelled')]",
            "assert sql_enforced_order_transitions([], [(1,'paid')]) == []",
            "assert sql_enforced_order_transitions([(1,'new')], [(1,'bogus')]) == [(1,'new')]",
        ],
        (
            "1. Enforce allowed vocabulary via column `CHECK(status IN (...))` and legal edge transitions via a `BEFORE UPDATE` trigger calling `SELECT RAISE(ABORT, 'illegal transition')`.\n"
            "2. Catch `sqlite3.IntegrityError` during updates so invalid domain values or forbidden edges leave the prior row state untouched.\n"
            "3. Handle missing IDs, terminal states, and empty batches cleanly.\n"
            "4. Complexity: O(N + U log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_enforced_order_transitions(\n"
            "    initial: List[Tuple[int, str]],\n"
            "    updates: List[Tuple[int, str]],\n"
            ") -> List[Tuple[int, str]]:\n"
            '    """Enforce order state-machine transitions via SQLite CHECK + BEFORE UPDATE trigger."""\n'
            "    if not initial:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute(\"CREATE TABLE ord(id INTEGER PRIMARY KEY, st TEXT NOT NULL CHECK(st IN ('new','paid','shipped','cancelled')))\")\n"
            "    conn.execute(\n"
            "        'CREATE TRIGGER trg_state BEFORE UPDATE OF st ON ord BEGIN '\n"
            "        \"  SELECT CASE WHEN OLD.st IN ('shipped','cancelled') OR (OLD.st='new' AND NEW.st='shipped') \"\n"
            "        \"    THEN RAISE(ABORT, 'illegal') END; \"\n"
            "        'END'\n"
            "    )\n"
            "    conn.executemany('INSERT INTO ord VALUES (?, ?)', initial)\n"
            "    for oid, nxt in updates:\n"
            "        try:\n"
            "            conn.execute('UPDATE ord SET st = ? WHERE id = ?', (nxt, oid))\n"
            "        except sqlite3.IntegrityError:\n"
            "            pass\n"
            "    out = [(int(i), str(s)) for i, s in conn.execute('SELECT id, st FROM ord ORDER BY id').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_on_emulation_ties",
        "SQLite Window Tie-Break: Highest Priority Pending Job per Queue",
        "Given `(queue, job_id, priority, created_at)` pending jobs, pick at most 1 job per `queue` maximizing `priority` (breaking ties by earliest `created_at`, then smallest `job_id`), returning sorted `[(queue, job_id)]`.",
        "sql_next_job_per_queue",
        [
            "jobs = [('q1',2,10,5),('q1',1,10,5),('q1',3,20,9),('q2',4,5,1)]; assert sql_next_job_per_queue(jobs) == [('q1',3),('q2',4)]",
            "assert sql_next_job_per_queue([('q',2,10,1),('q',1,10,1)]) == [('q',1)]",
            "assert sql_next_job_per_queue([]) == []",
            "assert sql_next_job_per_queue([('q',7,1,9),('q',8,1,2)]) == [('q',8)]",
        ],
        (
            "1. Multi-column window ordering `ORDER BY prio DESC, ts ASC, id ASC` gives strict total ordering without ambiguity.\n"
            "2. Filter `rn = 1` inside a CTE to emulate PostgreSQL `DISTINCT ON (queue)` cleanly in standard SQLite.\n"
            "3. Handle tie-breakers across all three keys and empty job queues.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_next_job_per_queue(jobs: List[Tuple[str, int, int, int]]) -> List[Tuple[str, int]]:\n"
            '    """Select highest-priority oldest job per queue using SQLite ROW_NUMBER()."""\n'
            "    if not jobs:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE jq(q TEXT, id INTEGER, prio INTEGER, ts INTEGER)')\n"
            "    conn.executemany('INSERT INTO jq VALUES (?, ?, ?, ?)', jobs)\n"
            "    sql = (\n"
            "        'WITH pick AS ('\n"
            "        '  SELECT q, id, ROW_NUMBER() OVER (PARTITION BY q ORDER BY prio DESC, ts ASC, id ASC) AS rn FROM jq'\n"
            "        ') SELECT q, id FROM pick WHERE rn = 1 ORDER BY q'\n"
            "    )\n"
            "    out = [(str(q), int(i)) for q, i in conn.execute(sql).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_cume_dist_thresholds",
        "SQLite Window CUME_DIST: Latency CDF Bucket Table",
        "Given integer latencies `samples: list[int]`, compute unique sorted `(latency, round(cume_dist, 4))` using SQLite `CUME_DIST() OVER (ORDER BY ms)` (collapsing equal values to their exact cumulative proportion).",
        "sql_latency_cdf",
        [
            "assert sql_latency_cdf([10, 20, 20, 40]) == [(10, 0.25), (20, 0.75), (40, 1.0)]",
            "assert sql_latency_cdf([5]) == [(5, 1.0)]",
            "assert sql_latency_cdf([]) == []",
            "assert sql_latency_cdf([1, 1]) == [(1, 1.0)]",
        ],
        (
            "1. `CUME_DIST()` evaluates `count(rows <= current_value) / total_rows`, automatically placing all duplicates at the same trailing cumulative quantile (`0.75` for `[10, 20, 20, 40]`).\n"
            "2. Project `SELECT DISTINCT` ordered by `ms ASC` and round to 4 decimals.\n"
            "3. Handle singleton, all-equal, and empty inputs cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_latency_cdf(samples: List[int]) -> List[Tuple[int, float]]:\n"
            '    """Compute exact latency cumulative distribution via SQLite CUME_DIST()."""\n'
            "    if not samples:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE s(ms INTEGER)')\n"
            "    conn.executemany('INSERT INTO s VALUES (?)', [(x,) for x in samples])\n"
            "    q = 'SELECT DISTINCT ms, ROUND(CUME_DIST() OVER (ORDER BY ms), 4) FROM s ORDER BY ms'\n"
            "    out = [(int(m), float(c)) for m, c in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_fts5_prefix_autocomplete",
        "SQLite FTS5 Prefix Match: Autocomplete Ranked Terms",
        "Given `terms: list[str]` and an alphanumeric `prefix: str`, build a SQLite FTS5 table with `unicode61` tokenizer, execute a safe sanitized prefix query (`\"{token}\"*`), and return matching terms ordered by BM25 then lexicographically.",
        "sql_fts5_autocomplete",
        [
            "assert sorted(sql_fts5_autocomplete(['database','dataclass','network'], 'data')) == ['database','dataclass']",
            "assert sql_fts5_autocomplete(['alpha','beta'], 'zzz') == []",
            "assert sql_fts5_autocomplete([], 'a') == []",
            "assert sql_fts5_autocomplete(['foo bar'], '!!') == []",
        ],
        (
            "1. Sanitize `prefix` to alphanumeric/underscore characters only before constructing `\"{clean}\"*` so FTS5 syntax metacharacters (`AND`, `OR`, `*`, quotes) cannot inject syntax errors!\n"
            "2. Index documents in FTS5 (`rowid` + `term`) and rank prefix hits with `bm25(...)`.\n"
            "3. Guard empty vocabularies and punctuation-only prefixes.\n"
            "4. Complexity: O(N) indexing and O(K log K) prefix retrieval."
        ),
        (
            "import re\n"
            "import sqlite3\n"
            "from typing import List\n\n\n"
            "def sql_fts5_autocomplete(terms: List[str], prefix: str) -> List[str]:\n"
            '    """Safe sanitized FTS5 prefix autocomplete ranked by BM25."""\n'
            "    clean = re.sub(r'[^A-Za-z0-9_]', '', prefix)\n"
            "    if not terms or not clean:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE VIRTUAL TABLE ac USING fts5(term)')\n"
            "    conn.executemany('INSERT INTO ac(term) VALUES (?)', [(t,) for t in terms])\n"
            "    q = 'SELECT term FROM ac WHERE ac MATCH ? ORDER BY bm25(ac), term'\n"
            "    out = [str(r[0]) for r in conn.execute(q, (f'\"{clean}\"*',)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_cross_window_yoy_growth",
        "SQLite Self-Join / Lag: Period-over-Period Growth Ratio",
        "Given `(period_idx, revenue)` where periods are consecutive integers `1..N`, use SQLite `LAG(rev) OVER (ORDER BY period_idx)` to return `[(period_idx, round((rev - prev) / prev, 4))]` skipping the initial period or periods where `prev <= 0`.",
        "sql_period_growth_rates",
        [
            "assert sql_period_growth_rates([(1,100),(2,125),(3,100)]) == [(2, 0.25), (3, -0.2)]",
            "assert sql_period_growth_rates([(1,0),(2,50)]) == []",
            "assert sql_period_growth_rates([]) == []",
            "assert sql_period_growth_rates([(1,10)]) == []",
        ],
        (
            "1. Compute `prev_rev = LAG(rev) OVER (ORDER BY p)` inside a CTE so prior-period baseline requires zero self-joins.\n"
            "2. Guard `prev_rev IS NOT NULL AND prev_rev > 0` before computing floating-point growth ratio `(rev - prev_rev) * 1.0 / prev_rev`.\n"
            "3. Handle single-period inputs, zero baselines, and negative contractions.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_period_growth_rates(series: List[Tuple[int, int]]) -> List[Tuple[int, float]]:\n"
            '    """Compute period-over-period growth ratios using SQLite LAG()."""\n'
            "    if len(series) < 2:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE rev(p INTEGER, r INTEGER)')\n"
            "    conn.executemany('INSERT INTO rev VALUES (?, ?)', series)\n"
            "    q = (\n"
            "        'WITH l AS (SELECT p, r, LAG(r) OVER (ORDER BY p) AS pr FROM rev) '\n"
            "        'SELECT p, ROUND((r - pr) * 1.0 / pr, 4) FROM l WHERE pr IS NOT NULL AND pr > 0 ORDER BY p'\n"
            "    )\n"
            "    out = [(int(p), float(g)) for p, g in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_unique_pair_count_rollup",
        "SQLite ROLLUP Emulation: Multi-Level Subtotals via UNION ALL",
        "Given `(region, product, revenue)` sales rows, compute both `(region, product, SUM)` detail rows and `(region, 'ALL', SUM)` + `('ALL', 'ALL', SUM)` subtotal/grand-total rows using SQLite CTE + `UNION ALL`.",
        "sql_revenue_rollup",
        [
            "res = sql_revenue_rollup([('EU','A',10),('EU','B',20),('US','A',5)]); assert ('EU','ALL',30) in res and ('ALL','ALL',35) in res and len(res) == 6",
            "assert sql_revenue_rollup([]) == []",
            "assert sql_revenue_rollup([('US','X',7)]) == [('US','X',7),('US','ALL',7),('ALL','ALL',7)]",
            "assert sql_revenue_rollup([('A','p',1),('A','p',2)])[-1] == ('ALL','ALL',3)",
        ],
        (
            "1. SQLite lacks native `GROUP BY ROLLUP(...)`, so materialize base `(region, product, SUM)` in a CTE and derive regional and grand subtotals cleanly via `UNION ALL`.\n"
            "2. Keeping all three levels derived from the pre-aggregated CTE prevents scanning raw rows three times.\n"
            "3. Handle empty inputs and single-group totals deterministically.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_revenue_rollup(rows: List[Tuple[str, str, int]]) -> List[Tuple[str, str, int]]:\n"
            '    """Emulate 2-level GROUP BY ROLLUP(region, product) in SQLite via CTE + UNION ALL."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE s(reg TEXT, prod TEXT, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO s VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH base AS (SELECT reg, prod, SUM(amt) AS tot FROM s GROUP BY reg, prod) '\n"
            "        'SELECT reg, prod, tot, 0 AS lvl FROM base '\n"
            "        \"UNION ALL SELECT reg, 'ALL', SUM(tot), 1 FROM base GROUP BY reg \"\n"
            "        \"UNION ALL SELECT 'ALL', 'ALL', SUM(tot), 2 FROM base \"\n"
            "        'ORDER BY lvl, reg, prod'\n"
            "    )\n"
            "    out = [(str(r), str(p), int(t)) for r, p, t, _ in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_json_tree_flatten_paths",
        "SQLite JSON1 `json_tree`: Collect All Leaf Scalar Key Paths",
        "Given a JSON document string `doc_json: str`, use SQLite `json_tree(?)` filtering `type NOT IN ('object', 'array')` to return sorted `[(fullkey, value_str)]` for every primitive leaf in the JSON tree.",
        "sql_json_leaf_paths",
        [
            "assert sql_json_leaf_paths('{\"a\":{\"b\":1},\"c\":[true,\"x\"]}') == [('$.a.b','1'),('$.c[0]','1'),('$.c[1]','x')]",
            "assert sql_json_leaf_paths('{}') == []",
            "assert sql_json_leaf_paths('[]') == []",
            "assert sql_json_leaf_paths('{\"k\":null}') == [('$.k','None')]",
        ],
        (
            "1. SQLite's `json_tree(json)` recursively walks every node, exposing `fullkey`, `type`, and `atom`.\n"
            "2. Filtering `type NOT IN ('object', 'array')` selects exact scalar leaves without writing recursive Python traversal!\n"
            "3. Handle empty objects/arrays (`[]`) and JSON `null` (`None`) cleanly.\n"
            "4. Complexity: O(N log N) time for `N` JSON nodes and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_json_leaf_paths(doc_json: str) -> List[Tuple[str, str]]:\n"
            '    """Extract all primitive (fullkey, str(atom)) pairs using SQLite json_tree()."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    q = (\n"
            "        'SELECT fullkey, atom FROM json_tree(?) '\n"
            "        \"WHERE type NOT IN ('object', 'array') ORDER BY fullkey\"\n"
            "    )\n"
            "    out = [(str(k), str(v)) for k, v in conn.execute(q, (doc_json,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_consecutive_duplicate_collapse",
        "SQLite Change-Point Compression: Collapse Adjacent Equal States",
        "Given chronological `(ts, state)` samples, use `LAG(state)` in SQLite to emit only state transitions `(ts, state)` where `state != prev_state` (always keeping the first point), sorted by `ts`.",
        "sql_compress_state_changes",
        [
            "assert sql_compress_state_changes([(1,'up'),(2,'up'),(3,'down'),(4,'down'),(5,'up')]) == [(1,'up'),(3,'down'),(5,'up')]",
            "assert sql_compress_state_changes([(1,'a')]) == [(1,'a')]",
            "assert sql_compress_state_changes([]) == []",
            "assert sql_compress_state_changes([(2,'x'),(1,'x')]) == [(1,'x')]",
        ],
        (
            "1. Run-length change-point compression compares each row against `LAG(state) OVER (ORDER BY ts)`.\n"
            "2. Retain rows where `prev_state IS NULL OR state != prev_state` so repeated plateau samples collapse cleanly while return transitions stay intact.\n"
            "3. Handle unsorted input timestamps, singletons, and empty series.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_compress_state_changes(points: List[Tuple[int, str]]) -> List[Tuple[int, str]]:\n"
            '    """Collapse consecutive duplicate states via SQLite LAG() change-point filtering."""\n'
            "    if not points:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE pts(ts INTEGER, st TEXT)')\n"
            "    conn.executemany('INSERT INTO pts VALUES (?, ?)', points)\n"
            "    q = (\n"
            "        'WITH l AS (SELECT ts, st, LAG(st) OVER (ORDER BY ts) AS pst FROM pts) '\n"
            "        'SELECT ts, st FROM l WHERE pst IS NULL OR st != pst ORDER BY ts'\n"
            "    )\n"
            "    out = [(int(t), str(s)) for t, s in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_foreign_key_restrict_audit",
        "SQLite Transaction Isolation: Rollback Entire Multi-Statement Unit on Error",
        "Inside an explicit `BEGIN ... COMMIT` transaction on `kv(k TEXT PRIMARY KEY, v INT)`, execute a list of `(op, key, val)` (`'put'` or `'fail'`); if `'fail'` occurs mid-batch, roll back the entire batch and return sorted `(k, v)`.",
        "sql_atomic_batch_kv",
        [
            "assert sql_atomic_batch_kv([('a',1)], [('put','b',2),('put','c',3)]) == [('a',1),('b',2),('c',3)]",
            "assert sql_atomic_batch_kv([('a',1)], [('put','b',2),('fail','',0)]) == [('a',1)]",
            "assert sql_atomic_batch_kv([], [('put','x',9)]) == [('x',9)]",
            "assert sql_atomic_batch_kv([], []) == []",
        ],
        (
            "1. Issue `BEGIN` (with `isolation_level=None` explicit transaction control) before applying batch mutations.\n"
            "2. If `'fail'` or any constraint error occurs, execute `ROLLBACK` so partial writes (`'b'`) never leak; otherwise execute `COMMIT`.\n"
            "3. Handle empty initial maps and empty operation lists cleanly.\n"
            "4. Complexity: O(N + M log N) time and O(N + M) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_atomic_batch_kv(\n"
            "    initial: List[Tuple[str, int]],\n"
            "    ops: List[Tuple[str, str, int]],\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Execute all-or-nothing batch KV mutations under explicit SQLite transaction."""\n'
            "    conn = sqlite3.connect(':memory:', isolation_level=None)\n"
            "    conn.execute('CREATE TABLE kv(k TEXT PRIMARY KEY, v INTEGER NOT NULL)')\n"
            "    conn.executemany('INSERT INTO kv VALUES (?, ?)', initial)\n"
            "    if ops:\n"
            "        conn.execute('BEGIN')\n"
            "        aborted = False\n"
            "        for op, k, v in ops:\n"
            "            if op == 'fail':\n"
            "                aborted = True\n"
            "                break\n"
            "            conn.execute('INSERT INTO kv VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v', (k, v))\n"
            "        conn.execute('ROLLBACK' if aborted else 'COMMIT')\n"
            "    out = [(str(k), int(v)) for k, v in conn.execute('SELECT k, v FROM kv ORDER BY k').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_gcd_sequence",
        "SQLite Recursive CTE: Euclidean GCD Computation Inside SQL",
        "Given `pairs: list[tuple[int, int]]`, compute `gcd(abs(a), abs(b))` for each pair inside a single SQLite `WITH RECURSIVE` query preserving input pair order.",
        "sql_batch_gcd",
        [
            "assert sql_batch_gcd([(48,18),(101,10),(0,7),(0,0)]) == [6, 1, 7, 0]",
            "assert sql_batch_gcd([(-24,36)]) == [12]",
            "assert sql_batch_gcd([]) == []",
            "assert sql_batch_gcd([(17,17)]) == [17]",
        ],
        (
            "1. Euclidean step invariant: `gcd(a, b) = gcd(b, a % b)` terminating when `b == 0`.\n"
            "2. Tag each input `(idx, abs(a), abs(b))`, advance all pairs with `b > 0` in parallel inside `WITH RECURSIVE`, and project final rows where `b = 0` ordered by `idx`.\n"
            "3. Handle negative numbers, zero arguments, and empty lists cleanly.\n"
            "4. Complexity: O(N log max_val) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_batch_gcd(pairs: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Compute Euclidean GCD across integer pairs inside a SQLite recursive CTE."""\n'
            "    if not pairs:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE inp(idx INTEGER PRIMARY KEY, a INTEGER, b INTEGER)')\n"
            "    conn.executemany('INSERT INTO inp VALUES (?, ?, ?)', [(i, abs(a), abs(b)) for i, (a, b) in enumerate(pairs)])\n"
            "    q = (\n"
            "        'WITH RECURSIVE g(idx, a, b) AS ('\n"
            "        '  SELECT idx, a, b FROM inp '\n"
            "        '  UNION ALL '\n"
            "        '  SELECT idx, b, a % b FROM g WHERE b > 0'\n"
            "        ') SELECT a FROM g WHERE b = 0 ORDER BY idx'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_moving_min_max_range",
        "SQLite Sliding Window Extremes: 3-Sample Range (Max - Min)",
        "Given chronological `(ts, val)` pairs, use `MAX(val)` and `MIN(val)` over `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` to return `[(ts, window_max - window_min)]` ordered by `ts`.",
        "sql_sliding_3_amplitude",
        [
            "assert sql_sliding_3_amplitude([(1,10),(2,15),(3,8),(4,20)]) == [(1,0),(2,5),(3,7),(4,12)]",
            "assert sql_sliding_3_amplitude([(5,42)]) == [(5,0)]",
            "assert sql_sliding_3_amplitude([]) == []",
            "assert sql_sliding_3_amplitude([(1,5),(2,5),(3,5)]) == [(1,0),(2,0),(3,0)]",
        ],
        (
            "1. Both `MAX(v)` and `MIN(v)` share the exact same ordered sliding window specification (`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`).\n"
            "2. SQLite maintains the window frame once per row to output `MAX(v) - MIN(v)` cleanly.\n"
            "3. Handle singletons (range `0`), flat lines, and empty streams.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_sliding_3_amplitude(points: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Compute 3-point sliding peak-to-peak amplitude via SQLite window MIN/MAX."""\n'
            "    if not points:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE s(ts INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO s VALUES (?, ?)', points)\n"
            "    w = 'OVER (ORDER BY ts ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)'\n"
            "    q = f'SELECT ts, MAX(v) {w} - MIN(v) {w} FROM s ORDER BY ts'\n"
            "    out = [(int(t), int(a)) for t, a in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_json_array_length_and_type_audit",
        "SQLite JSON1 Type Check: Validate JSON Array Lengths per Row",
        "Given `(rec_id, raw_json)` rows, use SQLite `json_valid(raw)`, `json_type(raw)`, and `json_array_length(raw)` to return sorted `[(rec_id, length_or_minus1)]` where non-arrays or invalid JSON report `-1`.",
        "sql_audit_json_array_lengths",
        [
            "rows = [(1,'[10,20,30]'),(2,'{\"a\":1}'),(3,'bad{json'),(4,'[]')]; assert sql_audit_json_array_lengths(rows) == [(1,3),(2,-1),(3,-1),(4,0)]",
            "assert sql_audit_json_array_lengths([]) == []",
            "assert sql_audit_json_array_lengths([(9,'\"str\"')]) == [(9,-1)]",
            "assert sql_audit_json_array_lengths([(5,'[1]')]) == [(5,1)]",
        ],
        (
            "1. Guard `json_array_length(raw)` with `json_valid(raw) = 1 AND json_type(raw) = 'array'` inside a `CASE` expression so malformed JSON strings never crash the query!\n"
            "2. Return `-1` for invalid JSON syntax or non-array root types (objects, strings, numbers).\n"
            "3. Handle empty arrays (`0`) and empty tables cleanly.\n"
            "4. Complexity: O(N * L) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_audit_json_array_lengths(rows: List[Tuple[int, str]]) -> List[Tuple[int, int]]:\n"
            '    """Validate JSON syntax/type and return array lengths (-1 otherwise) in SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE j(id INTEGER PRIMARY KEY, raw TEXT)')\n"
            "    conn.executemany('INSERT INTO j VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        \"SELECT id, CASE WHEN json_valid(raw) AND json_type(raw) = 'array' \"\n"
            "        '  THEN json_array_length(raw) ELSE -1 END '\n"
            "        'FROM j ORDER BY id'\n"
            "    )\n"
            "    out = [(int(i), int(n)) for i, n in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_cross_product_all_pairs_distance",
        "SQLite Spatial Nearest Pair: Closest Manhattan Neighbor per Point",
        "Given distinct labeled 2D points `(name, x, y)`, use SQLite self-join + `ROW_NUMBER() OVER (PARTITION BY a.name ORDER BY dist, b.name)` to return sorted `[(name, nearest_other_name, manhattan_dist)]`.",
        "sql_nearest_manhattan_neighbors",
        [
            "pts = [('a',0,0),('b',1,1),('c',5,5)]; assert sql_nearest_manhattan_neighbors(pts) == [('a','b',2),('b','a',2),('c','b',8)]",
            "assert sql_nearest_manhattan_neighbors([('a',0,0)]) == []",
            "assert sql_nearest_manhattan_neighbors([]) == []",
            "assert sql_nearest_manhattan_neighbors([('x',0,0),('y',0,1),('z',0,-1)]) == [('x','y',1),('y','x',1),('z','x',1)]",
        ],
        (
            "1. Self-join `pts a JOIN pts b ON a.name != b.name` calculating `ABS(a.x - b.x) + ABS(a.y - b.y)`.\n"
            "2. Rank candidate neighbors per `a.name` ordered by `(dist ASC, b.name ASC)` via `ROW_NUMBER()` and retain `rn = 1`.\n"
            "3. Handle fewer than 2 points (no neighbor exists) cleanly.\n"
            "4. Complexity: O(N^2 log N) time and O(N^2) intermediate join size."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_nearest_manhattan_neighbors(pts: List[Tuple[str, int, int]]) -> List[Tuple[str, str, int]]:\n"
            '    """Find deterministic nearest Manhattan neighbor per point in SQLite."""\n'
            "    if len(pts) < 2:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE pts(n TEXT PRIMARY KEY, x INTEGER, y INTEGER)')\n"
            "    conn.executemany('INSERT INTO pts VALUES (?, ?, ?)', pts)\n"
            "    q = (\n"
            "        'WITH pairs AS ('\n"
            "        '  SELECT a.n AS src, b.n AS dst, ABS(a.x - b.x) + ABS(a.y - b.y) AS d, '\n"
            "        '         ROW_NUMBER() OVER (PARTITION BY a.n ORDER BY ABS(a.x - b.x) + ABS(a.y - b.y), b.n) AS rn '\n"
            "        '  FROM pts a JOIN pts b ON a.n != b.n'\n"
            "        ') SELECT src, dst, d FROM pairs WHERE rn = 1 ORDER BY src'\n"
            "    )\n"
            "    out = [(str(s), str(d), int(dist)) for s, d, dist in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_count_sliding_retention_d1_d7",
        "SQLite Funnel Retention: Exact Day-1 and Day-7 Returning User Rates",
        "Given `(user_id, day_idx)` pairs, identify each user's signup day `d0 = MIN(day_idx)` and count `(total_users, d1_retained, d7_retained)` where user returned on `d0 + 1` or `d0 + 7` respectively.",
        "sql_d1_d7_retention_counts",
        [
            "ev = [('u1',0),('u1',1),('u1',7),('u2',0),('u2',7),('u3',2)]; assert sql_d1_d7_retention_counts(ev) == (3, 1, 2)",
            "assert sql_d1_d7_retention_counts([('u1',5)]) == (1, 0, 0)",
            "assert sql_d1_d7_retention_counts([]) == (0, 0, 0)",
            "assert sql_d1_d7_retention_counts([('u1',1),('u1',2),('u1',2)]) == (1, 1, 0)",
        ],
        (
            "1. Pre-deduplicate `(uid, d)` pairs and compute `d0 = MIN(d)` per user in a `first_seen` CTE.\n"
            "2. Use `COUNT(DISTINCT CASE WHEN d = d0 + 1 THEN uid END)` and `d = d0 + 7` in a single pass.\n"
            "3. Handle duplicate pings on day `d0 + 1`, single-visit users, and empty tables.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_d1_d7_retention_counts(events: List[Tuple[str, int]]) -> Tuple[int, int, int]:\n"
            '    """Count total, Day-1 retained, and Day-7 retained users in SQLite."""\n'
            "    if not events:\n"
            "        return (0, 0, 0)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE e(uid TEXT, d INTEGER)')\n"
            "    conn.executemany('INSERT INTO e VALUES (?, ?)', events)\n"
            "    q = (\n"
            "        'WITH f AS (SELECT uid, MIN(d) AS d0 FROM e GROUP BY uid) '\n"
            "        'SELECT (SELECT COUNT(*) FROM f), '\n"
            "        '  COUNT(DISTINCT CASE WHEN e.d = f.d0 + 1 THEN e.uid END), '\n"
            "        '  COUNT(DISTINCT CASE WHEN e.d = f.d0 + 7 THEN e.uid END) '\n"
            "        'FROM e JOIN f ON e.uid = f.uid'\n"
            "    )\n"
            "    tot, d1, d7 = conn.execute(q).fetchone()\n"
            "    conn.close()\n"
            "    return (int(tot), int(d1), int(d7))\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_tree_depth_paths",
        "SQLite Recursive CTE: Materialized Path Strings & Depth in Tree",
        "Given `(node_id, parent_id, label)` rows (`parent_id` is `None` for root) and `root_id`, use `WITH RECURSIVE` to return sorted `[(node_id, depth, '/'.join_path)]` starting with `depth = 0` at `root_id`.",
        "sql_tree_materialized_paths",
        [
            "rows = [(1,None,'root'),(2,1,'src'),(3,2,'app.py'),(4,1,'docs')]; assert sql_tree_materialized_paths(rows, 1) == [(1,0,'/root'),(2,1,'/root/src'),(3,2,'/root/src/app.py'),(4,1,'/root/docs')]",
            "assert sql_tree_materialized_paths([], 1) == []",
            "assert sql_tree_materialized_paths([(1,None,'r')], 99) == []",
            "assert sql_tree_materialized_paths([(1,None,'a'),(2,1,'b')], 2) == [(2,0,'/b')]",
        ],
        (
            "1. Anchor the recursive CTE at `id = ?` with `(id, 0, '/' || label)`.\n"
            "2. Index `parent_id` and extend children with `(c.id, p.depth + 1, p.path || '/' || c.label)`.\n"
            "3. Handle missing root IDs and empty node lists cleanly.\n"
            "4. Complexity: O(N log N) time and O(N * depth) path string space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_tree_materialized_paths(\n"
            "    nodes: List[Tuple[int, Optional[int], str]],\n"
            "    root_id: int,\n"
            ") -> List[Tuple[int, int, str]]:\n"
            '    """Build depth and materialized /-separated paths via SQLite WITH RECURSIVE."""\n'
            "    if not nodes:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE t(id INTEGER PRIMARY KEY, pid INTEGER, lbl TEXT)')\n"
            "    conn.execute('CREATE INDEX idx_tp ON t(pid)')\n"
            "    conn.executemany('INSERT INTO t VALUES (?, ?, ?)', nodes)\n"
            "    q = (\n"
            "        'WITH RECURSIVE tr(id, d, path) AS ('\n"
            "        \"  SELECT id, 0, '/' || lbl FROM t WHERE id = ? \"\n"
            "        '  UNION ALL '\n"
            "        \"  SELECT t.id, tr.d + 1, tr.path || '/' || t.lbl FROM t JOIN tr ON t.pid = tr.id\"\n"
            "        ') SELECT id, d, path FROM tr ORDER BY id'\n"
            "    )\n"
            "    out = [(int(i), int(d), str(p)) for i, d, p in conn.execute(q, (root_id,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_outlier_iqr_fence",
        "SQLite Outlier Fence: Detect Values Beyond Mean +/- 2*Mean-Abs-Deviation",
        "Given `(item_id, score)` float rows, compute the dataset mean and Mean Absolute Deviation (MAD) in SQLite CTEs, and return sorted `item_id`s where `ABS(score - mu) > 2.0 * mad` (and `mad > 0`).",
        "sql_mad_outliers",
        [
            "rows = [(1,10.0),(2,10.0),(3,10.0),(4,10.0),(5,100.0)]; assert sql_mad_outliers(rows) == [5]",
            "assert sql_mad_outliers([(1,5.0),(2,5.0),(3,5.0)]) == []",
            "assert sql_mad_outliers([]) == []",
            "assert sql_mad_outliers([(1,1.0),(2,2.0)]) == []",
        ],
        (
            "1. Compute global mean `mu = AVG(score)` in a `stats` CTE, then compute `mad = AVG(ABS(score - mu))` in a second CTE.\n"
            "2. Filter `mad > 0 AND ABS(score - mu) > 2.0 * mad` to flag severe anomalies without using external statistics libraries.\n"
            "3. Handle constant populations (`mad == 0`) and empty lists.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_mad_outliers(rows: List[Tuple[int, float]]) -> List[int]:\n"
            '    """Flag item_ids exceeding 2x Mean Absolute Deviation from mean in SQLite."""\n'
            "    if len(rows) < 3:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE pts(id INTEGER PRIMARY KEY, x REAL)')\n"
            "    conn.executemany('INSERT INTO pts VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH st AS (SELECT AVG(x) AS mu FROM pts), '\n"
            "        'dev AS (SELECT AVG(ABS(p.x - st.mu)) AS mad, st.mu FROM pts p, st) '\n"
            "        'SELECT p.id FROM pts p, dev WHERE dev.mad > 0 AND ABS(p.x - dev.mu) > 2.0 * dev.mad ORDER BY p.id'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_pair_cooccurrence",
        "SQLite Basket Co-Occurrence: Top Frequently Bought Together Pairs",
        "Given `(order_id, sku)` line items, find distinct item pairs `(sku_a, sku_b)` (`sku_a < sku_b`) appearing in the same `order_id`, returning `[(sku_a, sku_b, co_count)]` sorted by `(-co_count, sku_a, sku_b)`.",
        "sql_cooccurrence_pairs",
        [
            "items = [(1,'a'),(1,'b'),(1,'b'),(2,'a'),(2,'b'),(2,'c')]; assert sql_cooccurrence_pairs(items) == [('a','b',2),('a','c',1),('b','c',1)]",
            "assert sql_cooccurrence_pairs([(1,'only')]) == []",
            "assert sql_cooccurrence_pairs([]) == []",
            "assert sql_cooccurrence_pairs([(1,'x'),(1,'y'),(2,'x'),(2,'y')]) == [('x','y',2)]",
        ],
        (
            "1. Deduplicate `(order_id, sku)` first so duplicate quantities inside one basket never inflate co-occurrence counts.\n"
            "2. Self-join `uniq a JOIN uniq b ON a.oid = b.oid AND a.sku < b.sku` to generate canonical undirected pairs.\n"
            "3. Group by `(a.sku, b.sku)` and sort deterministically by `cnt DESC, a.sku, b.sku`.\n"
            "4. Complexity: O(sum(basket_size^2)) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_cooccurrence_pairs(items: List[Tuple[int, str]]) -> List[Tuple[str, str, int]]:\n"
            '    """Count co-occurring distinct SKU pairs across orders in SQLite."""\n'
            "    if len(items) < 2:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ord(oid INTEGER, sku TEXT)')\n"
            "    conn.executemany('INSERT INTO ord VALUES (?, ?)', items)\n"
            "    q = (\n"
            "        'WITH uniq AS (SELECT DISTINCT oid, sku FROM ord) '\n"
            "        'SELECT a.sku, b.sku, COUNT(*) AS c '\n"
            "        'FROM uniq a JOIN uniq b ON a.oid = b.oid AND a.sku < b.sku '\n"
            "        'GROUP BY a.sku, b.sku ORDER BY c DESC, a.sku, b.sku'\n"
            "    )\n"
            "    out = [(str(x), str(y), int(c)) for x, y, c in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_conditional_constraint_conflict_resolution",
        "SQLite Merge Priority: Prefer Non-Null Override Over Base Defaults",
        "Given `defaults: list[tuple[str, str | None]]` and `overrides: list[tuple[str, str | None]]` `(key, val)`, merge both in SQLite using `FULL OUTER JOIN` emulation (`LEFT JOIN` union right-only) + `COALESCE(override.val, default.val)` sorted by `key`.",
        "sql_coalesce_config_merge",
        [
            "assert sql_coalesce_config_merge([('a','1'),('b',None)], [('a','2'),('c','3')]) == [('a','2'),('b',None),('c','3')]",
            "assert sql_coalesce_config_merge([('a','1')], [('a',None)]) == [('a','1')]",
            "assert sql_coalesce_config_merge([], []) == []",
            "assert sql_coalesce_config_merge([], [('k','v')]) == [('k','v')]",
        ],
        (
            "1. Full outer join merges keys unique to `defaults`, keys unique to `overrides`, and shared keys.\n"
            "2. SQLite 3.39+ supports `FULL OUTER JOIN`, OR `UNION` of keys with `LEFT JOIN` against both tables + `COALESCE(o.val, d.val)` works everywhere.\n"
            "3. Preserve `None` when both sides lack a non-null value; handle empty inputs cleanly.\n"
            "4. Complexity: O((N + M) log(N + M)) time and O(N + M) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_coalesce_config_merge(\n"
            "    defaults: List[Tuple[str, Optional[str]]],\n"
            "    overrides: List[Tuple[str, Optional[str]]],\n"
            ") -> List[Tuple[str, Optional[str]]]:\n"
            '    """Merge default and override KV tables using SQLite key union + COALESCE."""\n'
            "    if not defaults and not overrides:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE def_t(k TEXT PRIMARY KEY, v TEXT)')\n"
            "    conn.execute('CREATE TABLE ovr_t(k TEXT PRIMARY KEY, v TEXT)')\n"
            "    conn.executemany('INSERT OR REPLACE INTO def_t VALUES (?, ?)', defaults)\n"
            "    conn.executemany('INSERT OR REPLACE INTO ovr_t VALUES (?, ?)', overrides)\n"
            "    q = (\n"
            "        'WITH keys AS (SELECT k FROM def_t UNION SELECT k FROM ovr_t) '\n"
            "        'SELECT keys.k, COALESCE(o.v, d.v) FROM keys '\n"
            "        'LEFT JOIN def_t d ON d.k = keys.k LEFT JOIN ovr_t o ON o.k = keys.k ORDER BY keys.k'\n"
            "    )\n"
            "    out = [(str(k), None if v is None else str(v)) for k, v in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_recursive_cte_topological_levels",
        "SQLite Recursive CTE: Longest Path Level Assignment in DAG",
        "Given vertices `0..n-1` and directed DAG edges `[(u, v), ...]`, use a SQLite `WITH RECURSIVE` query computing source nodes (`in_degree = 0`) at level `0` and taking `MAX(level)` per vertex to return `[level_0, ..., level_{n-1}]`.",
        "sql_dag_longest_levels",
        [
            "assert sql_dag_longest_levels(4, [(0,1),(0,2),(1,3),(2,3)]) == [0, 1, 1, 2]",
            "assert sql_dag_longest_levels(4, [(0,3),(0,1),(1,2),(2,3)]) == [0, 1, 2, 3]",
            "assert sql_dag_longest_levels(2, []) == [0, 0]",
            "assert sql_dag_longest_levels(0, []) == []",
        ],
        (
            "1. Every node with no incoming edges starts at `level = 0`.\n"
            "2. Recursive step walks outgoing edges `(u -> v)` emitting `(v, lvl + 1)` capped at `lvl < n` for safety, then `MAX(lvl)` grouped by node ID yields exact longest-path depth!\n"
            "3. Handle disconnected nodes and `n == 0` cleanly.\n"
            "4. Complexity: O(N * E) bounded DAG expansion and O(N + E) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_dag_longest_levels(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Compute longest-path topological level per DAG vertex in SQLite."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE nodes(id INTEGER PRIMARY KEY)')\n"
            "    conn.execute('CREATE TABLE e(u INTEGER, v INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_eu ON e(u)')\n"
            "    conn.executemany('INSERT INTO nodes VALUES (?)', [(i,) for i in range(n)])\n"
            "    conn.executemany('INSERT INTO e VALUES (?, ?)', edges)\n"
            "    q = (\n"
            "        'WITH RECURSIVE lv(id, d) AS ('\n"
            "        '  SELECT n.id, 0 FROM nodes n WHERE NOT EXISTS (SELECT 1 FROM e WHERE e.v = n.id) '\n"
            "        '  UNION '\n"
            "        '  SELECT e.v, lv.d + 1 FROM lv JOIN e ON e.u = lv.id WHERE lv.d < ?'\n"
            "        ') SELECT id, MAX(d) FROM lv GROUP BY id ORDER BY id'\n"
            "    )\n"
            "    out = [int(r[1]) for r in conn.execute(q, (n,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_bitmask_flags_aggregate",
        "SQLite Bitwise Flags: Group Permissions Aggregate via BIT_OR Emulation",
        "Given `(role, bit_mask)` permission rows (positive powers of 2 like `1, 2, 4, 8`), compute the combined permission bitmask per `role` in pure SQLite using `SUM(DISTINCT bit_mask)` across individual bit masks, returning sorted `[(role, combined_mask)]`.",
        "sql_role_bitmasks",
        [
            "assert sql_role_bitmasks([('admin',1),('admin',4),('admin',1),('dev',2),('dev',4)]) == [('admin',5),('dev',6)]",
            "assert sql_role_bitmasks([('a',0)]) == [('a',0)]",
            "assert sql_role_bitmasks([]) == []",
            "assert sql_role_bitmasks([('r',1),('r',2),('r',4),('r',8)]) == [('r',15)]",
        ],
        (
            "1. When input flags are distinct single-bit powers of 2 (including `0`), deduplicating `(role, mask)` via `SELECT DISTINCT role, mask` makes bitwise OR identical to `SUM(mask)` in SQLite!\n"
            "2. Use `SUM(mask)` over distinct `(role, bit)` pairs extracted for general integer masks `(mask & (1 << b)) > 0` across bits `0..30` via a 31-row CTE so even overlapping multi-bit masks like `3 | 6 = 7` work accurately!\n"
            "3. Handle `0` masks and empty logs cleanly.\n"
            "4. Complexity: O(N * 31) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_role_bitmasks(rows: List[Tuple[str, int]]) -> List[Tuple[str, int]]:\n"
            '    """Compute exact bitwise OR of integer permission masks per role inside SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE perm(role TEXT, mask INTEGER)')\n"
            "    conn.executemany('INSERT INTO perm VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH RECURSIVE bits(b, p2) AS (SELECT 0, 1 UNION ALL SELECT b + 1, p2 * 2 FROM bits WHERE b < 30), '\n"
            "        'roles AS (SELECT DISTINCT role FROM perm), '\n"
            "        'hit AS (SELECT DISTINCT perm.role, bits.p2 FROM perm JOIN bits ON (perm.mask & bits.p2) > 0) '\n"
            "        'SELECT r.role, COALESCE(SUM(h.p2), 0) FROM roles r LEFT JOIN hit h ON r.role = h.role GROUP BY r.role ORDER BY r.role'\n"
            "    )\n"
            "    out = [(str(r), int(m)) for r, m in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_streak_budget_partition",
        "SQLite Window Greedy Check: Flag Items Whose Cumulative Cost Exceeds Budget",
        "Given `(priority, item_id, cost)` items (`cost > 0`) and integer `budget >= 0`, compute running cost `SUM(cost) OVER (ORDER BY priority ASC, item_id ASC ROWS UNBOUNDED PRECEDING)` and return selected `item_id`s in priority order whose running sum stays `<= budget`.",
        "sql_budget_prefix_items",
        [
            "assert sql_budget_prefix_items([(2,'b',30),(1,'a',20),(3,'c',60)], 50) == ['a', 'b']",
            "assert sql_budget_prefix_items([(1,'a',10)], 5) == []",
            "assert sql_budget_prefix_items([], 100) == []",
            "assert sql_budget_prefix_items([(1,'x',10),(1,'a',10)], 10) == ['a']",
        ],
        (
            "1. Order items deterministically by `(priority ASC, item_id ASC)` inside `SUM(cost) OVER (... ROWS UNBOUNDED PRECEDING)`.\n"
            "2. Retain rows with `running_cost <= budget` in the exact ordered sequence.\n"
            "3. Handle tie-breaking by `item_id`, `budget == 0`, and empty candidate lists.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_budget_prefix_items(items: List[Tuple[int, str, int]], budget: int) -> List[str]:\n"
            '    """Select highest-priority prefix of items fitting within budget in SQLite."""\n'
            "    if not items or budget <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE it(prio INTEGER, id TEXT, cost INTEGER)')\n"
            "    conn.executemany('INSERT INTO it VALUES (?, ?, ?)', items)\n"
            "    q = (\n"
            "        'WITH run AS ('\n"
            "        '  SELECT prio, id, SUM(cost) OVER (ORDER BY prio ASC, id ASC ROWS UNBOUNDED PRECEDING) AS tot FROM it'\n"
            "        ') SELECT id FROM run WHERE tot <= ? ORDER BY prio ASC, id ASC'\n"
            "    )\n"
            "    out = [str(r[0]) for r in conn.execute(q, (budget,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_json_remove_redact_keys",
        "SQLite JSON1 `json_remove`: Bulk Scrub Sensitive Nested Fields",
        "Given JSON records `docs: list[str]`, scrub `$.token`, `$.auth.secret`, and `$.password` directly inside SQLite using `json_remove(doc, '$.token', '$.auth.secret', '$.password')`, returning parsed dicts in original order.",
        "sql_redact_json_fields",
        [
            "res = sql_redact_json_fields(['{\"u\":\"a\",\"token\":\"s\",\"auth\":{\"secret\":\"k\",\"id\":1}}']); assert res == [{'u':'a','auth':{'id':1}}]",
            "assert sql_redact_json_fields(['{\"password\":\"123\"}']) == [{}]",
            "assert sql_redact_json_fields([]) == []",
            "assert sql_redact_json_fields(['{\"safe\":true}']) == [{'safe':True}]",
        ],
        (
            "1. SQLite `json_remove(doc, path1, path2, ...)` safely deletes specified JSON paths if present and acts as a no-op if a path is absent.\n"
            "2. Preserve original list order using explicit `idx INTEGER PRIMARY KEY`.\n"
            "3. Handle objects where all keys are removed (`{}`) and empty batches cleanly.\n"
            "4. Complexity: O(N * L) time and O(N * L) space."
        ),
        (
            "import json\n"
            "import sqlite3\n"
            "from typing import Any, Dict, List\n\n\n"
            "def sql_redact_json_fields(docs: List[str]) -> List[Dict[str, Any]]:\n"
            '    """Scrub secret JSON paths across rows using SQLite json_remove()."""\n'
            "    if not docs:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE logs(idx INTEGER PRIMARY KEY, doc TEXT)')\n"
            "    conn.executemany('INSERT INTO logs VALUES (?, ?)', list(enumerate(docs)))\n"
            "    q = \"SELECT json_remove(doc, '$.token', '$.auth.secret', '$.password') FROM logs ORDER BY idx\"\n"
            "    out = [json.loads(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_max_zero_gap",
        "SQLite Window Bucketing: Histogram Counts Into Equal-Width Integer Bins",
        "Given integers `values: list[int]` and `bin_width >= 1`, compute `bin_start = (val // bin_width) * bin_width` (Python floor semantics using SQL `CAST(FLOOR...)` or `CASE WHEN val >= 0`) and return sorted `[(bin_start, count)]`.",
        "sql_histogram_bins",
        [
            "assert sql_histogram_bins([0,3,9,10,19,20], 10) == [(0,3),(10,2),(20,1)]",
            "assert sql_histogram_bins([-1, 0, 1], 10) == [(-10,1),(0,2)]",
            "assert sql_histogram_bins([], 5) == []",
            "assert sql_histogram_bins([7], 1) == [(7,1)]",
        ],
        (
            "1. Important SQLite integer-division pitfall: SQL `a / b` truncates toward zero (`-1 / 10 == 0`) rather than flooring (`-1 // 10 == -1`)!\n"
            "2. Fix negative numbers in SQL via `CASE WHEN v >= 0 OR v % ? = 0 THEN (v / ?) * ? ELSE ((v / ?) - 1) * ? END` so bins match mathematical floor division consistently.\n"
            "3. Guard `bin_width <= 0` and empty inputs.\n"
            "4. Complexity: O(N log B) time for `B` bins and O(B) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_histogram_bins(values: List[int], bin_width: int) -> List[Tuple[int, int]]:\n"
            '    """Bucket integers into floor-aligned histogram bins of width bin_width in SQLite."""\n'
            "    if not values or bin_width <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE v(x INTEGER)')\n"
            "    conn.executemany('INSERT INTO v VALUES (?)', [(x,) for x in values])\n"
            "    w = int(bin_width)\n"
            "    expr = f'CASE WHEN x >= 0 OR x % {w} = 0 THEN (x / {w}) * {w} ELSE ((x / {w}) - 1) * {w} END'\n"
            "    out = [(int(b), int(c)) for b, c in conn.execute(f'SELECT {expr} AS bin, COUNT(*) FROM v GROUP BY bin ORDER BY bin').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_pair_rank_dense_tie_aware",
        "SQLite Window Tie-Handling: Competition Rank vs Dense Rank Comparison",
        "Given `(name, score)` pairs, return sorted `(name, score, rank, dense_rank)` ordered by `(score DESC, name ASC)` using SQLite `RANK()` and `DENSE_RANK()` windows.",
        "sql_rank_and_dense_rank",
        [
            "assert sql_rank_and_dense_rank([('a',100),('b',100),('c',80)]) == [('a',100,1,1),('b',100,1,1),('c',80,3,2)]",
            "assert sql_rank_and_dense_rank([]) == []",
            "assert sql_rank_and_dense_rank([('x',10)]) == [('x',10,1,1)]",
            "assert sql_rank_and_dense_rank([('b',50),('a',50),('c',50)]) == [('a',50,1,1),('b',50,1,1),('c',50,1,1)]",
        ],
        (
            "1. Both `RANK()` and `DENSE_RANK()` share `OVER (ORDER BY score DESC)` while final result rows break ties deterministically with `ORDER BY score DESC, name ASC`.\n"
            "2. Note why outer `ORDER BY` stays separate from the window `ORDER BY`: including `name` inside `RANK() OVER (...)` would assign unique ranks instead of tied ranks!\n"
            "3. Handle all-tied sets, singletons, and empty inputs cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_rank_and_dense_rank(rows: List[Tuple[str, int]]) -> List[Tuple[str, int, int, int]]:\n"
            '    """Return (name, score, RANK, DENSE_RANK) preserving ties cleanly in SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE sc(name TEXT, val INTEGER)')\n"
            "    conn.executemany('INSERT INTO sc VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'SELECT name, val, RANK() OVER (ORDER BY val DESC), '\n"
            "        '  DENSE_RANK() OVER (ORDER BY val DESC) '\n"
            "        'FROM sc ORDER BY val DESC, name ASC'\n"
            "    )\n"
            "    out = [(str(n), int(v), int(r), int(d)) for n, v, r, d in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_sliding_top2_sum_or_agg",
        "SQLite Correlated Top-K Sum: Top-2 Scores per Category",
        "Given `(category, score)` rows, compute the sum of the top 2 highest individual scores per `category` (or all scores if fewer than 2 exist) using `ROW_NUMBER()` and return sorted `[(category, top2_sum)]`.",
        "sql_top2_sum_per_category",
        [
            "assert sql_top2_sum_per_category([('a',10),('a',30),('a',20),('b',7)]) == [('a',50),('b',7)]",
            "assert sql_top2_sum_per_category([]) == []",
            "assert sql_top2_sum_per_category([('x',5),('x',5),('x',5)]) == [('x',10)]",
            "assert sql_top2_sum_per_category([('z',-1),('z',-5),('z',2)]) == [('z',1)]",
        ],
        (
            "1. Rank rows within each `category` descending by `score` using `ROW_NUMBER()` (not `DENSE_RANK()`, so identical top scores like `(5, 5, 5)` contribute exactly 2 entries `10`!).\n"
            "2. Filter `rn <= 2` and `SUM(score)` grouped by `category`.\n"
            "3. Handle single-item categories, negative scores, and empty inputs.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_top2_sum_per_category(rows: List[Tuple[str, int]]) -> List[Tuple[str, int]]:\n"
            '    """Sum top-2 individual scores per category via SQLite ROW_NUMBER()."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE t(cat TEXT, s INTEGER)')\n"
            "    conn.executemany('INSERT INTO t VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH r AS (SELECT cat, s, ROW_NUMBER() OVER (PARTITION BY cat ORDER BY s DESC) AS rn FROM t) '\n"
            "        'SELECT cat, SUM(s) FROM r WHERE rn <= 2 GROUP BY cat ORDER BY cat'\n"
            "    )\n"
            "    out = [(str(c), int(s)) for c, s in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_fts5_phrase_vs_near_query",
        "SQLite FTS5 NEAR Proximity Search: Match Words Within Distance K",
        "Given `(doc_id, text)` documents, index into FTS5 and run a proximity `NEAR(term_a term_b, max_dist)` query returning matching `doc_id`s sorted ascending.",
        "sql_fts5_near_search",
        [
            "docs = [(1,'alpha one two beta'),(2,'alpha one two three four beta')]; assert sql_fts5_near_search(docs, 'alpha', 'beta', 2) == [1]",
            "docs = [(1,'alpha beta')]; assert sql_fts5_near_search(docs, 'alpha', 'beta', 0) == [1]",
            "assert sql_fts5_near_search([], 'a', 'b', 3) == []",
            "assert sql_fts5_near_search([(1,'hello world')], 'hello', 'missing', 5) == []",
        ],
        (
            "1. FTS5 `NEAR(t1 t2, k)` matches documents where `t1` and `t2` appear separated by at most `k` intervening tokens in either order.\n"
            "2. Sanitize both query words to safe alphanumeric identifiers before embedding inside `NEAR(...)`.\n"
            "3. Handle `max_dist == 0`, empty corpora, and missing terms.\n"
            "4. Complexity: O(N) indexing and O(H log H) proximity posting-list intersection."
        ),
        (
            "import re\n"
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_fts5_near_search(docs: List[Tuple[int, str]], word_a: str, word_b: str, max_dist: int) -> List[int]:\n"
            '    """Match documents where word_a and word_b occur within max_dist tokens via FTS5 NEAR."""\n'
            "    a = re.sub(r'[^A-Za-z0-9_]', '', word_a)\n"
            "    b = re.sub(r'[^A-Za-z0-9_]', '', word_b)\n"
            "    if not docs or not a or not b or max_dist < 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE VIRTUAL TABLE d USING fts5(id UNINDEXED, body)')\n"
            "    conn.executemany('INSERT INTO d(id, body) VALUES (?, ?)', docs)\n"
            "    expr = f'NEAR({a} {b}, {int(max_dist)})'\n"
            "    out = [int(r[0]) for r in conn.execute('SELECT id FROM d WHERE d MATCH ? ORDER BY id', (expr,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_ewma_or_centered_avg",
        "SQLite Centered Smoothing Window: 3-Point Symmetric Moving Average",
        "Given chronological `(idx, val)` observations, smooth noise using `ROUND(AVG(val) OVER (ORDER BY idx ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING), 3)` and return `[(idx, smoothed)]` ordered by `idx`.",
        "sql_centered_3_smooth",
        [
            "assert sql_centered_3_smooth([(1,10),(2,40),(3,10)]) == [(1,25.0),(2,20.0),(3,25.0)]",
            "assert sql_centered_3_smooth([(1,7)]) == [(1,7.0)]",
            "assert sql_centered_3_smooth([]) == []",
            "assert sql_centered_3_smooth([(2,3),(1,1)]) == [(1,2.0),(2,2.0)]",
        ],
        (
            "1. Centered smoothing evaluates `ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING` over `ORDER BY idx`.\n"
            "2. At the left and right boundaries (`idx=1` and `idx=N`), SQLite automatically narrows the frame to 2 available neighbors (or 1 for a singleton).\n"
            "3. Handle unsorted indices and empty series cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_centered_3_smooth(points: List[Tuple[int, float]]) -> List[Tuple[int, float]]:\n"
            '    """Apply 3-point centered moving average smoothing via SQLite window frame."""\n'
            "    if not points:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE sig(i INTEGER, v REAL)')\n"
            "    conn.executemany('INSERT INTO sig VALUES (?, ?)', points)\n"
            "    q = 'SELECT i, ROUND(AVG(v) OVER (ORDER BY i ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING), 3) FROM sig ORDER BY i'\n"
            "    out = [(int(i), float(s)) for i, s in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_intersect_common_users",
        "SQLite Set Intersection: Active Users Present in Every Required Segment",
        "Given `(segment, user_id)` memberships and `required_segments: list[str]`, return sorted `user_id`s belonging to ALL required segments (returning `[]` if `required_segments` is empty).",
        "sql_users_in_all_segments",
        [
            "rows = [('beta','u1'),('pro','u1'),('beta','u2'),('pro','u3')]; assert sql_users_in_all_segments(rows, ['beta','pro']) == ['u1']",
            "assert sql_users_in_all_segments([('a','u1')], ['a','missing']) == []",
            "assert sql_users_in_all_segments([('a','u1')], []) == []",
            "assert sql_users_in_all_segments([('a','u1'),('a','u1')], ['a']) == ['u1']",
        ],
        (
            "1. Relational division invariant: filter memberships to `segment IN (...)`, group by `user_id`, and retain only users with `COUNT(DISTINCT segment) = len(unique_required)`.\n"
            "2. Deduplicate `required_segments` first so duplicates in the filter list do not mismatch `COUNT(DISTINCT)`.\n"
            "3. Handle missing segments and empty filter lists cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_users_in_all_segments(rows: List[Tuple[str, str]], required: List[str]) -> List[str]:\n"
            '    """Perform relational division to find users present in every required segment."""\n'
            "    uniq_req = sorted(set(required))\n"
            "    if not rows or not uniq_req:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE mem(seg TEXT, uid TEXT)')\n"
            "    conn.execute('CREATE TABLE req(seg TEXT PRIMARY KEY)')\n"
            "    conn.executemany('INSERT INTO mem VALUES (?, ?)', rows)\n"
            "    conn.executemany('INSERT INTO req VALUES (?)', [(s,) for s in uniq_req])\n"
            "    q = (\n"
            "        'SELECT m.uid FROM mem m JOIN req r ON m.seg = r.seg '\n"
            "        'GROUP BY m.uid HAVING COUNT(DISTINCT m.seg) = ? ORDER BY m.uid'\n"
            "    )\n"
            "    out = [str(x[0]) for x in conn.execute(q, (len(uniq_req),)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_delta_from_group_mean",
        "SQLite Window Baseline: Score Deviation From Category Mean",
        "Given `(category, item, score)` tuples, use `AVG(score) OVER (PARTITION BY category)` to compute `round(score - cat_avg, 2)` for every item, returning sorted `[(category, item, delta)]`.",
        "sql_deviation_from_cat_mean",
        [
            "assert sql_deviation_from_cat_mean([('a','x',10),('a','y',20),('b','z',5)]) == [('a','x',-5.0),('a','y',5.0),('b','z',0.0)]",
            "assert sql_deviation_from_cat_mean([]) == []",
            "assert sql_deviation_from_cat_mean([('k','m',7)]) == [('k','m',0.0)]",
            "assert sql_deviation_from_cat_mean([('a','x',1),('a','y',1)]) == [('a','x',0.0),('a','y',0.0)]",
        ],
        (
            "1. Window aggregate `AVG(score * 1.0) OVER (PARTITION BY cat)` attaches each category's baseline mean onto every item row without collapsing detail rows.\n"
            "2. Subtract the window mean from each item's score and sort by `(cat, item)`.\n"
            "3. Handle singletons (deviation `0.0`) and empty datasets.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_deviation_from_cat_mean(rows: List[Tuple[str, str, int]]) -> List[Tuple[str, str, float]]:\n"
            '    """Compute each item score deviation from its category mean via SQLite window AVG."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE sc(cat TEXT, item TEXT, val INTEGER)')\n"
            "    conn.executemany('INSERT INTO sc VALUES (?, ?, ?)', rows)\n"
            "    q = 'SELECT cat, item, ROUND(val - AVG(val * 1.0) OVER (PARTITION BY cat), 2) FROM sc ORDER BY cat, item'\n"
            "    out = [(str(c), str(i), float(d)) for c, i, d in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_consecutive_diff_check",
        "SQLite Data Quality Audit: Detect Out-of-Order Timestamps per Stream",
        "Given `(stream_id, seq_no, ts)` log rows ordered by `seq_no`, use `LAG(ts) OVER (PARTITION BY stream_id ORDER BY seq_no)` to detect streams containing any monotonic regression (`ts < prev_ts`), returning sorted offending `stream_id`s.",
        "sql_detect_clock_regressions",
        [
            "rows = [('s1',1,100),('s1',2,95),('s2',1,10),('s2',2,20)]; assert sql_detect_clock_regressions(rows) == ['s1']",
            "assert sql_detect_clock_regressions([('s1',1,10),('s1',2,10)]) == []",
            "assert sql_detect_clock_regressions([]) == []",
            "assert sql_detect_clock_regressions([('s',1,5)]) == []",
        ],
        (
            "1. Partition by `stream_id` and order by sequence number `seq_no` so `LAG(ts)` retrieves the preceding sequence timestamp.\n"
            "2. Filter `WHERE prev_ts IS NOT NULL AND ts < prev_ts` and collect `SELECT DISTINCT stream_id`.\n"
            "3. Equal timestamps (`ts == prev_ts`) are monotonic non-decreasing and allowed.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_detect_clock_regressions(rows: List[Tuple[str, int, int]]) -> List[str]:\n"
            '    """Detect stream_ids where timestamp regresses along ascending seq_no."""\n'
            "    if len(rows) < 2:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE log(sid TEXT, seq INTEGER, ts INTEGER)')\n"
            "    conn.executemany('INSERT INTO log VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH c AS (SELECT sid, ts, LAG(ts) OVER (PARTITION BY sid ORDER BY seq) AS pts FROM log) '\n"
            "        'SELECT DISTINCT sid FROM c WHERE pts IS NOT NULL AND ts < pts ORDER BY sid'\n"
            "    )\n"
            "    out = [str(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_top_k_per_day_tie_break",
        "SQLite Window Tie-Free Deduplication: Collapse Duplicate Webhook IDs Keeping Earliest",
        "Given `(event_id, received_ts, payload)` webhook deliveries, deduplicate by `event_id` keeping ONLY the earliest arrival (`ORDER BY received_ts ASC, rowid ASC`) and return `[(event_id, received_ts, payload)]` ordered by `received_ts`.",
        "sql_dedup_earliest_webhook",
        [
            "rows = [('e1',20,'dup'),('e1',10,'first'),('e2',15,'ok')]; assert sql_dedup_earliest_webhook(rows) == [('e1',10,'first'),('e2',15,'ok')]",
            "assert sql_dedup_earliest_webhook([]) == []",
            "assert sql_dedup_earliest_webhook([('e1',5,'a'),('e1',5,'b')]) == [('e1',5,'a')]",
            "assert sql_dedup_earliest_webhook([('e9',1,'x')]) == [('e9',1,'x')]",
        ],
        (
            "1. Use `ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ts ASC, rowid ASC)` to preserve exact first-seen order when timestamps tie.\n"
            "2. Filter `rn = 1` and sort surviving events chronologically (`ORDER BY ts, event_id`).\n"
            "3. Handle empty deliveries and simultaneous duplicate IDs cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_dedup_earliest_webhook(rows: List[Tuple[str, int, str]]) -> List[Tuple[str, int, str]]:\n"
            '    """Deduplicate webhook deliveries keeping earliest arrival per event_id."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE wh(eid TEXT, ts INTEGER, body TEXT)')\n"
            "    conn.executemany('INSERT INTO wh VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH r AS (SELECT eid, ts, body, ROW_NUMBER() OVER (PARTITION BY eid ORDER BY ts ASC, rowid ASC) AS rn FROM wh) '\n"
            "        'SELECT eid, ts, body FROM r WHERE rn = 1 ORDER BY ts ASC, eid ASC'\n"
            "    )\n"
            "    out = [(str(e), int(t), str(b)) for e, t, b in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_index_selective_vs_scan_cardinality",
        "SQLite ANALYZE & sqlite_stat1: Collect Table/Index Cardinality Statistics",
        "Insert `rows: list[tuple[int, str]]` `(id, category)` into an indexed table `items`, run `ANALYZE`, read `sqlite_stat1`, and return `(has_stat1_rows, indexed_stat_strings)`.",
        "sql_analyze_index_stats",
        [
            "ok, stats = sql_analyze_index_stats([(1,'a'),(2,'a'),(3,'b'),(4,'c')]); assert ok is True and len(stats) >= 1",
            "ok, stats = sql_analyze_index_stats([(1,'x')]); assert ok is True and any('idx_cat' in s for s in stats)",
            "ok, stats = sql_analyze_index_stats([]); assert ok is False and stats == []",
            "ok, _ = sql_analyze_index_stats([(1,'a'),(2,'a')]); assert isinstance(ok, bool)",
        ],
        (
            "1. Running `ANALYZE` populates SQLite's `sqlite_stat1(tbl, idx, stat)` metadata with approximate row count and average selectivity per index prefix column.\n"
            "2. Note that `ANALYZE` only emits rows into `sqlite_stat1` when the table is non-empty!\n"
            "3. Guard empty tables before reading `sqlite_stat1` (which does not even exist prior to `ANALYZE`).\n"
            "4. Complexity: O(N log N) analysis scan and O(I) stat rows."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_analyze_index_stats(rows: List[Tuple[int, str]]) -> Tuple[bool, List[str]]:\n"
            '    """Run SQLite ANALYZE on indexed table and inspect sqlite_stat1 selectivity stats."""\n'
            "    if not rows:\n"
            "        return (False, [])\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE items(id INTEGER PRIMARY KEY, cat TEXT)')\n"
            "    conn.execute('CREATE INDEX idx_cat ON items(cat)')\n"
            "    conn.executemany('INSERT INTO items VALUES (?, ?)', rows)\n"
            "    conn.execute('ANALYZE')\n"
            "    res = [f'{idx}:{stat}' for _t, idx, stat in conn.execute('SELECT tbl, idx, stat FROM sqlite_stat1 ORDER BY idx').fetchall()]\n"
            "    conn.close()\n"
            "    return (len(res) > 0, res)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_churn_and_reactivation",
        "SQLite Monthly Active Cohorts: Classify New vs Retained vs Resurrected Users",
        "Given active `(user_id, month_idx)` pairs and target `month`, classify every active user in `month` as `'new'` (`month == min_month`), `'retained'` (also active in `month - 1`), or `'resurrected'` (active earlier `< month - 1` but NOT in `month - 1`), returning `(new_cnt, retained_cnt, resurrected_cnt)`.",
        "sql_classify_monthly_actives",
        [
            "ev = [('u1',1),('u1',2),('u2',1),('u2',3),('u3',3),('u1',3)]; assert sql_classify_monthly_actives(ev, 3) == (1, 1, 1)",
            "assert sql_classify_monthly_actives([('u1',1)], 1) == (1, 0, 0)",
            "assert sql_classify_monthly_actives([], 1) == (0, 0, 0)",
            "assert sql_classify_monthly_actives([('u1',1),('u1',2)], 5) == (0, 0, 0)",
        ],
        (
            "1. Pre-deduplicate `(user_id, month)` pairs so duplicate pings never double-count users.\n"
            "2. Join target-month users against `first_month` and check existence of `month - 1` via `EXISTS`.\n"
            "3. Partition cleanly into `'new'` (`first == M`), `'retained'` (`first < M` and active in `M - 1`), and `'resurrected'` (`first < M` and inactive in `M - 1`).\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_classify_monthly_actives(events: List[Tuple[str, int]], month: int) -> Tuple[int, int, int]:\n"
            '    """Classify target month active users into (new, retained, resurrected) in SQLite."""\n'
            "    if not events:\n"
            "        return (0, 0, 0)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE act(uid TEXT, m INTEGER)')\n"
            "    conn.executemany('INSERT INTO act VALUES (?, ?)', events)\n"
            "    q = (\n"
            "        'WITH u AS (SELECT DISTINCT uid, m FROM act), '\n"
            "        'fm AS (SELECT uid, MIN(m) AS first_m FROM u GROUP BY uid), '\n"
            "        'cur AS (SELECT u.uid, fm.first_m, EXISTS(SELECT 1 FROM u p WHERE p.uid=u.uid AND p.m=? - 1) AS prev '\n"
            "        '       FROM u JOIN fm ON u.uid=fm.uid WHERE u.m=?) '\n"
            "        'SELECT COALESCE(SUM(CASE WHEN first_m = ? THEN 1 ELSE 0 END), 0), '\n"
            "        '       COALESCE(SUM(CASE WHEN first_m < ? AND prev = 1 THEN 1 ELSE 0 END), 0), '\n"
            "        '       COALESCE(SUM(CASE WHEN first_m < ? AND prev = 0 THEN 1 ELSE 0 END), 0) FROM cur'\n"
            "    )\n"
            "    a, b, c = conn.execute(q, (month, month, month, month, month)).fetchone()\n"
            "    conn.close()\n"
            "    return (int(a), int(b), int(c))\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_max_balance",
        "SQLite Window Peak-to-Trough: Maximum Drawdown on Equity Curve",
        "Given chronological `(day, equity)` integer values, compute running peak `MAX(equity) OVER (ORDER BY day ROWS UNBOUNDED PRECEDING)` and return the maximum drawdown `MAX(running_peak - equity)` (`0` if non-decreasing or empty).",
        "sql_max_drawdown",
        [
            "assert sql_max_drawdown([(1,100),(2,120),(3,90),(4,110),(5,80),(6,130)]) == 40",
            "assert sql_max_drawdown([(1,10),(2,20),(3,30)]) == 0",
            "assert sql_max_drawdown([]) == 0",
            "assert sql_max_drawdown([(1,50)]) == 0",
        ],
        (
            "1. Invariant: maximum drawdown equals `max_t (max_{s <= t} equity[s] - equity[t])`.\n"
            "2. SQLite evaluates `MAX(eq) OVER (ORDER BY day ROWS UNBOUNDED PRECEDING) - eq` per day in one sorted scan, then `COALESCE(MAX(...), 0)` yields the worst peak-to-trough drop.\n"
            "3. Handle monotonically rising curves (`0`), singletons, and empty histories.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_max_drawdown(curve: List[Tuple[int, int]]) -> int:\n"
            '    """Compute peak-to-trough maximum equity drawdown via SQLite running MAX()."""\n'
            "    if len(curve) < 2:\n"
            "        return 0\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE eq(d INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO eq VALUES (?, ?)', curve)\n"
            "    q = (\n"
            "        'WITH dd AS (SELECT MAX(v) OVER (ORDER BY d ROWS UNBOUNDED PRECEDING) - v AS drop_val FROM eq) '\n"
            "        'SELECT COALESCE(MAX(drop_val), 0) FROM dd'\n"
            "    )\n"
            "    ans = int(conn.execute(q).fetchone()[0])\n"
            "    conn.close()\n"
            "    return ans\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_count_sliding_window_unique",
        "SQLite Subquery Correlation: Find Latest Price per Product Across Warehouses",
        "Given `(warehouse, sku, updated_ts, price)` quotes, return sorted `[(sku, min_latest_price)]` where each warehouse contributes ONLY its own latest quote (`MAX(updated_ts)`) per `sku`, then take the minimum price across warehouses for each `sku`.",
        "sql_min_latest_sku_price",
        [
            "rows = [('w1','A',1,10),('w1','A',2,50),('w2','A',1,30),('w2','B',5,12)]; assert sql_min_latest_sku_price(rows) == [('A',30),('B',12)]",
            "assert sql_min_latest_sku_price([]) == []",
            "assert sql_min_latest_sku_price([('w1','X',10,99)]) == [('X',99)]",
            "assert sql_min_latest_sku_price([('w1','X',1,100),('w1','X',2,80)]) == [('X',80)]",
        ],
        (
            "1. Two-stage aggregation: first isolate each `(warehouse, sku)`'s newest quote via `ROW_NUMBER() OVER (PARTITION BY wh, sku ORDER BY ts DESC, rowid DESC)` (`rn = 1`).\n"
            "2. Next group surviving latest quotes by `sku` and compute `MIN(price)`.\n"
            "3. This prevents stale expired prices (like `10` at `ts=1`) from beating active warehouse quotes.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_min_latest_sku_price(quotes: List[Tuple[str, str, int, int]]) -> List[Tuple[str, int]]:\n"
            '    """Compute minimum across warehouses of each warehouse latest price per SKU."""\n'
            "    if not quotes:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE qt(wh TEXT, sku TEXT, ts INTEGER, px INTEGER)')\n"
            "    conn.executemany('INSERT INTO qt VALUES (?, ?, ?, ?)', quotes)\n"
            "    q = (\n"
            "        'WITH latest AS ('\n"
            "        '  SELECT sku, px, ROW_NUMBER() OVER (PARTITION BY wh, sku ORDER BY ts DESC, rowid DESC) AS rn FROM qt'\n"
            "        ') SELECT sku, MIN(px) FROM latest WHERE rn = 1 GROUP BY sku ORDER BY sku'\n"
            "    )\n"
            "    out = [(str(s), int(p)) for s, p in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_quota_enforcement",
        "SQLite Trigger Quota Gate: Cap Active API Keys per Tenant at Max K",
        "Create `api_keys(key_id TEXT PRIMARY KEY, tenant TEXT)` with a `BEFORE INSERT` trigger enforcing at most `max_keys` keys per `tenant` (`SELECT CASE WHEN (SELECT COUNT(*) FROM api_keys WHERE tenant = NEW.tenant) >= ? THEN RAISE(ABORT, 'quota') END`). Attempt inserts and return `(accepted_count, rejected_count)`.",
        "sql_enforce_tenant_key_quota",
        [
            "assert sql_enforce_tenant_key_quota([('k1','t1'),('k2','t1'),('k3','t1'),('k4','t2')], 2) == (3, 1)",
            "assert sql_enforce_tenant_key_quota([('k1','t1'),('k2','t1')], 0) == (0, 2)",
            "assert sql_enforce_tenant_key_quota([], 5) == (0, 0)",
            "assert sql_enforce_tenant_key_quota([('k1','t1'),('k1','t1')], 5) == (1, 1)",
        ],
        (
            "1. Trigger-level quota enforcement guarantees invariants even across multiple application writers sharing the database.\n"
            "2. Index `api_keys(tenant)` so the trigger's `COUNT(*)` subquery runs in O(log N + K) rather than full scan.\n"
            "3. Catch `sqlite3.IntegrityError` for both quota aborts and duplicate `key_id` PK collisions.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_enforce_tenant_key_quota(keys: List[Tuple[str, str]], max_keys: int) -> Tuple[int, int]:\n"
            '    """Enforce per-tenant API key quota inside SQLite via BEFORE INSERT trigger."""\n'
            "    if not keys:\n"
            "        return (0, 0)\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE api_keys(id TEXT PRIMARY KEY, tenant TEXT NOT NULL)')\n"
            "    conn.execute('CREATE INDEX idx_ak_t ON api_keys(tenant)')\n"
            "    conn.execute(\n"
            "        f'CREATE TRIGGER trg_quota BEFORE INSERT ON api_keys BEGIN '\n"
            "        f'  SELECT CASE WHEN (SELECT COUNT(*) FROM api_keys WHERE tenant = NEW.tenant) >= {int(max_keys)} '\n"
            "        \"    THEN RAISE(ABORT, 'quota exceeded') END; \"\n"
            "        'END'\n"
            "    )\n"
            "    acc = 0\n"
            "    rej = 0\n"
            "    for kid, ten in keys:\n"
            "        try:\n"
            "            conn.execute('INSERT INTO api_keys VALUES (?, ?)', (kid, ten))\n"
            "            acc += 1\n"
            "        except sqlite3.IntegrityError:\n"
            "            rej += 1\n"
            "    conn.close()\n"
            "    return (acc, rej)\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_window_second_highest_per_dept",
        "SQLite Window NTH_VALUE / DENSE_RANK: Second Highest Distinct Value per Group",
        "Given `(dept, salary)` pairs, find the strictly second-highest DISTINCT salary per `dept` (`None` if fewer than 2 distinct salaries exist in that `dept`), returning sorted `[(dept, second_salary_or_none)]`.",
        "sql_second_highest_per_dept",
        [
            "assert sql_second_highest_per_dept([('a',100),('a',100),('a',80),('b',50)]) == [('a',80),('b',None)]",
            "assert sql_second_highest_per_dept([]) == []",
            "assert sql_second_highest_per_dept([('x',10),('x',10)]) == [('x',None)]",
            "assert sql_second_highest_per_dept([('d',1),('d',2),('d',3)]) == [('d',2)]",
        ],
        (
            "1. Deduplicate `(dept, salary)` first so repeated top salaries do not mask the true second distinct salary!\n"
            "2. Assign `rn = ROW_NUMBER() OVER (PARTITION BY dept ORDER BY sal DESC)` over distinct pairs, then left-join distinct departments with `rn = 2` so 1-salary departments emit `None`.\n"
            "3. Handle empty datasets and all-duplicate groups cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_second_highest_per_dept(rows: List[Tuple[str, int]]) -> List[Tuple[str, Optional[int]]]:\n"
            '    """Return strictly second-highest distinct salary per department in SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE s(dept TEXT, sal INTEGER)')\n"
            "    conn.executemany('INSERT INTO s VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH uniq AS (SELECT DISTINCT dept, sal FROM s), '\n"
            "        'depts AS (SELECT DISTINCT dept FROM uniq), '\n"
            "        'rk AS (SELECT dept, sal, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY sal DESC) AS rn FROM uniq) '\n"
            "        'SELECT d.dept, rk.sal FROM depts d LEFT JOIN rk ON d.dept = rk.dept AND rk.rn = 2 ORDER BY d.dept'\n"
            "    )\n"
            "    out = [(str(d), None if v is None else int(v)) for d, v in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_top_percent_customers",
        "SQLite Customer Tiering: Top Spend Terciles via NTILE(3)",
        "Given `(customer, spend)` transactions (`spend > 0`), sum spend per customer, bucket customers into 3 tiers (`'gold'`, `'silver'`, `'bronze'` corresponding to `NTILE(3)` ordered by `total_spend DESC, customer ASC`), and return sorted `[(customer, tier)]`.",
        "sql_tier_customers_ntile3",
        [
            "rows = [('c1',100),('c1',50),('c2',80),('c3',10)]; assert sql_tier_customers_ntile3(rows) == [('c1','gold'),('c2','silver'),('c3','bronze')]",
            "assert sql_tier_customers_ntile3([]) == []",
            "assert sql_tier_customers_ntile3([('a',10)]) == [('a','gold')]",
            "assert sql_tier_customers_ntile3([('b',50),('a',50),('c',50)]) == [('a','gold'),('b','silver'),('c','bronze')]",
        ],
        (
            "1. Pre-aggregate total spend per customer in a `totals` CTE (`SUM(spend)`).\n"
            "2. Assign `NTILE(3) OVER (ORDER BY tot DESC, cust ASC)` and map `1 -> 'gold'`, `2 -> 'silver'`, `3 -> 'bronze'` via SQL `CASE`.\n"
            "3. Handle fewer than 3 customers and equal-spend tie-breakers cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_tier_customers_ntile3(txs: List[Tuple[str, int]]) -> List[Tuple[str, str]]:\n"
            '    """Aggregate customer spend and bucket into gold/silver/bronze via NTILE(3)."""\n'
            "    if not txs:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE tx(c TEXT, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO tx VALUES (?, ?)', txs)\n"
            "    q = (\n"
            "        'WITH tot AS (SELECT c, SUM(amt) AS s FROM tx GROUP BY c), '\n"
            "        'b AS (SELECT c, NTILE(3) OVER (ORDER BY s DESC, c ASC) AS t FROM tot) '\n"
            "        \"SELECT c, CASE t WHEN 1 THEN 'gold' WHEN 2 THEN 'silver' ELSE 'bronze' END FROM b ORDER BY c\"\n"
            "    )\n"
            "    out = [(str(c), str(t)) for c, t in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_rolling_distinct_users",
        "SQLite 3-Day Window Distinct Active Users (DAU -> Rolling 3DAU)",
        "Given `(day_idx, user_id)` events, compute for every distinct active day `d` present in the log the count of DISTINCT users active anywhere in `[d - 2, d]` via SQLite range self-join, returning sorted `[(day_idx, rolling_3d_users)]`.",
        "sql_rolling_3day_unique_users",
        [
            "ev = [(1,'u1'),(2,'u1'),(2,'u2'),(4,'u3')]; assert sql_rolling_3day_unique_users(ev) == [(1,1),(2,2),(4,3)]",
            "assert sql_rolling_3day_unique_users([]) == []",
            "assert sql_rolling_3day_unique_users([(5,'a'),(5,'a')]) == [(5,1)]",
            "assert sql_rolling_3day_unique_users([(1,'a'),(2,'b'),(3,'c'),(4,'d')]) == [(1,1),(2,2),(3,3),(4,3)]",
        ],
        (
            "1. SQLite window frames forbid `COUNT(DISTINCT col) OVER (...)`, so rolling distinct counts require joining distinct anchor days `days(d)` onto deduplicated `(day, user)` pairs with `u.d BETWEEN days.d - 2 AND days.d`!\n"
            "2. Index `uniq(d)` so each 3-day window scan touches only nearby day partitions.\n"
            "3. Handle gaps between days and duplicate intra-day events cleanly.\n"
            "4. Complexity: O(N log N + D * K) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_rolling_3day_unique_users(events: List[Tuple[int, str]]) -> List[Tuple[int, int]]:\n"
            '    """Compute rolling 3-day distinct active user count [d-2, d] per day in SQLite."""\n'
            "    if not events:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE raw(d INTEGER, uid TEXT)')\n"
            "    conn.executemany('INSERT INTO raw VALUES (?, ?)', events)\n"
            "    q = (\n"
            "        'WITH uniq AS (SELECT DISTINCT d, uid FROM raw), '\n"
            "        'days AS (SELECT DISTINCT d FROM uniq) '\n"
            "        'SELECT days.d, COUNT(DISTINCT u.uid) FROM days '\n"
            "        'JOIN uniq u ON u.d BETWEEN days.d - 2 AND days.d GROUP BY days.d ORDER BY days.d'\n"
            "    )\n"
            "    out = [(int(d), int(c)) for d, c in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_fts5_boolean_filter",
        "SQLite FTS5 Boolean Query: Title Boosted Document Matching",
        "Given `(doc_id, title, body)` rows and a safe query token `term` (`[A-Za-z0-9_]+`), create a 2-column FTS5 table weighting `title` `5.0x` over `body` (`1.0x`) via `bm25(tbl, 5.0, 1.0)` and return ranked `doc_id`s.",
        "sql_fts5_weighted_title_search",
        [
            "docs = [(1,'other','python guide'),(2,'python','notes')]; assert sql_fts5_weighted_title_search(docs, 'python') == [2, 1]",
            "assert sql_fts5_weighted_title_search([], 'python') == []",
            "assert sql_fts5_weighted_title_search([(1,'a','b')], '') == []",
            "assert sql_fts5_weighted_title_search([(1,'rust','async')], 'python') == []",
        ],
        (
            "1. SQLite FTS5 `bm25(table, w1, w2)` accepts per-column weights so title matches score significantly better (more negative in SQLite's negative BM25 convention) than body-only matches!\n"
            "2. Sanitize `term` to `[A-Za-z0-9_]` and order by `bm25(d, 5.0, 1.0), id`.\n"
            "3. Handle empty corpora, blank terms, and zero-match queries.\n"
            "4. Complexity: O(N) indexing and O(H log H) weighted BM25 sort."
        ),
        (
            "import re\n"
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_fts5_weighted_title_search(docs: List[Tuple[int, str, str]], term: str) -> List[int]:\n"
            '    """Rank documents via FTS5 bm25 with 5x higher weight on title than body."""\n'
            "    clean = re.sub(r'[^A-Za-z0-9_]', '', term)\n"
            "    if not docs or not clean:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE VIRTUAL TABLE d USING fts5(id UNINDEXED, title, body)')\n"
            "    conn.executemany('INSERT INTO d(id, title, body) VALUES (?, ?, ?)', docs)\n"
            "    q = 'SELECT id FROM d WHERE d MATCH ? ORDER BY bm25(d, 5.0, 1.0), id'\n"
            "    out = [int(r[0]) for r in conn.execute(q, (clean,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_json_group_object_freq",
        "SQLite JSON1 `json_each` + `GROUP BY`: Flatten Nested Metric Dicts",
        "Given JSON objects `rows: list[str]` mapping `metric_name -> integer_count` (e.g. `'{\"cpu\":2,\"mem\":5}'`), aggregate sums across all rows inside SQLite using `json_each` and return sorted `[(metric, total)]`.",
        "sql_aggregate_json_metric_maps",
        [
            "assert sql_aggregate_json_metric_maps(['{\"cpu\":2,\"mem\":5}','{\"cpu\":3}']) == [('cpu',5),('mem',5)]",
            "assert sql_aggregate_json_metric_maps(['{}']) == []",
            "assert sql_aggregate_json_metric_maps([]) == []",
            "assert sql_aggregate_json_metric_maps(['{\"io\":-1}','{\"io\":4}']) == [('io',3)]",
        ],
        (
            "1. `json_each(row)` expands every JSON object key-value entry into `(key, value)` virtual rows inside SQLite.\n"
            "2. Group directly by `j.key` and sum `CAST(j.value AS INTEGER)`.\n"
            "3. Handle empty objects `{}` and empty input lists cleanly.\n"
            "4. Complexity: O(K log K) time for `K` total entries and O(K) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_aggregate_json_metric_maps(rows: List[str]) -> List[Tuple[str, int]]:\n"
            '    """Sum arbitrary keys across JSON object strings using SQLite json_each()."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE m(doc TEXT)')\n"
            "    conn.executemany('INSERT INTO m VALUES (?)', [(r,) for r in rows])\n"
            "    q = 'SELECT j.key, SUM(CAST(j.value AS INTEGER)) FROM m, json_each(m.doc) j GROUP BY j.key ORDER BY j.key'\n"
            "    out = [(str(k), int(v)) for k, v in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_median_filter_signal",
        "SQLite Despike Signal: Replace Center Outlying Spike Using Neighbors",
        "Given chronological `(ts, val)` integer telemetry points (`len >= 1`), compute `prev = LAG(val)` and `nxt = LEAD(val)` in SQLite: if both neighbors exist and `val > 2 * MAX(prev, nxt)` (`MAX(prev, nxt) > 0`), replace `val` with `(prev + nxt) // 2`; return `[(ts, cleaned_val)]`.",
        "sql_despike_telemetry",
        [
            "assert sql_despike_telemetry([(1,10),(2,999),(3,12)]) == [(1,10),(2,11),(3,12)]",
            "assert sql_despike_telemetry([(1,500),(2,10)]) == [(1,500),(2,10)]",
            "assert sql_despike_telemetry([]) == []",
            "assert sql_despike_telemetry([(1,10),(2,20),(3,10)]) == [(1,10),(2,20),(3,10)]",
        ],
        (
            "1. Compute both `LAG(v) OVER (ORDER BY ts)` and `LEAD(v) OVER (ORDER BY ts)` in a single window CTE.\n"
            "2. Check `prev IS NOT NULL AND nxt IS NOT NULL AND MAX(prev, nxt) > 0 AND v > 2 * MAX(prev, nxt)` to replace single-point telemetry spikes with the integer midpoint `(prev + nxt) / 2`.\n"
            "3. Boundary endpoints have `NULL` for one neighbor and remain untouched.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_despike_telemetry(points: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Replace isolated telemetry spikes using SQLite LAG and LEAD neighbors."""\n'
            "    if not points:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE p(ts INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO p VALUES (?, ?)', points)\n"
            "    q = (\n"
            "        'WITH nb AS (SELECT ts, v, LAG(v) OVER (ORDER BY ts) AS pv, LEAD(v) OVER (ORDER BY ts) AS nv FROM p) '\n"
            "        'SELECT ts, CASE WHEN pv IS NOT NULL AND nv IS NOT NULL AND MAX(pv, nv) > 0 AND v > 2 * MAX(pv, nv) '\n"
            "        '  THEN (pv + nv) / 2 ELSE v END FROM nb ORDER BY ts'\n"
            "    )\n"
            "    out = [(int(t), int(v)) for t, v in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_max_concurrent_intervals",
        "SQLite Event Sweep: Maximum Concurrent Active Connections",
        "Given connection intervals `(start_ts, end_ts)` (`start_ts < end_ts`, half-open `[start, end)`), expand into `(+1, start)` and `(-1, end)` events in SQLite and compute peak concurrency via `SUM(delta) OVER (ORDER BY ts, delta)`.",
        "sql_max_concurrent_sessions",
        [
            "assert sql_max_concurrent_sessions([(1,5),(2,6),(5,8)]) == 2",
            "assert sql_max_concurrent_sessions([(0,10),(2,8),(4,6)]) == 3",
            "assert sql_max_concurrent_sessions([]) == 0",
            "assert sql_max_concurrent_sessions([(1,2)]) == 1",
        ],
        (
            "1. Sweep-line invariant for half-open intervals `[s, e)`: an ending session at `ts` must decrement BEFORE a starting session at `ts` increments, which `ORDER BY ts ASC, delta ASC` (`-1` before `+1`) guarantees!\n"
            "2. Sum `delta` with `ROWS UNBOUNDED PRECEDING` and return `COALESCE(MAX(active), 0)`.\n"
            "3. Handle empty inputs and back-to-back handoffs `(1, 5), (5, 8)` (`max == 1` vs `2` when overlapping `(2, 6)`).\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_max_concurrent_sessions(intervals: List[Tuple[int, int]]) -> int:\n"
            '    """Compute peak concurrency over half-open intervals via SQLite event sweep."""\n'
            "    if not intervals:\n"
            "        return 0\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE iv(s INTEGER, e INTEGER)')\n"
            "    conn.executemany('INSERT INTO iv VALUES (?, ?)', intervals)\n"
            "    q = (\n"
            "        'WITH ev AS (SELECT s AS ts, 1 AS d FROM iv UNION ALL SELECT e AS ts, -1 AS d FROM iv), '\n"
            "        'run AS (SELECT SUM(d) OVER (ORDER BY ts ASC, d ASC ROWS UNBOUNDED PRECEDING) AS cur FROM ev) '\n"
            "        'SELECT COALESCE(MAX(cur), 0) FROM run'\n"
            "    )\n"
            "    ans = int(conn.execute(q).fetchone()[0])\n"
            "    conn.close()\n"
            "    return ans\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_top_per_partition_percent",
        "SQLite Correlated Anomaly: Customers Above Twice Their Own Historical Average",
        "Given `(customer_id, order_id, amount)` purchases, compute each customer's own average order amount via `AVG(amount) OVER (PARTITION BY customer_id)` and return sorted `(customer_id, order_id)` where `amount > 2.0 * cust_avg`.",
        "sql_orders_above_twice_cust_avg",
        [
            "rows = [('c1',1,10),('c1',2,10),('c1',3,100),('c2',4,50)]; assert sql_orders_above_twice_cust_avg(rows) == [('c1', 3)]",
            "assert sql_orders_above_twice_cust_avg([]) == []",
            "assert sql_orders_above_twice_cust_avg([('c1',1,10),('c1',2,20)]) == []",
            "assert sql_orders_above_twice_cust_avg([('c1',5,0)]) == []",
        ],
        (
            "1. Compute `AVG(amt * 1.0) OVER (PARTITION BY cid)` in one CTE without losing individual `order_id` rows.\n"
            "2. Filter `amt > 2.0 * avg_amt` and order deterministically by `(cid, oid)`.\n"
            "3. Handle single-order customers (`1x == avg` -> never `> 2x`), zero amounts, and empty inputs.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_orders_above_twice_cust_avg(orders: List[Tuple[str, int, int]]) -> List[Tuple[str, int]]:\n"
            '    """Flag orders exceeding 2x customer average spend via SQLite window AVG."""\n'
            "    if not orders:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ord(cid TEXT, oid INTEGER, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO ord VALUES (?, ?, ?)', orders)\n"
            "    q = (\n"
            "        'WITH a AS (SELECT cid, oid, amt, AVG(amt * 1.0) OVER (PARTITION BY cid) AS mu FROM ord) '\n"
            "        'SELECT cid, oid FROM a WHERE amt > 2.0 * mu ORDER BY cid, oid'\n"
            "    )\n"
            "    out = [(str(c), int(o)) for c, o in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_consec_missing",
        "SQLite Gaps Detection: Missing Integer IDs in [1..MaxID] Sequence",
        "Given positive integer IDs `ids: list[int]` and `max_id >= 1`, generate `1..max_id` via `WITH RECURSIVE` in SQLite and return sorted missing IDs not present in `ids`.",
        "sql_missing_sequence_ids",
        [
            "assert sql_missing_sequence_ids([1, 2, 4, 6, 4], 6) == [3, 5]",
            "assert sql_missing_sequence_ids([1, 2, 3], 3) == []",
            "assert sql_missing_sequence_ids([], 3) == [1, 2, 3]",
            "assert sql_missing_sequence_ids([1], 0) == []",
        ],
        (
            "1. Generate the complete expected key spine `1..max_id` using `WITH RECURSIVE seq(id) AS (SELECT 1 UNION ALL SELECT id + 1 FROM seq WHERE id < ?)`.\n"
            "2. Index `seen(id PRIMARY KEY)` with `INSERT OR IGNORE` and select `seq.id` failing `NOT EXISTS`.\n"
            "3. Guard `max_id <= 0` and handle duplicates in `ids` cleanly.\n"
            "4. Complexity: O(max_id + N log N) time and O(max_id + N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List\n\n\n"
            "def sql_missing_sequence_ids(ids: List[int], max_id: int) -> List[int]:\n"
            '    """Find missing integers in [1, max_id] via SQLite recursive spine + NOT EXISTS."""\n'
            "    if max_id <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE seen(id INTEGER PRIMARY KEY)')\n"
            "    conn.executemany('INSERT OR IGNORE INTO seen VALUES (?)', [(x,) for x in ids])\n"
            "    q = (\n"
            "        'WITH RECURSIVE seq(id) AS (SELECT 1 UNION ALL SELECT id + 1 FROM seq WHERE id < ?) '\n"
            "        'SELECT seq.id FROM seq WHERE NOT EXISTS (SELECT 1 FROM seen s WHERE s.id = seq.id) ORDER BY seq.id'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q, (max_id,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_running_ratio",
        "SQLite Window Pass Rate: Cumulative Rolling Success Rate Across Builds",
        "Given `(build_no, passed_bool)` CI results, compute cumulative `(build_no, round(cum_pass_pct, 2))` ordered by `build_no` using `SUM(passed) OVER (...) * 100.0 / COUNT(*) OVER (...)`.",
        "sql_cumulative_ci_pass_rate",
        [
            "assert sql_cumulative_ci_pass_rate([(1,True),(2,False),(3,True),(4,True)]) == [(1,100.0),(2,50.0),(3,66.67),(4,75.0)]",
            "assert sql_cumulative_ci_pass_rate([]) == []",
            "assert sql_cumulative_ci_pass_rate([(1,False)]) == [(1,0.0)]",
            "assert sql_cumulative_ci_pass_rate([(2,True),(1,False)]) == [(1,0.0),(2,50.0)]",
        ],
        (
            "1. Both `SUM(ok)` and `COUNT(*)` share `OVER (ORDER BY build_no ROWS UNBOUNDED PRECEDING)` so denominator is always exact cumulative count `>= 1`.\n"
            "2. Multiply numerator by `100.0` before dividing to prevent SQLite integer division truncation!\n"
            "3. Handle unsorted builds, all-failing builds, and empty inputs cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_cumulative_ci_pass_rate(builds: List[Tuple[int, bool]]) -> List[Tuple[int, float]]:\n"
            '    """Compute cumulative CI pass rate percentage per build_no in SQLite."""\n'
            "    if not builds:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ci(b INTEGER, ok INTEGER)')\n"
            "    conn.executemany('INSERT INTO ci VALUES (?, ?)', [(b, 1 if ok else 0) for b, ok in builds])\n"
            "    w = 'OVER (ORDER BY b ROWS UNBOUNDED PRECEDING)'\n"
            "    q = f'SELECT b, ROUND(SUM(ok) {w} * 100.0 / COUNT(*) {w}, 2) FROM ci ORDER BY b'\n"
            "    out = [(int(b), float(p)) for b, p in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_k_consecutive",
        "SQLite Gaps & Islands: Values Appearing >= K Consecutive Times",
        "Given chronological `(seq_id, value)` rows (where `seq_id` may have gaps, order solely by `seq_id`), find all distinct `value`s that occur at least `k` times consecutively in sorted `seq_id` order, returned sorted ascending.",
        "sql_consecutive_k_values",
        [
            "assert sql_consecutive_k_values([(1,7),(2,7),(5,7),(6,3),(7,3),(8,3)], 3) == [3, 7]",
            "assert sql_consecutive_k_values([(1,1),(2,2),(3,1)], 2) == []",
            "assert sql_consecutive_k_values([], 2) == []",
            "assert sql_consecutive_k_values([(10,9)], 1) == [9]",
        ],
        (
            "1. Assign global dense position `rn = ROW_NUMBER() OVER (ORDER BY seq_id)` and per-value position `rn_v = ROW_NUMBER() OVER (PARTITION BY val ORDER BY seq_id)`.\n"
            "2. Key invariant: consecutive identical `val` rows increment both `rn` and `rn_v` by 1, so `(val, rn - rn_v)` uniquely identifies every contiguous run even when `seq_id` itself has gaps!\n"
            "3. Group by `(val, rn - rn_v)` having `COUNT(*) >= k` and project `SELECT DISTINCT val`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_consecutive_k_values(rows: List[Tuple[int, int]], k: int) -> List[int]:\n"
            '    """Find values appearing >= k consecutive times in seq_id order via SQLite."""\n'
            "    if not rows or k <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE s(seq INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO s VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH p AS (SELECT v, ROW_NUMBER() OVER (ORDER BY seq) - ROW_NUMBER() OVER (PARTITION BY v ORDER BY seq) AS grp FROM s) '\n"
            "        'SELECT DISTINCT v FROM p GROUP BY v, grp HAVING COUNT(*) >= ? ORDER BY v'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q, (k,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_first_hit",
        "SQLite Join + Window: Earliest Timestamp Each Threshold Was Reached",
        "Given chronological `(ts, cumulative_score)` rows and integer `thresholds: list[int]`, return `[(threshold, first_ts_reaching_or_none)]` in ascending threshold order using SQLite correlated min lookup.",
        "sql_first_ts_per_threshold",
        [
            "assert sql_first_ts_per_threshold([(1,10),(2,25),(3,60)], [15, 60, 100]) == [(15,2),(60,3),(100,None)]",
            "assert sql_first_ts_per_threshold([], [10]) == [(10, None)]",
            "assert sql_first_ts_per_threshold([(5,50)], []) == []",
            "assert sql_first_ts_per_threshold([(1,10),(2,5),(3,10)], [10]) == [(10, 1)]",
        ],
        (
            "1. Index `events(score, ts)` or scan `events` per distinct threshold computing `MIN(ts) WHERE score >= thr`.\n"
            "2. Preserve all requested thresholds using a `thrs` table with `LEFT JOIN` + `GROUP BY`.\n"
            "3. Handle unreached thresholds (`None`), empty logs, and duplicate thresholds cleanly.\n"
            "4. Complexity: O(T * N) or O((N + T) log N) time and O(N + T) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_first_ts_per_threshold(\n"
            "    series: List[Tuple[int, int]],\n"
            "    thresholds: List[int],\n"
            ") -> List[Tuple[int, Optional[int]]]:\n"
            '    """Find earliest timestamp reaching each threshold in SQLite."""\n'
            "    if not thresholds:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE s(ts INTEGER, v INTEGER)')\n"
            "    conn.execute('CREATE TABLE thr(t INTEGER)')\n"
            "    conn.executemany('INSERT INTO s VALUES (?, ?)', series)\n"
            "    conn.executemany('INSERT INTO thr VALUES (?)', [(t,) for t in sorted(set(thresholds))])\n"
            "    q = (\n"
            "        'SELECT thr.t, MIN(s.ts) FROM thr '\n"
            "        'LEFT JOIN s ON s.v >= thr.t GROUP BY thr.t ORDER BY thr.t'\n"
            "    )\n"
            "    out = [(int(t), None if ts is None else int(ts)) for t, ts in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_duplicate_emails",
        "SQLite Normalization Audit: Find Case-Insensitive Colliding Identifiers",
        "Given `(user_id, email)` pairs, normalize `lower(trim(email))` in SQLite and return all `(normalized_email, sorted_user_ids)` groups having `>= 2` distinct `user_id`s, ordered by `normalized_email`.",
        "sql_find_email_collisions",
        [
            "rows = [(1,'A@x.com'),(2,' a@x.com '),(3,'b@x.com')]; assert sql_find_email_collisions(rows) == [('a@x.com',[1,2])]",
            "assert sql_find_email_collisions([(1,'a@x.com'),(1,'A@x.com')]) == []",
            "assert sql_find_email_collisions([]) == []",
            "assert sql_find_email_collisions([(3,'z@y'),(1,'Z@Y'),(2,'a@b')]) == [('z@y',[1,3])]",
        ],
        (
            "1. Canonicalize `norm = lower(trim(email))` directly inside SQL.\n"
            "2. Pre-deduplicate `(user_id, norm)` sorted by `user_id` in a CTE, then group by `norm` having `COUNT(*) >= 2` and join IDs via `GROUP_CONCAT(uid, ',')`.\n"
            "3. Same `user_id` listed twice does not count as a cross-account collision.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_find_email_collisions(rows: List[Tuple[int, str]]) -> List[Tuple[str, List[int]]]:\n"
            '    """Detect case/whitespace normalized email collisions across distinct user IDs."""\n'
            "    if len(rows) < 2:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE u(uid INTEGER, email TEXT)')\n"
            "    conn.executemany('INSERT INTO u VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH norm AS (SELECT DISTINCT uid, lower(trim(email)) AS ne FROM u ORDER BY ne, uid) '\n"
            "        \"SELECT ne, GROUP_CONCAT(uid, ',') FROM norm GROUP BY ne HAVING COUNT(*) >= 2 ORDER BY ne\"\n"
            "    )\n"
            "    out = [(str(e), [int(x) for x in ids.split(',')]) for e, ids in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_running_product_log",
        "SQLite Transaction Replay: Balance Snapshot at Target Timestamp",
        "Given account deposits/withdrawals `(account, ts, delta)` and query `(account, as_of_ts)` pairs, compute exact balances as of `as_of_ts` (`ts <= as_of_ts`, defaulting to `0` if no prior transactions exist) in SQLite.",
        "sql_as_of_balances",
        [
            "txs = [('a',1,100),('a',5,-30),('b',2,50)]; assert sql_as_of_balances(txs, [('a',1),('a',5),('b',1),('c',9)]) == [100, 70, 0, 0]",
            "assert sql_as_of_balances([], [('a',0)]) == [0]",
            "assert sql_as_of_balances([('a',1,10)], []) == []",
            "assert sql_as_of_balances([('a',5,-20)], [('a',5)]) == [-20]",
        ],
        (
            "1. Index `txs(account, ts)` so range filtering `t.ts <= q.as_of` touches only relevant account entries.\n"
            "2. Preserve original query order via `qid INTEGER PRIMARY KEY` and `LEFT JOIN` with `COALESCE(SUM(t.delta), 0)`.\n"
            "3. Handle accounts with zero history prior to `as_of_ts` cleanly.\n"
            "4. Complexity: O(N log N + Q * K) time and O(N + Q) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_as_of_balances(\n"
            "    txs: List[Tuple[str, int, int]],\n"
            "    queries: List[Tuple[str, int]],\n"
            ") -> List[int]:\n"
            '    """Compute point-in-time cumulative balances as of query timestamps in SQLite."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE tx(acc TEXT, ts INTEGER, d INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_tx ON tx(acc, ts)')\n"
            "    conn.execute('CREATE TABLE q(qid INTEGER PRIMARY KEY, acc TEXT, ts INTEGER)')\n"
            "    conn.executemany('INSERT INTO tx VALUES (?, ?, ?)', txs)\n"
            "    conn.executemany('INSERT INTO q VALUES (?, ?, ?)', [(i, a, t) for i, (a, t) in enumerate(queries)])\n"
            "    sql = (\n"
            "        'SELECT COALESCE(SUM(tx.d), 0) FROM q '\n"
            "        'LEFT JOIN tx ON tx.acc = q.acc AND tx.ts <= q.ts GROUP BY q.qid ORDER BY q.qid'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(sql).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_explain_range_index",
        "SQLite Index Ordering Audit: Compare Covering vs Non-Covering B-Tree Plans",
        "Create `orders(cust INT, created INT, total INT)` with `CREATE INDEX idx_ct ON orders(cust, created)` and run `EXPLAIN QUERY PLAN` for both `SELECT total FROM orders WHERE cust=1 AND created>=10` (requires table lookup) and `SELECT created FROM orders WHERE cust=1 AND created>=10` (covering index). Return `(lookup_uses_cov, cov_uses_cov)`.",
        "sql_compare_covering_vs_lookup",
        [
            "assert sql_compare_covering_vs_lookup() == (False, True)",
            "a, b = sql_compare_covering_vs_lookup(); assert a is False",
            "a, b = sql_compare_covering_vs_lookup(); assert b is True",
            "assert isinstance(sql_compare_covering_vs_lookup(), tuple)",
        ],
        (
            "1. Secondary index `(cust, created)` stores `cust`, `created`, and implicit `rowid`, NOT `total`.\n"
            "2. Querying `total` forces a B-tree lookup on `idx_ct` followed by base-table rowid fetch (`SEARCH ... USING INDEX`), whereas querying only `created` is satisfied entirely from the index (`USING COVERING INDEX`)!\n"
            "3. Inspect `EXPLAIN QUERY PLAN` for both statements deterministically.\n"
            "4. Complexity: O(1) query-plan check."
        ),
        (
            "import sqlite3\n"
            "from typing import Tuple\n\n\n"
            "def sql_compare_covering_vs_lookup() -> Tuple[bool, bool]:\n"
            '    """Compare EXPLAIN QUERY PLAN for table-lookup vs covering-index queries."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ord(cust INTEGER, created INTEGER, total INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_ct ON ord(cust, created)')\n"
            "    p1 = ' '.join(str(r[-1]) for r in conn.execute('EXPLAIN QUERY PLAN SELECT total FROM ord WHERE cust=1 AND created>=10').fetchall())\n"
            "    p2 = ' '.join(str(r[-1]) for r in conn.execute('EXPLAIN QUERY PLAN SELECT created FROM ord WHERE cust=1 AND created>=10').fetchall())\n"
            "    conn.close()\n"
            "    return ('COVERING INDEX' in p1.upper(), 'COVERING INDEX' in p2.upper())\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_max_subarray_sum",
        "SQLite Prefix-Min Window: Maximum Contiguous Subarray Sum (Kadane in SQL)",
        "Given `(idx, val)` integers (`len >= 1`), compute `pref[i] = SUM(val)` up to `i` and subtract `MIN(pref_or_0)` over preceding rows in SQLite to return the maximum non-empty contiguous subarray sum.",
        "sql_kadane_max_subarray",
        [
            "assert sql_kadane_max_subarray([(1,-2),(2,1),(3,-3),(4,4),(5,-1),(6,2),(7,1),(8,-5),(9,4)]) == 6",
            "assert sql_kadane_max_subarray([(1,-5),(2,-2),(3,-8)]) == -2",
            "assert sql_kadane_max_subarray([(1,10)]) == 10",
            "assert sql_kadane_max_subarray([]) == 0",
        ],
        (
            "1. Invariant: maximum non-empty subarray ending at `i` equals `pref[i] - min(0, min_{j < i} pref[j])`.\n"
            "2. Compute running prefix sums `pref` over `ORDER BY idx`, then `prev_min_pref = COALESCE(MIN(pref) OVER (ORDER BY idx ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0)` clamped with `MIN(0, prev_min_pref)` (`CASE WHEN prev_min < 0 THEN prev_min ELSE 0 END`)!\n"
            "3. This handles all-negative arrays cleanly (returning `-2` instead of `0`), while returning `0` on empty input.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_kadane_max_subarray(nums: List[Tuple[int, int]]) -> int:\n"
            '    """Compute maximum non-empty subarray sum via SQLite prefix-min windows."""\n'
            "    if not nums:\n"
            "        return 0\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE a(i INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO a VALUES (?, ?)', nums)\n"
            "    q = (\n"
            "        'WITH p AS (SELECT i, SUM(v) OVER (ORDER BY i ROWS UNBOUNDED PRECEDING) AS ps FROM a), '\n"
            "        'm AS (SELECT ps, COALESCE(MIN(ps) OVER (ORDER BY i ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0) AS mp FROM p) '\n"
            "        'SELECT MAX(ps - CASE WHEN mp < 0 THEN mp ELSE 0 END) FROM m'\n"
            "    )\n"
            "    ans = int(conn.execute(q).fetchone()[0])\n"
            "    conn.close()\n"
            "    return ans\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_running_median_count_parity",
        "SQLite Window Ratio: Per-Group Percentage Share of Total",
        "Given `(dept, spend)` items (`spend >= 0`), aggregate total spend per `dept` and return sorted `[(dept, total_spend, round(pct_of_company, 2))]` using `SUM(dept_tot) OVER ()`.",
        "sql_dept_spend_share",
        [
            "assert sql_dept_spend_share([('eng',75),('eng',25),('ops',100)]) == [('eng',100,50.0),('ops',100,50.0)]",
            "assert sql_dept_spend_share([]) == []",
            "assert sql_dept_spend_share([('a',0)]) == [('a',0,0.0)]",
            "assert sql_dept_spend_share([('a',1),('b',2)]) == [('a',1,33.33),('b',2,66.67)]",
        ],
        (
            "1. Pre-aggregate `SUM(spend)` per department in a `d` CTE, then compute `SUM(tot) OVER ()` for the company denominator in a single pass.\n"
            "2. Guard zero total spend (`CASE WHEN grand = 0 THEN 0.0 ELSE ... END`) cleanly.\n"
            "3. Handle empty logs and single-department totals.\n"
            "4. Complexity: O(N log D) time and O(D) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_dept_spend_share(rows: List[Tuple[str, int]]) -> List[Tuple[str, int, float]]:\n"
            '    """Compute each department total spend and share % of company spend in SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE sp(dept TEXT, amt INTEGER)')\n"
            "    conn.executemany('INSERT INTO sp VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH d AS (SELECT dept, SUM(amt) AS tot FROM sp GROUP BY dept) '\n"
            "        'SELECT dept, tot, CASE WHEN SUM(tot) OVER () = 0 THEN 0.0 '\n"
            "        '  ELSE ROUND(tot * 100.0 / SUM(tot) OVER (), 2) END FROM d ORDER BY dept'\n"
            "    )\n"
            "    out = [(str(d), int(t), float(p)) for d, t, p in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_unique_constraints_composite",
        "SQLite Composite Primary Key & Conflict Ignore: Edge Deduplication",
        "Insert directed weighted edges `(u, v, w)` into `edges(u INT, v INT, w INT, PRIMARY KEY(u, v))` using `ON CONFLICT(u, v) DO UPDATE SET w = MIN(edges.w, excluded.w)` to keep the lightest parallel edge weight, returning sorted `[(u, v, min_w)]`.",
        "sql_keep_lightest_parallel_edges",
        [
            "assert sql_keep_lightest_parallel_edges([(0,1,10),(0,1,3),(0,1,7),(1,2,4)]) == [(0,1,3),(1,2,4)]",
            "assert sql_keep_lightest_parallel_edges([]) == []",
            "assert sql_keep_lightest_parallel_edges([(2,0,5)]) == [(2,0,5)]",
            "assert sql_keep_lightest_parallel_edges([(0,1,-2),(0,1,1)]) == [(0,1,-2)]",
        ],
        (
            "1. Define composite `PRIMARY KEY (u, v)` so `ON CONFLICT(u, v) DO UPDATE SET w = MIN(edges.w, excluded.w)` atomically collapses parallel edges.\n"
            "2. Notice SQLite `MIN(a, b)` inside scalar position compares two values rather than aggregating rows!\n"
            "3. Handle negative weights and empty edge lists cleanly.\n"
            "4. Complexity: O(E log E) time and O(E) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_keep_lightest_parallel_edges(edges: List[Tuple[int, int, int]]) -> List[Tuple[int, int, int]]:\n"
            '    """Deduplicate parallel directed edges keeping minimum weight via SQLite UPSERT."""\n'
            "    if not edges:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ed(u INTEGER, v INTEGER, w INTEGER, PRIMARY KEY(u, v))')\n"
            "    conn.executemany(\n"
            "        'INSERT INTO ed VALUES (?, ?, ?) ON CONFLICT(u, v) DO UPDATE SET w = MIN(ed.w, excluded.w)',\n"
            "        edges,\n"
            "    )\n"
            "    out = [(int(u), int(v), int(w)) for u, v, w in conn.execute('SELECT u, v, w FROM ed ORDER BY u, v').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_latest_non_null_ffill",
        "SQLite Forward-Fill (LOCF): Carry Last Non-Null Observation Forward",
        "Given chronological `(ts, val_or_none)` telemetry rows, fill `None` values by carrying forward the latest preceding non-null `val` (leaving leading `None`s as `None`) in SQLite using `MAX(CASE WHEN v IS NOT NULL THEN ts END)` group markers.",
        "sql_forward_fill_nulls",
        [
            "assert sql_forward_fill_nulls([(1,None),(2,10),(3,None),(4,None),(5,25),(6,None)]) == [(1,None),(2,10),(3,10),(4,10),(5,25),(6,25)]",
            "assert sql_forward_fill_nulls([(1,None),(2,None)]) == [(1,None),(2,None)]",
            "assert sql_forward_fill_nulls([]) == []",
            "assert sql_forward_fill_nulls([(1,7)]) == [(1,7)]",
        ],
        (
            "1. SQLite lacks `IGNORE NULLS` on `LAST_VALUE`, so assign a monotonic group ID `grp = COUNT(val) OVER (ORDER BY ts ROWS UNBOUNDED PRECEDING)` — `COUNT(col)` ignores `NULL`s and increments strictly at each non-null point!\n"
            "2. Within each `grp` (`> 0`), `MAX(val) OVER (PARTITION BY grp)` retrieves that single non-null value for every trailing `NULL` row!\n"
            "3. Leading `NULL`s sit in `grp = 0` and remain `None` cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_forward_fill_nulls(rows: List[Tuple[int, Optional[int]]]) -> List[Tuple[int, Optional[int]]]:\n"
            '    """Forward-fill NULL observations (LOCF) in SQLite via COUNT(v) window groups."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE s(ts INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO s VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH g AS (SELECT ts, v, COUNT(v) OVER (ORDER BY ts ROWS UNBOUNDED PRECEDING) AS grp FROM s) '\n"
            "        'SELECT ts, MAX(v) OVER (PARTITION BY grp) FROM g ORDER BY ts'\n"
            "    )\n"
            "    out = [(int(t), None if v is None else int(v)) for t, v in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_symmetric_diff_sets",
        "SQLite Set Symmetric Difference: Elements in A XOR B",
        "Given integer lists `a` and `b`, use SQLite `EXCEPT` and `UNION` to return sorted elements belonging to exactly one of `a` or `b` (unique symmetric difference).",
        "sql_symmetric_diff_ints",
        [
            "assert sql_symmetric_diff_ints([1,2,2,3], [2,3,4]) == [1, 4]",
            "assert sql_symmetric_diff_ints([1,1], [1]) == []",
            "assert sql_symmetric_diff_ints([], [5, 2]) == [2, 5]",
            "assert sql_symmetric_diff_ints([], []) == []",
        ],
        (
            "1. Compound set algebra in SQLite: `(SELECT x FROM A EXCEPT SELECT x FROM B) UNION (SELECT x FROM B EXCEPT SELECT x FROM A)` computes exact set symmetric difference.\n"
            "2. Both `EXCEPT` and `UNION` deduplicate duplicate occurrences natively.\n"
            "3. Handle empty lists and identical sets cleanly.\n"
            "4. Complexity: O((N + M) log(N + M)) time and O(N + M) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List\n\n\n"
            "def sql_symmetric_diff_ints(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Compute sorted unique symmetric difference A ^ B via SQLite EXCEPT/UNION."""\n'
            "    if not a and not b:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ta(x INTEGER)')\n"
            "    conn.execute('CREATE TABLE tb(x INTEGER)')\n"
            "    conn.executemany('INSERT INTO ta VALUES (?)', [(x,) for x in a])\n"
            "    conn.executemany('INSERT INTO tb VALUES (?)', [(x,) for x in b])\n"
            "    q = (\n"
            "        'SELECT x FROM (SELECT x FROM ta EXCEPT SELECT x FROM tb) '\n"
            "        'UNION '\n"
            "        'SELECT x FROM (SELECT x FROM tb EXCEPT SELECT x FROM ta) '\n"
            "        'ORDER BY 1'\n"
            "    )\n"
            "    out = [int(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_k_most_frequent",
        "SQLite Frequency Tie-Break: Top-K Most Frequent Words",
        "Given lowercase `words: list[str]` and `k >= 1`, count occurrences in SQLite and return the top `k` words ordered by `(-count, word)`.",
        "sql_top_k_frequent_words",
        [
            "assert sql_top_k_frequent_words(['b','a','b','a','c'], 2) == [('a',2),('b',2)]",
            "assert sql_top_k_frequent_words(['x'], 5) == [('x',1)]",
            "assert sql_top_k_frequent_words([], 3) == []",
            "assert sql_top_k_frequent_words(['a','b'], 0) == []",
        ],
        (
            "1. Aggregate `COUNT(*)` per word in `GROUP BY w`.\n"
            "2. Sort deterministically by `cnt DESC, w ASC` and apply `LIMIT ?`.\n"
            "3. Guard `k <= 0` and empty inputs upfront.\n"
            "4. Complexity: O(N log N) time and O(U) distinct-word space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_top_k_frequent_words(words: List[str], k: int) -> List[Tuple[str, int]]:\n"
            '    """Return top-k (word, count) ordered by frequency desc then word asc in SQLite."""\n'
            "    if not words or k <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE w(txt TEXT)')\n"
            "    conn.executemany('INSERT INTO w VALUES (?)', [(s,) for s in words])\n"
            "    q = 'SELECT txt, COUNT(*) AS c FROM w GROUP BY txt ORDER BY c DESC, txt ASC LIMIT ?'\n"
            "    out = [(str(w), int(c)) for w, c in conn.execute(q, (k,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_running_distinct_streak",
        "SQLite Window Check: Strict Monotonic Increase Validator per Series",
        "Given `(series_id, step_idx, value)` observations, return sorted `series_id`s whose `value` is strictly increasing (`value > prev_value` for all consecutive steps in ascending `step_idx` order), requiring `>= 1` step.",
        "sql_strictly_increasing_series",
        [
            "rows = [('s1',1,5),('s1',2,8),('s2',1,5),('s2',2,5),('s3',1,9)]; assert sql_strictly_increasing_series(rows) == ['s1','s3']",
            "assert sql_strictly_increasing_series([]) == []",
            "assert sql_strictly_increasing_series([('a',2,10),('a',1,20)]) == []",
            "assert sql_strictly_increasing_series([('z',1,1),('z',2,2),('z',3,3)]) == ['z']",
        ],
        (
            "1. Compute `prev_val = LAG(val) OVER (PARTITION BY sid ORDER BY step_idx)` for each series.\n"
            "2. Assign `bad = CASE WHEN prev_val IS NOT NULL AND val <= prev_val THEN 1 ELSE 0 END` and retain series where `MAX(bad) = 0`.\n"
            "3. Single-point series have `prev_val IS NULL`, so `bad = 0` and qualify automatically.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_strictly_increasing_series(rows: List[Tuple[str, int, int]]) -> List[str]:\n"
            '    """Identify series_ids strictly increasing along step_idx via SQLite LAG()."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE sr(sid TEXT, st INTEGER, v INTEGER)')\n"
            "    conn.executemany('INSERT INTO sr VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH c AS (SELECT sid, CASE WHEN LAG(v) OVER (PARTITION BY sid ORDER BY st) IS NOT NULL '\n"
            "        '  AND v <= LAG(v) OVER (PARTITION BY sid ORDER BY st) THEN 1 ELSE 0 END AS bad FROM sr) '\n"
            "        'SELECT sid FROM c GROUP BY sid HAVING MAX(bad) = 0 ORDER BY sid'\n"
            "    )\n"
            "    out = [str(r[0]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_foreign_key_parent_summary",
        "SQLite Left Join + Aggregate: Include Zero-Order Customers in Spend Report",
        "Given `customers: list[tuple[int, str]]` `(cust_id, name)` and `orders: list[tuple[int, int, int]]` `(order_id, cust_id, amount)`, use `LEFT JOIN` + `COALESCE` to return sorted `[(cust_id, name, order_count, total_spend)]` preserving customers with 0 orders.",
        "sql_customer_order_summary",
        [
            "assert sql_customer_order_summary([(1,'Ada'),(2,'Bob')], [(10,1,40),(11,1,60)]) == [(1,'Ada',2,100),(2,'Bob',0,0)]",
            "assert sql_customer_order_summary([], [(10,1,40)]) == []",
            "assert sql_customer_order_summary([(5,'Zoe')], []) == [(5,'Zoe',0,0)]",
            "assert sql_customer_order_summary([(1,'A')], [(1,1,0)]) == [(1,'A',1,0)]",
        ],
        (
            "1. Anchor the query on `customers LEFT JOIN orders ON orders.cid = customers.id` so zero-order customers are never dropped.\n"
            "2. Critical SQL nuance: count `COUNT(orders.oid)` rather than `COUNT(*)`, because `LEFT JOIN` emits 1 `NULL`-padded row for zero-order customers (`COUNT(*) == 1`, whereas `COUNT(orders.oid) == 0`)!\n"
            "3. Wrap `SUM(orders.amt)` in `COALESCE(..., 0)` and sort by `customers.id`.\n"
            "4. Complexity: O(C log C + O log C) time and O(C + O) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_customer_order_summary(\n"
            "    customers: List[Tuple[int, str]],\n"
            "    orders: List[Tuple[int, int, int]],\n"
            ") -> List[Tuple[int, str, int, int]]:\n"
            '    """Summarize order count and spend per customer including zero-order rows."""\n'
            "    if not customers:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE cust(id INTEGER PRIMARY KEY, name TEXT)')\n"
            "    conn.execute('CREATE TABLE ord(oid INTEGER PRIMARY KEY, cid INTEGER, amt INTEGER)')\n"
            "    conn.execute('CREATE INDEX idx_ocid ON ord(cid)')\n"
            "    conn.executemany('INSERT INTO cust VALUES (?, ?)', customers)\n"
            "    conn.executemany('INSERT INTO ord VALUES (?, ?, ?)', orders)\n"
            "    q = (\n"
            "        'SELECT c.id, c.name, COUNT(o.oid), COALESCE(SUM(o.amt), 0) '\n"
            "        'FROM cust c LEFT JOIN ord o ON o.cid = c.id GROUP BY c.id, c.name ORDER BY c.id'\n"
            "    )\n"
            "    out = [(int(i), str(n), int(cnt), int(tot)) for i, n, cnt, tot in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_json_group_distinct",
        "SQLite JSON1 Update: Append Unique Tag Inside JSON Array Column",
        "Given `(item_id, json_tags_array)` rows and `(item_id, new_tag)` additions, append `new_tag` ONLY if it does not already exist in that item's JSON array (`NOT EXISTS (SELECT 1 FROM json_each(...) WHERE value = ?)`), returning sorted `[(item_id, tags_list)]`.",
        "sql_append_unique_json_tags",
        [
            "assert sql_append_unique_json_tags([(1,'[\"a\"]'),(2,'[]')], [(1,'a'),(1,'b'),(2,'x')]) == [(1,['a','b']),(2,['x'])]",
            "assert sql_append_unique_json_tags([], [(1,'a')]) == []",
            "assert sql_append_unique_json_tags([(1,'[]')], []) == [(1,[])]",
            "assert sql_append_unique_json_tags([(1,'[\"a\"]')], [(99,'z')]) == [(1,['a'])]",
        ],
        (
            "1. Parse and extend JSON arrays atomically via `json_insert(tags, '$[#]', ?)` (`$[#]` appends cleanly at the end of a SQLite JSON array!).\n"
            "2. Guard each `UPDATE` with `AND NOT EXISTS (SELECT 1 FROM json_each(tags) WHERE value = ?)` so duplicate tags are skipped idempotently.\n"
            "3. Handle missing `item_id`s, empty arrays, and empty update lists cleanly.\n"
            "4. Complexity: O(N + U * A) time and O(N) space."
        ),
        (
            "import json\n"
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_append_unique_json_tags(\n"
            "    items: List[Tuple[int, str]],\n"
            "    additions: List[Tuple[int, str]],\n"
            ") -> List[Tuple[int, List[str]]]:\n"
            '    """Idempotently append new tags into SQLite JSON array columns via json_insert."""\n'
            "    if not items:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE it(id INTEGER PRIMARY KEY, tags TEXT NOT NULL)')\n"
            "    conn.executemany('INSERT INTO it VALUES (?, ?)', items)\n"
            "    for iid, tag in additions:\n"
            "        conn.execute(\n"
            "            \"UPDATE it SET tags = json_insert(tags, '$[#]', ?) \"\n"
            "            'WHERE id = ? AND NOT EXISTS (SELECT 1 FROM json_each(it.tags) WHERE value = ?)',\n"
            "            (tag, iid, tag),\n"
            "        )\n"
            "    out = [(int(i), json.loads(t)) for i, t in conn.execute('SELECT id, tags FROM it ORDER BY id').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_multi_step_dependency_depth",
        "SQLite Recursive CTE: Compute All Indirect Package Dependencies (Transitive)",
        "Given direct package dependency pairs `[(pkg, dep), ...]` and a query list `targets: list[str]`, return `{pkg: sorted_unique_transitive_deps}` for each target (excluding `pkg` itself even if cycles exist).",
        "sql_transitive_package_deps",
        [
            "deps = [('a','b'),('b','c'),('c','d'),('c','a')]; assert sql_transitive_package_deps(deps, ['a','z']) == {'a':['b','c','d'],'z':[]}",
            "assert sql_transitive_package_deps([], ['x']) == {'x': []}",
            "assert sql_transitive_package_deps([('a','b')], []) == {}",
            "assert sql_transitive_package_deps([('x','y'),('x','z')], ['x']) == {'x':['y','z']}",
        ],
        (
            "1. Seed recursive CTE per target `(target, direct_dep)` and expand via `JOIN deps d ON d.pkg = r.dep` using `UNION` so cycles terminate automatically!\n"
            "2. Filter out self-edges `r.dep != r.root` and group or sort alphabetically per target.\n"
            "3. Handle unknown targets (`[]`) and empty graphs cleanly.\n"
            "4. Complexity: O(|T| * E log V) worst-case and O(V + E) space."
        ),
        (
            "import sqlite3\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def sql_transitive_package_deps(edges: List[Tuple[str, str]], targets: List[str]) -> Dict[str, List[str]]:\n"
            '    """Compute cycle-safe transitive package dependencies in SQLite."""\n'
            "    if not targets:\n"
            "        return {}\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE d(pkg TEXT, dep TEXT)')\n"
            "    conn.execute('CREATE INDEX idx_dp ON d(pkg)')\n"
            "    conn.executemany('INSERT INTO d VALUES (?, ?)', edges)\n"
            "    out: Dict[str, List[str]] = {t: [] for t in targets}\n"
            "    q = (\n"
            "        'WITH RECURSIVE tr(dep) AS ('\n"
            "        '  SELECT dep FROM d WHERE pkg = ? '\n"
            "        '  UNION '\n"
            "        '  SELECT d.dep FROM d JOIN tr ON d.pkg = tr.dep'\n"
            "        ') SELECT dep FROM tr WHERE dep != ? ORDER BY dep'\n"
            "    )\n"
            "    for t in sorted(set(targets)):\n"
            "        out[t] = [str(r[0]) for r in conn.execute(q, (t, t)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_rate_conversion_ab",
        "SQLite A/B Experiment Summary: Users, Conversions & Rounded Rate per Variant",
        "Given `(variant, user_id, converted_bool)` impression/conversion logs (a user can log multiple rows per variant; converted iff any row has `converted_bool=True`), return sorted `[(variant, unique_users, converted_users, round(conv_rate_pct, 2))]`.",
        "sql_ab_test_summary",
        [
            "rows = [('A','u1',False),('A','u1',True),('A','u2',False),('B','u3',True)]; assert sql_ab_test_summary(rows) == [('A',2,1,50.0),('B',1,1,100.0)]",
            "assert sql_ab_test_summary([]) == []",
            "assert sql_ab_test_summary([('A','u1',False)]) == [('A',1,0,0.0)]",
            "assert sql_ab_test_summary([('A','u1',True),('A','u1',True)]) == [('A',1,1,100.0)]",
        ],
        (
            "1. Aggregate first to `(variant, user_id)` grain using `MAX(converted)` so duplicate impressions or repeat clicks never inflate user denominator or conversion numerator.\n"
            "2. Aggregate per `variant`: `COUNT(*)`, `SUM(conv)`, and `ROUND(SUM(conv) * 100.0 / COUNT(*), 2)`.\n"
            "3. Handle empty experiment logs and 0%-conversion variants cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_ab_test_summary(rows: List[Tuple[str, str, bool]]) -> List[Tuple[str, int, int, float]]:\n"
            '    """Summarize unique-user A/B conversion rates per variant in SQLite."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ab(var TEXT, uid TEXT, conv INTEGER)')\n"
            "    conn.executemany('INSERT INTO ab VALUES (?, ?, ?)', [(v, u, 1 if c else 0) for v, u, c in rows])\n"
            "    q = (\n"
            "        'WITH per_u AS (SELECT var, uid, MAX(conv) AS c FROM ab GROUP BY var, uid) '\n"
            "        'SELECT var, COUNT(*), SUM(c), ROUND(SUM(c) * 100.0 / COUNT(*), 2) FROM per_u GROUP BY var ORDER BY var'\n"
            "    )\n"
            "    out = [(str(v), int(n), int(c), float(r)) for v, n, c, r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_row_diff_between_dates",
        "SQLite Temporal Join: Compare Latest Metric vs Prior Day Baseline",
        "Given `(metric, day, value)` points, compute `(metric, day, value - prev_day_value)` ONLY where `day - 1` exists for that same `metric` (using an indexed self-join on `(metric, day)`), sorted by `(metric, day)`.",
        "sql_exact_prev_day_delta",
        [
            "rows = [('m1',1,10),('m1',2,15),('m1',4,30)]; assert sql_exact_prev_day_delta(rows) == [('m1', 2, 5)]",
            "assert sql_exact_prev_day_delta([('m1',1,10),('m1',3,20)]) == []",
            "assert sql_exact_prev_day_delta([]) == []",
            "assert sql_exact_prev_day_delta([('m1',2,5),('m1',1,8)]) == [('m1', 2, -3)]",
        ],
        (
            "1. Unlike `LAG()` (which pairs day `4` with day `2` across a gap!), joining `cur` to `prev` on `prev.metric = cur.metric AND prev.day = cur.day - 1` enforces exact calendar day adjacency!\n"
            "2. Enforce `(metric, day) PRIMARY KEY` so the lookup probe `cur.day - 1` hits the primary index in O(log N).\n"
            "3. Handle gapped days, negative deltas, and empty inputs cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_exact_prev_day_delta(rows: List[Tuple[str, int, int]]) -> List[Tuple[str, int, int]]:\n"
            '    """Compute exact day-over-day delta only when day - 1 exists in SQLite."""\n'
            "    if len(rows) < 2:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE m(k TEXT, d INTEGER, v INTEGER, PRIMARY KEY(k, d))')\n"
            "    conn.executemany('INSERT OR REPLACE INTO m VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'SELECT c.k, c.d, c.v - p.v FROM m c JOIN m p '\n"
            "        'ON p.k = c.k AND p.d = c.d - 1 ORDER BY c.k, c.d'\n"
            "    )\n"
            "    out = [(str(k), int(d), int(dv)) for k, d, dv in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_multi_column_null_safe_eq",
        "SQLite NULL-Safe `IS` Comparison: Find Unchanged vs Changed Nullable Attributes",
        "Given `(id, old_tag, new_tag)` rows where tags may be `None`, return sorted `id`s where `old_tag` and `new_tag` actually differ using SQLite's `IS NOT` null-safe inequality (`None` vs `None` counts as unchanged!).",
        "sql_null_safe_changed_ids",
        [
            "assert sql_null_safe_changed_ids([(1,None,None),(2,None,'a'),(3,'a',None),(4,'a','a'),(5,'a','b')]) == [2, 3, 5]",
            "assert sql_null_safe_changed_ids([(1,None,None)]) == []",
            "assert sql_null_safe_changed_ids([]) == []",
            "assert sql_null_safe_changed_ids([(9,'x','x')]) == []",
        ],
        (
            "1. Standard SQL `!=` evaluates `NULL != 'a'` to `UNKNOWN` (falsy in `WHERE`!), silently dropping transitions between `NULL` and non-null values!\n"
            "2. SQLite's `old IS NOT new` (standard SQL `IS DISTINCT FROM`) treats `NULL` as equal to `NULL` and distinct from any non-null string.\n"
            "3. Handle empty inputs and all-null pairs cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sql_null_safe_changed_ids(rows: List[Tuple[int, Optional[str], Optional[str]]]) -> List[int]:\n"
            '    """Detect changed nullable tags via SQLite NULL-safe IS NOT operator."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE chg(id INTEGER PRIMARY KEY, o TEXT, n TEXT)')\n"
            "    conn.executemany('INSERT INTO chg VALUES (?, ?, ?)', rows)\n"
            "    out = [int(r[0]) for r in conn.execute('SELECT id FROM chg WHERE o IS NOT n ORDER BY id').fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_top_k_distinct_per_group",
        "SQLite Group Quota: Up to K Items per Category Prioritized by Score",
        "Given `(category, item, score)` candidates and `k >= 1`, select up to `k` distinct `item`s per `category` ordered by `(score DESC, item ASC)`, returning sorted `[(category, item, score)]` by `(category, score DESC, item)`.",
        "sql_cap_k_per_category",
        [
            "rows = [('a','i1',10),('a','i2',30),('a','i3',20),('b','x',5)]; assert sql_cap_k_per_category(rows, 2) == [('a','i2',30),('a','i3',20),('b','x',5)]",
            "assert sql_cap_k_per_category([('a','x',1),('a','x',9)], 2) == [('a','x',9)]",
            "assert sql_cap_k_per_category([], 3) == []",
            "assert sql_cap_k_per_category([('a','x',5)], 0) == []",
        ],
        (
            "1. Collapse duplicate `(category, item)` keeping `MAX(score)` in a `best` CTE first.\n"
            "2. Rank items per category via `ROW_NUMBER() OVER (PARTITION BY cat ORDER BY ms DESC, item ASC)` and retain `rn <= k`.\n"
            "3. Guard `k <= 0` and empty candidate lists cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_cap_k_per_category(rows: List[Tuple[str, str, int]], k: int) -> List[Tuple[str, str, int]]:\n"
            '    """Select top-k distinct items per category ordered by (score DESC, item ASC)."""\n'
            "    if not rows or k <= 0:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE c(cat TEXT, item TEXT, s INTEGER)')\n"
            "    conn.executemany('INSERT INTO c VALUES (?, ?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH best AS (SELECT cat, item, MAX(s) AS ms FROM c GROUP BY cat, item), '\n"
            "        'rk AS (SELECT cat, item, ms, ROW_NUMBER() OVER (PARTITION BY cat ORDER BY ms DESC, item ASC) AS rn FROM best) '\n"
            "        'SELECT cat, item, ms FROM rk WHERE rn <= ? ORDER BY cat, ms DESC, item'\n"
            "    )\n"
            "    out = [(str(c), str(i), int(s)) for c, i, s in conn.execute(q, (k,)).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_explain_in_list_vs_temp",
        "SQLite Recursive Split: Parse Comma-Separated Tag String Into Rows in Pure SQL",
        "Given `(doc_id, csv_tags)` rows (where `csv_tags` has comma-separated tags without JSON brackets), split `csv_tags` cleanly inside SQLite using `WITH RECURSIVE` + `instr()`/`substr()` and return sorted `[(tag, doc_count)]` ignoring empty tokens.",
        "sql_split_csv_tags_recursive",
        [
            "assert sql_split_csv_tags_recursive([(1,'py,sql,py'),(2,'sql, ,rust')]) == [('py',1),('rust',1),('sql',2)]",
            "assert sql_split_csv_tags_recursive([(1,'')]) == []",
            "assert sql_split_csv_tags_recursive([]) == []",
            "assert sql_split_csv_tags_recursive([(1,'solo')]) == [('solo',1)]",
        ],
        (
            "1. Seed recursive CTE with `(doc_id, '', csv_tags || ',')` so every token terminates cleanly with a sentinel comma!\n"
            "2. At each step while `rest != ''`, slice `tok = trim(substr(rest, 1, instr(rest, ',') - 1))` and advance `rest = substr(rest, instr(rest, ',') + 1)`.\n"
            "3. Deduplicate `(doc_id, tok)` for non-empty tokens and count distinct documents per tag.\n"
            "4. Complexity: O(N * T log N) time and O(N * T) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_split_csv_tags_recursive(rows: List[Tuple[int, str]]) -> List[Tuple[str, int]]:\n"
            '    """Split comma-delimited tag strings inside SQLite via WITH RECURSIVE."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE d(id INTEGER, csv TEXT)')\n"
            "    conn.executemany('INSERT INTO d VALUES (?, ?)', rows)\n"
            "    q = (\n"
            "        'WITH RECURSIVE sp(id, tok, rest) AS ('\n"
            "        \"  SELECT id, '', csv || ',' FROM d \"\n"
            "        '  UNION ALL '\n"
            "        \"  SELECT id, trim(substr(rest, 1, instr(rest, ',') - 1)), substr(rest, instr(rest, ',') + 1) \"\n"
            "        \"  FROM sp WHERE rest != ''\"\n"
            "        \"), uniq AS (SELECT DISTINCT id, tok FROM sp WHERE tok != '') \"\n"
            "        'SELECT tok, COUNT(*) FROM uniq GROUP BY tok ORDER BY tok'\n"
            "    )\n"
            "    out = [(str(t), int(c)) for t, c in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_sqlite_seed(
        "sql_distinct_window_streak_multi_index_or_union",
        "SQLite Index Tuning: Rewrite OR Predicate Into Indexed UNION for Query Plan",
        "Create `logs(a INT, b INT, val TEXT)` with `idx_a ON logs(a)` and `idx_b ON logs(b)` and inspect `EXPLAIN QUERY PLAN` for `SELECT id, val FROM logs WHERE a=1 UNION SELECT id, val FROM logs WHERE b=2` (with explicit `id INTEGER PRIMARY KEY`), returning `(uses_search_both, plan_lines)`.",
        "sql_verify_union_index_plan",
        [
            "ok, lines = sql_verify_union_index_plan(); assert ok is True and len(lines) >= 2",
            "_, lines = sql_verify_union_index_plan(); assert all('SCAN' not in ln.upper() for ln in lines if 'MULTI-INDEX' not in ln.upper() and 'TEMP' not in ln.upper())",
            "assert isinstance(sql_verify_union_index_plan()[1], list)",
            "assert sql_verify_union_index_plan()[0] is True",
        ],
        (
            "1. Rewriting `WHERE a = 1 OR b = 2` as `SELECT ... WHERE a = 1 UNION SELECT ... WHERE b = 2` guarantees SQLite executes two clean `SEARCH ... USING INDEX` probes followed by duplicate elimination.\n"
            "2. Check `EXPLAIN QUERY PLAN` lines confirming at least two `SEARCH` operations and zero base-table `SCAN`s.\n"
            "3. Return both boolean assertion and raw plan lines cleanly.\n"
            "4. Complexity: O(1) query-plan check."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sql_verify_union_index_plan() -> Tuple[bool, List[str]]:\n"
            '    """Verify UNION rewrite uses SEARCH on both separate single-column indexes."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE logs(id INTEGER PRIMARY KEY, a INTEGER, b INTEGER, val TEXT)')\n"
            "    conn.execute('CREATE INDEX idx_la ON logs(a)')\n"
            "    conn.execute('CREATE INDEX idx_lb ON logs(b)')\n"
            "    q = 'EXPLAIN QUERY PLAN SELECT id, val FROM logs WHERE a = 1 UNION SELECT id, val FROM logs WHERE b = 2'\n"
            "    lines = [str(r[-1]) for r in conn.execute(q).fetchall()]\n"
            "    conn.close()\n"
            "    search_cnt = sum(1 for ln in lines if 'SEARCH ' in ln.upper())\n"
            "    return (search_cnt >= 2, lines)\n"
        ),
    ),
]
