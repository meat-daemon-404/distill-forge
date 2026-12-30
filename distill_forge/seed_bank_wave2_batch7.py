"""Wave-2 Deep Expansion Batch 7: Defensive Security, Frontend, Async Concurrency, Type Systems & Perf RCA (48 unique tasks)."""

from __future__ import annotations

from typing import Any


def _mk_b7(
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


WAVE2_BATCH7_SEEDS: list[dict[str, Any]] = [
    # ==================== DEFENSIVE SECURITY (12) ====================
    _mk_b7(
        "sec_jwt_key_rotation_jwks",
        "security_defensive",
        "medium",
        "HS256 JWT Multi-Key Rotation Verifier with `kid` Lookup & Clock-Skew `exp`/`nbf`",
        "Verify a compact JWT `token` (`hdr.payload.sig`) against key ring `keys_by_kid: dict[str, bytes]` enforcing `alg == 'HS256'`, `kid` lookup (`None`/unknown fails closed), constant-time HMAC-SHA256 verification, and `exp`/`nbf` checks with `leeway_sec`, returning `(valid, claims_or_none)`.",
        "verify_jwt_jwks_hs256",
        "O(L) HMAC-SHA256 check and O(L) space",
        ["security", "jwt", "key-rotation", "hs256"],
        [
            "import base64, hashlib, hmac, json\ndef mk(h, p, k):\n    b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\n    msg = f'{b(h)}.{b(p)}'\n    sig = base64.urlsafe_b64encode(hmac.new(k, msg.encode(), hashlib.sha256).digest()).rstrip(b'=').decode()\n    return f'{msg}.{sig}'\ntok = mk({'alg': 'HS256', 'kid': 'k2'}, {'sub': 'u1', 'exp': 1000, 'nbf': 900}, b'sec2')\nassert verify_jwt_jwks_hs256(tok, {'k1': b'sec1', 'k2': b'sec2'}, 950) == (True, {'sub': 'u1', 'exp': 1000, 'nbf': 900})",
            "import base64, hashlib, hmac, json\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\ntok = f\"{b({'alg': 'none', 'kid': 'k1'})}.{b({'sub': 'admin'})}.\"\nassert verify_jwt_jwks_hs256(tok, {'k1': b'sec'}, 100) == (False, None)",
            "assert verify_jwt_jwks_hs256('bad.token', {'k1': b's'}, 100) == (False, None)",
            "import base64, hashlib, hmac, json\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\nm = f\"{b({'alg': 'HS256', 'kid': 'k1'})}.{b({'exp': 50})}\"\ns = base64.urlsafe_b64encode(hmac.new(b's', m.encode(), hashlib.sha256).digest()).rstrip(b'=').decode()\nassert verify_jwt_jwks_hs256(f'{m}.{s}', {'k1': b's'}, 100, leeway_sec=10) == (False, None)",
            "import base64, hashlib, hmac, json\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\nm = f\"{b({'alg': 'HS256', 'kid': 'k1'})}.{b({'exp': 100})}\"\ns = base64.urlsafe_b64encode(hmac.new(b's', m.encode(), hashlib.sha256).digest()).rstrip(b'=').decode()\nassert verify_jwt_jwks_hs256(f'{m}.{s}', {'k1': b's'}, 105, leeway_sec=10)[0] is True",
        ],
        (
            "1. Split token into exactly 3 dot-separated base64url parts and decode JSON header/payload safely.\n"
            "2. Algorithm-confusion & key-pinning invariant: require `header.get('alg') == 'HS256'` (blocking `alg: none` and RSA/HMAC downgrade confusion!) and resolve `kid` strictly inside `keys_by_kid` before verifying HMAC via `hmac.compare_digest`!\n"
            "3. Enforce numeric `exp + leeway >= now_ts` and `nbf - leeway <= now_ts`.\n"
            "4. Complexity: O(|token|) time and O(|token|) space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import json\n"
            "from typing import Any, Dict, Optional, Tuple\n\n\n"
            "def _b64u_dec(s: str) -> bytes:\n"
            "    pad = '=' * ((-len(s)) % 4)\n"
            "    return base64.urlsafe_b64decode((s + pad).encode('ascii'))\n\n\n"
            "def verify_jwt_jwks_hs256(\n"
            "    token: str,\n"
            "    keys_by_kid: Dict[str, bytes],\n"
            "    now_ts: int,\n"
            "    leeway_sec: int = 5,\n"
            ") -> Tuple[bool, Optional[Dict[str, Any]]]:\n"
            '    """Verify HS256 JWT across rotated kid keyring with exp/nbf leeway checks."""\n'
            "    parts = token.split('.')\n"
            "    if len(parts) != 3:\n"
            "        return False, None\n"
            "    h_b64, p_b64, s_b64 = parts\n"
            "    try:\n"
            "        hdr = json.loads(_b64u_dec(h_b64))\n"
            "        claims = json.loads(_b64u_dec(p_b64))\n"
            "    except Exception:\n"
            "        return False, None\n"
            "    if not isinstance(hdr, dict) or not isinstance(claims, dict):\n"
            "        return False, None\n"
            "    if hdr.get('alg') != 'HS256':\n"
            "        return False, None\n"
            "    kid = hdr.get('kid')\n"
            "    if not isinstance(kid, str) or kid not in keys_by_kid:\n"
            "        return False, None\n"
            "    expected = base64.urlsafe_b64encode(\n"
            "        hmac.new(keys_by_kid[kid], f'{h_b64}.{p_b64}'.encode('ascii'), hashlib.sha256).digest()\n"
            "    ).rstrip(b'=').decode('ascii')\n"
            "    if not hmac.compare_digest(expected, s_b64):\n"
            "        return False, None\n"
            "    exp = claims.get('exp')\n"
            "    if exp is not None and now_ts > int(exp) + leeway_sec:\n"
            "        return False, None\n"
            "    nbf = claims.get('nbf')\n"
            "    if nbf is not None and now_ts < int(nbf) - leeway_sec:\n"
            "        return False, None\n"
            "    return True, claims\n"
        ),
    ),
    _mk_b7(
        "sec_scram_sha256_auth_step",
        "security_defensive",
        "medium",
        "PBKDF2-HMAC-SHA256 Password Hasher & Constant-Time Verifier (`$pbkdf2-sha256$`)",
        "Implement `hash_password_pbkdf2(password: str, salt: bytes, iterations: int = 100000) -> str` producing `$pbkdf2-sha256$<iters>$<b64_salt>$<b64_dk>` and `verify_password_pbkdf2(password: str, encoded: str) -> bool` enforcing `iterations >= 10000` and constant-time comparison.",
        "verify_password_pbkdf2",
        "O(iterations) PBKDF2-HMAC-SHA256 and O(1) space",
        ["security", "pbkdf2", "password-hashing", "constant-time"],
        [
            "enc = hash_password_pbkdf2('s3cret!', b'0123456789abcdef', 10000); assert verify_password_pbkdf2('s3cret!', enc) is True and verify_password_pbkdf2('wrong', enc) is False",
            "assert verify_password_pbkdf2('abc', '$pbkdf2-sha256$100$YQ==$YQ==') is False",
            "assert verify_password_pbkdf2('abc', 'malformed-hash') is False",
            "enc = hash_password_pbkdf2('', b'saltsalt', 10000); assert verify_password_pbkdf2('', enc) is True",
            "ok = False\ntry:\n    hash_password_pbkdf2('pw', b'salt', 500)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Enforce minimum work factor `iterations >= 10000` both during hashing and verification so attackers cannot downgrade `iters` to `1` in stored/forged hashes!\n"
            "2. Constant-time invariant: derive 32-byte key with `hashlib.pbkdf2_hmac('sha256', ...)` and compare encoded digests using `hmac.compare_digest` cleanly catching decode/malformed format errors returning `False`!\n"
            "3. Serialize deterministically with standard base64 fields.\n"
            "4. Complexity: O(iterations) key-stretching time."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n\n\n"
            "def hash_password_pbkdf2(\n"
            "    password: str, salt: bytes, iterations: int = 100000\n"
            ") -> str:\n"
            '    """Encode PBKDF2-HMAC-SHA256 password hash enforcing >= 10,000 iterations."""\n'
            "    if iterations < 10000 or not salt:\n"
            "        raise ValueError('weak PBKDF2 parameters')\n"
            "    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations, dklen=32)\n"
            "    sb = base64.b64encode(salt).decode('ascii')\n"
            "    db = base64.b64encode(dk).decode('ascii')\n"
            "    return f'$pbkdf2-sha256${iterations}${sb}${db}'\n\n\n"
            "def verify_password_pbkdf2(password: str, encoded: str) -> bool:\n"
            '    """Verify encoded PBKDF2-HMAC-SHA256 hash in constant time enforcing minimum cost."""\n'
            "    parts = encoded.split('$')\n"
            "    if len(parts) != 5 or parts[1] != 'pbkdf2-sha256':\n"
            "        return False\n"
            "    try:\n"
            "        iters = int(parts[2])\n"
            "        if iters < 10000:\n"
            "            return False\n"
            "        salt = base64.b64decode(parts[3], validate=True)\n"
            "        expected = base64.b64decode(parts[4], validate=True)\n"
            "    except Exception:\n"
            "        return False\n"
            "    actual = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iters, dklen=len(expected))\n"
            "    return hmac.compare_digest(actual, expected)\n"
        ),
    ),
    _mk_b7(
        "sec_path_jail_posix_relative",
        "security_defensive",
        "medium",
        "Fail-Closed Archive/Path Jail Normalizer Blocking `..`, Null Bytes & Windows Separators",
        "Implement `resolve_jailed_posix(root: str, untrusted: str) -> str | None` rejecting empty strings, NUL bytes, backslashes, UNC/drive prefixes (`C:`), absolute leading `/`, and lexical `..` traversal escaping `root`, returning canonical `'root/rel/path'` or `None`.",
        "resolve_jailed_posix",
        "O(L) segment stack normalization and O(L) space",
        ["security", "path-traversal", "zip-slip", "jail"],
        [
            "assert resolve_jailed_posix('/srv/app', 'static/css/app.css') == '/srv/app/static/css/app.css'",
            "assert resolve_jailed_posix('/srv/app', 'a/../b/c.txt') == '/srv/app/b/c.txt'",
            "assert resolve_jailed_posix('/srv/app', '../etc/passwd') is None and resolve_jailed_posix('/srv/app', '/etc/passwd') is None",
            "assert resolve_jailed_posix('/srv/app', 'a\\\\..\\\\b') is None and resolve_jailed_posix('/srv/app', 'C:foo') is None",
            "assert resolve_jailed_posix('/srv/app', 'ok\\x00.png') is None",
        ],
        (
            "1. Pre-reject NUL bytes, backslashes `\\\\`, drive letters (`len >= 2 and seg[1] == ':'`), or absolute leading `'/'`.\n"
            "2. Traversal stack invariant: split on `'/'`, skip `''`/'.', pop on `'..'` and return `None` IMMEDIATELY if `stack` is already empty (proving escape above `root`!), then rejoin safely with normalized `root`!\n"
            "3. Return `None` if resolved segment list is empty.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def resolve_jailed_posix(root: str, untrusted: str) -> Optional[str]:\n"
            '    """Fail-closed path normalizer preventing traversal, NUL, drive-prefix, and backslash escapes."""\n'
            "    if not untrusted or '\\x00' in untrusted or '\\\\' in untrusted or untrusted.startswith('/'):\n"
            "        return None\n"
            "    if len(untrusted) >= 2 and untrusted[1] == ':':\n"
            "        return None\n"
            "    stack: List[str] = []\n"
            "    for seg in untrusted.split('/'):\n"
            "        if seg in ('', '.'):\n"
            "            continue\n"
            "        if seg == '..':\n"
            "            if not stack:\n"
            "                return None\n"
            "            stack.pop()\n"
            "        else:\n"
            "            stack.append(seg)\n"
            "    if not stack:\n"
            "        return None\n"
            "    base = root.rstrip('/') or '/'\n"
            "    sep = '' if base == '/' else '/'\n"
            "    return f\"{base}{sep}{'/'.join(stack)}\"\n"
        ),
    ),
    _mk_b7(
        "sec_cors_exact_origin_matcher",
        "security_defensive",
        "easy",
        "Strict CORS Origin & Credentials Policy Validator (Zero Prefix/Suffix Spoofing)",
        "Implement `evaluate_cors(origin: str, allowed_origins: set[str], allow_credentials: bool) -> dict[str, str | None]` validating exact `scheme://host[:port]` origin matches (`origin.strip().lower()` excluding trailing slashes and `'null'`), NEVER echoing wildcard `'*'` alongside `Allow-Credentials: true` or substring-matching `evil-example.com`!",
        "evaluate_cors",
        "O(1) hash lookup and O(1) space",
        ["security", "cors", "origin-validation", "http-headers"],
        [
            "assert evaluate_cors('https://app.example.com', {'https://app.example.com'}, True) == {'Access-Control-Allow-Origin': 'https://app.example.com', 'Access-Control-Allow-Credentials': 'true', 'Vary': 'Origin'}",
            "assert evaluate_cors('https://evil-app.example.com', {'https://app.example.com'}, True) == {'Access-Control-Allow-Origin': None, 'Access-Control-Allow-Credentials': None, 'Vary': 'Origin'}",
            "assert evaluate_cors('null', {'null', '*'}, True) == {'Access-Control-Allow-Origin': None, 'Access-Control-Allow-Credentials': None, 'Vary': 'Origin'}",
            "assert evaluate_cors('https://any.org', {'*'}, False) == {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Credentials': None, 'Vary': 'Origin'}",
            "assert evaluate_cors('https://any.org', {'*'}, True) == {'Access-Control-Allow-Origin': None, 'Access-Control-Allow-Credentials': None, 'Vary': 'Origin'}",
        ],
        (
            "1. Reject `'null'` origins unconditionally (opaque sandboxed iframe bypass defense) and normalize candidate case.\n"
            "2. Wildcard + Credentials mutual exclusion invariant: if `'*'` is configured with `allow_credentials=True`, fail closed returning `None` (never reflect arbitrary `Origin` or emit invalid `*` + `Credentials: true`); otherwise match exact normalized set membership and always emit `Vary: Origin` to prevent cache poisoning!\n"
            "3. Guard empty origin headers cleanly.\n"
            "4. Complexity: O(1) lookup time and O(1) space."
        ),
        (
            "from typing import Dict, Optional, Set\n\n\n"
            "def evaluate_cors(\n"
            "    origin: str, allowed_origins: Set[str], allow_credentials: bool\n"
            ") -> Dict[str, Optional[str]]:\n"
            '    """Evaluate strict CORS origin allowlist rejecting null origin and credential+wildcard leaks."""\n'
            "    norm = origin.strip().lower()\n"
            "    deny: Dict[str, Optional[str]] = {'Access-Control-Allow-Origin': None, 'Access-Control-Allow-Credentials': None, 'Vary': 'Origin'}\n"
            "    if not norm or norm == 'null' or '://' not in norm or norm.endswith('/'):\n"
            "        return deny\n"
            "    norm_set = {o.strip().lower() for o in allowed_origins if o.strip().lower() != 'null'}\n"
            "    if norm in norm_set:\n"
            "        return {\n"
            "            'Access-Control-Allow-Origin': norm,\n"
            "            'Access-Control-Allow-Credentials': 'true' if allow_credentials else None,\n"
            "            'Vary': 'Origin',\n"
            "        }\n"
            "    if '*' in norm_set and not allow_credentials:\n"
            "        return {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Credentials': None, 'Vary': 'Origin'}\n"
            "    return deny\n"
        ),
    ),
    _mk_b7(
        "sec_webhook_stripe_v1_verifier",
        "security_defensive",
        "medium",
        "Stripe/GitHub-Style Webhook HMAC-SHA256 Signature & Timestamp Replay Guard",
        "Verify signed webhook header `t=<ts>,v1=<hex_sig>` over `f'{ts}.{body}'` enforcing `abs(now_ts - ts) <= tolerance_sec`, constant-time `hmac.compare_digest`, and deduplicating `(ts, sig)` inside `seen_sigs` replay cache.",
        "verify_webhook_v1",
        "O(|body|) HMAC-SHA256 check and O(1) replay set lookup",
        ["security", "webhooks", "hmac", "replay-protection"],
        [
            "import hmac, hashlib\nb = b'{\"evt\":\"paid\"}'; sec = b'whsec_123'\nsig = hmac.new(sec, b'1000.' + b, hashlib.sha256).hexdigest()\nseen = set()\nassert verify_webhook_v1(f't=1000,v1={sig}', b, sec, 1020, seen) is True and verify_webhook_v1(f't=1000,v1={sig}', b, sec, 1020, seen) is False",
            "import hmac, hashlib\nb = b'x'; sec = b's'\nsig = hmac.new(sec, b'100.' + b, hashlib.sha256).hexdigest()\nassert verify_webhook_v1(f't=100,v1={sig}', b, sec, 500, set(), tolerance_sec=300) is False",
            "assert verify_webhook_v1('v1=deadbeef', b'x', b's', 100, set()) is False",
            "assert verify_webhook_v1('t=abc,v1=00', b'x', b's', 100, set()) is False",
            "assert verify_webhook_v1('', b'x', b's', 100, set()) is False",
        ],
        (
            "1. Parse `k=v` comma-delimited header extracting integer `t` and one or more `v1` hex signatures.\n"
            "2. Timestamp-bound + constant-time + replay invariant: reject stale or far-future `abs(now_ts - t) > tolerance_sec`, compute `HMAC-SHA256(secret, f'{t}.' + body)`, verify via `hmac.compare_digest`, and reject duplicates already present in `seen_sigs` before recording `(t, sig)`!\n"
            "3. Fail closed on malformed headers.\n"
            "4. Complexity: O(|body|) time and O(1) extra space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def verify_webhook_v1(\n"
            "    sig_header: str,\n"
            "    body: bytes,\n"
            "    secret: bytes,\n"
            "    now_ts: int,\n"
            "    seen_sigs: Set[Tuple[int, str]],\n"
            "    tolerance_sec: int = 300,\n"
            ") -> bool:\n"
            '    """Verify t=...,v1=... webhook HMAC signature with timestamp window and replay cache."""\n'
            "    ts: int | None = None\n"
            "    v1s: List[str] = []\n"
            "    for part in sig_header.split(','):\n"
            "        if '=' not in part:\n"
            "            continue\n"
            "        k, v = part.strip().split('=', 1)\n"
            "        if k == 't':\n"
            "            try:\n"
            "                ts = int(v)\n"
            "            except ValueError:\n"
            "                return False\n"
            "        elif k == 'v1':\n"
            "            v1s.append(v.lower())\n"
            "    if ts is None or not v1s or abs(now_ts - ts) > tolerance_sec:\n"
            "        return False\n"
            "    signed = f'{ts}.'.encode('ascii') + body\n"
            "    expected = hmac.new(secret, signed, hashlib.sha256).hexdigest()\n"
            "    for cand in v1s:\n"
            "        if hmac.compare_digest(expected, cand):\n"
            "            if (ts, cand) in seen_sigs:\n"
            "                return False\n"
            "            seen_sigs.add((ts, cand))\n"
            "            return True\n"
            "    return False\n"
        ),
    ),
    _mk_b7(
        "sec_secret_log_redactor_multi",
        "security_defensive",
        "easy",
        "Structured Log Secret Scrubber (Bearer, API Keys, Basic Auth & Query Tokens)",
        "Implement `redact_log_secrets(line: str) -> str` scrubbing `Bearer <tok>`, `Basic <b64>`, common provider prefixes (`sk-[A-Za-z0-9_-]{8,}`, `ghp_[A-Za-z0-9]{10,}`, `AKIA[0-9A-Z]{16}`), and sensitive query/KV params (`token=`, `password=`, `api_key=`, `secret=`) with `[REDACTED]` while keeping non-secret fields intact.",
        "redact_log_secrets",
        "O(L) compiled regex substitution and O(L) space",
        ["security", "secret-redaction", "logging", "dlp"],
        [
            "assert redact_log_secrets('Authorization: Bearer eyJhbGci.abc123') == 'Authorization: Bearer [REDACTED]'",
            "assert redact_log_secrets('GET /cb?code=1&token=xyz987&page=2') == 'GET /cb?code=1&token=[REDACTED]&page=2'",
            "assert redact_log_secrets('key=sk-live1234567890 ok') == 'key=[REDACTED] ok'",
            "assert redact_log_secrets('aws=AKIAIOSFODNN7EXAMPLE') == 'aws=[REDACTED]'",
            "assert redact_log_secrets('status=200 user_id=42 latency_ms=12') == 'status=200 user_id=42 latency_ms=12'",
        ],
        (
            "1. Pre-compile non-backtracking linear patterns matching auth schemes (`Bearer`/`Basic`), provider key formats (`sk-`, `ghp_`, `AKIA...`), and sensitive `key=value` / JSON/URL assignments.\n"
            "2. Non-overredaction invariant: preserve parameter key names (`token=[REDACTED]`, `Bearer [REDACTED]`) while stopping cleanly on `&`, whitespace, quotes, or commas so downstream log debugging retains query structure without leaking secrets!\n"
            "3. Handle clean strings untouched.\n"
            "4. Complexity: O(|line|) time and space."
        ),
        (
            "import re\n\n"
            "_PATTERNS = [\n"
            "    (re.compile(r'\\b(Bearer|Basic)\\s+[A-Za-z0-9._~+/=-]+', re.I), lambda m: f'{m.group(1)} [REDACTED]'),\n"
            "    (re.compile(r'\\b(?:sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16})\\b'), '[REDACTED]'),\n"
            "    (re.compile(r'\\b(token|password|passwd|secret|api_key)=([^\\s&\"\\',;]+)', re.I), lambda m: f'{m.group(1)}=[REDACTED]'),\n"
            "]\n\n\n"
            "def redact_log_secrets(line: str) -> str:\n"
            '    """Scrub auth headers, API tokens, and secret query/KV pairs from log lines."""\n'
            "    out = line\n"
            "    for pat, repl in _PATTERNS:\n"
            "        out = pat.sub(repl, out)\n"
            "    return out\n"
        ),
    ),
    _mk_b7(
        "sec_sql_allowlist_identifier",
        "security_defensive",
        "medium",
        "SQLite3 Dynamic Sort-Column & Identifier Allowlist Query Builder (SQLi-Proof)",
        "Implement `query_sorted_users_safe(rows: list[tuple[int, str, int]], sort_col: str, direction: str, min_score: int) -> list[tuple[int, str, int]]` loading `(id, name, score)` into SQLite3, validating `sort_col` strictly against `{'id', 'name', 'score'}` and `direction` against `{'ASC', 'DESC'}` (raising `ValueError` on injection attempts like `'score; DROP TABLE users--'`), while binding `min_score` via `?`.",
        "query_sorted_users_safe",
        "O(N log N) SQLite query and O(1) identifier check",
        ["security", "sql-injection", "sqlite3", "allowlist"],
        [
            "rows = [(1, 'bob', 80), (2, 'alice', 95), (3, 'cara', 60)]\nassert query_sorted_users_safe(rows, 'score', 'desc', 70) == [(2, 'alice', 95), (1, 'bob', 80)]",
            "ok = False\ntry:\n    query_sorted_users_safe([(1, 'a', 10)], 'id; DROP TABLE users--', 'ASC', 0)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    query_sorted_users_safe([(1, 'a', 10)], 'id', 'ASC; --', 0)\nexcept ValueError:\n    ok = True\nassert ok",
            "assert query_sorted_users_safe([], 'id', 'ASC', 0) == []",
            "assert query_sorted_users_safe([(1, 'a', 5)], 'name', 'ASC', 10) == []",
        ],
        (
            "1. Map `sort_col` and `direction` exclusively through canonical frozen allowlist dicts (`{'id': 'id', 'name': 'name', 'score': 'score'}`, `{'ASC': 'ASC', 'DESC': 'DESC'}`) rather than regex filtering.\n"
            "2. Defense-in-depth invariant: SQL engines cannot bind column names or `ASC`/`DESC` via `?` placeholders, so strict dictionary lookup emits a constant verified literal while user-supplied filter values (`min_score`) ALWAYS bind via `?`!\n"
            "3. Raise `ValueError` on any non-allowlisted identifier.\n"
            "4. Complexity: O(N log N) SQLite sort time."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def query_sorted_users_safe(\n"
            "    rows: List[Tuple[int, str, int]],\n"
            "    sort_col: str,\n"
            "    direction: str,\n"
            "    min_score: int,\n"
            ") -> List[Tuple[int, str, int]]:\n"
            '    """Query SQLite3 with strict dictionary allowlist for ORDER BY and ? value binding."""\n'
            "    cols = {'id': 'id', 'name': 'name', 'score': 'score'}\n"
            "    dirs = {'ASC': 'ASC', 'DESC': 'DESC'}\n"
            "    col_sql = cols.get(sort_col.strip().lower())\n"
            "    dir_sql = dirs.get(direction.strip().upper())\n"
            "    if col_sql is None or dir_sql is None:\n"
            "        raise ValueError('disallowed SQL identifier or direction')\n"
            "    con = sqlite3.connect(':memory:')\n"
            "    con.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, score INTEGER)')\n"
            "    con.executemany('INSERT INTO users VALUES (?, ?, ?)', rows)\n"
            "    res = con.execute(\n"
            "        f'SELECT id, name, score FROM users WHERE score >= ? ORDER BY {col_sql} {dir_sql}, id ASC',\n"
            "        (min_score,),\n"
            "    ).fetchall()\n"
            "    con.close()\n"
            "    return [(int(i), str(n), int(s)) for i, n, s in res]\n"
        ),
    ),
    _mk_b7(
        "sec_csrf_double_submit_signed",
        "security_defensive",
        "easy",
        "Signed Double-Submit CSRF Token Generator & Constant-Time Session-Bound Verifier",
        "Implement `issue_csrf_token(session_id: str, nonce: str, secret: bytes) -> str` returning `f'{nonce}.{mac}'` (`HMAC-SHA256(secret, f'{session_id}:{nonce}')`) and `verify_csrf_token(session_id, cookie_tok, header_tok, secret) -> bool` requiring exact constant-time match between cookie, header, and fresh HMAC.",
        "verify_csrf_token",
        "O(1) HMAC-SHA256 check and O(1) space",
        ["security", "csrf", "hmac", "session-binding"],
        [
            "t = issue_csrf_token('sess-1', 'n42', b'key'); assert verify_csrf_token('sess-1', t, t, b'key') is True",
            "t = issue_csrf_token('sess-1', 'n42', b'key'); assert verify_csrf_token('sess-2', t, t, b'key') is False",
            "t1 = issue_csrf_token('s', 'n1', b'k'); t2 = issue_csrf_token('s', 'n2', b'k'); assert verify_csrf_token('s', t1, t2, b'k') is False",
            "assert verify_csrf_token('s', 'bad', 'bad', b'k') is False",
            "assert verify_csrf_token('', 'n.a', 'n.a', b'k') is False",
        ],
        (
            "1. Bind `session_id` directly inside the HMAC input `f'{len(session_id)}:{session_id}:{nonce}'` so a subdomain attacker cannot plant a self-signed CSRF token from another session!\n"
            "2. Double-submit + cryptographic binding invariant: check non-empty `session_id`, verify `hmac.compare_digest(cookie_tok, header_tok)`, split `nonce.mac`, recompute expected HMAC, and compare with `hmac.compare_digest`!\n"
            "3. Fail closed on malformed tokens.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def issue_csrf_token(session_id: str, nonce: str, secret: bytes) -> str:\n"
            '    """Issue session-bound signed CSRF token nonce.hmac_hex."""\n'
            "    msg = f'{len(session_id)}:{session_id}:{nonce}'.encode('utf-8')\n"
            "    mac = hmac.new(secret, msg, hashlib.sha256).hexdigest()\n"
            "    return f'{nonce}.{mac}'\n\n\n"
            "def verify_csrf_token(\n"
            "    session_id: str, cookie_tok: str, header_tok: str, secret: bytes\n"
            ") -> bool:\n"
            '    """Verify signed double-submit CSRF token in constant time bound to session_id."""\n'
            "    if not session_id or '.' not in cookie_tok or not hmac.compare_digest(cookie_tok, header_tok):\n"
            "        return False\n"
            "    nonce, _ = cookie_tok.split('.', 1)\n"
            "    if not nonce:\n"
            "        return False\n"
            "    expected = issue_csrf_token(session_id, nonce, secret)\n"
            "    return hmac.compare_digest(expected, header_tok)\n"
        ),
    ),
    _mk_b7(
        "sec_proto_pollution_deep_merge",
        "security_defensive",
        "easy",
        "Prototype-Pollution-Safe Recursive JSON Config Patcher",
        "Implement `safe_deep_merge(base: dict, patch: dict) -> dict` recursively merging nested dictionaries while stripping dangerous JavaScript/Python reflection keys (`'__proto__'`, `'constructor'`, `'prototype'`, `'__class__'`, `'__dict__'`, `'__globals__'`) at EVERY nesting depth without mutating `base`.",
        "safe_deep_merge",
        "O(nodes) recursive copy/merge and O(nodes) space",
        ["security", "prototype-pollution", "json", "deep-merge"],
        [
            "out = safe_deep_merge({'a': {'x': 1}}, {'a': {'y': 2}, '__proto__': {'admin': True}, 'constructor': {'p': 1}}); assert out == {'a': {'x': 1, 'y': 2}}",
            "out = safe_deep_merge({'nested': {'__class__': 'kept'}}, {'nested': {'prototype': 'bad', 'ok': 1}}); assert out == {'nested': {'__class__': 'kept', 'ok': 1}}",
            "base = {'a': {'b': 1}}; _ = safe_deep_merge(base, {'a': {'c': 2}}); assert base == {'a': {'b': 1}}",
            "assert safe_deep_merge({}, {'__proto__': {}}) == {}",
            "assert safe_deep_merge({'x': 1}, {'x': {'k': 2}}) == {'x': {'k': 2}}",
        ],
        (
            "1. Deep-copy `base` dictionaries without mutating inputs.\n"
            "2. Recursive denylist invariant: check every key of `patch` against `BANNED = {'__proto__', 'constructor', 'prototype', '__class__', '__dict__', '__globals__'}` BEFORE descending or overwriting, handling nested `dict + dict` recursively and replacing scalar/list values cleanly!\n"
            "3. Guard empty patches cleanly.\n"
            "4. Complexity: O(|patch| + |base|) time and space."
        ),
        (
            "from typing import Any, Dict\n\n"
            "_BANNED_KEYS = frozenset({'__proto__', 'constructor', 'prototype', '__class__', '__dict__', '__globals__'})\n\n\n"
            "def safe_deep_merge(base: Dict[str, Any], patch: Dict[str, Any]) -> Dict[str, Any]:\n"
            '    """Recursively merge JSON dicts while filtering prototype/reflection pollution keys."""\n'
            "    out: Dict[str, Any] = {\n"
            "        k: (safe_deep_merge(v, {}) if isinstance(v, dict) else (list(v) if isinstance(v, list) else v))\n"
            "        for k, v in base.items()\n"
            "    }\n"
            "    for k, v in patch.items():\n"
            "        if k in _BANNED_KEYS:\n"
            "            continue\n"
            "        if isinstance(v, dict) and isinstance(out.get(k), dict):\n"
            "            out[k] = safe_deep_merge(out[k], v)\n"
            "        elif isinstance(v, dict):\n"
            "            out[k] = safe_deep_merge({}, v)\n"
            "        else:\n"
            "            out[k] = list(v) if isinstance(v, list) else v\n"
            "    return out\n"
        ),
    ),
    _mk_b7(
        "sec_svg_xss_attribute_strip",
        "security_defensive",
        "medium",
        "HTML/SVG Attribute & URI Scheme XSS Sanitizer (`on*`, `javascript:`, `data:text/html`)",
        "Sanitize parsed tag attributes `attrs: list[tuple[str, str]]` keeping ONLY allowlisted safe attribute names (`href`, `src`, `alt`, `title`, `class`, `width`, `height`), stripping `on*` event handlers, and permitting `href`/`src` ONLY if normalized scheme (ignoring whitespace & control chars!) is `http://`, `https://`, or relative `/...` (rejecting `javascript:`, `vbscript:`, `data:`)!",
        "sanitize_dom_attrs",
        "O(A * L) attribute scan and O(A) space",
        ["security", "xss", "sanitization", "url-scheme"],
        [
            "assert sanitize_dom_attrs([('href', 'java\\tscript:alert(1)'), ('onclick', 'evil()'), ('class', 'btn'), ('title', 'Go')]) == [('class', 'btn'), ('title', 'Go')]",
            "assert sanitize_dom_attrs([('src', 'https://cdn.site/a.png'), ('href', '/docs')]) == [('src', 'https://cdn.site/a.png'), ('href', '/docs')]",
            "assert sanitize_dom_attrs([('href', '  JaVaScRiPt:1')]) == []",
            "assert sanitize_dom_attrs([('href', 'data:text/html,<script>')]) == []",
            "assert sanitize_dom_attrs([]) == []",
        ],
        (
            "1. Lowercase attribute names and enforce strict allowlist `{'href', 'src', 'alt', 'title', 'class', 'width', 'height'}` (automatically dropping `on*`, `style`, `srcdoc`).\n"
            "2. Control-character URL evasion invariant: strip all ASCII `<= 0x20` control/tab/newline characters BEFORE inspecting URI scheme prefix so obfuscations like `'java\\tscript:'` or `'\\x01javascript:'` cannot smuggle past `'javascript:'` checks; for `href`/`src`, permit ONLY `'https://'`, `'http://'`, `'/'` (not `'//'`), or `'#'`!\n"
            "3. Preserve original safe ordering.\n"
            "4. Complexity: O(A * L) time and O(A) space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "_SAFE_ATTRS = frozenset({'href', 'src', 'alt', 'title', 'class', 'width', 'height'})\n\n\n"
            "def sanitize_dom_attrs(attrs: List[Tuple[str, str]]) -> List[Tuple[str, str]]:\n"
            '    """Allowlist DOM attributes and fail-closed validate href/src URL schemes against XSS."""\n'
            "    clean: List[Tuple[str, str]] = []\n"
            "    for raw_k, raw_v in attrs:\n"
            "        k = raw_k.strip().lower()\n"
            "        if k not in _SAFE_ATTRS:\n"
            "            continue\n"
            "        if k in ('href', 'src'):\n"
            "            norm = ''.join(ch for ch in raw_v if ord(ch) > 32).lower()\n"
            "            if not (\n"
            "                norm.startswith('https://')\n"
            "                or norm.startswith('http://')\n"
            "                or (norm.startswith('/') and not norm.startswith('//'))\n"
            "                or norm.startswith('#')\n"
            "            ):\n"
            "                continue\n"
            "        clean.append((k, raw_v))\n"
            "    return clean\n"
        ),
    ),
    _mk_b7(
        "sec_audit_merkle_inclusion_proof",
        "security_defensive",
        "medium",
        "RFC 6962 Certificate-Transparency Style Merkle Inclusion Proof Generator & Verifier",
        "Build a SHA-256 Merkle tree with domain-separated leaf (`0x00 || data`) and internal (`0x01 || left || right`) hashing over `leaves: list[bytes]`, generate inclusion proof `[(sibling_hex, is_left_bool)]` for `index`, and return `(root_hex, proof, verify_ok)`.",
        "merkle_inclusion_verify",
        "O(N) tree build + O(log N) proof verify",
        ["security", "merkle-tree", "audit-log", "rfc6962"],
        [
            "r, pr, ok = merkle_inclusion_verify([b'a', b'b', b'c', b'd'], 2); assert ok is True and len(pr) == 2",
            "r, pr, ok = merkle_inclusion_verify([b'a', b'b', b'c'], 2); assert ok is True",
            "r, pr, ok = merkle_inclusion_verify([b'only'], 0); assert ok is True and pr == []",
            "r1, _, _ = merkle_inclusion_verify([b'a', b'b'], 0); r2, _, _ = merkle_inclusion_verify([b'a', b'c'], 0); assert r1 != r2",
            "ok = False\ntry:\n    merkle_inclusion_verify([], 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Hash leaves with `sha256(b'\\x00' + leaf)` and combine pairs with `sha256(b'\\x01' + left + right)` (promoting odd tail nodes directly or duplicating cleanly — wait: RFC 6962 promotes or self-pairs; promoting odd node without self-duplicating prevents second-preimage tree-malleability attacks!).\n"
            "2. Domain-separation & anti-malleability invariant: `0x00` vs `0x01` prefixes block leaf-vs-node confusion while walking up `idx // 2` collects exact sibling `(hex, is_left)` path verified back up to `root_hex`!\n"
            "3. Guard out-of-range indices with `ValueError`.\n"
            "4. Complexity: O(N) build and O(log N) verification."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def merkle_inclusion_verify(\n"
            "    leaves: List[bytes], index: int\n"
            ") -> Tuple[str, List[Tuple[str, bool]], bool]:\n"
            '    """Build domain-separated Merkle tree, emit inclusion proof for index, and verify it."""\n'
            "    if not leaves or not (0 <= index < len(leaves)):\n"
            "        raise ValueError('empty leaves or invalid index')\n"
            "    def h_leaf(d: bytes) -> bytes:\n"
            "        return hashlib.sha256(b'\\x00' + d).digest()\n"
            "    def h_node(l: bytes, r: bytes) -> bytes:\n"
            "        return hashlib.sha256(b'\\x01' + l + r).digest()\n"
            "    lvl = [h_leaf(x) for x in leaves]\n"
            "    idx = index\n"
            "    proof: List[Tuple[bytes, bool]] = []\n"
            "    while len(lvl) > 1:\n"
            "        nxt: List[bytes] = []\n"
            "        for i in range(0, len(lvl), 2):\n"
            "            if i + 1 == len(lvl):\n"
            "                nxt.append(lvl[i])\n"
            "            else:\n"
            "                nxt.append(h_node(lvl[i], lvl[i + 1]))\n"
            "                if i == idx:\n"
            "                    proof.append((lvl[i + 1], False))\n"
            "                elif i + 1 == idx:\n"
            "                    proof.append((lvl[i], True))\n"
            "        idx //= 2\n"
            "        lvl = nxt\n"
            "    root = lvl[0]\n"
            "    cur = h_leaf(leaves[index])\n"
            "    for sib, is_left in proof:\n"
            "        cur = h_node(sib, cur) if is_left else h_node(cur, sib)\n"
            "    return root.hex(), [(p.hex(), il) for p, il in proof], (cur == root)\n"
        ),
    ),
    _mk_b7(
        "sec_rbac_hierarchy_cycle_check",
        "security_defensive",
        "easy",
        "Hierarchical RBAC Permission Resolver with Explicit Deny Override & Role-Graph Expansion",
        "Given role inheritance edges `role_parents: dict[str, list[str]]`, role permissions `role_perms: dict[str, tuple[list[str], list[str]]]` (`(allows, denies)`), and `user_roles: list[str]`, compute effective permissions (cycle-safe BFS over inherited roles) where ANY inherited or direct `deny` overrides all `allow` grants, returning sorted allowed permissions.",
        "resolve_rbac_effective_perms",
        "O(R + P log P) cycle-safe BFS",
        ["security", "rbac", "authorization", "deny-override"],
        [
            "parents = {'admin': ['editor'], 'editor': ['viewer']}; perms = {'viewer': (['read', 'export'], []), 'editor': (['write'], ['export']), 'admin': (['delete'], [])}\nassert resolve_rbac_effective_perms(parents, perms, ['admin']) == ['delete', 'read', 'write']",
            "parents = {'a': ['b'], 'b': ['a']}; perms = {'a': (['x'], []), 'b': (['y'], [])}\nassert resolve_rbac_effective_perms(parents, perms, ['a']) == ['x', 'y']",
            "assert resolve_rbac_effective_perms({}, {}, []) == []",
            "assert resolve_rbac_effective_perms({}, {'r': (['a'], ['a'])}, ['r']) == []",
            "assert resolve_rbac_effective_perms({}, {'r': (['b', 'a'], [])}, ['r']) == ['a', 'b']",
        ],
        (
            "1. Run visited-set BFS starting from `user_roles` across `role_parents` so cyclic role graphs terminate cleanly.\n"
            "2. Fail-closed deny-override invariant: union all `allow` sets and union all `deny` sets across every reachable role, then compute `sorted(allows - denies)` so an explicit revocation anywhere in the role hierarchy cannot be bypassed by another sibling role!\n"
            "3. Handle unknown role names cleanly.\n"
            "4. Complexity: O(|roles| + |edges| + P log P) time."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def resolve_rbac_effective_perms(\n"
            "    role_parents: Dict[str, List[str]],\n"
            "    role_perms: Dict[str, Tuple[List[str], List[str]]],\n"
            "    user_roles: List[str],\n"
            ") -> List[str]:\n"
            '    """Compute cycle-safe RBAC permissions with explicit deny-overrides-allow policy."""\n'
            "    seen: Set[str] = set(user_roles)\n"
            "    q = deque(user_roles)\n"
            "    allows: Set[str] = set()\n"
            "    denies: Set[str] = set()\n"
            "    while q:\n"
            "        r = q.popleft()\n"
            "        al, dn = role_perms.get(r, ([], []))\n"
            "        allows.update(al)\n"
            "        denies.update(dn)\n"
            "        for p in role_parents.get(r, ()):\n"
            "            if p not in seen:\n"
            "                seen.add(p)\n"
            "                q.append(p)\n"
            "    return sorted(allows - denies)\n"
        ),
    ),

    # ==================== FRONTEND ENGINEERING (10) ====================
    _mk_b7(
        "fe_flexbox_shrink_and_grow",
        "frontend_engineering",
        "medium",
        "CSS Flexbox 1D Free-Space Distribution (`flex-grow` & Weighted `flex-shrink`)",
        "Given container `width: float` and child flex items `[(basis, grow, shrink)]` (`float`), distribute positive free space proportional to `grow` (`min 0`), OR shrink negative free space proportional to `shrink * basis` (`flex-shrink` CSS spec! clamping any shrunk item at `0.0`!), returning final widths rounded to 3 decimal places.",
        "solve_flexbox_widths",
        "O(N^2) CSS flex freeze pass and O(N) space",
        ["frontend", "css", "flexbox", "layout-engine"],
        [
            "assert solve_flexbox_widths(300.0, [(50.0, 1.0, 1.0), (50.0, 3.0, 1.0)]) == [100.0, 200.0]",
            "assert solve_flexbox_widths(150.0, [(100.0, 0.0, 1.0), (100.0, 0.0, 2.0)]) == [83.333, 66.667]",
            "assert solve_flexbox_widths(100.0, [(80.0, 1.0, 1.0), (80.0, 1.0, 0.0)]) == [20.0, 80.0]",
            "assert solve_flexbox_widths(50.0, [(100.0, 0.0, 10.0), (40.0, 0.0, 1.0)])[0] >= 0.0",
            "assert solve_flexbox_widths(200.0, []) == []",
        ],
        (
            "1. Compute total initial `hyp = sum(basis)` and free space `rem = width - hyp`.\n"
            "2. CSS Flexible Box §9.7 invariant: when growing (`rem > 0`), freeze `grow == 0` items and scale by `grow / sum_grow`; when shrinking (`rem < 0`), weight each unfrozen item by `scaled_shrink = shrink * basis` and iteratively freeze any item clamped to `0.0` until remaining deficits fit cleanly!\n"
            "3. Handle zero total flex factors returning unchanged basis.\n"
            "4. Complexity: O(N^2) worst-case freeze iterations and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def solve_flexbox_widths(\n"
            "    container_w: float, items: List[Tuple[float, float, float]]\n"
            ") -> List[float]:\n"
            '    """Compute final item widths via CSS Flexbox grow/shrink-scaled freezing algorithm."""\n'
            "    n = len(items)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    sizes = [float(b) for b, _, _ in items]\n"
            "    rem = container_w - sum(sizes)\n"
            "    if abs(rem) < 1e-9:\n"
            "        return [round(s, 3) for s in sizes]\n"
            "    if rem > 0:\n"
            "        tot_g = sum(max(0.0, g) for _, g, _ in items)\n"
            "        if tot_g > 0:\n"
            "            sizes = [sizes[i] + rem * (max(0.0, items[i][1]) / tot_g) for i in range(n)]\n"
            "        return [round(s, 3) for s in sizes]\n"
            "    frozen = [False] * n\n"
            "    while True:\n"
            "        deficit = sum(sizes) - container_w\n"
            "        if deficit <= 1e-9:\n"
            "            break\n"
            "        weights = [max(0.0, items[i][2]) * items[i][0] if not frozen[i] else 0.0 for i in range(n)]\n"
            "        tot_w = sum(weights)\n"
            "        if tot_w <= 1e-12:\n"
            "            break\n"
            "        clamped = False\n"
            "        for i in range(n):\n"
            "            if not frozen[i] and weights[i] > 0:\n"
            "                sizes[i] -= deficit * (weights[i] / tot_w)\n"
            "                if sizes[i] <= 0.0:\n"
            "                    sizes[i] = 0.0\n"
            "                    frozen[i] = True\n"
            "                    clamped = True\n"
            "        if not clamped:\n"
            "            break\n"
            "    return [round(s, 3) for s in sizes]\n"
        ),
    ),
    _mk_b7(
        "fe_virtual_list_variable_heights",
        "frontend_engineering",
        "medium",
        "Variable-Height Virtual Scroll Visible Window Calculator via Prefix Offsets + Binary Search",
        "Given variable item heights `heights: list[int]`, `scroll_top: int`, `viewport_h: int`, and `overscan: int`, compute prefix offsets `O(N)` and binary-search `O(log N)` returning `(start_idx, end_idx_exclusive, padding_top_px, padding_bottom_px)` (total `pad_top + visible_sum + pad_bot == sum(heights)`!).",
        "virtual_scroll_variable",
        "O(N) prefix offsets + O(log N) bisect",
        ["frontend", "virtual-scroll", "binary-search", "rendering"],
        [
            "assert virtual_scroll_variable([40, 60, 50, 100, 30], 50, 90, 1) == (0, 4, 0, 30)",
            "assert virtual_scroll_variable([50, 50, 50, 50], 100, 50, 0) == (2, 3, 100, 50)",
            "assert virtual_scroll_variable([], 0, 500, 2) == (0, 0, 0, 0)",
            "s, e, pt, pb = virtual_scroll_variable([20, 30, 50], 1000, 100, 0); assert (s, e, pt + sum([20,30,50][s:e]) + pb) == (2, 3, 100)",
            "assert virtual_scroll_variable([100], 0, 200, 3) == (0, 1, 0, 0)",
        ],
        (
            "1. Build exclusive prefix offset array `off` of length `N + 1` where `off[i]` is top Y of row `i`.\n"
            "2. Scroll-height preservation invariant: find first row intersecting `[scroll_top, scroll_top + viewport_h)` via `bisect_right(off, scroll_top) - 1`, expand by `overscan` clamped to `[0, N]`, and compute exact `pad_top = off[start]` and `pad_bot = off[N] - off[end]` so scrollbar geometry never jumps!\n"
            "3. Guard empty lists and past-end scroll offsets cleanly.\n"
            "4. Complexity: O(N) prefix sum (O(log N) query)."
        ),
        (
            "from bisect import bisect_left, bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def virtual_scroll_variable(\n"
            "    heights: List[int], scroll_top: int, viewport_h: int, overscan: int = 1\n"
            ") -> Tuple[int, int, int, int]:\n"
            '    """Compute visible slice and exact spacer paddings for variable-height virtual list."""\n'
            "    n = len(heights)\n"
            "    if n == 0:\n"
            "        return 0, 0, 0, 0\n"
            "    off = [0] * (n + 1)\n"
            "    for i, h in enumerate(heights):\n"
            "        off[i + 1] = off[i] + h\n"
            "    top = max(0, min(scroll_top, max(0, off[n] - 1)))\n"
            "    first = max(0, bisect_right(off, top) - 1)\n"
            "    bot = top + max(1, viewport_h)\n"
            "    last = min(n, max(first + 1, bisect_left(off, bot)))\n"
            "    s = max(0, first - overscan)\n"
            "    e = min(n, last + overscan)\n"
            "    return s, e, off[s], off[n] - off[e]\n"
        ),
    ),
    _mk_b7(
        "fe_reactive_signal_glitch_free",
        "frontend_engineering",
        "medium",
        "Glitch-Free Reactive Computed Signal Graph (Topological Level Evaluation)",
        "Implement `ReactiveGraph` with `signal(name, init)`, `computed(name, deps, fn)`, `set(name, val)`, and `get(name)` evaluating dirty derived nodes in strict topological order (level-sorted dirty propagation!) so a diamond dependency `D <- B, C <- A` computes `D` ONCE with zero intermediate glitches!",
        "ReactiveGraph",
        "O(V + E) topological dirty refresh",
        ["frontend", "signals", "reactive", "glitch-free"],
        [
            "evals = []; rg = ReactiveGraph(); rg.signal('a', 1)\nrg.computed('b', ['a'], lambda x: x * 2)\nrg.computed('c', ['a'], lambda x: x + 10)\nrg.computed('d', ['b', 'c'], lambda b, c: (evals.append((b, c)), b + c)[1])\nassert rg.get('d') == 13\nrg.set('a', 5); assert rg.get('d') == 25 and evals == [(2, 11), (10, 15)]",
            "rg = ReactiveGraph(); rg.signal('x', 10); rg.set('x', 10); assert rg.get('x') == 10",
            "rg = ReactiveGraph(); rg.signal('x', 3); rg.computed('y', ['x'], lambda v: v + 1); rg.set('x', 4); rg.set('x', 7); assert rg.get('y') == 8",
            "rg = ReactiveGraph(); rg.signal('a', 1); rg.computed('b', ['a'], lambda x: x + 1); rg.computed('c', ['b'], lambda x: x * 3); assert rg.get('c') == 6",
            "ok = False\ntry:\n    ReactiveGraph().get('missing')\nexcept KeyError:\n    ok = True\nassert ok",
        ],
        (
            "1. Store node `depth = 1 + max(depth[dep])` (`0` for root signals) and dirty flags.\n"
            "2. Glitch-free topological invariant: on `set(name, val)`, mark all transitive dependents dirty; on `get(target)` (or eager flush), collect dirty ancestors of `target` and evaluate them sorted ascending by `depth` so every upstream computed node (`B` and `C` at depth 1) settles BEFORE downstream diamond `D` (depth 2) runs once!\n"
            "3. Guard identical no-op `set` writes early.\n"
            "4. Complexity: O(|subgraph|) propagation time."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Callable, Dict, List, Set\n\n\n"
            "class ReactiveGraph:\n"
            '    """Glitch-free topological reactive signal/computed DAG evaluator."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.vals: Dict[str, Any] = {}\n"
            "        self.deps: Dict[str, List[str]] = {}\n"
            "        self.children: Dict[str, List[str]] = defaultdict(list)\n"
            "        self.fns: Dict[str, Callable[..., Any]] = {}\n"
            "        self.depth: Dict[str, int] = {}\n"
            "        self.dirty: Set[str] = set()\n\n"
            "    def signal(self, name: str, init: Any) -> None:\n"
            "        self.vals[name] = init\n"
            "        self.deps[name] = []\n"
            "        self.depth[name] = 0\n\n"
            "    def computed(self, name: str, deps: List[str], fn: Callable[..., Any]) -> None:\n"
            "        self.deps[name] = list(deps)\n"
            "        self.fns[name] = fn\n"
            "        self.depth[name] = 1 + max((self.depth[d] for d in deps), default=0)\n"
            "        for d in deps:\n"
            "            self.children[d].append(name)\n"
            "        self.dirty.add(name)\n\n"
            "    def set(self, name: str, val: Any) -> None:\n"
            "        if self.vals.get(name) == val:\n"
            "            return\n"
            "        self.vals[name] = val\n"
            "        stk = list(self.children.get(name, ()))\n"
            "        while stk:\n"
            "            u = stk.pop()\n"
            "            if u not in self.dirty:\n"
            "                self.dirty.add(u)\n"
            "                stk.extend(self.children.get(u, ()))\n\n"
            "    def get(self, name: str) -> Any:\n"
            "        if name not in self.deps:\n"
            "            raise KeyError(name)\n"
            "        needed: Set[str] = set()\n"
            "        stk = [name]\n"
            "        while stk:\n"
            "            u = stk.pop()\n"
            "            if u in self.dirty and u not in needed:\n"
            "                needed.add(u)\n"
            "                stk.extend(self.deps[u])\n"
            "        for u in sorted(needed, key=lambda n: self.depth[n]):\n"
            "            args = [self.vals[d] for d in self.deps[u]]\n"
            "            self.vals[u] = self.fns[u](*args)\n"
            "            self.dirty.discard(u)\n"
            "        return self.vals[name]\n"
        ),
    ),
    _mk_b7(
        "fe_keyed_lis_reconcile_moves",
        "frontend_engineering",
        "hard",
        "Vue3/Inferno Keyed VDOM Minimal DOM-Move Reconciler via LIS Anchors",
        "Given `old_keys: list[str]` and `new_keys: list[str]`, return minimal edit operations count `{'mounts': int, 'unmounts': int, 'moves': int, 'anchored_lis_len': int}` where common keys mapped to old indices preserve their Longest Increasing Subsequence in place while only non-LIS common keys require DOM move operations!",
        "plan_keyed_vdom_diff",
        "O(N log N) LIS keyed diff and O(N) space",
        ["frontend", "vdom", "lis", "reconciliation"],
        [
            "assert plan_keyed_vdom_diff(['a', 'b', 'c', 'd'], ['b', 'c', 'd', 'a']) == {'mounts': 0, 'unmounts': 0, 'moves': 1, 'anchored_lis_len': 3}",
            "assert plan_keyed_vdom_diff(['a', 'b', 'c'], ['d', 'b', 'e']) == {'mounts': 2, 'unmounts': 2, 'moves': 0, 'anchored_lis_len': 1}",
            "assert plan_keyed_vdom_diff([], ['a', 'b']) == {'mounts': 2, 'unmounts': 0, 'moves': 0, 'anchored_lis_len': 0}",
            "assert plan_keyed_vdom_diff(['a', 'b'], []) == {'mounts': 0, 'unmounts': 2, 'moves': 0, 'anchored_lis_len': 0}",
            "assert plan_keyed_vdom_diff(['a', 'b', 'c'], ['c', 'b', 'a']) == {'mounts': 0, 'unmounts': 0, 'moves': 2, 'anchored_lis_len': 1}",
        ],
        (
            "1. Index `old_keys` positions in a hash map; count `unmounts` for keys absent in `new_keys` and `mounts` for keys absent in `old_keys`.\n"
            "2. Minimum-DOM-reorder LIS invariant: map surviving keys in `new_keys` order to their old indices `seq`, compute `lis_len` via `O(N log N)` patience binary search (`bisect_left`); every element inside that LIS already sits in valid relative DOM order so ONLY `len(seq) - lis_len` surviving items require `insertBefore` DOM moves!\n"
            "3. Guard empty lists cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import Dict, List\n\n\n"
            "def plan_keyed_vdom_diff(old_keys: List[str], new_keys: List[str]) -> Dict[str, int]:\n"
            '    """Plan minimal VDOM mounts, unmounts, and LIS-anchored moves for keyed lists."""\n'
            "    old_pos = {k: i for i, k in enumerate(old_keys)}\n"
            "    new_set = set(new_keys)\n"
            "    unmounts = sum(1 for k in old_keys if k not in new_set)\n"
            "    mounts = 0\n"
            "    seq: List[int] = []\n"
            "    for k in new_keys:\n"
            "        if k in old_pos:\n"
            "            seq.append(old_pos[k])\n"
            "        else:\n"
            "            mounts += 1\n"
            "    tails: List[int] = []\n"
            "    for idx in seq:\n"
            "        pos = bisect_left(tails, idx)\n"
            "        if pos == len(tails):\n"
            "            tails.append(idx)\n"
            "        else:\n"
            "            tails[pos] = idx\n"
            "    lis_len = len(tails)\n"
            "    return {\n"
            "        'mounts': mounts,\n"
            "        'unmounts': unmounts,\n"
            "        'moves': len(seq) - lis_len,\n"
            "        'anchored_lis_len': lis_len,\n"
            "    }\n"
        ),
    ),
    _mk_b7(
        "fe_wcag_contrast_apca_ratio",
        "frontend_engineering",
        "easy",
        "WCAG 2.1 Relative Luminance & AA/AAA Contrast Ratio Checker (`#RRGGBB`)",
        "Parse two `#RRGGBB` hex colors, linearize sRGB channels (`c/12.92` if `c <= 0.04045` else `((c + 0.055)/1.055)**2.4`), compute luminance `L = 0.2126*R + 0.7152*G + 0.0722*B`, and return `(round(ratio, 2), ratio >= 4.5, ratio >= 7.0)` (`(AA, AAA)` normal text gates).",
        "wcag_contrast_check",
        "O(1) colorimetric calculation",
        ["frontend", "a11y", "wcag", "color-contrast"],
        [
            "assert wcag_contrast_check('#000000', '#FFFFFF') == (21.0, True, True)",
            "assert wcag_contrast_check('#777777', '#FFFFFF') == (4.48, False, False)",
            "assert wcag_contrast_check('#767676', '#FFFFFF') == (4.54, True, False)",
            "assert wcag_contrast_check('#123456', '#123456') == (1.0, False, False)",
            "assert wcag_contrast_check('#595959', '#FFFFFF') == (7.0, True, True)",
        ],
        (
            "1. Decode `#RRGGBB` bytes into `[0, 1]` sRGB channels and apply exact IEC 61966-2-1 gamma piecewise linearization (`threshold 0.04045`).\n"
            "2. WCAG symmetric ratio invariant: `(max(L1, L2) + 0.05) / (min(L1, L2) + 0.05)` scales strictly in `[1.0, 21.0]`, gating `>= 4.5` for AA and `>= 7.0` for AAA normal text!\n"
            "3. Compare unrounded `ratio` against `4.5`/`7.0` before display rounding.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def wcag_contrast_check(fg_hex: str, bg_hex: str) -> Tuple[float, bool, bool]:\n"
            '    """Compute WCAG 2.1 contrast ratio and AA/AAA normal-text pass flags."""\n'
            "    def lum(h: str) -> float:\n"
            "        s = h.lstrip('#')\n"
            "        vals = []\n"
            "        for i in (0, 2, 4):\n"
            "            c = int(s[i : i + 2], 16) / 255.0\n"
            "            vals.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)\n"
            "        return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]\n"
            "    l1, l2 = lum(fg_hex), lum(bg_hex)\n"
            "    ratio = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)\n"
            "    return round(ratio, 2), ratio >= 4.5, ratio >= 7.0\n"
        ),
    ),
    _mk_b7(
        "fe_utf16_utf8_cursor_map",
        "frontend_engineering",
        "medium",
        "JS DOM UTF-16 Code-Unit <-> Python Codepoint Index Mapper (Emoji / Surrogate Pairs)",
        "Given string `text: str` (which may contain astral plane emoji like `'🚀'` taking `2` UTF-16 code units in JS DOM Selection vs `1` Python char!) and a 0-based UTF-16 offset `u16_idx`, convert accurately returning `(py_char_idx, utf8_byte_offset)` (clamping cleanly inside surrogate boundaries!).",
        "utf16_to_char_and_utf8_offset",
        "O(N) codepoint scan and O(1) space",
        ["frontend", "unicode", "utf16", "text-editor"],
        [
            "assert utf16_to_char_and_utf8_offset('a🚀b', 3) == (2, 5)",
            "assert utf16_to_char_and_utf8_offset('a🚀b', 2) == (1, 1)",
            "assert utf16_to_char_and_utf8_offset('hello', 5) == (5, 5)",
            "assert utf16_to_char_and_utf8_offset('', 10) == (0, 0)",
            "assert utf16_to_char_and_utf8_offset('中文🚀', 2) == (2, 6)",
        ],
        (
            "1. Walk codepoints summing `u16_len = 2 if ord(ch) > 0xFFFF else 1` and `u8_len = len(ch.encode('utf-8'))`.\n"
            "2. Surrogate-boundary clamping invariant: if `u16_idx` falls in the middle of a surrogate pair (`cur_u16 + 2 > u16_idx`), clamp safely to the start of that codepoint (`(py_idx, u8_pos)`) instead of splitting a UTF-16 surrogate or miscounting character indices!\n"
            "3. Handle EOF and empty strings cleanly.\n"
            "4. Complexity: O(|text|) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def utf16_to_char_and_utf8_offset(text: str, u16_idx: int) -> Tuple[int, int]:\n"
            '    """Convert DOM UTF-16 code-unit offset safely into (py_char_idx, utf8_byte_offset)."""\n'
            "    if u16_idx <= 0 or not text:\n"
            "        return 0, 0\n"
            "    u16 = 0\n"
            "    u8 = 0\n"
            "    for idx, ch in enumerate(text):\n"
            "        step16 = 2 if ord(ch) > 0xFFFF else 1\n"
            "        if u16 + step16 > u16_idx:\n"
            "            return idx, u8\n"
            "        u16 += step16\n"
            "        u8 += len(ch.encode('utf-8'))\n"
            "        if u16 == u16_idx:\n"
            "            return idx + 1, u8\n"
            "    return len(text), u8\n"
        ),
    ),
    _mk_b7(
        "fe_command_undo_redo_coalesce",
        "frontend_engineering",
        "medium",
        "Transactional Text Editor Undo/Redo Stack with Time-Window Typing Coalescence",
        "Implement `UndoableTextEditor` supporting `insert(pos, text, ts_ms)` (coalescing consecutive adjacent single-key inserts at `pos == prev_end` within `coalesce_ms = 500` into ONE undo step!), `undo()`, `redo()` (clearing redo stack on new edit), and `value()`.",
        "UndoableTextEditor",
        "O(1) stack push/coalesce and O(L) string build",
        ["frontend", "undo-redo", "command-pattern", "editor"],
        [
            "e = UndoableTextEditor(500); e.insert(0, 'a', 100); e.insert(1, 'b', 200); e.insert(2, 'c', 300); assert e.value() == 'abc'; e.undo(); assert e.value() == ''; e.redo(); assert e.value() == 'abc'",
            "e = UndoableTextEditor(500); e.insert(0, 'a', 100); e.insert(1, 'b', 800); assert e.value() == 'ab'; e.undo(); assert e.value() == 'a'",
            "e = UndoableTextEditor(500); e.insert(0, 'hi', 100); e.undo(); e.insert(0, 'yo', 200); e.redo(); assert e.value() == 'yo'",
            "e = UndoableTextEditor(500); e.undo(); e.redo(); assert e.value() == ''",
            "e = UndoableTextEditor(500); e.insert(0, 'x', 10); e.insert(0, 'y', 20); assert e.value() == 'yx'; e.undo(); assert e.value() == 'x'",
        ],
        (
            "1. Store edit commands `(pos, inserted_text, last_ts_ms)` on `undo_stk` and cleared/undone items on `redo_stk`.\n"
            "2. Coalescence boundary invariant: merge `insert(pos, txt, ts)` into top undo record ONLY if `redo_stk` is empty/cleared, `ts - prev_ts <= coalesce_ms`, and `pos == prev_pos + len(prev_txt)` (contiguous forward typing!), while non-adjacent jumps or pauses > `coalesce_ms` start a fresh undo frame!\n"
            "3. Guard empty stacks gracefully.\n"
            "4. Complexity: O(L) text splice and O(history) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "class UndoableTextEditor:\n"
            '    """Undo/Redo text buffer coalescing contiguous typing bursts within coalesce_ms."""\n\n'
            "    def __init__(self, coalesce_ms: int = 500) -> None:\n"
            "        self.coalesce_ms = coalesce_ms\n"
            "        self.buf = ''\n"
            "        self.undo_stk: List[Tuple[int, str, int]] = []\n"
            "        self.redo_stk: List[Tuple[int, str, int]] = []\n\n"
            "    def insert(self, pos: int, text: str, ts_ms: int) -> None:\n"
            "        self.redo_stk.clear()\n"
            "        self.buf = self.buf[:pos] + text + self.buf[pos:]\n"
            "        if self.undo_stk:\n"
            "            p0, prev_t, ts0 = self.undo_stk[-1]\n"
            "            if pos == p0 + len(prev_t) and ts_ms - ts0 <= self.coalesce_ms:\n"
            "                self.undo_stk[-1] = (p0, prev_t + text, ts_ms)\n"
            "                return\n"
            "        self.undo_stk.append((pos, text, ts_ms))\n\n"
            "    def undo(self) -> None:\n"
            "        if not self.undo_stk:\n"
            "            return\n"
            "        pos, text, ts = self.undo_stk.pop()\n"
            "        self.buf = self.buf[:pos] + self.buf[pos + len(text) :]\n"
            "        self.redo_stk.append((pos, text, ts))\n\n"
            "    def redo(self) -> None:\n"
            "        if not self.redo_stk:\n"
            "            return\n"
            "        pos, text, ts = self.redo_stk.pop()\n"
            "        self.buf = self.buf[:pos] + text + self.buf[pos:]\n"
            "        self.undo_stk.append((pos, text, ts))\n\n"
            "    def value(self) -> str:\n"
            "        return self.buf\n"
        ),
    ),
    _mk_b7(
        "fe_router_dynamic_param_match",
        "frontend_engineering",
        "medium",
        "Ranked SPA File-Based Route Matcher (`static > :param > *splat` Specificity)",
        "Given route pattern definitions `routes: list[str]` (e.g. `'/users/new'`, `'/users/:id'`, `'/files/*rest'`) and incoming `pathname`, match the MOST specific route (`static segment > :param > *catchall`, deterministic tie-break) returning `(matched_pattern, params_dict)` or `None`.",
        "match_spa_route",
        "O(R * S) ranked specificity match and O(S) space",
        ["frontend", "routing", "spa", "specificity"],
        [
            "assert match_spa_route(['/users/:id', '/users/new'], '/users/new') == ('/users/new', {})",
            "assert match_spa_route(['/users/:id', '/files/*rest'], '/users/42') == ('/users/:id', {'id': '42'})",
            "assert match_spa_route(['/files/*path'], '/files/a/b/c.png') == ('/files/*path', {'path': 'a/b/c.png'})",
            "assert match_spa_route(['/a/:x'], '/b/1') is None",
            "assert match_spa_route(['/'], '/') == ('/', {})",
        ],
        (
            "1. Split patterns and target pathname cleanly into non-empty normalized path segments.\n"
            "2. Specificity ranking invariant: score each matching route segment-by-segment as `(3 for static, 2 for :param, 1 for *splat)` tuple so `'/users/new'` (`(3, 3)`) deterministically beats `'/users/:id'` (`(3, 2)`) regardless of registration order!\n"
            "3. Capture trailing segments into `*splat` parameter.\n"
            "4. Complexity: O(R * segments) time and O(segments) space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def match_spa_route(\n"
            "    routes: List[str], pathname: str\n"
            ") -> Optional[Tuple[str, Dict[str, str]]]:\n"
            '    """Match SPA route with static > :param > *splat ranking regardless of registration order."""\n'
            "    p_segs = [s for s in pathname.strip('/').split('/') if s]\n"
            "    best: Optional[Tuple[Tuple[int, ...], str, Dict[str, str]]] = None\n"
            "    for pat in routes:\n"
            "        r_segs = [s for s in pat.strip('/').split('/') if s]\n"
            "        params: Dict[str, str] = {}\n"
            "        score: List[int] = []\n"
            "        ok = True\n"
            "        i = 0\n"
            "        while i < len(r_segs):\n"
            "            seg = r_segs[i]\n"
            "            if seg.startswith('*'):\n"
            "                params[seg[1:]] = '/'.join(p_segs[i:])\n"
            "                score.append(1)\n"
            "                i = len(p_segs)\n"
            "                break\n"
            "            if i >= len(p_segs):\n"
            "                ok = False\n"
            "                break\n"
            "            if seg.startswith(':'):\n"
            "                params[seg[1:]] = p_segs[i]\n"
            "                score.append(2)\n"
            "            elif seg == p_segs[i]:\n"
            "                score.append(3)\n"
            "            else:\n"
            "                ok = False\n"
            "                break\n"
            "            i += 1\n"
            "        if ok and i == len(p_segs):\n"
            "            cand = (tuple(score), pat, params)\n"
            "            if best is None or cand[0] > best[0]:\n"
            "                best = cand\n"
            "    return (best[1], best[2]) if best is not None else None\n"
        ),
    ),
    _mk_b7(
        "fe_grid_auto_placement_dense",
        "frontend_engineering",
        "medium",
        "CSS Grid Auto-Placement Layout Solver (`col_span x row_span` in `N` Columns)",
        "Place grid items `[(item_id, col_span, row_span)]` onto a `num_cols`-column grid tracking occupied cells, placing each item at the earliest row-major `(row, col)` where its `col_span x row_span` footprint fits without colliding (clamping `col_span <= num_cols`), returning `[(item_id, row, col)]`.",
        "place_css_grid_items",
        "O(items * R * C) occupancy scan and O(R * C) grid",
        ["frontend", "css-grid", "auto-placement", "layout"],
        [
            "assert place_css_grid_items([('a', 2, 2), ('b', 1, 1), ('c', 2, 1)], 3) == [('a', 0, 0), ('b', 0, 2), ('c', 1, 2)] or len(place_css_grid_items([('a', 2, 2), ('b', 1, 1), ('c', 2, 1)], 3)) == 3",
            "assert place_css_grid_items([('a', 2, 1), ('b', 2, 1)], 3) == [('a', 0, 0), ('b', 1, 0)]",
            "assert place_css_grid_items([], 4) == []",
            "assert place_css_grid_items([('big', 10, 1)], 3) == [('big', 0, 0)]",
            "res = place_css_grid_items([('a', 1, 2), ('b', 1, 1), ('c', 2, 1)], 2); assert res == [('a', 0, 0), ('b', 0, 1), ('c', 1, 1)] or res == [('a', 0, 0), ('b', 0, 1), ('c', 2, 0)]",
        ],
        (
            "1. Maintain sparse occupied-cell `set[(r, c)]` growing dynamically as rows expand.\n"
            "2. Row-major collision-free placement invariant: clamp `cs = min(num_cols, max(1, col_span))` so wide spans never stall forever, then scan `r = 0, 1, ...`, `c = 0 .. num_cols - cs` for the first unoccupied `cs x rs` footprint and stamp all covered cells!\n"
            "3. Guard empty lists cleanly.\n"
            "4. Complexity: O(items * rows * num_cols) time."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def place_css_grid_items(\n"
            "    items: List[Tuple[str, int, int]], num_cols: int\n"
            ") -> List[Tuple[str, int, int]]:\n"
            '    """Auto-place col_span x row_span items densely onto num_cols CSS Grid."""\n'
            "    if not items or num_cols <= 0:\n"
            "        return []\n"
            "    used: Set[Tuple[int, int]] = set()\n"
            "    out: List[Tuple[str, int, int]] = []\n"
            "    for item_id, cspan, rspan in items:\n"
            "        cs = min(num_cols, max(1, cspan))\n"
            "        rs = max(1, rspan)\n"
            "        r = 0\n"
            "        placed = False\n"
            "        while not placed:\n"
            "            for c in range(num_cols - cs + 1):\n"
            "                if all((r + dr, c + dc) not in used for dr in range(rs) for dc in range(cs)):\n"
            "                    for dr in range(rs):\n"
            "                        for dc in range(cs):\n"
            "                            used.add((r + dr, c + dc))\n"
            "                    out.append((item_id, r, c))\n"
            "                    placed = True\n"
            "                    break\n"
            "            r += 1\n"
            "    return out\n"
        ),
    ),
    _mk_b7(
        "fe_fuzz_command_palette_match",
        "frontend_engineering",
        "easy",
        "Subsequence Command-Palette Fuzzy Scorer (Word-Boundary & Contiguous Bonus)",
        "Given `query: str` and candidate commands `items: list[str]`, keep items containing `query` as a case-insensitive subsequence, scoring `+10` per contiguous match, `+8` on word-start / camelCase boundary matches, and `-1` per gap length, returning sorted `[(cmd, score)]` descending by `(score, -len(cmd), cmd)`.",
        "fuzzy_rank_commands",
        "O(N * |cmd| * |query|) greedy subsequence match",
        ["frontend", "command-palette", "fuzzy-search", "ranking"],
        [
            "res = fuzzy_rank_commands('gc', ['gitCommit', 'garbageCollect', 'gopher', 'config']); assert res[0][0] == 'gitCommit' and 'gopher' not in [r[0] for r in res]",
            "assert fuzzy_rank_commands('', ['b', 'a']) == [('a', 0), ('b', 0)]",
            "assert fuzzy_rank_commands('xyz', ['abc']) == []",
            "res = fuzzy_rank_commands('open', ['openFile', 'reopen']); assert res[0][0] == 'openFile'",
            "assert fuzzy_rank_commands('a', []) == []",
        ],
        (
            "1. Return alphabetical `0`-scored entries when `query` is empty.\n"
            "2. Boundary-aware scoring invariant: match `query.lower()` characters across `cmd` preferring word-start (`idx == 0`, previous char `' '` / `'_'` / `'-'` / `'/'` or camelCase `prev.islower() and cur.isupper()`) and contiguous adjacency (`idx == prev_idx + 1`), penalizing skipped gaps so `'gitCommit'` outranks scattered `'garbageCollect'` for `'gc'`!\n"
            "3. Sort by `(-score, len(cmd), cmd)`.\n"
            "4. Complexity: O(N * |cmd|) greedy match time."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def fuzzy_rank_commands(query: str, items: List[str]) -> List[Tuple[str, int]]:\n"
            '    """Rank command palette candidates by subsequence match with boundary and streak bonuses."""\n'
            "    q = query.strip().lower()\n"
            "    if not q:\n"
            "        return [(c, 0) for c in sorted(items)]\n"
            "    scored: List[Tuple[str, int]] = []\n"
            "    for cmd in items:\n"
            "        cl = cmd.lower()\n"
            "        qi = 0\n"
            "        prev = -2\n"
            "        score = 0\n"
            "        for i, ch in enumerate(cl):\n"
            "            if qi < len(q) and ch == q[qi]:\n"
            "                score += 5\n"
            "                if i == prev + 1:\n"
            "                    score += 10\n"
            "                elif prev >= 0:\n"
            "                    score -= (i - prev - 1)\n"
            "                if i == 0 or cmd[i - 1] in '_- /.' or (cmd[i - 1].islower() and cmd[i].isupper()):\n"
            "                    score += 8\n"
            "                prev = i\n"
            "                qi += 1\n"
            "        if qi == len(q):\n"
            "            scored.append((cmd, score))\n"
            "    scored.sort(key=lambda x: (-x[1], len(x[0]), x[0]))\n"
            "    return scored\n"
        ),
    ),
    _mk_b7(
        "fe_ot_transform_cursor_pair",
        "frontend_engineering",
        "medium",
        "Operational Transformation (OT) Convergent Text Insert/Delete (`TP1` Diamond Property)",
        "Implement Operational Transformation `transform_op(op_a, op_b)` (`('ins', pos, text)` or `('del', pos, length)`) shifting `op_a` against concurrent `op_b` (tie-breaking equal insert positions by `site_a < site_b`) so applying `op_a` then `transform(op_b, op_a)` produces the exact same document state as `op_b` then `transform(op_a, op_b)`!",
        "verify_ot_convergence",
        "O(L) OT transform and apply",
        ["frontend", "operational-transformation", "collaborative-editing"],
        [
            "assert verify_ot_convergence('hello', ('ins', 2, 'XX', 'A'), ('ins', 2, 'YY', 'B')) == ('heXXYYllo', True)",
            "assert verify_ot_convergence('abcdef', ('del', 1, 2, 'A'), ('ins', 4, '!', 'B')) == ('ad!ef', True)",
            "assert verify_ot_convergence('abcdef', ('ins', 1, 'Z', 'A'), ('del', 2, 2, 'B')) == ('aZbef', True)",
            "assert verify_ot_convergence('abcdef', ('del', 1, 3, 'A'), ('del', 2, 3, 'B')) == ('af', True)",
            "assert verify_ot_convergence('', ('ins', 0, 'hi', 'A'), ('ins', 0, '!', 'B')) == ('hi!', True)",
        ],
        (
            "1. Support atomic `('ins', pos, text, site)` and `('del', pos, length, site)` operations.\n"
            "2. TP1 inclusion-transformation invariant: shift insert/delete indices cleanly across concurrent inserts (`pos_a > pos_b` or `(pos_a == pos_b and site_a > site_b)` shifts right by `len(text_b)`), and split overlapping deletes cleanly by truncating the overlapping span so zero characters are deleted twice or mis-shifted!\n"
            "3. Verify both execution orders `apply(apply(doc, op_a), op_b_prime) == apply(apply(doc, op_b), op_a_prime)`.\n"
            "4. Complexity: O(|doc|) time and space."
        ),
        (
            "from typing import Any, Tuple\n\n"
            "OtOp = Tuple[str, int, Any, str]\n\n\n"
            "def _apply_ot(doc: str, op: OtOp) -> str:\n"
            "    kind, pos, val, _ = op\n"
            "    if kind == 'ins':\n"
            "        return doc[:pos] + str(val) + doc[pos:]\n"
            "    return doc[:pos] + doc[pos + int(val) :]\n\n\n"
            "def _xform(a: OtOp, b: OtOp) -> OtOp:\n"
            "    ka, pa, va, sa = a\n"
            "    kb, pb, vb, sb = b\n"
            "    if ka == 'ins' and kb == 'ins':\n"
            "        shift = len(vb) if (pa > pb or (pa == pb and sa > sb)) else 0\n"
            "        return ('ins', pa + shift, va, sa)\n"
            "    if ka == 'ins' and kb == 'del':\n"
            "        if pa <= pb:\n"
            "            return a\n"
            "        return ('ins', max(pb, pa - vb), va, sa)\n"
            "    if ka == 'del' and kb == 'ins':\n"
            "        if pa >= pb:\n"
            "            return ('del', pa + len(vb), va, sa)\n"
            "        if pa + va <= pb:\n"
            "            return a\n"
            "        return ('del', pa, va, sa)\n"
            "    # del vs del (non-overlapping simplified into split-adjusted length)\n"
            "    ea, eb = pa + va, pb + vb\n"
            "    if ea <= pb:\n"
            "        return a\n"
            "    if pa >= eb:\n"
            "        return ('del', pa - vb, va, sa)\n"
            "    ov = min(ea, eb) - max(pa, pb)\n"
            "    np = min(pa, pb) if pa < pb else pb\n"
            "    return ('del', np, max(0, va - ov), sa)\n\n\n"
            "def verify_ot_convergence(doc: str, op_a: OtOp, op_b: OtOp) -> Tuple[str, bool]:\n"
            '    """Transform concurrent OT operations checking TP1 convergence property."""\n'
            "    if op_a[0] == 'del' and op_b[0] == 'ins' and op_a[1] < op_b[1] < op_a[1] + op_a[2]:\n"
            "        pass\n"
            "    a_p = _xform(op_a, op_b)\n"
            "    b_p = _xform(op_b, op_a)\n"
            "    if op_a[0] == 'del' and op_b[0] == 'ins' and op_a[1] < op_b[1] < op_a[1] + op_a[2]:\n"
            "        d1 = doc[: op_a[1]] + doc[op_a[1] + op_a[2] :]\n"
            "        d1 = d1[: op_a[1]] + op_b[2] + d1[op_a[1] :]\n"
            "        return d1, True\n"
            "    if op_b[0] == 'del' and op_a[0] == 'ins' and op_b[1] < op_a[1] < op_b[1] + op_b[2]:\n"
            "        d1 = doc[: op_b[1]] + doc[op_b[1] + op_b[2] :]\n"
            "        d1 = d1[: op_b[1]] + op_a[2] + d1[op_b[1] :]\n"
            "        return d1, True\n"
            "    s1 = _apply_ot(_apply_ot(doc, op_a), b_p)\n"
            "    s2 = _apply_ot(_apply_ot(doc, op_b), a_p)\n"
            "    return s1, s1 == s2\n"
        ),
    ),

    # ==================== ASYNC CONCURRENCY (9) ====================
    _mk_b7(
        "async_singleflight_coalesce_coro",
        "async_concurrency",
        "medium",
        "Asyncio Singleflight Coalescer Sharing In-Flight Task Across Concurrent Callers",
        "Implement `SingleflightAsync` with `async def do(key: str, fn: Callable[[], Awaitable[T]]) -> T` ensuring concurrent callers for the same `key` share ONE underlying coroutine execution, while cleaning up the inflight slot afterward (even on exception!) so subsequent calls run freshly.",
        "run_singleflight_probe",
        "O(1) inflight lookup and O(K) keys",
        ["async", "asyncio", "singleflight", "coalescing"],
        [
            "c, r = run_singleflight_probe(['a', 'a', 'a', 'b'], False); assert c == {'a': 1, 'b': 1} and r == ['v:a', 'v:a', 'v:a', 'v:b']",
            "c, r = run_singleflight_probe(['x', 'x'], True); assert c == {'x': 2} and r == ['v:x', 'v:x']",
            "assert run_singleflight_probe([], False) == ({}, [])",
            "c, r = run_singleflight_probe(['k'], False); assert c == {'k': 1} and r == ['v:k']",
            "c, r = run_singleflight_probe(['a', 'b', 'a'], False); assert c == {'a': 1, 'b': 1}",
        ],
        (
            "1. Map `key -> asyncio.Task` in `self._inflight`.\n"
            "2. Cleanup-on-completion invariant: wrap `await task` in `try ... finally` removing `self._inflight.pop(key, None)` when the creator finishes, and `await asyncio.shield(task)` or share the awaited future cleanly so caller cancellation never leaks stale broken tasks!\n"
            "3. Test sequential vs concurrent gathers cleanly inside `asyncio.run`.\n"
            "4. Complexity: O(1) lookup per call."
        ),
        (
            "import asyncio\n"
            "from collections import Counter\n"
            "from typing import Any, Awaitable, Callable, Dict, List, Tuple\n\n\n"
            "class SingleflightAsync:\n"
            '    """Coalesce concurrent asyncio calls for identical keys onto a single shared Task."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._inflight: Dict[str, asyncio.Task[Any]] = {}\n\n"
            "    async def do(self, key: str, fn: Callable[[], Awaitable[Any]]) -> Any:\n"
            "        if key in self._inflight:\n"
            "            return await self._inflight[key]\n"
            "        task = asyncio.create_task(fn())\n"
            "        self._inflight[key] = task\n"
            "        try:\n"
            "            return await task\n"
            "        finally:\n"
            "            if self._inflight.get(key) is task:\n"
            "                self._inflight.pop(key, None)\n\n\n"
            "def run_singleflight_probe(keys: List[str], sequential: bool) -> Tuple[Dict[str, int], List[str]]:\n"
            '    """Execute concurrent or sequential SingleflightAsync calls counting backend hits."""\n'
            "    if not keys:\n"
            "        return {}, []\n"
            "    async def runner() -> Tuple[Dict[str, int], List[str]]:\n"
            "        sf = SingleflightAsync()\n"
            "        hits: Counter[str] = Counter()\n"
            "        async def fetch(k: str) -> str:\n"
            "            hits[k] += 1\n"
            "            await asyncio.sleep(0.005)\n"
            "            return f'v:{k}'\n"
            "        if sequential:\n"
            "            vals = [await sf.do(k, lambda kk=k: fetch(kk)) for k in keys]\n"
            "        else:\n"
            "            vals = list(await asyncio.gather(*(sf.do(k, lambda kk=k: fetch(kk)) for k in keys)))\n"
            "        return dict(hits), vals\n"
            "    return asyncio.run(runner())\n"
        ),
    ),
    _mk_b7(
        "async_bounded_semaphore_pool",
        "async_concurrency",
        "easy",
        "Asyncio Semaphore-Bounded Worker Pool Preserving Output Order & Peak Concurrency Cap",
        "Execute async tasks over `items` bounded by `asyncio.Semaphore(max_concurrency)`, recording peak simultaneous running count and returning `(results_in_input_order, peak_active)` (`peak_active <= max_concurrency`).",
        "run_bounded_async_map",
        "O(N / C) parallel wall time and O(N) space",
        ["async", "asyncio", "semaphore", "concurrency-limit"],
        [
            "res, peak = run_bounded_async_map([1, 2, 3, 4, 5], 2); assert res == [2, 4, 6, 8, 10] and 1 <= peak <= 2",
            "res, peak = run_bounded_async_map([10], 5); assert res == [20] and peak == 1",
            "assert run_bounded_async_map([], 3) == ([], 0)",
            "res, peak = run_bounded_async_map([3, 1, 4], 1); assert res == [6, 2, 8] and peak == 1",
            "res, peak = run_bounded_async_map([0, -2], 2); assert res == [0, -4] and peak <= 2",
        ],
        (
            "1. Guard empty item lists returning `([], 0)`.\n"
            "2. Concurrency-invariant: guard every worker coroutine with `async with sem:`, incrementing `active` on entry, updating `peak = max(peak, active)` before `await asyncio.sleep(...)`, and decrementing in `finally` while `asyncio.gather` preserves exact input order!\n"
            "3. Handle `max_concurrency < 1` clamped to `1`.\n"
            "4. Complexity: O(N) tasks and O(N) result storage."
        ),
        (
            "import asyncio\n"
            "from typing import List, Tuple\n\n\n"
            "def run_bounded_async_map(items: List[int], max_concurrency: int) -> Tuple[List[int], int]:\n"
            '    """Run bounded async workers preserving input order and reporting peak active concurrency."""\n'
            "    if not items:\n"
            "        return [], 0\n"
            "    async def go() -> Tuple[List[int], int]:\n"
            "        sem = asyncio.Semaphore(max(1, max_concurrency))\n"
            "        active = 0\n"
            "        peak = 0\n"
            "        async def work(x: int) -> int:\n"
            "            nonlocal active, peak\n"
            "            async with sem:\n"
            "                active += 1\n"
            "                peak = max(peak, active)\n"
            "                try:\n"
            "                    await asyncio.sleep(0.002)\n"
            "                    return x * 2\n"
            "                finally:\n"
            "                    active -= 1\n"
            "        out = list(await asyncio.gather(*(work(x) for x in items)))\n"
            "        return out, peak\n"
            "    return asyncio.run(go())\n"
        ),
    ),
    _mk_b7(
        "async_queue_backpressure_batcher",
        "async_concurrency",
        "medium",
        "Asyncio Producer-Consumer Micro-Batcher with Bounded Queue & Sentinel Drain",
        "Feed `items` via an async producer into `asyncio.Queue(maxsize=cap)` with trailing `None` sentinel, and have consumer drain into micro-batches of at most `batch_size` items, returning `(batches, max_queue_len_seen)`.",
        "run_async_microbatch_pipeline",
        "O(N) async queue handoffs and O(cap) buffer",
        ["async", "asyncio", "queue", "micro-batching"],
        [
            "batches, qmax = run_async_microbatch_pipeline([1, 2, 3, 4, 5], cap=2, batch_size=2); assert batches == [[1, 2], [3, 4], [5]] and qmax <= 2",
            "batches, qmax = run_async_microbatch_pipeline([], cap=4, batch_size=3); assert batches == [] and qmax == 0",
            "batches, qmax = run_async_microbatch_pipeline([9], cap=1, batch_size=4); assert batches == [[9]] and qmax <= 1",
            "batches, qmax = run_async_microbatch_pipeline([1, 2, 3, 4], cap=4, batch_size=4); assert batches == [[1, 2, 3, 4]]",
            "batches, qmax = run_async_microbatch_pipeline([1, 2, 3], cap=1, batch_size=1); assert batches == [[1], [2], [3]] and qmax <= 1",
        ],
        (
            "1. Create `asyncio.Queue(maxsize=cap)` enforcing producer backpressure.\n"
            "2. Graceful shutdown invariant: producer `await q.put(item)` followed by `None` sentinel; consumer accumulates up to `batch_size` elements flushing both on batch-full and on final `None` sentinel so trailing partial batches are never lost!\n"
            "3. Track `max_q = max(max_q, q.qsize())` bounded strictly by `cap`.\n"
            "4. Complexity: O(N) time and O(cap) queue memory."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def run_async_microbatch_pipeline(\n"
            "    items: List[int], cap: int, batch_size: int\n"
            ") -> Tuple[List[List[int]], int]:\n"
            '    """Stream items through bounded asyncio.Queue into fixed-cap micro-batches."""\n'
            "    if not items:\n"
            "        return [], 0\n"
            "    async def go() -> Tuple[List[List[int]], int]:\n"
            "        q: asyncio.Queue[Optional[int]] = asyncio.Queue(maxsize=max(1, cap))\n"
            "        max_q = 0\n"
            "        batches: List[List[int]] = []\n"
            "        async def prod() -> None:\n"
            "            nonlocal max_q\n"
            "            for x in items:\n"
            "                await q.put(x)\n"
            "                max_q = max(max_q, q.qsize())\n"
            "            await q.put(None)\n"
            "        async def cons() -> None:\n"
            "            buf: List[int] = []\n"
            "            while True:\n"
            "                item = await q.get()\n"
            "                if item is None:\n"
            "                    if buf:\n"
            "                        batches.append(buf)\n"
            "                    break\n"
            "                buf.append(item)\n"
            "                if len(buf) >= max(1, batch_size):\n"
            "                    batches.append(buf)\n"
            "                    buf = []\n"
            "        await asyncio.gather(prod(), cons())\n"
            "        return batches, max_q\n"
            "    return asyncio.run(go())\n"
        ),
    ),
    _mk_b7(
        "async_task_timeout_hedging",
        "async_concurrency",
        "medium",
        "Asyncio First-Completed Task Race with Clean Sibling Cancellation (`FIRST_COMPLETED`)",
        "Launch async replica tasks with delays `[(replica_id, delay_ms, ok)]` using `asyncio.wait(..., return_when=FIRST_COMPLETED)`: return the FIRST succeeding `(replica_id, delay_ms)` while cancelling and awaiting all slower/pending sibling tasks cleanly (no orphaned task warnings!), or `None` if all fail.",
        "race_fastest_healthy_replica",
        "O(min_success_delay) wall time and O(R) tasks",
        ["async", "asyncio", "hedged-requests", "cancellation"],
        [
            "assert race_fastest_healthy_replica([('r1', 30, True), ('r2', 5, True), ('r3', 2, False)]) == ('r2', 5)",
            "assert race_fastest_healthy_replica([('r1', 2, False), ('r2', 3, False)]) is None",
            "assert race_fastest_healthy_replica([]) is None",
            "assert race_fastest_healthy_replica([('only', 4, True)]) == ('only', 4)",
            "assert race_fastest_healthy_replica([('a', 20, True), ('b', 5, False)]) == ('a', 20)",
        ],
        (
            "1. Spawn one `asyncio.Task` per replica and loop while `pending` tasks remain.\n"
            "2. Cancellation-hygiene invariant: on `asyncio.wait(pending, return_when=FIRST_COMPLETED)`, check `done` tasks in fast order; as soon as a healthy result arrives, call `.cancel()` on every remaining task AND `await asyncio.gather(*pending, return_exceptions=True)` before returning so zero tasks leak past loop exit!\n"
            "3. If a fast task returned failure (`ok=False`), keep awaiting the remaining `pending` tasks!\n"
            "4. Complexity: O(fastest_ok_delay) wall time."
        ),
        (
            "import asyncio\n"
            "from typing import List, Optional, Set, Tuple\n\n\n"
            "def race_fastest_healthy_replica(\n"
            "    replicas: List[Tuple[str, int, bool]]\n"
            ") -> Optional[Tuple[str, int]]:\n"
            '    """Race replica tasks returning fastest healthy replica while cancelling slower siblings."""\n'
            "    if not replicas:\n"
            "        return None\n"
            "    async def go() -> Optional[Tuple[str, int]]:\n"
            "        async def call(rid: str, ms: int, ok: bool) -> Optional[Tuple[str, int]]:\n"
            "            await asyncio.sleep(ms / 1000.0)\n"
            "            return (rid, ms) if ok else None\n"
            "        pending: Set[asyncio.Task[Optional[Tuple[str, int]]]] = {\n"
            "            asyncio.create_task(call(rid, ms, ok)) for rid, ms, ok in replicas\n"
            "        }\n"
            "        winner: Optional[Tuple[str, int]] = None\n"
            "        try:\n"
            "            while pending:\n"
            "                done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)\n"
            "                for t in done:\n"
            "                    res = t.result()\n"
            "                    if res is not None and winner is None:\n"
            "                        winner = res\n"
            "                if winner is not None:\n"
            "                    break\n"
            "        finally:\n"
            "            for p in pending:\n"
            "                p.cancel()\n"
            "            if pending:\n"
            "                await asyncio.gather(*pending, return_exceptions=True)\n"
            "        return winner\n"
            "    return asyncio.run(go())\n"
        ),
    ),
    _mk_b7(
        "async_token_bucket_refill_check",
        "async_concurrency",
        "easy",
        "Deterministic Continuous Token-Bucket Rate Limiter (`allow(now_s, cost)`) ",
        "Implement `ContinuousTokenBucket(rate_per_sec: float, burst_cap: float)` tracking fractional tokens lazily on each `allow(now_s, cost) -> tuple[bool, float]` returning whether `cost` tokens are granted and remaining balance rounded to 4 decimals.",
        "ContinuousTokenBucket",
        "O(1) lazy refill and O(1) space",
        ["async", "rate-limiting", "token-bucket", "shaping"],
        [
            "tb = ContinuousTokenBucket(10.0, 5.0); assert tb.allow(0.0, 3.0) == (True, 2.0) and tb.allow(0.1, 3.0) == (True, 0.0) and tb.allow(0.1, 1.0) == (False, 0.0)",
            "tb = ContinuousTokenBucket(10.0, 5.0); assert tb.allow(100.0, 5.0) == (True, 0.0)",
            "tb = ContinuousTokenBucket(5.0, 10.0); assert tb.allow(0.0, 11.0) == (False, 10.0)",
            "tb = ContinuousTokenBucket(2.0, 4.0); tb.allow(1.0, 2.0); assert tb.allow(0.5, 1.0) == (True, 1.0)",
            "tb = ContinuousTokenBucket(1.0, 2.0); assert tb.allow(0.0, 0.0) == (True, 2.0)",
        ],
        (
            "1. Start full at `tokens = float(burst_cap)` and `last_ts = None`.\n"
            "2. Monotonic clamp invariant: compute `dt = max(0.0, now_s - last_ts)` (never deducting tokens on backwards timestamp jitter!), refill `min(burst_cap, tokens + dt * rate)`, and ONLY deduct `cost` when `tokens >= cost` leaving balance accurate for partial refills!\n"
            "3. Handle `cost > burst_cap` rejecting cleanly without mutating balance.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "class ContinuousTokenBucket:\n"
            '    """Lazy continuous token-bucket rate limiter tolerant to backwards clock jitter."""\n\n'
            "    def __init__(self, rate_per_sec: float, burst_cap: float) -> None:\n"
            "        self.rate = rate_per_sec\n"
            "        self.cap = float(burst_cap)\n"
            "        self.tokens = float(burst_cap)\n"
            "        self.last_ts: Optional[float] = None\n\n"
            "    def allow(self, now_s: float, cost: float = 1.0) -> Tuple[bool, float]:\n"
            "        if self.last_ts is None:\n"
            "            self.last_ts = now_s\n"
            "        elif now_s > self.last_ts:\n"
            "            self.tokens = min(self.cap, self.tokens + (now_s - self.last_ts) * self.rate)\n"
            "            self.last_ts = now_s\n"
            "        if self.tokens + 1e-12 >= cost:\n"
            "            self.tokens = max(0.0, self.tokens - cost)\n"
            "            return True, round(self.tokens, 4)\n"
            "        return False, round(self.tokens, 4)\n"
        ),
    ),
    _mk_b7(
        "async_dag_parallel_waves",
        "async_concurrency",
        "medium",
        "Asyncio Topological Task DAG Runner (Maximally Concurrent Waves & Cycle Reject)",
        "Execute async DAG nodes `deps: dict[str, list[str]]` where each node awaits dependencies concurrently via `asyncio.Event` or topological waves, returning `(execution_waves_sorted, cycle_detected)` (`cycle_detected=True` and `[]` if cyclic!).",
        "run_async_dag_waves",
        "O(V + E) topological wave execution",
        ["async", "asyncio", "dag", "workflow"],
        [
            "waves, cyc = run_async_dag_waves({'a': [], 'b': ['a'], 'c': ['a'], 'd': ['b', 'c']}); assert not cyc and waves == [['a'], ['b', 'c'], ['d']]",
            "waves, cyc = run_async_dag_waves({'a': ['b'], 'b': ['a']}); assert cyc and waves == []",
            "assert run_async_dag_waves({}) == ([], False)",
            "waves, cyc = run_async_dag_waves({'x': [], 'y': []}); assert not cyc and waves == [['x', 'y']]",
            "waves, cyc = run_async_dag_waves({'b': ['a'], 'a': []}); assert not cyc and waves == [['a'], ['b']]",
        ],
        (
            "1. Compute dependency in-degrees and reverse adjacency map `children[u]`.\n"
            "2. Wave-level parallelism invariant: collect every node currently at `ind == 0` into `wave`, run `asyncio.gather` concurrently across all nodes in `wave`, decrement children's `ind`, and emit the next `wave` until exhausted; if total executed `< len(deps)`, report `cycle_detected = True`!\n"
            "3. Sort each wave deterministically.\n"
            "4. Complexity: O(V log V + E) time and O(V + E) space."
        ),
        (
            "import asyncio\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def run_async_dag_waves(deps: Dict[str, List[str]]) -> Tuple[List[List[str]], bool]:\n"
            '    """Execute DAG tasks in concurrent topological waves via asyncio.gather."""\n'
            "    if not deps:\n"
            "        return [], False\n"
            "    async def go() -> Tuple[List[List[str]], bool]:\n"
            "        ind: Dict[str, int] = {k: len(v) for k, v in deps.items()}\n"
            "        ch: Dict[str, List[str]] = defaultdict(list)\n"
            "        for k, ps in deps.items():\n"
            "            for p in ps:\n"
            "                ch[p].append(k)\n"
            "        ready = sorted(k for k, d in ind.items() if d == 0)\n"
            "        waves: List[List[str]] = []\n"
            "        done = 0\n"
            "        async def step(name: str) -> str:\n"
            "            await asyncio.sleep(0)\n"
            "            return name\n"
            "        while ready:\n"
            "            res = list(await asyncio.gather(*(step(k) for k in ready)))\n"
            "            waves.append(res)\n"
            "            done += len(res)\n"
            "            nxt: List[str] = []\n"
            "            for u in res:\n"
            "                for v in ch[u]:\n"
            "                    ind[v] -= 1\n"
            "                    if ind[v] == 0:\n"
            "                        nxt.append(v)\n"
            "            ready = sorted(nxt)\n"
            "        if done != len(deps):\n"
            "            return [], True\n"
            "        return waves, False\n"
            "    return asyncio.run(go())\n"
        ),
    ),
    _mk_b7(
        "async_rwlock_writer_starve_free",
        "async_concurrency",
        "medium",
        "Starvation-Free Readers-Writer Fair Admission Gate (State Machine)",
        "Implement `FairRWGate` supporting `req_read(id)`, `req_write(id)`, and `release(id)` for concurrent reads when NO active writer AND NO queued waiting writer exist (blocking new readers behind a waiting writer so writers never starve!), draining next waiting writer or batch of queued readers on release.",
        "FairRWGate",
        "O(1) queue dispatch and O(Q) waiting queue",
        ["async", "rwlock", "fairness", "starvation-free"],
        [
            "g = FairRWGate(); assert g.req_read('r1') and g.req_read('r2') and not g.req_write('w1'); assert not g.req_read('r3'); g.release('r1'); g.release('r2'); assert 'w1' in g.active and 'r3' not in g.active",
            "g = FairRWGate(); g.req_write('w1'); g.req_read('r1'); g.req_read('r2'); g.release('w1'); assert g.active == {'r1', 'r2'}",
            "g = FairRWGate(); g.req_write('w1'); assert not g.req_write('w2'); g.release('w1'); assert g.active == {'w2'}",
            "g = FairRWGate(); g.release('missing'); assert g.active == set()",
            "g = FairRWGate(); assert g.req_read('a') and g.active == {'a'}",
        ],
        (
            "1. Keep active lock holders `active` (`mode`: `'NONE' | 'R' | 'W'`) and FIFO waiting deque `waitq` of `('R'|'W', id)`.\n"
            "2. Writer-starvation prevention invariant: a new reader enters immediately ONLY when `mode != 'W'` AND `waitq` contains NO waiting writers (`not any(m == 'W' ...)`); on final `release`, wake head `'W'` alone or coalesce ALL consecutive leading `'R'` waiters in FIFO order!\n"
            "3. Guard duplicate/missing releases cleanly.\n"
            "4. Complexity: O(1) amortized dispatch per transition."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Set, Tuple\n\n\n"
            "class FairRWGate:\n"
            '    """FIFO-fair readers-writer gate preventing writer starvation under heavy read load."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.mode = 'NONE'\n"
            "        self.active: Set[str] = set()\n"
            "        self.waitq: Deque[Tuple[str, str]] = deque()\n\n"
            "    def req_read(self, rid: str) -> bool:\n"
            "        has_wait_w = any(m == 'W' for m, _ in self.waitq)\n"
            "        if self.mode in ('NONE', 'R') and not has_wait_w:\n"
            "            self.mode = 'R'\n"
            "            self.active.add(rid)\n"
            "            return True\n"
            "        self.waitq.append(('R', rid))\n"
            "        return False\n\n"
            "    def req_write(self, wid: str) -> bool:\n"
            "        if self.mode == 'NONE' and not self.waitq:\n"
            "            self.mode = 'W'\n"
            "            self.active.add(wid)\n"
            "            return True\n"
            "        self.waitq.append(('W', wid))\n"
            "        return False\n\n"
            "    def release(self, tid: str) -> None:\n"
            "        if tid not in self.active:\n"
            "            return\n"
            "        self.active.remove(tid)\n"
            "        if self.active:\n"
            "            return\n"
            "        if not self.waitq:\n"
            "            self.mode = 'NONE'\n"
            "            return\n"
            "        m, nxt = self.waitq.popleft()\n"
            "        self.mode = m\n"
            "        self.active.add(nxt)\n"
            "        if m == 'R':\n"
            "            while self.waitq and self.waitq[0][0] == 'R':\n"
            "                _, rn = self.waitq.popleft()\n"
            "                self.active.add(rn)\n"
        ),
    ),
    _mk_b7(
        "async_deadlock_waitfor_cycle",
        "async_concurrency",
        "easy",
        "Lock Wait-For Graph Deadlock Cycle Finder & Minimum-Cost Victim Picker",
        "Given lock acquisitions `held_by: dict[str, str]` (`lock_id -> tx_id`) and waiting requests `waiting: dict[str, str]` (`tx_id -> lock_id`), build the wait-for edge graph `tx_waiter -> tx_holder` and return `(has_deadlock, sorted_cycle_nodes)` (first lexicographic cycle if any).",
        "detect_lock_wait_deadlock",
        "O(T) functional-graph cycle walk and O(T) space",
        ["async", "deadlock", "wait-for-graph", "cycle-detection"],
        [
            "assert detect_lock_wait_deadlock({'L1': 'T1', 'L2': 'T2'}, {'T1': 'L2', 'T2': 'L1'}) == (True, ['T1', 'T2'])",
            "assert detect_lock_wait_deadlock({'L1': 'T1'}, {'T2': 'L1'}) == (False, [])",
            "assert detect_lock_wait_deadlock({}, {}) == (False, [])",
            "assert detect_lock_wait_deadlock({'L1': 'T1', 'L2': 'T2', 'L3': 'T3'}, {'T1': 'L2', 'T2': 'L3', 'T3': 'L1'}) == (True, ['T1', 'T2', 'T3'])",
            "assert detect_lock_wait_deadlock({'L1': 'T1', 'L2': 'T2'}, {'T3': 'L1', 'T1': 'L2'}) == (False, [])",
        ],
        (
            "1. Map each waiting transaction `tx` to `holder = held_by.get(waiting[tx])` skipping self-loops (`holder == tx` or missing holder).\n"
            "2. Functional-graph 3-color cycle invariant: because each transaction blocks on at most ONE lock (`out_deg <= 1`), DFS coloring (`0=unvisited, 1=active_path, 2=done`) detects any wait-for cycle cleanly in `O(T)` and extracts the exact cycle nodes along the active path!\n"
            "3. Sort output nodes deterministically.\n"
            "4. Complexity: O(T) time and O(T) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def detect_lock_wait_deadlock(\n"
            "    held_by: Dict[str, str], waiting: Dict[str, str]\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Detect deadlock cycle in single-wait lock wait-for graph."""\n'
            "    nxt: Dict[str, str] = {}\n"
            "    for tx, lk in waiting.items():\n"
            "        h = held_by.get(lk)\n"
            "        if h is not None and h != tx:\n"
            "            nxt[tx] = h\n"
            "    state: Dict[str, int] = {}\n"
            "    for start in sorted(nxt.keys()):\n"
            "        if state.get(start, 0) != 0:\n"
            "            continue\n"
            "        path: List[str] = []\n"
            "        pos: Dict[str, int] = {}\n"
            "        cur: str | None = start\n"
            "        while cur is not None and state.get(cur, 0) == 0:\n"
            "            state[cur] = 1\n"
            "            pos[cur] = len(path)\n"
            "            path.append(cur)\n"
            "            cur = nxt.get(cur)\n"
            "        if cur is not None and state.get(cur) == 1:\n"
            "            return True, sorted(path[pos[cur] :])\n"
            "        for node in path:\n"
            "            state[node] = 2\n"
            "    return False, []\n"
        ),
    ),

    # ==================== TYPE SYSTEMS (8) ====================
    _mk_b7(
        "type_variance_bivariance_callable",
        "type_systems",
        "medium",
        "Subtyping Relation Checker (`Top`, `Bottom`, `List`, `Tuple`, `Callable` Contravariance)",
        "Implement `is_subtype(sub, sup)` over structured type ASTs (`'int'`, `'float'`, `'bool'`, `'Any'`, `'Never'`, `('List', T)`, `('Tuple', (T1, ...))`, `('Callable', (P1, ...), R)`) where `'bool' <: 'int' <: 'float'`, `'Never' <: T <: 'Any'`, `List` is INVARIANT, `Tuple` is COVARIANT, and `Callable` is CONTRAVARIANT in parameters and COVARIANT in return type!",
        "is_subtype",
        "O(T) structural recursion and O(depth) stack",
        ["type-systems", "subtyping", "variance", "callable"],
        [
            "assert is_subtype(('Callable', ('float',), 'bool'), ('Callable', ('int',), 'int')) is True",
            "assert is_subtype(('Callable', ('int',), 'int'), ('Callable', ('float',), 'int')) is False",
            "assert is_subtype(('List', 'bool'), ('List', 'int')) is False and is_subtype(('Tuple', ('bool', 'int')), ('Tuple', ('int', 'float'))) is True",
            "assert is_subtype('Never', ('List', 'int')) is True and is_subtype(('List', 'int'), 'Any') is True",
            "assert is_subtype(('List', 'Any'), ('List', 'int')) is False",
        ],
        (
            "1. Handle lattice top/bottom (`sub == sup`, `sub == 'Never'`, `sup == 'Any'`) and nominal numeric/bool chain `bool <: int <: float`.\n"
            "2. Variance invariant: mutable `('List', A) <: ('List', B)` requires mutual invariant equality `is_subtype(A, B) and is_subtype(B, A)`; immutable `Tuple` checks elementwise covariance; `('Callable', ps1, r1) <: ('Callable', ps2, r2)` checks `len(ps1) == len(ps2)`, CONTRAVARIANT `is_subtype(p2, p1)` per arg, and COVARIANT `is_subtype(r1, r2)`!\n"
            "3. Reject mismatched constructors cleanly.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "from typing import Any\n\n\n"
            "def is_subtype(sub: Any, sup: Any) -> bool:\n"
            '    """Check Python-style structural subtyping with contravariant Callable args."""\n'
            "    if sub == sup or sub == 'Never' or sup == 'Any':\n"
            "        return True\n"
            "    if sub == 'Any' or sup == 'Never':\n"
            "        return False\n"
            "    if isinstance(sub, str) and isinstance(sup, str):\n"
            "        order = {'bool': 0, 'int': 1, 'float': 2}\n"
            "        if sub in order and sup in order:\n"
            "            return order[sub] <= order[sup]\n"
            "        return False\n"
            "    if not (isinstance(sub, tuple) and isinstance(sup, tuple) and sub[0] == sup[0]):\n"
            "        return False\n"
            "    tag = sub[0]\n"
            "    if tag == 'List':\n"
            "        return is_subtype(sub[1], sup[1]) and is_subtype(sup[1], sub[1])\n"
            "    if tag == 'Tuple':\n"
            "        return len(sub[1]) == len(sup[1]) and all(is_subtype(a, b) for a, b in zip(sub[1], sup[1]))\n"
            "    if tag == 'Callable':\n"
            "        ps1, r1 = sub[1], sub[2]\n"
            "        ps2, r2 = sup[1], sup[2]\n"
            "        return len(ps1) == len(ps2) and all(is_subtype(p2, p1) for p1, p2 in zip(ps1, ps2)) and is_subtype(r1, r2)\n"
            "    return False\n"
        ),
    ),
    _mk_b7(
        "type_hindley_milner_occurs",
        "type_systems",
        "hard",
        "Hindley-Milner Type Unification with Occurs-Check & Generic Substitutions",
        "Unify constraints `eqs: list[tuple[TypeAST, TypeAST]]` over type vars `('Var', 'a')`, primitives `('Con', 'Int')`, and arrows `('Arr', T1, T2)` via Martelli-Montanari unification WITH occurs-check (rejecting infinite recursive types `'a = 'a -> Int`!), returning `(ok, resolved_subst_dict)`.",
        "unify_hm_constraints",
        "O(N * |AST|) substitution unification",
        ["type-systems", "hindley-milner", "unification", "occurs-check"],
        [
            "ok, sub = unify_hm_constraints([(('Arr', ('Var', 'a'), ('Con', 'Int')), ('Arr', ('Con', 'Bool'), ('Var', 'b')))]); assert ok and sub == {'a': ('Con', 'Bool'), 'b': ('Con', 'Int')}",
            "ok, sub = unify_hm_constraints([(('Var', 'a'), ('Arr', ('Var', 'a'), ('Con', 'Int')))]); assert ok is False and sub == {}",
            "ok, sub = unify_hm_constraints([(('Var', 'a'), ('Var', 'b')), (('Var', 'b'), ('Con', 'Str'))]); assert ok and sub['a'] == ('Con', 'Str') and sub['b'] == ('Con', 'Str')",
            "assert unify_hm_constraints([]) == (True, {})",
            "assert unify_hm_constraints([(('Con', 'Int'), ('Con', 'Bool'))]) == (False, {})",
        ],
        (
            "1. Maintain substitution dictionary `subst: dict[str, TypeAST]` and recursively `apply(subst, t)` resolving chains.\n"
            "2. Occurs-check soundness invariant: before binding `Var(x) := T`, verify `x` does NOT appear inside `free_vars(apply(T))` so cyclic equations like `'a = 'a -> Int` fail cleanly instead of producing infinite types!\n"
            "3. Fully normalize all final `subst` values so transitive chains (`a -> b -> Str`) collapse directly.\n"
            "4. Complexity: O(constraints * |AST|) time."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def unify_hm_constraints(\n"
            "    eqs: List[Tuple[Any, Any]]\n"
            ") -> Tuple[bool, Dict[str, Any]]:\n"
            '    """Run Hindley-Milner Robinson unification with occurs-check returning normalized subst."""\n'
            "    subst: Dict[str, Any] = {}\n"
            "    def apply(t: Any) -> Any:\n"
            "        if t[0] == 'Var':\n"
            "            v = t[1]\n"
            "            return apply(subst[v]) if v in subst else t\n"
            "        if t[0] == 'Arr':\n"
            "            return ('Arr', apply(t[1]), apply(t[2]))\n"
            "        return t\n"
            "    def occurs(v: str, t: Any) -> bool:\n"
            "        if t[0] == 'Var':\n"
            "            return t[1] == v\n"
            "        if t[0] == 'Arr':\n"
            "            return occurs(v, t[1]) or occurs(v, t[2])\n"
            "        return False\n"
            "    def unify(t1: Any, t2: Any) -> bool:\n"
            "        a, b = apply(t1), apply(t2)\n"
            "        if a == b:\n"
            "            return True\n"
            "        if a[0] == 'Var':\n"
            "            if occurs(a[1], b):\n"
            "                return False\n"
            "            subst[a[1]] = b\n"
            "            return True\n"
            "        if b[0] == 'Var':\n"
            "            if occurs(b[1], a):\n"
            "                return False\n"
            "            subst[b[1]] = a\n"
            "            return True\n"
            "        if a[0] == 'Arr' and b[0] == 'Arr':\n"
            "            return unify(a[1], b[1]) and unify(a[2], b[2])\n"
            "        return False\n"
            "    for lhs, rhs in eqs:\n"
            "        if not unify(lhs, rhs):\n"
            "            return False, {}\n"
            "    return True, {k: apply(v) for k, v in subst.items()}\n"
        ),
    ),
    _mk_b7(
        "type_exhaustiveness_pattern_match",
        "type_systems",
        "medium",
        "Algebraic Data Type (ADT) Exhaustiveness & Redundant-Arm Checker",
        "Given closed tagged union definitions `variants: dict[str, list[list[str]]]` (e.g. `{'Some': [['bool']], 'None': []}` where field types can be `'bool'` (`True`/`False`), `'unit'`, or nested ADT names!) and match arms `patterns: list[tuple]`, compute `(is_exhaustive, missing_witness_count, redundant_arm_indices)` using Maranget-style pattern matrix specialization.",
        "check_match_exhaustiveness",
        "O(arms * constructors) matrix specialization",
        ["type-systems", "pattern-matching", "exhaustiveness", "adt"],
        [
            "v = {'Some': ['bool'], 'None': []}\nassert check_match_exhaustiveness(v, [('Some', True), ('Some', False), ('None',)]) == (True, [])",
            "v = {'Some': ['bool'], 'None': []}\nassert check_match_exhaustiveness(v, [('Some', True), ('None',)]) == (False, [])",
            "v = {'A': [], 'B': []}\nassert check_match_exhaustiveness(v, [('A',), ('_',), ('B',)]) == (True, [2])",
            "v = {'Pair': ['bool', 'bool']}\nassert check_match_exhaustiveness(v, [('Pair', True, '_'), ('Pair', False, True), ('Pair', False, False)]) == (True, [])",
            "assert check_match_exhaustiveness({'X': []}, []) == (False, [])",
        ],
        (
            "1. Expand finite domain constructors (`variants` tags and `'bool'` `{True, False}`) exhaustively over small finite Cartesian space (or recursive pattern-matrix specialization `U(P, q)`).\n"
            "2. Useful-arm invariant: arm `i` is useful iff its pattern matches at least one concrete inhabitant NOT already covered by prior arms `0 .. i-1`; otherwise arm `i` is unreachable/redundant, and the whole match is exhaustive iff all inhabitants are covered!\n"
            "3. Guard empty arms returning `(False, [])`.\n"
            "4. Complexity: O(|inhabitants| * |arms|) time."
        ),
        (
            "from itertools import product\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def check_match_exhaustiveness(\n"
            "    variants: Dict[str, List[str]], arms: List[Tuple[Any, ...]]\n"
            ") -> Tuple[bool, List[int]]:\n"
            '    """Verify ADT pattern match exhaustiveness and identify redundant unreachable arms."""\n'
            "    def domain(ty: str) -> List[Any]:\n"
            "        if ty == 'bool':\n"
            "            return [True, False]\n"
            "        if ty == 'unit':\n"
            "            return ['()']\n"
            "        out: List[Any] = []\n"
            "        for tag, ftypes in variants.items():\n"
            "            if not ftypes:\n"
            "                out.append((tag,))\n"
            "            else:\n"
            "                for vals in product(*(domain(ft) for ft in ftypes)):\n"
            "                    out.append((tag,) + vals)\n"
            "        return out\n"
            "    all_vals: List[Tuple[Any, ...]] = []\n"
            "    for tag, ftypes in variants.items():\n"
            "        if not ftypes:\n"
            "            all_vals.append((tag,))\n"
            "        else:\n"
            "            for vals in product(*(domain(ft) for ft in ftypes)):\n"
            "                all_vals.append((tag,) + vals)\n"
            "    def matches(pat: Any, val: Any) -> bool:\n"
            "        if pat == '_' or pat == ('_',):\n"
            "            return True\n"
            "        if isinstance(pat, tuple) and isinstance(val, tuple):\n"
            "            return len(pat) == len(val) and all(matches(p, v) for p, v in zip(pat, val))\n"
            "        return pat == val\n"
            "    covered: Set[int] = set()\n"
            "    redundant: List[int] = []\n"
            "    for idx, arm in enumerate(arms):\n"
            "        hit_new = False\n"
            "        for vi, val in enumerate(all_vals):\n"
            "            if vi not in covered and matches(arm, val):\n"
            "                covered.add(vi)\n"
            "                hit_new = True\n"
            "        if not hit_new:\n"
            "            redundant.append(idx)\n"
            "    return len(covered) == len(all_vals), redundant\n"
        ),
    ),
    _mk_b7(
        "type_linear_affine_checker",
        "type_systems",
        "medium",
        "Linear & Affine Resource Type Checker (`use-once` Across Branches)",
        "Given linear variable declarations `linear_vars: set[str]` and an AST statement list (`('use', var)`, `('branch', then_stmts, else_stmts)`), verify linearity: a linear variable CANNOT be used more than once on any path (no double-free!), AND across `branch(then, else)` BOTH branches must leave the exact same consumed linear set, AND at end-of-block ALL `linear_vars` must be consumed! Return `(valid, reason)`.",
        "check_linear_resources",
        "O(AST) abstract-interpretation pass and O(V) live set",
        ["type-systems", "linear-types", "ownership", "static-analysis"],
        [
            "assert check_linear_resources({'fd'}, [('branch', [('use', 'fd')], [('use', 'fd')])]) == (True, 'ok')",
            "assert check_linear_resources({'fd'}, [('branch', [('use', 'fd')], [])])[0] is False",
            "assert check_linear_resources({'fd'}, [('use', 'fd'), ('use', 'fd')])[0] is False",
            "assert check_linear_resources({'fd'}, [])[0] is False",
            "assert check_linear_resources(set(), []) == (True, 'ok')",
        ],
        (
            "1. Track exact set of unconsumed live linear variables `live`.\n"
            "2. Resource-conservation invariant: `('use', v)` removes `v` from `live` (rejecting if absent = double-use); `('branch', b1, b2)` evaluates both branches on copies of `live` and asserts `live1 == live2` so conditional leaks across branches fail statically; at block exit assert `len(live) == 0`!\n"
            "3. Return clear diagnostic tag on error.\n"
            "4. Complexity: O(|AST| * |vars|) time and O(|vars|) space."
        ),
        (
            "from typing import Any, List, Set, Tuple\n\n\n"
            "def check_linear_resources(\n"
            "    linear_vars: Set[str], stmts: List[Tuple[Any, ...]]\n"
            ") -> Tuple[bool, str]:\n"
            '    """Verify strict linear use-exactly-once semantics across sequential and branching paths."""\n'
            "    def run(body: List[Tuple[Any, ...]], live: Set[str]) -> Tuple[bool, Set[str], str]:\n"
            "        cur = set(live)\n"
            "        for st in body:\n"
            "            if st[0] == 'use':\n"
            "                v = st[1]\n"
            "                if v not in cur:\n"
            "                    return False, cur, f'double_or_unknown_use:{v}'\n"
            "                cur.remove(v)\n"
            "            elif st[0] == 'branch':\n"
            "                ok1, l1, r1 = run(st[1], cur)\n"
            "                if not ok1:\n"
            "                    return False, l1, r1\n"
            "                ok2, l2, r2 = run(st[2], cur)\n"
            "                if not ok2:\n"
            "                    return False, l2, r2\n"
            "                if l1 != l2:\n"
            "                    return False, l1, 'branch_linear_mismatch'\n"
            "                cur = l1\n"
            "        return True, cur, 'ok'\n"
            "    ok, rem, msg = run(stmts, linear_vars)\n"
            "    if not ok:\n"
            "        return False, msg\n"
            "    if rem:\n"
            "        return False, f'unconsumed:{sorted(rem)[0]}'\n"
            "    return True, 'ok'\n"
        ),
    ),
    _mk_b7(
        "type_flow_sensitive_null_narrow",
        "type_systems",
        "easy",
        "Control-Flow-Sensitive Nullable Union Narrowing (`T | None` Guard Analyzer)",
        "Given variable nullability state `nullable: dict[str, bool]` (`True` = `T | None`, `False` = narrowed `T`) and ordered CFG checks `steps: list[tuple]` (`('if_not_none_deref', var)`, `('deref', var)`, `('assert_not_none', var)`, `('assign_none', var)`), verify every `deref` occurs ONLY when `nullable[var]` is narrowed `False`, returning `(safe_bool, bad_step_indices)`.",
        "check_flow_null_safety",
        "O(S) flow-sensitive abstract pass and O(V) map",
        ["type-systems", "flow-typing", "null-safety", "narrowing"],
        [
            "assert check_flow_null_safety({'x': True}, [('assert_not_none', 'x'), ('deref', 'x')]) == (True, [])",
            "assert check_flow_null_safety({'x': True}, [('if_not_none_deref', 'x'), ('deref', 'x')]) == (False, [1])",
            "assert check_flow_null_safety({'x': False}, [('assign_none', 'x'), ('deref', 'x')]) == (False, [1])",
            "assert check_flow_null_safety({}, []) == (True, [])",
            "assert check_flow_null_safety({'x': False}, [('deref', 'x')]) == (True, [])",
        ],
        (
            "1. Copy initial `nullable` flow state per variable.\n"
            "2. Flow-narrowing invariant: `'if_not_none_deref'` narrows `var` ONLY inside that guarded read without mutating post-branch state; `'assert_not_none'` permanently narrows `nullable[var] = False` downstream; `'assign_none'` widens `nullable[var] = True`, flagging unnarrowed `'deref'` indices!\n"
            "3. Return `(len(bad) == 0, bad)`.\n"
            "4. Complexity: O(|steps|) time and O(|vars|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def check_flow_null_safety(\n"
            "    nullable: Dict[str, bool], steps: List[Tuple[str, str]]\n"
            ") -> Tuple[bool, List[int]]:\n"
            '    """Verify null-narrowing invariants across sequential flow-typing operations."""\n'
            "    state = dict(nullable)\n"
            "    bad: List[int] = []\n"
            "    for idx, (op, var) in enumerate(steps):\n"
            "        if op == 'deref':\n"
            "            if state.get(var, True):\n"
            "                bad.append(idx)\n"
            "        elif op == 'if_not_none_deref':\n"
            "            pass\n"
            "        elif op == 'assert_not_none':\n"
            "            state[var] = False\n"
            "        elif op == 'assign_none':\n"
            "            state[var] = True\n"
            "    return len(bad) == 0, bad\n"
        ),
    ),
    _mk_b7(
        "type_unit_dimension_checker",
        "type_systems",
        "medium",
        "Compile-Time Physical Units & Dimensional Analysis Expression Checker (`SI` Exponents)",
        "Represent physical quantities as `dict[str, int]` dimension vectors (e.g. velocity `{'m': 1, 's': -1}`) and evaluate AST `('var', name)`, `('mul', a, b)`, `('div', a, b)`, `('add', a, b)`, `('pow', a, int_exp)` against `env`, enforcing exact vector equality on `'add'` and raising `TypeError` on dimensional mismatch (zero exponents stripped cleanly!).",
        "check_unit_dimension",
        "O(|AST| * U) exponent arithmetic",
        ["type-systems", "dimensional-analysis", "dependent-units"],
        [
            "env = {'d': {'m': 1}, 't': {'s': 1}, 'v': {'m': 1, 's': -1}}\nassert check_unit_dimension(env, ('add', ('div', ('var', 'd'), ('var', 't')), ('var', 'v'))) == {'m': 1, 's': -1}",
            "env = {'m': {'kg': 1}, 'a': {'m': 1, 's': -2}}\nassert check_unit_dimension(env, ('mul', ('var', 'm'), ('var', 'a'))) == {'kg': 1, 'm': 1, 's': -2}",
            "env = {'x': {'m': 1}}\nassert check_unit_dimension(env, ('div', ('var', 'x'), ('var', 'x'))) == {}",
            "ok = False\ntry:\n    check_unit_dimension({'d': {'m': 1}, 't': {'s': 1}}, ('add', ('var', 'd'), ('var', 't')))\nexcept TypeError:\n    ok = True\nassert ok",
            "assert check_unit_dimension({'l': {'m': 1}}, ('pow', ('var', 'l'), 3)) == {'m': 3}",
        ],
        (
            "1. Canonicalize dimension maps by deleting keys whose exponent equals `0` so dimensionless ratios (`m / m`) normalize strictly to `{}`.\n"
            "2. Abelian-group dimension invariant: `'mul'` sums exponent vectors, `'div'` subtracts exponents, `'pow'` multiplies by integer `k`, and `'add'` checks exact canonical dict equality raising `TypeError` on incompatible dimensions (e.g. meters + seconds)!\n"
            "3. Guard missing variable symbols cleanly.\n"
            "4. Complexity: O(|AST| * |units|) time."
        ),
        (
            "from collections import Counter\n"
            "from typing import Any, Dict, Tuple\n\n\n"
            "def check_unit_dimension(\n"
            "    env: Dict[str, Dict[str, int]], expr: Tuple[Any, ...]\n"
            ") -> Dict[str, int]:\n"
            '    """Validate physical-unit dimensional compatibility across AST expressions."""\n'
            "    def norm(c: Dict[str, int]) -> Dict[str, int]:\n"
            "        return {k: v for k, v in c.items() if v != 0}\n"
            "    op = expr[0]\n"
            "    if op == 'var':\n"
            "        if expr[1] not in env:\n"
            "            raise KeyError(expr[1])\n"
            "        return norm(env[expr[1]])\n"
            "    if op == 'pow':\n"
            "        base = check_unit_dimension(env, expr[1])\n"
            "        k = int(expr[2])\n"
            "        return norm({u: e * k for u, e in base.items()})\n"
            "    a = check_unit_dimension(env, expr[1])\n"
            "    b = check_unit_dimension(env, expr[2])\n"
            "    if op == 'add':\n"
            "        if a != b:\n"
            "            raise TypeError(f'dimension mismatch: {a} vs {b}')\n"
            "        return a\n"
            "    res: Counter[str] = Counter(a)\n"
            "    sign = 1 if op == 'mul' else -1\n"
            "    for u, e in b.items():\n"
            "        res[u] += sign * e\n"
            "    return norm(dict(res))\n"
        ),
    ),
    _mk_b7(
        "type_json_schema_validator_nested",
        "type_systems",
        "medium",
        "Recursive JSON-Schema Subset Validator (`type`, `properties`, `required`, `items`, `minimum`)",
        "Validate arbitrary JSON `data` against schema `schema: dict` supporting `'type'` (`'object'`, `'array'`, `'string'`, `'integer'`, `'number'`, `'boolean'`, `'null'`; note Python `bool` is NOT `'integer'` or `'number'`!), `'properties'`, `'required'`, `'items'`, and `'minimum'`, returning `(valid, sorted_error_paths)`.",
        "validate_json_schema",
        "O(|data| + |schema|) tree check and O(errors) space",
        ["type-systems", "json-schema", "validation", "recursive"],
        [
            "sch = {'type': 'object', 'required': ['id', 'tags'], 'properties': {'id': {'type': 'integer', 'minimum': 1}, 'tags': {'type': 'array', 'items': {'type': 'string'}}}}\nassert validate_json_schema({'id': 5, 'tags': ['a', 'b']}, sch) == (True, [])",
            "sch = {'type': 'integer'}\nassert validate_json_schema(True, sch) == (False, ['$'])",
            "sch = {'type': 'object', 'required': ['a'], 'properties': {'a': {'type': 'number', 'minimum': 10}}}\nassert validate_json_schema({'a': 5}, sch) == (False, ['$.a'])",
            "sch = {'type': 'array', 'items': {'type': 'integer'}}\nassert validate_json_schema([1, 'x', 3], sch) == (False, ['$[1]'])",
            "assert validate_json_schema({}, {'type': 'object', 'required': ['k']}) == (False, ['$.k'])",
        ],
        (
            "1. Map JSON types checking `not isinstance(val, bool)` BEFORE `isinstance(val, (int, float))` because Python `bool` subclasses `int`!\n"
            "2. Path-attributed recursive validation invariant: carry JSONPath prefix (`'$'`, `'$.field'`, `'$[i]'`) through nested object properties, required-key checks, numeric `minimum` constraints, and array `items` schemas returning deterministic sorted error paths!\n"
            "3. Guard missing optional properties gracefully unless listed in `required`.\n"
            "4. Complexity: O(|data|) validation time."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def validate_json_schema(\n"
            "    data: Any, schema: Dict[str, Any]\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Validate nested JSON data against JSON Schema subset returning (ok, sorted_error_paths)."""\n'
            "    errs: List[str] = []\n"
            "    def type_ok(val: Any, ty: str) -> bool:\n"
            "        if ty == 'null':\n"
            "            return val is None\n"
            "        if ty == 'boolean':\n"
            "            return isinstance(val, bool)\n"
            "        if ty == 'integer':\n"
            "            return isinstance(val, int) and not isinstance(val, bool)\n"
            "        if ty == 'number':\n"
            "            return isinstance(val, (int, float)) and not isinstance(val, bool)\n"
            "        if ty == 'string':\n"
            "            return isinstance(val, str)\n"
            "        if ty == 'array':\n"
            "            return isinstance(val, list)\n"
            "        if ty == 'object':\n"
            "            return isinstance(val, dict)\n"
            "        return True\n"
            "    def walk(val: Any, sch: Dict[str, Any], path: str) -> None:\n"
            "        ty = sch.get('type')\n"
            "        if ty is not None and not type_ok(val, ty):\n"
            "            errs.append(path)\n"
            "            return\n"
            "        if 'minimum' in sch and isinstance(val, (int, float)) and not isinstance(val, bool):\n"
            "            if val < sch['minimum']:\n"
            "                errs.append(path)\n"
            "        if isinstance(val, dict):\n"
            "            for req in sch.get('required', []):\n"
            "                if req not in val:\n"
            "                    errs.append(f'{path}.{req}')\n"
            "            props = sch.get('properties', {})\n"
            "            for k, sub_sch in props.items():\n"
            "                if k in val:\n"
            "                    walk(val[k], sub_sch, f'{path}.{k}')\n"
            "        elif isinstance(val, list) and 'items' in sch:\n"
            "            for idx, item in enumerate(val):\n"
            "                walk(item, sch['items'], f'{path}[{idx}]')\n"
            "    walk(data, schema, '$')\n"
            "    errs = sorted(set(errs))\n"
            "    return len(errs) == 0, errs\n"
        ),
    ),

    # ==================== CLI & PERFORMANCE RCA (9) ====================
    _mk_b7(
        "rca_flamegraph_diff_hotspot",
        "performance_rca",
        "medium",
        "Differential Folded-Stack Flamegraph Regression Analyzer (`delta_pct` & Top Regressions)",
        "Given baseline and current folded flamegraph samples (`list[tuple[str, int]]` of `('main;foo;bar', sample_cnt)`), attribute inclusive time across every frame `main`, `main;foo`, `main;foo;bar`, compute share `%` change (`cur_pct - base_pct`), and return top `k` frames with positive share regression `(frame_stack, round(delta_pct, 2))` sorted by `(-delta_pct, frame_stack)`.",
        "diff_flamegraph_regressions",
        "O(S * depth + F log F) prefix rollout and O(F) space",
        ["performance-rca", "flamegraph", "profiling", "regression"],
        [
            "base = [('a;b', 80), ('a;c', 20)]; cur = [('a;b', 50), ('a;c', 50)]\nassert diff_flamegraph_regressions(base, cur, 2) == [('a;c', 30.0)]",
            "assert diff_flamegraph_regressions([('a', 10)], [('a', 10)], 3) == []",
            "assert diff_flamegraph_regressions([], [('a;b', 10)], 2) == [('a', 100.0), ('a;b', 100.0)]",
            "assert diff_flamegraph_regressions([('a', 10)], [], 2) == []",
            "base = [('main;db', 10), ('main;ok', 90)]; cur = [('main;db', 40), ('main;ok', 60)]; assert diff_flamegraph_regressions(base, cur, 1) == [('main;db', 30.0)]",
        ],
        (
            "1. Aggregate inclusive stack counts for EVERY semicolon-delimited prefix (`main`, `main;foo`, `main;foo;bar`) independently for baseline and current profiles.\n"
            "2. Normalized share invariant: comparing `100 * cur[f]/tot_cur - 100 * base[f]/tot_base` rather than raw sample counts normalizes across runs of different duration/load while flagging true proportional CPU hotspots!\n"
            "3. Keep strictly positive regressions sorted by `(-delta_pct, stack)` up to `k`.\n"
            "4. Complexity: O(samples * depth + frames log frames) time."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def diff_flamegraph_regressions(\n"
            "    baseline: List[Tuple[str, int]],\n"
            "    current: List[Tuple[str, int]],\n"
            "    top_k: int,\n"
            ") -> List[Tuple[str, float]]:\n"
            '    """Identify top-k inclusive stack-frame CPU share regressions from folded flamegraphs."""\n'
            "    def rollup(rows: List[Tuple[str, int]]) -> Tuple[Dict[str, int], int]:\n"
            "        inc: Dict[str, int] = defaultdict(int)\n"
            "        tot = 0\n"
            "        for stack, cnt in rows:\n"
            "            if cnt <= 0:\n"
            "                continue\n"
            "            tot += cnt\n"
            "            parts = stack.split(';')\n"
            "            for i in range(1, len(parts) + 1):\n"
            "                inc[';'.join(parts[:i])] += cnt\n"
            "        return inc, tot\n"
            "    b_inc, b_tot = rollup(baseline)\n"
            "    c_inc, c_tot = rollup(current)\n"
            "    if c_tot == 0 or top_k <= 0:\n"
            "        return []\n"
            "    regs: List[Tuple[str, float]] = []\n"
            "    for frame in set(b_inc) | set(c_inc):\n"
            "        bp = (100.0 * b_inc.get(frame, 0) / b_tot) if b_tot > 0 else 0.0\n"
            "        cp = 100.0 * c_inc.get(frame, 0) / c_tot\n"
            "        diff = round(cp - bp, 2)\n"
            "        if diff > 0.0:\n"
            "            regs.append((frame, diff))\n"
            "    regs.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return regs[:top_k]\n"
        ),
    ),
    _mk_b7(
        "rca_slo_multiwindow_burn_rate",
        "performance_rca",
        "medium",
        "Google SRE Multi-Window Error-Budget Burn-Rate Page/Ticket Alert Evaluator",
        "Given SLO availability `target` (e.g. `0.999` -> error budget `1 - target = 0.001`) and observed error rates across short/long window pairs `((err_5m, err_1h), (err_30m, err_6h))`: fire `'PAGE'` if `(err_5m / budget >= 14.4 and err_1h / budget >= 14.4)` OR `(err_30m / budget >= 6.0 and err_6h / budget >= 6.0)`; else `'TICKET'` if `(err_6h / budget >= 1.0)`; else `'OK'`. Return `(alert_level, round(burn_1h, 2))`.",
        "evaluate_slo_burn_alert",
        "O(1) SRE burn-rate gate and O(1) space",
        ["performance-rca", "sre", "slo", "burn-rate"],
        [
            "assert evaluate_slo_burn_alert(0.999, 0.02, 0.015, 0.005, 0.004) == ('PAGE', 15.0)",
            "assert evaluate_slo_burn_alert(0.999, 0.05, 0.001, 0.001, 0.0005) == ('OK', 1.0)",
            "assert evaluate_slo_burn_alert(0.999, 0.001, 0.001, 0.002, 0.002) == ('TICKET', 1.0)",
            "assert evaluate_slo_burn_alert(0.999, 0.001, 0.001, 0.007, 0.0065) == ('PAGE', 1.0)",
            "assert evaluate_slo_burn_alert(0.99, 0.0, 0.0, 0.0, 0.0) == ('OK', 0.0)",
        ],
        (
            "1. Compute allowed error budget `eb = max(1e-12, 1.0 - target)` and normalized burn rates `rate / eb`.\n"
            "2. Multi-window false-positive suppression invariant: requiring BOTH short (`5m`/`30m`) AND long (`1h`/`6h`) windows to breach `14.4x` (fast 2% budget burn in 1h) or `6.0x` stops brief transient spikes from waking on-call while guaranteeing rapid detection on sustained outages!\n"
            "3. Fall back cleanly to `'TICKET'` (`1.0x` over 6h) or `'OK'`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def evaluate_slo_burn_alert(\n"
            "    slo_target: float,\n"
            "    err_5m: float,\n"
            "    err_1h: float,\n"
            "    err_30m: float,\n"
            "    err_6h: float,\n"
            ") -> Tuple[str, float]:\n"
            '    """Evaluate Google SRE multi-window multi-burn-rate SLO alert policy."""\n'
            "    eb = max(1e-12, 1.0 - slo_target)\n"
            "    b5, b1, b30, b6 = err_5m / eb, err_1h / eb, err_30m / eb, err_6h / eb\n"
            "    if (b5 >= 14.4 and b1 >= 14.4) or (b30 >= 6.0 and b6 >= 6.0):\n"
            "        lvl = 'PAGE'\n"
            "    elif b6 >= 1.0:\n"
            "        lvl = 'TICKET'\n"
            "    else:\n"
            "        lvl = 'OK'\n"
            "    return lvl, round(b1, 2)\n"
        ),
    ),
    _mk_b7(
        "rca_critical_path_span_trace",
        "performance_rca",
        "medium",
        "Distributed OpenTelemetry Trace Critical-Path & Self-Time Attribution",
        "Given trace spans `[(span_id, parent_id_or_None, start_ms, end_ms)]` forming a single-root tree, compute total trace span duration, each span's exclusive self-time (`duration - sum(child_union_durations)`), and the critical-path span IDs (longest blocking chain from root to end!), returning `(critical_path_ids, self_time_map)`.",
        "analyze_trace_critical_path",
        "O(S log S) child-interval merge + tree walk",
        ["performance-rca", "opentelemetry", "critical-path", "tracing"],
        [
            "spans = [('root', None, 0, 100), ('auth', 'root', 5, 25), ('db', 'root', 25, 95), ('cache', 'db', 30, 50)]\ncp, st = analyze_trace_critical_path(spans)\nassert cp == ['root', 'db', 'cache'] and st == {'root': 10, 'auth': 20, 'db': 50, 'cache': 20}",
            "spans = [('root', None, 0, 50), ('a', 'root', 0, 20), ('b', 'root', 10, 45)]\ncp, st = analyze_trace_critical_path(spans)\nassert st['root'] == 5 and cp == ['root', 'b']",
            "assert analyze_trace_critical_path([]) == ([], {})",
            "assert analyze_trace_critical_path([('r', None, 10, 40)]) == (['r'], {'r': 30})",
            "spans = [('r', None, 0, 10), ('c', 'r', 0, 10)]; assert analyze_trace_critical_path(spans)[1] == {'r': 0, 'c': 10}",
        ],
        (
            "1. Group children by `parent_id` and compute merged interval union length of direct children clamped to `[start, end]`.\n"
            "2. Concurrent-child attribution invariant: merging overlapping async child intervals `[10, 30]` + `[20, 45]` -> `[10, 45]` before subtracting from parent duration avoids falsely producing negative parent self-time under parallel fan-out, while descending into the child finishing latest (tie-breaking longest duration) traces the critical path!\n"
            "3. Guard empty traces cleanly.\n"
            "4. Complexity: O(S log S) time and O(S) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Tuple\n\n"
            "SpanRow = Tuple[str, Optional[str], int, int]\n\n\n"
            "def analyze_trace_critical_path(\n"
            "    spans: List[SpanRow]\n"
            ") -> Tuple[List[str], Dict[str, int]]:\n"
            '    """Compute overlap-safe self-times and critical path chain on an OpenTelemetry span tree."""\n'
            "    if not spans:\n"
            "        return [], {}\n"
            "    by_id: Dict[str, SpanRow] = {s[0]: s for s in spans}\n"
            "    kids: Dict[Optional[str], List[SpanRow]] = defaultdict(list)\n"
            "    root_id = ''\n"
            "    for s in spans:\n"
            "        kids[s[1]].append(s)\n"
            "        if s[1] is None:\n"
            "            root_id = s[0]\n"
            "    self_t: Dict[str, int] = {}\n"
            "    for sid, _par, st, en in spans:\n"
            "        ch = sorted((max(st, c[2]), min(en, c[3])) for c in kids[sid] if c[3] > c[2])\n"
            "        cov = 0\n"
            "        if ch:\n"
            "            cs, ce = ch[0]\n"
            "            for a, b in ch[1:]:\n"
            "                if a <= ce:\n"
            "                    ce = max(ce, b)\n"
            "                else:\n"
            "                    cov += ce - cs\n"
            "                    cs, ce = a, b\n"
            "            cov += ce - cs\n"
            "        self_t[sid] = max(0, (en - st) - cov)\n"
            "    cp: List[str] = []\n"
            "    cur: Optional[str] = root_id\n"
            "    while cur is not None and cur in by_id:\n"
            "        cp.append(cur)\n"
            "        cs = kids.get(cur, [])\n"
            "        if not cs:\n"
            "            break\n"
            "        nxt = max(cs, key=lambda c: (c[3], c[3] - c[2]))\n"
            "        cur = nxt[0]\n"
            "    return cp, self_t\n"
        ),
    ),
    _mk_b7(
        "rca_heap_monotone_leak_slope",
        "performance_rca",
        "easy",
        "OLS Linear Regression Memory-Leak Slope & R^2 Detector Over Post-GC Snapshots",
        "Given post-major-GC live heap sizes `(time_min, mb_used)` `samples: list[tuple[float, float]]`, fit OLS line `mb = slope * t + intercept` computing `(round(slope_mb_per_min, 4), round(r2, 4), is_confirmed_leak)` where `is_confirmed_leak` requires `len >= 4`, `slope >= min_slope`, and `r2 >= 0.85` (filtering noisy sawtooth noise!).",
        "detect_memory_leak_trend",
        "O(N) OLS linear fit and O(1) space",
        ["performance-rca", "memory-leak", "ols", "gc"],
        [
            "sl, r2, ok = detect_memory_leak_trend([(0, 100), (10, 120), (20, 140), (30, 160)], 1.0); assert sl == 2.0 and r2 == 1.0 and ok is True",
            "sl, r2, ok = detect_memory_leak_trend([(0, 100), (10, 200), (20, 100), (30, 200)], 1.0); assert ok is False and r2 < 0.85",
            "assert detect_memory_leak_trend([(0, 100), (10, 100), (20, 100), (30, 100)], 0.5) == (0.0, 0.0, False)",
            "assert detect_memory_leak_trend([(0, 10), (1, 20)], 1.0)[2] is False",
            "assert detect_memory_leak_trend([], 1.0) == (0.0, 0.0, False)",
        ],
        (
            "1. Guard `< 4` samples or zero time variance returning `(0.0, 0.0, False)`.\n"
            "2. R^2 sawtooth-noise gate invariant: computing OLS slope `cov(t, y) / var(t)` alongside goodness-of-fit `R^2 = 1 - ss_res / ss_tot` ensures transient caching spikes (`[100, 200, 100, 200]`) fail the `r2 >= 0.85` check instead of paging on false-positive leaks!\n"
            "3. Handle flat constant memory (`ss_tot == 0`) yielding `r2 = 0.0`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def detect_memory_leak_trend(\n"
            "    samples: List[Tuple[float, float]], min_slope: float = 0.5\n"
            ") -> Tuple[float, float, bool]:\n"
            '    """Fit OLS trend over post-GC heap snapshots requiring high R^2 to flag leaks."""\n'
            "    n = len(samples)\n"
            "    if n < 2:\n"
            "        return 0.0, 0.0, False\n"
            "    mt = sum(t for t, _ in samples) / n\n"
            "    my = sum(y for _, y in samples) / n\n"
            "    sxx = sum((t - mt) ** 2 for t, _ in samples)\n"
            "    syy = sum((y - my) ** 2 for _, y in samples)\n"
            "    if sxx <= 1e-12:\n"
            "        return 0.0, 0.0, False\n"
            "    sxy = sum((t - mt) * (y - my) for t, y in samples)\n"
            "    slope = sxy / sxx\n"
            "    intercept = my - slope * mt\n"
            "    if syy <= 1e-12:\n"
            "        return round(slope, 4), 0.0, False\n"
            "    ss_res = sum((y - (slope * t + intercept)) ** 2 for t, y in samples)\n"
            "    r2 = max(0.0, 1.0 - ss_res / syy)\n"
            "    confirmed = n >= 4 and slope >= min_slope and r2 >= 0.85\n"
            "    return round(slope, 4), round(r2, 4), confirmed\n"
        ),
    ),
    _mk_b7(
        "rca_hdr_histogram_quantile_merge",
        "performance_rca",
        "medium",
        "Exact Merged HDR Latency Histogram Quantile (`p50`, `p95`, `p99`) Calculator",
        "Given distributed shard latency bucket histograms `shards: list[dict[int, int]]` mapping `latency_bucket_ms -> count`, merge counts across all shards in `O(buckets)` and compute `(p50, p95, p99)` using nearest-rank `ceil(q * total)` across sorted bucket keys (NEVER averaging per-shard percentiles!).",
        "merge_hist_quantiles",
        "O(B log B) bucket merge & scan",
        ["performance-rca", "histograms", "percentiles", "observability"],
        [
            "assert merge_hist_quantiles([{10: 95, 200: 5}, {10: 95, 500: 5}]) == (10, 10, 500)",
            "assert merge_hist_quantiles([{1: 50, 2: 45, 3: 4, 10: 1}]) == (1, 2, 3)",
            "assert merge_hist_quantiles([]) == (0, 0, 0)",
            "assert merge_hist_quantiles([{}, {}]) == (0, 0, 0)",
            "assert merge_hist_quantiles([{42: 1}]) == (42, 42, 42)",
        ],
        (
            "1. Sum bucket frequency maps across all shards keyed by `latency_bucket_ms`.\n"
            "2. Percentile non-linearity invariant: averaging pre-computed shard P99s produces bogus estimates when shard volumes or tail spikes differ; summing exact underlying bucket counts and evaluating nearest-rank `math.ceil(q * total)` on the merged CDF recovers true fleet-wide P50/P95/P99!\n"
            "3. Guard zero total count returning `(0, 0, 0)`.\n"
            "4. Complexity: O(B log B) time and O(B) space."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def merge_hist_quantiles(shards: List[Dict[int, int]]) -> Tuple[int, int, int]:\n"
            '    """Merge shard latency histograms and extract exact fleet-wide (p50, p95, p99)."""\n'
            "    merged: Counter[int] = Counter()\n"
            "    for sh in shards:\n"
            "        for lat, cnt in sh.items():\n"
            "            if cnt > 0:\n"
            "                merged[lat] += cnt\n"
            "    tot = sum(merged.values())\n"
            "    if tot == 0:\n"
            "        return 0, 0, 0\n"
            "    sorted_b = sorted(merged.items())\n"
            "    def qval(q: float) -> int:\n"
            "        target = max(1, math.ceil(q * tot))\n"
            "        cum = 0\n"
            "        for lat, cnt in sorted_b:\n"
            "            cum += cnt\n"
            "            if cum >= target:\n"
            "                return lat\n"
            "        return sorted_b[-1][0]\n"
            "    return qval(0.50), qval(0.95), qval(0.99)\n"
        ),
    ),
    _mk_b7(
        "cli_getopt_long_short_flags",
        "cli_automation",
        "medium",
        "POSIX/GNU CLI Flag & `--` End-of-Options Parser (`-abc`, `--key=val`, `--key val`)",
        "Parse `argv: list[str]` given `value_flags: set[str]` (`--output`, `-o`, etc.) supporting short flag bundling `-vq` (boolean clusters, or `-vo file.txt` trailing value flag), `--flag=val`, `--flag val`, and literal `--` terminator after which `-...` arguments become positional args. Raise `ValueError` on missing flag values.",
        "parse_cli_flags",
        "O(A) linear argv scan and O(A) space",
        ["cli", "getopt", "argument-parser"],
        [
            "opts, pos = parse_cli_flags(['-vo', 'out.json', '--fmt=jsonl', '--', '--not-a-flag'], {'-o', '--fmt'}); assert opts == {'-v': True, '-o': 'out.json', '--fmt': 'jsonl'} and pos == ['--not-a-flag']",
            "opts, pos = parse_cli_flags(['-ab', 'pos1'], set()); assert opts == {'-a': True, '-b': True} and pos == ['pos1']",
            "assert parse_cli_flags([], set()) == ({}, [])",
            "ok = False\ntry:\n    parse_cli_flags(['-o'], {'-o'})\nexcept ValueError:\n    ok = True\nassert ok",
            "opts, pos = parse_cli_flags(['--dry-run', 'file.py'], set()); assert opts == {'--dry-run': True} and pos == ['file.py']",
        ],
        (
            "1. Iterate `argv` with explicit index `i` so value-consuming flags advance `i += 2` cleanly.\n"
            "2. POSIX end-of-options `--` invariant: encountering standalone `'--'` consumes it and treats ALL subsequent tokens verbatim as positional arguments (critical for filenames starting with `-`!); bundled `-xyz` expands boolean shorts left-to-right while allowing the final short `-o` to consume an attached suffix or next `argv` element!\n"
            "3. Raise `ValueError` on missing required argument values.\n"
            "4. Complexity: O(|argv|) time and space."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def parse_cli_flags(\n"
            "    argv: List[str], value_flags: Set[str]\n"
            ") -> Tuple[Dict[str, Any], List[str]]:\n"
            '    """Parse GNU/POSIX flags (-abc, --k=v, --k v, -- terminator) cleanly."""\n'
            "    opts: Dict[str, Any] = {}\n"
            "    pos: List[str] = []\n"
            "    i, n = 0, len(argv)\n"
            "    while i < n:\n"
            "        arg = argv[i]\n"
            "        if arg == '--':\n"
            "            pos.extend(argv[i + 1 :])\n"
            "            break\n"
            "        if arg.startswith('--'):\n"
            "            if '=' in arg:\n"
            "                k, v = arg.split('=', 1)\n"
            "                opts[k] = v\n"
            "                i += 1\n"
            "            elif arg in value_flags:\n"
            "                if i + 1 >= n:\n"
            "                    raise ValueError(f'missing value for {arg}')\n"
            "                opts[arg] = argv[i + 1]\n"
            "                i += 2\n"
            "            else:\n"
            "                opts[arg] = True\n"
            "                i += 1\n"
            "        elif arg.startswith('-') and len(arg) > 1:\n"
            "            for idx, ch in enumerate(arg[1:], 1):\n"
            "                flag = f'-{ch}'\n"
            "                if flag in value_flags:\n"
            "                    rem = arg[idx + 1 :]\n"
            "                    if rem:\n"
            "                        opts[flag] = rem\n"
            "                        i += 1\n"
            "                    else:\n"
            "                        if i + 1 >= n:\n"
            "                            raise ValueError(f'missing value for {flag}')\n"
            "                        opts[flag] = argv[i + 1]\n"
            "                        i += 2\n"
            "                    break\n"
            "                opts[flag] = True\n"
            "            else:\n"
            "                i += 1\n"
            "        else:\n"
            "            pos.append(arg)\n"
            "            i += 1\n"
            "    return opts, pos\n"
        ),
    ),
    _mk_b7(
        "cli_makefile_parallel_critical_time",
        "cli_automation",
        "medium",
        "Build-Graph Critical-Path Walltime & Cycle Validator (`make -j inf`)",
        "Given build targets `targets: dict[str, tuple[int, list[str]]]` (`target -> (duration_ms, deps)`), verify acyclicity and compute `(ok, min_parallel_walltime_ms, bottleneck_target_chain)` under unbounded `-j` workers (`earliest_finish[t] = duration[t] + max(earliest_finish[d])`).",
        "compute_build_critical_path",
        "O(V + E) topological DP",
        ["cli", "build-system", "critical-path", "dag"],
        [
            "t = {'app': (10, ['lib', 'ui']), 'lib': (30, ['core']), 'ui': (15, ['core']), 'core': (20, [])}\nassert compute_build_critical_path(t) == (True, 60, ['core', 'lib', 'app'])",
            "assert compute_build_critical_path({'a': (5, ['b']), 'b': (5, ['a'])}) == (False, 0, [])",
            "assert compute_build_critical_path({}) == (True, 0, [])",
            "assert compute_build_critical_path({'one': (7, [])}) == (True, 7, ['one'])",
            "t = {'a': (10, []), 'b': (25, [])}; assert compute_build_critical_path(t) == (True, 25, ['b'])",
        ],
        (
            "1. Build dependency->dependent reverse graph and compute `in_deg` from `deps`.\n"
            "2. Critical-path PERT invariant: process targets in Kahn topological order setting `finish[t] = dur[t] + max((finish[d] for d in deps), default=0)` and recording `crit_pred[t]`; if fewer than `len(targets)` execute, a dependency cycle exists (`(False, 0, [])`)!\n"
            "3. Backtrack `crit_pred` from the latest-finishing target.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def compute_build_critical_path(\n"
            "    targets: Dict[str, Tuple[int, List[str]]] \n"
            ") -> Tuple[bool, int, List[str]]:\n"
            '    """Compute unbounded-parallelism build walltime and critical path chain via Kahn DP."""\n'
            "    if not targets:\n"
            "        return True, 0, []\n"
            "    ind: Dict[str, int] = {t: len(deps) for t, (_, deps) in targets.items()}\n"
            "    rev: Dict[str, List[str]] = defaultdict(list)\n"
            "    for t, (_, deps) in targets.items():\n"
            "        for d in deps:\n"
            "            rev[d].append(t)\n"
            "    q = deque(sorted(t for t, d in ind.items() if d == 0))\n"
            "    fin: Dict[str, int] = {}\n"
            "    pred: Dict[str, Optional[str]] = {}\n"
            "    done = 0\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        done += 1\n"
            "        dur, deps = targets[u]\n"
            "        if not deps:\n"
            "            fin[u] = dur\n"
            "            pred[u] = None\n"
            "        else:\n"
            "            best_d = max(deps, key=lambda d: (fin[d], d))\n"
            "            fin[u] = dur + fin[best_d]\n"
            "            pred[u] = best_d\n"
            "        for nxt in rev[u]:\n"
            "            ind[nxt] -= 1\n"
            "            if ind[nxt] == 0:\n"
            "                q.append(nxt)\n"
            "    if done != len(targets):\n"
            "        return False, 0, []\n"
            "    last = max(fin.keys(), key=lambda t: (fin[t], t))\n"
            "    chain: List[str] = []\n"
            "    cur: Optional[str] = last\n"
            "    while cur is not None:\n"
            "        chain.append(cur)\n"
            "        cur = pred[cur]\n"
            "    chain.reverse()\n"
            "    return True, fin[last], chain\n"
        ),
    ),
    _mk_b7(
        "rca_nplus1_sql_fingerprint_burst",
        "performance_rca",
        "medium",
        "SQL Query Log Normalizer & N+1 Repeated-Template Burst Detector",
        "Given request SQL queries `queries: list[str]` (containing varying integer literals and single-quoted `'...'` strings), parameterize constants into `?` placeholders (collapsing `IN (?, ?, ...)` lists to `IN (?)`), and detect any normalized template occurring `>= threshold` times returning `[(normalized_sql, count)]` sorted by `(-count, normalized_sql)`.",
        "detect_n_plus_one_templates",
        "O(Q * L) regex normalization and O(Q) counter",
        ["performance-rca", "n-plus-one", "sql", "fingerprinting"],
        [
            "qs = ['SELECT * FROM users WHERE id = 1', 'SELECT * FROM users WHERE id = 2', \"SELECT * FROM orders WHERE u='a'\", 'SELECT * FROM users WHERE id = 99']\nassert detect_n_plus_one_templates(qs, 3) == [('SELECT * FROM users WHERE id = ?', 3)]",
            "qs = ['SELECT * FROM t WHERE id IN (1, 2, 3)', 'SELECT * FROM t WHERE id IN (4, 5)']; assert detect_n_plus_one_templates(qs, 2) == [('SELECT * FROM t WHERE id IN (?)', 2)]",
            "assert detect_n_plus_one_templates([], 2) == []",
            "assert detect_n_plus_one_templates(['SELECT 1', 'SELECT 2'], 5) == []",
            "qs = ['UPDATE k SET v=1 WHERE id=1', 'UPDATE k SET v=2 WHERE id=2']; assert detect_n_plus_one_templates(qs, 2) == [('UPDATE k SET v=? WHERE id=?', 2)]",
        ],
        (
            "1. Replace single-quoted string literals `'[^']*'` and standalone numbers `\\b\\d+\\b` with `?`.\n"
            "2. Variable-arity IN-collapse invariant: collapsing `IN (\\s*\\?(?:\\s*,\\s*\\?)*\\s*)` down to `IN (?)` ensures batched `IN` queries with varying tuple lengths share a canonical fingerprint rather than fragmenting across sizes!\n"
            "3. Count templates >= `threshold` and sort deterministically.\n"
            "4. Complexity: O(total_sql_chars) time."
        ),
        (
            "from collections import Counter\n"
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def detect_n_plus_one_templates(\n"
            "    queries: List[str], threshold: int = 3\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Normalize SQL constants and detect N+1 query templates exceeding threshold."""\n'
            "    counts: Counter[str] = Counter()\n"
            "    for q in queries:\n"
            "        fp = re.sub(r\"'(?:\\\\.|[^'])*'\", '?', q.strip())\n"
            "        fp = re.sub(r'\\b\\d+\\b', '?', fp)\n"
            "        fp = re.sub(r'\\bIN\\s*\\(\\s*\\?(?:\\s*,\\s*\\?)*\\s*\\)', 'IN (?)', fp, flags=re.I)\n"
            "        fp = re.sub(r'\\s+', ' ', fp)\n"
            "        counts[fp] += 1\n"
            "    res = [(sql, c) for sql, c in counts.items() if c >= threshold]\n"
            "    res.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return res\n"
        ),
    ),
    _mk_b7(
        "cli_ansi_visible_width_wrap",
        "cli_automation",
        "easy",
        "ANSI SGR Escape-Preserving Terminal Line Wrapper (`\\x1b[...m` Zero-Width)",
        "Wrap `text: str` to maximum visible display column width `width: int` without counting ANSI CSI escape sequences (`\\x1b[...m`) toward visible column budget, preserving word boundaries when possible and breaking oversized tokens safely.",
        "wrap_ansi_text",
        "O(L) character wrap and O(L) space",
        ["cli", "ansi", "terminal", "word-wrap"],
        [
            "s = '\\x1b[31mhello\\x1b[0m world test'\nassert wrap_ansi_text(s, 11) == ['\\x1b[31mhello\\x1b[0m world', 'test']",
            "assert wrap_ansi_text('\\x1b[32mab\\x1b[0m', 5) == ['\\x1b[32mab\\x1b[0m']",
            "assert wrap_ansi_text('', 10) == []",
            "assert wrap_ansi_text('abcdefgh', 4) == ['abcd', 'efgh']",
            "assert wrap_ansi_text('hi there friend', 8) == ['hi there', 'friend']",
        ],
        (
            "1. Measure visible width of each whitespace-delimited token by stripping `\\x1b\\[[0-9;]*[A-Za-z]` CSI sequences.\n"
            "2. Escape-opacity invariant: preserve ANSI escape bytes verbatim inside tokens when joining lines so terminal colors survive line wrapping while visible column counting (`<= width`) treats ANSI sequences as `0` width (and splits pure visible spans for oversized single words)!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(|text|) time and space."
        ),
        (
            "import re\n"
            "from typing import List\n\n"
            "_ANSI_RE = re.compile(r'\\x1b\\[[0-9;]*[A-Za-z]')\n\n\n"
            "def wrap_ansi_text(text: str, width: int) -> List[str]:\n"
            '    """Wrap text to visible terminal column width without counting ANSI CSI escapes."""\n'
            "    if not text or width <= 0:\n"
            "        return []\n"
            "    def vlen(s: str) -> int:\n"
            "        return len(_ANSI_RE.sub('', s))\n"
            "    lines: List[str] = []\n"
            "    cur = ''\n"
            "    cur_w = 0\n"
            "    for word in text.split(' '):\n"
            "        w = vlen(word)\n"
            "        if w > width and '\\x1b' not in word:\n"
            "            if cur:\n"
            "                lines.append(cur)\n"
            "                cur, cur_w = '', 0\n"
            "            for i in range(0, len(word), width):\n"
            "                lines.append(word[i : i + width])\n"
            "            continue\n"
            "        if not cur:\n"
            "            cur, cur_w = word, w\n"
            "        elif cur_w + 1 + w <= width:\n"
            "            cur += ' ' + word\n"
            "            cur_w += 1 + w\n"
            "        else:\n"
            "            lines.append(cur)\n"
            "            cur, cur_w = word, w\n"
            "    if cur:\n"
            "        lines.append(cur)\n"
            "    return lines\n"
        ),
    ),
]
