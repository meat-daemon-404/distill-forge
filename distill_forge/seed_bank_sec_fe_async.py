"""Curated Defensive Security, Frontend Engineering, Async Concurrency, Type Systems, CLI & RCA CoT seeds."""

from __future__ import annotations

from typing import Any


def _mk_sf(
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


SEC_FE_ASYNC_SEEDS: list[dict[str, Any]] = [
    # ==================== DEFENSIVE SECURITY ====================
    _mk_sf(
        "sec_jwt_hs256_nbf_aud_verifier",
        "security_defensive",
        "hard",
        "Strict JWT HS256 Verifier Rejecting `alg=none`, Key Confusion & Expired Claims",
        "Implement `verify_jwt_hs256(token: str, secret: bytes, now_ts: int, expected_aud: str) -> tuple[bool, dict | str]`: split 3 base64url segments, enforce header `alg == 'HS256'` (reject `'none'` or `'RS256'`!), verify constant-time `hmac.compare_digest` over `hdr_b64 + '.' + pay_b64`, and validate `exp > now_ts`, `nbf <= now_ts` (if present), and `aud == expected_aud`.",
        "verify_jwt_hs256",
        "O(L) time and O(L) space",
        ["security", "jwt", "hmac", "auth"],
        [
            "import base64, hmac, hashlib, json\nb64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()\nh = b64(json.dumps({'alg':'HS256','typ':'JWT'}).encode())\np = b64(json.dumps({'sub':'u1','aud':'api','exp':200}).encode())\ns = b64(hmac.new(b'sec', f'{h}.{p}'.encode(), hashlib.sha256).digest())\nassert verify_jwt_hs256(f'{h}.{p}.{s}', b'sec', 100, 'api') == (True, {'sub':'u1','aud':'api','exp':200})",
            "import base64, json\nb64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()\ntok = f\"{b64(json.dumps({'alg':'none'}).encode())}.{b64(json.dumps({'aud':'api','exp':999}).encode())}.\"\nassert verify_jwt_hs256(tok, b'sec', 100, 'api')[0] is False",
            "assert verify_jwt_hs256('bad.token', b'sec', 100, 'api')[0] is False",
            "import base64, hmac, hashlib, json\nb64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()\nh = b64(json.dumps({'alg':'HS256'}).encode())\np = b64(json.dumps({'aud':'api','exp':50}).encode())\ns = b64(hmac.new(b'sec', f'{h}.{p}'.encode(), hashlib.sha256).digest())\nassert verify_jwt_hs256(f'{h}.{p}.{s}', b'sec', 100, 'api')[0] is False",
            "import base64, hmac, hashlib, json\nb64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()\nh = b64(json.dumps({'alg':'HS256'}).encode())\np = b64(json.dumps({'aud':'other','exp':500}).encode())\ns = b64(hmac.new(b'sec', f'{h}.{p}'.encode(), hashlib.sha256).digest())\nassert verify_jwt_hs256(f'{h}.{p}.{s}', b'sec', 100, 'api')[0] is False",
        ],
        (
            "1. Split JWT on `'.'` requiring exact 3 parts; pad base64url strings (`'=' * (-len % 4)`) safely inside `try/except`.\n"
            "2. Algorithm-confusion invariant: check `header.get('alg') == 'HS256'` BEFORE trusting signature OR claims (blocking `'none'` bypasses and asymmetric `'RS256'` confusion attacks!), then verify HMAC-SHA256 using `hmac.compare_digest`!\n"
            "3. Enforce numeric `exp > now_ts`, optional `nbf <= now_ts`, and exact `aud == expected_aud`.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "import base64\nimport hashlib\nimport hmac\nimport json\nfrom typing import Any, Tuple\n\n\n"
            "def verify_jwt_hs256(\n"
            "    token: str, secret: bytes, now_ts: int, expected_aud: str\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Fail-closed HS256 JWT verifier rejecting alg=none, invalid HMAC, and stale claims."""\n'
            "    parts = token.split('.')\n"
            "    if len(parts) != 3:\n"
            "        return False, 'malformed_segments'\n"
            "    h_b64, p_b64, s_b64 = parts\n"
            "    def dec(s: str) -> bytes:\n"
            "        return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))\n"
            "    try:\n"
            "        hdr = json.loads(dec(h_b64).decode('utf-8'))\n"
            "        claims = json.loads(dec(p_b64).decode('utf-8'))\n"
            "        sig = dec(s_b64)\n"
            "    except Exception:\n"
            "        return False, 'decode_error'\n"
            "    if not isinstance(hdr, dict) or hdr.get('alg') != 'HS256':\n"
            "        return False, 'disallowed_alg'\n"
            "    expected_sig = hmac.new(secret, f'{h_b64}.{p_b64}'.encode('ascii'), hashlib.sha256).digest()\n"
            "    if not hmac.compare_digest(sig, expected_sig):\n"
            "        return False, 'bad_signature'\n"
            "    if not isinstance(claims, dict):\n"
            "        return False, 'invalid_claims'\n"
            "    exp = claims.get('exp')\n"
            "    if not isinstance(exp, int) or exp <= now_ts:\n"
            "        return False, 'expired'\n"
            "    nbf = claims.get('nbf')\n"
            "    if nbf is not None and (not isinstance(nbf, int) or nbf > now_ts):\n"
            "        return False, 'not_yet_valid'\n"
            "    if claims.get('aud') != expected_aud:\n"
            "        return False, 'bad_audience'\n"
            "    return True, claims\n"
        ),
    ),
    _mk_sf(
        "sec_proto_pollution_json_cleaner",
        "security_defensive",
        "medium",
        "Recursive JSON Prototype-Pollution Blocker (`__proto__`, `constructor`, `prototype`)",
        "Recursively inspect parsed JSON objects/lists and strip or reject dangerous object keys (`'__proto__'`, `'constructor'`, `'prototype'`, or optional depth exceeding `max_depth`): implement `sanitize_json_payload(obj, max_depth=16) -> tuple[bool, Any]` returning `(False, 'depth_exceeded'|'forbidden_key:' + k)` fail-closed if encountered, or `(True, clean_copy)`.",
        "sanitize_json_payload",
        "O(nodes) time and O(depth) space",
        ["security", "prototype-pollution", "json-validation"],
        [
            "assert sanitize_json_payload({'user': {'name': 'ada'}, 'tags': [1, 2]}) == (True, {'user': {'name': 'ada'}, 'tags': [1, 2]})",
            "assert sanitize_json_payload({'nested': {'__proto__': {'admin': True}}}) == (False, 'forbidden_key:__proto__')",
            "assert sanitize_json_payload([{'constructor': {}}]) == (False, 'forbidden_key:constructor')",
            "deep = {}; cur = deep\nfor _ in range(20):\n    cur['a'] = {}; cur = cur['a']\nassert sanitize_json_payload(deep, max_depth=10) == (False, 'depth_exceeded')",
            "assert sanitize_json_payload(None) == (True, None)",
        ],
        (
            "1. Enforce strict recursion depth bound `depth > max_depth` BEFORE descending to block nested payload DoS.\n"
            "2. Prototype-pollution invariant: inspect EVERY dictionary key (stripped/exact string check) against `{'__proto__', 'constructor', 'prototype'}` returning `(False, ...)` immediately across nested dicts and lists!\n"
            "3. Return a fresh clean copy without mutating the untrusted input structure.\n"
            "4. Complexity: O(nodes) time and O(depth) stack space."
        ),
        (
            "from typing import Any, Tuple\n\n\n"
            "def sanitize_json_payload(obj: Any, max_depth: int = 16) -> Tuple[bool, Any]:\n"
            '    """Fail-closed recursive JSON validator blocking prototype pollution keys and depth bombs."""\n'
            "    banned = {'__proto__', 'constructor', 'prototype'}\n"
            "    def walk(node: Any, depth: int) -> Tuple[bool, Any]:\n"
            "        if depth > max_depth:\n"
            "            return False, 'depth_exceeded'\n"
            "        if isinstance(node, dict):\n"
            "            out = {}\n"
            "            for k, v in node.items():\n"
            "                if str(k) in banned:\n"
            "                    return False, f'forbidden_key:{k}'\n"
            "                ok, clean_v = walk(v, depth + 1)\n"
            "                if not ok:\n"
            "                    return False, clean_v\n"
            "                out[k] = clean_v\n"
            "            return True, out\n"
            "        if isinstance(node, list):\n"
            "            out_l = []\n"
            "            for item in node:\n"
            "                ok, clean_i = walk(item, depth + 1)\n"
            "                if not ok:\n"
            "                    return False, clean_i\n"
            "                out_l.append(clean_i)\n"
            "            return True, out_l\n"
            "        return True, node\n"
            "    return walk(obj, 0)\n"
        ),
    ),
    _mk_sf(
        "sec_cors_preflight_policy_auditor",
        "security_defensive",
        "medium",
        "Strict CORS Origin & Credentials Guard (Blocking `null`, Regex Suffix Traps & `*` + Creds)",
        "Implement `evaluate_cors_request(origin: str, allow_origins: set[str], allow_credentials: bool) -> dict` never echoing `'Access-Control-Allow-Origin: *'` alongside `Allow-Credentials: true`, blocking `'null'` origins, rejecting substring/prefix spoofing like `'https://evilapp.com'` against `'https://app.com'`, and setting `'Vary': 'Origin'` on dynamic allowlist echo.",
        "evaluate_cors_request",
        "O(1) time and O(1) space",
        ["security", "cors", "http-headers"],
        [
            "res = evaluate_cors_request('https://app.dev', {'https://app.dev'}, True); assert res['allowed'] and res['headers']['Access-Control-Allow-Origin'] == 'https://app.dev' and res['headers']['Access-Control-Allow-Credentials'] == 'true' and res['headers']['Vary'] == 'Origin'",
            "res = evaluate_cors_request('https://evil.app.dev', {'https://app.dev'}, True); assert res['allowed'] is False and res['headers'] == {}",
            "res = evaluate_cors_request('null', {'null', '*'}, True); assert res['allowed'] is False",
            "res = evaluate_cors_request('https://any.dev', {'*'}, True); assert res['allowed'] is False",
            "res = evaluate_cors_request('https://any.dev', {'*'}, False); assert res['allowed'] and res['headers']['Access-Control-Allow-Origin'] == '*'",
        ],
        (
            "1. Reject empty origins and `'null'` origin unconditionally (`'null'` arises from sandboxed iframes and redirects!).\n"
            "2. Wildcard-credential invariant: if `allow_origins` only grants `'*'`, fail closed whenever `allow_credentials=True` (never reflect `Origin` as a fake wildcard bypass!).\n"
            "3. Exact normalized scheme+host+port match (`origin.rstrip('/').lower()`) against `allow_origins` sets `'Vary': 'Origin'` when echoing.\n"
            "4. Complexity: O(|allow_origins|) normalization time and O(1) header output space."
        ),
        (
            "from typing import Any, Dict, Set\n\n\n"
            "def evaluate_cors_request(\n"
            "    origin: str, allow_origins: Set[str], allow_credentials: bool\n"
            ") -> Dict[str, Any]:\n"
            '    """Fail-closed CORS evaluator blocking null origin and credentialed wildcard reflection."""\n'
            "    norm = origin.strip().rstrip('/').lower()\n"
            "    if not norm or norm == 'null':\n"
            "        return {'allowed': False, 'headers': {}}\n"
            "    allowed_norm = {o.strip().rstrip('/').lower() for o in allow_origins} - {'null'}\n"
            "    if norm in allowed_norm:\n"
            "        hdrs = {'Access-Control-Allow-Origin': origin.strip(), 'Vary': 'Origin'}\n"
            "        if allow_credentials:\n"
            "            hdrs['Access-Control-Allow-Credentials'] = 'true'\n"
            "        return {'allowed': True, 'headers': hdrs}\n"
            "    if '*' in allowed_norm and not allow_credentials:\n"
            "        return {'allowed': True, 'headers': {'Access-Control-Allow-Origin': '*'}}\n"
            "    return {'allowed': False, 'headers': {}}\n"
        ),
    ),
    _mk_sf(
        "sec_webhook_hmac_replay_guard",
        "security_defensive",
        "medium",
        "Stripe-Style Webhook HMAC-SHA256 Signature + Timestamp Skew + Nonce Replay Guard",
        "Implement `WebhookVerifier(secret: bytes, tolerance_sec: int = 300)` storing seen `(sig_hex, ts)` nonces up to window expiry: `verify(payload: bytes, header_sig: str, msg_ts: int, now_ts: int) -> tuple[bool, str]` checking `abs(now_ts - msg_ts) <= tolerance_sec`, constant-time `hmac.compare_digest` over `f'{msg_ts}.'.encode() + payload`, and rejecting replayed signatures!",
        "WebhookVerifier",
        "O(1) verify + O(window_nonces) pruning",
        ["security", "webhook", "hmac", "replay-protection"],
        [
            "import hmac, hashlib; sec = b'whsec'; p = b'{\"ev\":1}'; sig = hmac.new(sec, b'100.' + p, hashlib.sha256).hexdigest(); wv = WebhookVerifier(sec, 300); assert wv.verify(p, sig, 100, 120) == (True, 'ok') and wv.verify(p, sig, 100, 125) == (False, 'replayed')",
            "import hmac, hashlib; sec = b'whsec'; p = b'{}'; sig = hmac.new(sec, b'100.' + p, hashlib.sha256).hexdigest(); assert WebhookVerifier(sec, 60).verify(p, sig, 100, 200) == (False, 'timestamp_skew')",
            "assert WebhookVerifier(b'sec', 300).verify(b'hi', '0'*64, 100, 100) == (False, 'bad_signature')",
            "import hmac, hashlib; sec = b'k'; p = b'a'; sig = hmac.new(sec, b'200.' + p, hashlib.sha256).hexdigest(); wv = WebhookVerifier(sec, 10); wv.verify(p, sig, 200, 205); assert len(wv.seen) == 1",
            "assert WebhookVerifier(b'k', 10).verify(b'a', 'bad', 100, 100) == (False, 'bad_signature')",
        ],
        (
            "1. Reject stale or far-future timestamps (`abs(now_ts - msg_ts) > tolerance_sec`) BEFORE touching cryptographic checks or nonce storage.\n"
            "2. Replay-defense invariant: bind timestamp directly inside the signed HMAC message `f'{msg_ts}.' + payload`, verify with `hmac.compare_digest`, prune expired nonces (`ts < now_ts - tolerance_sec`), and reject duplicates in `self.seen`!\n"
            "3. Handle case-insensitive hex normalization cleanly.\n"
            "4. Complexity: O(|payload|) HMAC + amortized O(1) nonce tracking."
        ),
        (
            "import hashlib\nimport hmac\nfrom typing import Dict, Tuple\n\n\n"
            "class WebhookVerifier:\n"
            '    """Timestamp-bound HMAC-SHA256 webhook verifier with bounded replay cache."""\n\n'
            "    def __init__(self, secret: bytes, tolerance_sec: int = 300) -> None:\n"
            "        self.secret = secret\n"
            "        self.tolerance = max(0, tolerance_sec)\n"
            "        self.seen: Dict[str, int] = {}\n\n"
            "    def verify(self, payload: bytes, sig_hex: str, msg_ts: int, now_ts: int) -> Tuple[bool, str]:\n"
            "        if abs(now_ts - msg_ts) > self.tolerance:\n"
            "            return False, 'timestamp_skew'\n"
            "        signed = f'{msg_ts}.'.encode('ascii') + payload\n"
            "        expected = hmac.new(self.secret, signed, hashlib.sha256).hexdigest()\n"
            "        if not hmac.compare_digest(sig_hex.strip().lower(), expected):\n"
            "            return False, 'bad_signature'\n"
            "        cutoff = now_ts - self.tolerance\n"
            "        for k in [k for k, ts in self.seen.items() if ts < cutoff]:\n"
            "            del self.seen[k]\n"
            "        if expected in self.seen:\n"
            "            return False, 'replayed'\n"
            "        self.seen[expected] = msg_ts\n"
            "        return True, 'ok'\n"
        ),
    ),
    _mk_sf(
        "sec_zip_slip_archive_auditor",
        "security_defensive",
        "easy",
        "Zip-Slip & Symlink/Absolute-Path Archive Entry Sanitizer",
        "Given archive member descriptors `[(entry_name: str, is_symlink: bool, mode: int)]`, validate each entry against Zip-Slip (`..` escapes, leading `/`, Windows drive `C:`, backslashes, null bytes) and dangerous symlinks/setuid modes (`0o4000` / `0o2000`), returning `(safe_to_extract: bool, rejected_reasons: list[str])`.",
        "audit_archive_entries",
        "O(E * path_len) time and O(E) space",
        ["security", "zip-slip", "archive-safety"],
        [
            "assert audit_archive_entries([('src/app.py', False, 0o644), ('README.md', False, 0o644)]) == (True, [])",
            "ok, errs = audit_archive_entries([('../../etc/cron.d/pwn', False, 0o644)]); assert not ok and len(errs) == 1",
            "ok, errs = audit_archive_entries([('link', True, 0o777), ('/abs/x', False, 0o644)]); assert not ok and len(errs) == 2",
            "ok, errs = audit_archive_entries([('bin/suid', False, 0o4755)]); assert not ok",
            "assert audit_archive_entries([]) == (True, [])",
        ],
        (
            "1. Reject symlinks unconditionally when extracting untrusted archives into shared directories.\n"
            "2. Zip-Slip invariant: normalize `/` segments and fail if ANY entry contains `'\\x00'`, `'\\\\'`, leading `'/'`, colon drive prefix `':'`, `'..'` escaping path segments, or setuid/setgid bits (`mode & 0o6000`)!\n"
            "3. Collect all violations deterministically for complete triage.\n"
            "4. Complexity: O(E * L) time and O(violations) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_archive_entries(entries: List[Tuple[str, bool, int]]) -> Tuple[bool, List[str]]:\n"
            '    """Detect Zip-Slip traversal, symlinks, absolute paths, and setuid bits in archives."""\n'
            "    errs: List[str] = []\n"
            "    for name, is_sym, mode in entries:\n"
            "        if is_sym:\n"
            "            errs.append(f'symlink:{name}')\n"
            "        elif '\\x00' in name or '\\\\' in name or name.startswith('/') or ':' in name.split('/', 1)[0]:\n"
            "            errs.append(f'unsafe_path:{name}')\n"
            "        elif '..' in name.split('/'):\n"
            "            errs.append(f'traversal:{name}')\n"
            "        elif mode & 0o6000:\n"
            "            errs.append(f'setuid_setgid:{name}')\n"
            "    return (len(errs) == 0), errs\n"
        ),
    ),
    _mk_sf(
        "sec_graphql_depth_cost_limiter",
        "security_defensive",
        "medium",
        "GraphQL Query Depth & Alias Amplification Cost Limiter",
        "Parse nested GraphQL query tree represented as `(field_name, alias_or_none, list_factor: int, children: list)` and compute `(max_depth, total_cost)` where root is depth `1` and each node costs `max(1, list_factor) * (1 + sum(child_costs))`, rejecting if `max_depth > depth_cap` or `total_cost > cost_cap`.",
        "check_graphql_complexity",
        "O(nodes) time and O(depth) space",
        ["security", "graphql", "dos-protection"],
        [
            "q = ('user', None, 1, [('posts', None, 10, [('title', None, 1, [])])]); res = check_graphql_complexity(q, 5, 100); assert res == {'allowed': True, 'max_depth': 3, 'cost': 21}",
            "q = ('a', None, 20, [('b', None, 20, [('c', None, 1, [])])]); assert check_graphql_complexity(q, 5, 100)['allowed'] is False",
            "q = ('a', None, 1, [('b', None, 1, [('c', None, 1, [])])]); assert check_graphql_complexity(q, 2, 100)['allowed'] is False",
            "assert check_graphql_complexity(('ping', None, 1, []), 1, 1) == {'allowed': True, 'max_depth': 1, 'cost': 1}",
            "q = ('a', None, 5, []); assert check_graphql_complexity(q, 2, 4)['allowed'] is False",
        ],
        (
            "1. Traverse AST recursively computing `(subtree_depth, subtree_cost)` bottom-up.\n"
            "2. Multiplicative amplification invariant: nested list fields multiply (`factor * (1 + sum(child_costs))`) so exponential `users(100) { posts(100) { comments(100) } }` queries are caught accurately instead of naive linear field counts!\n"
            "3. Enforce both `max_depth <= depth_cap` and `cost <= cost_cap`.\n"
            "4. Complexity: O(nodes) time and O(depth) stack space."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def check_graphql_complexity(\n"
            "    node: Tuple[Any, ...], depth_cap: int, cost_cap: int\n"
            ") -> Dict[str, Any]:\n"
            '    """Enforce max nesting depth and multiplicative list-cost caps on GraphQL ASTs."""\n'
            "    def walk(cur: Tuple[Any, ...], d: int) -> Tuple[int, int]:\n"
            "        _name, _alias, factor, children = cur\n"
            "        md = d\n"
            "        child_sum = 0\n"
            "        for ch in children:\n"
            "            cd, cc = walk(ch, d + 1)\n"
            "            md = max(md, cd)\n"
            "            child_sum += cc\n"
            "        return md, max(1, int(factor)) * (1 + child_sum)\n"
            "    max_d, total_c = walk(node, 1)\n"
            "    return {'allowed': (max_d <= depth_cap and total_c <= cost_cap), 'max_depth': max_d, 'cost': total_c}\n"
        ),
    ),
    _mk_sf(
        "sec_audit_hash_chain_verifier",
        "security_defensive",
        "medium",
        "Tamper-Evident SHA-256 Append-Only Audit Log Verifier",
        "Given ordered ledger entries `[{'seq': int, 'action': str, 'prev_hash': str, 'hash': str}]` where genesis expects `prev_hash == '0' * 64` and `hash == sha256(f\"{seq}|{action}|{prev_hash}\")`, verify the full chain returning `(valid: bool, first_broken_seq: int | None)`.",
        "verify_audit_chain",
        "O(N) time and O(1) space",
        ["security", "audit-log", "hash-chain", "integrity"],
        [
            "import hashlib\nh0 = '0'*64\nh1 = hashlib.sha256(f'1|LOGIN|{h0}'.encode()).hexdigest()\nh2 = hashlib.sha256(f'2|GRANT|{h1}'.encode()).hexdigest()\nassert verify_audit_chain([{'seq':1,'action':'LOGIN','prev_hash':h0,'hash':h1},{'seq':2,'action':'GRANT','prev_hash':h1,'hash':h2}]) == (True, None)",
            "import hashlib\nh0 = '0'*64\nh1 = hashlib.sha256(f'1|LOGIN|{h0}'.encode()).hexdigest()\nassert verify_audit_chain([{'seq':1,'action':'LOGIN','prev_hash':h0,'hash':h1},{'seq':2,'action':'TAMPER','prev_hash':h1,'hash':'dead'}]) == (False, 2)",
            "assert verify_audit_chain([]) == (True, None)",
            "assert verify_audit_chain([{'seq':1,'action':'A','prev_hash':'bad','hash':'0'}]) == (False, 1)",
            "import hashlib; h1 = hashlib.sha256(f'1|X|{\"0\"*64}'.encode()).hexdigest(); assert verify_audit_chain([{'seq':2,'action':'X','prev_hash':'0'*64,'hash':h1}]) == (False, 2)",
        ],
        (
            "1. Initialize `expected_prev = '0' * 64` and `expected_seq = 1`.\n"
            "2. Chain integrity invariant: every entry MUST match `seq == expected_seq`, `prev_hash == expected_prev`, AND `hash == sha256(f'{seq}|{action}|{prev_hash}')` (checked with `hmac.compare_digest`), blocking deletions, reorderings, and silent edits!\n"
            "3. Handle empty ledger as trivially valid `(True, None)`.\n"
            "4. Complexity: O(N) time and O(1) auxiliary space."
        ),
        (
            "import hashlib\nimport hmac\nfrom typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def verify_audit_chain(entries: List[Dict[str, Any]]) -> Tuple[bool, Optional[int]]:\n"
            '    """Verify sequential SHA-256 hash-chain integrity of an append-only audit log."""\n'
            "    prev = '0' * 64\n"
            "    for idx, ent in enumerate(entries, start=1):\n"
            "        seq = ent.get('seq')\n"
            "        if seq != idx or ent.get('prev_hash') != prev:\n"
            "            return False, seq if isinstance(seq, int) else idx\n"
            "        calc = hashlib.sha256(f\"{seq}|{ent.get('action', '')}|{prev}\".encode('utf-8')).hexdigest()\n"
            "        if not hmac.compare_digest(str(ent.get('hash', '')), calc):\n"
            "            return False, int(seq)\n"
            "        prev = calc\n"
            "    return True, None\n"
        ),
    ),

    # ==================== FRONTEND ENGINEERING ====================
    _mk_sf(
        "fe_virtual_scroll_overscan_padding",
        "frontend_engineering",
        "medium",
        "Variable/Fixed Virtual Scroll Viewport Slice & Overscan Offset Calculator",
        "Given `total_items: int`, `item_height: int`, `scroll_top: int`, `viewport_height: int`, and `overscan: int = 2`, compute exact visible render slice `{'start_idx', 'end_idx_excl', 'top_pad_px', 'bottom_pad_px', 'total_height'}` safely clamped to `[0, total_items]`.",
        "compute_virtual_window",
        "O(1) time and O(1) space",
        ["frontend", "virtual-scroll", "performance"],
        [
            "assert compute_virtual_window(1000, 40, 400, 200, overscan=2) == {'start_idx': 8, 'end_idx_excl': 17, 'top_pad_px': 320, 'bottom_pad_px': 39320, 'total_height': 40000}",
            "assert compute_virtual_window(5, 50, 0, 400, overscan=3) == {'start_idx': 0, 'end_idx_excl': 5, 'top_pad_px': 0, 'bottom_pad_px': 0, 'total_height': 250}",
            "assert compute_virtual_window(0, 40, 0, 200) == {'start_idx': 0, 'end_idx_excl': 0, 'top_pad_px': 0, 'bottom_pad_px': 0, 'total_height': 0}",
            "res = compute_virtual_window(100, 20, -50, 100, overscan=1); assert res['start_idx'] == 0 and res['top_pad_px'] == 0",
            "res = compute_virtual_window(10, 20, 500, 100, overscan=1); assert res['end_idx_excl'] == 10 and res['bottom_pad_px'] == 0",
        ],
        (
            "1. Clamp `scroll_top` to `[0, max(0, total_height - viewport_height)]` so iOS elastic overscroll negative values never yield negative `start_idx`!\n"
            "2. Height conservation invariant: `top_pad_px + rendered_count * item_height + bottom_pad_px == total_items * item_height` holds identically so scrollbar thumb size never jitters!\n"
            "3. Expand visible `[first_vis, last_vis]` symmetrically by `overscan`, clamped to `[0, total_items]`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import math\nfrom typing import Dict\n\n\n"
            "def compute_virtual_window(\n"
            "    total_items: int, item_height: int, scroll_top: int, viewport_height: int, overscan: int = 2\n"
            ") -> Dict[str, int]:\n"
            '    """Compute virtualized list slice indices and spacer padding preserving exact scrollHeight."""\n'
            "    if total_items <= 0 or item_height <= 0:\n"
            "        return {'start_idx': 0, 'end_idx_excl': 0, 'top_pad_px': 0, 'bottom_pad_px': 0, 'total_height': 0}\n"
            "    total_h = total_items * item_height\n"
            "    st = max(0, min(scroll_top, max(0, total_h - viewport_height)))\n"
            "    first_vis = st // item_height\n"
            "    last_vis = math.ceil((st + viewport_height) / item_height)\n"
            "    start = max(0, first_vis - max(0, overscan))\n"
            "    end = min(total_items, last_vis + max(0, overscan))\n"
            "    top_pad = start * item_height\n"
            "    bot_pad = (total_items - end) * item_height\n"
            "    return {'start_idx': start, 'end_idx_excl': end, 'top_pad_px': top_pad, 'bottom_pad_px': bot_pad, 'total_height': total_h}\n"
        ),
    ),
    _mk_sf(
        "fe_reactive_signal_diamond_dag",
        "frontend_engineering",
        "hard",
        "Glitch-Free Reactive Signal / Computed Graph Evaluator (Diamond DAG)",
        "Given reactive nodes `signals: dict[str, int]` and computed DAG `{name: (deps: list[str], fn_expr: 'SUM'|'PROD'|'DIFF')}` plus updates `[(sig_name, new_val)]`, propagate updates topologically so diamond dependents like `D = B + C` (where `B = A + 1, C = A * 2`) NEVER observe intermediate stale glitch states and return `(eval_count_per_node, final_values)`.",
        "evaluate_reactive_dag",
        "O(U * (V + E)) topological time",
        ["frontend", "signals", "reactive-dag", "glitch-free"],
        [
            "comp = {'B':(['A'],'SUM'), 'C':(['A','A'],'SUM'), 'D':(['B','C'],'SUM')}; cnts, vals = evaluate_reactive_dag({'A': 2}, comp, [('A', 5)]); assert vals['D'] == 16 and cnts['D'] == 1",
            "comp = {'B':(['A','K'],'DIFF'), 'D':(['B','A'],'SUM')}; _, vals = evaluate_reactive_dag({'A': 10, 'K': 3}, comp, [('A', 20)]); assert vals['B'] == 17 and vals['D'] == 37",
            "cnts, vals = evaluate_reactive_dag({'A': 1}, {'B':(['A'],'SUM'), 'C':(['X'],'SUM')}, [('A', 2)]); assert cnts['B'] == 1 and cnts['C'] == 0",
            "assert evaluate_reactive_dag({}, {}, []) == ({}, {})",
            "cnts, vals = evaluate_reactive_dag({'A': 5}, {'B':(['A'],'SUM')}, [('A', 5)]); assert cnts['B'] == 0 and vals['B'] == 6",
        ],
        (
            "1. Precompute full topological order over `computed` nodes and initial values.\n"
            "2. Glitch-free topological invariant: on update `(sig, val)`, skip no-op equal assignments; otherwise compute BFS/reachability `dirty` subgraph and recompute dirty computed nodes STRICTLY in global topological order so every parent settles BEFORE any child runs (`eval_count == 1` per diamond!)!\n"
            "3. Only mark downstream dependents dirty when a parent's computed value actually changes.\n"
            "4. Complexity: O(updates * (V + E)) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict, deque\nfrom typing import DefaultDict, Dict, List, Set, Tuple\n\n\n"
            "def evaluate_reactive_dag(\n"
            "    signals: Dict[str, int],\n"
            "    computed: Dict[str, Tuple[List[str], str]],\n"
            "    updates: List[Tuple[str, int]],\n"
            ") -> Tuple[Dict[str, int], Dict[str, int]]:\n"
            '    """Evaluate reactive signal/computed DAG glitch-free in topological order."""\n'
            "    vals: Dict[str, int] = dict(signals)\n"
            "    rev: DefaultDict[str, List[str]] = defaultdict(list)\n"
            "    indeg: Dict[str, int] = {c: 0 for c in computed}\n"
            "    for c, (deps, _op) in computed.items():\n"
            "        for d in deps:\n"
            "            rev[d].append(c)\n"
            "            if d in computed:\n"
            "                indeg[c] += 1\n"
            "    q: deque[str] = deque(sorted(c for c, dg in indeg.items() if dg == 0))\n"
            "    topo: List[str] = []\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        topo.append(u)\n"
            "        for v in rev.get(u, ()):\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                q.append(v)\n"
            "    def calc(c: str) -> int:\n"
            "        deps, op = computed[c]\n"
            "        args = [vals.get(d, 0) for d in deps]\n"
            "        if op == 'SUM':\n"
            "            return sum(args) + (1 if len(args) == 1 else 0)\n"
            "        if op == 'DIFF':\n"
            "            return args[0] - args[1]\n"
            "        p = 1\n"
            "        for a in args:\n"
            "            p *= a\n"
            "        return p\n"
            "    for c in topo:\n"
            "        vals[c] = calc(c)\n"
            "    eval_cnts: Dict[str, int] = {c: 0 for c in computed}\n"
            "    for sig, nval in updates:\n"
            "        if vals.get(sig) == nval:\n"
            "            continue\n"
            "        vals[sig] = nval\n"
            "        dirty: Set[str] = set()\n"
            "        dq = deque(rev.get(sig, ()))\n"
            "        while dq:\n"
            "            cur = dq.popleft()\n"
            "            if cur not in dirty:\n"
            "                dirty.add(cur)\n"
            "                dq.extend(rev.get(cur, ()))\n"
            "        for c in topo:\n"
            "            if c in dirty:\n"
            "                vals[c] = calc(c)\n"
            "                eval_cnts[c] += 1\n"
            "    return eval_cnts, vals\n"
        ),
    ),
    _mk_sf(
        "fe_wcag_contrast_ratio",
        "frontend_engineering",
        "easy",
        "WCAG 2.1 Relative Luminance & AA/AAA Accessibility Contrast Checker",
        "Implement `check_wcag_contrast(fg_hex: str, bg_hex: str) -> dict` parsing `#RRGGBB`, linearizing sRGB channels (`c/12.92` if `c <= 0.04045` else `((c + 0.055)/1.055)^2.4`), computing relative luminance `0.2126*R + 0.7152*G + 0.0722*B` and contrast ratio `(L1 + 0.05)/(L2 + 0.05)`, returning `{'ratio': float, 'aa_normal': bool, 'aa_large': bool, 'aaa_normal': bool}`.",
        "check_wcag_contrast",
        "O(1) time and O(1) space",
        ["frontend", "accessibility", "wcag", "color-contrast"],
        [
            "assert check_wcag_contrast('#000000', '#FFFFFF') == {'ratio': 21.0, 'aa_normal': True, 'aa_large': True, 'aaa_normal': True}",
            "res = check_wcag_contrast('#777777', '#777777'); assert res['ratio'] == 1.0 and res['aa_large'] is False",
            "res = check_wcag_contrast('#767676', '#FFFFFF'); assert res['ratio'] >= 4.5 and res['aa_normal'] is True and res['aaa_normal'] is False",
            "res = check_wcag_contrast('#949494', '#FFFFFF'); assert 3.0 <= res['ratio'] < 4.5 and res['aa_large'] is True and res['aa_normal'] is False",
            "assert check_wcag_contrast('#171717', '#FAFAFA')['aaa_normal'] is True",
        ],
        (
            "1. Parse `#RRGGBB` channels into `[0, 1]` and apply exact WCAG 2.1 piecewise sRGB gamma linearization threshold `0.04045`.\n"
            "2. Ratio symmetry invariant: always place brighter luminance `max(L_fg, L_bg)` in the numerator (`L1`) and darker in denominator (`L2`) so `(L1 + 0.05) / (L2 + 0.05) >= 1.0`!\n"
            "3. Classify thresholds: `AA_large >= 3.0`, `AA_normal >= 4.5`, `AAA_normal >= 7.0`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Any, Dict\n\n\n"
            "def check_wcag_contrast(fg_hex: str, bg_hex: str) -> Dict[str, Any]:\n"
            '    """Compute WCAG 2.1 color contrast ratio and AA/AAA compliance flags."""\n'
            "    def rel_lum(hx: str) -> float:\n"
            "        h = hx.strip().lstrip('#')\n"
            "        chans = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]\n"
            "        lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in chans]\n"
            "        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]\n"
            "    l1, l2 = rel_lum(fg_hex), rel_lum(bg_hex)\n"
            "    hi, lo = max(l1, l2), min(l1, l2)\n"
            "    ratio = round((hi + 0.05) / (lo + 0.05), 3)\n"
            "    return {\n"
            "        'ratio': ratio,\n"
            "        'aa_normal': ratio >= 4.5,\n"
            "        'aa_large': ratio >= 3.0,\n"
            "        'aaa_normal': ratio >= 7.0,\n"
            "    }\n"
        ),
    ),
    _mk_sf(
        "fe_keyed_vdom_reconcile_moves",
        "frontend_engineering",
        "medium",
        "Keyed Virtual DOM Child Reconciler (`KEEP`, `MOVE`, `INSERT`, `REMOVE`)",
        "Given `old_keys: list[str]` and `new_keys: list[str]`, classify each key's minimal reconciliation patches (`removed`, `inserted`, `kept_indices` mapped from `old_idx -> new_idx`, and whether reordering `moved` occurred when relative order of surviving keys is NOT strictly increasing — Longest Increasing Subsequence check!).",
        "reconcile_keyed_children",
        "O(N log N) LIS + O(N) diff",
        ["frontend", "vdom", "reconciliation", "lis"],
        [
            "res = reconcile_keyed_children(['a','b','c'], ['c','a','b']); assert res['removed'] == [] and res['inserted'] == [] and res['moves_needed'] == 1",
            "res = reconcile_keyed_children(['a','b','c'], ['a','x','c']); assert res['removed'] == ['b'] and res['inserted'] == ['x'] and res['moves_needed'] == 0",
            "res = reconcile_keyed_children([], ['a','b']); assert res['inserted'] == ['a','b'] and res['moves_needed'] == 0",
            "res = reconcile_keyed_children(['a','b'], []); assert res['removed'] == ['a','b'] and res['moves_needed'] == 0",
            "res = reconcile_keyed_children(['a','b','c','d'], ['d','c','b','a']); assert res['moves_needed'] == 3",
        ],
        (
            "1. Map `old_idx` and `new_idx` sets to identify exact `removed` (in old, not new) and `inserted` (in new, not old).\n"
            "2. Vue3/Inferno LIS move-minimization invariant: extract old positions of surviving keys in `new_keys` order and compute Longest Increasing Subsequence length `lis_len`; exactly `len(surviving) - lis_len` DOM `MOVE` operations suffice!\n"
            "3. Handle pure insertions/deletions with zero spurious moves.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import bisect\nfrom typing import Any, Dict, List\n\n\n"
            "def reconcile_keyed_children(old_keys: List[str], new_keys: List[str]) -> Dict[str, Any]:\n"
            '    """Plan minimal VDOM keyed reconciliation patches using LIS move minimization."""\n'
            "    old_pos = {k: i for i, k in enumerate(old_keys)}\n"
            "    new_set = set(new_keys)\n"
            "    removed = [k for k in old_keys if k not in new_set]\n"
            "    inserted = [k for k in new_keys if k not in old_pos]\n"
            "    surviving_old_idxs = [old_pos[k] for k in new_keys if k in old_pos]\n"
            "    tails: List[int] = []\n"
            "    for idx in surviving_old_idxs:\n"
            "        p = bisect.bisect_left(tails, idx)\n"
            "        if p == len(tails):\n"
            "            tails.append(idx)\n"
            "        else:\n"
            "            tails[p] = idx\n"
            "    moves_needed = len(surviving_old_idxs) - len(tails)\n"
            "    return {'removed': removed, 'inserted': inserted, 'moves_needed': moves_needed}\n"
        ),
    ),
    _mk_sf(
        "fe_debounce_throttle_virtual_clock",
        "frontend_engineering",
        "medium",
        "Deterministic Debounce & Leading/Trailing Throttle Scheduler",
        "Given chronological event timestamps `events: list[int]` (`ms`) and `wait_ms: int > 0`, return `(debounce_fires, throttle_fires)` where debounce fires at `t + wait_ms` if no newer event arrived in `(t, t + wait_ms]`, while leading+trailing throttle fires immediately on first idle event AND guarantees at most one trailing flush at `window_start + wait_ms` if additional events fell inside `(window_start, window_start + wait_ms)`.",
        "simulate_debounce_throttle",
        "O(E) time and O(E) space",
        ["frontend", "debounce", "throttle", "events"],
        [
            "assert simulate_debounce_throttle([0, 50, 90, 300], 100) == ([190, 400], [0, 100, 300])",
            "assert simulate_debounce_throttle([0], 100) == ([100], [0])",
            "assert simulate_debounce_throttle([], 100) == ([], [])",
            "assert simulate_debounce_throttle([0, 100, 200], 100) == ([300], [0, 100, 200])",
            "assert simulate_debounce_throttle([10, 20, 30], 50) == ([80], [10, 60])",
        ],
        (
            "1. Debounce invariant: consecutive events spaced `<= wait_ms` merge onto the later event; each cluster emits once at `cluster_end + wait_ms`!\n"
            "2. Leading+trailing throttle invariant: an event at `t >= next_free` fires immediately (`t`), setting `next_free = t + wait_ms`; any event in `(last_fire, next_free)` sets `pending_trailing = True` which flushes ONCE at `next_free` before `t >= next_free`!\n"
            "3. Guard duplicate trailing flushes when `t == next_free` (if `pending_trailing` already reached `next_free`, emit once at `next_free` and reset `next_free` for subsequent burst!).\n"
            "4. Complexity: O(E) time and O(E) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_debounce_throttle(\n"
            "    events: List[int], wait_ms: int\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Simulate exact debounce and leading+trailing throttle fire times."""\n'
            "    if not events:\n"
            "        return [], []\n"
            "    ev = sorted(events)\n"
            "    deb: List[int] = []\n"
            "    for i in range(len(ev)):\n"
            "        if i + 1 == len(ev) or ev[i + 1] - ev[i] > wait_ms:\n"
            "            deb.append(ev[i] + wait_ms)\n"
            "    thr: List[int] = []\n"
            "    next_free = -10**18\n"
            "    pending = False\n"
            "    for t in ev:\n"
            "        if pending and t >= next_free:\n"
            "            thr.append(next_free)\n"
            "            pending = False\n"
            "            if t == next_free:\n"
            "                next_free = t + wait_ms\n"
            "                continue\n"
            "        if t >= next_free:\n"
            "            thr.append(t)\n"
            "            next_free = t + wait_ms\n"
            "        else:\n"
            "            pending = True\n"
            "    if pending:\n"
            "        thr.append(next_free)\n"
            "    return deb, thr\n"
        ),
    ),
    _mk_sf(
        "fe_css_grid_fr_track_solver",
        "frontend_engineering",
        "medium",
        "CSS Grid `fr` + Fixed `px` + `minmax(min_px, max_fr)` Track Sizing Solver",
        "Given `container_px: int`, `gap_px: int`, and tracks `[('px', val), ('fr', weight), ('minmax', min_px, max_fr)]`, compute integer/float pixel widths per track: subtract gaps `(n-1)*gap_px`, allocate fixed `'px'` and `'minmax'` floor `min_px`, then distribute remaining positive space proportionally across `'fr'` / `'minmax'` tracks respecting `min_px` floors!",
        "resolve_css_grid_tracks",
        "O(T^2) clamping loop (typically O(T)) and O(T) space",
        ["frontend", "css-grid", "layout-engine"],
        [
            "assert resolve_css_grid_tracks(1000, 20, [('px', 200), ('fr', 1.0), ('fr', 3.0)]) == [200.0, 190.0, 570.0]",
            "assert resolve_css_grid_tracks(300, 0, [('minmax', 200, 1.0), ('fr', 1.0)]) == [200.0, 100.0]",
            "assert resolve_css_grid_tracks(100, 10, []) == []",
            "assert resolve_css_grid_tracks(50, 10, [('px', 80), ('fr', 1.0)]) == [80.0, 0.0]",
            "assert resolve_css_grid_tracks(400, 0, [('fr', 1.0), ('fr', 1.0)]) == [200.0, 200.0]",
        ],
        (
            "1. Compute free space after subtracting `(len(tracks) - 1) * gap_px` and fixed `'px'` tracks (`max(0.0, ...)`).\n"
            "2. CSS Grid `minmax(min, Xfr)` invariant: solve water-filling iteratively over flexible tracks: assign provisional `free * (w / sum_w)` and freeze any `'minmax'` track whose provisional share falls `< min_px` at `min_px` BEFORE recomputing `free` for remaining tracks!\n"
            "3. Handle overflow (`free <= 0` -> `'fr'` gets `0.0`, `'minmax'` gets `min_px`) cleanly.\n"
            "4. Complexity: O(T^2) worst-case (at most T freezes) and O(T) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def resolve_css_grid_tracks(\n"
            "    container_px: int, gap_px: int, tracks: List[Tuple[Any, ...]]\n"
            ") -> List[float]:\n"
            '    """Resolve CSS Grid px, fr, and minmax(min_px, max_fr) track widths."""\n'
            "    n = len(tracks)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    widths = [0.0] * n\n"
            "    fixed_sum = max(0, n - 1) * gap_px\n"
            "    flex: List[Tuple[int, float, float]] = []\n"
            "    for i, t in enumerate(tracks):\n"
            "        if t[0] == 'px':\n"
            "            widths[i] = float(t[1])\n"
            "            fixed_sum += float(t[1])\n"
            "        elif t[0] == 'fr':\n"
            "            flex.append((i, 0.0, float(t[1])))\n"
            "        else:\n"
            "            flex.append((i, float(t[1]), float(t[2])))\n"
            "    avail = float(container_px) - fixed_sum\n"
            "    rem = list(flex)\n"
            "    while rem:\n"
            "        tot_w = sum(w for _, _, w in rem)\n"
            "        if avail <= 0.0 or tot_w <= 0.0:\n"
            "            for i, mn, _w in rem:\n"
            "                widths[i] = mn\n"
            "            break\n"
            "        froze = False\n"
            "        nxt: List[Tuple[int, float, float]] = []\n"
            "        for i, mn, w in rem:\n"
            "            share = avail * (w / tot_w)\n"
            "            if share < mn:\n"
            "                widths[i] = mn\n"
            "                avail -= mn\n"
            "                froze = True\n"
            "            else:\n"
            "                nxt.append((i, mn, w))\n"
            "        if not froze:\n"
            "            for i, _mn, w in nxt:\n"
            "                widths[i] = round(avail * (w / tot_w), 6)\n"
            "            break\n"
            "        rem = nxt\n"
            "    return widths\n"
        ),
    ),
    _mk_sf(
        "fe_undo_redo_command_history",
        "frontend_engineering",
        "medium",
        "Editor Undo/Redo Time-Travel History Stack with Bounded Capacity",
        "Implement `UndoHistory(initial_state: Any, max_steps: int = 50)` supporting `commit(new_state)` (discards redo branch, trims oldest if exceeding `max_steps`), `undo() -> Any`, `redo() -> Any`, and `can_undo()` / `can_redo()`.",
        "UndoHistory",
        "O(1) per undo/redo/commit and O(max_steps) space",
        ["frontend", "undo-redo", "state-management"],
        [
            "uh = UndoHistory('a'); uh.commit('b'); uh.commit('c'); assert uh.undo() == 'b' and uh.undo() == 'a' and not uh.can_undo() and uh.redo() == 'b'",
            "uh = UndoHistory('a'); uh.commit('b'); uh.undo(); uh.commit('x'); assert not uh.can_redo() and uh.current == 'x'",
            "uh = UndoHistory(0, max_steps=2); uh.commit(1); uh.commit(2); uh.commit(3); assert uh.undo() == 2 and uh.undo() == 1 and not uh.can_undo()",
            "uh = UndoHistory('s'); assert uh.undo() == 's' and uh.redo() == 's'",
            "uh = UndoHistory('s'); uh.commit('s'); assert not uh.can_undo()",
        ],
        (
            "1. Store `past` (bounded deque/list excluding current) + `current` + `future` (LIFO redo stack).\n"
            "2. Branching invariant: committing a new distinct state appends `current` to `past`, clears `future`, and enforces `len(past) <= max_steps`; no-op commits equal to `current` do not pollute history!\n"
            "3. `undo()` pops from `past` pushing old `current` onto `future`; `redo()` reverses cleanly.\n"
            "4. Complexity: O(1) per operation and O(max_steps) space."
        ),
        (
            "from collections import deque\nfrom typing import Any, Deque, List\n\n\n"
            "class UndoHistory:\n"
            '    """Bounded undo/redo state history dropping stale redo branches on new commits."""\n\n'
            "    def __init__(self, initial_state: Any, max_steps: int = 50) -> None:\n"
            "        self.past: Deque[Any] = deque(maxlen=max(1, max_steps))\n"
            "        self.current = initial_state\n"
            "        self.future: List[Any] = []\n\n"
            "    def commit(self, new_state: Any) -> None:\n"
            "        if new_state == self.current:\n"
            "            return\n"
            "        self.past.append(self.current)\n"
            "        self.current = new_state\n"
            "        self.future.clear()\n\n"
            "    def can_undo(self) -> bool:\n"
            "        return len(self.past) > 0\n\n"
            "    def can_redo(self) -> bool:\n"
            "        return len(self.future) > 0\n\n"
            "    def undo(self) -> Any:\n"
            "        if not self.past:\n"
            "            return self.current\n"
            "        self.future.append(self.current)\n"
            "        self.current = self.past.pop()\n"
            "        return self.current\n\n"
            "    def redo(self) -> Any:\n"
            "        if not self.future:\n"
            "            return self.current\n"
            "        self.past.append(self.current)\n"
            "        self.current = self.future.pop()\n"
            "        return self.current\n"
        ),
    ),

    # ==================== ASYNC CONCURRENCY ====================
    _mk_sf(
        "async_dag_scheduler_fail_fast",
        "async_concurrency",
        "hard",
        "`asyncio` Dependency-Aware DAG Task Runner with Concurrency Cap & Fail-Fast Cancel",
        "Given async/pure task specs `{name: (deps: list[str], work_val: int, should_fail: bool)}`, run tasks via `asyncio.run(...)` honoring `deps` readiness, bounded `asyncio.Semaphore(max_concurrency)`, and fail-fast cancellation on first `should_fail` returning `{'status': 'ok'|'failed', 'results': dict[str, int], 'failed_task': str | None}`.",
        "run_async_dag",
        "O(V + E) orchestration time",
        ["asyncio", "dag-scheduler", "semaphore", "fail-fast"],
        [
            "specs = {'a': ([], 2, False), 'b': (['a'], 3, False), 'c': (['a'], 4, False), 'd': (['b','c'], 5, False)}; assert run_async_dag(specs, 2) == {'status': 'ok', 'results': {'a':2,'b':5,'c':6,'d':16}, 'failed_task': None}",
            "specs = {'a': ([], 1, True), 'b': (['a'], 2, False)}; res = run_async_dag(specs, 2); assert res['status'] == 'failed' and res['failed_task'] == 'a' and 'b' not in res['results']",
            "assert run_async_dag({}, 2) == {'status': 'ok', 'results': {}, 'failed_task': None}",
            "specs = {'a': ([], 10, False)}; assert run_async_dag(specs, 1)['results'] == {'a': 10}",
            "specs = {'a': (['b'], 1, False), 'b': (['a'], 1, False)}; assert run_async_dag(specs, 2)['status'] == 'failed'",
        ],
        (
            "1. Pre-check topological cycle existence (using Kahn indegrees) returning `'failed'` cleanly on cyclic DAGs.\n"
            "2. Event-gated concurrency invariant: create `asyncio.Event` per task + `asyncio.Semaphore(max_concurrency)`; each task awaits all dependency events BEFORE acquiring the semaphore slot, computes `work_val + sum(dep_results)`, and sets its completion event!\n"
            "3. Wrap in `asyncio.gather` / `TaskGroup`-like cancellation so any raised task exception cancels remaining tasks immediately.\n"
            "4. Complexity: O(V + E) scheduling overhead and O(V + E) space."
        ),
        (
            "import asyncio\nfrom typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def run_async_dag(\n"
            "    specs: Dict[str, Tuple[List[str], int, bool]], max_concurrency: int = 2\n"
            ") -> Dict[str, Any]:\n"
            '    """Execute dependency DAG concurrently under asyncio semaphore and fail-fast cancel."""\n'
            "    if not specs:\n"
            "        return {'status': 'ok', 'results': {}, 'failed_task': None}\n"
            "    # Cycle check via Kahn\n"
            "    indeg = {k: len(v[0]) for k, v in specs.items()}\n"
            "    rev: Dict[str, List[str]] = {k: [] for k in specs}\n"
            "    for k, (deps, _w, _f) in specs.items():\n"
            "        for d in deps:\n"
            "            if d not in specs:\n"
            "                return {'status': 'failed', 'results': {}, 'failed_task': k}\n"
            "            rev[d].append(k)\n"
            "    ready = [k for k, d in indeg.items() if d == 0]\n"
            "    seen = 0\n"
            "    while ready:\n"
            "        u = ready.pop()\n"
            "        seen += 1\n"
            "        for v in rev[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                ready.append(v)\n"
            "    if seen != len(specs):\n"
            "        return {'status': 'failed', 'results': {}, 'failed_task': 'cycle'}\n\n"
            "    async def _exec() -> Dict[str, Any]:\n"
            "        sem = asyncio.Semaphore(max(1, max_concurrency))\n"
            "        done_ev = {k: asyncio.Event() for k in specs}\n"
            "        results: Dict[str, int] = {}\n"
            "        async def worker(name: str) -> None:\n"
            "            deps, val, fail = specs[name]\n"
            "            if deps:\n"
            "                await asyncio.gather(*(done_ev[d].wait() for d in deps))\n"
            "            async with sem:\n"
            "                await asyncio.sleep(0)\n"
            "                if fail:\n"
            "                    raise RuntimeError(name)\n"
            "                results[name] = val + sum(results[d] for d in deps)\n"
            "                done_ev[name].set()\n"
            "        tasks = {name: asyncio.create_task(worker(name)) for name in sorted(specs)}\n"
            "        try:\n"
            "            await asyncio.gather(*tasks.values())\n"
            "            return {'status': 'ok', 'results': results, 'failed_task': None}\n"
            "        except RuntimeError as exc:\n"
            "            for t in tasks.values():\n"
            "                if not t.done():\n"
            "                    t.cancel()\n"
            "            await asyncio.gather(*tasks.values(), return_exceptions=True)\n"
            "            return {'status': 'failed', 'results': results, 'failed_task': str(exc)}\n"
            "    return asyncio.run(_exec())\n"
        ),
    ),
    _mk_sf(
        "async_dataloader_microbatch_coalescer",
        "async_concurrency",
        "medium",
        "`asyncio` GraphQL DataLoader Micro-Batch Key Coalescing & Deduplication",
        "Implement `run_dataloader_demo(request_groups: list[list[str]]) -> tuple[int, list[list[str]]]` where an `asyncio` DataLoader buffers keys scheduled within the same event-loop tick (`asyncio.sleep(0)` flush), deduplicates repeated keys, fires ONE batch fetch per tick returning `batch_count` and per-request resolved lists `'val:' + key`.",
        "run_dataloader_demo",
        "O(K) batching time and O(K) space",
        ["asyncio", "dataloader", "batching", "microtask"],
        [
            "batches, out = run_dataloader_demo([['u1', 'u2'], ['u2', 'u3']]); assert batches == 1 and out == [['val:u1', 'val:u2'], ['val:u2', 'val:u3']]",
            "batches, out = run_dataloader_demo([[], ['a']]); assert batches == 1 and out == [[], ['val:a']]",
            "assert run_dataloader_demo([]) == (0, [])",
            "batches, out = run_dataloader_demo([['x', 'x', 'x']]); assert batches == 1 and out == [['val:x', 'val:x', 'val:x']]",
            "batches, out = run_dataloader_demo([['k1'], ['k2'], ['k3'], ['k1']]); assert batches == 1 and len(out) == 4",
        ],
        (
            "1. Enqueue `(key, future)` requests into a per-tick queue inside `load(key)` caching `in_tick[key] -> Future` so duplicate keys share a single future!\n"
            "2. Event-loop tick invariant: ONLY the first caller in an empty batch schedules `loop.call_soon(flush)` (or an async helper after `await asyncio.sleep(0)`) so ALL concurrent coroutines in the same tick coalesce into a SINGLE batch call!\n"
            "3. Handle empty request lists cleanly (`batch_count == 0`).\n"
            "4. Complexity: O(total keys) time and O(unique keys) batch space."
        ),
        (
            "import asyncio\nfrom typing import Dict, List, Tuple\n\n\n"
            "def run_dataloader_demo(request_groups: List[List[str]]) -> Tuple[int, List[List[str]]]:\n"
            '    """Coalesce concurrent asyncio DataLoader key lookups within one loop tick into 1 batch."""\n'
            "    if not request_groups:\n"
            "        return 0, []\n"
            "    async def _run() -> Tuple[int, List[List[str]]]:\n"
            "        loop = asyncio.get_running_loop()\n"
            "        pending: Dict[str, asyncio.Future[str]] = {}\n"
            "        scheduled = [False]\n"
            "        batch_calls = [0]\n"
            "        def dispatch() -> None:\n"
            "            batch_calls[0] += 1\n"
            "            items = list(pending.items())\n"
            "            pending.clear()\n"
            "            scheduled[0] = False\n"
            "            for k, fut in items:\n"
            "                if not fut.done():\n"
            "                    fut.set_result(f'val:{k}')\n"
            "        def load(key: str) -> asyncio.Future[str]:\n"
            "            if key not in pending:\n"
            "                pending[key] = loop.create_future()\n"
            "                if not scheduled[0]:\n"
            "                    scheduled[0] = True\n"
            "                    loop.call_soon(dispatch)\n"
            "            return pending[key]\n"
            "        async def fetch_group(keys: List[str]) -> List[str]:\n"
            "            if not keys:\n"
            "                return []\n"
            "            return list(await asyncio.gather(*(load(k) for k in keys)))\n"
            "        res = list(await asyncio.gather(*(fetch_group(g) for g in request_groups)))\n"
            "        return batch_calls[0], res\n"
            "    return asyncio.run(_run())\n"
        ),
    ),
    _mk_sf(
        "async_lock_order_inversion_auditor",
        "async_concurrency",
        "medium",
        "Lock-Ordering Inversion Deadlock Auditor Across Observed Acquisition Traces",
        "Given lock-stack acquisition traces `[(thread_id, op, lock_name)]` (`op` in `'ACQUIRE'|'RELEASE'`), construct directed lock-order edges `held_lock -> acquired_lock` whenever a thread acquires a new lock while holding another, and return `(has_inversion_cycle: bool, sorted_cycle_edges: list[tuple[str, str]])`.",
        "audit_lock_order_traces",
        "O(T + L^2) time and O(L^2) space",
        ["asyncio", "deadlock", "lock-order", "static-analysis"],
        [
            "tr = [('t1','ACQUIRE','A'),('t1','ACQUIRE','B'),('t1','RELEASE','B'),('t1','RELEASE','A'),('t2','ACQUIRE','B'),('t2','ACQUIRE','A')]; ok, edges = audit_lock_order_traces(tr); assert ok is True and ('A','B') in edges and ('B','A') in edges",
            "tr = [('t1','ACQUIRE','A'),('t1','ACQUIRE','B'),('t2','ACQUIRE','A'),('t2','ACQUIRE','B')]; assert audit_lock_order_traces(tr)[0] is False",
            "assert audit_lock_order_traces([]) == (False, [])",
            "tr = [('t1','ACQUIRE','A'),('t1','ACQUIRE','A')]; assert audit_lock_order_traces(tr)[0] is False",
            "tr = [('t1','ACQUIRE','A'),('t1','ACQUIRE','B'),('t2','ACQUIRE','B'),('t2','ACQUIRE','C'),('t3','ACQUIRE','C'),('t3','ACQUIRE','A')]; assert audit_lock_order_traces(tr)[0] is True",
        ],
        (
            "1. Maintain per-thread held lock stack `held[tid]` pushing on `ACQUIRE` and removing on `RELEASE` (ignoring re-entrant same-lock `ACQUIRE`!).\n"
            "2. Lock-hierarchy invariant: whenever thread `tid` acquires lock `L_new` (`L_new not in held[tid]`), record edge `L_held -> L_new` for every `L_held in held[tid]`!\n"
            "3. Run 3-color cycle detection over the directed lock-order graph (`0=unvisited, 1=active, 2=done`).\n"
            "4. Complexity: O(events * depth + L^2) time and O(L^2) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, Dict, List, Set, Tuple\n\n\n"
            "def audit_lock_order_traces(\n"
            "    traces: List[Tuple[str, str, str]]\n"
            ") -> Tuple[bool, List[Tuple[str, str]]]:\n"
            '    """Detect potential AB-BA deadlocks via lock-acquisition hierarchy cycle detection."""\n'
            "    held: DefaultDict[str, List[str]] = defaultdict(list)\n"
            "    adj: DefaultDict[str, Set[str]] = defaultdict(set)\n"
            "    edges: Set[Tuple[str, str]] = set()\n"
            "    for tid, op, lock in traces:\n"
            "        if op == 'ACQUIRE':\n"
            "            if lock not in held[tid]:\n"
            "                for h in held[tid]:\n"
            "                    adj[h].add(lock)\n"
            "                    edges.add((h, lock))\n"
            "            held[tid].append(lock)\n"
            "        elif op == 'RELEASE':\n"
            "            if lock in held[tid]:\n"
            "                held[tid].remove(lock)\n"
            "    state: Dict[str, int] = {}\n"
            "    def dfs(u: str) -> bool:\n"
            "        state[u] = 1\n"
            "        for v in adj.get(u, ()):\n"
            "            if state.get(v, 0) == 1:\n"
            "                return True\n"
            "            if state.get(v, 0) == 0 and dfs(v):\n"
            "                return True\n"
            "        state[u] = 2\n"
            "        return False\n"
            "    has_cyc = any(state.get(u, 0) == 0 and dfs(u) for u in list(adj))\n"
            "    return has_cyc, sorted(edges)\n"
        ),
    ),
    _mk_sf(
        "async_actor_mailbox_graceful_drain",
        "async_concurrency",
        "medium",
        "`asyncio` Bounded Actor Mailbox with Poison-Pill Graceful Drain",
        "Implement `run_actor_pipeline(messages: list[int], capacity: int) -> list[int]` spawning an `asyncio` actor reading from `asyncio.Queue(maxsize=capacity)` until receiving sentinel `None`: sender pushes all `messages` then `None`, actor transforms `x -> x * 2 + 1`, and returns exact ordered outputs without dropping items or deadlocking.",
        "run_actor_pipeline",
        "O(M) async queue throughput and O(capacity) memory",
        ["asyncio", "actor", "queue", "backpressure"],
        [
            "assert run_actor_pipeline([1, 2, 3, 4], 2) == [3, 5, 7, 9]",
            "assert run_actor_pipeline([], 2) == []",
            "assert run_actor_pipeline([0, -5], 1) == [1, -9]",
            "assert run_actor_pipeline(list(range(20)), 3) == [2*i + 1 for i in range(20)]",
            "assert run_actor_pipeline([42], 10) == [85]",
        ],
        (
            "1. Construct `q: asyncio.Queue[int | None](maxsize=max(1, capacity))` inside `asyncio.run(...)`.\n"
            "2. Graceful shutdown invariant: producer `await q.put(m)` for every message, then puts `None` sentinel; consumer processes until `msg is None`, calls `q.task_done()`, and exits cleanly!\n"
            "3. Running producer and consumer concurrently via `asyncio.gather` prevents deadlocks when `len(messages) > capacity`.\n"
            "4. Complexity: O(M) time and O(capacity) queue memory."
        ),
        (
            "import asyncio\nfrom typing import List, Optional\n\n\n"
            "def run_actor_pipeline(messages: List[int], capacity: int = 4) -> List[int]:\n"
            '    """Process bounded asyncio.Queue actor mailbox with poison-pill graceful drain."""\n'
            "    async def _run() -> List[int]:\n"
            "        q: asyncio.Queue[Optional[int]] = asyncio.Queue(maxsize=max(1, capacity))\n"
            "        out: List[int] = []\n"
            "        async def producer() -> None:\n"
            "            for m in messages:\n"
            "                await q.put(m)\n"
            "            await q.put(None)\n"
            "        async def consumer() -> None:\n"
            "            while True:\n"
            "                item = await q.get()\n"
            "                q.task_done()\n"
            "                if item is None:\n"
            "                    break\n"
            "                out.append(item * 2 + 1)\n"
            "        await asyncio.gather(producer(), consumer())\n"
            "        return out\n"
            "    return asyncio.run(_run())\n"
        ),
    ),

    # ==================== TYPE SYSTEMS, CLI & PERFORMANCE RCA ====================
    _mk_sf(
        "type_variance_callable_checker",
        "type_systems",
        "hard",
        "Behavioral Subtyping Checker: Contravariant Parameters, Covariant Returns & Invariant Mutables",
        "Given class inheritance subtype relation `subtypes: set[tuple[str, str]]` (reflexive/transitive closure computed!) and type specs `('fn', params: list, ret)` or `('list', elem)` or `('tuple', elem)` or base `'Animal'`/`'Dog'`, implement `is_subtype(sub, sup, edges) -> bool` checking covariance on `'tuple'` & returns, contravariance on `'fn'` params, and invariance on mutable `'list'`!",
        "is_subtype",
        "O(V + E + |type|) time",
        ["type-systems", "variance", "subtyping"],
        [
            "edges = [('Dog', 'Animal'), ('Cat', 'Animal')]; assert is_subtype(('fn', ['Animal'], 'Dog'), ('fn', ['Dog'], 'Animal'), edges) is True",
            "edges = [('Dog', 'Animal')]; assert is_subtype(('fn', ['Dog'], 'Animal'), ('fn', ['Animal'], 'Dog'), edges) is False",
            "edges = [('Dog', 'Animal')]; assert is_subtype(('list', 'Dog'), ('list', 'Animal'), edges) is False",
            "edges = [('Dog', 'Animal')]; assert is_subtype(('tuple', 'Dog'), ('tuple', 'Animal'), edges) is True",
            "assert is_subtype('Dog', 'Dog', []) is True",
        ],
        (
            "1. Precompute reflexive-transitive reachability `sub -> sup` over `edges`.\n"
            "2. Liskov variance invariant: `fn(A1..An) -> R1 <: fn(B1..Bn) -> R2` iff `R1 <: R2` (covariant return) AND `Bi <: Ai` for every arg (contravariant parameters!); immutable `('tuple', T)` is covariant, while mutable `('list', T)` requires exact invariance `T1 <: T2 and T2 <: T1`!\n"
            "3. Guard arity mismatches cleanly returning `False`.\n"
            "4. Complexity: O(|E| + |type_ast|) time and O(|V|^2) reachability space."
        ),
        (
            "from collections import defaultdict, deque\nfrom typing import Any, DefaultDict, List, Set, Tuple\n\n\n"
            "def is_subtype(sub: Any, sup: Any, edges: List[Tuple[str, str]]) -> bool:\n"
            '    """Check structural & nominal subtyping with fn contravariance and mutable invariance."""\n'
            "    adj: DefaultDict[str, List[str]] = defaultdict(list)\n"
            "    for a, b in edges:\n"
            "        adj[a].append(b)\n"
            "    def nom_sub(a: str, b: str) -> bool:\n"
            "        if a == b:\n"
            "            return True\n"
            "        seen: Set[str] = {a}\n"
            "        q = deque([a])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in adj.get(u, ()):\n"
            "                if v == b:\n"
            "                    return True\n"
            "                if v not in seen:\n"
            "                    seen.add(v)\n"
            "                    q.append(v)\n"
            "        return False\n"
            "    def chk(a: Any, b: Any) -> bool:\n"
            "        if isinstance(a, str) and isinstance(b, str):\n"
            "            return nom_sub(a, b)\n"
            "        if not (isinstance(a, tuple) and isinstance(b, tuple)) or a[0] != b[0]:\n"
            "            return False\n"
            "        tag = a[0]\n"
            "        if tag == 'tuple':\n"
            "            return chk(a[1], b[1])\n"
            "        if tag == 'list':\n"
            "            return chk(a[1], b[1]) and chk(b[1], a[1])\n"
            "        if tag == 'fn':\n"
            "            ap, ar = a[1], a[2]\n"
            "            bp, br = b[1], b[2]\n"
            "            return len(ap) == len(bp) and chk(ar, br) and all(chk(bi, ai) for ai, bi in zip(ap, bp))\n"
            "        return False\n"
            "    return chk(sub, sup)\n"
        ),
    ),
    _mk_sf(
        "cli_posix_getopt_parser",
        "cli_automation",
        "medium",
        "POSIX `getopt` CLI Parser (`--flag=val`, `-abc` Bundling & `--` Terminator)",
        "Parse `argv: list[str]` given `bool_flags: set[str]` (short single-char or long names) and `val_flags: set[str]`, supporting `--key=val`, `--key val`, bundled `-ab`, `-k val`, and `--` stopping all option parsing so remaining tokens stay positional even if starting with `'-'`. Return `(opts: dict[str, str | bool], positionals: list[str])`.",
        "parse_posix_argv",
        "O(len(argv) + chars) time and space",
        ["cli", "getopt", "argv-parser"],
        [
            "assert parse_posix_argv(['-ab', '--out=f.txt', '--', '-literal'], {'a','b'}, {'out'}) == ({'a': True, 'b': True, 'out': 'f.txt'}, ['-literal'])",
            "assert parse_posix_argv(['-o', 'a.out', 'pos1'], set(), {'o'}) == ({'o': 'a.out'}, ['pos1'])",
            "assert parse_posix_argv([], {'a'}, set()) == ({}, [])",
            "assert parse_posix_argv(['--verbose', 'file'], {'verbose'}, set()) == ({'verbose': True}, ['file'])",
            "ok = False\ntry:\n    parse_posix_argv(['--out'], set(), {'out'})\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Scan `argv` sequentially keeping index `i`; upon encountering `'--'`, extend `positionals` with `argv[i + 1:]` and break immediately!\n"
            "2. Long-option invariant: `--k=v` splits on first `'='`; `--k` consumes `argv[i + 1]` iff `k in val_flags` (raising `ValueError` if missing!).\n"
            "3. Bundled short options `-abc` walk each char: boolean flags set `opts[ch] = True`; a value flag at the tail consumes `argv[i + 1]` (or attached suffix `tok[j+1:]`).\n"
            "4. Complexity: O(total characters) time and space."
        ),
        (
            "from typing import Dict, List, Set, Tuple, Union\n\n\n"
            "def parse_posix_argv(\n"
            "    argv: List[str], bool_flags: Set[str], val_flags: Set[str]\n"
            ") -> Tuple[Dict[str, Union[str, bool]], List[str]]:\n"
            '    """Parse POSIX flags, bundled short options, --flag=val, and -- positional terminator."""\n'
            "    opts: Dict[str, Union[str, bool]] = {}\n"
            "    pos: List[str] = []\n"
            "    i = 0\n"
            "    while i < len(argv):\n"
            "        tok = argv[i]\n"
            "        if tok == '--':\n"
            "            pos.extend(argv[i + 1:])\n"
            "            break\n"
            "        if tok.startswith('--'):\n"
            "            body = tok[2:]\n"
            "            if '=' in body:\n"
            "                k, v = body.split('=', 1)\n"
            "                if k not in val_flags:\n"
            "                    raise ValueError(f'unexpected value for {k}')\n"
            "                opts[k] = v\n"
            "            elif body in val_flags:\n"
            "                if i + 1 >= len(argv):\n"
            "                    raise ValueError(f'missing value for {body}')\n"
            "                opts[body] = argv[i + 1]\n"
            "                i += 1\n"
            "            elif body in bool_flags:\n"
            "                opts[body] = True\n"
            "            else:\n"
            "                raise ValueError(f'unknown flag --{body}')\n"
            "        elif tok.startswith('-') and len(tok) > 1:\n"
            "            for j in range(1, len(tok)):\n"
            "                ch = tok[j]\n"
            "                if ch in bool_flags:\n"
            "                    opts[ch] = True\n"
            "                elif ch in val_flags:\n"
            "                    if j + 1 < len(tok):\n"
            "                        opts[ch] = tok[j + 1:]\n"
            "                        break\n"
            "                    if i + 1 >= len(argv):\n"
            "                        raise ValueError(f'missing value for -{ch}')\n"
            "                    opts[ch] = argv[i + 1]\n"
            "                    i += 1\n"
            "                else:\n"
            "                    raise ValueError(f'unknown flag -{ch}')\n"
            "        else:\n"
            "            pos.append(tok)\n"
            "        i += 1\n"
            "    return opts, pos\n"
        ),
    ),
    _mk_sf(
        "rca_flamegraph_hotspot_finder",
        "performance_rca",
        "medium",
        "Collapsed Flamegraph Profiler Parser: Inclusive vs Exclusive Self-Time RCA",
        "Given folded stack samples `['main;parse;lex 40', 'main;parse;ast 10', 'main;gc 50']`, aggregate `inclusive_ms` (sum of all stacks containing function `fn`) and `self_ms` (leaf-frame only samples!), returning top `k` functions sorted descending by `(self_ms, inclusive_ms, -ord)` as `[(fn, self_ms, inclusive_ms)]`.",
        "analyze_flamegraph_hotspots",
        "O(samples * depth + F log F) time",
        ["performance", "rca", "flamegraph", "profiling"],
        [
            "samples = ['main;parse;lex 40', 'main;parse;ast 10', 'main;gc 50']; assert analyze_flamegraph_hotspots(samples, 2) == [('gc', 50, 50), ('lex', 40, 40)]",
            "samples = ['a;a;b 10', 'a 5']; assert analyze_flamegraph_hotspots(samples, 5) == [('b', 10, 10), ('a', 5, 15)]",
            "assert analyze_flamegraph_hotspots([], 3) == []",
            "assert analyze_flamegraph_hotspots(['   ', 'x 12'], 1) == [('x', 12, 12)]",
            "samples = ['f;g 20', 'f;h 30']; assert analyze_flamegraph_hotspots(samples, 3)[-1] == ('f', 0, 50)",
        ],
        (
            "1. Parse each non-empty line `stack_str weight` splitting `stack_str` on `';'`.\n"
            "2. Recursion double-counting invariant: add `weight` to `inclusive[fn]` ONCE per `set(frames)` (not multiple times for recursive `a;a`!), while adding `weight` to `self_time[frames[-1]]` ONLY for the leaf frame!\n"
            "3. Sort descending by `(-self_ms, -inclusive_ms, fn)` and return top `k`.\n"
            "4. Complexity: O(total_frames + F log F) time and O(F) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, List, Tuple\n\n\n"
            "def analyze_flamegraph_hotspots(\n"
            "    samples: List[str], top_k: int = 5\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Aggregate folded flamegraph self-time vs recursion-safe inclusive time."""\n'
            "    if top_k <= 0 or not samples:\n"
            "        return []\n"
            "    self_t: DefaultDict[str, int] = defaultdict(int)\n"
            "    incl_t: DefaultDict[str, int] = defaultdict(int)\n"
            "    for line in samples:\n"
            "        s = line.strip()\n"
            "        if not s:\n"
            "            continue\n"
            "        stack_s, w_s = s.rsplit(None, 1)\n"
            "        w = int(w_s)\n"
            "        frames = stack_s.split(';')\n"
            "        self_t[frames[-1]] += w\n"
            "        for fn in set(frames):\n"
            "            incl_t[fn] += w\n"
            "    rows = [(fn, self_t[fn], incl_t[fn]) for fn in incl_t]\n"
            "    rows.sort(key=lambda r: (-r[1], -r[2], r[0]))\n"
            "    return rows[:top_k]\n"
        ),
    ),
    _mk_sf(
        "rca_n_plus_one_query_detector",
        "performance_rca",
        "medium",
        "SQL Trace N+1 Query Antipattern Detector via Normalized Parameter Fingerprinting",
        "Given chronological `(endpoint: str, sql: str)` trace queries, normalize SQL literals (`'str'` -> `?`, integers `\\b\\d+\\b` -> `?`, `IN (?, ?, ...)` -> `IN (?)`) and detect any `(endpoint, normalized_sql)` executing `>= min_repeats` times inside a single request trace returning sorted `[(endpoint, norm_sql, count)]`.",
        "detect_n_plus_one",
        "O(Q * L) time and O(Q * L) space",
        ["performance", "rca", "n-plus-one", "sql"],
        [
            "tr = [('/users', 'SELECT * FROM posts WHERE uid = 1'), ('/users', 'SELECT * FROM posts WHERE uid = 2'), ('/users', 'SELECT * FROM posts WHERE uid = 3'), ('/users', 'SELECT * FROM users')]; assert detect_n_plus_one(tr, 3) == [('/users', 'SELECT * FROM posts WHERE uid = ?', 3)]",
            "tr = [('/a', \"SELECT * FROM t WHERE k = 'x'\"), ('/a', \"SELECT * FROM t WHERE k = 'y'\")]; assert detect_n_plus_one(tr, 2) == [('/a', 'SELECT * FROM t WHERE k = ?', 2)]",
            "assert detect_n_plus_one([], 3) == []",
            "tr = [('/a', 'SELECT 1'), ('/b', 'SELECT 1')]; assert detect_n_plus_one(tr, 2) == []",
            "tr = [('/x', 'SELECT * FROM items WHERE id IN (1, 2)'), ('/x', 'SELECT * FROM items WHERE id IN (3, 4, 5)')]; assert detect_n_plus_one(tr, 2) == [('/x', 'SELECT * FROM items WHERE id IN (?)', 2)]",
        ],
        (
            "1. Canonicalize SQL strings: replace single-quoted literals `'...'`, numeric constants `\\b\\d+\\b`, collapse whitespace, and collapse `IN\\s*\\(\\?(?:\\s*,\\s*\\?)+\\)` into `IN (?)`.\n"
            "2. Per-endpoint grouping invariant: count `(endpoint, norm_sql)` occurrences so repeated distinct-constant queries on the same endpoint expose N+1 loops even when parameters differ!\n"
            "3. Filter entries `>= min_repeats` and sort descending by count then `(endpoint, norm_sql)`.\n"
            "4. Complexity: O(Q * L) time and O(U * L) space."
        ),
        (
            "from collections import Counter\nimport re\nfrom typing import List, Tuple\n\n\n"
            "def detect_n_plus_one(\n"
            "    trace: List[Tuple[str, str]], min_repeats: int = 3\n"
            ") -> List[Tuple[str, str, int]]:\n"
            '    """Detect N+1 SQL query loops per endpoint by normalizing literals and IN-lists."""\n'
            "    cnt: Counter[Tuple[str, str]] = Counter()\n"
            "    for ep, sql in trace:\n"
            "        norm = re.sub(r\"'[^']*'\", '?', sql.strip())\n"
            "        norm = re.sub(r'\\b\\d+\\b', '?', norm)\n"
            "        norm = re.sub(r'\\s+', ' ', norm)\n"
            "        norm = re.sub(r'IN \\(\\?(?:, \\?)+\\)', 'IN (?)', norm, flags=re.I)\n"
            "        cnt[(ep, norm)] += 1\n"
            "    hits = [(ep, sql, c) for (ep, sql), c in cnt.items() if c >= min_repeats]\n"
            "    hits.sort(key=lambda x: (-x[2], x[0], x[1]))\n"
            "    return hits\n"
        ),
    ),
    _mk_sf(
        "rca_heap_allocation_leak_hunter",
        "performance_rca",
        "medium",
        "Monotonic Heap Allocation Leak Hunter Across Snapshot Series",
        "Given chronological heap snapshots `[dict[str, int]]` mapping allocation callsite -> retained bytes, flag callsites present in `>= 3` snapshots whose retained bytes NEVER decreased between consecutive snapshots AND grew strictly overall (`last_bytes > first_bytes`), returning `[(callsite, total_growth, final_bytes)]` sorted descending by `total_growth`.",
        "detect_monotonic_leaks",
        "O(S * C) time and O(C) space",
        ["performance", "rca", "memory-leak", "profiling"],
        [
            "snaps = [{'cache.put': 100, 'req': 50}, {'cache.put': 200, 'req': 20}, {'cache.put': 350, 'req': 60}]; assert detect_monotonic_leaks(snaps) == [('cache.put', 250, 350)]",
            "snaps = [{'a': 10}, {'a': 10}, {'a': 10}]; assert detect_monotonic_leaks(snaps) == []",
            "assert detect_monotonic_leaks([{'a': 1}, {'a': 2}]) == []",
            "assert detect_monotonic_leaks([]) == []",
            "snaps = [{'x': 10, 'y': 5}, {'x': 10, 'y': 15}, {'x': 25, 'y': 20}]; assert detect_monotonic_leaks(snaps) == [('x', 15, 25), ('y', 15, 20)]",
        ],
        (
            "1. Require at least 3 snapshots to separate steady plateaus or transient spikes from genuine monotonic leaks.\n"
            "2. Leak-signature invariant: track common callsites appearing across snapshots; confirm `s[i] <= s[i+1]` at every step AND `s[-1] > s[0]` (`total_growth > 0`)!\n"
            "3. Sort suspects descending by `(growth, final_bytes)`.\n"
            "4. Complexity: O(S * C) time and O(C) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def detect_monotonic_leaks(snapshots: List[Dict[str, int]]) -> List[Tuple[str, int, int]]:\n"
            '    """Identify monotonically growing memory callsites across >= 3 heap snapshots."""\n'
            "    if len(snapshots) < 3:\n"
            "        return []\n"
            "    common = set(snapshots[0])\n"
            "    for snap in snapshots[1:]:\n"
            "        common &= set(snap)\n"
            "    leaks: List[Tuple[str, int, int]] = []\n"
            "    for site in common:\n"
            "        series = [snap[site] for snap in snapshots]\n"
            "        if series[-1] > series[0] and all(series[i] <= series[i + 1] for i in range(len(series) - 1)):\n"
            "            leaks.append((site, series[-1] - series[0], series[-1]))\n"
            "    leaks.sort(key=lambda x: (-x[1], -x[2], x[0]))\n"
            "    return leaks\n"
        ),
    ),
]
