"""Wave-3 Batch C2: Async, SQLite3, Web/Networking Extensions, & Security (75 verified tasks)."""

from __future__ import annotations

from typing import Any


def _mk_mss(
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


W3_MORE_SYS_SEC_SEEDS: list[dict[str, Any]] = [
    _mk_mss(
        "w3_mss_sqlite_window_rank_percent",
        "sqlite_data",
        "medium",
        "In-Memory SQLite3 Window `DENSE_RANK()`, Running Sum, & `NTILE(4)` Quartiles",
        "Create an in-memory SQLite3 table `scores(dept, emp, pts)` from `rows: list[tuple[dept, emp, pts]]`, query per-department `DENSE_RANK() OVER (PARTITION BY dept ORDER BY pts DESC, emp ASC)`, running department total, and `NTILE(4) OVER (ORDER BY pts DESC, emp ASC)`, returning sorted tuples!",
        "sqlite_window_department_report",
        "O(N log N) SQLite window sort pass",
        ["sqlite3", "window-functions", "dense-rank", "ntile"],
        [
            "res = sqlite_window_department_report([('eng','a',100),('eng','b',100),('eng','c',80),('hr','d',90)]); assert res == [('eng','a',100,1,100), ('eng','b',100,1,200), ('eng','c',80,2,280), ('hr','d',90,1,90)]",
            "assert sqlite_window_department_report([]) == []",
            "res = sqlite_window_department_report([('s','x',10),('s','y',20)]); assert res == [('s','y',20,1,20),('s','x',10,2,30)]",
            "res = sqlite_window_department_report([('a','z',5)]); assert res == [('a','z',5,1,5)]",
            "res = sqlite_window_department_report([('d','b',10),('d','a',10)]); assert res[0][1] == 'a' and res[1][3] == 1",
        ],
        (
            "1. Open `:memory:` SQLite3 connection and bulk-insert `(dept, emp, pts)` cleanly.\n"
            "2. Window frame determinism invariant: specify explicit tie-breaking `emp ASC` inside `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` while ranking `DENSE_RANK() OVER (PARTITION BY dept ORDER BY pts DESC)` so running sums remain strictly deterministic on tied scores!\n"
            "3. Sort final output `(dept, -pts, emp)` cleanly.\n"
            "4. Complexity: O(N log N) SQLite window sort and O(N) memory."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_window_department_report(\n"
            "    rows: List[Tuple[str, str, int]]\n"
            ") -> List[Tuple[str, str, int, int, int]]:\n"
            '    """Compute per-dept dense_rank and deterministic running sum in SQLite3."""\n'
            "    if not rows:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        con.execute('CREATE TABLE scores(dept TEXT, emp TEXT, pts INTEGER)')\n"
            "        con.executemany('INSERT INTO scores VALUES (?, ?, ?)', rows)\n"
            "        cur = con.execute(\n"
            "            '''SELECT dept, emp, pts,\n"
            "                      DENSE_RANK() OVER (PARTITION BY dept ORDER BY pts DESC),\n"
            "                      SUM(pts) OVER (PARTITION BY dept ORDER BY pts DESC, emp ASC\n"
            "                                     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)\n"
            "               FROM scores\n"
            "               ORDER BY dept ASC, pts DESC, emp ASC'''\n"
            "        )\n"
            "        return cur.fetchall()\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sqlite_recursive_cte_bom",
        "sqlite_data",
        "medium",
        "In-Memory SQLite3 Recursive CTE (`WITH RECURSIVE`) Bill-of-Materials Explosion",
        "Compute total atomic component quantities required to build `target_part` using a parameterized SQLite3 `WITH RECURSIVE` CTE over `bom(parent, child, qty)` edges (`rows: list[tuple[str, str, int]]`), returning sorted leaf `[(component, total_qty)]`!",
        "sqlite_recursive_bom_rollup",
        "O(paths) SQLite WITH RECURSIVE aggregation",
        ["sqlite3", "recursive-cte", "bom", "sql"],
        [
            "bom = [('bike','wheel',2),('bike','frame',1),('wheel','spoke',32),('wheel','rim',1)]; assert sqlite_recursive_bom_rollup(bom, 'bike') == [('frame', 1), ('rim', 2), ('spoke', 64)]",
            "assert sqlite_recursive_bom_rollup([], 'leaf') == [('leaf', 1)]",
            "bom = [('a','b',2),('a','c',3),('b','d',4),('c','d',5)]; assert sqlite_recursive_bom_rollup(bom, 'a') == [('d', 23)]",
            "assert sqlite_recursive_bom_rollup([('x','y',3)], 'x') == [('y', 3)]",
            "assert sqlite_recursive_bom_rollup([('a','b',2)], 'unknown') == [('unknown', 1)]",
        ],
        (
            "1. Populate `bom(parent, child, qty)` inside `:memory:` SQLite3.\n"
            "2. Recursive quantity product invariant: anchor `(target_part, 1)` and join `bom` multiplying `acc_qty * edge_qty` across DAG paths (`UNION ALL`), then aggregate `SUM(qty)` strictly over leaf parts absent from `SELECT DISTINCT parent FROM bom`!\n"
            "3. Handle standalone atomic part returning `[(target_part, 1)]`.\n"
            "4. Complexity: O(|expanded DAG paths|) time and O(|nodes|) memory."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_recursive_bom_rollup(\n"
            "    edges: List[Tuple[str, str, int]], target_part: str\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Explode multi-level Bill-of-Materials leaf quantities via SQLite WITH RECURSIVE."""\n'
            "    con = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        con.execute('CREATE TABLE bom(parent TEXT, child TEXT, qty INTEGER)')\n"
            "        con.executemany('INSERT INTO bom VALUES (?, ?, ?)', edges)\n"
            "        cur = con.execute(\n"
            "            '''WITH RECURSIVE tree(part, qty) AS (\n"
            "                   SELECT ?, 1\n"
            "                   UNION ALL\n"
            "                   SELECT b.child, t.qty * b.qty FROM tree t JOIN bom b ON t.part = b.parent\n"
            "               )\n"
            "               SELECT part, SUM(qty) FROM tree\n"
            "               WHERE part NOT IN (SELECT DISTINCT parent FROM bom)\n"
            "               GROUP BY part ORDER BY part ASC''', (target_part,)\n"
            "        )\n"
            "        return cur.fetchall()\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sqlite_gaps_islands_sessions",
        "sqlite_data",
        "hard",
        "SQLite3 Gaps-and-Islands Sessionization (`LAG() + Running SUM()`) Over Timestamps",
        "Group per-user event timestamps `(user_id, ts)` into active sessions in SQLite3 using `LAG(ts)` + gap threshold `gap_sec` (starting a new session whenever `ts - prev_ts > gap_sec`), returning `[(user_id, session_idx_1based, start_ts, end_ts, event_count)]`!",
        "sqlite_sessionize_events",
        "O(N log N) two-stage SQL window sessionization",
        ["sqlite3", "gaps-and-islands", "sessionization", "sql"],
        [
            "ev = [('u1',10),('u1',15),('u1',50),('u1',55),('u2',5)]; assert sqlite_sessionize_events(ev, 20) == [('u1',1,10,15,2), ('u1',2,50,55,2), ('u2',1,5,5,1)]",
            "assert sqlite_sessionize_events([], 10) == []",
            "assert sqlite_sessionize_events([('a', 0), ('a', 10)], 10) == [('a', 1, 0, 10, 2)]",
            "assert sqlite_sessionize_events([('a', 0), ('a', 11)], 10) == [('a', 1, 0, 0, 1), ('a', 2, 11, 11, 1)]",
            "assert sqlite_sessionize_events([('b', 100)], 5) == [('b', 1, 100, 100, 1)]",
        ],
        (
            "1. Compute boolean `is_new = CASE WHEN prev_ts IS NULL OR ts - prev_ts > ? THEN 1 ELSE 0 END` via `LAG(ts)` partitioned by `user_id`.\n"
            "2. Cumulative island-ID invariant: summing `is_new` over `ROWS UNBOUNDED PRECEDING` assigns monotonic integer session IDs `1, 2, ...` per user without self-joins, enabling single `GROUP BY user_id, sess_id` aggregation!\n"
            "3. Sort final sessions by `(user_id, sess_id)`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_sessionize_events(\n"
            "    events: List[Tuple[str, int]], gap_sec: int\n"
            ") -> List[Tuple[str, int, int, int, int]]:\n"
            '    """Sessionize user events by inactivity gap using SQLite window gaps-and-islands."""\n'
            "    if not events:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        con.execute('CREATE TABLE ev(uid TEXT, ts INTEGER)')\n"
            "        con.executemany('INSERT INTO ev VALUES (?, ?)', events)\n"
            "        cur = con.execute(\n"
            "            '''WITH flagged AS (\n"
            "                   SELECT uid, ts,\n"
            "                          CASE WHEN LAG(ts) OVER (PARTITION BY uid ORDER BY ts) IS NULL\n"
            "                                 OR ts - LAG(ts) OVER (PARTITION BY uid ORDER BY ts) > ?\n"
            "                               THEN 1 ELSE 0 END AS is_new\n"
            "                   FROM ev\n"
            "               ), grouped AS (\n"
            "                   SELECT uid, ts,\n"
            "                          SUM(is_new) OVER (PARTITION BY uid ORDER BY ts ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS sid\n"
            "                   FROM flagged\n"
            "               )\n"
            "               SELECT uid, sid, MIN(ts), MAX(ts), COUNT(*) FROM grouped\n"
            "               GROUP BY uid, sid ORDER BY uid ASC, sid ASC''', (gap_sec,)\n"
            "        )\n"
            "        return cur.fetchall()\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sqlite_retention_cohort",
        "sqlite_data",
        "medium",
        "SQLite3 Day-0 User Retention Cohort Table (`D0`, `D1`, `D7` Active Counts)",
        "Given signup dates `users(uid, signup_day)` and activity events `activity(uid, day)`, compute per-cohort `(cohort_day, cohort_size, d1_retained, d7_retained)` strictly inside SQLite3 (`DISTINCT` active users on `signup_day + 1` and `signup_day + 7`)!",
        "sqlite_cohort_retention",
        "O(N log N) SQLite LEFT JOIN + DISTINCT count",
        ["sqlite3", "cohort-retention", "analytics", "sql"],
        [
            "res = sqlite_cohort_retention([('u1',1),('u2',1),('u3',2)], [('u1',1),('u1',2),('u1',8),('u2',2),('u3',3)]); assert res == [(1, 2, 2, 1), (2, 1, 1, 0)]",
            "assert sqlite_cohort_retention([], []) == []",
            "assert sqlite_cohort_retention([('u1', 5)], []) == [(5, 1, 0, 0)]",
            "res = sqlite_cohort_retention([('u1', 1)], [('u1', 2), ('u1', 2)]); assert res == [(1, 1, 1, 0)]",
            "res = sqlite_cohort_retention([('a', 10)], [('a', 17)]); assert res == [(10, 1, 0, 1)]",
        ],
        (
            "1. Store `users(uid, sday)` and `act(uid, aday)` in SQLite3 `:memory:`.\n"
            "2. Duplicate-event deduplication invariant: `COUNT(DISTINCT CASE WHEN a.aday = u.sday + 1 THEN u.uid END)` deduplicates repeat same-day logins cleanly without multiplying cohort percentages!\n"
            "3. Preserve zero-activity cohorts via `LEFT JOIN`.\n"
            "4. Complexity: O((U + A) log(U + A)) time."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_cohort_retention(\n"
            "    users: List[Tuple[str, int]], activity: List[Tuple[str, int]]\n"
            ") -> List[Tuple[int, int, int, int]]:\n"
            '    """Compute per-signup-day D1 and D7 retained user counts in SQLite3."""\n'
            "    if not users:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        con.execute('CREATE TABLE users(uid TEXT, sday INTEGER)')\n"
            "        con.execute('CREATE TABLE act(uid TEXT, aday INTEGER)')\n"
            "        con.executemany('INSERT INTO users VALUES (?, ?)', users)\n"
            "        con.executemany('INSERT INTO act VALUES (?, ?)', activity)\n"
            "        cur = con.execute(\n"
            "            '''SELECT u.sday,\n"
            "                      COUNT(DISTINCT u.uid),\n"
            "                      COUNT(DISTINCT CASE WHEN a.aday = u.sday + 1 THEN u.uid END),\n"
            "                      COUNT(DISTINCT CASE WHEN a.aday = u.sday + 7 THEN u.uid END)\n"
            "               FROM users u LEFT JOIN act a ON u.uid = a.uid\n"
            "               GROUP BY u.sday ORDER BY u.sday ASC'''\n"
            "        )\n"
            "        return cur.fetchall()\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sqlite_fts_bm25_sim",
        "sqlite_data",
        "medium",
        "SQLite3 FTS5 Full-Text Inverted Search with `bm25()` Snippet Highlighting",
        "Index `(doc_id, title, body)` into an in-memory SQLite3 `FTS5` virtual table with Porter stemming (`tokenize='porter unicode61'`), execute a phrase/boolean `MATCH` query, and return matching `(doc_id, snippet)` ranked by `bm25()` ascending (best match first)!",
        "sqlite_fts5_search",
        "O(posting_list) FTS5 inverted index BM25",
        ["sqlite3", "fts5", "bm25", "full-text-search"],
        [
            "docs = [(1, 'Distributed Raft', 'Consensus logs replicate safely across nodes'), (2, 'Cooking Soup', 'Boil carrots and water')]; res = sqlite_fts5_search(docs, 'replicating consensus'); assert len(res) == 1 and res[0][0] == 1 and '[' in res[0][1]",
            "assert sqlite_fts5_search([], 'raft') == []",
            "docs = [(1, 'Alpha', 'python sqlite indexing'), (2, 'Beta', 'python indexing sqlite python')]; res = sqlite_fts5_search(docs, 'python'); assert [r[0] for r in res] == [2, 1]",
            "assert sqlite_fts5_search([(1, 'T', 'hello world')], 'missing') == []",
            "docs = [(5, 'Sec', 'OAuth PKCE token verification')]; assert sqlite_fts5_search(docs, '\"token verification\"')[0][0] == 5",
        ],
        (
            "1. Create `VIRTUAL TABLE docs USING fts5(doc_id UNINDEXED, title, body, tokenize='porter unicode61')`.\n"
            "2. BM25 negative-score ordering invariant: SQLite FTS5 `bm25(docs)` returns NEGATIVE scores for better matches, so `ORDER BY bm25(docs) ASC, doc_id ASC` ranks highest-relevance documents first alongside Porter-stemmed snippet tags!\n"
            "3. Guard empty query / zero hits cleanly.\n"
            "4. Complexity: O(|query_terms| * df) posting intersection."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_fts5_search(\n"
            "    docs: List[Tuple[int, str, str]], query: str\n"
            ") -> List[Tuple[int, str]]:\n"
            '    """Search documents using SQLite3 FTS5 Porter tokenizer and BM25 ranking."""\n'
            "    if not docs or not query.strip():\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        con.execute(\"CREATE VIRTUAL TABLE docs USING fts5(doc_id UNINDEXED, title, body, tokenize='porter unicode61')\")\n"
            "        con.executemany('INSERT INTO docs(doc_id, title, body) VALUES (?, ?, ?)', docs)\n"
            "        cur = con.execute(\n"
            "            \"SELECT CAST(doc_id AS INTEGER), snippet(docs, 2, '[', ']', '...', 8) \"\n"
            "            \"FROM docs WHERE docs MATCH ? ORDER BY bm25(docs) ASC, CAST(doc_id AS INTEGER) ASC\",\n"
            "            (query,),\n"
            "        )\n"
            "        return cur.fetchall()\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sqlite_json1_agg_rollup",
        "sqlite_data",
        "easy",
        "SQLite3 JSON1 (`json_extract` + `json_group_array`) Event Rollup Aggregator",
        "Ingest JSON string payloads into an in-memory SQLite3 table, filter `status = 'ok'`, extract `$.service` and `$.latency_ms` via SQLite `json_extract`, and aggregate per-service sorted `avg_latency` and `json_group_array` of trace IDs!",
        "sqlite_json1_service_rollup",
        "O(N log N) SQLite JSON1 parse + group",
        ["sqlite3", "json1", "aggregation", "observability"],
        [
            "logs = ['{\"id\":\"t1\",\"service\":\"auth\",\"status\":\"ok\",\"latency_ms\":10}', '{\"id\":\"t2\",\"service\":\"auth\",\"status\":\"err\",\"latency_ms\":999}', '{\"id\":\"t3\",\"service\":\"auth\",\"status\":\"ok\",\"latency_ms\":20}']; res = sqlite_json1_service_rollup(logs); assert res == [('auth', 15.0, ['t1', 't3'])]",
            "assert sqlite_json1_service_rollup([]) == []",
            "logs = ['{\"id\":\"x\",\"service\":\"pay\",\"status\":\"err\",\"latency_ms\":5}']; assert sqlite_json1_service_rollup(logs) == []",
            "logs = ['{\"id\":\"a\",\"service\":\"db\",\"status\":\"ok\",\"latency_ms\":4}']; assert sqlite_json1_service_rollup(logs) == [('db', 4.0, ['a'])]",
            "logs = ['{\"id\":\"z\",\"service\":\"b\",\"status\":\"ok\",\"latency_ms\":2}', '{\"id\":\"a\",\"service\":\"b\",\"status\":\"ok\",\"latency_ms\":6}']; assert sqlite_json1_service_rollup(logs) == [('b', 4.0, ['a', 'z'])]",
        ],
        (
            "1. Load raw JSON event lines into `events(payload TEXT)` using parameterized `executemany`.\n"
            "2. Pre-sorted subquery rollup invariant: sort filtered rows by `trace_id` inside a CTE before calling `json_group_array(id)` so the resulting JSON array order stays 100% deterministic across SQLite builds!\n"
            "3. Parse `json_group_array` output back into Python `list[str]` cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import json\n"
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_json1_service_rollup(\n"
            "    raw_logs: List[str]\n"
            ") -> List[Tuple[str, float, List[str]]]:\n"
            '    """Extract JSON fields and rollup per-service ok latencies in SQLite3 JSON1."""\n'
            "    if not raw_logs:\n"
            "        return []\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        con.execute('CREATE TABLE ev(raw TEXT)')\n"
            "        con.executemany('INSERT INTO ev VALUES (?)', [(s,) for s in raw_logs])\n"
            "        cur = con.execute(\n"
            "            '''WITH ok_ev AS (\n"
            "                   SELECT json_extract(raw, '$.service') AS svc,\n"
            "                          json_extract(raw, '$.id') AS tid,\n"
            "                          CAST(json_extract(raw, '$.latency_ms') AS REAL) AS lat\n"
            "                   FROM ev\n"
            "                   WHERE json_extract(raw, '$.status') = 'ok'\n"
            "                   ORDER BY tid ASC\n"
            "               )\n"
            "               SELECT svc, ROUND(AVG(lat), 4), json_group_array(tid)\n"
            "               FROM ok_ev GROUP BY svc ORDER BY svc ASC'''\n"
            "        )\n"
            "        return [(svc, avg_l, json.loads(ids_j)) for svc, avg_l, ids_j in cur.fetchall()]\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sqlite_trigger_audit_ledger",
        "sqlite_data",
        "medium",
        "SQLite3 Append-Only Audit Trigger Blocking Negative Balances (`RAISE(ABORT)`) & Logging Deltas",
        "Configure an in-memory SQLite3 schema `accounts(id, bal)` + `audit(acct_id, old_bal, new_bal)` with `BEFORE UPDATE` overdraft guard `RAISE(ABORT, 'overdraft')` and `AFTER UPDATE` immutable audit trigger, apply `(acct_id, delta)` transfers, and return `(final_balances, audit_rows, rejected_count)`!",
        "sqlite_trigger_audited_ledger",
        "O(T) atomic SQLite triggers and rollbacks",
        ["sqlite3", "triggers", "ledger", "atomicity"],
        [
            "bals, aud, rej = sqlite_trigger_audited_ledger({'a': 100}, [('a', -40), ('a', -70), ('a', 10)]); assert bals == {'a': 70} and rej == 1 and aud == [('a', 100, 60), ('a', 60, 70)]",
            "assert sqlite_trigger_audited_ledger({}, []) == ({}, [], 0)",
            "bals, aud, rej = sqlite_trigger_audited_ledger({'x': 0}, [('x', -1)]); assert bals == {'x': 0} and rej == 1 and aud == []",
            "bals, aud, rej = sqlite_trigger_audited_ledger({'x': 50}, [('x', 25)]); assert bals == {'x': 75} and rej == 0",
            "bals, aud, rej = sqlite_trigger_audited_ledger({'a': 10, 'b': 20}, [('b', -20)]); assert bals == {'a': 10, 'b': 0} and rej == 0",
        ],
        (
            "1. Define `BEFORE UPDATE ON accounts WHEN NEW.bal < 0 BEGIN SELECT RAISE(ABORT, 'overdraft'); END`.\n"
            "2. Database-enforced invariant: rejecting overdraft inside a DB trigger ensures even buggy application updates can NEVER leave a negative balance or emit spurious audit rows (`AFTER UPDATE` fires ONLY after `BEFORE UPDATE` succeeds)!\n"
            "3. Catch `sqlite3.IntegrityError` cleanly incrementing `rejected_count`.\n"
            "4. Complexity: O(|ops|) SQL statements."
        ),
        (
            "import sqlite3\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def sqlite_trigger_audited_ledger(\n"
            "    initial: Dict[str, int], deltas: List[Tuple[str, int]]\n"
            ") -> Tuple[Dict[str, int], List[Tuple[str, int, int]], int]:\n"
            '    """Enforce non-negative ledger invariants and append-only audit via SQLite triggers."""\n'
            "    if not initial:\n"
            "        return {}, [], 0\n"
            "    con = sqlite3.connect(':memory:', isolation_level=None)\n"
            "    try:\n"
            "        con.executescript(\n"
            "            '''CREATE TABLE accounts(id TEXT PRIMARY KEY, bal INTEGER NOT NULL);\n"
            "               CREATE TABLE audit(seq INTEGER PRIMARY KEY AUTOINCREMENT, aid TEXT, old_b INTEGER, new_b INTEGER);\n"
            "               CREATE TRIGGER no_overdraft BEFORE UPDATE ON accounts\n"
            "               WHEN NEW.bal < 0 BEGIN SELECT RAISE(ABORT, 'overdraft'); END;\n"
            "               CREATE TRIGGER log_upd AFTER UPDATE ON accounts\n"
            "               BEGIN INSERT INTO audit(aid, old_b, new_b) VALUES (NEW.id, OLD.bal, NEW.bal); END;'''\n"
            "        )\n"
            "        con.executemany('INSERT INTO accounts VALUES (?, ?)', sorted(initial.items()))\n"
            "        rej = 0\n"
            "        for aid, d in deltas:\n"
            "            try:\n"
            "                con.execute('UPDATE accounts SET bal = bal + ? WHERE id = ?', (d, aid))\n"
            "            except sqlite3.IntegrityError:\n"
            "                rej += 1\n"
            "        bals = dict(con.execute('SELECT id, bal FROM accounts ORDER BY id').fetchall())\n"
            "        aud = con.execute('SELECT aid, old_b, new_b FROM audit ORDER BY seq').fetchall()\n"
            "        return bals, aud, rej\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sqlite_upsert_optimistic_cas",
        "sqlite_data",
        "medium",
        "SQLite3 Optimistic Concurrency Control (`OCC` Compare-And-Swap `version`) Updater",
        "Implement optimistic CAS updates `('cas', key, expected_ver, new_val)` and unconditional `'init'` upserts (`ON CONFLICT DO UPDATE`) in SQLite3, incrementing `version` only when `version == expected_ver`, returning `(applied_flags, final_state_dict)`!",
        "sqlite_optimistic_cas_store",
        "O(Q) single-statement atomic CAS WHERE version=?",
        ["sqlite3", "optimistic-locking", "cas", "upsert"],
        [
            "flags, st = sqlite_optimistic_cas_store([('init', 'k1', 'v1'), ('cas', 'k1', 1, 'v2'), ('cas', 'k1', 1, 'stale'), ('cas', 'k1', 2, 'v3')]); assert flags == [True, False, True] and st == {'k1': ('v3', 3)}",
            "assert sqlite_optimistic_cas_store([]) == ([], {})",
            "flags, st = sqlite_optimistic_cas_store([('cas', 'missing', 1, 'x')]); assert flags == [False] and st == {}",
            "flags, st = sqlite_optimistic_cas_store([('init', 'a', '1'), ('init', 'a', '2')]); assert st == {'a': ('2', 2)}",
            "flags, st = sqlite_optimistic_cas_store([('init', 'a', 'x'), ('cas', 'a', 0, 'y')]); assert flags == [False]",
        ],
        (
            "1. Create `kv(k TEXT PRIMARY KEY, v TEXT, ver INTEGER)`.\n"
            "2. Atomic single-UPDATE CAS invariant: executing `UPDATE kv SET v=?, ver=ver+1 WHERE k=? AND ver=?` and checking `cur.rowcount == 1` detects stale concurrent writers without read-modify-write races!\n"
            "3. Handle `'init'` via `INSERT ... ON CONFLICT(k) DO UPDATE SET v=excluded.v, ver=kv.ver+1`.\n"
            "4. Complexity: O(|ops|) SQL statements."
        ),
        (
            "import sqlite3\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def sqlite_optimistic_cas_store(\n"
            "    ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[bool], Dict[str, Tuple[str, int]]]:\n"
            '    """Execute SQLite3 upserts and optimistic CAS version-checked writes."""\n'
            "    if not ops:\n"
            "        return [], {}\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    try:\n"
            "        con.execute('CREATE TABLE kv(k TEXT PRIMARY KEY, v TEXT, ver INTEGER NOT NULL)')\n"
            "        flags: List[bool] = []\n"
            "        for op in ops:\n"
            "            if op[0] == 'init':\n"
            "                con.execute(\n"
            "                    'INSERT INTO kv(k, v, ver) VALUES (?, ?, 1) '\n"
            "                    'ON CONFLICT(k) DO UPDATE SET v = excluded.v, ver = kv.ver + 1',\n"
            "                    (str(op[1]), str(op[2])),\n"
            "                )\n"
            "            elif op[0] == 'cas':\n"
            "                cur = con.execute(\n"
            "                    'UPDATE kv SET v = ?, ver = ver + 1 WHERE k = ? AND ver = ?',\n"
            "                    (str(op[3]), str(op[1]), int(op[2])),\n"
            "                )\n"
            "                flags.append(cur.rowcount == 1)\n"
            "        rows = con.execute('SELECT k, v, ver FROM kv ORDER BY k').fetchall()\n"
            "        return flags, {k: (v, ver) for k, v, ver in rows}\n"
            "    finally:\n"
            "        con.close()\n"
        ),
    ),
    _mk_mss(
        "w3_mss_asyncio_bounded_worker_pool",
        "async_concurrency",
        "medium",
        "Asyncio Bounded-Concurrency Worker Pool Preserving Input Order & Error Isolation",
        "Run async worker tasks concurrently over `items: list[Any]` bounded strictly by `asyncio.Semaphore(max_concurrency)` (verifying peak active count never exceeds `max_concurrency`!), returning `(ordered_results_or_errors, peak_active)`!",
        "run_bounded_async_pool",
        "O(N) semaphore-gated asyncio gather",
        ["asyncio", "concurrency", "semaphore", "worker-pool"],
        [
            "res, peak = run_bounded_async_pool([1, 2, -1, 4, 5], max_conc=2); assert res == [2, 4, 'ERR', 8, 10] and peak <= 2",
            "assert run_bounded_async_pool([], 3) == ([], 0)",
            "res, peak = run_bounded_async_pool([3], 5); assert res == [6] and peak == 1",
            "res, peak = run_bounded_async_pool([-5, -2], 2); assert res == ['ERR', 'ERR']",
            "res, peak = run_bounded_async_pool(list(range(10)), 3); assert res == [x * 2 for x in range(10)] and peak == 3",
        ],
        (
            "1. Wrap `asyncio.Semaphore(max(1, max_conc))` around async worker coroutine.\n"
            "2. Peak-bound & fault-isolation invariant: increment/decrement `active` ONLY inside `async with sem:` and wrap item execution in `try/except ValueError` so one failing task emits `'ERR'` without crashing sibling tasks or leaking semaphore permits!\n"
            "3. Preserve original input index order via `asyncio.gather`.\n"
            "4. Complexity: O(N) coroutines and O(max_conc) concurrent slots."
        ),
        (
            "import asyncio\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def run_bounded_async_pool(items: List[int], max_conc: int) -> Tuple[List[Any], int]:\n"
            '    """Run bounded-concurrency asyncio pool preserving order and isolating errors."""\n'
            "    if not items:\n"
            "        return [], 0\n"
            "    async def runner() -> Tuple[List[Any], int]:\n"
            "        sem = asyncio.Semaphore(max(1, max_conc))\n"
            "        active = peak = 0\n"
            "        async def work(x: int) -> Any:\n"
            "            nonlocal active, peak\n"
            "            async with sem:\n"
            "                active += 1; peak = max(peak, active)\n"
            "                try:\n"
            "                    await asyncio.sleep(0)\n"
            "                    if x < 0: raise ValueError('negative')\n"
            "                    return x * 2\n"
            "                except ValueError:\n"
            "                    return 'ERR'\n"
            "                finally:\n"
            "                    active -= 1\n"
            "        res = await asyncio.gather(*(work(v) for v in items))\n"
            "        return list(res), peak\n"
            "    return asyncio.run(runner())\n"
        ),
    ),
    _mk_mss(
        "w3_mss_asyncio_async_queue_backpressure",
        "async_concurrency",
        "medium",
        "Asyncio Multi-Producer Multi-Consumer `asyncio.Queue(maxsize)` Poison-Pill Shutdown",
        "Coordinate `n_workers` async consumers reading jobs from a bounded `asyncio.Queue(maxsize)` until `n_workers` `None` sentinels cleanly drain every buffered item without losing tail events, returning sorted processed IDs!",
        "run_async_bounded_queue_pipeline",
        "O(N) bounded producer-consumer drain",
        ["asyncio", "queue", "backpressure", "graceful-shutdown"],
        [
            "assert run_async_bounded_queue_pipeline([10, 20, 30, 40], maxsize=2, n_workers=2) == [20, 40, 60, 80]",
            "assert run_async_bounded_queue_pipeline([], 2, 2) == []",
            "assert run_async_bounded_queue_pipeline([5], 1, 4) == [10]",
            "assert run_async_bounded_queue_pipeline([3, 1, 2], 1, 1) == [2, 4, 6]",
            "assert run_async_bounded_queue_pipeline([7, 8], 10, 3) == [14, 16]",
        ],
        (
            "1. Bounded `asyncio.Queue(maxsize)` enforces backpressure automatically when producer outpaces workers.\n"
            "2. Exact N-sentinel shutdown invariant: producer enqueues all items then `n_workers` `None` poison pills before `await q.join()` and `await asyncio.gather(*workers)` so EVERY worker exits cleanly without dropping queued jobs or hanging!\n"
            "3. Call `q.task_done()` inside `finally:`.\n"
            "4. Complexity: O(N) async steps and O(maxsize + N) space."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional\n\n\n"
            "def run_async_bounded_queue_pipeline(\n"
            "    items: List[int], maxsize: int, n_workers: int\n"
            ") -> List[int]:\n"
            '    """Drain bounded asyncio.Queue across workers using N poison-pill sentinels."""\n'
            "    if not items:\n"
            "        return []\n"
            "    async def main() -> List[int]:\n"
            "        q: asyncio.Queue[Optional[int]] = asyncio.Queue(maxsize=max(1, maxsize))\n"
            "        out: List[int] = []\n"
            "        async def producer() -> None:\n"
            "            for x in items: await q.put(x)\n"
            "            for _ in range(n_workers): await q.put(None)\n"
            "        async def worker() -> None:\n"
            "            while True:\n"
            "                it = await q.get()\n"
            "                try:\n"
            "                    if it is None: return\n"
            "                    await asyncio.sleep(0)\n"
            "                    out.append(it * 2)\n"
            "                finally:\n"
            "                    q.task_done()\n"
            "        workers = [asyncio.create_task(worker()) for _ in range(n_workers)]\n"
            "        await producer(); await q.join(); await asyncio.gather(*workers)\n"
            "        return sorted(out)\n"
            "    return asyncio.run(main())\n"
        ),
    ),
    _mk_mss(
        "w3_mss_asyncio_retry_jitter_cancel",
        "async_concurrency",
        "easy",
        "Asyncio Exponential Backoff Retry Wrapper Propagating `CancelledError`",
        "Wrap an async operation `flaky_fn(attempt)` retrying ONLY transient `RuntimeError` up to `max_attempts`, doubling wait delays `base_delay * 2^i` capped at `cap_delay`, while IMMEDIATELY re-raising `asyncio.CancelledError` without swallowing task cancellation!",
        "async_retry_preserving_cancel",
        "O(max_attempts) retry loop preserving cancellation",
        ["asyncio", "retries", "exponential-backoff", "cancellation"],
        [
            "res, att = async_retry_preserving_cancel(fail_times=2, max_attempts=4, cancel_at=None); assert res == 'OK' and att == 3",
            "res, att = async_retry_preserving_cancel(fail_times=5, max_attempts=3, cancel_at=None); assert res == 'EXHAUSTED' and att == 3",
            "res, att = async_retry_preserving_cancel(fail_times=10, max_attempts=5, cancel_at=2); assert res == 'CANCELLED' and att == 2",
            "res, att = async_retry_preserving_cancel(0, 3, None); assert res == 'OK' and att == 1",
            "res, att = async_retry_preserving_cancel(1, 1, None); assert res == 'EXHAUSTED' and att == 1",
        ],
        (
            "1. Loop `attempt = 1..max_attempts` calling the async step.\n"
            "2. Cancellation preservation invariant: catch ONLY `(RuntimeError, OSError)` (NEVER bare `except Exception` or `BaseException` swallowing `asyncio.CancelledError`!) so task cancellation aborts retries immediately!\n"
            "3. Cap backoff via `min(cap, base * 2**(attempt-1))`.\n"
            "4. Complexity: O(max_attempts) calls."
        ),
        (
            "import asyncio\n"
            "from typing import Optional, Tuple\n\n\n"
            "def async_retry_preserving_cancel(\n"
            "    fail_times: int, max_attempts: int, cancel_at: Optional[int] = None\n"
            ") -> Tuple[str, int]:\n"
            '    """Simulate asyncio exponential-backoff retry that never swallows CancelledError."""\n'
            "    async def run() -> Tuple[str, int]:\n"
            "        attempts = 0\n"
            "        async def inner() -> Tuple[str, int]:\n"
            "            nonlocal attempts\n"
            "            for i in range(max_attempts):\n"
            "                attempts += 1\n"
            "                if cancel_at is not None and attempts == cancel_at:\n"
            "                    raise asyncio.CancelledError()\n"
            "                try:\n"
            "                    await asyncio.sleep(0)\n"
            "                    if attempts <= fail_times: raise RuntimeError('transient')\n"
            "                    return 'OK', attempts\n"
            "                except RuntimeError:\n"
            "                    if i == max_attempts - 1: return 'EXHAUSTED', attempts\n"
            "                    await asyncio.sleep(0)\n"
            "            return 'EXHAUSTED', attempts\n"
            "        try:\n"
            "            return await inner()\n"
            "        except asyncio.CancelledError:\n"
            "            return 'CANCELLED', attempts\n"
            "    return asyncio.run(run())\n"
        ),
    ),
    _mk_mss(
        "w3_mss_oauth2_pkce_s256_verify",
        "security_defensive",
        "easy",
        "RFC 7636 OAuth 2.0 `PKCE` (`S256`) Code Verifier Entropy & Challenge Verifier",
        "Validate an RFC 7636 PKCE `code_verifier` (length `43..128`, strict unreserved charset `[A-Za-z0-9-._~]`) and compare `base64url_nopad(sha256(verifier))` in constant time against stored `code_challenge`, rejecting `'plain'` downgrade!",
        "verify_oauth2_pkce_s256",
        "O(N) charset + SHA256 + hmac.compare_digest",
        ["security", "oauth2", "pkce", "rfc7636"],
        [
            "import base64, hashlib; v = 'dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'; ch = base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode(); assert verify_oauth2_pkce_s256(v, ch, 'S256') == (True, 'ok')",
            "assert verify_oauth2_pkce_s256('short', 'abc', 'S256') == (False, 'bad_verifier')",
            "v = 'A' * 43; assert verify_oauth2_pkce_s256(v, v, 'plain') == (False, 'downgrade_rejected')",
            "v = 'A' * 43; assert verify_oauth2_pkce_s256(v, 'wrong_challenge', 'S256') == (False, 'challenge_mismatch')",
            "assert verify_oauth2_pkce_s256('A'*42 + '!', 'x', 'S256') == (False, 'bad_verifier')",
        ],
        (
            "1. Enforce `method == 'S256'` rejecting `'plain'` downgrade attacks.\n"
            "2. RFC 7636 length/charset invariant: verify `43 <= len(code_verifier) <= 128` using ONLY unreserved characters `[A-Za-z0-9\\-._~]` before computing unpadded URL-safe Base64 SHA-256 and comparing via `hmac.compare_digest`!\n"
            "3. Guard malformed unicode or padding characters.\n"
            "4. Complexity: O(|verifier|) time and O(1) space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import re\n"
            "from typing import Tuple\n\n\n"
            "def verify_oauth2_pkce_s256(\n"
            "    code_verifier: str, expected_challenge: str, method: str = 'S256'\n"
            ") -> Tuple[bool, str]:\n"
            '    """Verify RFC 7636 OAuth2 PKCE verifier against S256 challenge without downgrade."""\n'
            "    if method != 'S256':\n"
            "        return False, 'downgrade_rejected'\n"
            "    if not re.fullmatch(r'[A-Za-z0-9\\-._~]{43,128}', code_verifier):\n"
            "        return False, 'bad_verifier'\n"
            "    dig = hashlib.sha256(code_verifier.encode('ascii')).digest()\n"
            "    calc = base64.urlsafe_b64encode(dig).rstrip(b'=').decode('ascii')\n"
            "    if not hmac.compare_digest(calc, expected_challenge):\n"
            "        return False, 'challenge_mismatch'\n"
            "    return True, 'ok'\n"
        ),
    ),
    _mk_mss(
        "w3_mss_oidc_state_nonce_csrf",
        "security_defensive",
        "easy",
        "OIDC Authorization Callback `state` (CSRF) + ID-Token `nonce` + Replay Single-Use Guard",
        "Validate an OIDC login callback by checking constant-time `state` binding to browser session, single-use `state` consumption (preventing callback replay), `nonce` binding against ID-token claim, and rejecting missing/expired `auth_time`!",
        "validate_oidc_callback_session",
        "O(1) constant-time state/nonce check & consume",
        ["security", "oidc", "csrf", "replay-protection"],
        [
            "store = {'s1': ('n1', 1000)}; ok, msg = validate_oidc_callback_session(store, 's1', 's1', 'n1', now_ts=1050); assert ok and 's1' not in store",
            "store = {'s1': ('n1', 1000)}; assert validate_oidc_callback_session(store, 's1', 'bad', 'n1', 1050) == (False, 'state_mismatch')",
            "store = {'s1': ('n1', 1000)}; assert validate_oidc_callback_session(store, 's1', 's1', 'wrong_nonce', 1050) == (False, 'nonce_mismatch') and 's1' in store",
            "store = {'s1': ('n1', 1000)}; assert validate_oidc_callback_session(store, 's1', 's1', 'n1', 2000, ttl=300) == (False, 'expired')",
            "assert validate_oidc_callback_session({}, 's1', 's1', 'n1', 100) == (False, 'unknown_or_replayed')",
        ],
        (
            "1. Compare browser session `cookie_state` against callback `query_state` via `hmac.compare_digest` BEFORE store lookup.\n"
            "2. Single-use atomic consume invariant: check TTL expiry and `hmac.compare_digest(expected_nonce, token_nonce)` and pop `state` ONLY on success (or expire cleanup) so replay attacks fail on second callback!\n"
            "3. Guard missing/empty state cleanly.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "import hmac\n"
            "from typing import Dict, Tuple\n\n\n"
            "def validate_oidc_callback_session(\n"
            "    pending_states: Dict[str, Tuple[str, int]],\n"
            "    cookie_state: str,\n"
            "    callback_state: str,\n"
            "    token_nonce: str,\n"
            "    now_ts: int,\n"
            "    ttl: int = 300,\n"
            ") -> Tuple[bool, str]:\n"
            '    """Validate OIDC CSRF state, ID-token nonce binding, TTL, and single-use consume."""\n'
            "    if not cookie_state or not hmac.compare_digest(cookie_state, callback_state):\n"
            "        return False, 'state_mismatch'\n"
            "    entry = pending_states.get(callback_state)\n"
            "    if entry is None:\n"
            "        return False, 'unknown_or_replayed'\n"
            "    exp_nonce, issued_at = entry\n"
            "    if now_ts - issued_at > ttl:\n"
            "        pending_states.pop(callback_state, None)\n"
            "        return False, 'expired'\n"
            "    if not hmac.compare_digest(exp_nonce, token_nonce):\n"
            "        return False, 'nonce_mismatch'\n"
            "    pending_states.pop(callback_state, None)\n"
            "    return True, 'ok'\n"
        ),
    ),
    _mk_mss(
        "w3_mss_saml_xml_sig_wrap_guard",
        "security_defensive",
        "hard",
        "SAML XML Signature Wrapping (`XSW`) & Multi-Assertion Injection Guard",
        "Audit a parsed SAML XML string via `xml.etree.ElementTree` against XML Signature Wrapping (`XSW`): require EXACTLY ONE `<Response>`, EXACTLY ONE `<Assertion>`, and verify `<Signature><SignedInfo><Reference URI=\"#id\">` points ONLY to the verified `<Assertion ID=\"...\">` with zero duplicate `ID` attributes!",
        "audit_saml_xsw_structure",
        "O(N) XML DOM single-assertion ID uniqueness check",
        ["security", "saml", "xsw", "xml-security"],
        [
            "good = '<Response><Assertion ID=\"_a1\"><Signature><SignedInfo><Reference URI=\"#_a1\"/></SignedInfo></Signature></Assertion></Response>'; assert audit_saml_xsw_structure(good) == (True, '_a1')",
            "xsw1 = '<Response><Assertion ID=\"_a1\"><Signature><SignedInfo><Reference URI=\"#_a1\"/></SignedInfo></Signature></Assertion><Assertion ID=\"_evil\"/></Response>'; assert audit_saml_xsw_structure(xsw1) == (False, 'multiple_assertions')",
            "xsw2 = '<Response><Assertion ID=\"_dup\"/><Assertion ID=\"_dup\"/></Response>'; assert audit_saml_xsw_structure(xsw2) == (False, 'multiple_assertions')",
            "bad_ref = '<Response><Assertion ID=\"_a1\"><Signature><SignedInfo><Reference URI=\"#_other\"/></SignedInfo></Signature></Assertion></Response>'; assert audit_saml_xsw_structure(bad_ref) == (False, 'reference_mismatch')",
            "assert audit_saml_xsw_structure('<not xml') == (False, 'malformed_xml')",
        ],
        (
            "1. Reject malformed XML and `<!DOCTYPE` / `<!ENTITY` declarations upfront (XXE protection!).\n"
            "2. Strict SAML XSW containment invariant: ensure ALL elements in the document have globally unique `ID` values, require `len(Assertions) == 1` directly under `<Response>`, and verify `<Reference URI=\"#id\">` matches that exact `<Assertion ID>`!\n"
            "3. Guard missing `<Signature>` or missing `<Reference>`.\n"
            "4. Complexity: O(|XML nodes|) tree walk."
        ),
        (
            "import xml.etree.ElementTree as ET\n"
            "from typing import Set, Tuple\n\n\n"
            "def audit_saml_xsw_structure(xml_doc: str) -> Tuple[bool, str]:\n"
            '    """Detect XML Signature Wrapping (XSW) and XXE risks in SAML Response XML."""\n'
            "    upper = xml_doc.upper()\n"
            "    if '<!DOCTYPE' in upper or '<!ENTITY' in upper:\n"
            "        return False, 'xxe_forbidden'\n"
            "    try:\n"
            "        root = ET.fromstring(xml_doc)\n"
            "    except ET.ParseError:\n"
            "        return False, 'malformed_xml'\n"
            "    def local(tag: str) -> str: return tag.split('}', 1)[-1]\n"
            "    if local(root.tag) != 'Response':\n"
            "        return False, 'bad_root'\n"
            "    assertions = [el for el in root.iter() if local(el.tag) == 'Assertion']\n"
            "    if len(assertions) != 1:\n"
            "        return False, 'multiple_assertions' if len(assertions) > 1 else 'missing_assertion'\n"
            "    seen_ids: Set[str] = set()\n"
            "    for el in root.iter():\n"
            "        eid = el.attrib.get('ID')\n"
            "        if eid:\n"
            "            if eid in seen_ids: return False, 'duplicate_id'\n"
            "            seen_ids.add(eid)\n"
            "    a_el = assertions[0]; aid = a_el.attrib.get('ID', '')\n"
            "    if not aid: return False, 'missing_id'\n"
            "    refs = [el.attrib.get('URI', '') for el in a_el.iter() if local(el.tag) == 'Reference']\n"
            "    if len(refs) != 1 or refs[0] != '#' + aid:\n"
            "        return False, 'reference_mismatch'\n"
            "    return True, aid\n"
        ),
    ),
    _mk_mss(
        "w3_mss_webhook_hmac_replay_dedup",
        "security_defensive",
        "easy",
        "Stripe-Style Webhook Signature (`t=ts,v1=sig`) + Skew Window + Replay Cache Guard",
        "Verify Stripe-style `Signature` header (`t=<ts>,v1=<hex>`) against `HMAC-SHA256(secret, f\"{ts}.{body}\")` via `hmac.compare_digest`, enforcing `|now - ts| <= max_skew` AND caching seen `(ts, v1)` digests to reject duplicate replay within window!",
        "verify_stripe_webhook",
        "O(body) HMAC-SHA256 + O(1) replay cache",
        ["security", "webhooks", "hmac", "replay-guard"],
        [
            "import hmac, hashlib; body = b'{\"ev\":\"paid\"}'; sec = b'whsec'; sig = hmac.new(sec, b'1000.'+body, hashlib.sha256).hexdigest(); seen = set(); assert verify_stripe_webhook(f't=1000,v1={sig}', body, sec, 1020, 300, seen) == (True, 'ok') and verify_stripe_webhook(f't=1000,v1={sig}', body, sec, 1025, 300, seen) == (False, 'replay')",
            "assert verify_stripe_webhook('t=100,v1=00', b'x', b's', 1000, 300, set()) == (False, 'timestamp_skew')",
            "assert verify_stripe_webhook('bad_hdr', b'x', b's', 100, 300, set()) == (False, 'malformed_header')",
            "assert verify_stripe_webhook('t=100,v1=deadbeef', b'x', b's', 100, 300, set()) == (False, 'sig_mismatch')",
            "import hmac, hashlib; sec = b'k'; s = hmac.new(sec, b'500.', hashlib.sha256).hexdigest(); assert verify_stripe_webhook(f't=500,v1={s}', b'', sec, 500, 10, set())[0]",
        ],
        (
            "1. Parse comma-separated `k=v` header tags extracting integer `t` and list of `v1` signatures.\n"
            "2. Domain-separated signed timestamp invariant: compute `HMAC-SHA256(secret, f\"{t}.\".encode() + body)` preventing cross-timestamp tampering, verify timestamp skew `abs(now - t) <= max_skew`, compare via `any(hmac.compare_digest(expected, cand))`, and store `(t, expected)` in `seen`!\n"
            "3. Never store/mutate `seen` before signature verification succeeds (blocks unauthenticated cache-flooding DoS!).\n"
            "4. Complexity: O(|body|) SHA-256 + O(1) lookup."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def verify_stripe_webhook(\n"
            "    header: str, body: bytes, secret: bytes,\n"
            "    now_ts: int, max_skew: int, seen_sigs: Set[Tuple[int, str]],\n"
            ") -> Tuple[bool, str]:\n"
            '    """Verify Stripe-style t=...,v1=... webhook HMAC with skew & replay guard."""\n'
            "    ts_str = ''\n"
            "    v1s: List[str] = []\n"
            "    for part in header.split(','):\n"
            "        if '=' not in part: continue\n"
            "        k, v = part.strip().split('=', 1)\n"
            "        if k == 't': ts_str = v\n"
            "        elif k == 'v1': v1s.append(v.lower())\n"
            "    if not ts_str.isdigit() or not v1s:\n"
            "        return False, 'malformed_header'\n"
            "    ts = int(ts_str)\n"
            "    if abs(now_ts - ts) > max_skew:\n"
            "        return False, 'timestamp_skew'\n"
            "    exp = hmac.new(secret, f'{ts}.'.encode('ascii') + body, hashlib.sha256).hexdigest()\n"
            "    matched = False\n"
            "    for cand in v1s:\n"
            "        if hmac.compare_digest(exp, cand): matched = True\n"
            "    if not matched:\n"
            "        return False, 'sig_mismatch'\n"
            "    if (ts, exp) in seen_sigs:\n"
            "        return False, 'replay'\n"
            "    seen_sigs.add((ts, exp))\n"
            "    return True, 'ok'\n"
        ),
    ),
    _mk_mss(
        "w3_mss_csp_nonce_hash_audit",
        "security_defensive",
        "medium",
        "Content-Security-Policy (`CSP`) Strictness Scorer & Unsafe Bypass Detector",
        "Parse a `Content-Security-Policy` header string into `{directive: list[source]}` (keeping first duplicate directive per W3C spec!), flag vulnerabilities (`unsafe-inline` without nonce/hash or missing `object-src 'none'`, `script-src *` / `http:`, missing `base-uri`), returning `(is_strict, sorted_findings)`!",
        "audit_csp_strictness",
        "O(D) W3C first-directive policy check",
        ["security", "csp", "xss-defense", "headers"],
        [
            "ok, f = audit_csp_strictness(\"default-src 'none'; script-src 'nonce-abc' 'strict-dynamic'; object-src 'none'; base-uri 'none'\"); assert ok and f == []",
            "ok, f = audit_csp_strictness(\"script-src 'unsafe-inline' *\"); assert not ok and 'wildcard_script' in f and 'unsafe_inline_script' in f",
            "ok, f = audit_csp_strictness(\"script-src 'self'; script-src *\"); assert 'object_src_open' in f and 'wildcard_script' not in f",
            "ok, f = audit_csp_strictness(''); assert not ok",
            "ok, f = audit_csp_strictness(\"default-src 'self'; script-src 'self' data:; object-src 'none'; base-uri 'self'\"); assert not ok and 'data_uri_script' in f",
        ],
        (
            "1. Split policy on `;` honoring W3C first-occurrence precedence (later duplicate directives MUST be ignored!).\n"
            "2. Strict-CSP XSS defense invariant: resolve effective `script-src` falling back to `default-src`, require `'object-src 'none''`, `'base-uri'`, and disallow `'*'`, `'data:'`, `'http:'`, or bare `'unsafe-inline'` when `'strict-dynamic'`/`nonce-`/`sha256-` isn't superseding!\n"
            "3. Sort findings deterministically.\n"
            "4. Complexity: O(|policy|) parse and check."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def audit_csp_strictness(header: str) -> Tuple[bool, List[str]]:\n"
            '    """Parse CSP header honoring first-directive rule and detect XSS bypasses."""\n'
            "    dirs: Dict[str, List[str]] = {}\n"
            "    for raw in header.split(';'):\n"
            "        toks = raw.strip().split()\n"
            "        if not toks: continue\n"
            "        name = toks[0].lower()\n"
            "        if name not in dirs:\n"
            "            dirs[name] = [t.lower() for t in toks[1:]]\n"
            "    findings: List[str] = []\n"
            "    scr = dirs.get('script-src', dirs.get('default-src', []))\n"
            "    if not scr:\n"
            "        findings.append('missing_script_src')\n"
            "    else:\n"
            "        has_nonce_or_hash = any(s.startswith((\"'nonce-\", \"'sha256-\", \"'sha384-\", \"'sha512-\")) for s in scr)\n"
            "        if \"'unsafe-inline'\" in scr and not has_nonce_or_hash: findings.append('unsafe_inline_script')\n"
            "        if \"'unsafe-eval'\" in scr: findings.append('unsafe_eval_script')\n"
            "        if '*' in scr: findings.append('wildcard_script')\n"
            "        if 'data:' in scr: findings.append('data_uri_script')\n"
            "        if 'http:' in scr: findings.append('insecure_http_script')\n"
            "    obj = dirs.get('object-src', dirs.get('default-src', []))\n"
            "    if obj != [\"'none'\"]: findings.append('object_src_open')\n"
            "    if 'base-uri' not in dirs: findings.append('missing_base_uri')\n"
            "    findings.sort()\n"
            "    return len(findings) == 0, findings\n"
        ),
    ),
    _mk_mss(
        "w3_mss_zip_slip_archive_guard",
        "security_defensive",
        "easy",
        "Archive Path Traversal (`Zip-Slip`) + Symlink Escape Containment Guard",
        "Validate archive member entry names `(entry_path, link_target_or_None)` against extraction root `/var/app/data`: normalize POSIX paths strictly, reject absolute paths, `..` parent escapes, NUL bytes, Windows drive/backslash smuggling (`\\` / `C:`), and symlink targets (`is_link`), returning `(safe_dest_or_None, reason)`!",
        "validate_archive_entry_safe",
        "O(|path|) POSIX/Windows traversal guard",
        ["security", "zip-slip", "path-traversal", "archive"],
        [
            "assert validate_archive_entry_safe('assets/img/logo.png', None, '/app/out') == ('/app/out/assets/img/logo.png', 'ok')",
            "assert validate_archive_entry_safe('../../etc/passwd', None, '/app/out') == (None, 'traversal_escape')",
            "assert validate_archive_entry_safe('sub\\\\..\\\\..\\\\secret', None, '/app/out') == (None, 'traversal_escape')",
            "assert validate_archive_entry_safe('/etc/shadow', None, '/app/out') == (None, 'absolute_or_drive')",
            "assert validate_archive_entry_safe('link', '/etc/passwd', '/app/out') == (None, 'symlink_forbidden')",
        ],
        (
            "1. Reject `link_target is not None`, NUL bytes, Windows drive letters (`C:`), and leading slashes immediately.\n"
            "2. Cross-platform separator normalization invariant: map `\\` -> `/` BEFORE splitting components and checking `posixpath.normpath` so Windows-crafted `..\\..` payloads inside `.zip`/`.tar` cannot bypass POSIX path validators!\n"
            "3. Verify resolved `posixpath.normpath(root + '/' + rel)` starts strictly with `root.rstrip('/') + '/'`.\n"
            "4. Complexity: O(|path|) string checks."
        ),
        (
            "import posixpath\n"
            "from typing import Optional, Tuple\n\n\n"
            "def validate_archive_entry_safe(\n"
            "    entry_path: str, link_target: Optional[str], extract_root: str\n"
            ") -> Tuple[Optional[str], str]:\n"
            '    """Prevent Zip-Slip traversal, drive/backslash smuggling, and symlink extraction."""\n'
            "    if link_target is not None:\n"
            "        return None, 'symlink_forbidden'\n"
            "    if '\\x00' in entry_path or not entry_path:\n"
            "        return None, 'invalid_name'\n"
            "    norm = entry_path.replace('\\\\', '/')\n"
            "    if norm.startswith('/') or (len(norm) >= 2 and norm[1] == ':' and norm[0].isalpha()):\n"
            "        return None, 'absolute_or_drive'\n"
            "    parts = [p for p in norm.split('/') if p and p != '.']\n"
            "    depth = 0\n"
            "    for p in parts:\n"
            "        if p == '..':\n"
            "            depth -= 1\n"
            "            if depth < 0: return None, 'traversal_escape'\n"
            "        else:\n"
            "            depth += 1\n"
            "    if not parts:\n"
            "        return None, 'invalid_name'\n"
            "    root = extract_root.rstrip('/') or '/'\n"
            "    dest = posixpath.normpath(root + '/' + '/'.join(parts))\n"
            "    prefix = '/' if root == '/' else root + '/'\n"
            "    if not dest.startswith(prefix):\n"
            "        return None, 'traversal_escape'\n"
            "    return dest, 'ok'\n"
        ),
    ),
    _mk_mss(
        "w3_mss_redos_nested_quantifier",
        "security_defensive",
        "medium",
        "Static ReDoS Catastrophic Backtracking Pattern Detector (`(a+)+`, `(a|a)+`)",
        "Analyze a regex pattern string statically without executing `re.match`: detect nested unbounded quantifiers (`+`, `*`, `{m,}`) enclosing inner unbounded quantifiers OR overlapping alternation (`(a|aa)+`) inside a quantified group, returning `(is_vulnerable, sorted_reasons)`!",
        "detect_redos_regex_pattern",
        "O(|regex|) stack-based quantifier nesting scan",
        ["security", "redos", "regex", "static-analysis"],
        [
            "assert detect_redos_regex_pattern('(a+)+$') == (True, ['nested_quantifier'])",
            "assert detect_redos_regex_pattern('([a-zA-Z]+)*b') == (True, ['nested_quantifier'])",
            "assert detect_redos_regex_pattern('^[a-z0-9_-]{3,16}$') == (False, [])",
            "assert detect_redos_regex_pattern('(a|ab)+') == (True, ['quantified_alternation'])",
            "assert detect_redos_regex_pattern('\\\\(a+\\\\)+') == (False, [])",
        ],
        (
            "1. Scan regex left-to-right tracking backslash escapes and `[...]` character classes cleanly so literal `\\(` or `[+]` never false-positive.\n"
            "2. Exponential ambiguity invariant: push group frames on `(` recording whether the subtree contains an unbounded quantifier (`+`, `*`, `{k,}`) or top-level `|`, and when closing `)` is immediately followed by an unbounded quantifier (`+`, `*`, `{k,}`), flag `nested_quantifier` or `quantified_alternation`!\n"
            "3. Handle `{m,n}` bounded quantifiers vs open `{m,}` cleanly.\n"
            "4. Complexity: O(|regex|) time and O(nesting_depth) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def detect_redos_regex_pattern(pattern: str) -> Tuple[bool, List[str]]:\n"
            '    """Statically detect nested unbounded quantifiers and quantified alternations."""\n'
            "    stk: List[List[bool]] = [[False, False]]\n"
            "    reasons = set()\n"
            "    i = 0; n = len(pattern); in_cls = False\n"
            "    def is_unbounded(idx: int) -> Tuple[bool, int]:\n"
            "        if idx >= n: return False, idx\n"
            "        ch = pattern[idx]\n"
            "        if ch in ('*', '+'): return True, idx + 1\n"
            "        if ch == '{':\n"
            "            end = pattern.find('}', idx)\n"
            "            if end != -1 and ',}' in pattern[idx:end + 1]: return True, end + 1\n"
            "        return False, idx\n"
            "    while i < n:\n"
            "        c = pattern[i]\n"
            "        if c == '\\\\': i += 2; continue\n"
            "        if in_cls:\n"
            "            if c == ']': in_cls = False\n"
            "            i += 1; continue\n"
            "        if c == '[': in_cls = True; i += 1; continue\n"
            "        if c == '(':\n"
            "            stk.append([False, False]); i += 1; continue\n"
            "        if c == '|':\n"
            "            stk[-1][1] = True; i += 1; continue\n"
            "        if c == ')' and len(stk) > 1:\n"
            "            has_q, has_alt = stk.pop()\n"
            "            outer_q, nxt_i = is_unbounded(i + 1)\n"
            "            if outer_q:\n"
            "                if has_q: reasons.add('nested_quantifier')\n"
            "                if has_alt: reasons.add('quantified_alternation')\n"
            "                stk[-1][0] = True\n"
            "                i = nxt_i; continue\n"
            "            stk[-1][0] = stk[-1][0] or has_q\n"
            "            i += 1; continue\n"
            "        q, nxt_i = is_unbounded(i)\n"
            "        if q:\n"
            "            stk[-1][0] = True; i = nxt_i; continue\n"
            "        i += 1\n"
            "    return bool(reasons), sorted(reasons)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_constant_time_lookup_hmac",
        "security_defensive",
        "easy",
        "API Key Prefix-Index + Constant-Time Hash Verification (Timing-Side-Channel Guard)",
        "Verify presented bearer API keys `<key_id>.<secret>` by looking up `key_id` in `stored_hashes: dict[str, tuple[salt_bytes, sha256_digest]]` and checking `hmac.compare_digest` — ensuring unknown `key_id` STILL executes dummy SHA-256 + `compare_digest` to prevent key-enumeration timing side channels!",
        "verify_api_key_constant_time",
        "O(1) constant-path SHA-256 + compare_digest",
        ["security", "api-keys", "timing-side-channel", "hmac"],
        [
            "import hashlib; st = {'kid1': (b'salt', hashlib.sha256(b'salt:sec123').digest())}; assert verify_api_key_constant_time('kid1.sec123', st) is True",
            "import hashlib; st = {'kid1': (b'salt', hashlib.sha256(b'salt:sec123').digest())}; assert verify_api_key_constant_time('kid1.wrong', st) is False",
            "assert verify_api_key_constant_time('unknown.sec', {}) is False",
            "assert verify_api_key_constant_time('malformed_nodot', {}) is False",
            "assert verify_api_key_constant_time('', {}) is False",
        ],
        (
            "1. Split token on first `.` into `(kid, secret)`; on missing `.`, set dummy values so hashing path remains symmetric.\n"
            "2. Anti-enumeration constant-work invariant: ALWAYS perform the salted SHA-256 hash and `hmac.compare_digest` even when `kid` does not exist (`dummy_salt, dummy_digest`), preventing attackers from enumerating valid `key_id`s via microsecond latency differences!\n"
            "3. Combine `kid in stored_hashes` cleanly after comparison.\n"
            "4. Complexity: O(|secret|) constant-work verification."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Dict, Tuple\n\n\n"
            "def verify_api_key_constant_time(\n"
            "    token: str, stored_hashes: Dict[str, Tuple[bytes, bytes]]\n"
            ") -> bool:\n"
            '    """Verify <key_id>.<secret> API keys using uniform-work SHA-256 + compare_digest."""\n'
            "    has_dot = '.' in token\n"
            "    kid, sec = token.split('.', 1) if has_dot else ('', '')\n"
            "    entry = stored_hashes.get(kid)\n"
            "    found = entry is not None\n"
            "    salt, expected = entry if entry is not None else (b'\\x00' * 16, b'\\x00' * 32)\n"
            "    calc = hashlib.sha256(salt + b':' + sec.encode('utf-8')).digest()\n"
            "    eq = hmac.compare_digest(calc, expected)\n"
            "    return bool(has_dot and found and eq)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_ssh_known_hosts_match",
        "security_defensive",
        "medium",
        "OpenSSH `known_hosts` Hashed (`|1|salt|hash`) Hostname Matcher & Key-Pin Verifier",
        "Match a connecting `(host, key_fp)` against OpenSSH `known_hosts` entries supporting BOTH plaintext host lists (`example.com,[host]:2222`) and RFC/OpenSSH HMAC-SHA1 salted hashes (`|1|base64_salt|base64_hmac`), flagging `'OK'`, `'MISMATCH'` (MITM key change!), or `'UNKNOWN'`!",
        "verify_ssh_known_hosts",
        "O(E) HMAC-SHA1 hashed-host scan",
        ["security", "ssh", "known-hosts", "hmac-sha1"],
        [
            "import base64, hmac, hashlib; salt = b'\\x01\\x02\\x03\\x04'; h = hmac.new(salt, b'srv.io', hashlib.sha1).digest(); entry = f'|1|{base64.b64encode(salt).decode()}|{base64.b64encode(h).decode()}'; assert verify_ssh_known_hosts('srv.io', 'FP_OK', [(entry, 'FP_OK')]) == 'OK'",
            "assert verify_ssh_known_hosts('srv.io', 'FP_EVIL', [('srv.io,10.0.0.1', 'FP_OK')]) == 'MISMATCH'",
            "assert verify_ssh_known_hosts('new.io', 'FP1', [('other.io', 'FP1')]) == 'UNKNOWN'",
            "assert verify_ssh_known_hosts('a.com', 'FP', []) == 'UNKNOWN'",
            "assert verify_ssh_known_hosts('a.com', 'FP', [('|1|bad', 'FP')]) == 'UNKNOWN'",
        ],
        (
            "1. Iterate every `(host_spec, stored_fp)` entry in `known_hosts`.\n"
            "2. Privacy-preserving host match invariant: when `host_spec` starts with `|1|`, decode `base64_salt` and `base64_hash`, compare `hmac.compare_digest(HMAC-SHA1(salt, host), hash)` preventing hostnames from leaking in stolen `known_hosts`; otherwise match comma-separated hostnames case-insensitively!\n"
            "3. Return `'MISMATCH'` immediately if any matched host pins a differing key (`StrictHostKeyChecking`!).\n"
            "4. Complexity: O(|entries|) HMAC-SHA1 checks."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "from typing import List, Tuple\n\n\n"
            "def verify_ssh_known_hosts(\n"
            "    host: str, key_fp: str, entries: List[Tuple[str, str]]\n"
            ") -> str:\n"
            '    """Match host against plaintext and |1|salt|hash OpenSSH known_hosts entries."""\n'
            "    matched_ok = False\n"
            "    target = host.lower()\n"
            "    for spec, fp in entries:\n"
            "        hit = False\n"
            "        if spec.startswith('|1|'):\n"
            "            parts = spec[3:].split('|')\n"
            "            if len(parts) == 2:\n"
            "                try:\n"
            "                    salt = base64.b64decode(parts[0])\n"
            "                    exp = base64.b64decode(parts[1])\n"
            "                    calc = hmac.new(salt, target.encode('utf-8'), hashlib.sha1).digest()\n"
            "                    hit = hmac.compare_digest(calc, exp)\n"
            "                except Exception:\n"
            "                    hit = False\n"
            "        else:\n"
            "            hit = any(p.strip().lower() == target for p in spec.split(','))\n"
            "        if hit:\n"
            "            if not hmac.compare_digest(fp, key_fp):\n"
            "                return 'MISMATCH'\n"
            "            matched_ok = True\n"
            "    return 'OK' if matched_ok else 'UNKNOWN'\n"
        ),
    ),
    _mk_mss(
        "w3_mss_totp_drift_window_replay",
        "security_defensive",
        "medium",
        "RFC 6238 TOTP Authenticator with ±1 Clock-Drift Tolerance & Used-Step Anti-Replay",
        "Validate 6-digit HMAC-SHA1 TOTP codes across `[step - window, step + window]` (`step = now // 30`) while recording `last_accepted_step`: strictly reject ANY step `<= last_accepted_step` (preventing same-30s code reuse or backward replay!) returning `(ok, new_last_step)`.",
        "verify_totp_anti_replay",
        "O(window) HMAC-SHA1 dynamic truncation",
        ["security", "totp", "mfa", "anti-replay"],
        [
            "import hmac, hashlib, struct; sec = b'secret'; st = 100; d = hmac.new(sec, struct.pack('>Q', st), hashlib.sha1).digest(); off = d[-1]&15; c = f'{(struct.unpack(\">I\", d[off:off+4])[0] & 0x7fffffff) % 1000000:06d}'; ok, last = verify_totp_anti_replay(sec, c, 3005, window=1, last_step=-1); assert ok and last == 100 and verify_totp_anti_replay(sec, c, 3010, 1, last) == (False, 100)",
            "assert verify_totp_anti_replay(b'k', 'bad', 100, 1, -1) == (False, -1)",
            "assert verify_totp_anti_replay(b'k', '12345', 100, 1, -1) == (False, -1)",
            "assert verify_totp_anti_replay(b'k', '000000', 100, 1, 999) == (False, 999)",
            "import hmac, hashlib, struct; sec = b'abc'; d = hmac.new(sec, struct.pack('>Q', 10), hashlib.sha1).digest(); off = d[-1]&15; c = f'{(struct.unpack(\">I\", d[off:off+4])[0] & 0x7fffffff) % 1000000:06d}'; assert verify_totp_anti_replay(sec, c, 330, 1, -1) == (True, 10)",
        ],
        (
            "1. Validate `code` is exactly 6 ASCII digits.\n"
            "2. Monotonic step consumption invariant: scan `step_cand in range(cur - window, cur + window + 1)` skipping `step_cand <= last_step`, comparing `hmac.compare_digest` across all valid candidates and advancing `last_step = matched_step` so a valid 6-digit OTP can NEVER be accepted twice!\n"
            "3. Implement RFC 4226 31-bit dynamic truncation accurately.\n"
            "4. Complexity: O(window) HMAC-SHA1 invocations."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n"
            "from typing import Tuple\n\n\n"
            "def verify_totp_anti_replay(\n"
            "    secret: bytes, code: str, now_ts: int, window: int = 1, last_step: int = -1\n"
            ") -> Tuple[bool, int]:\n"
            '    """Verify 6-digit RFC 6238 TOTP across drift window while blocking replay steps."""\n'
            "    if len(code) != 6 or not code.isdigit():\n"
            "        return False, last_step\n"
            "    cur = now_ts // 30\n"
            "    for s in range(cur - window, cur + window + 1):\n"
            "        if s < 0 or s <= last_step:\n"
            "            continue\n"
            "        d = hmac.new(secret, struct.pack('>Q', s), hashlib.sha1).digest()\n"
            "        off = d[-1] & 0x0F\n"
            "        num = (struct.unpack('>I', d[off:off + 4])[0] & 0x7FFFFFFF) % 1000000\n"
            "        if hmac.compare_digest(f'{num:06d}', code):\n"
            "            return True, s\n"
            "    return False, last_step\n"
        ),
    ),
    _mk_mss(
        "w3_mss_jwt_jwk_kid_rotation",
        "security_defensive",
        "medium",
        "JWKS Multi-Key `kid` Rotation + Strict `alg` Allowlist Verifier (`alg=none` Block)",
        "Verify a compact HS256 JWT `header.payload.sig` against a key-ring `jwks: dict[kid, secret_bytes]` with current time `now_ts`: enforce header `alg == 'HS256'` (blocking `alg=none` and `RS256->HS256` confusion!), require valid `kid in jwks`, verify HMAC signature via `compare_digest`, and check `nbf <= now_ts < exp`!",
        "verify_jwt_jwks_hs256",
        "O(|token|) Base64url + HMAC-SHA256 verification",
        ["security", "jwt", "jwks", "key-rotation"],
        [
            "import base64, hashlib, hmac, json\ndef mk(h, p, sec):\n  b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\n  m = f'{b(h)}.{b(p)}'\n  s = base64.urlsafe_b64encode(hmac.new(sec, m.encode(), hashlib.sha256).digest()).rstrip(b'=').decode()\n  return f'{m}.{s}'\nks = {'k2': b'newsec'}\ntok = mk({'alg':'HS256','kid':'k2'}, {'sub':'u1','exp':200}, b'newsec')\nassert verify_jwt_jwks_hs256(tok, ks, 100) == (True, {'sub':'u1','exp':200})",
            "assert verify_jwt_jwks_hs256('bad.tok', {}, 0) == (False, 'malformed')",
            "import base64, json; b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode(); assert verify_jwt_jwks_hs256(f\"{b({'alg':'none','kid':'k1'})}.{b({'sub':'admin'})}.\", {'k1': b'x'}, 0) == (False, 'bad_alg')",
            "import base64, json; b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode(); assert verify_jwt_jwks_hs256(f\"{b({'alg':'HS256','kid':'old'})}.{b({'exp':200})}.sig\", {'k2': b'x'}, 0) == (False, 'unknown_kid')",
            "import base64, hashlib, hmac, json\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\nm = f\"{b({'alg':'HS256','kid':'k1'})}.{b({'exp':50})}\"\ns = base64.urlsafe_b64encode(hmac.new(b'k', m.encode(), hashlib.sha256).digest()).rstrip(b'=').decode()\nassert verify_jwt_jwks_hs256(f'{m}.{s}', {'k1': b'k'}, 100) == (False, 'expired')",
        ],
        (
            "1. Require exact 3 `.`-delimited Base64url segments.\n"
            "2. Algorithm pinning & `kid` isolation invariant: inspect header ONLY against server-pinned `alg == 'HS256'` and look up `jwks[kid]` BEFORE verifying HMAC signature via `hmac.compare_digest`, blocking `alg: none` and unknown/revoked `kid` injections!\n"
            "3. Enforce `exp` required (greater than `now_ts`) and optional `nbf <= now_ts`.\n"
            "4. Complexity: O(|token|) Base64url + SHA-256."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import json\n"
            "from typing import Any, Dict, Tuple\n\n\n"
            "def verify_jwt_jwks_hs256(\n"
            "    token: str, jwks: Dict[str, bytes], now_ts: int\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Verify compact HS256 JWT with kid lookup, alg pinning, and exp/nbf checks."""\n'
            "    parts = token.split('.')\n"
            "    if len(parts) != 3:\n"
            "        return False, 'malformed'\n"
            "    def b64d(s: str) -> bytes:\n"
            "        return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))\n"
            "    try:\n"
            "        hdr = json.loads(b64d(parts[0]).decode('utf-8'))\n"
            "        claims = json.loads(b64d(parts[1]).decode('utf-8'))\n"
            "        sig = b64d(parts[2])\n"
            "    except Exception:\n"
            "        return False, 'malformed'\n"
            "    if not isinstance(hdr, dict) or hdr.get('alg') != 'HS256':\n"
            "        return False, 'bad_alg'\n"
            "    kid = hdr.get('kid')\n"
            "    if not isinstance(kid, str) or kid not in jwks:\n"
            "        return False, 'unknown_kid'\n"
            "    exp_sig = hmac.new(jwks[kid], f'{parts[0]}.{parts[1]}'.encode('ascii'), hashlib.sha256).digest()\n"
            "    if not hmac.compare_digest(sig, exp_sig):\n"
            "        return False, 'bad_sig'\n"
            "    if not isinstance(claims, dict) or 'exp' not in claims or now_ts >= int(claims['exp']):\n"
            "        return False, 'expired'\n"
            "    if 'nbf' in claims and now_ts < int(claims['nbf']):\n"
            "        return False, 'not_yet_valid'\n"
            "    return True, claims\n"
        ),
    ),
    _mk_mss(
        "w3_mss_http2_hpack_static_int",
        "networking",
        "medium",
        "RFC 7541 HTTP/2 `HPACK` Prefix-Integer Encoder/Decoder & Dynamic Table Eviction",
        "Implement RFC 7541 HPACK variable-length N-bit prefix integer codec (`1 <= N <= 8`) AND bounded FIFO dynamic header table insertion/eviction (`max_size = 32 + len(name) + len(val)` octets per RFC 7541 Section 4.1!), returning `(encoded_bytes, decoded_int, final_table_entries)`.",
        "hpack_int_and_dynamic_table",
        "O(|headers|) prefix-bit encoding + FIFO eviction",
        ["networking", "http2", "hpack", "rfc7541"],
        [
            "enc, val, tbl = hpack_int_and_dynamic_table(1337, 5, 100, [('x-a', '1'), ('x-b', '222')]); assert enc == bytes([31, 154, 10]) and val == 1337 and tbl == [('x-b', '222'), ('x-a', '1')]",
            "enc, val, tbl = hpack_int_and_dynamic_table(10, 5, 50, [('a', 'b'), ('c', 'd')]); assert enc == b'\\x0a' and val == 10 and tbl == [('c', 'd')]",
            "enc, val, tbl = hpack_int_and_dynamic_table(100, 4, 10, [('big', 'entry')]); assert val == 100 and tbl == []",
            "enc, val, _ = hpack_int_and_dynamic_table(0, 5, 0, []); assert enc == b'\\x00' and val == 0",
            "enc, val, _ = hpack_int_and_dynamic_table(31, 5, 0, []); assert enc == b'\\x1f\\x00' and val == 31",
        ],
        (
            "1. Encode `I` with prefix `M = (1 << N) - 1`: if `I < M`, emit 1 byte; else emit `M` then 7-bit little-endian continuation bytes (`| 0x80` while `q >= 128`).\n"
            "2. RFC 7541 size accounting invariant: each dynamic header entry consumes `32 + len(name.encode()) + len(val.encode())` octets, evicting oldest (tail) entries BEFORE prepending the new header at index 0 — or emptying the table entirely when a single header exceeds `max_size`!\n"
            "3. Decode prefix integer symmetrically.\n"
            "4. Complexity: O(|headers| + log I) time and O(|table|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hpack_int_and_dynamic_table(\n"
            "    value: int, prefix_bits: int, max_table_bytes: int,\n"
            "    inserts: List[Tuple[str, str]],\n"
            ") -> Tuple[bytes, int, List[Tuple[str, str]]]:\n"
            '    """Encode/decode RFC 7541 N-bit HPACK integers and maintain bounded dynamic table."""\n'
            "    mask = (1 << prefix_bits) - 1\n"
            "    buf = bytearray()\n"
            "    if value < mask:\n"
            "        buf.append(value)\n"
            "    else:\n"
            "        buf.append(mask); rem = value - mask\n"
            "        while rem >= 128:\n"
            "            buf.append((rem & 0x7F) | 0x80); rem >>= 7\n"
            "        buf.append(rem)\n"
            "    raw = bytes(buf)\n"
            "    dec = raw[0] & mask\n"
            "    if dec == mask:\n"
            "        m = 0\n"
            "        for b in raw[1:]:\n"
            "            dec += (b & 0x7F) << m\n"
            "            m += 7\n"
            "            if not (b & 0x80): break\n"
            "    tbl: List[Tuple[str, str]] = []; used = 0\n"
            "    for k, v in inserts:\n"
            "        sz = 32 + len(k.encode('utf-8')) + len(v.encode('utf-8'))\n"
            "        while tbl and used + sz > max_table_bytes:\n"
            "            ok, ov = tbl.pop()\n"
            "            used -= 32 + len(ok.encode('utf-8')) + len(ov.encode('utf-8'))\n"
            "        if sz <= max_table_bytes:\n"
            "            tbl.insert(0, (k, v)); used += sz\n"
            "    return raw, dec, tbl\n"
        ),
    ),
    _mk_mss(
        "w3_mss_socks5_rfc1928_handshake",
        "networking",
        "easy",
        "RFC 1928 SOCKS5 Client Request Packet (`IPv4`, `Domain`, `IPv6`) Parser",
        "Parse a raw binary SOCKS5 `CONNECT` request packet (`VER=0x05`, `CMD=0x01`, `RSV=0x00`, `ATYP` in `{1: IPv4, 3: Domain, 4: IPv6}`, `DST.ADDR`, `DST.PORT` BE), validating reserved zero byte and exact byte length, returning `(ok, (cmd, host, port)_or_reason)`!",
        "parse_socks5_request",
        "O(|packet|) binary struct/ipaddress unpack",
        ["networking", "socks5", "rfc1928", "wire-parser"],
        [
            "import socket; raw = b'\\x05\\x01\\x00\\x01\\x7f\\x00\\x00\\x01\\x00\\x50'; assert parse_socks5_request(raw) == (True, (1, '127.0.0.1', 80))",
            "raw = b'\\x05\\x01\\x00\\x03\\x0bexample.com\\x01\\xbb'; assert parse_socks5_request(raw) == (True, (1, 'example.com', 443))",
            "raw = b'\\x05\\x01\\x00\\x04' + b'\\x00'*15 + b'\\x01\\x00\\x16'; assert parse_socks5_request(raw) == (True, (1, '::1', 22))",
            "assert parse_socks5_request(b'\\x04\\x01\\x00\\x01\\x00\\x00\\x00\\x00\\x00\\x50') == (False, 'bad_version')",
            "assert parse_socks5_request(b'\\x05\\x01\\x00\\x03\\x05abc\\x00\\x50') == (False, 'truncated')",
        ],
        (
            "1. Validate header `len >= 4`, `ver == 0x05`, `rsv == 0x00`, `cmd in (1, 2, 3)`.\n"
            "2. Strict exact-length framing invariant: branch on `atyp` (`1` = 4B IPv4 + 2B port, `3` = 1B `dlen` + `dlen`B domain + 2B port, `4` = 16B IPv6 + 2B port) and verify `offset == len(pkt)` so trailing smuggled bytes or truncated headers fail cleanly!\n"
            "3. Format IPv4/IPv6 addresses canonically with `ipaddress.ip_address`.\n"
            "4. Complexity: O(|packet|) time and space."
        ),
        (
            "import ipaddress\n"
            "import struct\n"
            "from typing import Any, Tuple\n\n\n"
            "def parse_socks5_request(pkt: bytes) -> Tuple[bool, Any]:\n"
            '    """Parse RFC 1928 SOCKS5 CONNECT/BIND/UDP request frame cleanly."""\n'
            "    if len(pkt) < 4:\n"
            "        return False, 'truncated'\n"
            "    ver, cmd, rsv, atyp = pkt[0], pkt[1], pkt[2], pkt[3]\n"
            "    if ver != 5:\n"
            "        return False, 'bad_version'\n"
            "    if rsv != 0 or cmd not in (1, 2, 3):\n"
            "        return False, 'bad_header'\n"
            "    if atyp == 1:\n"
            "        if len(pkt) != 10: return False, 'truncated'\n"
            "        host = str(ipaddress.IPv4Address(pkt[4:8]))\n"
            "        port = struct.unpack_from('>H', pkt, 8)[0]\n"
            "    elif atyp == 3:\n"
            "        if len(pkt) < 5: return False, 'truncated'\n"
            "        dlen = pkt[4]\n"
            "        if len(pkt) != 5 + dlen + 2: return False, 'truncated'\n"
            "        host = pkt[5:5 + dlen].decode('ascii', errors='strict')\n"
            "        port = struct.unpack_from('>H', pkt, 5 + dlen)[0]\n"
            "    elif atyp == 4:\n"
            "        if len(pkt) != 22: return False, 'truncated'\n"
            "        host = str(ipaddress.IPv6Address(pkt[4:20]))\n"
            "        port = struct.unpack_from('>H', pkt, 20)[0]\n"
            "    else:\n"
            "        return False, 'bad_atyp'\n"
            "    return True, (cmd, host, port)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_tls_hkdf_key_schedule",
        "security_defensive",
        "medium",
        "RFC 8446 TLS 1.3 `HKDF-Expand-Label` (`tls13 ` Prefix) & Key Schedule Derivation",
        "Implement RFC 8446 TLS 1.3 `HKDF-Expand-Label(secret, label, context, length)` packing the exact `HkdfLabel` struct (`uint16 length || opaque label<7..255> = \"tls13 \" + label || opaque context<0..255>`) and feeding HKDF-Expand-SHA256!",
        "tls13_hkdf_expand_label",
        "O(length / 32) HKDF-Expand-SHA256 blocks",
        ["crypto", "tls13", "rfc8446", "hkdf"],
        [
            "out = tls13_hkdf_expand_label(b'\\x00'*32, 'derived', b'', 32); assert len(out) == 32 and out == tls13_hkdf_expand_label(b'\\x00'*32, 'derived', b'', 32)",
            "a = tls13_hkdf_expand_label(b'\\x11'*32, 'key', b'', 16); b = tls13_hkdf_expand_label(b'\\x11'*32, 'iv', b'', 12); assert len(a) == 16 and len(b) == 12 and a[:12] != b",
            "assert tls13_hkdf_expand_label(b'\\x01'*32, 'finished', b'ctx1', 32) != tls13_hkdf_expand_label(b'\\x01'*32, 'finished', b'ctx2', 32)",
            "assert tls13_hkdf_expand_label(b'k', 'x', b'', 0) == b''",
            "ok = False\ntry:\n    tls13_hkdf_expand_label(b'k', 'a'*250, b'', 16)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Prepend ASCII `'tls13 '` to `label.encode('ascii')` and validate lengths `<= 255`.\n"
            "2. Transcript-bound HkdfLabel invariant: pack `>H` length + 1-byte length-prefixed `'tls13 ' + label` + 1-byte length-prefixed `context` into HKDF-Expand counter blocks (`T(i) = HMAC(secret, T(i-1) || HkdfLabel || byte(i))`), providing domain + transcript separation across all TLS 1.3 handshake/application keys!\n"
            "3. Slice exact `length` output bytes.\n"
            "4. Complexity: O(ceil(length / 32)) HMAC-SHA256 ops."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n\n\n"
            "def tls13_hkdf_expand_label(\n"
            "    secret: bytes, label: str, context: bytes, length: int\n"
            ") -> bytes:\n"
            '    """Derive RFC 8446 TLS 1.3 key material via HKDF-Expand-Label (SHA-256)."""\n'
            "    if length <= 0:\n"
            "        return b''\n"
            "    full_lbl = b'tls13 ' + label.encode('ascii')\n"
            "    if len(full_lbl) > 255 or len(context) > 255:\n"
            "        raise ValueError('label or context exceeds 255 bytes')\n"
            "    info = struct.pack('>HB', length, len(full_lbl)) + full_lbl + struct.pack('B', len(context)) + context\n"
            "    out = bytearray(); prev = b''; cnt = 1\n"
            "    while len(out) < length:\n"
            "        prev = hmac.new(secret, prev + info + bytes([cnt]), hashlib.sha256).digest()\n"
            "        out.extend(prev); cnt += 1\n"
            "    return bytes(out[:length])\n"
        ),
    ),
    _mk_mss(
        "w3_mss_dns_name_compression",
        "networking",
        "hard",
        "RFC 1035 DNS Wire Name Compression Decoder with Anti-Pointer-Loop Guard",
        "Decode a compressed DNS domain name starting at byte `offset` inside a full UDP packet `msg: bytes` (handling standard labels `< 64`, `0xC0` 14-bit backward/forward compression pointers, and `0x00` root terminator), strictly detecting pointer loops and forward/out-of-bounds jumps!",
        "decode_dns_name_rfc1035",
        "O(L) jump-counted label traversal",
        ["networking", "dns", "rfc1035", "pointer-loop-guard"],
        [
            "pkt = b'\\x03www\\x07example\\x03com\\x00\\x03api\\xc0\\x04'; name, nxt = decode_dns_name_rfc1035(pkt, 17); assert name == 'api.example.com' and nxt == 23",
            "pkt = b'\\x00'; assert decode_dns_name_rfc1035(pkt, 0) == ('.', 1)",
            "loop = b'\\xc0\\x00'; ok = False\ntry:\n    decode_dns_name_rfc1035(loop, 0)\nexcept ValueError:\n    ok = True\nassert ok",
            "pkt = b'\\x01a\\x01b\\x00'; assert decode_dns_name_rfc1035(pkt, 0) == ('a.b', 5)",
            "ok = False\ntry:\n    decode_dns_name_rfc1035(b'\\xc0\\xff', 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Track `visited_offsets` and `end_offset` (which stops advancing after the VERY FIRST compression pointer jump!).\n"
            "2. Pointer-loop & next-field-offset invariant: EVERY jump target `ptr < len(msg)` must never revisit an already-traversed offset (`visited` detects self-referential and mutual `0xC0` packet-of-death loops immediately!), while `next_offset` equals `first_jump_pos + 2` (or terminal `0x00` + 1 if unjumped)!\n"
            "3. Reject reserved label type bits `01` / `10` (`(length & 0xC0) in (0x40, 0x80)`).\n"
            "4. Complexity: O(|wire_name|) time and O(|hops|) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def decode_dns_name_rfc1035(msg: bytes, offset: int) -> Tuple[str, int]:\n"
            '    """Decode RFC 1035 compressed DNS name with cycle and bounds protection."""\n'
            "    labels: List[str] = []\n"
            "    seen: Set[int] = set()\n"
            "    pos = offset; end_pos = -1; jumped = False\n"
            "    while True:\n"
            "        if pos >= len(msg) or pos in seen:\n"
            "            raise ValueError('DNS name truncated or pointer loop')\n"
            "        seen.add(pos)\n"
            "        ln = msg[pos]\n"
            "        if ln == 0:\n"
            "            if not jumped: end_pos = pos + 1\n"
            "            break\n"
            "        tag = ln & 0xC0\n"
            "        if tag == 0xC0:\n"
            "            if pos + 1 >= len(msg): raise ValueError('truncated pointer')\n"
            "            if not jumped: end_pos = pos + 2; jumped = True\n"
            "            pos = ((ln & 0x3F) << 8) | msg[pos + 1]\n"
            "        elif tag == 0:\n"
            "            if pos + 1 + ln > len(msg): raise ValueError('truncated label')\n"
            "            labels.append(msg[pos + 1:pos + 1 + ln].decode('ascii'))\n"
            "            pos += 1 + ln\n"
            "        else:\n"
            "            raise ValueError('invalid DNS label type bits')\n"
            "    return ('.'.join(labels) if labels else '.'), end_pos\n"
        ),
    ),
    _mk_mss(
        "w3_mss_multipart_form_parser",
        "parsing_compilers",
        "medium",
        "RFC 7578 HTTP `multipart/form-data` Boundary Stream Splitter & Part Header Extractor",
        "Parse raw `multipart/form-data` payload bytes given `boundary: bytes`, extracting each part's `Content-Disposition` `name` + optional `filename`, `Content-Type`, and trimmed body bytes cleanly without regex catastrophic backtracking!",
        "parse_multipart_form_data",
        "O(N) boundary split + header/body slice",
        ["networking", "http", "multipart", "rfc7578"],
        [
            "b = b'---BOUND'; raw = b'-----BOUND\\r\\nContent-Disposition: form-data; name=\"user\"\\r\\n\\r\\nalice\\r\\n-----BOUND\\r\\nContent-Disposition: form-data; name=\"doc\"; filename=\"a.txt\"\\r\\nContent-Type: text/plain\\r\\n\\r\\nhello\\r\\n-----BOUND--\\r\\n'; parts = parse_multipart_form_data(raw, b); assert parts == [('user', None, 'text/plain', b'alice'), ('doc', 'a.txt', 'text/plain', b'hello')]",
            "assert parse_multipart_form_data(b'', b'B') == []",
            "assert parse_multipart_form_data(b'--B----B--\\r\\n', b'B') == []",
            "raw = b'--X\\r\\nContent-Disposition: form-data; name=\"f\"\\r\\n\\r\\n12\\r\\n34\\r\\n--X--'; assert parse_multipart_form_data(raw, b'X')[0][3] == b'12\\r\\n34'",
            "raw = b'--X\\r\\nContent-Disposition: form-data; name=\"bin\"\\r\\nContent-Type: application/octet-stream\\r\\n\\r\\n\\x00\\xff\\r\\n--X--'; assert parse_multipart_form_data(raw, b'X') == [('bin', None, 'application/octet-stream', b'\\x00\\xff')]",
        ],
        (
            "1. Split raw payload on `b'--' + boundary` ignoring preamble before first boundary and terminating on `--` epilogue marker.\n"
            "2. CRLF body-framing invariant: strip exact leading `\\r\\n` and exact trailing `\\r\\n` adjacent to delimiter boundaries WITHOUT stripping internal `\\r\\n` sequences or trailing newlines inside binary file uploads!\n"
            "3. Parse `name=\"...\"` and `filename=\"...\"` cleanly from `Content-Disposition`.\n"
            "4. Complexity: O(|payload|) linear byte scan."
        ),
        (
            "import re\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def parse_multipart_form_data(\n"
            "    payload: bytes, boundary: bytes\n"
            ") -> List[Tuple[str, Optional[str], str, bytes]]:\n"
            '    """Parse RFC 7578 multipart/form-data parts cleanly preserving binary bodies."""\n'
            "    if not payload or not boundary:\n"
            "        return []\n"
            "    delim = b'--' + boundary\n"
            "    chunks = payload.split(delim)\n"
            "    parts: List[Tuple[str, Optional[str], str, bytes]] = []\n"
            "    for ch in chunks[1:]:\n"
            "        if ch.startswith(b'--'): break\n"
            "        if ch.startswith(b'\\r\\n'): ch = ch[2:]\n"
            "        if ch.endswith(b'\\r\\n'): ch = ch[:-2]\n"
            "        if b'\\r\\n\\r\\n' not in ch: continue\n"
            "        hdr_raw, body = ch.split(b'\\r\\n\\r\\n', 1)\n"
            "        hdr_txt = hdr_raw.decode('latin-1')\n"
            "        name = ''; fname: Optional[str] = None; ctype = 'text/plain'\n"
            "        for line in hdr_txt.split('\\r\\n'):\n"
            "            if ':' not in line: continue\n"
            "            hk, hv = line.split(':', 1)\n"
            "            if hk.strip().lower() == 'content-disposition':\n"
            "                m1 = re.search(r'\\bname=\"([^\"]+)\"', hv)\n"
            "                m2 = re.search(r'\\bfilename=\"([^\"]*)\"', hv)\n"
            "                if m1: name = m1.group(1)\n"
            "                if m2: fname = m2.group(1)\n"
            "            elif hk.strip().lower() == 'content-type':\n"
            "                ctype = hv.strip().lower()\n"
            "        if name: parts.append((name, fname, ctype, body))\n"
            "    return parts\n"
        ),
    ),
    _mk_mss(
        "w3_mss_http_cookie_samesite_parse",
        "networking",
        "easy",
        "RFC 6265 `Set-Cookie` Security Attribute Validator (`__Host-`, `__Secure-`, `SameSite=None`)",
        "Parse a `Set-Cookie` response header string (`is_https_origin: bool`), verifying RFC 6265bis security prefixes (`__Host-` requires `Secure`, no `Domain`, `Path=/`; `__Secure-` requires `Secure`; `SameSite=None` requires `Secure`), returning `(valid, {name, value, flags})` or `(False, reason)`!",
        "validate_set_cookie_header",
        "O(|header|) cookie attribute parser",
        ["security", "http-cookies", "rfc6265", "web-defense"],
        [
            "ok, d = validate_set_cookie_header('__Host-sid=abc; Secure; HttpOnly; Path=/; SameSite=Lax', True); assert ok and d['name'] == '__Host-sid'",
            "assert validate_set_cookie_header('__Host-sid=abc; Secure; Domain=x.com; Path=/', True) == (False, 'host_prefix_domain_forbidden')",
            "assert validate_set_cookie_header('__Secure-tok=1; Secure', False) == (False, 'secure_over_http')",
            "assert validate_set_cookie_header('a=1; SameSite=None', True) == (False, 'samesite_none_needs_secure')",
            "assert validate_set_cookie_header('__Host-x=1; Secure; Path=/app', True) == (False, 'host_prefix_bad_path')",
        ],
        (
            "1. Split `Set-Cookie` on `;` extracting initial `name=value` pair and case-insensitive attribute flags (`Secure`, `HttpOnly`, `Domain`, `Path`, `SameSite`).\n"
            "2. RFC 6265bis cookie-jar integrity invariant: reject `__Secure-` / `__Host-` over non-HTTPS origins (`secure_over_http`), enforce `Path=/` + absent `Domain` on `__Host-`, and mandate `Secure` whenever `SameSite=None`!\n"
            "3. Guard empty cookie names cleanly.\n"
            "4. Complexity: O(|header|) string parsing."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def validate_set_cookie_header(\n"
            "    header: str, is_https: bool\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Validate Set-Cookie RFC 6265bis __Host-/__Secure-/SameSite=None security rules."""\n'
            "    parts = [p.strip() for p in header.split(';') if p.strip()]\n"
            "    if not parts or '=' not in parts[0]:\n"
            "        return False, 'malformed_cookie'\n"
            "    name, val = parts[0].split('=', 1)\n"
            "    name = name.strip()\n"
            "    if not name:\n"
            "        return False, 'malformed_cookie'\n"
            "    attrs: Dict[str, Any] = {'secure': False, 'httponly': False, 'domain': None, 'path': None, 'samesite': None}\n"
            "    for p in parts[1:]:\n"
            "        if '=' in p:\n"
            "            ak, av = p.split('=', 1); ak = ak.strip().lower(); av = av.strip()\n"
            "            attrs[ak] = av\n"
            "        else:\n"
            "            attrs[p.lower()] = True\n"
            "    if attrs['secure'] and not is_https:\n"
            "        return False, 'secure_over_http'\n"
            "    if name.startswith('__Secure-') or name.startswith('__Host-'):\n"
            "        if not is_https: return False, 'secure_over_http'\n"
            "        if not attrs['secure']: return False, 'prefix_needs_secure'\n"
            "    if name.startswith('__Host-'):\n"
            "        if attrs['domain'] is not None: return False, 'host_prefix_domain_forbidden'\n"
            "        if attrs['path'] != '/': return False, 'host_prefix_bad_path'\n"
            "    if str(attrs.get('samesite') or '').lower() == 'none' and not attrs['secure']:\n"
            "        return False, 'samesite_none_needs_secure'\n"
            "    return True, {'name': name, 'value': val.strip(), 'attrs': attrs}\n"
        ),
    ),
    _mk_mss(
        "w3_mss_websocket_handshake_sec",
        "networking",
        "easy",
        "RFC 6455 WebSocket Opening Handshake `Sec-WebSocket-Accept` Key & Subprotocol Negotiator",
        "Validate a client WebSocket `Upgrade` request (`Sec-WebSocket-Key` base64 16-byte nonce, `Sec-WebSocket-Version == '13'`, optional `Sec-WebSocket-Protocol` offer list) against `supported_protos`, computing exact SHA-1 `Sec-WebSocket-Accept` (`base64(sha1(key + GUID))`)!",
        "negotiate_websocket_handshake",
        "O(1) Base64 + SHA-1 handshake derivation",
        ["networking", "websocket", "rfc6455", "handshake"],
        [
            "ok, res = negotiate_websocket_handshake('dGhlIHNhbXBsZSBub25jZQ==', '13', 'chat, superchat', ['superchat']); assert ok and res == ('s3pPLMBiTxaQ9kYGzzhZRbK+xOo=', 'superchat')",
            "assert negotiate_websocket_handshake('short', '13', '', []) == (False, 'bad_key')",
            "assert negotiate_websocket_handshake('dGhlIHNhbXBsZSBub25jZQ==', '8', '', []) == (False, 'bad_version')",
            "ok, res = negotiate_websocket_handshake('dGhlIHNhbXBsZSBub25jZQ==', '13', 'a, b', ['c']); assert ok and res[1] is None",
            "ok, res = negotiate_websocket_handshake('AAAAAAAAAAAAAAAAAAAAAA==', '13', '', []); assert ok and len(res[0]) == 28",
        ],
        (
            "1. Validate `version == '13'` and verify `len(b64decode(ws_key)) == 16`.\n"
            "2. RFC 6455 magic GUID invariant: concatenate stripped `ws_key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'`, compute SHA-1 Base64 digest producing exact vector `'s3pPLMBiTxaQ9kYGzzhZRbK+xOo='`, and select first client-offered subprotocol supported by the server!\n"
            "3. Guard malformed Base64 cleanly.\n"
            "4. Complexity: O(1) SHA-1 + Base64."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def negotiate_websocket_handshake(\n"
            "    ws_key: str, version: str, client_protos: str, server_protos: List[str]\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Validate RFC 6455 WebSocket upgrade and compute Sec-WebSocket-Accept."""\n'
            "    if version.strip() != '13':\n"
            "        return False, 'bad_version'\n"
            "    try:\n"
            "        raw = base64.b64decode(ws_key.strip(), validate=True)\n"
            "        if len(raw) != 16: return False, 'bad_key'\n"
            "    except Exception:\n"
            "        return False, 'bad_key'\n"
            "    GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'\n"
            "    acc = base64.b64encode(hashlib.sha1((ws_key.strip() + GUID).encode('ascii')).digest()).decode('ascii')\n"
            "    sup = set(server_protos)\n"
            "    chosen: Optional[str] = None\n"
            "    for p in (x.strip() for x in client_protos.split(',') if x.strip()):\n"
            "        if p in sup: chosen = p; break\n"
            "    return True, (acc, chosen)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_promql_rate_counter_reset",
        "performance_rca",
        "medium",
        "Prometheus Counter-Reset-Aware `rate()` & Extrapolated `increase()` Evaluator",
        "Compute Prometheus-style `rate()` (`per-second`) and `increase()` over monotonic counter samples `[(ts_sec, value)]`: whenever `val[i] < val[i-1]` (process restart / counter reset!), accumulate `val[i]` cleanly as post-reset increment instead of negative spike, and extrapolate across `[t_start, t_end]`!",
        "prometheus_counter_rate",
        "O(N) monotonic counter reset delta scan",
        ["observability", "prometheus", "metrics", "counter-reset"],
        [
            "rate, inc = prometheus_counter_rate([(0, 100.0), (15, 130.0), (30, 160.0)], 0.0, 60.0); assert abs(rate - 2.0) < 1e-6 and abs(inc - 120.0) < 1e-6",
            "rate, inc = prometheus_counter_rate([(0, 100.0), (15, 20.0), (30, 50.0)], 0.0, 30.0); assert abs(inc - 50.0) < 1e-6",
            "assert prometheus_counter_rate([(0, 10.0)], 0.0, 60.0) == (0.0, 0.0)",
            "assert prometheus_counter_rate([], 0.0, 10.0) == (0.0, 0.0)",
            "rate, inc = prometheus_counter_rate([(10, 0.0), (20, 40.0)], 0.0, 30.0); assert abs(rate - 4.0) < 1e-6",
        ],
        (
            "1. Filter samples within `[t_start, t_end]` sorted by timestamp (`< 2` samples yields `(0.0, 0.0)`).\n"
            "2. Counter reset compensation invariant: summing `delta = cur - prev` when `cur >= prev` else `cur` turns sudden restart drops (`100 -> 20`) into exact cumulative work before scaling by `(t_end - t_start) / (t_last - t_first)` (handling `rate = inc / window_span`)!\n"
            "3. Guard zero sample span cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def prometheus_counter_rate(\n"
            "    samples: List[Tuple[float, float]], t_start: float, t_end: float\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute Prometheus reset-aware rate() and extrapolated increase()."""\n'
            "    win = sorted((t, v) for t, v in samples if t_start <= t <= t_end)\n"
            "    if len(win) < 2 or t_end <= t_start:\n"
            "        return 0.0, 0.0\n"
            "    tot = 0.0\n"
            "    for i in range(1, len(win)):\n"
            "        d = win[i][1] - win[i - 1][1]\n"
            "        tot += d if d >= 0.0 else win[i][1]\n"
            "    span = win[-1][0] - win[0][0]\n"
            "    if span <= 0.0:\n"
            "        return 0.0, 0.0\n"
            "    rate = tot / span\n"
            "    inc = rate * (t_end - t_start)\n"
            "    return round(rate, 6), round(inc, 6)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_hdr_histogram_log_bucket",
        "performance_rca",
        "medium",
        "HDR-Style Logarithmic Latency Histogram (`P50`, `P95`, `P99`) Estimator",
        "Bucket latency samples `values_us: list[int]` into base-2 sub-bucketed logarithmic bins (`precision_bits = 3` -> 8 sub-buckets per power-of-2 octave, bounded `O(1)` memory vs sample count!) and query interpolated `p50, p95, p99` quantiles cleanly.",
        "hdr_histogram_quantiles",
        "O(N + buckets) O(log V) precision binning",
        ["observability", "hdr-histogram", "percentiles", "latency"],
        [
            "p50, p95, p99 = hdr_histogram_quantiles(list(range(1, 101))); assert 44 <= p50 <= 56 and 88 <= p95 <= 104 and 92 <= p99 <= 108",
            "assert hdr_histogram_quantiles([]) == (0, 0, 0)",
            "assert hdr_histogram_quantiles([42]) == (40, 40, 40)",
            "p50, p95, p99 = hdr_histogram_quantiles([1]*95 + [1000]*5); assert p50 <= 2 and p99 >= 950",
            "p50, p95, p99 = hdr_histogram_quantiles([10, 20, 30, 40]); assert p50 <= p95 <= p99",
        ],
        (
            "1. Map positive integer `v` into `(bucket_exp, sub_idx)` using `msb = max(0, v.bit_length() - precision_bits - 1)` so EVERY value stays within `<= 1/(2^precision_bits)` relative error (e.g. `~12.5%` for 3 bits, `< 1%` for 7 bits)!\n"
            "2. Dynamic-range compression invariant: storing exact bucket counts keyed by `(shift, mantissa)` covers `1 us .. 1 hour` in `< 300` integer counters with zero unbounded sample buffering!\n"
            "3. Reconstruct `(representative_val, count)` pairs in sorted order for `ceil(q * N)` percentiles.\n"
            "4. Complexity: O(N + B log B) time and O(B) space."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def hdr_histogram_quantiles(\n"
            "    values: List[int], precision_bits: int = 3\n"
            ") -> Tuple[int, int, int]:\n"
            '    """Bin latencies into logarithmic HDR sub-buckets and return (p50, p95, p99)."""\n'
            "    if not values:\n"
            "        return 0, 0, 0\n"
            "    bins: Counter = Counter()\n"
            "    for raw in values:\n"
            "        v = max(0, raw)\n"
            "        sh = max(0, v.bit_length() - precision_bits - 1)\n"
            "        mant = v >> sh\n"
            "        rep = mant << sh\n"
            "        bins[rep] += 1\n"
            "    ordered = sorted(bins.items())\n"
            "    n = len(values)\n"
            "    def qval(q: float) -> int:\n"
            "        tgt = max(1, math.ceil(q * n)); cum = 0\n"
            "        for rep, cnt in ordered:\n"
            "            cum += cnt\n"
            "            if cum >= tgt: return rep\n"
            "        return ordered[-1][0]\n"
            "    return qval(0.50), qval(0.95), qval(0.99)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_otel_trace_critical_path",
        "performance_rca",
        "medium",
        "OpenTelemetry Span Tree Critical-Path & Self-Time Breakdown Analyzer",
        "Given distributed trace spans `[(span_id, parent_id_or_None, start_ms, end_ms)]`, construct the span tree, compute exact exclusive `self_time` subtracting merged child intervals (even when child spans run concurrently!), and return `(root_duration, sorted_top_self_times)`!",
        "analyze_trace_self_time",
        "O(S log S) interval merge per parent span",
        ["observability", "opentelemetry", "distributed-tracing", "critical-path"],
        [
            "dur, selfs = analyze_trace_self_time([('r', None, 0, 100), ('c1', 'r', 10, 60), ('c2', 'r', 30, 80)]); assert dur == 100 and selfs == {'c1': 50, 'c2': 50, 'r': 30}",
            "assert analyze_trace_self_time([]) == (0, {})",
            "dur, selfs = analyze_trace_self_time([('root', None, 10, 55)]); assert dur == 45 and selfs == {'root': 45}",
            "dur, selfs = analyze_trace_self_time([('a', None, 0, 20), ('b', 'a', 0, 20)]); assert dur == 20 and selfs == {'a': 0, 'b': 20}",
            "dur, selfs = analyze_trace_self_time([('a', None, 0, 50), ('b', 'a', 10, 20), ('c', 'a', 30, 40)]); assert selfs['a'] == 30",
        ],
        (
            "1. Map `span_id -> (start, end)` and group direct children intervals `[max(p_start, c_start), min(p_end, c_end)]`.\n"
            "2. Concurrent-child union invariant: parallel async child spans overlap in wall-clock time, so merging child intervals BEFORE subtracting total child duration from `end - start` guarantees `self_time >= 0` accurately!\n"
            "3. Report root total duration and `{span_id: self_ms}` map.\n"
            "4. Complexity: O(S log S) time and O(S) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def analyze_trace_self_time(\n"
            "    spans: List[Tuple[str, Optional[str], int, int]]\n"
            ") -> Tuple[int, Dict[str, int]]:\n"
            '    """Compute root duration and overlap-merged self-time per OpenTelemetry span."""\n'
            "    if not spans:\n"
            "        return 0, {}\n"
            "    children: Dict[str, List[Tuple[int, int]]] = defaultdict(list)\n"
            "    roots: List[Tuple[int, int]] = []\n"
            "    for sid, pid, st, en in spans:\n"
            "        if pid is None: roots.append((st, en))\n"
            "        else: children[pid].append((st, en))\n"
            "    self_t: Dict[str, int] = {}\n"
            "    for sid, _, st, en in spans:\n"
            "        ivs = sorted((max(st, cs), min(en, ce)) for cs, ce in children.get(sid, []) if min(en, ce) > max(st, cs))\n"
            "        covered = 0; cur_s = cur_e = -1\n"
            "        for s, e in ivs:\n"
            "            if cur_e < s:\n"
            "                if cur_e >= 0: covered += cur_e - cur_s\n"
            "                cur_s, cur_e = s, e\n"
            "            else:\n"
            "                cur_e = max(cur_e, e)\n"
            "        if cur_e >= 0: covered += cur_e - cur_s\n"
            "        self_t[sid] = max(0, (en - st) - covered)\n"
            "    root_dur = (max(e for _, e in roots) - min(s for s, _ in roots)) if roots else 0\n"
            "    return root_dur, self_t\n"
        ),
    ),
    _mk_mss(
        "w3_mss_crdt_or_set_add_wins",
        "distributed_systems",
        "medium",
        "Observed-Remove Set (`OR-Set`) Add-Wins Conflict-Free Replicated Data Type",
        "Implement a state-based Observed-Remove Set (`OR-Set`) tracking unique `(elem, tag_id)` tokens per replica: `add(replica, elem, tag)` inserts `(elem, tag)`, `remove(replica, elem)` removes ONLY currently observed tags at that replica so concurrent `add` wins on lattice `merge(A, B)` (`(A | B) - (tombA | tombB)`), returning sorted live elements!",
        "simulate_orset_crdt",
        "O(M) grow-only token/tombstone set lattice",
        ["distributed-systems", "crdt", "or-set", "add-wins"],
        [
            "assert simulate_orset_crdt([('add', 0, 'x', 't1'), ('sync', 0, 1), ('rem', 1, 'x'), ('add', 0, 'x', 't2'), ('sync', 1, 0), ('query', 0)]) == [['x']]",
            "assert simulate_orset_crdt([('add', 0, 'a', 't1'), ('rem', 0, 'a'), ('query', 0)]) == [[]]",
            "assert simulate_orset_crdt([('query', 0)]) == [[]]",
            "assert simulate_orset_crdt([('add', 0, 'a', '1'), ('add', 1, 'b', '2'), ('sync', 0, 1), ('query', 1)]) == [['a', 'b']]",
            "assert simulate_orset_crdt([('add', 0, 'k', '1'), ('sync', 0, 1), ('rem', 0, 'k'), ('sync', 0, 1), ('query', 1)]) == [[]]",
        ],
        (
            "1. Give each replica `(adds: dict[elem, set[tag]], tombs: set[tag])`.\n"
            "2. Concurrent Add-Wins Lattice invariant: removing `elem` tombstones ONLY tags currently observed in `adds[elem]`; merging replica `src -> dst` takes the set union of BOTH `adds` and `tombs` (`live = adds[e] - tombs`), guaranteeing commutativity, associativity, and idempotency while preserving unseen concurrent adds!\n"
            "3. Emit sorted elements with non-empty `adds[e] - tombs` on `'query'`.\n"
            "4. Complexity: O(|tags|) per sync and O(|tags|) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def simulate_orset_crdt(ops: List[Tuple[Any, ...]]) -> List[List[str]]:\n"
            '    """Simulate Add-Wins Observed-Remove Set (OR-Set) CRDT across replicas."""\n'
            "    adds: Dict[int, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))\n"
            "    tombs: Dict[int, Set[str]] = defaultdict(set)\n"
            "    out: List[List[str]] = []\n"
            "    for op in ops:\n"
            "        k = op[0]\n"
            "        if k == 'add':\n"
            "            adds[int(op[1])][str(op[2])].add(str(op[3]))\n"
            "        elif k == 'rem':\n"
            "            rep, el = int(op[1]), str(op[2])\n"
            "            tombs[rep].update(adds[rep].get(el, set()))\n"
            "        elif k == 'sync':\n"
            "            src, dst = int(op[1]), int(op[2])\n"
            "            for el, ts in adds[src].items(): adds[dst][el].update(ts)\n"
            "            tombs[dst].update(tombs[src])\n"
            "        elif k == 'query':\n"
            "            rep = int(op[1]); tb = tombs[rep]\n"
            "            out.append(sorted(el for el, ts in adds[rep].items() if ts - tb))\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_lease_fencing_token_store",
        "distributed_systems",
        "easy",
        "Martin Kleppmann Distributed Lock Fencing Token Monotonic Storage Guard",
        "Simulate a storage server guarding writes `('write', key, val, fence_token)` against stale paused lock-holders (GC pauses!): reject any write whose `fence_token < high_water_token[key]` (or global `last_token`), accepting strictly increasing tokens!",
        "simulate_fenced_storage",
        "O(W) monotonic token water-mark check",
        ["distributed-systems", "fencing-token", "locks", "kleppmann"],
        [
            "acc, st = simulate_fenced_storage([('write', 'k', 'v1', 33), ('write', 'k', 'v_new', 34), ('write', 'k', 'zombie', 33)]); assert acc == [True, True, False] and st['k'] == ('v_new', 34)",
            "assert simulate_fenced_storage([]) == ([], {})",
            "acc, st = simulate_fenced_storage([('write', 'a', '1', 5), ('write', 'a', '2', 5)]); assert acc == [True, False]",
            "acc, st = simulate_fenced_storage([('write', 'a', '1', 10), ('write', 'b', '2', 5)]); assert acc == [True, True]",
            "acc, st = simulate_fenced_storage([('write', 'x', 'y', -1)]); assert acc == [False] and st == {}",
        ],
        (
            "1. Maintain per-resource `(latest_val, highest_fence_token)` initialized absent.\n"
            "2. Zombie-client rejection invariant: even if client A held a valid lease when it sent the write, pausing across lease expiry lets client B acquire `token = 34`, so storage MUST reject `token <= 33` strictly monotonically!\n"
            "3. Reject negative tokens.\n"
            "4. Complexity: O(N) time and O(|keys|) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_fenced_storage(\n"
            "    ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[List[bool], Dict[str, Tuple[str, int]]]:\n"
            '    """Enforce monotonic fencing tokens on storage writes against stale lease holders."""\n'
            "    store: Dict[str, Tuple[str, int]] = {}\n"
            "    acc: List[bool] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'write':\n"
            "            k, v, tok = str(op[1]), str(op[2]), int(op[3])\n"
            "            if tok < 0:\n"
            "                acc.append(False); continue\n"
            "            cur = store.get(k)\n"
            "            if cur is not None and tok <= cur[1]:\n"
            "                acc.append(False)\n"
            "            else:\n"
            "                store[k] = (v, tok); acc.append(True)\n"
            "    return acc, store\n"
        ),
    ),
    _mk_mss(
        "w3_mss_gcra_rate_limiter",
        "distributed_systems",
        "medium",
        "Generic Cell Rate Algorithm (`GCRA` Virtual Scheduling) Burst-Aware Rate Limiter",
        "Implement GCRA (`emission_interval = T`, `delay_tolerance = tau = burst * T`, initial `tat = 0`) over request timestamps `ts: list[float]`: admit request iff `t >= tat - tau`, advancing `tat = max(t, tat) + T` ONLY when admitted, returning `(allowed_bools, final_tat)`!",
        "gcra_rate_limit",
        "O(N) single scalar TAT state per request",
        ["distributed-systems", "rate-limiting", "gcra", "leaky-bucket"],
        [
            "ok, tat = gcra_rate_limit(emission_t=1.0, burst=2, timestamps=[0.0, 0.1, 0.2, 0.3]); assert ok == [True, True, True, False]",
            "ok, tat = gcra_rate_limit(1.0, 0, [0.0, 0.5, 1.0]); assert ok == [True, False, True]",
            "assert gcra_rate_limit(1.0, 1, []) == ([], 0.0)",
            "ok, tat = gcra_rate_limit(2.0, 1, [10.0, 10.0, 10.0]); assert ok == [True, True, False]",
            "ok, _ = gcra_rate_limit(0.5, 1, [0.0, 10.0, 10.0]); assert ok == [True, True, True]",
        ],
        (
            "1. Compute burst tolerance `tau = burst * emission_t` (`burst` extra requests allowed above steady rate `1 / emission_t`).\n"
            "2. Single-scalar leaky-bucket equivalence invariant: `TAT` (Theoretical Arrival Time) encodes exact bucket drain time in ONE float without periodic background refill timers, comparing `t + tau >= TAT` and advancing `max(t, TAT) + emission_t` solely on admission!\n"
            "3. Handle timestamps starting far in the future (`max(t, tat)` skips idle gaps cleanly).\n"
            "4. Complexity: O(N) time and O(1) extra state space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def gcra_rate_limit(\n"
            "    emission_t: float, burst: int, timestamps: List[float]\n"
            ") -> Tuple[List[bool], float]:\n"
            '    """Enforce GCRA rate limiting with burst tolerance using single TAT scalar."""\n'
            "    tat = 0.0; tau = max(0, burst) * emission_t\n"
            "    out: List[bool] = []\n"
            "    for t in timestamps:\n"
            "        allow_at = tat - tau\n"
            "        if t + 1e-12 < allow_at:\n"
            "            out.append(False)\n"
            "        else:\n"
            "            tat = max(t, tat) + emission_t\n"
            "            out.append(True)\n"
            "    return out, round(tat, 6)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_redis_zset_skiplist_rank",
        "data_structures",
        "medium",
        "Redis `ZSET` (`ZADD`, `ZINCRBY`, `ZRANGE`, `ZRANK`) Sorted Leaderboard Engine",
        "Implement Redis Sorted Set semantics (`member` unique, ordered by `(score, member)` ascending!) supporting `('ZADD', m, s)`, `('ZINCRBY', m, d)`, `('ZRANK', m)`, and `('ZRANGE', start, stop)` inclusive negative-index slicing, returning outputs for `ZRANK` and `ZRANGE`!",
        "simulate_redis_zset",
        "O(N log N) or bisect sorted index + O(1) map",
        ["redis", "zset", "sorted-set", "leaderboard"],
        [
            "res = simulate_redis_zset([('ZADD','b',10),('ZADD','a',10),('ZADD','c',5),('ZRANK','a'),('ZRANGE',0,-1),('ZINCRBY','c',10),('ZRANK','c')]); assert res == [1, ['c','a','b'], 2]",
            "assert simulate_redis_zset([('ZRANK','missing'),('ZRANGE',0,2)]) == [None, []]",
            "assert simulate_redis_zset([('ZADD','x',5),('ZADD','x',1),('ZRANGE',0,0)]) == [['x']]",
            "assert simulate_redis_zset([]) == []",
            "assert simulate_redis_zset([('ZADD','a',1),('ZADD','b',2),('ZRANGE',-1,-1)]) == [['b']]",
        ],
        (
            "1. Keep `scores[member] = float` dict alongside `sorted_list = [(score, member)]` maintained with `bisect_left` + `insort`.\n"
            "2. Score-member lexicographical tie invariant: removing old `(old_score, member)` via `bisect_left` BEFORE inserting `(new_score, member)` keeps `sorted_list` strictly ordered in `O(log N)` search + splice!\n"
            "3. Translate Redis negative inclusive `start`/`stop` (`len + idx`) accurately.\n"
            "4. Complexity: O(N) splice / O(log N) lookup per op."
        ),
        (
            "from bisect import bisect_left, insort\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_redis_zset(ops: List[Tuple[Any, ...]]) -> List[Any]:\n"
            '    """Simulate Redis ZADD, ZINCRBY, ZRANK, ZRANGE with (score, member) tie ordering."""\n'
            "    sc: Dict[str, float] = {}\n"
            "    sl: List[Tuple[float, str]] = []\n"
            "    def upsert(m: str, val: float) -> None:\n"
            "        if m in sc:\n"
            "            idx = bisect_left(sl, (sc[m], m))\n"
            "            sl.pop(idx)\n"
            "        sc[m] = val; insort(sl, (val, m))\n"
            "    out: List[Any] = []\n"
            "    for op in ops:\n"
            "        k = op[0]\n"
            "        if k == 'ZADD': upsert(str(op[1]), float(op[2]))\n"
            "        elif k == 'ZINCRBY':\n"
            "            m = str(op[1]); upsert(m, sc.get(m, 0.0) + float(op[2]))\n"
            "        elif k == 'ZRANK':\n"
            "            m = str(op[1])\n"
            "            out.append(bisect_left(sl, (sc[m], m)) if m in sc else None)\n"
            "        elif k == 'ZRANGE':\n"
            "            n = len(sl)\n"
            "            if n == 0: out.append([]); continue\n"
            "            s, e = int(op[1]), int(op[2])\n"
            "            if s < 0: s = max(0, n + s)\n"
            "            if e < 0: e = n + e\n"
            "            e = min(e, n - 1)\n"
            "            out.append([m for _, m in sl[s:e + 1]] if s <= e else [])\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_crdt_lseq_fractional_id",
        "distributed_systems",
        "medium",
        "Collaborative Text Editor Fractional Indexing (`Logoot / Fractional Strings`) Allocator",
        "Generate strictly ordered lexicographical string position keys between any `left: str` and `right: str` (`left < mid < right`) for collaborative CRDT text/list reordering without renumbering existing items, verifying strict monotonic ordering across arbitrary interleaved midpoint insertions!",
        "alloc_fractional_order_key",
        "O(|key|) base-26 midpoint string interpolation",
        ["distributed-systems", "crdt", "fractional-indexing", "collaborative-editing"],
        [
            "k1 = alloc_fractional_order_key('a', 'z'); k2 = alloc_fractional_order_key('a', k1); k3 = alloc_fractional_order_key(k1, 'z'); assert 'a' < k2 < k1 < k3 < 'z'",
            "k = alloc_fractional_order_key('ab', 'ac'); assert 'ab' < k < 'ac'",
            "k = alloc_fractional_order_key('', 'b'); assert '' < k < 'b'",
            "k = alloc_fractional_order_key('a', ''); assert 'a' < k",
            "cur = 'z'\nfor _ in range(15):\n    nxt = alloc_fractional_order_key('a', cur)\n    assert 'a' < nxt < cur\n    cur = nxt",
        ],
        (
            "1. Map `'a'..'z'` to `0..25` (treating missing `left` chars as `0` and missing `right` / empty `right` sentinel as `26` at end!).\n"
            "2. Arbitrary-precision base-26 midpoint invariant: walk digit-by-digit until finding first position where `r_digit - l_digit >= 2` (picking midpoint `(l + r) // 2`), OR append `'m'` (`12`) / extend after `left` while `r_digit - l_digit <= 1`, guaranteeing strict `left < mid < right` at ANY interleaving depth!\n"
            "3. Handle open bounds (`left == ''` or `right == ''`).\n"
            "4. Complexity: O(max(|left|, |right|)) time and space."
        ),
        (
            "def alloc_fractional_order_key(left: str, right: str) -> str:\n"
            '    """Allocate a string key strictly between left and right (empty string = open bound)."""\n'
            "    A = ord('a')\n"
            "    if right and left >= right:\n"
            "        raise ValueError('require left < right')\n"
            "    if not right:\n"
            "        if not left: return 'm'\n"
            "        last = ord(left[-1]) - A\n"
            "        if last < 25: return left[:-1] + chr(A + (last + 26) // 2)\n"
            "        return left + 'm'\n"
            "    out = []; i = 0\n"
            "    while True:\n"
            "        l_d = (ord(left[i]) - A) if i < len(left) else 0\n"
            "        r_d = (ord(right[i]) - A) if i < len(right) else 26\n"
            "        if l_d == r_d:\n"
            "            out.append(chr(A + l_d)); i += 1; continue\n"
            "        if r_d - l_d > 1:\n"
            "            out.append(chr(A + (l_d + r_d) // 2)); break\n"
            "        out.append(chr(A + l_d)); i += 1\n"
            "        while True:\n"
            "            ld2 = (ord(left[i]) - A) if i < len(left) else 0\n"
            "            if ld2 < 25:\n"
            "                out.append(chr(A + (ld2 + 26) // 2)); return ''.join(out)\n"
            "            out.append('z'); i += 1\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_vdom_diff_lcs_patches",
        "frontend_engineering",
        "medium",
        "Keyed Virtual DOM Children Diff Engine (`KEEP`, `MOVE`, `INSERT`, `REMOVE`)",
        "Compute the minimal DOM mutation patch sequence transforming keyed children `old_keys: list[str]` into `new_keys: list[str]`, keeping Longest Increasing Subsequence anchor nodes anchored in-place (zero redundant DOM moves!) and emitting `('REMOVE', k)`, `('INSERT', k, idx)`, `('MOVE', k, idx)`!",
        "diff_keyed_vdom_children",
        "O(N log N) LIS anchor + patch ops",
        ["frontend", "vdom", "reconciliation", "lis"],
        [
            "patches = diff_keyed_vdom_children(['a', 'b', 'c', 'd'], ['c', 'a', 'b', 'e']); assert ('REMOVE', 'd') in patches and ('INSERT', 'e', 3) in patches and ('MOVE', 'c', 0) in patches and not any(p[0] == 'MOVE' and p[1] in ('a', 'b') for p in patches)",
            "assert diff_keyed_vdom_children(['a', 'b'], ['a', 'b']) == []",
            "assert diff_keyed_vdom_children([], ['x', 'y']) == [('INSERT', 'x', 0), ('INSERT', 'y', 1)]",
            "assert diff_keyed_vdom_children(['x', 'y'], []) == [('REMOVE', 'x'), ('REMOVE', 'y')]",
            "patches = diff_keyed_vdom_children(['a', 'b', 'c'], ['c', 'b', 'a']); assert len([p for p in patches if p[0] == 'MOVE']) == 2",
        ],
        (
            "1. Map `old_index[key]` and drop keys absent from `new_keys` via `'REMOVE'` patches.\n"
            "2. LIS zero-move anchor invariant: compute Longest Increasing Subsequence of `old_index` values among surviving nodes in `new_keys` order; nodes in the LIS stay completely untouched in the DOM while non-LIS survivors receive `'MOVE'` and brand-new keys receive `'INSERT'`!\n"
            "3. Verify identical lists yield zero patches `[]`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def diff_keyed_vdom_children(\n"
            "    old_keys: List[str], new_keys: List[str]\n"
            ") -> List[Tuple[Any, ...]]:\n"
            '    """Emit minimal keyed VDOM patches keeping LIS anchored without moves."""\n'
            "    old_pos: Dict[str, int] = {k: i for i, k in enumerate(old_keys)}\n"
            "    new_set: Set[str] = set(new_keys)\n"
            "    patches: List[Tuple[Any, ...]] = [('REMOVE', k) for k in old_keys if k not in new_set]\n"
            "    surv_idx: List[Tuple[int, int]] = [(i, old_pos[k]) for i, k in enumerate(new_keys) if k in old_pos]\n"
            "    tails: List[int] = []; tidx: List[int] = []; par = [-1] * len(surv_idx)\n"
            "    for i, (_, oid) in enumerate(surv_idx):\n"
            "        p = bisect_left(tails, oid)\n"
            "        if p > 0: par[i] = tidx[p - 1]\n"
            "        if p == len(tails): tails.append(oid); tidx.append(i)\n"
            "        else: tails[p] = oid; tidx[p] = i\n"
            "    anchors: Set[int] = set()\n"
            "    cur = tidx[-1] if tidx else -1\n"
            "    while cur != -1:\n"
            "        anchors.add(surv_idx[cur][0]); cur = par[cur]\n"
            "    for ni, k in enumerate(new_keys):\n"
            "        if k not in old_pos: patches.append(('INSERT', k, ni))\n"
            "        elif ni not in anchors: patches.append(('MOVE', k, ni))\n"
            "    return patches\n"
        ),
    ),
    _mk_mss(
        "w3_mss_react_signal_toposort",
        "frontend_engineering",
        "medium",
        "Glitch-Free Reactive Computed Signal Graph (`Signals / MobX / Solid` Topological Evaluator)",
        "Simulate a reactive signal DAG (`sources`, `computed_deps`, `updates: list[tuple[sig, val]]`) updating ONLY downstream affected nodes in topological order (`Kahn`) so diamond graphs (`A -> B, C -> D`) evaluate `D` EXACTLY ONCE per batch update (zero glitches!), returning `(eval_counts, final_values)`!",
        "run_glitch_free_signals",
        "O(dirty_subgraph) Kahn topological propagation",
        ["frontend", "reactive-signals", "glitch-free", "dag"],
        [
            "cnt, vals = run_glitch_free_signals({'a': 1}, {'b': ('+', 'a', 1), 'c': ('*', 'a', 2), 'd': ('+', 'b', 'c')}, [('a', 10)]); assert vals == {'a': 10, 'b': 11, 'c': 20, 'd': 31} and cnt == {'b': 1, 'c': 1, 'd': 1}",
            "cnt, vals = run_glitch_free_signals({'x': 5}, {'y': ('+', 'x', 0)}, [('x', 5)]); assert cnt == {'y': 0} and vals['y'] == 5",
            "assert run_glitch_free_signals({}, {}, []) == ({}, {})",
            "cnt, vals = run_glitch_free_signals({'a': 2}, {'b': ('*', 'a', 3)}, [('a', 4), ('a', 5)]); assert vals['b'] == 15 and cnt['b'] == 2",
            "cnt, vals = run_glitch_free_signals({'a': 1, 'u': 9}, {'b': ('+', 'a', 1), 'v': ('+', 'u', 1)}, [('a', 2)]); assert cnt == {'b': 1, 'v': 0}",
        ],
        (
            "1. Compute initial values cleanly without counting update re-evaluations.\n"
            "2. Diamond topological batching invariant: on each source mutation, walk downstream dependents via BFS to identify the `dirty` subgraph, count dirty in-degrees inside `dirty`, and propagate via Kahn queue — evaluating `D` strictly AFTER BOTH `B` and `C` settle, eliminating transient inconsistent diamond glitches!\n"
            "3. Skip propagation completely if incoming source value equals current value.\n"
            "4. Complexity: O(|dirty| + |edges|) per changed write."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Any, Deque, Dict, List, Set, Tuple\n\n\n"
            "def run_glitch_free_signals(\n"
            "    sources: Dict[str, int],\n"
            "    computed: Dict[str, Tuple[str, str, Any]],\n"
            "    updates: List[Tuple[str, int]],\n"
            ") -> Tuple[Dict[str, int], Dict[str, int]]:\n"
            '    """Evaluate diamond reactive signal DAG glitch-free via dirty topological sort."""\n'
            "    if not sources and not computed:\n"
            "        return {}, {}\n"
            "    vals: Dict[str, int] = dict(sources)\n"
            "    children: Dict[str, List[str]] = defaultdict(list)\n"
            "    for node, (_, a, b) in computed.items():\n"
            "        children[a].append(node)\n"
            "        if isinstance(b, str): children[b].append(node)\n"
            "    def eval_node(n: str) -> int:\n"
            "        op, a, b = computed[n]\n"
            "        va = vals[a]; vb = vals[b] if isinstance(b, str) else int(b)\n"
            "        return va + vb if op == '+' else va * vb\n"
            "    indeg_all: Dict[str, int] = {n: (1 + (1 if isinstance(b, str) and b != a else 0)) for n, (_, a, b) in computed.items()}\n"
            "    q0: Deque[str] = deque([n for n, (_, a, b) in computed.items() if a in sources and (not isinstance(b, str) or b in sources)])\n"
            "    seen_init = set()\n"
            "    while len(seen_init) < len(computed):\n"
            "        for n in computed:\n"
            "            _, a, b = computed[n]\n"
            "            if n not in seen_init and a in vals and (not isinstance(b, str) or b in vals):\n"
            "                vals[n] = eval_node(n); seen_init.add(n)\n"
            "    cnt: Dict[str, int] = {n: 0 for n in computed}\n"
            "    for src, nv in updates:\n"
            "        if vals.get(src) == nv: continue\n"
            "        vals[src] = nv\n"
            "        dirty: Set[str] = set()\n"
            "        bfs: Deque[str] = deque(children.get(src, []))\n"
            "        while bfs:\n"
            "            u = bfs.popleft()\n"
            "            if u not in dirty:\n"
            "                dirty.add(u)\n"
            "                for v in children.get(u, []): bfs.append(v)\n"
            "        indeg: Dict[str, int] = {u: 0 for u in dirty}\n"
            "        for u in dirty:\n"
            "            for v in children.get(u, []):\n"
            "                if v in dirty: indeg[v] += 1\n"
            "        kq: Deque[str] = deque([u for u, d in indeg.items() if d == 0])\n"
            "        while kq:\n"
            "            u = kq.popleft()\n"
            "            vals[u] = eval_node(u); cnt[u] += 1\n"
            "            for v in children.get(u, []):\n"
            "                if v in indeg:\n"
            "                    indeg[v] -= 1\n"
            "                    if indeg[v] == 0: kq.append(v)\n"
            "    return cnt, vals\n"
        ),
    ),
    _mk_mss(
        "w3_mss_virtual_scroll_viewport",
        "frontend_engineering",
        "easy",
        "Variable-Height Virtual List (`O(log N)` Prefix-Sum Scroll Window Calculator)",
        "Given variable item heights `heights: list[int]`, scroll offset `scroll_top: int`, viewport `view_h: int`, and `overscan: int`, compute cumulative offsets and binary-search exact visible item slice `(first_idx, last_idx_inclusive, top_spacer_px, bottom_spacer_px)` in `O(log N)`!",
        "compute_virtual_scroll_window",
        "O(N) prefix build / O(log N) binary-search slice",
        ["frontend", "virtual-scroll", "binary-search", "ui-perf"],
        [
            "assert compute_virtual_scroll_window([20, 40, 30, 50, 20], scroll_top=25, view_h=60, overscan=0) == (1, 2, 20, 70)",
            "assert compute_virtual_scroll_window([20, 40, 30, 50, 20], 25, 60, overscan=1) == (0, 3, 0, 20)",
            "assert compute_virtual_scroll_window([], 0, 100, 2) == (0, -1, 0, 0)",
            "assert compute_virtual_scroll_window([50, 50], 0, 200, 1) == (0, 1, 0, 0)",
            "assert compute_virtual_scroll_window([30, 30, 30], 90, 50, 0) == (2, 2, 60, 0)",
        ],
        (
            "1. Compute cumulative prefix bottoms `ends[i] = sum(heights[:i+1])`.\n"
            "2. Spacer invariant: binary-searching `bisect_right(ends, scroll_top)` locates the first partially visible item and `bisect_left(ends, scroll_top + view_h)` locates the last overlapping item; clamping `[first - overscan, last + overscan]` keeps `top_spacer + sum(rendered) + bottom_spacer == total_height` identically!\n"
            "3. Handle `scroll_top` beyond list end cleanly.\n"
            "4. Complexity: O(N) prefix build and O(log N) viewport slice."
        ),
        (
            "from bisect import bisect_left, bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def compute_virtual_scroll_window(\n"
            "    heights: List[int], scroll_top: int, view_h: int, overscan: int = 1\n"
            ") -> Tuple[int, int, int, int]:\n"
            '    """Compute O(log N) variable-height virtual scroll window and top/bottom spacers."""\n'
            "    n = len(heights)\n"
            "    if n == 0:\n"
            "        return 0, -1, 0, 0\n"
            "    ends: List[int] = []; acc = 0\n"
            "    for h in heights: acc += h; ends.append(acc)\n"
            "    first = min(n - 1, bisect_right(ends, max(0, scroll_top)))\n"
            "    last = min(n - 1, bisect_left(ends, max(0, scroll_top) + max(1, view_h)))\n"
            "    f_idx = max(0, first - max(0, overscan))\n"
            "    l_idx = min(n - 1, last + max(0, overscan))\n"
            "    top_px = ends[f_idx - 1] if f_idx > 0 else 0\n"
            "    bot_px = ends[-1] - ends[l_idx]\n"
            "    return f_idx, l_idx, top_px, bot_px\n"
        ),
    ),
    _mk_mss(
        "w3_mss_undo_redo_command_stack",
        "frontend_engineering",
        "easy",
        "Bounded Document Undo/Redo Stack with Branch Truncation & Transaction Merging",
        "Implement a bounded text/command editor history (`max_history`) supporting `('do', tag, new_text)` (coalescing consecutive edits sharing identical non-empty `tag`!), `('undo',)`, and `('redo',)` clearing `redo` branch on fresh `'do'`, returning `(final_text, history_len)`!",
        "run_undo_redo_editor",
        "O(1) stack push/coalesce and O(max_history) space",
        ["frontend", "undo-redo", "command-pattern", "editor"],
        [
            "assert run_undo_redo_editor(5, [('do', 'type', 'a'), ('do', 'type', 'ab'), ('do', '', 'ab!'), ('undo',), ('undo',), ('redo',)]) == ('ab', 1)",
            "assert run_undo_redo_editor(5, [('do', '', 'x'), ('undo',), ('do', '', 'y'), ('redo',)]) == ('y', 1)",
            "assert run_undo_redo_editor(2, [('do', '', '1'), ('do', '', '2'), ('do', '', '3'), ('undo',), ('undo',)]) == ('1', 0)",
            "assert run_undo_redo_editor(3, [('undo',), ('redo',)]) == ('', 0)",
            "assert run_undo_redo_editor(2, [('do', 'a', '1'), ('do', 'b', '2'), ('do', 'c', '3'), ('undo',), ('undo',)]) == ('1', 0)",
        ],
        (
            "1. Store undo frames `(state_text, coalesce_tag)` starting at `[('', '')]` and `redo_stack = []`.\n"
            "2. Coalesce & branch-clear invariant: a new `'do'` clears `redo_stack`; if `tag` is non-empty and matches `undo_stack[-1][1]`, replace the top frame's text in place (coalescing rapid keystrokes into one undo word!) while enforcing `len(undo_stack) <= max_history + 1`!\n"
            "3. Guard empty undo/redo stacks cleanly.\n"
            "4. Complexity: O(1) per edit."
        ),
        (
            "from collections import deque\n"
            "from typing import Any, Deque, List, Tuple\n\n\n"
            "def run_undo_redo_editor(\n"
            "    max_history: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[str, int]:\n"
            '    """Simulate bounded editor undo/redo stack with tag coalescing."""\n'
            "    undo: Deque[Tuple[str, str]] = deque([('', '')], maxlen=max(1, max_history) + 1)\n"
            "    redo: List[Tuple[str, str]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'do':\n"
            "            tag, txt = str(op[1]), str(op[2])\n"
            "            redo.clear()\n"
            "            if tag and len(undo) > 1 and undo[-1][1] == tag:\n"
            "                undo[-1] = (txt, tag)\n"
            "            else:\n"
            "                undo.append((txt, tag))\n"
            "        elif op[0] == 'undo':\n"
            "            if len(undo) > 1: redo.append(undo.pop())\n"
            "        elif op[0] == 'redo':\n"
            "            if redo: undo.append(redo.pop())\n"
            "    return undo[-1][0], len(undo) - 1\n"
        ),
    ),
    _mk_mss(
        "w3_mss_html_xss_tag_sanitizer",
        "security_defensive",
        "medium",
        "Allowlist HTML Sanitizer (`html.parser`) Stripping Scripts, Event Handlers & `javascript:` URIs",
        "Parse untrusted HTML fragments with `html.parser.HTMLParser`: permit ONLY `<b>`, `<i>`, `<code>`, `<p>`, `<a href=...>` (escaped!), strip `<script>`/`<style>` including inner text, drop `on*` event attributes, and strip `href` unless scheme is strictly `http://` or `https://`!",
        "sanitize_html_strict",
        "O(|html|) single-pass HTMLParser whitelist",
        ["security", "xss", "html-sanitizer", "frontend"],
        [
            "assert sanitize_html_strict('<p>Hi <b>x</b><script>alert(1)</script></p>') == '<p>Hi <b>x</b></p>'",
            "assert sanitize_html_strict('<a href=\"javascript:alert(1)\" onclick=\"steal()\">click</a>') == '<a>click</a>'",
            "assert sanitize_html_strict('<a href=\"https://example.com?a=1&b=2\">ok</a>') == '<a href=\"https://example.com?a=1&amp;b=2\">ok</a>'",
            "assert sanitize_html_strict('<img src=x onerror=alert(1)>') == ''",
            "assert sanitize_html_strict('') == ''",
        ],
        (
            "1. Subclass `html.parser.HTMLParser(convert_charrefs=True)` tracking skipped raw-content tag depth (`<script>`, `<style>`).\n"
            "2. Default-deny allowlist invariant: ONLY emit tags in `{'b', 'i', 'code', 'p', 'a'}` and ONLY emit `<a href>` when lowercased stripped URL begins strictly with `'http://'` or `'https://'`, HTML-escaping ALL attribute values and text nodes via `html.escape(..., quote=True)`!\n"
            "3. Suppress inner text inside `<script>` / `<style>` completely.\n"
            "4. Complexity: O(|html|) single-pass parse."
        ),
        (
            "import html\n"
            "from html.parser import HTMLParser\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sanitize_html_strict(raw_html: str) -> str:\n"
            '    """Sanitize untrusted HTML via strict tag/attribute allowlist and URI guard."""\n'
            "    if not raw_html:\n"
            "        return ''\n"
            "    ALLOWED = {'b', 'i', 'code', 'p', 'a'}\n"
            "    DROP_BODY = {'script', 'style'}\n"
            "    out: List[str] = []\n"
            "    class Clean(HTMLParser):\n"
            "        def __init__(self) -> None:\n"
            "            super().__init__(convert_charrefs=True)\n"
            "            self.skip = 0\n"
            "        def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in DROP_BODY: self.skip += 1; return\n"
            "            if self.skip or t not in ALLOWED: return\n"
            "            if t == 'a':\n"
            "                href = next((v for k, v in attrs if k.lower() == 'href' and v), None)\n"
            "                if href and href.strip().lower().startswith(('http://', 'https://')):\n"
            "                    out.append(f'<a href=\"{html.escape(href.strip(), quote=True)}\">'); return\n"
            "            out.append(f'<{t}>')\n"
            "        def handle_endtag(self, tag: str) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in DROP_BODY: self.skip = max(0, self.skip - 1); return\n"
            "            if not self.skip and t in ALLOWED: out.append(f'</{t}>')\n"
            "        def handle_data(self, data: str) -> None:\n"
            "            if not self.skip: out.append(html.escape(data, quote=False))\n"
            "    p = Clean(); p.feed(raw_html); p.close()\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_sast_command_injection_ast",
        "security_defensive",
        "medium",
        "Python AST SAST Linter Flagging `subprocess(..., shell=True)` & `yaml.load` Unsafe Sinks",
        "Walk Python source AST flagging `subprocess.run/Popen/call(..., shell=True)` (non-False literal `shell`), `os.system(...)`, `eval(...)`, `exec(...)`, and `yaml.load(...)` without `SafeLoader`, returning sorted `[(lineno, rule_id)]`!",
        "audit_python_sast_sinks",
        "O(|AST|) security sink call walker",
        ["security", "sast", "ast", "command-injection"],
        [
            "src = \"import subprocess, os\\nsubprocess.run(cmd, shell=True)\\nos.system('ls')\\nsubprocess.run(['ls'], shell=False)\"\nassert audit_python_sast_sinks(src) == [(2, 'SUBPROCESS_SHELL'), (3, 'OS_SYSTEM')]",
            "assert audit_python_sast_sinks(\"yaml.load(d)\") == [(1, 'UNSAFE_YAML')]",
            "assert audit_python_sast_sinks(\"yaml.safe_load(d)\") == []",
            "assert audit_python_sast_sinks(\"eval('1+1')\") == [(1, 'DANGEROUS_EVAL_EXEC')]",
            "assert audit_python_sast_sinks('') == []",
        ],
        (
            "1. Parse `ast.parse(source)` and inspect all `ast.Call` nodes.\n"
            "2. Keyword-and-attribute matching invariant: detect `subprocess.{run,Popen,call,check_output}` ONLY when `shell` keyword evaluates truthy/dynamic (ignoring safe `shell=False`), flag `yaml.load` unless `Loader=SafeLoader` is explicitly passed, and catch `os.system`, `eval`, `exec`!\n"
            "3. Sort findings by `(lineno, rule_id)`.\n"
            "4. Complexity: O(|AST|) time and O(|findings|) space."
        ),
        (
            "import ast\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_python_sast_sinks(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect shell=True subprocess, os.system, eval/exec, and unsafe yaml.load via AST."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for node in ast.walk(tree):\n"
            "        if not isinstance(node, ast.Call): continue\n"
            "        fn = node.func\n"
            "        if isinstance(fn, ast.Name) and fn.id in ('eval', 'exec'):\n"
            "            out.append((node.lineno, 'DANGEROUS_EVAL_EXEC'))\n"
            "        elif isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):\n"
            "            mod, attr = fn.value.id, fn.attr\n"
            "            if mod == 'os' and attr == 'system':\n"
            "                out.append((node.lineno, 'OS_SYSTEM'))\n"
            "            elif mod == 'subprocess' and attr in ('run', 'Popen', 'call', 'check_output', 'check_call'):\n"
            "                for kw in node.keywords:\n"
            "                    if kw.arg == 'shell' and not (isinstance(kw.value, ast.Constant) and kw.value.value is False):\n"
            "                        out.append((node.lineno, 'SUBPROCESS_SHELL')); break\n"
            "            elif mod == 'yaml' and attr == 'load':\n"
            "                has_safe = any(\n"
            "                    kw.arg == 'Loader' and isinstance(kw.value, (ast.Name, ast.Attribute))\n"
            "                    and ('SafeLoader' in ast.dump(kw.value))\n"
            "                    for kw in node.keywords\n"
            "                )\n"
            "                if not has_safe: out.append((node.lineno, 'UNSAFE_YAML'))\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_rbac_abac_policy_eval",
        "security_defensive",
        "easy",
        "AWS IAM-Style Explicit-Deny-Overrides Policy Evaluator (`Deny > Allow > Default-Deny`)",
        "Evaluate `(principal_attrs, action, resource)` against policy statements `[{'effect': 'Allow'|'Deny', 'actions': [...], 'resources': [...], 'cond_eq': {...}}]` supporting trailing `*` wildcards: Explicit `Deny` ALWAYS overrides `Allow`, and no matching `Allow` defaults to `False`!",
        "evaluate_iam_policy",
        "O(P * conditions) deny-first evaluation",
        ["security", "iam", "rbac", "policy-engine"],
        [
            "stmts = [{'effect':'Allow','actions':['s3:*'],'resources':['bucket/*'],'cond_eq':{'env':'prod'}}, {'effect':'Deny','actions':['s3:Delete*'],'resources':['*'],'cond_eq':{}}]; assert evaluate_iam_policy({'env':'prod'}, 's3:GetObject', 'bucket/a', stmts) is True and evaluate_iam_policy({'env':'prod'}, 's3:DeleteObject', 'bucket/a', stmts) is False",
            "stmts = [{'effect':'Allow','actions':['s3:*'],'resources':['*'],'cond_eq':{'mfa':True}}]; assert evaluate_iam_policy({'mfa': False}, 's3:Get', 'x', stmts) is False",
            "assert evaluate_iam_policy({}, 'read', 'x', []) is False",
            "stmts = [{'effect':'Allow','actions':['*'],'resources':['*'],'cond_eq':{}}]; assert evaluate_iam_policy({}, 'any', 'res', stmts) is True",
            "stmts = [{'effect':'Allow','actions':['db:read'],'resources':['prod/*'],'cond_eq':{}}]; assert evaluate_iam_policy({}, 'db:read', 'dev/1', stmts) is False",
        ],
        (
            "1. Match wildcard patterns (`*` or `prefix*`) safely in linear prefix checks without regex DoS.\n"
            "2. Explicit-Deny precedence invariant: evaluate ALL statements matching `(action, resource, cond_eq)`; if ANY matching statement has `effect == 'Deny'`, return `False` immediately regardless of `Allow` order; otherwise return `any(Allow matched)`!\n"
            "3. Fail closed when any required `cond_eq` key is missing or unequal.\n"
            "4. Complexity: O(|statements|) time and O(1) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def evaluate_iam_policy(\n"
            "    ctx: Dict[str, Any], action: str, resource: str, statements: List[Dict[str, Any]]\n"
            ") -> bool:\n"
            '    """Evaluate IAM statements enforcing Explicit Deny > Explicit Allow > Default Deny."""\n'
            "    def match_pat(pat: str, val: str) -> bool:\n"
            "        if pat == '*': return True\n"
            "        if pat.endswith('*'): return val.startswith(pat[:-1])\n"
            "        return pat == val\n"
            "    allowed = False\n"
            "    for st in statements:\n"
            "        if not any(match_pat(p, action) for p in st.get('actions', [])): continue\n"
            "        if not any(match_pat(p, resource) for p in st.get('resources', [])): continue\n"
            "        cond = st.get('cond_eq', {})\n"
            "        if not all(ctx.get(k) == v for k, v in cond.items()): continue\n"
            "        eff = st.get('effect')\n"
            "        if eff == 'Deny': return False\n"
            "        if eff == 'Allow': allowed = True\n"
            "    return allowed\n"
        ),
    ),
    _mk_mss(
        "w3_mss_secret_entropy_shannon_scan",
        "security_defensive",
        "medium",
        "Secret Scanner Combining Known Prefix Rules (`AKIA`, `ghp_`, `sk-`) + Shannon Entropy Threshold",
        "Scan config/source lines `lines: list[str]` for leaked secrets: detect provider prefixes (`AKIA[0-9A-Z]{16}`, `ghp_[A-Za-z0-9]{20,}`, `sk-[A-Za-z0-9]{20,}`, `-----BEGIN .*PRIVATE KEY-----`) AND high-entropy quoted token literals (`len >= 20, H >= 3.8` bits/char) skipping obvious placeholders (`EXAMPLE`, `xxxx`), returning `[(lineno, rule)]`!",
        "scan_lines_for_secrets",
        "O(chars) regex + Shannon entropy histogram",
        ["security", "secret-scanning", "shannon-entropy", "dlp"],
        [
            "lines = [\"AWS='AKIA\" + \"1234567890ABCDEF'\", \"PASS='aaaaaaaaaaaaaaaaaaaa'\", \"OK='hello world'\"]; assert scan_lines_for_secrets(lines) == [(1, 'AWS_KEY')]",
            "assert scan_lines_for_secrets([\"TOK='xK9pQ2mR7vL4nW8zB5jT3fY6'\"] ) == [(1, 'HIGH_ENTROPY')]",
            "assert scan_lines_for_secrets([\"KEY='EXAMPLE_PLACEHOLDER_TOKEN_1234'\"]) == []",
            "assert scan_lines_for_secrets([]) == []",
            "assert scan_lines_for_secrets(['-----BEGIN ' + 'RSA PRIVATE KEY-----']) == [(1, 'PRIVATE_KEY')]",
        ],
        (
            "1. Pre-check structured vendor signatures (`AWS_KEY`, `GITHUB_PAT`, `OPENAI_KEY`, `PRIVATE_KEY`).\n"
            "2. Shannon entropy signal invariant: compute `-sum p_i log2(p_i)` over quoted alphanumeric/base64 literals (`>= 20` chars) NOT already matched by a prefix or placeholder substring so repetitive dummy strings (`'aaaa...'`) trigger zero false positives while random high-entropy secrets (`>= 3.8` bits/char) are caught!\n"
            "3. Sort findings by `(lineno, rule)`.\n"
            "4. Complexity: O(total_chars) time and O(1) alphabet counts."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def scan_lines_for_secrets(lines: List[str]) -> List[Tuple[int, str]]:\n"
            '    """Detect vendor secret prefixes, PEM headers, and high-entropy token literals."""\n'
            "    def entropy(s: str) -> float:\n"
            "        n = len(s)\n"
            "        if n == 0: return 0.0\n"
            "        cnt = Counter(s)\n"
            "        return -sum((c / n) * math.log2(c / n) for c in cnt.values())\n"
            "    rules = [\n"
            "        ('PRIVATE_KEY', re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----')),\n"
            "        ('AWS_KEY', re.compile(r'\\bAKIA[0-9A-Z]{16}\\b')),\n"
            "        ('GITHUB_PAT', re.compile(r'\\bghp_[A-Za-z0-9]{20,}\\b')),\n"
            "        ('API_SK_KEY', re.compile(r'\\bsk-[A-Za-z0-9]{20,}\\b')),\n"
            "    ]\n"
            "    lit_re = re.compile(r\"['\\\"]([A-Za-z0-9+/=_-]{20,})['\\\"]\")\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    for idx, ln in enumerate(lines, 1):\n"
            "        hit = False\n"
            "        for name, rx in rules:\n"
            "            if rx.search(ln): out.append((idx, name)); hit = True; break\n"
            "        if hit: continue\n"
            "        for m in lit_re.finditer(ln):\n"
            "            val = m.group(1)\n"
            "            if 'EXAMPLE' in val.upper() or 'PLACEHOLDER' in val.upper(): continue\n"
            "            if entropy(val) >= 3.8: out.append((idx, 'HIGH_ENTROPY')); break\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_tls_sni_alpn_clienthello",
        "networking",
        "hard",
        "TLS ClientHello Binary Extension Parser Extracting `SNI` Hostname & `ALPN` List",
        "Parse TLS extension stream bytes (`uint16 type || uint16 len || body`) to extract extension `0x0000` (`server_name` list, `name_type=0x00` host_name) and extension `0x0010` (`ALPN` length-prefixed UTF-8 protocol names), returning `(sni_or_None, alpn_list)` cleanly guarding truncated lengths!",
        "parse_tls_client_hello_exts",
        "O(E) TLV extension byte walk",
        ["networking", "tls", "sni", "alpn"],
        [
            "import struct\nhost = b'api.example.com'\nsni_entry = struct.pack('>BH', 0, len(host)) + host\nsni_body = struct.pack('>H', len(sni_entry)) + sni_entry\nalpn_items = b'\\x02h2\\x08http/1.1'\nalpn_body = struct.pack('>H', len(alpn_items)) + alpn_items\npkt = struct.pack('>HH', 0, len(sni_body)) + sni_body + struct.pack('>HH', 16, len(alpn_body)) + alpn_body\nassert parse_tls_client_hello_exts(pkt) == ('api.example.com', ['h2', 'http/1.1'])",
            "assert parse_tls_client_hello_exts(b'') == (None, [])",
            "import struct; pkt = struct.pack('>HH', 99, 4) + b'\\x01\\x02\\x03\\x04'; assert parse_tls_client_hello_exts(pkt) == (None, [])",
            "ok = False\ntry:\n    parse_tls_client_hello_exts(b'\\x00\\x00\\x00\\x10\\x00')\nexcept ValueError:\n    ok = True\nassert ok",
            "import struct; alpn = struct.pack('>H', 3) + b'\\x02h2'; pkt = struct.pack('>HH', 16, len(alpn)) + alpn; assert parse_tls_client_hello_exts(pkt) == (None, ['h2'])",
        ],
        (
            "1. Walk TLV extensions `(ext_type, ext_len)` sequentially checking bounds `off + 4 + ext_len <= len(data)`.\n"
            "2. Length-consistency invariant: verify inner ServerNameList / ProtocolNameList lengths match their enclosing extension bounds exactly (`pos + item_len <= end`), preventing heartbleed-style over-read bugs on attacker-controlled lengths!\n"
            "3. Extract first `name_type == 0` SNI host and ordered ALPN protocol list.\n"
            "4. Complexity: O(|extensions|) byte parse."
        ),
        (
            "import struct\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def parse_tls_client_hello_exts(\n"
            "    ext_bytes: bytes\n"
            ") -> Tuple[Optional[str], List[str]]:\n"
            '    """Parse TLS ClientHello extension TLVs extracting SNI hostname and ALPN protocols."""\n'
            "    off = 0; n = len(ext_bytes)\n"
            "    sni: Optional[str] = None; alpn: List[str] = []\n"
            "    while off < n:\n"
            "        if off + 4 > n: raise ValueError('truncated extension header')\n"
            "        etype, elen = struct.unpack_from('>HH', ext_bytes, off); off += 4\n"
            "        if off + elen > n: raise ValueError('truncated extension body')\n"
            "        body = ext_bytes[off:off + elen]; off += elen\n"
            "        if etype == 0x0000 and len(body) >= 2:\n"
            "            lst_len = struct.unpack_from('>H', body, 0)[0]\n"
            "            if 2 + lst_len > len(body): raise ValueError('bad SNI list len')\n"
            "            p = 2; end = 2 + lst_len\n"
            "            while p + 3 <= end:\n"
            "                ntype, nlen = struct.unpack_from('>BH', body, p); p += 3\n"
            "                if p + nlen > end: raise ValueError('truncated SNI entry')\n"
            "                if ntype == 0 and sni is None: sni = body[p:p + nlen].decode('ascii')\n"
            "                p += nlen\n"
            "        elif etype == 0x0010 and len(body) >= 2:\n"
            "            lst_len = struct.unpack_from('>H', body, 0)[0]\n"
            "            if 2 + lst_len > len(body): raise ValueError('bad ALPN list len')\n"
            "            p = 2; end = 2 + lst_len\n"
            "            while p < end:\n"
            "                plen = body[p]; p += 1\n"
            "                if p + plen > end: raise ValueError('truncated ALPN entry')\n"
            "                alpn.append(body[p:p + plen].decode('utf-8'))\n"
            "                p += plen\n"
            "    return sni, alpn\n"
        ),
    ),
    _mk_mss(
        "w3_mss_consistent_ring_bounded_load",
        "distributed_systems",
        "medium",
        "Google Consistent Hashing with Bounded Loads (`(1 + eps) * avg_load` Spillover)",
        "Implement Mirrokni-Tardos Consistent Hashing with Bounded Loads (`cap_factor = 1.25`, `max_cap = ceil(cap_factor * total_keys / num_nodes)`) over sorted vnodes: walk clockwise from `hash(key)` skipping nodes at `load == max_cap` until finding the first under-loaded node, returning `{node: assigned_keys}`!",
        "assign_bounded_load_consistent_hash",
        "O(K * log V + K * N) bounded clockwise probe",
        ["distributed-systems", "consistent-hashing", "bounded-loads", "load-balancing"],
        [
            "res = assign_bounded_load_consistent_hash(['n1', 'n2', 'n3'], [f'k{i}' for i in range(12)], cap_factor=1.25); assert all(len(v) <= 5 for v in res.values()) and sum(len(v) for v in res.values()) == 12",
            "assert assign_bounded_load_consistent_hash([], ['k1']) == {}",
            "assert assign_bounded_load_consistent_hash(['n1'], ['a', 'b']) == {'n1': ['a', 'b']}",
            "res = assign_bounded_load_consistent_hash(['a', 'b'], [f'x{i}' for i in range(10)], 1.0); assert len(res['a']) == 5 and len(res['b']) == 5",
            "res = assign_bounded_load_consistent_hash(['n1', 'n2'], [], 1.25); assert res == {'n1': [], 'n2': []}",
        ],
        (
            "1. Map each physical node across `vnodes = 16` SHA-256 ring points sorted ascending.\n"
            "2. Hot-key cascading spillover invariant: setting `cap = ceil(cap_factor * len(keys) / len(nodes))` and walking clockwise past saturated nodes bounds worst-case node load to `<= cap` while preserving O(1/N) key movement on node churn!\n"
            "3. Ensure every physical node appears in output dict even with `[]` keys.\n"
            "4. Complexity: O(N * V log(NV) + K * N) time."
        ),
        (
            "from bisect import bisect_left\n"
            "import hashlib\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def assign_bounded_load_consistent_hash(\n"
            "    nodes: List[str], keys: List[str], cap_factor: float = 1.25\n"
            ") -> Dict[str, List[str]]:\n"
            '    """Assign keys via Google Consistent Hashing with Bounded Loads."""\n'
            "    if not nodes:\n"
            "        return {}\n"
            "    out: Dict[str, List[str]] = {n: [] for n in nodes}\n"
            "    if not keys:\n"
            "        return out\n"
            "    def h32(s: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest()[:8], 'big')\n"
            "    ring: List[Tuple[int, str]] = sorted((h32(f'{n}#{v}'), n) for n in nodes for v in range(16))\n"
            "    pts = [p for p, _ in ring]\n"
            "    cap = max(1, math.ceil(cap_factor * len(keys) / len(nodes)))\n"
            "    m = len(ring)\n"
            "    for k in keys:\n"
            "        idx = bisect_left(pts, h32(k)) % m\n"
            "        seen = set(); chosen = ring[idx][1]\n"
            "        for step in range(m):\n"
            "            cand = ring[(idx + step) % m][1]\n"
            "            if cand in seen: continue\n"
            "            seen.add(cand)\n"
            "            if len(out[cand]) < cap: chosen = cand; break\n"
            "            if len(seen) == len(nodes): break\n"
            "        out[chosen].append(k)\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_raft_log_conflict_fast_backup",
        "distributed_systems",
        "hard",
        "Raft Section 5.3 Term-Jump Fast Log Conflict Resolution (`ConflictTerm` + `ConflictIndex`)",
        "Implement Raft's fast log conflict resolution optimization between leader log `[(term, cmd)]` and lagging follower log: given `next_index` and follower rejection `(conflict_term, conflict_index)`, jump `next_index` backward by entire conflicting terms in ONE RPC round (`last_idx_of_term + 1` or `conflict_index`) and replicate suffix!",
        "raft_fast_backup_replicate",
        "O(L) single-step term-skipping reconciliation",
        ["distributed-systems", "raft", "consensus", "log-replication"],
        [
            "nxt, synced = raft_fast_backup_replicate([(1,'a'),(4,'b'),(4,'c')], [(1,'a'),(2,'x'),(2,'y'),(2,'z')], next_idx=3); assert nxt == 1 and synced == [(1,'a'),(4,'b'),(4,'c')]",
            "nxt, synced = raft_fast_backup_replicate([(1,'a'),(2,'b'),(3,'c')], [(1,'a'),(2,'b')], 2); assert nxt == 2 and synced == [(1,'a'),(2,'b'),(3,'c')]",
            "nxt, synced = raft_fast_backup_replicate([(1,'a')], [(1,'a'),(9,'z')], 1); assert nxt == 1 and synced == [(1,'a')]",
            "assert raft_fast_backup_replicate([], [(1,'a')], 0) == (0, [])",
            "nxt, synced = raft_fast_backup_replicate([(2,'a'),(2,'b')], [(1,'z')], 1); assert nxt == 0 and synced == [(2,'a'),(2,'b')]",
        ],
        (
            "1. Locate the conflicting entry at `prev_idx = min(next_idx - 1, len(follower) - 1)` when logs diverge at `(prev_idx, leader_prev_term)`.\n"
            "2. Term-skip optimization invariant: follower reports `conflict_term` and its FIRST `conflict_index` of that term (or `len(follower)` if too short); if leader ALSO possesses `conflict_term`, jump `next_idx` to `last_index_of(conflict_term) + 1`, otherwise skip straight to `conflict_index` — avoiding `O(N)` one-entry-per-RTT AppendEntries stalls!\n"
            "3. Sync suffix `leader[new_next_idx:]` cleanly onto follower.\n"
            "4. Complexity: O(|log|) time and O(|log|) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def raft_fast_backup_replicate(\n"
            "    leader_log: List[Tuple[int, Any]],\n"
            "    follower_log: List[Tuple[int, Any]],\n"
            "    next_idx: int,\n"
            ") -> Tuple[int, List[Tuple[int, Any]]]:\n"
            '    """Reconcile Raft follower log in one step via conflictTerm/conflictIndex optimization."""\n'
            "    if not leader_log:\n"
            "        return 0, []\n"
            "    prev = next_idx - 1\n"
            "    new_nxt = next_idx\n"
            "    if prev >= len(follower_log):\n"
            "        new_nxt = len(follower_log)\n"
            "    elif prev >= 0 and prev < len(leader_log) and follower_log[prev][0] != leader_log[prev][0]:\n"
            "        cterm = follower_log[prev][0]\n"
            "        cidx = prev\n"
            "        while cidx > 0 and follower_log[cidx - 1][0] == cterm:\n"
            "            cidx -= 1\n"
            "        l_last = -1\n"
            "        for i in range(len(leader_log) - 1, -1, -1):\n"
            "            if leader_log[i][0] == cterm: l_last = i; break\n"
            "        new_nxt = (l_last + 1) if l_last != -1 else cidx\n"
            "    while new_nxt > 0 and (new_nxt - 1 >= len(follower_log) or follower_log[new_nxt - 1][0] != leader_log[new_nxt - 1][0]):\n"
            "        new_nxt -= 1\n"
            "    synced = follower_log[:new_nxt] + leader_log[new_nxt:]\n"
            "    return new_nxt, synced\n"
        ),
    ),
    _mk_mss(
        "w3_mss_cli_getopt_long_parser",
        "cli_automation",
        "easy",
        "POSIX `getopt` / GNU Long-Flag (`--out=val`, `-vvv`, `--` Stop) CLI Tokenizer",
        "Parse raw `argv: list[str]` against `bool_flags` (`'-v'`, `'--verbose'`) and `val_flags` (`'-o'`, `'--output'`): handle attached `-oval`, `--key=val`, clustered booleans `-abc`, `--` literal positional stop, and reject missing values or unknown flags with `ValueError`!",
        "parse_posix_gnu_cli",
        "O(len(argv)) single-pass CLI flag parser",
        ["cli", "argv-parser", "posix", "getopt"],
        [
            "flags, pos = parse_posix_gnu_cli(['-vv', '--out=a.txt', '-o', 'b.txt', '--', '--not-flag', 'x'], {'v', 'verbose'}, {'o', 'out'}); assert flags['v'] == 2 and flags['o'] == 'b.txt' and flags['out'] == 'a.txt' and pos == ['--not-flag', 'x']",
            "assert parse_posix_gnu_cli([], set(), set()) == ({}, [])",
            "ok = False\ntry:\n    parse_posix_gnu_cli(['--out'], set(), {'out'})\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    parse_posix_gnu_cli(['--unknown'], set(), set())\nexcept ValueError:\n    ok = True\nassert ok",
            "flags, pos = parse_posix_gnu_cli(['-obad'], set(), {'o'}); assert flags['o'] == 'bad'",
        ],
        (
            "1. Iterate `argv` with index pointer checking exact `--` sentinel first to collect remaining tokens literally.\n"
            "2. Clustered short-option & attached value invariant: on `-xyz`, count boolean flags sequentially (`flags[ch] += 1`) until encountering a value-option `ch in val_flags` which consumes either the remaining suffix `arg[j+1:]` OR `argv[i+1]` cleanly!\n"
            "3. Handle `--flag=val` and `--flag val` identically.\n"
            "4. Complexity: O(total_chars) time and space."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def parse_posix_gnu_cli(\n"
            "    argv: List[str], bool_flags: Set[str], val_flags: Set[str]\n"
            ") -> Tuple[Dict[str, Any], List[str]]:\n"
            '    """Parse POSIX/GNU short clusters, --key=val, -- stop sentinel, and positional args."""\n'
            "    flags: Dict[str, Any] = {}; pos: List[str] = []\n"
            "    i = 0; n = len(argv); literal = False\n"
            "    while i < n:\n"
            "        a = argv[i]\n"
            "        if literal:\n"
            "            pos.append(a); i += 1; continue\n"
            "        if a == '--':\n"
            "            literal = True; i += 1; continue\n"
            "        if a.startswith('--'):\n"
            "            if '=' in a: name, val = a[2:].split('=', 1); has_eq = True\n"
            "            else: name, val = a[2:], ''; has_eq = False\n"
            "            if name in bool_flags and not has_eq:\n"
            "                flags[name] = flags.get(name, 0) + 1; i += 1\n"
            "            elif name in val_flags:\n"
            "                if not has_eq:\n"
            "                    if i + 1 >= n: raise ValueError(f'missing value for --{name}')\n"
            "                    i += 1; val = argv[i]\n"
            "                flags[name] = val; i += 1\n"
            "            else:\n"
            "                raise ValueError(f'unknown flag --{name}')\n"
            "        elif a.startswith('-') and len(a) > 1:\n"
            "            j = 1\n"
            "            while j < len(a):\n"
            "                ch = a[j]\n"
            "                if ch in bool_flags:\n"
            "                    flags[ch] = flags.get(ch, 0) + 1; j += 1\n"
            "                elif ch in val_flags:\n"
            "                    if j + 1 < len(a):\n"
            "                        flags[ch] = a[j + 1:]\n"
            "                    else:\n"
            "                        if i + 1 >= n: raise ValueError(f'missing value for -{ch}')\n"
            "                        i += 1; flags[ch] = argv[i]\n"
            "                    break\n"
            "                else:\n"
            "                    raise ValueError(f'unknown flag -{ch}')\n"
            "            i += 1\n"
            "        else:\n"
            "            pos.append(a); i += 1\n"
            "    return flags, pos\n"
        ),
    ),
    _mk_mss(
        "w3_mss_git_ignore_glob_matcher",
        "cli_automation",
        "medium",
        "`.gitignore` Negation (`!keep.log`), `**` Double-Star & Directory Pattern Matcher",
        "Evaluate ordered `.gitignore` rules (`patterns: list[str]`, POSIX paths) against candidate file `path: str`: support `#` comments, `!` negation re-inclusion, leading `/` root anchoring, `**` cross-directory wildcard, and trailing `/` directory markers, returning `is_ignored_bool`!",
        "match_gitignore_rules",
        "O(R * P) ordered last-match rule sweep",
        ["cli", "gitignore", "glob-matching", "regex"],
        [
            "rules = ['*.log', '!important.log', 'build/', '**/secret/*.key']; assert match_gitignore_rules(rules, 'app.log') is True and match_gitignore_rules(rules, 'important.log') is False and match_gitignore_rules(rules, 'build/out.o') is True and match_gitignore_rules(rules, 'a/b/secret/k.key') is True",
            "assert match_gitignore_rules(['/root_only.txt'], 'sub/root_only.txt') is False and match_gitignore_rules(['/root_only.txt'], 'root_only.txt') is True",
            "assert match_gitignore_rules(['# *.py', ''], 'main.py') is False",
            "assert match_gitignore_rules(['*.tmp'], 'src/cache.tmp') is True",
            "assert match_gitignore_rules(['docs/*.md'], 'docs/a/b.md') is False",
        ],
        (
            "1. Compile each non-empty, non-`#` rule tracking `negated = line.startswith('!')` and `anchored = '/' in pattern_without_trailing_slash`.\n"
            "2. Last-matching-rule precedence invariant: evaluate ALL rules in sequence so `!important.log` un-ignores an earlier `*.log` match, compiling `*` to `[^/]*`, `**/` to `(?:.+/)?`, and trailing `/` to match any path inside that directory subtree!\n"
            "3. Match unanchored patterns against basename when containing no internal `/`, else full relative path.\n"
            "4. Complexity: O(|rules| * |path|) compiled pattern checks."
        ),
        (
            "import re\n"
            "from typing import List\n\n\n"
            "def match_gitignore_rules(patterns: List[str], path: str) -> bool:\n"
            '    """Evaluate ordered .gitignore rules including ! negation, / anchors, and **."""\n'
            "    rel = path.lstrip('/')\n"
            "    base = rel.rsplit('/', 1)[-1]\n"
            "    ignored = False\n"
            "    for raw in patterns:\n"
            "        ln = raw.strip()\n"
            "        if not ln or ln.startswith('#'): continue\n"
            "        neg = ln.startswith('!')\n"
            "        if neg: ln = ln[1:]\n"
            "        dir_only = ln.endswith('/')\n"
            "        if dir_only: ln = ln[:-1]\n"
            "        anchored = ln.startswith('/') or '/' in ln\n"
            "        pat = ln.lstrip('/')\n"
            "        rx_parts: List[str] = []; i = 0\n"
            "        while i < len(pat):\n"
            "            if pat[i:i + 3] == '**/': rx_parts.append('(?:.+/)?'); i += 3\n"
            "            elif pat[i:i + 2] == '**': rx_parts.append('.*'); i += 2\n"
            "            elif pat[i] == '*': rx_parts.append('[^/]*'); i += 1\n"
            "            elif pat[i] == '?': rx_parts.append('[^/]'); i += 1\n"
            "            else: rx_parts.append(re.escape(pat[i])); i += 1\n"
            "        body = ''.join(rx_parts)\n"
            "        if dir_only:\n"
            "            rx = re.compile(('^' if anchored else '(?:^|.*/)') + body + '/.+')\n"
            "            hit = bool(rx.match(rel))\n"
            "        elif anchored:\n"
            "            hit = bool(re.fullmatch(body, rel))\n"
            "        else:\n"
            "            hit = bool(re.fullmatch(body, base))\n"
            "        if hit: ignored = not neg\n"
            "    return ignored\n"
        ),
    ),
    _mk_mss(
        "w3_mss_makefile_dag_dirty_rebuild",
        "cli_automation",
        "medium",
        "Incremental Build Graph (`Make / Ninja` Timestamp Dirty Propagation & Toposort)",
        "Given build rules `{target: (deps_list, rule_cost)}`, current file mtimes `mtime: dict[node, int]` (missing = needs build), and `goal`, propagate dirty flags bottom-up from stale sources (`mtime[dep] > mtime[target]` or missing target!) returning `(ordered_rebuild_targets, total_build_cost)`!",
        "plan_incremental_rebuild",
        "O(V + E) postorder dirty DFS propagation",
        ["cli", "build-system", "incremental-build", "dag"],
        [
            "rules = {'app': (['main.o', 'util.o'], 5), 'main.o': (['main.c', 'defs.h'], 3), 'util.o': (['util.c'], 2)}; mt = {'app': 10, 'main.o': 8, 'util.o': 9, 'main.c': 5, 'defs.h': 12, 'util.c': 1}; ord_b, cost = plan_incremental_rebuild(rules, mt, 'app'); assert ord_b == ['main.o', 'app'] and cost == 8",
            "rules = {'a': (['b'], 4)}; mt = {'a': 10, 'b': 5}; assert plan_incremental_rebuild(rules, mt, 'a') == ([], 0)",
            "rules = {'a': (['b'], 4), 'b': ([], 3)}; assert plan_incremental_rebuild(rules, {}, 'a') == (['b', 'a'], 7)",
            "assert plan_incremental_rebuild({}, {'x': 1}, 'x') == ([], 0)",
            "rules = {'a': (['b'], 1), 'b': (['a'], 1)}; ok = False\ntry:\n    plan_incremental_rebuild(rules, {}, 'a')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Traverse dependency subgraph from `goal` using 3-color cycle detection (`0=unvisited, 1=visiting, 2=done`).\n"
            "2. Transitive staleness invariant: target `t` MUST rebuild iff `t not in mtime` OR any dependency `d` rebuilt (`dirty[d]`) OR `mtime[d] > mtime[t]`, emitting postorder dependencies strictly before `t` while leaving clean sibling subtrees (`util.o`) untouched!\n"
            "3. Raise `ValueError` on cyclic build dependencies.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def plan_incremental_rebuild(\n"
            "    rules: Dict[str, Tuple[List[str], int]], mtime: Dict[str, int], goal: str\n"
            ") -> Tuple[List[str], int]:\n"
            '    """Plan minimal topological rebuild list for target goal from file mtimes."""\n'
            "    state: Dict[str, int] = {}; dirty: Dict[str, bool] = {}\n"
            "    order: List[str] = []; cost = 0\n"
            "    def dfs(u: str) -> bool:\n"
            "        nonlocal cost\n"
            "        st = state.get(u, 0)\n"
            "        if st == 1: raise ValueError(f'cycle involving {u}')\n"
            "        if st == 2: return dirty[u]\n"
            "        state[u] = 1\n"
            "        if u not in rules:\n"
            "            dirty[u] = u not in mtime; state[u] = 2; return dirty[u]\n"
            "        deps, rc = rules[u]\n"
            "        need = u not in mtime\n"
            "        u_mt = mtime.get(u, -1)\n"
            "        for d in deps:\n"
            "            if dfs(d) or mtime.get(d, -1) > u_mt: need = True\n"
            "        dirty[u] = need; state[u] = 2\n"
            "        if need: order.append(u); cost += rc\n"
            "        return need\n"
            "    dfs(goal)\n"
            "    return order, cost\n"
        ),
    ),
    _mk_mss(
        "w3_mss_systemd_unit_ini_parser",
        "cli_automation",
        "easy",
        "Systemd/INI Multi-Key Section Parser Preserving Resettable Empty Lines (`ExecStart=`)",
        "Parse a Systemd-style INI file (`[Section]`, `#`/`;` comments, `Key=Value` with `\\` line continuations and multi-valued keys where `Key=` empties prior values before accumulating!), returning `{section: {key: list[str]}}`.",
        "parse_systemd_ini",
        "O(|lines|) stateful section/continuation scan",
        ["cli", "ini-parser", "systemd", "config"],
        [
            "txt = '[Service]\\nExecStart=/bin/a\\nExecStart=\\nExecStart=/bin/b --x \\\\\\n  --y\\n# comment'; res = parse_systemd_ini(txt); assert res == {'Service': {'ExecStart': ['/bin/b --x --y']}}",
            "assert parse_systemd_ini('') == {}",
            "txt = '[Unit]\\nAfter=a.target\\nAfter=b.target'; assert parse_systemd_ini(txt) == {'Unit': {'After': ['a.target', 'b.target']}}",
            "txt = '; ignore\\n[X]\\nk = v'; assert parse_systemd_ini(txt) == {'X': {'k': ['v']}}",
            "txt = '[A]\\nk=1\\n[A]\\nk=2'; assert parse_systemd_ini(txt) == {'A': {'k': ['1', '2']}}",
        ],
        (
            "1. Pre-join lines ending with unescaped `\\` before comment stripping and parsing.\n"
            "2. Systemd drop-in override reset invariant: every `[Section]` merges across duplicate headers, appending `value` to `data[sec][key]`, EXCEPT assigning empty `Key=` resets `data[sec][key] = []` so drop-in overrides can clear base `ExecStart=` cleanly!\n"
            "3. Ignore blank and `#`/`;` comment lines.\n"
            "4. Complexity: O(|text|) single pass."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List\n\n\n"
            "def parse_systemd_ini(text: str) -> Dict[str, Dict[str, List[str]]]:\n"
            '    """Parse Systemd-style INI supporting line continuations and Key= list resets."""\n'
            "    raw_lines = text.splitlines()\n"
            "    joined: List[str] = []; cur = ''\n"
            "    for ln in raw_lines:\n"
            "        s = ln.strip()\n"
            "        if not cur and (not s or s.startswith(('#', ';'))): continue\n"
            "        if s.endswith('\\\\'):\n"
            "            cur += s[:-1].strip() + ' '\n"
            "        else:\n"
            "            joined.append((cur + s).strip()); cur = ''\n"
            "    if cur: joined.append(cur.strip())\n"
            "    out: Dict[str, Dict[str, List[str]]] = defaultdict(lambda: defaultdict(list))\n"
            "    sec = ''\n"
            "    for ln in joined:\n"
            "        if ln.startswith('[') and ln.endswith(']'): sec = ln[1:-1].strip()\n"
            "        elif '=' in ln and sec:\n"
            "            k, v = (x.strip() for x in ln.split('=', 1))\n"
            "            if v == '': out[sec][k] = []\n"
            "            else: out[sec][k].append(v)\n"
            "    return {s: dict(kv) for s, kv in out.items()}\n"
        ),
    ),
    _mk_mss(
        "w3_mss_cidr_ip_trie_lpm",
        "networking",
        "medium",
        "Binary Bitwise Radix Trie Longest-Prefix Match (`LPM`) IPv4 Routing Table",
        "Insert IPv4 CIDR routes `[(cidr_str, next_hop)]` into a 32-bit binary radix trie and answer Longest-Prefix Match lookups `ips: list[str]`, returning matched `next_hop` or `'DROP'` on default miss (`0.0.0.0/0` fallback supported)!",
        "lpm_ipv4_radix_route",
        "O(32) deterministic bit-trie lookup per IP",
        ["networking", "lpm", "radix-trie", "ipv4-routing"],
        [
            "routes = [('0.0.0.0/0', 'gw'), ('10.0.0.0/8', 'corp'), ('10.1.0.0/16', 'eng')]; assert lpm_ipv4_radix_route(routes, ['10.1.2.3', '10.2.0.1', '8.8.8.8']) == ['eng', 'corp', 'gw']",
            "assert lpm_ipv4_radix_route([('192.168.1.0/24', 'lan')], ['1.1.1.1']) == ['DROP']",
            "assert lpm_ipv4_radix_route([], ['127.0.0.1']) == ['DROP']",
            "assert lpm_ipv4_radix_route([('1.2.3.4/32', 'host')], ['1.2.3.4', '1.2.3.5']) == ['host', 'DROP']",
            "assert lpm_ipv4_radix_route([('10.0.0.0/8', 'a')], []) == []",
        ],
        (
            "1. Parse each CIDR with `ipaddress.IPv4Network(cidr, strict=False)` extracting 32-bit integer `int(net.network_address)` and `prefixlen`.\n"
            "2. Longest-prefix-seen invariant: insert route along bits `31 down to 32 - prefixlen` marking leaf `hop`; during lookup of an IP, remember the LAST non-None `hop` visited from root down to depth 32, giving true `O(32)` longest-prefix matching regardless of insertion order!\n"
            "3. Handle `/0` root default route cleanly.\n"
            "4. Complexity: O(32 * (R + Q)) bit operations and O(32 * R) trie nodes."
        ),
        (
            "import ipaddress\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def lpm_ipv4_radix_route(\n"
            "    routes: List[Tuple[str, str]], queries: List[str]\n"
            ") -> List[str]:\n"
            '    """Lookup IPv4 addresses via 32-bit Longest-Prefix Match radix trie."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    ch: List[List[int]] = [[-1, -1]]\n"
            "    hops: List[Optional[str]] = [None]\n"
            "    for cidr, nh in routes:\n"
            "        net = ipaddress.IPv4Network(cidr, strict=False)\n"
            "        addr = int(net.network_address); plen = net.prefixlen\n"
            "        u = 0\n"
            "        for b in range(31, 31 - plen, -1):\n"
            "            bit = (addr >> b) & 1\n"
            "            if ch[u][bit] == -1:\n"
            "                ch[u][bit] = len(ch); ch.append([-1, -1]); hops.append(None)\n"
            "            u = ch[u][bit]\n"
            "        hops[u] = nh\n"
            "    out: List[str] = []\n"
            "    for ip_s in queries:\n"
            "        addr = int(ipaddress.IPv4Address(ip_s))\n"
            "        u = 0; best = hops[0]\n"
            "        for b in range(31, -1, -1):\n"
            "            bit = (addr >> b) & 1\n"
            "            nxt = ch[u][bit]\n"
            "            if nxt == -1: break\n"
            "            u = nxt\n"
            "            if hops[u] is not None: best = hops[u]\n"
            "        out.append(best if best is not None else 'DROP')\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_nat_conntrack_tuple",
        "networking",
        "medium",
        "Stateful 5-Tuple `SNAT` Conntrack Table with Port Pool & Idle Timeout Eviction",
        "Simulate an outbound SNAT gateway with external IP `pub_ip`, port pool `[port_lo, port_hi]`, and `idle_ttl`: translate outbound `(ts, 'OUT', priv_ip, priv_port, dst_ip, dst_port)` (reusing active bindings or allocating lowest free port) and reverse inbound `'IN'` replies (`pub_ip, ext_port` -> `priv_ip, priv_port`), returning translated endpoints or `'DROP'`!",
        "simulate_snat_conntrack",
        "O(P) port scan + O(1) bidirectional table",
        ["networking", "nat", "conntrack", "firewall"],
        [
            "res = simulate_snat_conntrack('1.2.3.4', 1000, 1001, 60, [(10,'OUT','10.0.0.2',5000,'8.8.8.8',53), (15,'IN','8.8.8.8',53,'1.2.3.4',1000), (20,'IN','9.9.9.9',53,'1.2.3.4',1000)]); assert res == [('1.2.3.4', 1000), ('10.0.0.2', 5000), 'DROP']",
            "res = simulate_snat_conntrack('1.2.3.4', 1000, 1000, 10, [(0,'OUT','10.0.0.1',1,'8.8.8.8',80), (5,'OUT','10.0.0.2',2,'8.8.8.8',80), (20,'OUT','10.0.0.2',2,'8.8.8.8',80)]); assert res == [('1.2.3.4', 1000), 'DROP', ('1.2.3.4', 1000)]",
            "assert simulate_snat_conntrack('1.1.1.1', 10, 20, 5, []) == []",
            "res = simulate_snat_conntrack('1.2.3.4', 500, 505, 30, [(0,'OUT','10.0.0.1',1,'8.8.8.8',80), (5,'OUT','10.0.0.1',1,'8.8.8.8',80)]); assert res == [('1.2.3.4', 500), ('1.2.3.4', 500)]",
            "assert simulate_snat_conntrack('1.1.1.1', 10, 20, 5, [(0,'IN','8.8.8.8',80,'1.1.1.1',10)]) == ['DROP']",
        ],
        (
            "1. Evict expired flows where `ts - last_seen > idle_ttl` before processing each packet.\n"
            "2. Symmetric 5-tuple endpoint-restricted NAT invariant: bind `(priv_ip, priv_port, dst_ip, dst_port) <-> (ext_port, dst_ip, dst_port)` so inbound `'IN'` traffic is forwarded ONLY if source `(dst_ip, dst_port)` matches the existing NAT mapping (blocking unsolicited external port scans!)!\n"
            "3. Refresh `last_seen` on hit.\n"
            "4. Complexity: O(|conns|) sweep per tick."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_snat_conntrack(\n"
            "    pub_ip: str, port_lo: int, port_hi: int, idle_ttl: int,\n"
            "    packets: List[Tuple[int, str, str, int, str, int]],\n"
            ") -> List[Any]:\n"
            '    """Simulate stateful restricted-cone SNAT conntrack table with idle eviction."""\n'
            "    out_map: Dict[Tuple[str, int, str, int], int] = {}\n"
            "    in_map: Dict[Tuple[int, str, int], Tuple[str, int]] = {}\n"
            "    last_ts: Dict[int, int] = {}\n"
            "    out: List[Any] = []\n"
            "    for ts, d, sip, sp, dip, dp in packets:\n"
            "        dead_ports = [ep for ep, t0 in last_ts.items() if ts - t0 > idle_ttl]\n"
            "        if dead_ports:\n"
            "            ds = set(dead_ports)\n"
            "            for ep in dead_ports: last_ts.pop(ep, None)\n"
            "            out_map = {k: v for k, v in out_map.items() if v not in ds}\n"
            "            in_map = {k: v for k, v in in_map.items() if k[0] not in ds}\n"
            "        if d == 'OUT':\n"
            "            key = (sip, sp, dip, dp)\n"
            "            if key in out_map:\n"
            "                ep = out_map[key]; last_ts[ep] = ts; out.append((pub_ip, ep))\n"
            "            else:\n"
            "                ep = next((p for p in range(port_lo, port_hi + 1) if p not in last_ts), -1)\n"
            "                if ep == -1: out.append('DROP')\n"
            "                else:\n"
            "                    out_map[key] = ep; in_map[(ep, dip, dp)] = (sip, sp); last_ts[ep] = ts\n"
            "                    out.append((pub_ip, ep))\n"
            "        elif d == 'IN':\n"
            "            rev = in_map.get((dp, sip, sp))\n"
            "            if dip != pub_ip or rev is None: out.append('DROP')\n"
            "            else: last_ts[dp] = ts; out.append(rev)\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_token_bucket_hierarchical_htb",
        "networking",
        "medium",
        "Linux HTB-Style Two-Class Borrow-Cap Token Bucket Traffic Shaper",
        "Simulate a 2-class hierarchical shaper (`rate_A, rate_B`, shared `total_ceil`) over `(ts_sec, cls, size_bytes)` packets: each class refills tokens at `rate` up to `burst`, and if short, may borrow excess spare parent ceiling tokens `parent_tokens`, returning admitted booleans!",
        "simulate_htb_two_class",
        "O(N) 3-bucket token refill & borrow",
        ["networking", "qos", "htb", "traffic-shaping"],
        [
            "assert simulate_htb_two_class(100, 100, 200, 100, [(0,'A',100),(0,'A',100),(0,'A',50)]) == [True, True, False]",
            "assert simulate_htb_two_class(50, 50, 100, 50, [(0,'A',50),(1,'B',50),(1,'B',50)]) == [True, True, True]",
            "assert simulate_htb_two_class(100, 100, 150, 100, []) == []",
            "assert simulate_htb_two_class(10, 10, 20, 10, [(0,'A',15)]) == [True]",
            "assert simulate_htb_two_class(10, 10, 15, 10, [(0,'A',10),(0,'B',10)]) == [True, False]",
        ],
        (
            "1. Refill class buckets `tok_A`, `tok_B` (`cap = burst`) and shared parent bucket `tok_P` (`cap = total_ceil`) on timestamp delta `dt`.\n"
            "2. Ceil-capped borrowing invariant: EVERY packet must pay `size` from shared `tok_P`; `cls` first uses its guaranteed `tok[cls]`, and any deficit `(size - tok[cls])` succeeds ONLY if `tok_P >= size` (capping total shared burst safely at `total_ceil`)!\n"
            "3. Deduct tokens atomically only upon admission.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_htb_two_class(\n"
            "    rate_a: float, rate_b: float, total_ceil: float, burst: float,\n"
            "    packets: List[Tuple[float, str, float]],\n"
            ") -> List[bool]:\n"
            '    """Simulate 2-class HTB token shaper with shared parent ceiling borrowing."""\n'
            "    tok: Dict[str, float] = {'A': burst, 'B': burst}\n"
            "    rates: Dict[str, float] = {'A': rate_a, 'B': rate_b}\n"
            "    ptok = total_ceil; prev_t = 0.0\n"
            "    out: List[bool] = []\n"
            "    for t, cls, sz in packets:\n"
            "        dt = max(0.0, t - prev_t); prev_t = t\n"
            "        for c in ('A', 'B'): tok[c] = min(burst, tok[c] + dt * rates[c])\n"
            "        ptok = min(total_ceil, ptok + dt * (rate_a + rate_b))\n"
            "        if ptok + 1e-12 >= sz:\n"
            "            ptok -= sz\n"
            "            tok[cls] = max(0.0, tok[cls] - sz)\n"
            "            out.append(True)\n"
            "        else:\n"
            "            out.append(False)\n"
            "    return out\n"
        ),
    ),
    _mk_mss(
        "w3_mss_cache_stampede_xfetch",
        "performance_rca",
        "medium",
        "Probabilistic Early Cache Recompute (`XFetch` / Vattani-Chierichetti) Decision Guard",
        "Evaluate the optimal probabilistic early-recompute condition `now - delta * beta * ln(u) >= expiry` (`XFetch`, avoiding thundering-herd cache stampedes at TTL expiry!): verify monotonic hazard near `expiry` (`delta` = recompute duration, deterministic `u in (0, 1]`), returning `(should_recompute_early, remaining_ttl)`.",
        "xfetch_should_recompute",
        "O(1) probabilistic early expiration test",
        ["caching", "cache-stampede", "xfetch", "performance"],
        [
            "assert xfetch_should_recompute(now=95.0, expiry=100.0, delta=2.0, beta=1.0, u=0.05) == (True, 5.0)",
            "assert xfetch_should_recompute(now=50.0, expiry=100.0, delta=2.0, beta=1.0, u=0.5) == (False, 50.0)",
            "assert xfetch_should_recompute(now=101.0, expiry=100.0, delta=1.0, beta=1.0, u=0.99) == (True, 0.0)",
            "assert xfetch_should_recompute(now=99.0, expiry=100.0, delta=2.0, beta=1.0, u=1.0) == (False, 1.0)",
            "assert xfetch_should_recompute(now=98.0, expiry=100.0, delta=5.0, beta=1.0, u=0.36) == (True, 2.0)",
        ],
        (
            "1. Compute `rem = max(0.0, expiry - now)` immediately returning `True` if expired (`now >= expiry`).\n"
            "2. Exponential hazard smoothing invariant: `-delta * beta * math.log(u)` shifts effective trigger probabilistically ahead of `expiry` proportional to recomputation cost `delta`, ensuring ONE early caller refreshes hot cache keys cleanly before simultaneous TTL drop!\n"
            "3. Clamp `u` away from `0.0` (`max(1e-12, u)`).\n"
            "4. Complexity: O(1) float math."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def xfetch_should_recompute(\n"
            "    now: float, expiry: float, delta: float, beta: float, u: float\n"
            ") -> Tuple[bool, float]:\n"
            '    """Evaluate Vattani-Chierichetti XFetch probabilistic early cache refresh trigger."""\n'
            "    rem = max(0.0, expiry - now)\n"
            "    if now >= expiry:\n"
            "        return True, 0.0\n"
            "    uu = max(1e-12, min(1.0, u))\n"
            "    trig = now - delta * beta * math.log(uu) >= expiry\n"
            "    return trig, round(rem, 6)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_flamegraph_folded_diff",
        "performance_rca",
        "easy",
        "Folded FlameGraph Stack Differential Aggregator (Regressing Hotspots + Inclusive %)",
        "Parse `before` and `after` folded flamegraph lines (`'main;foo;bar 120'`) into inclusive and self-time maps per leaf/ancestor frame, returning top regressed frames sorted by `(after_self - before_self)` descending!",
        "diff_folded_flamegraphs",
        "O(L * D) stack frame tally & delta sort",
        ["performance", "flamegraph", "profiling", "regression"],
        [
            "b = ['main;a 10', 'main;b 20']; a = ['main;a 10', 'main;b 90']; assert diff_folded_flamegraphs(b, a) == [('b', 70)]",
            "assert diff_folded_flamegraphs([], []) == []",
            "b = ['main;x 50']; a = ['main;x 10']; assert diff_folded_flamegraphs(b, a) == []",
            "b = ['r;p 5']; a = ['r;p 15', 'r;q 20']; assert diff_folded_flamegraphs(b, a) == [('q', 20), ('p', 10)]",
            "assert diff_folded_flamegraphs(['a 1'], ['a 1']) == []",
        ],
        (
            "1. Parse `<semicolon_stack> <count>` ignoring blank lines.\n"
            "2. Leaf self-time attribution invariant: accumulate leaf function `frames[-1]` self counts separately for `before` and `after` and filter strictly positive regressions `(after - before > 0)` sorted by `(-delta, func)`!\n"
            "3. Handle unseen functions in either profile cleanly via `0` default.\n"
            "4. Complexity: O(|lines| + U log U) time and O(U) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List, Tuple\n\n\n"
            "def diff_folded_flamegraphs(\n"
            "    before: List[str], after: List[str]\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Return leaf functions whose self-samples increased between folded flamegraphs."""\n'
            "    def tally(lines: List[str]) -> Counter:\n"
            "        c: Counter = Counter()\n"
            "        for ln in lines:\n"
            "            s = ln.strip()\n"
            "            if not s: continue\n"
            "            stk, cnt_s = s.rsplit(None, 1)\n"
            "            leaf = stk.split(';')[-1]\n"
            "            c[leaf] += int(cnt_s)\n"
            "        return c\n"
            "    cb, ca = tally(before), tally(after)\n"
            "    regs = [(fn, ca[fn] - cb[fn]) for fn in ca if ca[fn] - cb[fn] > 0]\n"
            "    regs.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return regs\n"
        ),
    ),
    _mk_mss(
        "w3_mss_wal_group_commit_batch",
        "storage_engines",
        "medium",
        "Group-Commit WAL Piggyback Batcher Minimizing `fsync` Calls Under Concurrency",
        "Simulate WAL Group Commit (`fsync_cost_ms = 5.0`, `max_batch = 8`): group writers arriving while an active `fsync` is in flight (`t_arr < fsync_finish`) into the NEXT batch flushing immediately at `fsync_finish`, returning `(fsync_count, commit_timestamps)`!",
        "simulate_wal_group_commit",
        "O(N) batch-window event simulation",
        ["storage", "wal", "group-commit", "fsync"],
        [
            "cnt, ts = simulate_wal_group_commit([0.0, 1.0, 2.0, 3.0], fsync_ms=5.0, max_batch=8); assert cnt == 2 and ts == [5.0, 10.0, 10.0, 10.0]",
            "assert simulate_wal_group_commit([], 5.0, 4) == (0, [])",
            "cnt, ts = simulate_wal_group_commit([0.0, 10.0, 20.0], 5.0, 4); assert cnt == 3 and ts == [5.0, 15.0, 25.0]",
            "cnt, ts = simulate_wal_group_commit([0.0]*5, 4.0, 2); assert cnt == 3 and ts == [4.0, 4.0, 8.0, 8.0, 12.0]",
            "cnt, ts = simulate_wal_group_commit([2.5], 3.0, 4); assert cnt == 1 and ts == [5.5]",
        ],
        (
            "1. Maintain pointer `i = 0` and disk readiness `disk_free = 0.0`.\n"
            "2. Piggyback leader-follower invariant: start batch at `flush_start = max(arr[i], disk_free)`, sweep up to `max_batch` waiting writers whose arrival `<= flush_start`, mark all of them durable at `flush_end = flush_start + fsync_ms`, and advance `disk_free = flush_end` — amortizing disk `fsync` stalls across concurrent transactions!\n"
            "3. Preserve exact input order commit timestamps.\n"
            "4. Complexity: O(N) single pass."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_wal_group_commit(\n"
            "    arrivals: List[float], fsync_ms: float, max_batch: int\n"
            ") -> Tuple[int, List[float]]:\n"
            '    """Simulate WAL group commit piggybacking concurrent writers onto fewer fsyncs."""\n'
            "    n = len(arrivals)\n"
            "    if n == 0:\n"
            "        return 0, []\n"
            "    commits = [0.0] * n\n"
            "    i = fsyncs = 0; disk_free = 0.0\n"
            "    while i < n:\n"
            "        start = max(arrivals[i], disk_free)\n"
            "        end = start + fsync_ms\n"
            "        cnt = 0\n"
            "        while i < n and arrivals[i] <= start and cnt < max_batch:\n"
            "            commits[i] = round(end, 6); i += 1; cnt += 1\n"
            "        disk_free = end; fsyncs += 1\n"
            "    return fsyncs, commits\n"
        ),
    ),
    _mk_mss(
        "w3_mss_hyperloglog_union_jaccard",
        "algorithms",
        "medium",
        "HyperLogLog Register Max-Merge Union & Inclusion-Exclusion Jaccard Similarity",
        "Given two equal-width HyperLogLog sketches `reg_a: list[int]` and `reg_b: list[int]` (`m = 2^p`), compute exact `union_regs = [max(a, b)]`, individual/union harmonic-mean cardinalities `(card_a, card_b, card_union)`, and estimated Jaccard `max(0, card_a + card_b - card_union) / card_union`!",
        "hll_union_and_jaccard",
        "O(m) register-wise max merge",
        ["streaming", "hyperloglog", "sketch-merge", "jaccard"],
        [
            "ca, cb, cu, jac = hll_union_and_jaccard([2]*64, [2]*64); assert abs(jac - 1.0) < 1e-6 and ca == cu",
            "ca, cb, cu, jac = hll_union_and_jaccard([0]*64, [0]*64); assert (ca, cb, cu, jac) == (0.0, 0.0, 0.0, 0.0)",
            "ca, cb, cu, jac = hll_union_and_jaccard([3]*32 + [0]*32, [0]*32 + [3]*32); assert cu > ca and jac < 0.25",
            "assert hll_union_and_jaccard([], []) == (0.0, 0.0, 0.0, 0.0)",
            "ca, cb, cu, _ = hll_union_and_jaccard([1]*16, [2]*16); assert cb > ca and cu == cb",
        ],
        (
            "1. Compute standard HLL bias constant `alpha_m` (`0.7213 / (1 + 1.079 / m)`) and linear-counting fallback `m * ln(m / V)` when `raw_est <= 2.5 * m` and empty buckets `V > 0`.\n"
            "2. Register-max lattice union invariant: `reg_union[i] = max(reg_a[i], reg_b[i])` is lossless and exact without storing raw items, yielding `|A & B| ~= |A| + |B| - |A | B|` clamped to `[0, min(ca, cb)]`!\n"
            "3. Guard zero-union denominator.\n"
            "4. Complexity: O(m) register pass and O(m) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def hll_union_and_jaccard(\n"
            "    reg_a: List[int], reg_b: List[int]\n"
            ") -> Tuple[float, float, float, float]:\n"
            '    """Merge two HLL register arrays via pointwise max and estimate Jaccard."""\n'
            "    m = len(reg_a)\n"
            "    if m == 0 or len(reg_b) != m:\n"
            "        return 0.0, 0.0, 0.0, 0.0\n"
            "    alpha = 0.673 if m == 16 else (0.697 if m == 32 else (0.709 if m == 64 else 0.7213 / (1.0 + 1.079 / m)))\n"
            "    def est(regs: List[int]) -> float:\n"
            "        z = sum(2.0 ** (-r) for r in regs)\n"
            "        e = alpha * m * m / z\n"
            "        zeros = regs.count(0)\n"
            "        if e <= 2.5 * m and zeros > 0:\n"
            "            return m * math.log(m / zeros)\n"
            "        return e\n"
            "    union = [max(a, b) for a, b in zip(reg_a, reg_b)]\n"
            "    ca, cb, cu = est(reg_a), est(reg_b), est(union)\n"
            "    if cu <= 0.0:\n"
            "        return 0.0, 0.0, 0.0, 0.0\n"
            "    inter = max(0.0, min(ca, cb, ca + cb - cu))\n"
            "    return round(ca, 2), round(cb, 2), round(cu, 2), round(inter / cu, 4)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_geohash_encode_neighbors",
        "algorithms",
        "medium",
        "Geohash Base32 Spatial Cell Encoder & 8-Neighbor Ring Generator",
        "Encode `(lat, lon)` to a `precision`-char Base32 Geohash string interleaving `(lon, lat)` bisection bits (`5` bits per char in `'0123456789bcdefghjkmnpqrstuvwxyz'`) AND compute its exact bounding box + sorted 8 adjacent neighbor Geohashes!",
        "geohash_encode_and_neighbors",
        "O(precision * 5) spatial bit bisection",
        ["geo", "geohash", "spatial-index", "base32"],
        [
            "gh, nbrs = geohash_encode_and_neighbors(57.64911, 10.40744, 5); assert gh == 'u4pru' and len(nbrs) == 8 and 'u4prs' in nbrs",
            "gh, nbrs = geohash_encode_and_neighbors(0.0, 0.0, 1); assert gh == 's' and len(nbrs) == 8",
            "gh, _ = geohash_encode_and_neighbors(37.7749, -122.4194, 6); assert gh == '9q8yyk'",
            "gh1, _ = geohash_encode_and_neighbors(25.0, 102.7, 5); gh2, n2 = geohash_encode_and_neighbors(25.01, 102.71, 5); assert len(n2) == 8 and (gh1 == gh2 or gh1 in n2)",
            "assert geohash_encode_and_neighbors(0.0, 0.0, 0) == ('', [])",
        ],
        (
            "1. Bisect `lon in [-180, 180]` on even bit indices and `lat in [-90, 90]` on odd bit indices for `5 * precision` bits packing Base32 characters (`0-9b-z` minus `a, i, l, o`).\n"
            "2. Center-offset neighbor invariant: shifting cell center `(mid_lat, mid_lon)` by `(+/- cell_h, +/- cell_w)` wrapped around `[-180, 180]` and clamped inside `[-90, 90]` avoids brittle lookup-table edge bugs while returning all 8 adjacent Geohash cells!\n"
            "3. Match canonical Jutland vector `u4pru` and SF `9q8yyk`.\n"
            "4. Complexity: O(precision) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def geohash_encode_and_neighbors(\n"
            "    lat: float, lon: float, precision: int = 5\n"
            ") -> Tuple[str, List[str]]:\n"
            '    """Encode (lat, lon) to Base32 Geohash and return sorted 8 adjacent cell hashes."""\n'
            "    if precision <= 0:\n"
            "        return '', []\n"
            "    B32 = '0123456789bcdefghjkmnpqrstuvwxyz'\n"
            "    def enc(la: float, lo: float) -> Tuple[str, float, float, float, float]:\n"
            "        lat_r = [-90.0, 90.0]; lon_r = [-180.0, 180.0]\n"
            "        chars: List[str] = []; bit = ch = 0; even = True\n"
            "        while len(chars) < precision:\n"
            "            if even:\n"
            "                m = (lon_r[0] + lon_r[1]) * 0.5\n"
            "                if lo >= m: ch = (ch << 1) | 1; lon_r[0] = m\n"
            "                else: ch <<= 1; lon_r[1] = m\n"
            "            else:\n"
            "                m = (lat_r[0] + lat_r[1]) * 0.5\n"
            "                if la >= m: ch = (ch << 1) | 1; lat_r[0] = m\n"
            "                else: ch <<= 1; lat_r[1] = m\n"
            "            even = not even; bit += 1\n"
            "            if bit == 5: chars.append(B32[ch]); bit = ch = 0\n"
            "        return ''.join(chars), (lat_r[0]+lat_r[1])*0.5, (lon_r[0]+lon_r[1])*0.5, lat_r[1]-lat_r[0], lon_r[1]-lon_r[0]\n"
            "    gh, clat, clon, dh, dw = enc(lat, lon)\n"
            "    nbrs = set()\n"
            "    for dy in (-1, 0, 1):\n"
            "        for dx in (-1, 0, 1):\n"
            "            if dy == 0 and dx == 0: continue\n"
            "            nla = max(-89.999999, min(89.999999, clat + dy * dh))\n"
            "            nlo = ((clon + dx * dw + 180.0) % 360.0) - 180.0\n"
            "            nbrs.add(enc(nla, nlo)[0])\n"
            "    return gh, sorted(nbrs)\n"
        ),
    ),
    _mk_mss(
        "w3_mss_semver_lockfile_solver",
        "algorithms",
        "hard",
        "Backtracking Dependency Version Solver (`PubGrub-Style` Conflict-Checking Resolver)",
        "Given package registry `{pkg: {ver: {dep: [allowed_vers]}}}` and root requirements `{dep: [allowed_vers]}`, resolve a conflict-free pinned version map `{pkg: chosen_ver}` preferring highest versions first with backtracking when shared transitive dependencies collide, returning `None` if UNSAT!",
        "resolve_package_lockfile",
        "O(V^P) version-first backtracking CSP",
        ["package-manager", "sat-solver", "dependency-resolution", "csp"],
        [
            "reg = {'a': {2: {'c': [2]}, 1: {'c': [1]}}, 'b': {1: {'c': [1]}}, 'c': {2: {}, 1: {}}}; assert resolve_package_lockfile(reg, {'a': [1, 2], 'b': [1]}) == {'a': 1, 'b': 1, 'c': 1}",
            "reg = {'a': {1: {'b': [1]}}, 'b': {2: {}}}; assert resolve_package_lockfile(reg, {'a': [1]}) is None",
            "assert resolve_package_lockfile({}, {}) == {}",
            "reg = {'x': {3: {}, 2: {}, 1: {}}}; assert resolve_package_lockfile(reg, {'x': [1, 3]}) == {'x': 3}",
            "reg = {'a': {1: {'b': [1, 2]}}, 'b': {2: {'a': [1]}, 1: {}}}; assert resolve_package_lockfile(reg, {'a': [1]}) == {'a': 1, 'b': 2}",
        ],
        (
            "1. Maintain chosen partial map `assigned: dict[pkg, int]` and active constraints map `req[pkg]: set[int]`.\n"
            "2. Transitive constraint-narrowing invariant: when picking highest available version `v` (descending) for an unassigned required package `p`, verify `v` satisfies every active constraint AND none of `v`'s dependencies force empty intersection with already-pinned or constrained packages before recursing!\n"
            "3. Handle cyclic mutual dependencies (`a -> b -> a`) cleanly via `assigned` short-circuit.\n"
            "4. Complexity: backtracking CSP avoiding exponential explosion via forward checking."
        ),
        (
            "from typing import Dict, List, Optional, Set\n\n\n"
            "def resolve_package_lockfile(\n"
            "    registry: Dict[str, Dict[int, Dict[str, List[int]]]],\n"
            "    root_reqs: Dict[str, List[int]],\n"
            ") -> Optional[Dict[str, int]]:\n"
            '    """Backtracking dependency lockfile solver preferring newest compatible versions."""\n'
            "    def solve(pinned: Dict[str, int], constraints: Dict[str, Set[int]]) -> Optional[Dict[str, int]]:\n"
            "        pending = [p for p in constraints if p not in pinned]\n"
            "        if not pending:\n"
            "            return dict(pinned)\n"
            "        pkg = min(pending, key=lambda p: (len(constraints[p]), p))\n"
            "        cands = sorted((v for v in constraints[pkg] if v in registry.get(pkg, {})), reverse=True)\n"
            "        for v in cands:\n"
            "            deps = registry[pkg][v]\n"
            "            ok = True\n"
            "            new_cons = {k: set(vs) for k, vs in constraints.items()}\n"
            "            for dp, allowed in deps.items():\n"
            "                aset = set(allowed)\n"
            "                if dp in pinned:\n"
            "                    if pinned[dp] not in aset: ok = False; break\n"
            "                else:\n"
            "                    cur = new_cons.get(dp)\n"
            "                    nxt = aset if cur is None else (cur & aset)\n"
            "                    if not nxt: ok = False; break\n"
            "                    new_cons[dp] = nxt\n"
            "            if not ok: continue\n"
            "            pinned[pkg] = v\n"
            "            res = solve(pinned, new_cons)\n"
            "            if res is not None: return res\n"
            "            pinned.pop(pkg)\n"
            "        return None\n"
            "    init_c = {p: set(vs) for p, vs in root_reqs.items()}\n"
            "    return solve({}, init_c)\n"
        ),
    ),
]
