"""Curated hard Systems, Parsing, Compilers, Concurrency & Distributed Algorithms seeds (18 problems)."""

from __future__ import annotations

from typing import Any

SYS_PARSING_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "sys_lfu_cache_o1",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "O(1) LFU Cache with LRU Tie-Breaking",
        "prompt": (
            "Implement an `LFUCache(capacity: int)` supporting strict O(1) `get(key) -> int` (returns `-1` "
            "if absent) and O(1) `put(key, value) -> None`. When at capacity, evict the least-frequently-used "
            "key, breaking frequency ties by least-recently-used."
        ),
        "entrypoint": "LFUCache",
        "reference_complexity": "O(1) get and put, O(capacity) space",
        "tags": ["systems", "lfu", "cache", "doubly-linked-list"],
        "tests": [
            "c = LFUCache(2); c.put(1, 1); c.put(2, 2); assert c.get(1) == 1; c.put(3, 3); assert c.get(2) == -1 and c.get(3) == 3",
            "c = LFUCache(2); c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3); c.get(3); c.put(4, 4); assert c.get(1) == -1 and c.get(3) == 3 and c.get(4) == 4",
            "c = LFUCache(0); c.put(1, 1); assert c.get(1) == -1",
            "c = LFUCache(2); c.put(1, 10); c.put(1, 20); c.put(2, 30); c.put(3, 40); assert c.get(2) == -1 and c.get(1) == 20",
        ],
        "reasoning": (
            "1. Achieving O(1) for both `get` and `put` requires two hash maps + frequency buckets:\n"
            "   - `key_map[key] = (value, freq)` (or direct node reference)\n"
            "   - `freq_buckets[freq]`: ordered dict / doubly-linked list storing keys at frequency `freq` "
            "in recency order (Python 3.7+ `dict` preserves insertion order and supports O(1) pop-oldest via "
            "`next(iter(bucket))`, O(1) delete, and O(1) append!).\n"
            "2. Maintain scalar `min_freq`: incremented by 1 whenever `freq == min_freq` and `freq_buckets[min_freq]` "
            "becomes empty after a promotion; reset to `1` whenever a brand-new key is inserted.\n"
            "3. Invariant: `min_freq` is ALWAYS the exact minimum non-empty frequency bucket whenever the cache is non-empty.\n"
            "4. Edge cases: `capacity == 0`, updating an existing key increments its frequency without eviction.\n"
            "5. Complexity: O(1) average time per `get`/`put`, O(capacity) space."
        ),
        "code": (
            "from collections import defaultdict\n"
            "from typing import Dict, Tuple\n\n\n"
            "class LFUCache:\n"
            '    """O(1) LFU cache with LRU tie-breaking per frequency bucket."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self._cap = max(0, capacity)\n"
            "        self._vals: Dict[int, Tuple[int, int]] = {}  # key -> (val, freq)\n"
            "        self._buckets: Dict[int, Dict[int, None]] = defaultdict(dict)\n"
            "        self._min_freq = 0\n\n"
            "    def _touch(self, key: int, val: int, freq: int) -> None:\n"
            "        bucket = self._buckets[freq]\n"
            "        del bucket[key]\n"
            "        if not bucket:\n"
            "            del self._buckets[freq]\n"
            "            if self._min_freq == freq:\n"
            "                self._min_freq = freq + 1\n"
            "        new_freq = freq + 1\n"
            "        self._buckets[new_freq][key] = None\n"
            "        self._vals[key] = (val, new_freq)\n\n"
            "    def get(self, key: int) -> int:\n"
            "        entry = self._vals.get(key)\n"
            "        if entry is None:\n"
            "            return -1\n"
            "        val, freq = entry\n"
            "        self._touch(key, val, freq)\n"
            "        return val\n\n"
            "    def put(self, key: int, value: int) -> None:\n"
            "        if self._cap == 0:\n"
            "            return\n"
            "        entry = self._vals.get(key)\n"
            "        if entry is not None:\n"
            "            self._touch(key, value, entry[1])\n"
            "            return\n"
            "        if len(self._vals) >= self._cap:\n"
            "            min_bucket = self._buckets[self._min_freq]\n"
            "            evict_key = next(iter(min_bucket))\n"
            "            del min_bucket[evict_key]\n"
            "            if not min_bucket:\n"
            "                del self._buckets[self._min_freq]\n"
            "            del self._vals[evict_key]\n"
            "        self._vals[key] = (value, 1)\n"
            "        self._buckets[1][key] = None\n"
            "        self._min_freq = 1\n"
        ),
    },
    {
        "task_id": "sys_bloom_filter_deterministic",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Double-Hashing Bloom Filter with Optimal Sizing",
        "prompt": (
            "Implement a `BloomFilter(expected_items: int, false_positive_rate: float = 0.01)` using a "
            "compact `bytearray` bitset and Kirsch-Mitzenmacher double SHA-256 hashing (`h1 + i*h2 mod m`), "
            "providing `add(item: str) -> None`, `contains(item: str) -> bool` (zero false negatives), "
            "and `bit_size` / `hash_count` properties."
        ),
        "entrypoint": "BloomFilter",
        "reference_complexity": "O(k) add and contains, O(m/8) bytes space",
        "tags": ["probabilistic-ds", "bloom-filter", "hashing"],
        "tests": [
            "bf = BloomFilter(1000, 0.01); [bf.add(f'item_{i}') for i in range(500)]; assert all(bf.contains(f'item_{i}') for i in range(500))",
            "bf = BloomFilter(1000, 0.01); [bf.add(f'in_{i}') for i in range(500)]; fp = sum(bf.contains(f'out_{i}') for i in range(1000)); assert fp < 40",
            "bf = BloomFilter(100, 0.05); assert bf.bit_size > 100 and bf.hash_count >= 1 and not bf.contains('missing')",
        ],
        "reasoning": (
            "1. Optimal Bloom filter parameters for `n` expected items and target FP rate `p`:\n"
            "   - `m = ceil(-n * ln(p) / (ln(2)^2))` bits\n"
            "   - `k = max(1, round((m / n) * ln(2)))` hash probes\n"
            "2. Kirsch-Mitzenmacher optimization: compute a single 32-byte SHA-256 digest once, split into two "
            "64-bit unsigned ints `(h1, h2)` (forcing `h2 |= 1` so it is non-zero), and generate all `k` bit "
            "indices as `(h1 + i * h2) % m` without running `k` separate hash functions!\n"
            "3. Pack bits into a `bytearray((m + 7) // 8)` using `byte_idx = pos >> 3` and `mask = 1 << (pos & 7)`.\n"
            "4. Guarantee: 0% false negatives; empirical false positive rate stays near `p`.\n"
            "5. Complexity: O(k) time per add/query and O(m / 8) bytes space."
        ),
        "code": (
            "import hashlib\n"
            "import math\n"
            "from typing import Iterator\n\n\n"
            "class BloomFilter:\n"
            '    """Compact bytearray Bloom filter with double SHA-256 probing."""\n\n'
            "    def __init__(self, expected_items: int, false_positive_rate: float = 0.01) -> None:\n"
            "        if expected_items <= 0 or not (0.0 < false_positive_rate < 1.0):\n"
            "            raise ValueError('Invalid BloomFilter parameters')\n"
            "        ln2 = math.log(2.0)\n"
            "        m = max(8, math.ceil(-(expected_items * math.log(false_positive_rate)) / (ln2 * ln2)))\n"
            "        k = max(1, round((m / expected_items) * ln2))\n"
            "        self._m = m\n"
            "        self._k = k\n"
            "        self._bits = bytearray((m + 7) // 8)\n\n"
            "    @property\n"
            "    def bit_size(self) -> int:\n"
            "        return self._m\n\n"
            "    @property\n"
            "    def hash_count(self) -> int:\n"
            "        return self._k\n\n"
            "    def _positions(self, item: str) -> Iterator[int]:\n"
            "        digest = hashlib.sha256(item.encode('utf-8')).digest()\n"
            "        h1 = int.from_bytes(digest[:8], 'big')\n"
            "        h2 = int.from_bytes(digest[8:16], 'big') | 1\n"
            "        m = self._m\n"
            "        for i in range(self._k):\n"
            "            yield (h1 + i * h2) % m\n\n"
            "    def add(self, item: str) -> None:\n"
            "        for pos in self._positions(item):\n"
            "            self._bits[pos >> 3] |= 1 << (pos & 7)\n\n"
            "    def contains(self, item: str) -> bool:\n"
            "        return all(bool(self._bits[pos >> 3] & (1 << (pos & 7))) for pos in self._positions(item))\n"
        ),
    },
    {
        "task_id": "sys_raft_log_consistency",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "Raft AppendEntries Log Consistency & Commit Index Updater",
        "prompt": (
            "Implement `raft_append_entries(state, term, prev_log_index, prev_log_term, entries, leader_commit)` "
            "where `state` is a dict `{'current_term': int, 'log': list[tuple[int, str]], 'commit_index': int}` "
            "(1-indexed log indices; index 0 is dummy term 0). Follow Raft's exact Section 5.3 rules: reject stale "
            "terms, verify `prev_log_index`/`prev_log_term`, truncate conflicting suffixes before appending new "
            "entries (never truncating already-matching entries on duplicate RPCs!), advance `commit_index`, and "
            "return `(success: bool, updated_term: int)` while updating `state`."
        ),
        "entrypoint": "raft_append_entries",
        "reference_complexity": "O(len(entries)) time and space",
        "tags": ["distributed-systems", "raft", "consensus", "state-machine"],
        "tests": [
            "st = {'current_term': 2, 'log': [(1, 'a')], 'commit_index': 0}; assert raft_append_entries(st, 1, 1, 1, [(1, 'b')], 1) == (False, 2)",
            "st = {'current_term': 1, 'log': [(1, 'a')], 'commit_index': 0}; assert raft_append_entries(st, 2, 1, 1, [(2, 'b'), (2, 'c')], 2) == (True, 2) and st['log'] == [(1,'a'),(2,'b'),(2,'c')] and st['commit_index'] == 2",
            "st = {'current_term': 2, 'log': [(1, 'a'), (1, 'stale'), (1, 'stale2')], 'commit_index': 1}; assert raft_append_entries(st, 3, 1, 1, [(2, 'fresh')], 2) == (True, 3) and st['log'] == [(1, 'a'), (2, 'fresh')] and st['commit_index'] == 2",
            "st = {'current_term': 2, 'log': [(1, 'a'), (2, 'b'), (2, 'c')], 'commit_index': 1}; assert raft_append_entries(st, 2, 1, 1, [(2, 'b')], 3) == (True, 2) and st['log'] == [(1, 'a'), (2, 'b'), (2, 'c')] and st['commit_index'] == 2",
            "st = {'current_term': 1, 'log': [], 'commit_index': 0}; assert raft_append_entries(st, 1, 2, 1, [(1, 'x')], 0) == (False, 1)",
        ],
        "reasoning": (
            "1. Raft AppendEntries Receiver Rules (Section 5.3) have two famous traps that break naive implementations:\n"
            "   - Trap A (stale duplicate RPC truncation): If `entries` is a prefix of the follower's existing matching "
            "log, you MUST NOT truncate entries beyond `prev_log_index + len(entries)`! Only truncate starting at the "
            "first index where an existing entry's term conflicts with the incoming entry's term.\n"
            "   - Trap B (`commit_index` cap): `commit_index` advances to `min(leader_commit, index_of_last_new_entry)` "
            "(NOT `len(log)` when `entries` is a shorter prefix!).\n"
            "2. Step-by-step protocol:\n"
            "   - If `term < state['current_term']`: reject `(False, state['current_term'])`.\n"
            "   - Update `state['current_term'] = term`.\n"
            "   - Check log match at `prev_log_index`: if `prev_log_index > len(log)` or (`prev_log_index > 0` and "
            "`log[prev_log_index - 1][0] != prev_log_term`), reject `(False, term)`.\n"
            "   - Walk incoming `entries` starting at `idx = prev_log_index` (0-based): on first term mismatch, "
            "truncate `log[idx:]` and append the remaining entries; if past end of `log`, append directly.\n"
            "   - Advance `commit_index = max(commit_index, min(leader_commit, prev_log_index + len(entries)))`.\n"
            "3. Complexity: O(len(entries)) time."
        ),
        "code": (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def raft_append_entries(\n"
            "    state: Dict[str, Any],\n"
            "    term: int,\n"
            "    prev_log_index: int,\n"
            "    prev_log_term: int,\n"
            "    entries: List[Tuple[int, str]],\n"
            "    leader_commit: int,\n"
            ") -> Tuple[bool, int]:\n"
            '    """Apply Raft Section 5.3 AppendEntries receiver rules to follower state."""\n'
            "    if term < state['current_term']:\n"
            "        return (False, state['current_term'])\n"
            "    state['current_term'] = term\n\n"
            "    log: List[Tuple[int, str]] = state['log']\n"
            "    if prev_log_index < 0 or prev_log_index > len(log):\n"
            "        return (False, term)\n"
            "    if prev_log_index > 0 and log[prev_log_index - 1][0] != prev_log_term:\n"
            "        return (False, term)\n\n"
            "    for offset, entry in enumerate(entries):\n"
            "        pos = prev_log_index + offset\n"
            "        if pos < len(log):\n"
            "            if log[pos][0] != entry[0]:\n"
            "                del log[pos:]\n"
            "                log.extend(entries[offset:])\n"
            "                break\n"
            "        else:\n"
            "            log.extend(entries[offset:])\n"
            "            break\n\n"
            "    last_new_index = prev_log_index + len(entries)\n"
            "    if leader_commit > state['commit_index']:\n"
            "        state['commit_index'] = min(leader_commit, last_new_index)\n"
            "    return (True, term)\n"
        ),
    },
    {
        "task_id": "parser_json_recursive_descent",
        "category": "parsing_compilers",
        "difficulty": "hard",
        "title": "RFC-8259 JSON Recursive-Descent Parser (From Scratch)",
        "prompt": (
            "Implement `parse_json(text: str)` from scratch without importing `json` or using `eval`/`ast`, "
            "supporting objects, arrays, strings (with `\\\"`, `\\\\`, `\\n`, `\\t`, `\\uXXXX` escapes), "
            "integers, floats/scientific notation, `true`, `false`, and `null`. Raise `ValueError` on invalid JSON."
        ),
        "entrypoint": "parse_json",
        "reference_complexity": "O(n) time, O(nesting depth) stack space",
        "tags": ["parser", "json", "recursive-descent", "compiler"],
        "tests": [
            "assert parse_json('{\"a\": [1, -2.5, true, false, null, \"hi\\n\\u0041\"]}') == {'a': [1, -2.5, True, False, None, 'hi\\nA']}",
            "assert parse_json('  []  ') == [] and parse_json('{}') == {}",
            "assert parse_json('1e3') == 1000.0 and parse_json('-0') == 0",
            "try:\n    parse_json('{\"a\": 1,}')\n    assert False\nexcept ValueError:\n    pass",
            "try:\n    parse_json('123 extra')\n    assert False\nexcept ValueError:\n    pass",
        ],
        "reasoning": (
            "1. An LL(1) recursive-descent parser dispatches solely on the next non-whitespace lookahead char:\n"
            "   - `{` -> object, `[` -> array, `\"` -> string, `t`/`f`/`n` -> literals, `-` or digit -> number.\n"
            "2. String unescaping handles `\\\"`, `\\\\`, `\\/`, `\\b`, `\\f`, `\\n`, `\\r`, `\\t`, and 4-hex-digit "
            "`\\uXXXX` code points cleanly in a single cursor sweep.\n"
            "3. Strict RFC-8259 edge checks: reject trailing commas in objects/arrays, reject trailing garbage "
            "after the root value, reject leading zeros like `01`, preserve `int` vs `float` distinction.\n"
            "4. Complexity: Each input character is scanned once -> O(n) time, O(nesting depth) stack space."
        ),
        "code": (
            "from typing import Any, Dict, List\n\n\n"
            "def parse_json(text: str) -> Any:\n"
            '    """Parse strict RFC-8259 JSON string without using stdlib json or eval."""\n'
            "    n = len(text)\n"
            "    pos = 0\n\n"
            "    def skip_ws() -> None:\n"
            "        nonlocal pos\n"
            "        while pos < n and text[pos] in ' \\t\\r\\n':\n"
            "            pos += 1\n\n"
            "    def parse_value() -> Any:\n"
            "        skip_ws()\n"
            "        if pos >= n:\n"
            "            raise ValueError('Unexpected end of JSON')\n"
            "        ch = text[pos]\n"
            "        if ch == '{':\n"
            "            return parse_object()\n"
            "        if ch == '[':\n"
            "            return parse_array()\n"
            "        if ch == '\"':\n"
            "            return parse_string()\n"
            "        if ch == 't' and text.startswith('true', pos):\n"
            "            return consume_literal(4, True)\n"
            "        if ch == 'f' and text.startswith('false', pos):\n"
            "            return consume_literal(5, False)\n"
            "        if ch == 'n' and text.startswith('null', pos):\n"
            "            return consume_literal(4, None)\n"
            "        if ch == '-' or ch.isdigit():\n"
            "            return parse_number()\n"
            "        raise ValueError(f'Unexpected char {ch!r} at {pos}')\n\n"
            "    def consume_literal(length: int, val: Any) -> Any:\n"
            "        nonlocal pos\n"
            "        pos += length\n"
            "        return val\n\n"
            "    def parse_string() -> str:\n"
            "        nonlocal pos\n"
            "        pos += 1  # skip opening quote\n"
            "        out: List[str] = []\n"
            "        escapes = {'\"': '\"', '\\\\': '\\\\', '/': '/', 'b': '\\b', 'f': '\\f', 'n': '\\n', 'r': '\\r', 't': '\\t'}\n"
            "        while pos < n:\n"
            "            ch = text[pos]\n"
            "            pos += 1\n"
            "            if ch == '\"':\n"
            "                return ''.join(out)\n"
            "            if ch == '\\\\':\n"
            "                if pos >= n:\n"
            "                    raise ValueError('Unterminated escape')\n"
            "                esc = text[pos]\n"
            "                pos += 1\n"
            "                if esc in escapes:\n"
            "                    out.append(escapes[esc])\n"
            "                elif esc == 'u':\n"
            "                    hex_part = text[pos : pos + 4]\n"
            "                    if len(hex_part) != 4:\n"
            "                        raise ValueError('Invalid unicode escape')\n"
            "                    out.append(chr(int(hex_part, 16)))\n"
            "                    pos += 4\n"
            "                else:\n"
            "                    raise ValueError(f'Unknown escape \\\\{esc}')\n"
            "            else:\n"
            "                out.append(ch)\n"
            "        raise ValueError('Unterminated string')\n\n"
            "    def parse_number() -> int | float:\n"
            "        nonlocal pos\n"
            "        start = pos\n"
            "        if text[pos] == '-':\n"
            "            pos += 1\n"
            "        if pos >= n or not text[pos].isdigit():\n"
            "            raise ValueError('Invalid number')\n"
            "        if text[pos] == '0':\n"
            "            pos += 1\n"
            "        else:\n"
            "            while pos < n and text[pos].isdigit():\n"
            "                pos += 1\n"
            "        is_float = False\n"
            "        if pos < n and text[pos] == '.':\n"
            "            is_float = True\n"
            "            pos += 1\n"
            "            if pos >= n or not text[pos].isdigit():\n"
            "                raise ValueError('Invalid decimal fraction')\n"
            "            while pos < n and text[pos].isdigit():\n"
            "                pos += 1\n"
            "        if pos < n and text[pos] in 'eE':\n"
            "            is_float = True\n"
            "            pos += 1\n"
            "            if pos < n and text[pos] in '+-':\n"
            "                pos += 1\n"
            "            if pos >= n or not text[pos].isdigit():\n"
            "                raise ValueError('Invalid exponent')\n"
            "            while pos < n and text[pos].isdigit():\n"
            "                pos += 1\n"
            "        raw = text[start:pos]\n"
            "        return float(raw) if is_float else int(raw)\n\n"
            "    def parse_array() -> List[Any]:\n"
            "        nonlocal pos\n"
            "        pos += 1\n"
            "        arr: List[Any] = []\n"
            "        skip_ws()\n"
            "        if pos < n and text[pos] == ']':\n"
            "            pos += 1\n"
            "            return arr\n"
            "        while True:\n"
            "            arr.append(parse_value())\n"
            "            skip_ws()\n"
            "            if pos >= n:\n"
            "                raise ValueError('Unterminated array')\n"
            "            if text[pos] == ']':\n"
            "                pos += 1\n"
            "                return arr\n"
            "            if text[pos] != ',':\n"
            "                raise ValueError('Expected comma in array')\n"
            "            pos += 1\n\n"
            "    def parse_object() -> Dict[str, Any]:\n"
            "        nonlocal pos\n"
            "        pos += 1\n"
            "        obj: Dict[str, Any] = {}\n"
            "        skip_ws()\n"
            "        if pos < n and text[pos] == '}':\n"
            "            pos += 1\n"
            "            return obj\n"
            "        while True:\n"
            "            skip_ws()\n"
            "            if pos >= n or text[pos] != '\"':\n"
            "                raise ValueError('Expected string key')\n"
            "            key = parse_string()\n"
            "            skip_ws()\n"
            "            if pos >= n or text[pos] != ':':\n"
            "                raise ValueError('Expected colon')\n"
            "            pos += 1\n"
            "            obj[key] = parse_value()\n"
            "            skip_ws()\n"
            "            if pos >= n:\n"
            "                raise ValueError('Unterminated object')\n"
            "            if text[pos] == '}':\n"
            "                pos += 1\n"
            "                return obj\n"
            "            if text[pos] != ',':\n"
            "                raise ValueError('Expected comma in object')\n"
            "            pos += 1\n\n"
            "    result = parse_value()\n"
            "    skip_ws()\n"
            "    if pos != n:\n"
            "        raise ValueError('Trailing characters after JSON value')\n"
            "    return result\n"
        ),
    },
    {
        "task_id": "parser_shunting_yard_rpn",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Dijkstra Shunting-Yard Infix to RPN Converter (With Right-Associative Power)",
        "prompt": (
            "Given a space-separated or compact infix token list (numbers/identifiers, `+`, `-`, `*`, `/`, "
            "`^` where `^` is right-associative with highest precedence, and `(`, `)`), return the Reverse "
            "Polish Notation (postfix) token list via Dijkstra's Shunting-Yard algorithm."
        ),
        "entrypoint": "infix_to_rpn",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["compiler", "shunting-yard", "rpn", "stack"],
        "tests": [
            "assert infix_to_rpn(['3', '+', '4', '*', '2', '/', '(', '1', '-', '5', ')', '^', '2', '^', '3']) == ['3', '4', '2', '*', '1', '5', '-', '2', '3', '^', '^', '/', '+']",
            "assert infix_to_rpn(['a', '^', 'b', '^', 'c']) == ['a', 'b', 'c', '^', '^']",
            "assert infix_to_rpn(['(', 'a', '+', 'b', ')', '*', 'c']) == ['a', 'b', '+', 'c', '*']",
            "assert infix_to_rpn(['1', '-', '2', '-', '3']) == ['1', '2', '-', '3', '-']",
            "assert infix_to_rpn([]) == []",
        ],
        "reasoning": (
            "1. Operator precedence table: `+,-` -> 1 (left-assoc), `*,/` -> 2 (left-assoc), `^` -> 3 (right-assoc).\n"
            "2. Shunting-yard stack discipline:\n"
            "   - Operands go straight to `output`.\n"
            "   - Operator `op`: while top of `ops` is an operator `top` with `(prec[top] > prec[op])` OR "
            "`(prec[top] == prec[op] and op is left-associative)`, pop `top` to `output`; then push `op`.\n"
            "   - `'('` pushes onto `ops`; `')'` pops until matching `'('` (raising `ValueError` on mismatch).\n"
            "3. At end of input, drain remaining operators to `output` (raising `ValueError` if any `'('` remains).\n"
            "4. Edge cases: empty list, chained right-associative `a^b^c`, mismatched parentheses.\n"
            "5. Complexity: Every token is pushed and popped at most once -> O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def infix_to_rpn(tokens: List[str]) -> List[str]:\n"
            '    """Convert infix expression tokens to Reverse Polish Notation (RPN)."""\n'
            "    prec = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}\n"
            "    right_assoc = {'^'}\n"
            "    output: List[str] = []\n"
            "    ops: List[str] = []\n\n"
            "    for tok in tokens:\n"
            "        if tok in prec:\n"
            "            p = prec[tok]\n"
            "            is_left = tok not in right_assoc\n"
            "            while ops and ops[-1] in prec:\n"
            "                top_p = prec[ops[-1]]\n"
            "                if top_p > p or (top_p == p and is_left):\n"
            "                    output.append(ops.pop())\n"
            "                else:\n"
            "                    break\n"
            "            ops.append(tok)\n"
            "        elif tok == '(':\n"
            "            ops.append(tok)\n"
            "        elif tok == ')':\n"
            "            while ops and ops[-1] != '(':\n"
            "                output.append(ops.pop())\n"
            "            if not ops:\n"
            "                raise ValueError('Mismatched closing parenthesis')\n"
            "            ops.pop()\n"
            "        else:\n"
            "            output.append(tok)\n\n"
            "    while ops:\n"
            "        top = ops.pop()\n"
            "        if top == '(':\n"
            "            raise ValueError('Mismatched opening parenthesis')\n"
            "        output.append(top)\n"
            "    return output\n"
        ),
    },
    {
        "task_id": "parser_glob_matcher",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Linear-Time Wildcard Glob Matcher (`?` and `*`)",
        "prompt": (
            "Implement `glob_match(text: str, pattern: str) -> bool` supporting `?` (any single char) "
            "and `*` (any sequence of 0+ chars) in O(m * n) worst-case and O(m + n) typical time with O(1) space."
        ),
        "entrypoint": "glob_match",
        "reference_complexity": "O(m + n) typical / O(m * n) worst-case time, O(1) space",
        "tags": ["greedy", "two-pointers", "glob", "strings"],
        "tests": [
            "assert glob_match('', '') is True and glob_match('', '***') is True",
            "assert glob_match('aa', 'a') is False and glob_match('aa', '*') is True",
            "assert glob_match('cb', '?a') is False and glob_match('adceb', '*a*b') is True",
            "assert glob_match('acdcb', 'a*c?b') is False",
            "assert glob_match('a' * 100 + 'b', '*a*a*a*a*b') is True",
        ],
        "reasoning": (
            "1. Unlike full regex, wildcard `*` matches ANY character, so backtracking NEVER needs to revisit "
            "an earlier `*` once a later `*` has been reached! Only the MOST RECENT `*` position `(star_p, star_t)` matters.\n"
            "2. Two-pointer greedy scan `(ti, pi)`:\n"
            "   - Exact char or `'?'` match: advance both `ti += 1, pi += 1`.\n"
            "   - Pattern `'*'`: record `star_p = pi, star_t = ti`, advance `pi += 1` (initially match 0 chars).\n"
            "   - Mismatch with `star_p != -1`: expand last `'*'` by 1 char (`star_t += 1; ti = star_t; pi = star_p + 1`).\n"
            "   - Otherwise fail immediately.\n"
            "3. After `ti == len(text)`, skip any trailing `'*'` in `pattern` and check `pi == len(pattern)`.\n"
            "4. Edge cases: catastrophic-backtracking patterns like `'*a*a*a*b'`, empty text, consecutive stars.\n"
            "5. Complexity: O(1) space, linear typical time."
        ),
        "code": (
            "def glob_match(text: str, pattern: str) -> bool:\n"
            '    """Match text against ?/* wildcard glob pattern in O(1) space."""\n'
            "    ti = pi = 0\n"
            "    star_p = -1\n"
            "    star_t = 0\n"
            "    nt, np = len(text), len(pattern)\n"
            "    while ti < nt:\n"
            "        if pi < np and (pattern[pi] == '?' or pattern[pi] == text[ti]):\n"
            "            ti += 1\n"
            "            pi += 1\n"
            "        elif pi < np and pattern[pi] == '*':\n"
            "            star_p = pi\n"
            "            star_t = ti\n"
            "            pi += 1\n"
            "        elif star_p != -1:\n"
            "            star_t += 1\n"
            "            ti = star_t\n"
            "            pi = star_p + 1\n"
            "        else:\n"
            "            return False\n"
            "    while pi < np and pattern[pi] == '*':\n"
            "        pi += 1\n"
            "    return pi == np\n"
        ),
    },
    {
        "task_id": "sys_myers_line_diff",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "Minimal Edit Script Line Diff (Myers O(ND) Algorithm)",
        "prompt": (
            "Given two lists of lines `old_lines` and `new_lines`, return a minimal edit script as a list of "
            "`(op, line)` tuples where `op` is `'='` (keep), `'-'` (delete from old), or `'+'` (insert from new), "
            "such that applying the script transforms `old_lines` into `new_lines` with minimum edits."
        ),
        "entrypoint": "myers_diff",
        "reference_complexity": "O((N + M) * D) time where D is edit distance",
        "tags": ["diff", "myers", "vcs", "shortest-edit-script"],
        "tests": [
            "assert myers_diff([], []) == []",
            "assert myers_diff(['a', 'b', 'c'], ['a', 'b', 'c']) == [('=', 'a'), ('=', 'b'), ('=', 'c')]",
            "ops = myers_diff(['a', 'b', 'c', 'a', 'b', 'b', 'a'], ['c', 'b', 'a', 'b', 'a', 'c']); edits = sum(1 for o, _ in ops if o != '='); assert edits == 5 and [l for o, l in ops if o != '-'] == ['c', 'b', 'a', 'b', 'a', 'c'] and [l for o, l in ops if o != '+'] == ['a', 'b', 'c', 'a', 'b', 'b', 'a']",
            "ops = myers_diff(['x'], ['y', 'z']); assert sum(1 for o, _ in ops if o != '=') == 3 and [l for o, l in ops if o != '-'] == ['y', 'z']",
        ],
        "reasoning": (
            "1. Myers' O(ND) diff algorithm models line diffing as shortest path in the edit graph `(0, 0) -> (N, M)` "
            "where diagonal steps (`old[x] == new[y]`) cost 0 and horizontal/vertical steps cost 1.\n"
            "2. For each edit distance `d = 0..N+M` and diagonal `k = x - y` in `range(-d, d + 1, 2)`, track the "
            "furthest `x` reachable on diagonal `k` in `v[k]`, greedily sliding down matching diagonals (snakes).\n"
            "3. Save a snapshot of `v` at each `d`; once `(N, M)` is reached, backtrack from `d` down to `0` to "
            "emit the exact sequence of `'='`, `'-'`, and `'+'` operations in reverse, then reverse at the end.\n"
            "4. Edge cases: identical files finish at `d = 0` in O(N); empty old or new lists.\n"
            "5. Complexity: O((N + M) * D) time and O(D^2) trace space — blazing fast on real diffs where D << N."
        ),
        "code": (
            "from typing import Dict, List, Tuple\n\n\n"
            "def myers_diff(old_lines: List[str], new_lines: List[str]) -> List[Tuple[str, str]]:\n"
            '    """Compute a minimal edit script between two line lists via Myers O(ND)."""\n'
            "    n, m = len(old_lines), len(new_lines)\n"
            "    if n == 0 and m == 0:\n"
            "        return []\n"
            "    v: Dict[int, int] = {1: 0}\n"
            "    trace: List[Dict[int, int]] = []\n\n"
            "    for d in range(n + m + 1):\n"
            "        trace.append(dict(v))\n"
            "        for k in range(-d, d + 1, 2):\n"
            "            if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):\n"
            "                x = v.get(k + 1, 0)\n"
            "            else:\n"
            "                x = v.get(k - 1, 0) + 1\n"
            "            y = x - k\n"
            "            while x < n and y < m and old_lines[x] == new_lines[y]:\n"
            "                x += 1\n"
            "                y += 1\n"
            "            v[k] = x\n"
            "            if x >= n and y >= m:\n"
            "                # Backtrack from (n, m) through saved traces\n"
            "                ops: List[Tuple[str, str]] = []\n"
            "                cx, cy = n, m\n"
            "                for step in range(d, 0, -1):\n"
            "                    prev_v = trace[step]\n"
            "                    ck = cx - cy\n"
            "                    if ck == -step or (ck != step and prev_v.get(ck - 1, -1) < prev_v.get(ck + 1, -1)):\n"
            "                        prev_k = ck + 1\n"
            "                    else:\n"
            "                        prev_k = ck - 1\n"
            "                    prev_x = prev_v[prev_k]\n"
            "                    prev_y = prev_x - prev_k\n"
            "                    while cx > prev_x and cy > prev_y:\n"
            "                        ops.append(('=', old_lines[cx - 1]))\n"
            "                        cx -= 1\n"
            "                        cy -= 1\n"
            "                    if cx == prev_x:\n"
            "                        ops.append(('+', new_lines[cy - 1]))\n"
            "                        cy -= 1\n"
            "                    else:\n"
            "                        ops.append(('-', old_lines[cx - 1]))\n"
            "                        cx -= 1\n"
            "                while cx > 0 and cy > 0:\n"
            "                    ops.append(('=', old_lines[cx - 1]))\n"
            "                    cx -= 1\n"
            "                    cy -= 1\n"
            "                ops.reverse()\n"
            "                return ops\n"
            "    return []\n"
        ),
    },
    {
        "task_id": "sys_vector_clock_causality",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Vector Clock Merge & Causal Relationship Classifier",
        "prompt": (
            "Implement `compare_vector_clocks(a: dict[str, int], b: dict[str, int]) -> str` returning:\n"
            "- `'equal'` if identical for all nodes (missing keys default to `0`)\n"
            "- `'before'` if `a` causally happens-before `b` (`a[k] <= b[k]` for all `k`, strictly `<` for at least one)\n"
            "- `'after'` if `b` happens-before `a`\n"
            "- `'concurrent'` if neither dominates the other."
        ),
        "entrypoint": "compare_vector_clocks",
        "reference_complexity": "O(|a| + |b|) time, O(|a| + |b|) space",
        "tags": ["distributed-systems", "vector-clock", "causality"],
        "tests": [
            "assert compare_vector_clocks({'A': 1, 'B': 0}, {'A': 1}) == 'equal'",
            "assert compare_vector_clocks({'A': 1, 'B': 2}, {'A': 2, 'B': 2}) == 'before'",
            "assert compare_vector_clocks({'A': 3, 'B': 1}, {'A': 2, 'B': 1}) == 'after'",
            "assert compare_vector_clocks({'A': 2, 'B': 1}, {'A': 1, 'B': 2}) == 'concurrent'",
            "assert compare_vector_clocks({}, {'C': 1}) == 'before'",
            "assert compare_vector_clocks({}, {}) == 'equal'",
        ],
        "reasoning": (
            "1. In distributed systems, absent node IDs in a sparse vector clock implicitly have logical timestamp `0`.\n"
            "2. Iterate over the union of keys `a.keys() | b.keys()`, tracking two booleans `has_less` (`va < vb`) "
            "and `has_greater` (`va > vb`).\n"
            "3. Short-circuit immediately to `'concurrent'` as soon as BOTH `has_less` and `has_greater` become True.\n"
            "4. Otherwise: neither -> `'equal'`, only `has_less` -> `'before'`, only `has_greater` -> `'after'`.\n"
            "5. Edge cases: empty clocks, explicit zero vs omitted node key (`{'A': 1, 'B': 0}` equals `{'A': 1}`).\n"
            "6. Complexity: O(|a| + |b|) time and space."
        ),
        "code": (
            "from typing import Dict\n\n\n"
            "def compare_vector_clocks(a: Dict[str, int], b: Dict[str, int]) -> str:\n"
            '    """Compare two sparse vector clocks: equal, before, after, or concurrent."""\n'
            "    has_less = False\n"
            "    has_greater = False\n"
            "    for node in a.keys() | b.keys():\n"
            "        va = a.get(node, 0)\n"
            "        vb = b.get(node, 0)\n"
            "        if va < vb:\n"
            "            has_less = True\n"
            "        elif va > vb:\n"
            "            has_greater = True\n"
            "        if has_less and has_greater:\n"
            "            return 'concurrent'\n"
            "    if has_less:\n"
            "        return 'before'\n"
            "    if has_greater:\n"
            "        return 'after'\n"
            "    return 'equal'\n"
        ),
    },
    {
        "task_id": "sys_weighted_round_robin_smooth",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Nginx Smooth Weighted Round-Robin Load Balancer",
        "prompt": (
            "Implement `SmoothWeightedRoundRobin(weights: dict[str, int])` (Nginx's smooth WRR algorithm) "
            "with `next_server() -> str`: each step adds every server's static `weight` to its `current_weight`, "
            "selects the server with the highest `current_weight` (breaking ties by insertion order), and subtracts "
            "`sum(weights)` from the selected server's `current_weight`."
        ),
        "entrypoint": "SmoothWeightedRoundRobin",
        "reference_complexity": "O(K) per selection where K = number of servers, O(K) space",
        "tags": ["systems", "load-balancer", "nginx", "scheduling"],
        "tests": [
            "lb = SmoothWeightedRoundRobin({'A': 5, 'B': 1, 'C': 1}); seq = [lb.next_server() for _ in range(7)]; assert seq == ['A', 'A', 'B', 'A', 'C', 'A', 'A'] and seq.count('A') == 5",
            "lb = SmoothWeightedRoundRobin({'X': 2, 'Y': 2}); seq = [lb.next_server() for _ in range(4)]; assert seq == ['X', 'Y', 'X', 'Y']",
            "lb = SmoothWeightedRoundRobin({'solo': 3}); assert [lb.next_server() for _ in range(3)] == ['solo', 'solo', 'solo']",
            "lb = SmoothWeightedRoundRobin({'A': 4, 'B': 2, 'C': 1}); seq = [lb.next_server() for _ in range(14)]; assert seq.count('A') == 8 and seq.count('B') == 4 and seq.count('C') == 2 and seq[:7] == seq[7:]",
        ],
        "reasoning": (
            "1. Nginx's Smooth Weighted Round-Robin avoids sending consecutive bursts to heavy backends by "
            "maintaining a dynamic `current_weight` per server (initialized to 0) alongside fixed positive `weight`.\n"
            "2. On every `next_server()` call:\n"
            "   - Add each server's `weight` to its `current_weight`.\n"
            "   - Pick the server with the strictly largest `current_weight` (breaking ties by insertion order).\n"
            "   - Subtract `total_weight = sum(weights)` from the winning server's `current_weight`.\n"
            "3. Zero-sum invariant: `sum(current_weights)` returns to `0` after every step, so after `total_weight` "
            "calls every server is selected EXACTLY `weight` times and the schedule repeats identically!\n"
            "4. Edge cases: empty or non-positive weights raise `ValueError`; single server; equal weights.\n"
            "5. Complexity: O(K) time per call and O(K) space."
        ),
        "code": (
            "from typing import Dict, List\n\n\n"
            "class SmoothWeightedRoundRobin:\n"
            '    """Nginx smooth weighted round-robin scheduler with exact periodic fairness."""\n\n'
            "    def __init__(self, weights: Dict[str, int]) -> None:\n"
            "        if not weights or any(w <= 0 for w in weights.values()):\n"
            "            raise ValueError('All weights must be positive and non-empty')\n"
            "        self._names: List[str] = list(weights.keys())\n"
            "        self._weights: List[int] = [weights[k] for k in self._names]\n"
            "        self._current: List[int] = [0] * len(self._names)\n"
            "        self._total = sum(self._weights)\n\n"
            "    def next_server(self) -> str:\n"
            "        best_idx = 0\n"
            "        best_val = -(10**18)\n"
            "        for i in range(len(self._names)):\n"
            "            val = self._current[i] + self._weights[i]\n"
            "            self._current[i] = val\n"
            "            if val > best_val:\n"
            "                best_val = val\n"
            "                best_idx = i\n"
            "        self._current[best_idx] -= self._total\n"
            "        return self._names[best_idx]\n"
        ),
    },
    {
        "task_id": "sys_circuit_breaker_fsm",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Deterministic Circuit Breaker State Machine (Closed / Open / Half-Open)",
        "prompt": (
            "Implement `CircuitBreaker(failure_threshold: int, recovery_timeout: float, half_open_successes: int = 1)` "
            "with injectable clock `now: float`:\n"
            "- `state(now: float) -> str`: `'closed'`, `'open'`, or `'half_open'`\n"
            "- `allow_request(now: float) -> bool`: True when closed/half_open, False when open\n"
            "- `record_success(now: float) -> None` and `record_failure(now: float) -> None`."
        ),
        "entrypoint": "CircuitBreaker",
        "reference_complexity": "O(1) time and space per operation",
        "tags": ["systems", "resilience", "circuit-breaker", "fsm"],
        "tests": [
            "cb = CircuitBreaker(2, 10.0, 2); assert cb.allow_request(0.0); cb.record_failure(1.0); assert cb.state(1.0) == 'closed'; cb.record_failure(2.0); assert cb.state(2.0) == 'open' and not cb.allow_request(5.0)",
            "cb = CircuitBreaker(2, 10.0, 2); cb.record_failure(1.0); cb.record_failure(2.0); assert cb.state(12.0) == 'half_open' and cb.allow_request(12.0); cb.record_success(12.5); assert cb.state(12.5) == 'half_open'; cb.record_success(13.0); assert cb.state(13.0) == 'closed'",
            "cb = CircuitBreaker(1, 5.0, 2); cb.record_failure(0.0); assert cb.state(5.0) == 'half_open'; cb.record_failure(5.1); assert cb.state(5.1) == 'open' and not cb.allow_request(9.0)",
        ],
        "reasoning": (
            "1. Model the 3-state resilience FSM cleanly without wall-clock coupling by passing `now: float`:\n"
            "   - `closed`: consecutive failures increment `_failures`; hitting `failure_threshold` trips to `open` "
            "recording `_opened_at = now`. Any success resets `_failures = 0`.\n"
            "   - `open`: blocks requests until `now - _opened_at >= recovery_timeout`, at which point it transitions "
            "lazily into `half_open` with `_successes = 0`.\n"
            "   - `half_open`: any single failure immediately re-opens (`_opened_at = now`); reaching "
            "`half_open_successes` consecutive successes closes the breaker cleanly.\n"
            "2. Centralizing the lazy `open -> half_open` transition in `_sync(now)` ensures `state()`, "
            "`allow_request()`, `record_success()`, and `record_failure()` always observe consistent state.\n"
            "3. Complexity: O(1) time and O(1) space."
        ),
        "code": (
            "class CircuitBreaker:\n"
            '    """Deterministic Closed / Open / Half-Open circuit breaker state machine."""\n\n'
            "    def __init__(\n"
            "        self,\n"
            "        failure_threshold: int,\n"
            "        recovery_timeout: float,\n"
            "        half_open_successes: int = 1,\n"
            "    ) -> None:\n"
            "        if failure_threshold <= 0 or recovery_timeout < 0 or half_open_successes <= 0:\n"
            "            raise ValueError('Invalid CircuitBreaker thresholds')\n"
            "        self._fail_thresh = failure_threshold\n"
            "        self._timeout = float(recovery_timeout)\n"
            "        self._half_ok_req = half_open_successes\n"
            "        self._state = 'closed'\n"
            "        self._failures = 0\n"
            "        self._half_successes = 0\n"
            "        self._opened_at = 0.0\n\n"
            "    def _sync(self, now: float) -> None:\n"
            "        if self._state == 'open' and (float(now) - self._opened_at) >= self._timeout:\n"
            "            self._state = 'half_open'\n"
            "            self._half_successes = 0\n\n"
            "    def state(self, now: float) -> str:\n"
            "        self._sync(now)\n"
            "        return self._state\n\n"
            "    def allow_request(self, now: float) -> bool:\n"
            "        self._sync(now)\n"
            "        return self._state != 'open'\n\n"
            "    def record_success(self, now: float) -> None:\n"
            "        self._sync(now)\n"
            "        if self._state == 'half_open':\n"
            "            self._half_successes += 1\n"
            "            if self._half_successes >= self._half_ok_req:\n"
            "                self._state = 'closed'\n"
            "                self._failures = 0\n"
            "                self._half_successes = 0\n"
            "        elif self._state == 'closed':\n"
            "            self._failures = 0\n\n"
            "    def record_failure(self, now: float) -> None:\n"
            "        self._sync(now)\n"
            "        if self._state == 'half_open':\n"
            "            self._state = 'open'\n"
            "            self._opened_at = float(now)\n"
            "            self._half_successes = 0\n"
            "        elif self._state == 'closed':\n"
            "            self._failures += 1\n"
            "            if self._failures >= self._fail_thresh:\n"
            "                self._state = 'open'\n"
            "                self._opened_at = float(now)\n"
        ),
    },
    {
        "task_id": "sys_mvcc_snapshot_kv",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "MVCC Snapshot-Isolated In-Memory Key-Value Store",
        "prompt": (
            "Implement `SnapshotKV` with monotonic integer transaction/version timestamps:\n"
            "- `put(key: str, val: str, ts: int) -> None` (appends version at strictly non-decreasing `ts`)\n"
            "- `delete(key: str, ts: int) -> None` (appends tombstone at `ts`)\n"
            "- `get(key: str, read_ts: int) -> str | None`: returns latest value with `version_ts <= read_ts`, "
            "or `None` if never written or latest visible version is a tombstone."
        ),
        "entrypoint": "SnapshotKV",
        "reference_complexity": "O(1) append write, O(log V) point-in-time read via bisect_right",
        "tags": ["databases", "mvcc", "binary-search", "versioning"],
        "tests": [
            "kv = SnapshotKV(); kv.put('k', 'v1', 1); kv.put('k', 'v2', 5); assert kv.get('k', 0) is None and kv.get('k', 1) == 'v1' and kv.get('k', 4) == 'v1' and kv.get('k', 5) == 'v2'",
            "kv = SnapshotKV(); kv.put('k', 'v1', 2); kv.delete('k', 6); kv.put('k', 'v3', 10); assert kv.get('k', 5) == 'v1' and kv.get('k', 6) is None and kv.get('k', 9) is None and kv.get('k', 10) == 'v3'",
            "kv = SnapshotKV(); kv.put('a', 'x', 3); kv.put('a', 'y', 3); assert kv.get('a', 3) == 'y'",
            "kv = SnapshotKV(); assert kv.get('missing', 100) is None",
        ],
        "reasoning": (
            "1. Multi-Version Concurrency Control (MVCC) keeps per-key parallel version arrays `timestamps` "
            "(sorted non-decreasing) and `values` (`Optional[str]`, where `None` denotes a delete tombstone).\n"
            "2. Point-in-time snapshot read `get(key, read_ts)`: run `idx = bisect_right(timestamps, read_ts) - 1`. "
            "If `idx < 0`, no version existed at or before `read_ts` -> return `None`. Otherwise return `values[idx]` "
            "(which automatically returns `None` if the latest visible entry is a tombstone!).\n"
            "3. Same-timestamp overwrite: if `timestamps[-1] == ts`, overwrite `values[-1]` in place so `timestamps` "
            "stays strictly increasing and latest write wins.\n"
            "4. Edge cases: reading before first write, reading after delete then re-put, missing keys.\n"
            "5. Complexity: O(1) write, O(log V) snapshot read, O(total versions) space."
        ),
        "code": (
            "from bisect import bisect_right\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class SnapshotKV:\n"
            '    """MVCC key-value store supporting O(log V) snapshot reads and tombstones."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._store: Dict[str, Tuple[List[int], List[Optional[str]]]] = {}\n\n"
            "    def _write(self, key: str, val: Optional[str], ts: int) -> None:\n"
            "        entry = self._store.get(key)\n"
            "        if entry is None:\n"
            "            self._store[key] = ([ts], [val])\n"
            "            return\n"
            "        times, vals = entry\n"
            "        if times and ts < times[-1]:\n"
            "            raise ValueError('Timestamps must be non-decreasing per key')\n"
            "        if times and times[-1] == ts:\n"
            "            vals[-1] = val\n"
            "        else:\n"
            "            times.append(ts)\n"
            "            vals.append(val)\n\n"
            "    def put(self, key: str, val: str, ts: int) -> None:\n"
            "        self._write(key, val, ts)\n\n"
            "    def delete(self, key: str, ts: int) -> None:\n"
            "        self._write(key, None, ts)\n\n"
            "    def get(self, key: str, read_ts: int) -> Optional[str]:\n"
            "        entry = self._store.get(key)\n"
            "        if entry is None:\n"
            "            return None\n"
            "        times, vals = entry\n"
            "        idx = bisect_right(times, read_ts) - 1\n"
            "        return None if idx < 0 else vals[idx]\n"
        ),
    },
    {
        "task_id": "sys_deadlock_bankers_safety",
        "category": "concurrency_scheduling",
        "difficulty": "medium",
        "title": "OS Banker's Algorithm Deadlock Safety Checker",
        "prompt": (
            "Given `available: list[int]` (free units of each resource type), `allocation: list[list[int]]` "
            "(currently held resources per process `0..P-1`), and `maximum: list[list[int]]` (maximum demand per "
            "process), return a valid safe execution order `[p_0, p_1, ...]` if the system is in a safe state, "
            "or `None` if unsafe (breaking ties by lowest process index)."
        ),
        "entrypoint": "bankers_safe_sequence",
        "reference_complexity": "O(P^2 * R) time, O(P * R) space",
        "tags": ["os", "concurrency", "deadlock", "bankers-algorithm"],
        "tests": [
            "assert bankers_safe_sequence([3, 3, 2], [[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]], [[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]]) == [1, 3, 0, 2, 4]",
            "assert bankers_safe_sequence([0, 0], [[1, 0], [0, 1]], [[1, 1], [1, 1]]) is None",
            "assert bankers_safe_sequence([1, 1], [], []) == []",
            "assert bankers_safe_sequence([1, 0], [[0, 1], [1, 0]], [[1, 1], [1, 1]]) == [0, 1]",
        ],
        "reasoning": (
            "1. Compute remaining need matrix `need[p][r] = maximum[p][r] - allocation[p][r]` for every process `p`. "
            "Initialize `work = list(available)` and `finished = [False] * P`.\n"
            "2. Repeatedly scan for the lowest unfinished process `p` whose entire need vector satisfies "
            "`all(need[p][r] <= work[r])`. Because completing a process only INCREASES `work` (releasing "
            "`allocation[p]`), greedily finishing any runnable process can never ruin safety (monotonicity!).\n"
            "3. If a full pass finds no runnable process while unfinished processes remain, the state is unsafe -> `None`.\n"
            "4. Edge cases: 0 processes -> `[]`, deadlock cycle -> `None`, tie-breaking by lowest process ID.\n"
            "5. Complexity: O(P^2 * R) time and O(P * R) space."
        ),
        "code": (
            "from typing import List, Optional\n\n\n"
            "def bankers_safe_sequence(\n"
            "    available: List[int],\n"
            "    allocation: List[List[int]],\n"
            "    maximum: List[List[int]],\n"
            ") -> Optional[List[int]]:\n"
            '    """Return deterministic safe process sequence via Banker algorithm, or None."""\n'
            "    p_count = len(allocation)\n"
            "    if p_count == 0:\n"
            "        return []\n"
            "    r_count = len(available)\n"
            "    need = [[maximum[i][j] - allocation[i][j] for j in range(r_count)] for i in range(p_count)]\n"
            "    work = list(available)\n"
            "    done = [False] * p_count\n"
            "    seq: List[int] = []\n\n"
            "    while len(seq) < p_count:\n"
            "        progressed = False\n"
            "        for p in range(p_count):\n"
            "            if not done[p] and all(need[p][r] <= work[r] for r in range(r_count)):\n"
            "                for r in range(r_count):\n"
            "                    work[r] += allocation[p][r]\n"
            "                done[p] = True\n"
            "                seq.append(p)\n"
            "                progressed = True\n"
            "                break\n"
            "        if not progressed:\n"
            "            return None\n"
            "    return seq\n"
        ),
    },
    {
        "task_id": "sys_cpu_task_cooldown_scheduler",
        "category": "concurrency_scheduling",
        "difficulty": "medium",
        "title": "Minimum CPU Intervals for Task Scheduling with Cooldown",
        "prompt": (
            "Given a list of task labels `tasks: list[str]` (1 unit CPU time each) and a non-negative integer "
            "cooldown `cooldown` requiring at least `cooldown` intervals between two executions of the same task "
            "label, return the minimum total CPU intervals (including idle slots) required to finish all tasks."
        ),
        "entrypoint": "min_scheduler_intervals",
        "reference_complexity": "O(n) time, O(unique tasks) space",
        "tags": ["scheduling", "greedy", "math", "concurrency"],
        "tests": [
            "assert min_scheduler_intervals([], 2) == 0",
            "assert min_scheduler_intervals(['A','A','A','B','B','B'], 2) == 8",
            "assert min_scheduler_intervals(['A','A','A','B','B','B'], 0) == 6",
            "assert min_scheduler_intervals(['A','A','A','A','A','A','B','C','D','E','F','G'], 2) == 16",
            "assert min_scheduler_intervals(['A','B','C','D'], 3) == 4",
        ],
        "reasoning": (
            "1. Simulating tick-by-tick with a heap costs O(T log K). A closed-form greedy lower bound achieves "
            "O(n) time with a tight constructive proof!\n"
            "2. Let `max_freq` be the highest count of any task label, and `max_count` be how many distinct task "
            "labels tie at `max_freq`. Arrange the `max_freq - 1` full frames of width `(cooldown + 1)` anchored "
            "by the most frequent tasks, followed by the final partial frame of `max_count` tasks -> "
            "`frame_span = (max_freq - 1) * (cooldown + 1) + max_count`.\n"
            "3. If remaining tasks overflow the idle gaps inside those frames, no idle slots are needed at all, "
            "so the exact answer is `max(len(tasks), frame_span)`!\n"
            "4. Edge cases: empty list -> 0, `cooldown == 0` -> `len(tasks)`, many distinct low-frequency tasks.\n"
            "5. Complexity: O(n) time and O(K) space."
        ),
        "code": (
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def min_scheduler_intervals(tasks: List[str], cooldown: int) -> int:\n"
            '    """Return minimum CPU cycles to finish all tasks respecting same-task cooldown."""\n'
            "    if not tasks:\n"
            "        return 0\n"
            "    if cooldown <= 0:\n"
            "        return len(tasks)\n"
            "    counts = Counter(tasks)\n"
            "    max_freq = max(counts.values())\n"
            "    max_count = sum(1 for v in counts.values() if v == max_freq)\n"
            "    frame_span = (max_freq - 1) * (cooldown + 1) + max_count\n"
            "    return len(tasks) if len(tasks) >= frame_span else frame_span\n"
        ),
    },
    {
        "task_id": "sys_huffman_coding_roundtrip",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Prefix-Free Huffman Encoder & Decoder Round-Trip",
        "prompt": (
            "Implement Huffman lossless compression `huffman_roundtrip(text: str)` returning "
            "`(bitstring, codes_dict, decoded_text)` where `codes_dict` maps each distinct character in `text` "
            "to its prefix-free binary code, `bitstring` is optimal minimum-length encoding, and `decoded_text == text`."
        ),
        "entrypoint": "huffman_roundtrip",
        "reference_complexity": "O(n + K log K) time, O(n) space",
        "tags": ["compression", "huffman", "heap", "prefix-code"],
        "tests": [
            "assert huffman_roundtrip('') == ('', {}, '')",
            "bits, codes, dec = huffman_roundtrip('aaaa'); assert dec == 'aaaa' and bits == '0000' and codes == {'a': '0'}",
            "bits, codes, dec = huffman_roundtrip('abracadabra'); assert dec == 'abracadabra' and len(bits) == 23",
            "bits, codes, dec = huffman_roundtrip('the quick brown fox jumps over the lazy dog'); assert dec == 'the quick brown fox jumps over the lazy dog' and all(not c1.startswith(c2) for k1, c1 in codes.items() for k2, c2 in codes.items() if k1 != k2)",
        ],
        "reasoning": (
            "1. Count character frequencies via `Counter(text)`. Special edge case: if `len(counts) == 1`, assign "
            "the lone symbol code `'0'` directly (otherwise a 1-node tree would assign the empty string `''`!).\n"
            "2. Build the optimal prefix tree via a min-heap of `(freq, tie_id, node)` merging the two lowest-frequency "
            "subtrees until one root remains. Including a monotonic `tie_id` guarantees determinism without ever "
            "comparing tree tuples.\n"
            "3. DFS the tree assigning `'0'` to left edges and `'1'` to right edges to produce `codes`. Encode by "
            "joining `codes[ch]`, and decode by walking the tree bit-by-bit back to leaves.\n"
            "4. Edge cases: empty string, single repeated character, multi-character strings (prefix-free invariant verified).\n"
            "5. Complexity: O(n + K log K) time and O(n) space."
        ),
        "code": (
            "import heapq\n"
            "from collections import Counter\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def huffman_roundtrip(text: str) -> Tuple[str, Dict[str, str], str]:\n"
            '    """Build optimal Huffman prefix codes, encode text, and decode losslessly."""\n'
            "    if not text:\n"
            "        return ('', {}, '')\n"
            "    counts = Counter(text)\n"
            "    if len(counts) == 1:\n"
            "        ch = next(iter(counts))\n"
            "        codes = {ch: '0'}\n"
            "        bits = '0' * len(text)\n"
            "        return (bits, codes, ch * len(bits))\n\n"
            "    heap: List[Tuple[int, int, Any]] = []\n"
            "    uid = 0\n"
            "    for ch, freq in sorted(counts.items()):\n"
            "        heapq.heappush(heap, (freq, uid, ch))\n"
            "        uid += 1\n"
            "    while len(heap) > 1:\n"
            "        f1, _i1, n1 = heapq.heappop(heap)\n"
            "        f2, _i2, n2 = heapq.heappop(heap)\n"
            "        heapq.heappush(heap, (f1 + f2, uid, (n1, n2)))\n"
            "        uid += 1\n\n"
            "    root = heap[0][2]\n"
            "    codes: Dict[str, str] = {}\n"
            "    stack: List[Tuple[Any, str]] = [(root, '')]\n"
            "    while stack:\n"
            "        node, prefix = stack.pop()\n"
            "        if isinstance(node, str):\n"
            "            codes[node] = prefix\n"
            "        else:\n"
            "            stack.append((node[1], prefix + '1'))\n"
            "            stack.append((node[0], prefix + '0'))\n\n"
            "    bitstring = ''.join(codes[ch] for ch in text)\n"
            "    decoded: List[str] = []\n"
            "    cur = root\n"
            "    for bit in bitstring:\n"
            "        cur = cur[0] if bit == '0' else cur[1]\n"
            "        if isinstance(cur, str):\n"
            "            decoded.append(cur)\n"
            "            cur = root\n"
            "    return (bitstring, codes, ''.join(decoded))\n"
        ),
    },
    {
        "task_id": "parser_semver_comparator",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "SemVer 2.0.0 Strict Parser & Precedence Comparator",
        "prompt": (
            "Implement `compare_semver(v1: str, v2: str) -> int` returning `-1`, `0`, or `1` strictly "
            "following Semantic Versioning 2.0.0 precedence rules: numeric `MAJOR.MINOR.PATCH`, optional "
            "`-prerelease` (dot-separated identifiers where numeric < alphanumeric, fewer fields < more fields, "
            "and any prerelease < release), ignoring `+build` metadata. Raise `ValueError` on invalid strings."
        ),
        "entrypoint": "compare_semver",
        "reference_complexity": "O(|v1| + |v2|) time and space",
        "tags": ["parser", "semver", "comparison"],
        "tests": [
            "assert compare_semver('1.0.0-alpha', '1.0.0-alpha.1') == -1",
            "assert compare_semver('1.0.0-alpha.1', '1.0.0-alpha.beta') == -1",
            "assert compare_semver('1.0.0-alpha.beta', '1.0.0-beta') == -1",
            "assert compare_semver('1.0.0-beta.2', '1.0.0-beta.11') == -1",
            "assert compare_semver('1.0.0-rc.1', '1.0.0') == -1",
            "assert compare_semver('1.2.3+build.1', '1.2.3+build.99') == 0",
        ],
        "reasoning": (
            "1. SemVer 2.0.0 precedence spec has several subtle rules:\n"
            "   - Build metadata (`+...`) MUST be ignored for precedence.\n"
            "   - Release (`pre is None`) ALWAYS outranks any prerelease of the same `(major, minor, patch)`.\n"
            "   - Comparing two prerelease identifier lists field-by-field: numeric-only identifiers compare as "
            "integers (`2 < 11`); non-numeric compare lexicographically; a numeric identifier ALWAYS has lower "
            "precedence than a non-numeric identifier (`1 < 'beta'`). If one is a prefix of the other, the "
            "shorter one has lower precedence.\n"
            "2. Validate strict syntax via regex (rejecting leading zeros on numeric core/prerelease fields).\n"
            "3. Edge cases: `+build` ignored, `beta.2 < beta.11`, `rc.1 < 1.0.0`, invalid versions raise `ValueError`.\n"
            "4. Complexity: O(|v1| + |v2|) time and space."
        ),
        "code": (
            "import re\n"
            "from typing import List, Optional, Tuple\n\n"
            "_SEMVER_RE = re.compile(\n"
            "    r'^(0|[1-9]\\d*)\\.(0|[1-9]\\d*)\\.(0|[1-9]\\d*)'\n"
            "    r'(?:-([0-9A-Za-z-]+(?:\\.[0-9A-Za-z-]+)*))?'\n"
            "    r'(?:\\+([0-9A-Za-z-]+(?:\\.[0-9A-Za-z-]+)*))?$'\n"
            ")\n\n\n"
            "def _parse_sv(ver: str) -> Tuple[Tuple[int, int, int], Optional[List[str]]]:\n"
            "    m = _SEMVER_RE.match(ver)\n"
            "    if not m:\n"
            "        raise ValueError(f'Invalid SemVer: {ver!r}')\n"
            "    core = (int(m.group(1)), int(m.group(2)), int(m.group(3)))\n"
            "    pre_raw = m.group(4)\n"
            "    if pre_raw is None:\n"
            "        return (core, None)\n"
            "    parts = pre_raw.split('.')\n"
            "    for p in parts:\n"
            "        if p.isdigit() and len(p) > 1 and p[0] == '0':\n"
            "            raise ValueError(f'Leading zero in numeric prerelease: {p!r}')\n"
            "    return (core, parts)\n\n\n"
            "def compare_semver(v1: str, v2: str) -> int:\n"
            '    """Compare two SemVer 2.0.0 strings returning -1, 0, or 1."""\n'
            "    c1, p1 = _parse_sv(v1)\n"
            "    c2, p2 = _parse_sv(v2)\n"
            "    if c1 != c2:\n"
            "        return -1 if c1 < c2 else 1\n"
            "    if p1 is None and p2 is None:\n"
            "        return 0\n"
            "    if p1 is None:\n"
            "        return 1\n"
            "    if p2 is None:\n"
            "        return -1\n"
            "    for a, b in zip(p1, p2):\n"
            "        if a == b:\n"
            "            continue\n"
            "        a_num, b_num = a.isdigit(), b.isdigit()\n"
            "        if a_num and b_num:\n"
            "            return -1 if int(a) < int(b) else 1\n"
            "        if a_num != b_num:\n"
            "            return -1 if a_num else 1\n"
            "        return -1 if a < b else 1\n"
            "    if len(p1) == len(p2):\n"
            "        return 0\n"
            "    return -1 if len(p1) < len(p2) else 1\n"
        ),
    },
    {
        "task_id": "parser_cron_field_expander",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Standard 5-Field Cron Expression Matcher",
        "prompt": (
            "Implement `cron_matches(expr: str, minute: int, hour: int, dom: int, month: int, dow: int) -> bool` "
            "parsing standard 5-field cron expressions (`min hour dom month dow`) supporting `*`, lists `a,b`, "
            "ranges `a-b`, and steps `*/s` or `a-b/s` (`dow` in `0..6` with `7` normalized to `0`)."
        ),
        "entrypoint": "cron_matches",
        "reference_complexity": "O(field range) time and space",
        "tags": ["parser", "cron", "scheduling"],
        "tests": [
            "assert cron_matches('*/15 9-17 * * 1-5', 30, 10, 12, 6, 3) is True",
            "assert cron_matches('*/15 9-17 * * 1-5', 31, 10, 12, 6, 3) is False",
            "assert cron_matches('0 0 1,15 * *', 0, 0, 15, 12, 2) is True",
            "assert cron_matches('5-25/10 * * * 7', 15, 3, 1, 1, 0) is True",
            "assert cron_matches('0 12 * 1-6/2 *', 0, 12, 5, 4, 1) is False",
        ],
        "reasoning": (
            "1. Split the cron string into exactly 5 whitespace-separated fields with bounds: "
            "`minute (0..59)`, `hour (0..23)`, `dom (1..31)`, `month (1..12)`, `dow (0..7 -> 7 maps to 0)`.\n"
            "2. Parse each field by splitting on `','`; for each comma item split optional `'/step'`, then parse "
            "base as `'*'` -> `(lo, hi)`, `'a-b'` -> `(a, b)`, or single `'a'` -> `(a, a)` (or `(a, hi)` if stepped).\n"
            "3. Validate bounds and `step > 0` so malformed expressions raise `ValueError` cleanly.\n"
            "4. Normalize `7 -> 0` for Sunday in the `dow` field.\n"
            "5. Complexity: Bounded by max field width (<= 60) -> O(1) effective time and space."
        ),
        "code": (
            "from typing import Set\n\n\n"
            "def _expand_field(spec: str, lo: int, hi: int, is_dow: bool = False) -> Set[int]:\n"
            "    out: Set[int] = set()\n"
            "    for part in spec.split(','):\n"
            "        if '/' in part:\n"
            "            base, step_s = part.split('/', 1)\n"
            "            step = int(step_s)\n"
            "            if step <= 0:\n"
            "                raise ValueError('Step must be positive')\n"
            "        else:\n"
            "            base, step = part, 1\n"
            "        if base == '*':\n"
            "            start, end = lo, hi\n"
            "        elif '-' in base:\n"
            "            a_s, b_s = base.split('-', 1)\n"
            "            start, end = int(a_s), int(b_s)\n"
            "        else:\n"
            "            start = int(base)\n"
            "            end = hi if '/' in part else start\n"
            "        if start < lo or end > hi or start > end:\n"
            "            raise ValueError(f'Field value out of bounds [{lo}, {hi}]: {part!r}')\n"
            "        for v in range(start, end + 1, step):\n"
            "            out.add(0 if (is_dow and v == 7) else v)\n"
            "    return out\n\n\n"
            "def cron_matches(\n"
            "    expr: str,\n"
            "    minute: int,\n"
            "    hour: int,\n"
            "    dom: int,\n"
            "    month: int,\n"
            "    dow: int,\n"
            ") -> bool:\n"
            '    """Return True if timestamp fields match a standard 5-field cron expression."""\n'
            "    parts = expr.strip().split()\n"
            "    if len(parts) != 5:\n"
            "        raise ValueError('Cron expression must have exactly 5 fields')\n"
            "    mins = _expand_field(parts[0], 0, 59)\n"
            "    hrs = _expand_field(parts[1], 0, 23)\n"
            "    doms = _expand_field(parts[2], 1, 31)\n"
            "    months = _expand_field(parts[3], 1, 12)\n"
            "    dows = _expand_field(parts[4], 0, 7, is_dow=True)\n"
            "    norm_dow = 0 if dow == 7 else dow\n"
            "    return (minute in mins) and (hour in hrs) and (dom in doms) and (month in months) and (norm_dow in dows)\n"
        ),
    },
    {
        "task_id": "sys_trie_http_router",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Radix/Segment HTTP Path Router with `:param` & `*wildcard` Matching",
        "prompt": (
            "Implement `HTTPRouter` supporting:\n"
            "- `add_route(pattern: str, handler: str) -> None` (segments may be static like `'users'`, "
            "parameter like `':id'`, or trailing wildcard `'*path'`)\n"
            "- `match(path: str) -> tuple[str, dict[str, str]] | None`: matches with strict precedence "
            "`static > :param > *wildcard`, returning `(handler, params_dict)` or `None`."
        ),
        "entrypoint": "HTTPRouter",
        "reference_complexity": "O(path segments) insert and lookup, O(routes * segments) space",
        "tags": ["systems", "http-router", "trie", "web"],
        "tests": [
            "r = HTTPRouter(); r.add_route('/users/:id', 'user_detail'); r.add_route('/users/me', 'current_user'); assert r.match('/users/me') == ('current_user', {}) and r.match('/users/42') == ('user_detail', {'id': '42'})",
            "r = HTTPRouter(); r.add_route('/files/*filepath', 'serve_file'); assert r.match('/files/a/b/c.txt') == ('serve_file', {'filepath': 'a/b/c.txt'})",
            "r = HTTPRouter(); r.add_route('/', 'home'); assert r.match('/') == ('home', {}) and r.match('/missing') is None",
            "r = HTTPRouter(); r.add_route('/api/:ver/items/:id', 'get_item'); assert r.match('/api/v2/items/99') == ('get_item', {'ver': 'v2', 'id': '99'})",
        ],
        "reasoning": (
            "1. Represent the route table as a segment Trie where each node holds: `static_children: dict[str, Node]`, "
            "`param_child: tuple[str, Node] | None`, `wildcard: tuple[str, str] | None` `(param_name, handler)`, "
            "and `handler: str | None`.\n"
            "2. Precedence DFS at segment index `i`: try (1) exact static match first, (2) `:param` child with "
            "backtracking if the static subtree fails to match a complete route, (3) `*wildcard` capturing the "
            "joined remaining segments `'/' .join(segs[i:])`.\n"
            "3. Normalize leading/trailing slashes via `[s for s in path.strip('/').split('/') if s]` so `'/'` maps cleanly to `[]`.\n"
            "4. Edge cases: root path `'/'`, static shadowing param (`/users/me` vs `/users/:id`), nested wildcards.\n"
            "5. Complexity: O(depth) lookup on typical routes, O(total segments) space."
        ),
        "code": (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class _RouteNode:\n"
            "    __slots__ = ('static', 'param_name', 'param_node', 'wild_name', 'wild_handler', 'handler')\n\n"
            "    def __init__(self) -> None:\n"
            "        self.static: Dict[str, _RouteNode] = {}\n"
            "        self.param_name: Optional[str] = None\n"
            "        self.param_node: Optional[_RouteNode] = None\n"
            "        self.wild_name: Optional[str] = None\n"
            "        self.wild_handler: Optional[str] = None\n"
            "        self.handler: Optional[str] = None\n\n\n"
            "class HTTPRouter:\n"
            '    """Segment-trie HTTP router with static > :param > *wildcard precedence."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._root = _RouteNode()\n\n"
            "    @staticmethod\n"
            "    def _split(path: str) -> List[str]:\n"
            "        return [s for s in path.strip('/').split('/') if s]\n\n"
            "    def add_route(self, pattern: str, handler: str) -> None:\n"
            "        segs = self._split(pattern)\n"
            "        node = self._root\n"
            "        for seg in segs:\n"
            "            if seg.startswith('*'):\n"
            "                node.wild_name = seg[1:]\n"
            "                node.wild_handler = handler\n"
            "                return\n"
            "            if seg.startswith(':'):\n"
            "                if node.param_node is None:\n"
            "                    node.param_name = seg[1:]\n"
            "                    node.param_node = _RouteNode()\n"
            "                node = node.param_node\n"
            "            else:\n"
            "                nxt = node.static.get(seg)\n"
            "                if nxt is None:\n"
            "                    nxt = _RouteNode()\n"
            "                    node.static[seg] = nxt\n"
            "                node = nxt\n"
            "        node.handler = handler\n\n"
            "    def match(self, path: str) -> Optional[Tuple[str, Dict[str, str]]]:\n"
            "        segs = self._split(path)\n"
            "        params: Dict[str, str] = {}\n\n"
            "        def dfs(node: _RouteNode, idx: int) -> Optional[str]:\n"
            "            if idx == len(segs):\n"
            "                if node.handler is not None:\n"
            "                    return node.handler\n"
            "                if node.wild_handler is not None and node.wild_name is not None:\n"
            "                    params[node.wild_name] = ''\n"
            "                    return node.wild_handler\n"
            "                return None\n"
            "            seg = segs[idx]\n"
            "            st_child = node.static.get(seg)\n"
            "            if st_child is not None:\n"
            "                hit = dfs(st_child, idx + 1)\n"
            "                if hit is not None:\n"
            "                    return hit\n"
            "            if node.param_node is not None and node.param_name is not None:\n"
            "                params[node.param_name] = seg\n"
            "                hit = dfs(node.param_node, idx + 1)\n"
            "                if hit is not None:\n"
            "                    return hit\n"
            "                del params[node.param_name]\n"
            "            if node.wild_handler is not None and node.wild_name is not None:\n"
            "                params[node.wild_name] = '/'.join(segs[idx:])\n"
            "                return node.wild_handler\n"
            "            return None\n\n"
            "        h = dfs(self._root, 0)\n"
            "        return (h, params) if h is not None else None\n"
        ),
    },
    {
        "task_id": "sys_dependency_resolver_semver",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "Backtracking Package Version Dependency Resolver",
        "prompt": (
            "Given `catalog: dict[str, dict[int, list[tuple[str, int, int]]]]` mapping each package name to "
            "`{version: [(dep_pkg, min_ver, max_ver), ...]}` (inclusive version bounds) and `roots: list[tuple[str, int, int]]`, "
            "return a dict `{pkg: version}` satisfying all transitive constraints (preferring the HIGHEST valid "
            "version of each package), or `None` if no consistent resolution exists."
        ),
        "entrypoint": "resolve_dependencies",
        "reference_complexity": "Exponential worst-case, fast with constraint propagation + MRV",
        "tags": ["package-manager", "backtracking", "sat", "systems"],
        "tests": [
            "cat = {'app': {2: [('lib', 2, 2)], 1: [('lib', 1, 1)]}, 'lib': {2: [('core', 2, 2)], 1: [('core', 1, 1)]}, 'core': {1: []}}; assert resolve_dependencies(cat, [('app', 1, 2)]) == {'app': 1, 'lib': 1, 'core': 1}",
            "cat = {'a': {2: [('b', 1, 2), ('c', 1, 2)]}, 'b': {2: [('d', 2, 2)], 1: [('d', 1, 1)]}, 'c': {2: [('d', 1, 1)]}, 'd': {2: [], 1: []}}; assert resolve_dependencies(cat, [('a', 2, 2)]) == {'a': 2, 'b': 1, 'c': 2, 'd': 1}",
            "cat = {'a': {1: [('b', 2, 2)]}, 'b': {1: []}}; assert resolve_dependencies(cat, [('a', 1, 1)]) is None",
            "assert resolve_dependencies({}, []) == {}",
        ],
        "reasoning": (
            "1. Package version resolution is NP-complete in general (PubGrub/SAT). We model it as backtracking "
            "search over `(chosen_versions, pending_constraints)`.\n"
            "2. At each step, verify every constraint `(pkg, lo, hi)` on already-chosen packages (fail fast if "
            "violated). Pick the next unresolved package from pending constraints, intersect all its `[lo, hi]` "
            "bounds, and try available catalog versions in DESCENDING order (preferring newest valid versions).\n"
            "3. When trying `pkg = v`, append `catalog[pkg][v]`'s transitive constraints and recurse. Backtrack "
            "cleanly if a downstream conflict (diamond dependency mismatch) occurs!\n"
            "4. Edge cases: empty roots -> `{}`, missing dependency package -> `None`, diamond conflict forcing downgrade.\n"
            "5. Complexity: Worst-case exponential in diamond conflicts, fast via immediate bound intersection."
        ),
        "code": (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def resolve_dependencies(\n"
            "    catalog: Dict[str, Dict[int, List[Tuple[str, int, int]]]],\n"
            "    roots: List[Tuple[str, int, int]],\n"
            ") -> Optional[Dict[str, int]]:\n"
            '    """Resolve transitive package version constraints preferring highest versions."""\n'
            "    def backtrack(\n"
            "        chosen: Dict[str, int],\n"
            "        constraints: List[Tuple[str, int, int]],\n"
            "    ) -> Optional[Dict[str, int]]:\n"
            "        unresolved: Dict[str, Tuple[int, int]] = {}\n"
            "        for pkg, lo, hi in constraints:\n"
            "            if pkg in chosen:\n"
            "                if not (lo <= chosen[pkg] <= hi):\n"
            "                    return None\n"
            "            else:\n"
            "                if pkg in unresolved:\n"
            "                    ulo, uhi = unresolved[pkg]\n"
            "                    nlo, nhi = max(ulo, lo), min(uhi, hi)\n"
            "                    if nlo > nhi:\n"
            "                        return None\n"
            "                    unresolved[pkg] = (nlo, nhi)\n"
            "                else:\n"
            "                    unresolved[pkg] = (lo, hi)\n"
            "        if not unresolved:\n"
            "            return dict(chosen)\n\n"
            "        # Pick unresolved package with fewest valid candidates (MRV heuristic)\n"
            "        best_pkg = ''\n"
            "        best_cands: Optional[List[int]] = None\n"
            "        for pkg, (lo, hi) in unresolved.items():\n"
            "            vers = sorted((v for v in catalog.get(pkg, {}) if lo <= v <= hi), reverse=True)\n"
            "            if not vers:\n"
            "                return None\n"
            "            if best_cands is None or len(vers) < len(best_cands):\n"
            "                best_pkg = pkg\n"
            "                best_cands = vers\n\n"
            "        assert best_cands is not None\n"
            "        for v in best_cands:\n"
            "            chosen[best_pkg] = v\n"
            "            res = backtrack(chosen, constraints + catalog[best_pkg][v])\n"
            "            if res is not None:\n"
            "                return res\n"
            "            del chosen[best_pkg]\n"
            "        return None\n\n"
            "    return backtrack({}, list(roots))\n"
        ),
    },
    {
        "task_id": "sys_lsm_memtable_compaction",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "LSM-Tree Multi-Level SSTable Compaction (K-Way Tombstone Merge)",
        "prompt": (
            "Given a list of sorted SSTable levels `tables` ordered from NEWEST (index 0) to OLDEST, where "
            "each table is a sorted list of `(key: str, value: str | None)` tuples (`None` is a delete tombstone), "
            "and `drop_tombstones: bool` (True when compacting into the bottommost level), merge all tables "
            "into one sorted SSTable keeping only the newest value per key in O(N log K) time."
        ),
        "entrypoint": "compact_sstables",
        "reference_complexity": "O(N log K) time, O(K) heap space",
        "tags": ["databases", "lsm-tree", "compaction", "heap"],
        "tests": [
            "assert compact_sstables([], True) == []",
            "t0 = [('a', 'new'), ('b', None), ('d', '4')]; t1 = [('a', 'old'), ('b', '2'), ('c', '3')]; assert compact_sstables([t0, t1], True) == [('a', 'new'), ('c', '3'), ('d', '4')]",
            "t0 = [('b', None)]; t1 = [('b', '2')]; assert compact_sstables([t0, t1], False) == [('b', None)]",
            "assert compact_sstables([[('k', 'v1')], [('k', 'v2')], [('k', 'v3')]], True) == [('k', 'v1')]",
        ],
        "reasoning": (
            "1. LSM-tree compaction merges K sorted runs while respecting recency priority: level `0` beats level `1`, "
            "which beats level `2`, etc.\n"
            "2. Seed a min-heap with `(key, table_idx, entry_idx, value)` for each non-empty table. Because `table_idx` "
            "is the second tuple element, ties on equal `key` ALWAYS pop the newest table FIRST!\n"
            "3. Track `last_key`: ignore any popped entry with `key == last_key` (shadowed by a newer version or "
            "tombstone). When `key != last_key`, emit `(key, value)` unless `value is None and drop_tombstones`.\n"
            "4. Edge cases: empty tables, bottommost vs intermediate compaction (`drop_tombstones`), all keys deleted.\n"
            "5. Complexity: O(N log K) time and O(K) auxiliary heap space."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def compact_sstables(\n"
            "    tables: List[List[Tuple[str, Optional[str]]]],\n"
            "    drop_tombstones: bool = False,\n"
            ") -> List[Tuple[str, Optional[str]]]:\n"
            '    """K-way merge sorted SSTables (newest first), optionally dropping tombstones."""\n'
            "    heap: List[Tuple[str, int, int, Optional[str]]] = []\n"
            "    for ti, tbl in enumerate(tables):\n"
            "        if tbl:\n"
            "            k, v = tbl[0]\n"
            "            heapq.heappush(heap, (k, ti, 0, v))\n\n"
            "    out: List[Tuple[str, Optional[str]]] = []\n"
            "    last_key: Optional[str] = None\n"
            "    while heap:\n"
            "        k, ti, ei, val = heapq.heappop(heap)\n"
            "        nxt = ei + 1\n"
            "        if nxt < len(tables[ti]):\n"
            "            nk, nv = tables[ti][nxt]\n"
            "            heapq.heappush(heap, (nk, ti, nxt, nv))\n"
            "        if k == last_key:\n"
            "            continue\n"
            "        last_key = k\n"
            "        if val is None and drop_tombstones:\n"
            "            continue\n"
            "        out.append((k, val))\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "sys_merkle_tree_proof",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "SHA-256 Merkle Tree Root, Inclusion Proof & Verifier",
        "prompt": (
            "Implement `merkle_prove_and_verify(leaves: list[str], index: int) -> tuple[str, list[tuple[str, str]], bool]` "
            "that builds a binary SHA-256 Merkle tree (duplicating the last node on odd-sized levels, domain-separated "
            "leaf prefix `0x00` and internal prefix `0x01`), generates the authentication proof `[(side, sibling_hex), ...]` "
            "for `leaves[index]`, and verifies it back to the root hash."
        ),
        "entrypoint": "merkle_prove_and_verify",
        "reference_complexity": "O(n) build, O(log n) proof size & verification",
        "tags": ["cryptography", "merkle-tree", "verification", "hashing"],
        "tests": [
            "root, proof, ok = merkle_prove_and_verify(['a', 'b', 'c', 'd'], 2); assert ok is True and len(proof) == 2 and len(root) == 64",
            "root, proof, ok = merkle_prove_and_verify(['tx1', 'tx2', 'tx3'], 2); assert ok is True and len(proof) == 2",
            "root, proof, ok = merkle_prove_and_verify(['only'], 0); assert ok is True and proof == []",
            "r1, _, ok1 = merkle_prove_and_verify(['a', 'b', 'c'], 0); r2, _, ok2 = merkle_prove_and_verify(['a', 'b', 'c'], 1); assert ok1 and ok2 and r1 == r2",
        ],
        "reasoning": (
            "1. Domain separation (RFC 6962 style) hashes leaves with `sha256(b'\\x00' + leaf_bytes)` and internal "
            "nodes with `sha256(b'\\x01' + left_bytes + right_bytes)`, preventing second-preimage tree-extension attacks!\n"
            "2. Build levels bottom-up; on any level with odd length > 1, pair the final node with itself.\n"
            "3. Track `idx` upward: if `idx` is even, sibling is `('R', level[idx + 1])`; if odd, sibling is "
            "`('L', level[idx - 1])`; advance `idx //= 2`.\n"
            "4. Verifier starts from `_hash_leaf(leaves[index])` and folds `(side, sib)` with `_hash_node` until "
            "checking equality with `root`.\n"
            "5. Edge cases: single leaf (empty proof, root == leaf hash), odd leaf counts, invalid index raises `IndexError`.\n"
            "6. Complexity: O(n) tree build, O(log n) proof length and verify time."
        ),
        "code": (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def _h_leaf(data: str) -> bytes:\n"
            "    return hashlib.sha256(b'\\x00' + data.encode('utf-8')).digest()\n\n\n"
            "def _h_node(left: bytes, right: bytes) -> bytes:\n"
            "    return hashlib.sha256(b'\\x01' + left + right).digest()\n\n\n"
            "def merkle_prove_and_verify(\n"
            "    leaves: List[str],\n"
            "    index: int,\n"
            ") -> Tuple[str, List[Tuple[str, str]], bool]:\n"
            '    """Build domain-separated SHA-256 Merkle tree, emit proof, and verify it."""\n'
            "    if not leaves or not (0 <= index < len(leaves)):\n"
            "        raise IndexError('Invalid leaf index')\n"
            "    level = [_h_leaf(x) for x in leaves]\n"
            "    proof: List[Tuple[str, str]] = []\n"
            "    idx = index\n\n"
            "    while len(level) > 1:\n"
            "        if len(level) % 2 == 1:\n"
            "            level.append(level[-1])\n"
            "        if idx % 2 == 0:\n"
            "            proof.append(('R', level[idx + 1].hex()))\n"
            "        else:\n"
            "            proof.append(('L', level[idx - 1].hex()))\n"
            "        level = [_h_node(level[i], level[i + 1]) for i in range(0, len(level), 2)]\n"
            "        idx //= 2\n\n"
            "    root_hex = level[0].hex()\n"
            "    cur = _h_leaf(leaves[index])\n"
            "    for side, sib_hex in proof:\n"
            "        sib = bytes.fromhex(sib_hex)\n"
            "        cur = _h_node(cur, sib) if side == 'R' else _h_node(sib, cur)\n"
            "    return (root_hex, proof, cur.hex() == root_hex)\n"
        ),
    },
    {
        "task_id": "sys_g_counter_pn_crdt",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "State-Based PN-Counter CRDT (Commutative, Associative, Idempotent Merge)",
        "prompt": (
            "Implement a state-based `PNCounter` CRDT supporting `increment(node, delta=1)`, `decrement(node, delta=1)`, "
            "`value() -> int`, and `merge(other: PNCounter) -> PNCounter` returning a new merged counter whose "
            "merge operation is strictly commutative, associative, and idempotent."
        ),
        "entrypoint": "PNCounter",
        "reference_complexity": "O(N) merge and value where N = number of replicas",
        "tags": ["distributed-systems", "crdt", "eventual-consistency"],
        "tests": [
            "a = PNCounter(); b = PNCounter(); a.increment('n1', 5); b.increment('n2', 3); b.decrement('n2', 1); m1 = a.merge(b); m2 = b.merge(a); assert m1.value() == 7 and m2.value() == 7",
            "a = PNCounter(); a.increment('n1', 4); b = a.merge(a); assert b.value() == 4",
            "a = PNCounter(); a.increment('n1', 10); b = a.merge(PNCounter()); a.decrement('n1', 3); b.increment('n2', 2); m = a.merge(b); assert m.value() == 9",
            "c = PNCounter(); c.decrement('n1', 5); assert c.value() == -5",
        ],
        "reasoning": (
            "1. A G-Counter only allows monotonic increments so `max` per replica forms a join-semilattice. "
            "A PN-Counter pairs TWO G-Counters `P` (positive increments) and `N` (negative decrements), defining "
            "`value() = sum(P.values()) - sum(N.values())`.\n"
            "2. Merging two PN-Counters takes the coordinate-wise `max` for every replica ID in `P` and in `N`. "
            "Because `max` is commutative, associative, and idempotent, replicas converge identically regardless "
            "of message duplication, reordering, or network partitions!\n"
            "3. Guard `delta >= 0` in `increment`/`decrement` so neither vector can ever decrease (preserving monotonicity).\n"
            "4. Edge cases: negative total values, self-merge idempotency, disjoint replica sets.\n"
            "5. Complexity: O(replicas) time and space."
        ),
        "code": (
            "from typing import Dict\n\n\n"
            "class PNCounter:\n"
            '    """State-based Positive-Negative Counter CRDT with semilattice merge."""\n\n'
            "    def __init__(\n"
            "        self,\n"
            "        pos: Dict[str, int] | None = None,\n"
            "        neg: Dict[str, int] | None = None,\n"
            "    ) -> None:\n"
            "        self._p: Dict[str, int] = dict(pos or {})\n"
            "        self._n: Dict[str, int] = dict(neg or {})\n\n"
            "    def increment(self, node: str, delta: int = 1) -> None:\n"
            "        if delta < 0:\n"
            "            raise ValueError('delta must be non-negative')\n"
            "        self._p[node] = self._p.get(node, 0) + delta\n\n"
            "    def decrement(self, node: str, delta: int = 1) -> None:\n"
            "        if delta < 0:\n"
            "            raise ValueError('delta must be non-negative')\n"
            "        self._n[node] = self._n.get(node, 0) + delta\n\n"
            "    def value(self) -> int:\n"
            "        return sum(self._p.values()) - sum(self._n.values())\n\n"
            "    def merge(self, other: 'PNCounter') -> 'PNCounter':\n"
            "        merged_p = {\n"
            "            k: max(self._p.get(k, 0), other._p.get(k, 0))\n"
            "            for k in (self._p.keys() | other._p.keys())\n"
            "        }\n"
            "        merged_n = {\n"
            "            k: max(self._n.get(k, 0), other._n.get(k, 0))\n"
            "            for k in (self._n.keys() | other._n.keys())\n"
            "        }\n"
            "        return PNCounter(merged_p, merged_n)\n"
        ),
    },
    {
        "task_id": "parser_bpe_tokenizer_train",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Byte-Pair Encoding (BPE) Subword Merge Trainer & Encoder",
        "prompt": (
            "Implement `bpe_train_and_encode(corpus: list[str], num_merges: int, target: str) -> tuple[list[tuple[str, str]], list[str]]` "
            "that trains `num_merges` deterministic BPE merges on character-tokenized words in `corpus` (breaking "
            "frequency ties lexicographically by pair) and applies the learned merges in order to `target`."
        ),
        "entrypoint": "bpe_train_and_encode",
        "reference_complexity": "O(num_merges * total_tokens) time",
        "tags": ["nlp", "bpe", "tokenizer", "ml-infra"],
        "tests": [
            "merges, enc = bpe_train_and_encode(['low', 'low', 'lowest', 'newer', 'wider'], 3, 'lowest'); assert len(merges) == 3 and ''.join(enc) == 'lowest' and len(enc) < len('lowest')",
            "merges, enc = bpe_train_and_encode(['aaaa', 'aa'], 2, 'aaaa'); assert merges == [('a', 'a'), ('aa', 'aa')] and enc == ['aaaa']",
            "merges, enc = bpe_train_and_encode(['hi'], 5, 'hi'); assert merges == [('h', 'i')] and enc == ['hi']",
            "merges, enc = bpe_train_and_encode([], 3, 'abc'); assert merges == [] and enc == ['a', 'b', 'c']",
        ],
        "reasoning": (
            "1. Aggregate identical corpus words via `Counter(corpus)` so repeated words are only scanned once "
            "per merge round while weighting pair counts by word frequency.\n"
            "2. Each round: count adjacent symbol pairs across all active vocab entries; pick the highest-frequency "
            "pair (tie-breaking by smallest lexicographical tuple `(-freq, pair)` for 100% determinism). Stop early "
            "if no adjacent pairs remain.\n"
            "3. Merge left-to-right non-overlapping occurrences of `(a, b) -> a + b` across both the training vocab "
            "and finally across `list(target)` in the exact learned merge order.\n"
            "4. Edge cases: empty corpus, `num_merges` exceeding possible merges, overlapping repeats like `'aaaa'`.\n"
            "5. Complexity: O(num_merges * sum(unique_word_lengths)) time."
        ),
        "code": (
            "from collections import Counter\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def _merge_seq(seq: Tuple[str, ...], pair: Tuple[str, str]) -> Tuple[str, ...]:\n"
            "    a, b = pair\n"
            "    merged = a + b\n"
            "    out: List[str] = []\n"
            "    i = 0\n"
            "    n = len(seq)\n"
            "    while i < n:\n"
            "        if i + 1 < n and seq[i] == a and seq[i + 1] == b:\n"
            "            out.append(merged)\n"
            "            i += 2\n"
            "        else:\n"
            "            out.append(seq[i])\n"
            "            i += 1\n"
            "    return tuple(out)\n\n\n"
            "def bpe_train_and_encode(\n"
            "    corpus: List[str],\n"
            "    num_merges: int,\n"
            "    target: str,\n"
            ") -> Tuple[List[Tuple[str, str]], List[str]]:\n"
            '    """Train deterministic BPE subword merges and encode target string."""\n'
            "    vocab: Dict[Tuple[str, ...], int] = {}\n"
            "    for word, freq in Counter(corpus).items():\n"
            "        if word:\n"
            "            vocab[tuple(word)] = freq\n\n"
            "    merges: List[Tuple[str, str]] = []\n"
            "    for _ in range(max(0, num_merges)):\n"
            "        pair_counts: Counter[Tuple[str, str]] = Counter()\n"
            "        for seq, freq in vocab.items():\n"
            "            for i in range(len(seq) - 1):\n"
            "                pair_counts[(seq[i], seq[i + 1])] += freq\n"
            "        if not pair_counts:\n"
            "            break\n"
            "        best_pair = min(pair_counts.keys(), key=lambda p: (-pair_counts[p], p))\n"
            "        merges.append(best_pair)\n"
            "        vocab = {_merge_seq(seq, best_pair): freq for seq, freq in vocab.items()}\n\n"
            "    encoded = tuple(target)\n"
            "    for pair in merges:\n"
            "        encoded = _merge_seq(encoded, pair)\n"
            "    return (merges, list(encoded))\n"
        ),
    },
    {
        "task_id": "sys_kv_cache_paged_attention_allocator",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "vLLM-Style Paged KV-Cache Block Allocator with Copy-on-Write Fork",
        "prompt": (
            "Implement `PagedBlockAllocator(num_blocks: int)` for LLM KV-cache paging supporting:\n"
            "- `allocate(count: int) -> list[int]`: allocate `count` free physical block IDs (raise `MemoryError` if insufficient)\n"
            "- `fork_blocks(block_ids: list[int]) -> list[int]`: share physical blocks via reference counting (O(len))\n"
            "- `cow_write(block_id: int) -> int`: if `refcount[block_id] == 1` return it in-place; else decrement refcount and allocate a fresh physical block ID\n"
            "- `free(block_ids: list[int]) -> None`: decrement refcounts and return blocks reaching 0 to the free pool\n"
            "- `free_count() -> int`: current number of free physical blocks."
        ),
        "entrypoint": "PagedBlockAllocator",
        "reference_complexity": "O(1) per block op, O(num_blocks) space",
        "tags": ["ml-infra", "vllm", "paged-attention", "cow", "allocator"],
        "tests": [
            "a = PagedBlockAllocator(4); b = a.allocate(2); assert len(b) == 2 and a.free_count() == 2",
            "a = PagedBlockAllocator(4); b = a.allocate(2); forked = a.fork_blocks(b); assert forked == b and a.free_count() == 2; new_blk = a.cow_write(forked[0]); assert new_blk != forked[0] and a.free_count() == 1",
            "a = PagedBlockAllocator(3); b = a.allocate(2); f = a.fork_blocks(b); a.free(b); assert a.free_count() == 1; a.free(f); assert a.free_count() == 3",
            "a = PagedBlockAllocator(2); b = a.allocate(2); assert a.cow_write(b[0]) == b[0]",
            "a = PagedBlockAllocator(1);\ntry:\n    a.allocate(2)\n    assert False\nexcept MemoryError:\n    pass",
        ],
        "reasoning": (
            "1. vLLM's PagedAttention eliminates KV-cache fragmentation and enables zero-copy beam search / parallel "
            "sampling by mapping logical token blocks to fixed-size physical blocks with reference counts.\n"
            "2. Maintain a free stack `_free` (LIFO list for O(1) pop/append) and `_refcount = [0] * num_blocks`.\n"
            "3. `allocate(count)` checks `len(_free) < count` BEFORE popping so failed allocations are strictly atomic "
            "(never leaking half-allocated blocks on `MemoryError`!).\n"
            "4. `cow_write(block_id)`: if `_refcount[block_id] == 1`, mutate in place (0 extra blocks!). If `> 1`, "
            "allocate a fresh block first (atomic check!), decrement the shared block's refcount, and return the new ID.\n"
            "5. Complexity: O(1) per block operation and O(num_blocks) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "class PagedBlockAllocator:\n"
            '    """Reference-counted physical block allocator with Copy-on-Write for KV-cache paging."""\n\n'
            "    def __init__(self, num_blocks: int) -> None:\n"
            "        if num_blocks < 0:\n"
            "            raise ValueError('num_blocks must be non-negative')\n"
            "        self._free: List[int] = list(range(num_blocks - 1, -1, -1))\n"
            "        self._ref: List[int] = [0] * num_blocks\n\n"
            "    def free_count(self) -> int:\n"
            "        return len(self._free)\n\n"
            "    def allocate(self, count: int) -> List[int]:\n"
            "        if count < 0:\n"
            "            raise ValueError('count must be non-negative')\n"
            "        if count > len(self._free):\n"
            "            raise MemoryError(f'Requested {count} blocks, only {len(self._free)} free')\n"
            "        out: List[int] = []\n"
            "        for _ in range(count):\n"
            "            bid = self._free.pop()\n"
            "            self._ref[bid] = 1\n"
            "            out.append(bid)\n"
            "        return out\n\n"
            "    def fork_blocks(self, block_ids: List[int]) -> List[int]:\n"
            "        for bid in block_ids:\n"
            "            if self._ref[bid] <= 0:\n"
            "                raise ValueError(f'Cannot fork unallocated block {bid}')\n"
            "            self._ref[bid] += 1\n"
            "        return list(block_ids)\n\n"
            "    def cow_write(self, block_id: int) -> int:\n"
            "        rc = self._ref[block_id]\n"
            "        if rc <= 0:\n"
            "            raise ValueError(f'Block {block_id} is not allocated')\n"
            "        if rc == 1:\n"
            "            return block_id\n"
            "        if not self._free:\n"
            "            raise MemoryError('Out of physical blocks during Copy-on-Write')\n"
            "        new_id = self._free.pop()\n"
            "        self._ref[block_id] -= 1\n"
            "        self._ref[new_id] = 1\n"
            "        return new_id\n\n"
            "    def free(self, block_ids: List[int]) -> None:\n"
            "        for bid in block_ids:\n"
            "            if self._ref[bid] <= 0:\n"
            "                raise ValueError(f'Double free on block {bid}')\n"
            "            self._ref[bid] -= 1\n"
            "            if self._ref[bid] == 0:\n"
            "                self._free.append(bid)\n"
        ),
    },
    {
        "task_id": "sys_sliding_window_log_limiter",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Exact Sliding-Window Log Rate Limiter (Per-Key)",
        "prompt": (
            "Implement `SlidingWindowLimiter(max_requests: int, window_sec: float)` with "
            "`allow(key: str, now: float) -> bool` allowing at most `max_requests` requests per `key` "
            "inside the half-open rolling window `(now - window_sec, now]`. Rejected requests must NOT "
            "consume quota."
        ),
        "entrypoint": "SlidingWindowLimiter",
        "reference_complexity": "O(1) amortized time per request, O(active keys * max_requests) space",
        "tags": ["systems", "rate-limiter", "deque", "sliding-window"],
        "tests": [
            "lim = SlidingWindowLimiter(2, 10.0); assert lim.allow('u1', 1.0) and lim.allow('u1', 5.0) and not lim.allow('u1', 9.0)",
            "lim = SlidingWindowLimiter(2, 10.0); assert lim.allow('u1', 1.0) and lim.allow('u1', 5.0) and lim.allow('u1', 11.0)",
            "lim = SlidingWindowLimiter(1, 5.0); assert lim.allow('a', 0.0) and lim.allow('b', 0.0) and not lim.allow('a', 4.9)",
            "lim = SlidingWindowLimiter(0, 10.0); assert not lim.allow('a', 1.0)",
        ],
        "reasoning": (
            "1. Unlike fixed-window counters that suffer 2x boundary bursts, a sliding-window log stores exact "
            "accepted timestamps per key in a FIFO `collections.deque`.\n"
            "2. On `allow(key, now)`: compute `cutoff = now - window_sec` and evict expired entries `while dq and dq[0] <= cutoff: dq.popleft()`. "
            "Notice `<=` enforces the half-open window `(now - window_sec, now]` cleanly (an event at `t=1` expires at `t=11` for window 10).\n"
            "3. Only append `now` when `len(dq) < max_requests`; rejected attempts never pollute the log.\n"
            "4. Edge cases: `max_requests == 0`, isolated per-key quotas, exact boundary timestamps.\n"
            "5. Complexity: Each accepted timestamp is appended once and popped once -> O(1) amortized time."
        ),
        "code": (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict\n\n\n"
            "class SlidingWindowLimiter:\n"
            '    """Per-key exact sliding-window log rate limiter with O(1) amortized checks."""\n\n'
            "    def __init__(self, max_requests: int, window_sec: float) -> None:\n"
            "        if max_requests < 0 or window_sec <= 0:\n"
            "            raise ValueError('Invalid SlidingWindowLimiter config')\n"
            "        self._max = max_requests\n"
            "        self._win = float(window_sec)\n"
            "        self._logs: Dict[str, Deque[float]] = defaultdict(deque)\n\n"
            "    def allow(self, key: str, now: float) -> bool:\n"
            "        if self._max == 0:\n"
            "            return False\n"
            "        ts = float(now)\n"
            "        cutoff = ts - self._win\n"
            "        dq = self._logs[key]\n"
            "        while dq and dq[0] <= cutoff:\n"
            "            dq.popleft()\n"
            "        if len(dq) >= self._max:\n"
            "            return False\n"
            "        dq.append(ts)\n"
            "        return True\n"
        ),
    },
    {
        "task_id": "parser_mini_sql_query_engine",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "In-Memory Row Filter, Group-By Aggregator & Order-By Query Engine",
        "prompt": (
            "Implement `run_table_query(rows, where=None, group_by=None, agg=None, order_by=None, desc=False)` "
            "over `rows: list[dict[str, Any]]`:\n"
            "- `where`: optional `(col, op, val)` with `op in ('==', '!=', '<', '<=', '>', '>=')`\n"
            "- `group_by`: optional column name; if provided, `agg` is `(col, func)` where `func in ('count', 'sum', 'min', 'max', 'avg')`, "
            "emitting `[{'group': gval, 'value': agg_val}, ...]`\n"
            "- `order_by`: optional column name to sort output rows (respecting `desc`)."
        ),
        "entrypoint": "run_table_query",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["databases", "query-engine", "aggregation"],
        "tests": [
            "rows = [{'dept': 'eng', 'sal': 100}, {'dept': 'eng', 'sal': 140}, {'dept': 'ops', 'sal': 90}, {'dept': 'ops', 'sal': 50}]; assert run_table_query(rows, where=('sal', '>=', 80), group_by='dept', agg=('sal', 'avg'), order_by='value', desc=True) == [{'group': 'eng', 'value': 120.0}, {'group': 'ops', 'value': 90.0}]",
            "rows = [{'k': 'b', 'v': 2}, {'k': 'a', 'v': 1}]; assert run_table_query(rows, order_by='v') == [{'k': 'a', 'v': 1}, {'k': 'b', 'v': 2}]",
            "assert run_table_query([], group_by='x', agg=('y', 'sum')) == []",
            "rows = [{'g': 1, 'x': 3}, {'g': 1, 'x': 7}, {'g': 2, 'x': 5}]; assert run_table_query(rows, group_by='g', agg=('x', 'count'), order_by='group') == [{'group': 1, 'value': 2}, {'group': 2, 'value': 1}]",
        ],
        "reasoning": (
            "1. Follow canonical SQL logical execution order: `FROM -> WHERE -> GROUP BY + AGG -> ORDER BY`.\n"
            "2. Map comparison operators via a clean dispatch dict so no dynamic `eval()` is ever used.\n"
            "3. Group filtered rows in `defaultdict(list)`, compute the chosen aggregate (`count`, `sum`, `min`, "
            "`max`, `avg`) in one pass per bucket, and emit clean dicts without mutating input rows.\n"
            "4. Sort finally by `order_by` with `reverse=desc`.\n"
            "5. Edge cases: empty table, filter matching 0 rows, unknown op/agg raising `ValueError`.\n"
            "6. Complexity: O(n) filter/group + O(g log g) sort = O(n log n) time, O(n) space."
        ),
        "code": (
            "from collections import defaultdict\n"
            "from typing import Any, Callable, Dict, List, Optional, Tuple\n\n"
            "_OPS: Dict[str, Callable[[Any, Any], bool]] = {\n"
            "    '==': lambda a, b: a == b,\n"
            "    '!=': lambda a, b: a != b,\n"
            "    '<': lambda a, b: a < b,\n"
            "    '<=': lambda a, b: a <= b,\n"
            "    '>': lambda a, b: a > b,\n"
            "    '>=': lambda a, b: a >= b,\n"
            "}\n\n\n"
            "def run_table_query(\n"
            "    rows: List[Dict[str, Any]],\n"
            "    where: Optional[Tuple[str, str, Any]] = None,\n"
            "    group_by: Optional[str] = None,\n"
            "    agg: Optional[Tuple[str, str]] = None,\n"
            "    order_by: Optional[str] = None,\n"
            "    desc: bool = False,\n"
            ") -> List[Dict[str, Any]]:\n"
            '    """Execute WHERE -> GROUP BY/AGG -> ORDER BY pipeline over in-memory rows."""\n'
            "    filtered = list(rows)\n"
            "    if where is not None:\n"
            "        col, op, val = where\n"
            "        if op not in _OPS:\n"
            "            raise ValueError(f'Unsupported operator: {op!r}')\n"
            "        pred = _OPS[op]\n"
            "        filtered = [r for r in filtered if col in r and pred(r[col], val)]\n\n"
            "    result: List[Dict[str, Any]]\n"
            "    if group_by is not None:\n"
            "        if agg is None:\n"
            "            raise ValueError('agg is required when group_by is set')\n"
            "        agg_col, func = agg\n"
            "        buckets: Dict[Any, List[Any]] = defaultdict(list)\n"
            "        for r in filtered:\n"
            "            buckets[r[group_by]].append(r[agg_col])\n"
            "        result = []\n"
            "        for gval, vals in buckets.items():\n"
            "            if func == 'count':\n"
            "                av: Any = len(vals)\n"
            "            elif func == 'sum':\n"
            "                av = sum(vals)\n"
            "            elif func == 'min':\n"
            "                av = min(vals)\n"
            "            elif func == 'max':\n"
            "                av = max(vals)\n"
            "            elif func == 'avg':\n"
            "                av = sum(vals) / len(vals)\n"
            "            else:\n"
            "                raise ValueError(f'Unsupported aggregate: {func!r}')\n"
            "            result.append({'group': gval, 'value': av})\n"
            "    else:\n"
            "        result = [dict(r) for r in filtered]\n\n"
            "    if order_by is not None:\n"
            "        result.sort(key=lambda r: r[order_by], reverse=desc)\n"
            "    return result\n"
        ),
    },
    {
        "task_id": "sys_weighted_alias_sampler",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "Vose's Alias Method for O(1) Discrete Probability Sampling",
        "prompt": (
            "Implement `AliasSampler(weights: list[float], seed: int = 42)` using Vose's Alias Method "
            "to preprocess `n` positive weights in O(n) time and draw weighted indices `0..n-1` via "
            "`sample() -> int` in strict O(1) time per draw."
        ),
        "entrypoint": "AliasSampler",
        "reference_complexity": "O(n) preprocess, O(1) sample, O(n) space",
        "tags": ["probability", "alias-method", "sampling", "ml-infra"],
        "tests": [
            "s = AliasSampler([1.0, 3.0], seed=7); draws = [s.sample() for _ in range(4000)]; assert 0.70 <= draws.count(1) / 4000 <= 0.80",
            "s = AliasSampler([5.0], seed=1); assert [s.sample() for _ in range(10)] == [0] * 10",
            "s = AliasSampler([0.1, 0.2, 0.7], seed=99); draws = [s.sample() for _ in range(5000)]; assert 0.65 <= draws.count(2) / 5000 <= 0.75 and 0.07 <= draws.count(0) / 5000 <= 0.13",
        ],
        "reasoning": (
            "1. Binary-search CDF sampling takes O(log n) per draw. Vose's Alias Method packs the scaled "
            "probabilities `p_i * n` into `n` uniform buckets of height 1, each holding at most 2 outcomes: "
            "its primary index `i` (with probability `prob[i]`) and an alias index `alias[i]` (with `1 - prob[i]`).\n"
            "2. O(n) construction: partition scaled probabilities into `small` (`< 1.0`) and `large` (`>= 1.0`). "
            "Repeatedly pair one `s` from `small` with one `l` from `large`: set `prob[s] = scaled[s]`, "
            "`alias[s] = l`, reduce `scaled[l] = (scaled[l] + scaled[s]) - 1.0`, and re-bucket `l` into `small` "
            "or `large`. Any leftover entries from float rounding get `prob[idx] = 1.0`.\n"
            "3. Sampling is 2 operations: draw uniform column `col = rng.randrange(n)` and coin flip `rng.random() < prob[col]`.\n"
            "4. Edge cases: single weight, floating-point drift clamped via leftover cleanup, non-positive weights rejected.\n"
            "5. Complexity: O(n) preprocess, strict O(1) per sample, O(n) space."
        ),
        "code": (
            "import random\n"
            "from typing import List\n\n\n"
            "class AliasSampler:\n"
            '    """O(n) build, O(1) draw discrete distribution sampler via Vose Alias Method."""\n\n'
            "    def __init__(self, weights: List[float], seed: int = 42) -> None:\n"
            "        if not weights or any(w <= 0 for w in weights):\n"
            "            raise ValueError('Weights must be non-empty and strictly positive')\n"
            "        n = len(weights)\n"
            "        total = float(sum(weights))\n"
            "        scaled = [w * n / total for w in weights]\n"
            "        small: List[int] = []\n"
            "        large: List[int] = []\n"
            "        for i, p in enumerate(scaled):\n"
            "            if p < 1.0:\n"
            "                small.append(i)\n"
            "            else:\n"
            "                large.append(i)\n\n"
            "        self._prob = [0.0] * n\n"
            "        self._alias = [0] * n\n"
            "        while small and large:\n"
            "            s = small.pop()\n"
            "            l = large.pop()\n"
            "            self._prob[s] = scaled[s]\n"
            "            self._alias[s] = l\n"
            "            scaled[l] = (scaled[l] + scaled[s]) - 1.0\n"
            "            if scaled[l] < 1.0:\n"
            "                small.append(l)\n"
            "            else:\n"
            "                large.append(l)\n"
            "        for rem in large:\n"
            "            self._prob[rem] = 1.0\n"
            "        for rem in small:\n"
            "            self._prob[rem] = 1.0\n"
            "        self._n = n\n"
            "        self._rng = random.Random(seed)\n\n"
            "    def sample(self) -> int:\n"
            "        col = self._rng.randrange(self._n)\n"
            "        return col if self._rng.random() < self._prob[col] else self._alias[col]\n"
        ),
    },
    {
        "task_id": "sys_raft_quorum_weighted_commit",
        "category": "concurrency_scheduling",
        "difficulty": "medium",
        "title": "Majority Quorum Commit Index & Partition Tolerance Calculator",
        "prompt": (
            "Given a dict `match_index: dict[str, int]` mapping each cluster node ID to its highest replicated "
            "log index and `current_commit: int`, return the highest log index replicated on a strict majority "
            "(`> len(nodes) // 2`) of nodes, never decreasing below `current_commit`."
        ),
        "entrypoint": "compute_quorum_commit",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["distributed-systems", "quorum", "consensus"],
        "tests": [
            "assert compute_quorum_commit({'n1': 10, 'n2': 8, 'n3': 9}, 5) == 9",
            "assert compute_quorum_commit({'n1': 10, 'n2': 4, 'n3': 4, 'n4': 10, 'n5': 7}, 2) == 7",
            "assert compute_quorum_commit({'n1': 3, 'n2': 2, 'n3': 1}, 5) == 5",
            "assert compute_quorum_commit({'n1': 10, 'n2': 8, 'n3': 6, 'n4': 4}, 0) == 6",
            "assert compute_quorum_commit({'solo': 12}, 0) == 12",
        ],
        "reasoning": (
            "1. For a cluster of `N` nodes, a strict majority requires `quorum = (N // 2) + 1` nodes. "
            "Notice for `N = 4`, `quorum = 3` (NOT 2!), because 2 nodes is only 50% and risks split-brain.\n"
            "2. Sort all `match_index` values in descending order. The `(quorum - 1)`-th value (0-indexed) is "
            "guaranteed to be replicated on at least `quorum` nodes and is the exact maximum such index!\n"
            "3. Monotonicity invariant: committed indices never roll back -> return `max(current_commit, candidate)`.\n"
            "4. Edge cases: empty cluster raises `ValueError`; even-sized clusters (`N = 4 -> quorum = 3`); single-node cluster.\n"
            "5. Complexity: O(N log N) time and O(N) space."
        ),
        "code": (
            "from typing import Dict\n\n\n"
            "def compute_quorum_commit(match_index: Dict[str, int], current_commit: int) -> int:\n"
            '    """Return highest monotonic log index replicated on a strict majority of nodes."""\n'
            "    if not match_index:\n"
            "        raise ValueError('Cluster must contain at least one node')\n"
            "    vals = sorted(match_index.values(), reverse=True)\n"
            "    quorum = len(vals) // 2 + 1\n"
            "    cand = vals[quorum - 1]\n"
            "    return cand if cand > current_commit else current_commit\n"
        ),
    },
]
