"""Curated hard Compilers, Parsing, Encoding & Defensive Security seeds (27 problems)."""

from __future__ import annotations

from typing import Any

COMPILERS_SEC_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "sec_constant_time_hmac_verify",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "Constant-Time HMAC-SHA256 Webhook Signature Verifier",
        "prompt": (
            "Implement `verify_webhook_signature(secret: bytes, payload: bytes, header_sig: str) -> bool` "
            "expecting `header_sig` formatted as `'sha256=<64-hex>'` (case-insensitive hex). Reject malformed "
            "headers and verify the HMAC-SHA256 digest using constant-time comparison (`hmac.compare_digest`)."
        ),
        "entrypoint": "verify_webhook_signature",
        "reference_complexity": "O(|payload| + |secret|) time, O(1) extra space",
        "tags": ["security", "hmac", "constant-time", "webhook"],
        "tests": [
            "import hmac, hashlib; sec = b'whsec_test'; msg = b'{\"ok\":1}'; sig = 'sha256=' + hmac.new(sec, msg, hashlib.sha256).hexdigest(); assert verify_webhook_signature(sec, msg, sig) is True",
            "import hmac, hashlib; sec = b'whsec_test'; msg = b'{\"ok\":1}'; sig = 'sha256=' + hmac.new(sec, msg, hashlib.sha256).hexdigest().upper(); assert verify_webhook_signature(sec, msg, sig) is True",
            "assert verify_webhook_signature(b'k', b'm', 'sha256=' + '0' * 64) is False",
            "assert verify_webhook_signature(b'k', b'm', 'md5=abcd') is False",
            "assert verify_webhook_signature(b'k', b'm', 'sha256=zzzz') is False",
        ],
        "reasoning": (
            "1. Naive `==` string equality leaks signature prefix length via early-exit timing side channels.\n"
            "2. Validate header format `'sha256=<64 hex chars>'` strictly (`len == 64` and `bytes.fromhex` succeeds) "
            "before normalizing lowercase hex.\n"
            "3. Compute `expected = hmac.new(secret, payload, hashlib.sha256).hexdigest()` and compare with "
            "`hmac.compare_digest(expected, provided_hex)` in constant time.\n"
            "4. Edge cases: uppercase hex, wrong prefix, non-hex characters, empty payload.\n"
            "5. Complexity: O(|payload|) time and O(1) space."
        ),
        "code": (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def verify_webhook_signature(secret: bytes, payload: bytes, header_sig: str) -> bool:\n"
            '    """Verify sha256=<hex> HMAC signature using constant-time comparison."""\n'
            "    if not isinstance(header_sig, str) or not header_sig.startswith('sha256='):\n"
            "        return False\n"
            "    hex_part = header_sig[7:].strip()\n"
            "    if len(hex_part) != 64:\n"
            "        return False\n"
            "    try:\n"
            "        bytes.fromhex(hex_part)\n"
            "    except ValueError:\n"
            "        return False\n"
            "    expected = hmac.new(secret, payload, hashlib.sha256).hexdigest()\n"
            "    return hmac.compare_digest(expected, hex_part.lower())\n"
        ),
    },
    {
        "task_id": "sec_jwt_hs256_verify",
        "category": "security_defensive",
        "difficulty": "hard",
        "title": "Strict HS256 JWT Parser & Verifier (Rejecting `alg=none` & Expired Tokens)",
        "prompt": (
            "Implement `verify_jwt_hs256(token: str, secret: bytes, now: int) -> dict | None` that parses "
            "a 3-segment base64url JWT, enforces `alg == 'HS256'` (explicitly rejecting `'none'` or other algs), "
            "verifies the HMAC-SHA256 signature with `hmac.compare_digest`, checks `exp` (strictly `now < exp` "
            "if present) and `nbf` (`now >= nbf` if present), and returns the decoded claims dict or `None`."
        ),
        "entrypoint": "verify_jwt_hs256",
        "reference_complexity": "O(|token|) time and space",
        "tags": ["security", "jwt", "hmac", "authentication"],
        "tests": [
            "import base64, hashlib, hmac, json\ndef mk(h, p, k):\n    b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\n    s = f'{b(h)}.{b(p)}'\n    sig = base64.urlsafe_b64encode(hmac.new(k, s.encode(), hashlib.sha256).digest()).rstrip(b'=').decode()\n    return f'{s}.{sig}'\ntok = mk({'alg':'HS256','typ':'JWT'}, {'sub':'u1','exp':100}, b'sec')\nassert verify_jwt_hs256(tok, b'sec', 50) == {'sub':'u1','exp':100}\nassert verify_jwt_hs256(tok, b'sec', 100) is None\nassert verify_jwt_hs256(tok, b'wrong', 50) is None",
            "import base64, json\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\nnone_tok = f\"{b({'alg':'none'})}.{b({'sub':'admin'})}.\"\nassert verify_jwt_hs256(none_tok, b'sec', 0) is None",
            "assert verify_jwt_hs256('bad.token', b'sec', 0) is None",
        ],
        "reasoning": (
            "1. Classic JWT vulnerabilities include accepting `alg: 'none'`, algorithm confusion (`RS256 -> HS256`), "
            "non-constant-time signature comparisons, and off-by-one `exp` boundary checks.\n"
            "2. Split on `'.'` requiring exactly 3 non-empty segments `(h_b64, p_b64, s_b64)`.\n"
            "3. Base64url decode with proper `'=' * (-len(s) % 4)` padding, parse JSON header, and require `header.get('alg') == 'HS256'`.\n"
            "4. Compute expected HMAC-SHA256 over `f'{h_b64}.{p_b64}'.encode('ascii')` and compare decoded signature "
            "bytes with `hmac.compare_digest` BEFORE trusting any claims.\n"
            "5. Validate `exp` (`now >= exp` -> reject) and `nbf` (`now < nbf` -> reject). Return claims dict on success.\n"
            "6. Complexity: O(|token|) time and space."
        ),
        "code": (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import json\n"
            "from typing import Any, Dict, Optional\n\n\n"
            "def _b64u_decode(seg: str) -> bytes:\n"
            "    pad = '=' * (-len(seg) % 4)\n"
            "    return base64.urlsafe_b64decode(seg + pad)\n\n\n"
            "def verify_jwt_hs256(token: str, secret: bytes, now: int) -> Optional[Dict[str, Any]]:\n"
            '    """Verify an HS256 JWT strictly (rejecting alg=none and expired/not-before claims)."""\n'
            "    parts = token.split('.')\n"
            "    if len(parts) != 3 or any(not p for p in parts):\n"
            "        return None\n"
            "    h_b64, p_b64, s_b64 = parts\n"
            "    try:\n"
            "        header = json.loads(_b64u_decode(h_b64).decode('utf-8'))\n"
            "        claims = json.loads(_b64u_decode(p_b64).decode('utf-8'))\n"
            "        sig_bytes = _b64u_decode(s_b64)\n"
            "    except Exception:\n"
            "        return None\n"
            "    if not isinstance(header, dict) or header.get('alg') != 'HS256':\n"
            "        return None\n"
            "    if not isinstance(claims, dict):\n"
            "        return None\n"
            "    signing_input = f'{h_b64}.{p_b64}'.encode('ascii')\n"
            "    expected_sig = hmac.new(secret, signing_input, hashlib.sha256).digest()\n"
            "    if not hmac.compare_digest(expected_sig, sig_bytes):\n"
            "        return None\n"
            "    if 'exp' in claims and now >= int(claims['exp']):\n"
            "        return None\n"
            "    if 'nbf' in claims and now < int(claims['nbf']):\n"
            "        return None\n"
            "    return claims\n"
        ),
    },
    {
        "task_id": "sec_ssrf_url_guard",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "SSRF Defensive URL & IP Address Policy Guard",
        "prompt": (
            "Implement `is_safe_outbound_url(url: str) -> bool` that permits ONLY `http` / `https` URLs "
            "without embedded `user:pass@` credentials and rejects localhost/loopback (`127.0.0.0/8`, `::1`), "
            "private RFC-1918 (`10/8`, `172.16/12`, `192.168/16`), link-local/cloud metadata (`169.254.0.0/16`, "
            "`fe80::/10`, `metadata.google.internal`), CGNAT (`100.64/10`), and unspecified (`0.0.0.0`, `::`) addresses."
        ),
        "entrypoint": "is_safe_outbound_url",
        "reference_complexity": "O(|url|) time, O(1) space",
        "tags": ["security", "ssrf", "ipaddress", "validation"],
        "tests": [
            "assert is_safe_outbound_url('https://api.github.com/repos') is True",
            "assert is_safe_outbound_url('http://93.184.216.34:8080/data') is True",
            "assert is_safe_outbound_url('http://169.254.169.254/latest/meta-data/') is False",
            "assert is_safe_outbound_url('http://127.0.0.1:8000/admin') is False",
            "assert is_safe_outbound_url('http://[::1]/') is False",
            "assert is_safe_outbound_url('https://user:pass@example.com/') is False",
            "assert is_safe_outbound_url('file:///etc/passwd') is False",
            "assert is_safe_outbound_url('http://10.0.0.5/internal') is False",
        ],
        "reasoning": (
            "1. Parse URL structurally without network calls: enforce scheme in `{'http', 'https'}`, extract "
            "authority netloc, and reject `'@'` userinfo smuggling.\n"
            "2. Strip IPv6 brackets `[...]` and optional `:port` cleanly to obtain `host`.\n"
            "3. Reject known internal hostnames (`localhost`, `*.local`, `*.internal`, `metadata.google.internal`).\n"
            "4. If `host` parses via `ipaddress.ip_address` (including IPv4-mapped IPv6 like `::ffff:127.0.0.1`!), "
            "unwrap `.ipv4_mapped` if present and reject `is_private`, `is_loopback`, `is_link_local`, `is_multicast`, "
            "`is_reserved`, `is_unspecified`, or `not is_global`.\n"
            "5. Edge cases: IPv6 literals, credentials in URL, non-HTTP schemes, CGNAT `100.64.0.1`.\n"
            "6. Complexity: O(|url|) time and O(1) space."
        ),
        "code": (
            "import ipaddress\n"
            "import re\n\n"
            "_URL_RE = re.compile(r'^([A-Za-z][A-Za-z0-9+.-]*)://([^/?#]+)(?:[/?#].*)?$')\n"
            "_BLOCKED_HOSTS = {'localhost', 'metadata.google.internal', 'metadata.goog'}\n\n\n"
            "def is_safe_outbound_url(url: str) -> bool:\n"
            '    """Validate outbound HTTP(S) URL against SSRF private/loopback/metadata rules."""\n'
            "    m = _URL_RE.match(url.strip())\n"
            "    if not m:\n"
            "        return False\n"
            "    scheme = m.group(1).lower()\n"
            "    netloc = m.group(2)\n"
            "    if scheme not in ('http', 'https') or '@' in netloc:\n"
            "        return False\n\n"
            "    if netloc.startswith('['):\n"
            "        end = netloc.find(']')\n"
            "        if end == -1:\n"
            "            return False\n"
            "        host = netloc[1:end]\n"
            "        rest = netloc[end + 1 :]\n"
            "        if rest and (not rest.startswith(':') or not rest[1:].isdigit()):\n"
            "            return False\n"
            "    else:\n"
            "        if ':' in netloc:\n"
            "            host, port_s = netloc.rsplit(':', 1)\n"
            "            if not port_s.isdigit():\n"
            "                return False\n"
            "        else:\n"
            "            host = netloc\n\n"
            "    host_l = host.lower().rstrip('.')\n"
            "    if not host_l or host_l in _BLOCKED_HOSTS or host_l.endswith(('.local', '.internal', '.localhost')):\n"
            "        return False\n\n"
            "    try:\n"
            "        ip = ipaddress.ip_address(host_l)\n"
            "    except ValueError:\n"
            "        return True\n\n"
            "    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:\n"
            "        ip = ip.ipv4_mapped\n"
            "    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified or not ip.is_global:\n"
            "        return False\n"
            "    return True\n"
        ),
    },
    {
        "task_id": "sec_virtual_path_jail",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "Virtual POSIX Path Jail Canonicalizer (Blocking Traversal & Null Bytes)",
        "prompt": (
            "Implement `resolve_jailed_path(root: str, user_path: str) -> str | None` using pure POSIX string "
            "normalization (no filesystem calls). Reject null bytes, backslashes, UNC paths, Windows drive letters, "
            "and `..` traversals escaping above `root`. Return canonical `'root/sub/file'` or `None` if unsafe."
        ),
        "entrypoint": "resolve_jailed_path",
        "reference_complexity": "O(|root| + |user_path|) time and space",
        "tags": ["security", "path-traversal", "sanitization"],
        "tests": [
            "assert resolve_jailed_path('/srv/data', 'reports/2026/../q1.csv') == '/srv/data/reports/q1.csv'",
            "assert resolve_jailed_path('/srv/data', '../../etc/passwd') is None",
            "assert resolve_jailed_path('/srv/data', '/etc/passwd') is None",
            "assert resolve_jailed_path('/srv/data', 'a\\\\..\\\\b') is None",
            "assert resolve_jailed_path('/srv/data', 'file.txt\\x00.png') is None",
            "assert resolve_jailed_path('/srv/data', 'C:secret.txt') is None",
        ],
        "reasoning": (
            "1. Reject null bytes (`'\\x00'`), backslashes (`'\\\\'`), leading slashes (absolute override), "
            "and drive prefixes (`':'` in first segment) up front.\n"
            "2. Walk `user_path.split('/')` with a relative stack `rel: list[str]`: skip `''` and `'.'`; on `'..'`, "
            "if `rel` is empty the path attempts to escape above `root` -> return `None` immediately!\n"
            "3. Join clean `root.rstrip('/')` with `rel` to produce the jailed canonical path.\n"
            "4. Edge cases: `..` inside allowed subtree (`a/../b -> b`), root escape, null-byte poisoning, Windows drives.\n"
            "5. Complexity: O(|root| + |user_path|) time and space."
        ),
        "code": (
            "from typing import List, Optional\n\n\n"
            "def resolve_jailed_path(root: str, user_path: str) -> Optional[str]:\n"
            '    """Resolve user_path safely inside virtual POSIX root, returning None on escape."""\n'
            "    if '\\x00' in user_path or '\\\\' in user_path:\n"
            "        return None\n"
            "    if not user_path or user_path.startswith('/'):\n"
            "        return None\n"
            "    first_seg = user_path.split('/', 1)[0]\n"
            "    if ':' in first_seg:\n"
            "        return None\n\n"
            "    rel: List[str] = []\n"
            "    for seg in user_path.split('/'):\n"
            "        if seg == '' or seg == '.':\n"
            "            continue\n"
            "        if seg == '..':\n"
            "            if not rel:\n"
            "                return None\n"
            "            rel.pop()\n"
            "        else:\n"
            "            rel.append(seg)\n\n"
            "    base = root.rstrip('/') or '/'\n"
            "    if not rel:\n"
            "        return base\n"
            "    return f\"{'' if base == '/' else base}/{'/'.join(rel)}\"\n"
        ),
    },
    {
        "task_id": "sec_luhn_pii_redactor",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "Luhn-Validated Credit Card & Secret Token Redactor",
        "prompt": (
            "Implement `redact_sensitive(text: str) -> str` that masks:\n"
            "- OpenAI/GitHub/AWS-style tokens (`sk-[A-Za-z0-9]{10,}`, `ghp_[A-Za-z0-9]{10,}`, `AKIA[0-9A-Z]{16}`) as `'[REDACTED_SECRET]'`\n"
            "- 13-to-19-digit numbers (allowing spaces or hyphens) that pass the Luhn checksum as `'[REDACTED_CARD]'`, "
            "WITHOUT redacting random non-Luhn numeric IDs like order numbers."
        ),
        "entrypoint": "redact_sensitive",
        "reference_complexity": "O(|text|) time and space",
        "tags": ["security", "pii-redaction", "luhn", "regex"],
        "tests": [
            "assert redact_sensitive('key=sk-1234567890abcdef token=ghp_abc1234567890') == 'key=[REDACTED_SECRET] token=[REDACTED_SECRET]'",
            "assert redact_sensitive('aws=AKIAIOSFODNN7EXAMPLE') == 'aws=[REDACTED_SECRET]'",
            "assert redact_sensitive('card 4532-0151-1283-0366 ok') == 'card [REDACTED_CARD] ok'",
            "assert redact_sensitive('order 4532-0151-1283-0367 ok') == 'order 4532-0151-1283-0367 ok'",
        ],
        "reasoning": (
            "1. Naive digit regexes cause noisy false positives on timestamps, UUIDs, and order IDs. Validating "
            "candidates with the Luhn checksum filters out ~90% of random non-card numbers.\n"
            "2. Run token secret regex first (`AKIA...`, `sk-...`, `ghp_...`) replacing matches with `'[REDACTED_SECRET]'`.\n"
            "3. Match digit groups `\\b(?:\\d[ -]?){12,18}\\d\\b`, strip separators, check `13 <= len(digits) <= 19` "
            "and Luhn mod-10 == 0, replacing valid cards with `'[REDACTED_CARD]'` while preserving invalid numbers untouched.\n"
            "4. Complexity: Single regex pass -> O(|text|) time and space."
        ),
        "code": (
            "import re\n\n"
            "_SECRET_RE = re.compile(r'\\b(?:sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16})\\b')\n"
            "_CARD_RE = re.compile(r'(?<!\\d)(?:\\d[ -]?){12,18}\\d(?!\\d)')\n\n\n"
            "def _luhn_ok(digits: str) -> bool:\n"
            "    total = 0\n"
            "    alt = False\n"
            "    for ch in reversed(digits):\n"
            "        d = ord(ch) - 48\n"
            "        if alt:\n"
            "            d *= 2\n"
            "            if d > 9:\n"
            "                d -= 9\n"
            "        total += d\n"
            "        alt = not alt\n"
            "    return total % 10 == 0\n\n\n"
            "def redact_sensitive(text: str) -> str:\n"
            '    """Mask secret API tokens and Luhn-valid payment card numbers."""\n'
            "    masked = _SECRET_RE.sub('[REDACTED_SECRET]', text)\n\n"
            "    def repl(m: re.Match[str]) -> str:\n"
            "        raw = m.group(0)\n"
            "        digits = ''.join(c for c in raw if c.isdigit())\n"
            "        if 13 <= len(digits) <= 19 and _luhn_ok(digits):\n"
            "            return '[REDACTED_CARD]'\n"
            "        return raw\n\n"
            "    return _CARD_RE.sub(repl, masked)\n"
        ),
    },
    {
        "task_id": "sec_rbac_monotonic_attenuation",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "RBAC Capability Token with Monotonic Permission Attenuation",
        "prompt": (
            "Implement `CapabilityPolicy(role_perms: dict[str, set[str]])` supporting:\n"
            "- `authorize(roles: list[str], attenuations: list[set[str]], perm: str) -> bool`: computes the union "
            "of permissions granted by `roles`, then intersects it sequentially with every scope in `attenuations` "
            "(monotonic attenuation: child tokens can only restrict, never escalate!). Returns `perm in effective`."
        ),
        "entrypoint": "CapabilityPolicy",
        "reference_complexity": "O(sum(|roles|) + sum(|attenuations|)) time",
        "tags": ["security", "rbac", "capabilities", "least-privilege"],
        "tests": [
            "p = CapabilityPolicy({'reader': {'read'}, 'writer': {'read', 'write'}}); assert p.authorize(['writer'], [{'read'}], 'read') is True and p.authorize(['writer'], [{'read'}], 'write') is False",
            "p = CapabilityPolicy({'reader': {'read'}}); assert p.authorize(['reader'], [{'read', 'admin'}], 'admin') is False",
            "p = CapabilityPolicy({'admin': {'read', 'write', 'delete'}}); assert p.authorize(['admin'], [], 'delete') is True",
            "p = CapabilityPolicy({'a': {'x'}}); assert p.authorize(['a'], [{'x'}, set()], 'x') is False",
        ],
        "reasoning": (
            "1. Principle of least privilege requires monotonic attenuation: a delegated token with scope mask `M` "
            "can ONLY narrow the caller's role union, NEVER grant a permission absent from the caller's roles.\n"
            "2. Compute `base = set().union(*(role_perms.get(r, ()) for r in roles))`.\n"
            "3. For each attenuation scope `mask in attenuations`, update `base &= mask`.\n"
            "4. Check `perm in base`.\n"
            "5. Edge cases: unknown roles (empty set), empty attenuation mask (denies everything), no attenuations.\n"
            "6. Complexity: Linear in total permissions inspected."
        ),
        "code": (
            "from typing import Dict, List, Set\n\n\n"
            "class CapabilityPolicy:\n"
            '    """RBAC evaluator with monotonic capability scope attenuation."""\n\n'
            "    def __init__(self, role_perms: Dict[str, Set[str]]) -> None:\n"
            "        self._roles: Dict[str, Set[str]] = {r: set(ps) for r, ps in role_perms.items()}\n\n"
            "    def effective_permissions(self, roles: List[str], attenuations: List[Set[str]]) -> Set[str]:\n"
            "        eff: Set[str] = set()\n"
            "        for r in roles:\n"
            "            eff |= self._roles.get(r, set())\n"
            "        for mask in attenuations:\n"
            "            eff &= mask\n"
            "        return eff\n\n"
            "    def authorize(self, roles: List[str], attenuations: List[Set[str]], perm: str) -> bool:\n"
            "        return perm in self.effective_permissions(roles, attenuations)\n"
        ),
    },
    {
        "task_id": "sec_nonce_replay_window",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "64-Bit Sliding Bitmap Replay Protection Window (RFC 6479 Style)",
        "prompt": (
            "Implement `ReplayWindow(window_size: int = 64)` tracking strictly non-negative integer sequence "
            "numbers `seq >= 0` with `accept(seq: int) -> bool`: accept unseen sequence numbers within "
            "`[highest - window_size + 1, infinity)` and reject duplicates or packets older than the sliding window."
        ),
        "entrypoint": "ReplayWindow",
        "reference_complexity": "O(1) time and O(1) space (single integer bitmask)",
        "tags": ["security", "anti-replay", "ipsec", "bitmask"],
        "tests": [
            "rw = ReplayWindow(64); assert rw.accept(10) and not rw.accept(10) and rw.accept(5) and not rw.accept(5)",
            "rw = ReplayWindow(8); assert rw.accept(100) and rw.accept(93) and not rw.accept(92) and not rw.accept(93)",
            "rw = ReplayWindow(4); assert rw.accept(10) and rw.accept(12) and rw.accept(9) and not rw.accept(8)",
            "rw = ReplayWindow(4); assert not rw.accept(-1)",
        ],
        "reasoning": (
            "1. WireGuard/IPsec anti-replay windows store a single `highest` sequence counter and an `W`-bit integer "
            "bitmask `bitmap` where bit `0` represents `highest` and bit `diff` represents `highest - diff`.\n"
            "2. On incoming `seq >= 0`:\n"
            "   - If `seq > highest`: shift `bitmap = (bitmap << shift) | 1` (masked to `(1 << W) - 1`), update `highest = seq`, return `True`.\n"
            "   - Else let `diff = highest - seq`. If `diff >= W` or `(bitmap >> diff) & 1`: reject `False`.\n"
            "   - Otherwise set bit `bitmap |= (1 << diff)` and return `True`.\n"
            "3. Handle initial empty state (`highest = -1`) cleanly so `seq == 0` works.\n"
            "4. Complexity: Strict O(1) time and O(1) space."
        ),
        "code": (
            "class ReplayWindow:\n"
            '    """Constant-time sliding bitmask anti-replay sequence window."""\n\n'
            "    def __init__(self, window_size: int = 64) -> None:\n"
            "        if window_size <= 0:\n"
            "            raise ValueError('window_size must be positive')\n"
            "        self._w = window_size\n"
            "        self._mask = (1 << window_size) - 1\n"
            "        self._highest = -1\n"
            "        self._bitmap = 0\n\n"
            "    def accept(self, seq: int) -> bool:\n"
            "        if seq < 0:\n"
            "            return False\n"
            "        if self._highest == -1:\n"
            "            self._highest = seq\n"
            "            self._bitmap = 1\n"
            "            return True\n"
            "        if seq > self._highest:\n"
            "            shift = seq - self._highest\n"
            "            if shift >= self._w:\n"
            "                self._bitmap = 1\n"
            "            else:\n"
            "                self._bitmap = ((self._bitmap << shift) & self._mask) | 1\n"
            "            self._highest = seq\n"
            "            return True\n"
            "        diff = self._highest - seq\n"
            "        if diff >= self._w or ((self._bitmap >> diff) & 1):\n"
            "            return False\n"
            "        self._bitmap |= 1 << diff\n"
            "        return True\n"
        ),
    },
    {
        "task_id": "comp_varint_leb128_codec",
        "category": "parsing_compilers",
        "difficulty": "easy",
        "title": "Unsigned & ZigZag Signed LEB128 Varint Codec",
        "prompt": (
            "Implement `leb128_signed_roundtrip(nums: list[int]) -> tuple[bytes, list[int]]` that encodes "
            "each arbitrary signed integer using ZigZag mapping (`(n << 1) ^ (n >> 63)` generalized for Python "
            "arbitrary ints) followed by unsigned LEB128 variable-length bytes, and decodes the stream back to `nums`."
        ),
        "entrypoint": "leb128_signed_roundtrip",
        "reference_complexity": "O(total encoded bytes) time and space",
        "tags": ["encoding", "protobuf", "leb128", "zigzag"],
        "tests": [
            "b, dec = leb128_signed_roundtrip([0, -1, 1, -2, 2, 127, -128, 10**12, -10**12]); assert dec == [0, -1, 1, -2, 2, 127, -128, 10**12, -10**12] and len(b) < 30",
            "b, dec = leb128_signed_roundtrip([]); assert b == b'' and dec == []",
            "b, dec = leb128_signed_roundtrip([0, -1, 1]); assert b == bytes([0, 1, 2]) and dec == [0, -1, 1]",
        ],
        "reasoning": (
            "1. Standard two's-complement negative ints consume max bytes in unsigned LEB128. ZigZag encoding maps "
            "small-magnitude signed ints bijectively to small non-negative ints: `0 -> 0, -1 -> 1, 1 -> 2, -2 -> 3, ...`, "
            "i.e., `u = (n * 2) if n >= 0 else (-2 * n - 1)` (works for arbitrary-precision Python ints without bit-width assumptions!).\n"
            "2. Unsigned LEB128 emits 7 bits per byte (`val & 0x7F`), setting continuation bit `0x80` on all bytes except the last.\n"
            "3. Decoding reads 7-bit chunks until `(byte & 0x80) == 0`, then reverses ZigZag: `(u >> 1) ^ -(u & 1)`.\n"
            "4. Edge cases: empty list, `0/-1/1` single-byte values, 64-bit+ signed integers, truncated stream raises `ValueError`.\n"
            "5. Complexity: O(total encoded bytes) time and space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def leb128_signed_roundtrip(nums: List[int]) -> Tuple[bytes, List[int]]:\n"
            '    """Encode signed ints via ZigZag + LEB128 and decode back losslessly."""\n'
            "    buf = bytearray()\n"
            "    for n in nums:\n"
            "        u = (n << 1) if n >= 0 else ((-n) << 1) - 1\n"
            "        while True:\n"
            "            byte = u & 0x7F\n"
            "            u >>= 7\n"
            "            if u:\n"
            "                buf.append(byte | 0x80)\n"
            "            else:\n"
            "                buf.append(byte)\n"
            "                break\n\n"
            "    out: List[int] = []\n"
            "    i = 0\n"
            "    nb = len(buf)\n"
            "    while i < nb:\n"
            "        shift = 0\n"
            "        u = 0\n"
            "        while True:\n"
            "            if i >= nb:\n"
            "                raise ValueError('Truncated LEB128 stream')\n"
            "            b = buf[i]\n"
            "            i += 1\n"
            "            u |= (b & 0x7F) << shift\n"
            "            if (b & 0x80) == 0:\n"
            "                break\n"
            "            shift += 7\n"
            "        out.append((u >> 1) ^ -(u & 1))\n"
            "    return (bytes(buf), out)\n"
        ),
    },
    {
        "task_id": "comp_nfa_thompson_matcher",
        "category": "parsing_compilers",
        "difficulty": "hard",
        "title": "Thompson NFA Construction & Linear Regex Simulation",
        "prompt": (
            "Implement `nfa_fullmatch(text: str, pattern: str) -> bool` supporting literal chars, `.`, "
            "concatenation, `|` alternation, `*`, `+`, `?`, and parentheses `(...)` by compiling `pattern` "
            "into a Thompson NFA and simulating epsilon-closures in O(|text| * |pattern|) time."
        ),
        "entrypoint": "nfa_fullmatch",
        "reference_complexity": "O(|text| * |pattern|) time, O(|pattern|) space",
        "tags": ["compiler", "nfa", "thompson", "regex"],
        "tests": [
            "assert nfa_fullmatch('abbc', 'a(b|c)+c') is True",
            "assert nfa_fullmatch('ac', 'a(b|c)*c') is True",
            "assert nfa_fullmatch('color', 'colou?r') is True and nfa_fullmatch('colour', 'colou?r') is True",
            "assert nfa_fullmatch('a' * 40, '(a+)+b') is False",  # ReDoS immune!
            "assert nfa_fullmatch('', 'a*|b*') is True",
        ],
        "reasoning": (
            "1. Backtracking regex engines freeze catastrophically (`O(2^n)`) on `(a+)+b` against `'aaaa...a'`. "
            "Thompson's NFA simulation maintains the active state set `S` per character, guaranteeing worst-case "
            "O(|text| * |pattern|) time with ZERO ReDoS vulnerability!\n"
            "2. Parse `pattern` into postfix with explicit concatenation operator `'\\x00'` (handling literals, `.`, "
            "`|`, `*`, `+`, `?`, `(`, `)`).\n"
            "3. Build NFA fragments `(start, accept)` using state adjacency lists with `'eps'` and character/wildcard edges.\n"
            "4. Compute `eps_closure(states)` via DFS/stack and advance step-by-step for each character in `text`; "
            "return `accept_state in active_states`.\n"
            "5. Edge cases: ReDoS pattern `(a+)+b`, empty string, alternation precedence.\n"
            "6. Complexity: O(|text| * |pattern|) time and O(|pattern|) states."
        ),
        "code": (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def nfa_fullmatch(text: str, pattern: str) -> bool:\n"
            '    """Compile regex to Thompson NFA and simulate in O(|text| * |pattern|) time."""\n'
            "    # Insert explicit concatenation marker '.'? No, use '\\x01' so '.' stays wildcard\n"
            "    concat_op = '\\x01'\n"
            "    tokens: List[str] = []\n"
            "    prev_can_end = False\n"
            "    for ch in pattern:\n"
            "        cur_can_start = ch not in ('|', '*', '+', '?', ')')\n"
            "        if prev_can_end and cur_can_start:\n"
            "            tokens.append(concat_op)\n"
            "        tokens.append(ch)\n"
            "        prev_can_end = ch not in ('(', '|')\n\n"
            "    # Shunting-yard to postfix\n"
            "    prec = {'|': 1, concat_op: 2, '*': 3, '+': 3, '?': 3}\n"
            "    postfix: List[str] = []\n"
            "    ops: List[str] = []\n"
            "    for tok in tokens:\n"
            "        if tok == '(':\n"
            "            ops.append(tok)\n"
            "        elif tok == ')':\n"
            "            while ops and ops[-1] != '(':\n"
            "                postfix.append(ops.pop())\n"
            "            ops.pop()\n"
            "        elif tok in prec:\n"
            "            while ops and ops[-1] in prec and prec[ops[-1]] >= prec[tok]:\n"
            "                postfix.append(ops.pop())\n"
            "            ops.append(tok)\n"
            "        else:\n"
            "            postfix.append(tok)\n"
            "    while ops:\n"
            "        postfix.append(ops.pop())\n\n"
            "    # Build Thompson NFA\n"
            "    eps: List[List[int]] = []\n"
            "    trans: List[Tuple[str, int] | None] = []\n\n"
            "    def new_state() -> int:\n"
            "        idx = len(eps)\n"
            "        eps.append([])\n"
            "        trans.append(None)\n"
            "        return idx\n\n"
            "    if not postfix:\n"
            "        return text == ''\n\n"
            "    stack: List[Tuple[int, int]] = []\n"
            "    for tok in postfix:\n"
            "        if tok == concat_op:\n"
            "            s2, e2 = stack.pop()\n"
            "            s1, e1 = stack.pop()\n"
            "            eps[e1].append(s2)\n"
            "            stack.append((s1, e2))\n"
            "        elif tok == '|':\n"
            "            s2, e2 = stack.pop()\n"
            "            s1, e1 = stack.pop()\n"
            "            ns, ne = new_state(), new_state()\n"
            "            eps[ns].extend((s1, s2))\n"
            "            eps[e1].append(ne)\n"
            "            eps[e2].append(ne)\n"
            "            stack.append((ns, ne))\n"
            "        elif tok == '*':\n"
            "            s1, e1 = stack.pop()\n"
            "            ns, ne = new_state(), new_state()\n"
            "            eps[ns].extend((s1, ne))\n"
            "            eps[e1].extend((s1, ne))\n"
            "            stack.append((ns, ne))\n"
            "        elif tok == '+':\n"
            "            s1, e1 = stack.pop()\n"
            "            ns, ne = new_state(), new_state()\n"
            "            eps[ns].append(s1)\n"
            "            eps[e1].extend((s1, ne))\n"
            "            stack.append((ns, ne))\n"
            "        elif tok == '?':\n"
            "            s1, e1 = stack.pop()\n"
            "            ns, ne = new_state(), new_state()\n"
            "            eps[ns].extend((s1, ne))\n"
            "            eps[e1].append(ne)\n"
            "            stack.append((ns, ne))\n"
            "        else:\n"
            "            ns, ne = new_state(), new_state()\n"
            "            trans[ns] = (tok, ne)\n"
            "            stack.append((ns, ne))\n\n"
            "    start_s, accept_s = stack.pop()\n\n"
            "    def closure(seeds: Set[int]) -> Set[int]:\n"
            "        seen = set(seeds)\n"
            "        work = list(seeds)\n"
            "        while work:\n"
            "            u = work.pop()\n"
            "            for v in eps[u]:\n"
            "                if v not in seen:\n"
            "                    seen.add(v)\n"
            "                    work.append(v)\n"
            "        return seen\n\n"
            "    active = closure({start_s})\n"
            "    for ch in text:\n"
            "        nxt: Set[int] = set()\n"
            "        for st in active:\n"
            "            tr = trans[st]\n"
            "            if tr is not None and (tr[0] == '.' or tr[0] == ch):\n"
            "                nxt.add(tr[1])\n"
            "        active = closure(nxt)\n"
            "        if not active:\n"
            "            return False\n"
            "    return accept_s in active\n"
        ),
    },
    {
        "task_id": "comp_hindley_milner_unify",
        "category": "parsing_compilers",
        "difficulty": "hard",
        "title": "First-Order Type Unification with Occurs Check (Robinson's Algorithm)",
        "prompt": (
            "Given type expressions represented as strings (type variables like `'a'`, `'b'`, primitives `'int'`, `'bool'`) "
            "or tuples `('fn', arg_type, ret_type)` / `('list', elem_type)`, implement `unify_constraints(eqs)` "
            "taking a list of `(t1, t2)` pairs and returning a resolved substitution dict `{var: resolved_type}` "
            "(with occurs-check rejecting infinite types like `'a = ('list', 'a')`), or `None` if unsatisfiable."
        ),
        "entrypoint": "unify_constraints",
        "reference_complexity": "O(size of equations) amortized with path compression",
        "tags": ["compiler", "type-inference", "unification", "hindley-milner"],
        "tests": [
            "res = unify_constraints([(('fn', 'a', 'int'), ('fn', 'bool', 'b'))]); assert res == {'a': 'bool', 'b': 'int'}",
            "res = unify_constraints([('a', ('list', 'b')), ('b', 'int')]); assert res == {'a': ('list', 'int'), 'b': 'int'}",
            "assert unify_constraints([('a', ('list', 'a'))]) is None",  # occurs check
            "assert unify_constraints([('int', 'bool')]) is None",
            "assert unify_constraints([]) == {}",
        ],
        "reasoning": (
            "1. Type variables are lowercase single-letter strings (`len == 1 and s.islower()` or `'t0'` etc.; here "
            "distinguish concrete primitives `{'int', 'bool', 'str'}` from type variables).\n"
            "2. Maintain substitution map `subst` and recursive `_apply(subst, t)` resolving chains to normal form.\n"
            "3. Robinson's unification on `(t1, t2)`:\n"
            "   - Resolve both via `_apply`.\n"
            "   - If `t1 == t2`, succeed immediately.\n"
            "   - If either is a type variable `v`, run `_occurs(v, other)`: if present, reject (`None` -> infinite recursive type!). "
            "Otherwise bind `subst[v] = other`.\n"
            "   - If both are compound tuples of equal head & arity, unify all corresponding sub-terms.\n"
            "   - Otherwise fail (`None`).\n"
            "4. Finally normalize every value in `subst` so callers receive fully dereferenced types.\n"
            "5. Complexity: Linear/quasi-linear in term size for non-exponential DAG substitutions."
        ),
        "code": (
            "from typing import Any, Dict, List, Optional, Tuple\n\n"
            "_PRIMS = {'int', 'bool', 'str', 'float', 'unit'}\n\n\n"
            "def _is_var(t: Any) -> bool:\n"
            "    return isinstance(t, str) and t not in _PRIMS\n\n\n"
            "def _apply(subst: Dict[str, Any], t: Any) -> Any:\n"
            "    while _is_var(t) and t in subst:\n"
            "        t = subst[t]\n"
            "    if isinstance(t, tuple):\n"
            "        return (t[0], *(_apply(subst, x) for x in t[1:]))\n"
            "    return t\n\n\n"
            "def _occurs(var: str, t: Any, subst: Dict[str, Any]) -> bool:\n"
            "    t = _apply(subst, t)\n"
            "    if t == var:\n"
            "        return True\n"
            "    if isinstance(t, tuple):\n"
            "        return any(_occurs(var, x, subst) for x in t[1:])\n"
            "    return False\n\n\n"
            "def unify_constraints(eqs: List[Tuple[Any, Any]]) -> Optional[Dict[str, Any]]:\n"
            '    """Unify first-order type equations with occurs check."""\n'
            "    subst: Dict[str, Any] = {}\n\n"
            "    def unify(a: Any, b: Any) -> bool:\n"
            "        a = _apply(subst, a)\n"
            "        b = _apply(subst, b)\n"
            "        if a == b:\n"
            "            return True\n"
            "        if _is_var(a):\n"
            "            if _occurs(a, b, subst):\n"
            "                return False\n"
            "            subst[a] = b\n"
            "            return True\n"
            "        if _is_var(b):\n"
            "            if _occurs(b, a, subst):\n"
            "                return False\n"
            "            subst[b] = a\n"
            "            return True\n"
            "        if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and a[0] == b[0]:\n"
            "            return all(unify(x, y) for x, y in zip(a[1:], b[1:]))\n"
            "        return False\n\n"
            "    for lhs, rhs in eqs:\n"
            "        if not unify(lhs, rhs):\n"
            "            return None\n"
            "    return {k: _apply(subst, v) for k, v in subst.items()}\n"
        ),
    },
    {
        "task_id": "comp_ssa_liveness_analysis",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Compiler CFG Backward Dataflow Liveness Analysis",
        "prompt": (
            "Given basic blocks `blocks: dict[str, dict]` where each block has `{'uses': set[str], 'defs': set[str], "
            "'succs': list[str]}` (variables used before being defined vs defined in block), run backward fixed-point "
            "dataflow analysis and return `{block_id: (sorted_live_in, sorted_live_out)}`."
        ),
        "entrypoint": "compute_liveness",
        "reference_complexity": "O(V * iterations) time, O(V * vars) space",
        "tags": ["compiler", "dataflow", "liveness", "cfg"],
        "tests": [
            "cfg = {'B0': {'uses': set(), 'defs': {'a'}, 'succs': ['B1']}, 'B1': {'uses': {'a'}, 'defs': {'b'}, 'succs': ['B2']}, 'B2': {'uses': {'b'}, 'defs': set(), 'succs': []}}; assert compute_liveness(cfg) == {'B0': ([], ['a']), 'B1': (['a'], ['b']), 'B2': (['b'], [])}",
            "cfg = {'L0': {'uses': {'x'}, 'defs': {'y'}, 'succs': ['L1']}, 'L1': {'uses': {'y'}, 'defs': {'x'}, 'succs': ['L0', 'EXIT']}, 'EXIT': {'uses': {'x'}, 'defs': set(), 'succs': []}}; res = compute_liveness(cfg); assert res['L0'] == (['x'], ['y']) and res['L1'] == (['y'], ['x'])",
            "assert compute_liveness({}) == {}",
        ],
        "reasoning": (
            "1. Standard compiler backward dataflow equations for each basic block `B`:\n"
            "   - `live_out[B] = union(live_in[S] for S in succs[B])`\n"
            "   - `live_in[B]  = uses[B] | (live_out[B] - defs[B])`\n"
            "2. Initialize `live_in` and `live_out` to empty sets, then iterate in reverse block order until "
            "no block changes (guaranteed termination because sets grow monotonically within finite universe).\n"
            "3. Loops in CFG (`L0 <-> L1`) converge cleanly in 2-3 passes.\n"
            "4. Edge cases: empty CFG, self-loops, exit blocks with empty `succs`.\n"
            "5. Complexity: Polynomial in CFG size and variable count."
        ),
        "code": (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def compute_liveness(blocks: Dict[str, Dict[str, Any]]) -> Dict[str, Tuple[List[str], List[str]]]:\n"
            '    """Compute backward CFG liveness fixed point returning sorted (live_in, live_out)."""\n'
            "    if not blocks:\n"
            "        return {}\n"
            "    live_in: Dict[str, Set[str]] = {b: set() for b in blocks}\n"
            "    live_out: Dict[str, Set[str]] = {b: set() for b in blocks}\n"
            "    names = list(reversed(list(blocks.keys())))\n\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in names:\n"
            "            info = blocks[b]\n"
            "            new_out: Set[str] = set()\n"
            "            for s in info.get('succs', ()):\n"
            "                if s in live_in:\n"
            "                    new_out |= live_in[s]\n"
            "            new_in = set(info.get('uses', ())) | (new_out - set(info.get('defs', ())))\n"
            "            if new_out != live_out[b] or new_in != live_in[b]:\n"
            "                live_out[b] = new_out\n"
            "                live_in[b] = new_in\n"
            "                changed = True\n\n"
            "    return {b: (sorted(live_in[b]), sorted(live_out[b])) for b in blocks}\n"
        ),
    },
    {
        "task_id": "comp_graph_coloring_regalloc",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Chaitin-Briggs Interference Graph Register Allocator",
        "prompt": (
            "Given interference graph `adj: dict[str, set[str]]` (symmetric) and `num_regs: int`, implement "
            "`allocate_registers(adj, num_regs) -> tuple[dict[str, int], list[str]]` using Chaitin's simplify/select "
            "stack heuristic: repeatedly push vertices of degree `< num_regs` (if none, pick lowest-degree spill "
            "candidate), then pop and greedily assign the lowest free register `0..num_regs-1`, placing any "
            "uncolorable vertex into `spilled` (sorted)."
        ),
        "entrypoint": "allocate_registers",
        "reference_complexity": "O((V + E) log V) or O(V^2) time, O(V + E) space",
        "tags": ["compiler", "register-allocation", "graph-coloring"],
        "tests": [
            "adj = {'a': {'b', 'c'}, 'b': {'a', 'c'}, 'c': {'a', 'b'}}; col, sp = allocate_registers(adj, 3); assert sp == [] and len(set(col.values())) == 3",
            "adj = {'a': {'b', 'c'}, 'b': {'a', 'c'}, 'c': {'a', 'b'}}; col, sp = allocate_registers(adj, 2); assert len(sp) == 1 and all(col[u] != col[v] for u in col for v in adj[u] if v in col)",
            "assert allocate_registers({}, 4) == ({}, [])",
            "adj = {'x': set(), 'y': set()}; col, sp = allocate_registers(adj, 1); assert col == {'x': 0, 'y': 0} and sp == []",
        ],
        "reasoning": (
            "1. Chaitin-Briggs simplifies a `K`-colorability problem by iteratively removing nodes with current "
            "degree `< K` (guaranteed colorable once neighbors are colored!) onto a stack.\n"
            "2. When every remaining node has degree `>= K` (potential spill), pick a node optimistically, push it "
            "onto the stack, and continue — optimistic coloring often succeeds anyway when neighbors share colors!\n"
            "3. Pop nodes off the stack and assign the lowest register `r in 0..K-1` unused by already-colored "
            "neighbors; if all `K` registers are taken, record the node in `spilled`.\n"
            "4. Edge cases: empty graph, `K == 0`, K3 triangle with 2 registers.\n"
            "5. Complexity: O(V^2 + E) time and O(V + E) space."
        ),
        "code": (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def allocate_registers(\n"
            "    adj: Dict[str, Set[str]],\n"
            "    num_regs: int,\n"
            ") -> Tuple[Dict[str, int], List[str]]:\n"
            '    """Allocate registers via Chaitin-Briggs simplify/optimistic-select coloring."""\n'
            "    if not adj:\n"
            "        return ({}, [])\n"
            "    if num_regs <= 0:\n"
            "        return ({}, sorted(adj.keys()))\n\n"
            "    active: Dict[str, Set[str]] = {u: set(nbrs) for u, nbrs in adj.items()}\n"
            "    stack: List[str] = []\n"
            "    while active:\n"
            "        low = [u for u, ns in active.items() if len(ns) < num_regs]\n"
            "        if low:\n"
            "            pick = min(low)\n"
            "        else:\n"
            "            pick = min(active.keys(), key=lambda u: (len(active[u]), u))\n"
            "        stack.append(pick)\n"
            "        nbrs = active.pop(pick)\n"
            "        for v in nbrs:\n"
            "            if v in active:\n"
            "                active[v].discard(pick)\n\n"
            "    colors: Dict[str, int] = {}\n"
            "    spilled: List[str] = []\n"
            "    while stack:\n"
            "        u = stack.pop()\n"
            "        used = {colors[v] for v in adj[u] if v in colors}\n"
            "        chosen = -1\n"
            "        for r in range(num_regs):\n"
            "            if r not in used:\n"
            "                chosen = r\n"
            "                break\n"
            "        if chosen == -1:\n"
            "            spilled.append(u)\n"
            "        else:\n"
            "            colors[u] = chosen\n"
            "    spilled.sort()\n"
            "    return (colors, spilled)\n"
        ),
    },
    {
        "task_id": "comp_topological_cse_expr_dag",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Value-Numbering Common Subexpression Elimination (CSE) on Expression DAG",
        "prompt": (
            "Given a list of SSA instructions `[(dest, op, left, right), ...]` where `op in ('+', '*', '-', '/')` "
            "(`'+'` and `'*'` are commutative!) and operands are variable names or integer literals, apply Global "
            "Value Numbering (GVN) to eliminate redundant instructions (mapping equivalent destinations to the "
            "canonical earlier variable) and return `(reduced_ops, alias_map)`."
        ),
        "entrypoint": "cse_value_numbering",
        "reference_complexity": "O(n) time and space",
        "tags": ["compiler", "gvn", "cse", "optimization"],
        "tests": [
            "ops = [('t1', '+', 'a', 'b'), ('t2', '+', 'b', 'a'), ('t3', '*', 't1', 't2')]; red, al = cse_value_numbering(ops); assert len(red) == 2 and al['t2'] == 't1' and red[1] == ('t3', '*', 't1', 't1')",
            "ops = [('t1', '-', 'x', 'y'), ('t2', '-', 'y', 'x')]; red, al = cse_value_numbering(ops); assert len(red) == 2",
            "assert cse_value_numbering([]) == ([], {})",
            "ops = [('a', '+', 'x', '1'), ('b', '+', '1', 'x'), ('c', '+', 'b', '2'), ('d', '+', '2', 'a')]; red, al = cse_value_numbering(ops); assert len(red) == 2 and al['b'] == 'a' and al['d'] == 'c'",
        ],
        "reasoning": (
            "1. Global Value Numbering assigns a canonical name to every distinct expression value.\n"
            "2. Resolve each operand `x` through `alias.get(x, x)` before forming the expression key.\n"
            "3. For commutative ops (`'+'`, `'*'`), canonicalize key as `(op, min(l, r), max(l, r))`; for "
            "non-commutative (`'-'`, `'/'`), keep `(op, l, r)` ordered!\n"
            "4. If the key already exists in `expr_table`, map `alias[dest] = expr_table[key]` without emitting "
            "a duplicate instruction; otherwise record `expr_table[key] = dest` and emit `(dest, op, l, r)`.\n"
            "5. Edge cases: chained aliases (`d` uses `b` which aliases `a`), non-commutative `x - y != y - x`.\n"
            "6. Complexity: Single linear pass -> O(n) time and O(n) space."
        ),
        "code": (
            "from typing import Dict, List, Tuple\n\n\n"
            "def cse_value_numbering(\n"
            "    instructions: List[Tuple[str, str, str, str]],\n"
            ") -> Tuple[List[Tuple[str, str, str, str]], Dict[str, str]]:\n"
            '    """Eliminate redundant SSA instructions via commutative Global Value Numbering."""\n'
            "    alias: Dict[str, str] = {}\n"
            "    expr_table: Dict[Tuple[str, str, str], str] = {}\n"
            "    reduced: List[Tuple[str, str, str, str]] = []\n\n"
            "    for dest, op, left, right in instructions:\n"
            "        l = alias.get(left, left)\n"
            "        r = alias.get(right, right)\n"
            "        if op in ('+', '*') and l > r:\n"
            "            key = (op, r, l)\n"
            "        else:\n"
            "            key = (op, l, r)\n"
            "        existing = expr_table.get(key)\n"
            "        if existing is not None:\n"
            "            alias[dest] = existing\n"
            "        else:\n"
            "            expr_table[key] = dest\n"
            "            reduced.append((dest, op, l, r))\n"
            "    return (reduced, alias)\n"
        ),
    },
    {
        "task_id": "comp_base32_rfc4648",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "RFC 4648 Base32 Encoder & Decoder (From Scratch)",
        "prompt": (
            "Implement `base32_roundtrip(data: bytes) -> tuple[str, bytes]` from scratch without using "
            "`base64.b32encode`/`b32decode`, following RFC 4648 (`A-Z2-7`, `'='` padding to 8-char blocks)."
        ),
        "entrypoint": "base32_roundtrip",
        "reference_complexity": "O(n) time and space",
        "tags": ["encoding", "base32", "rfc4648", "bitwise"],
        "tests": [
            "assert base32_roundtrip(b'') == ('', b'')",
            "assert base32_roundtrip(b'f') == ('MY======', b'f')",
            "assert base32_roundtrip(b'fo') == ('MZXQ====', b'fo')",
            "assert base32_roundtrip(b'foo') == ('MZXW6===', b'foo')",
            "assert base32_roundtrip(b'foobar') == ('MZXW6YTBOI======', b'foobar')",
        ],
        "reasoning": (
            "1. RFC 4648 Base32 groups input bytes in 5-byte (40-bit) quanta and emits eight 5-bit alphabet "
            "symbols from `'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'`.\n"
            "2. Encode using a bit-accumulator `(buf, bits_in_buf)`: push 8 bits per byte, extract 5-bit symbols "
            "while `bits >= 5`; pad final partial `< 5` bits with trailing zeros on the right, then append `'='` "
            "until `len(out) % 8 == 0`.\n"
            "3. Decode by stripping `'='` padding, shifting 5-bit indices into `(buf, bits)`, and emitting an "
            "8-bit byte whenever `bits >= 8` (ignoring remaining `< 8` zero-padded bits).\n"
            "4. Edge cases: RFC 4648 official test vectors (`b''`, `b'f'`, `b'fo'`, `b'foo'`, `b'foobar'`).\n"
            "5. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n"
            "_B32_ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'\n"
            "_B32_INV = {ch: idx for idx, ch in enumerate(_B32_ALPHA)}\n\n\n"
            "def base32_roundtrip(data: bytes) -> Tuple[str, bytes]:\n"
            '    """Encode and decode bytes in RFC 4648 Base32 without stdlib b32 helpers."""\n'
            "    if not data:\n"
            "        return ('', b'')\n\n"
            "    chars: List[str] = []\n"
            "    acc = 0\n"
            "    bits = 0\n"
            "    for byte in data:\n"
            "        acc = (acc << 8) | byte\n"
            "        bits += 8\n"
            "        while bits >= 5:\n"
            "            bits -= 5\n"
            "            chars.append(_B32_ALPHA[(acc >> bits) & 0x1F])\n"
            "    if bits > 0:\n"
            "        chars.append(_B32_ALPHA[(acc << (5 - bits)) & 0x1F])\n"
            "    while len(chars) % 8 != 0:\n"
            "        chars.append('=')\n"
            "    encoded = ''.join(chars)\n\n"
            "    out = bytearray()\n"
            "    d_acc = 0\n"
            "    d_bits = 0\n"
            "    for ch in encoded:\n"
            "        if ch == '=':\n"
            "            break\n"
            "        val = _B32_INV[ch]\n"
            "        d_acc = (d_acc << 5) | val\n"
            "        d_bits += 5\n"
            "        if d_bits >= 8:\n"
            "            d_bits -= 8\n"
            "            out.append((d_acc >> d_bits) & 0xFF)\n"
            "    return (encoded, bytes(out))\n"
        ),
    },
    {
        "task_id": "comp_ini_config_parser",
        "category": "parsing_compilers",
        "difficulty": "easy",
        "title": "Sectioned INI Configuration Parser with Comments & Escapes",
        "prompt": (
            "Implement `parse_ini(text: str) -> dict[str, dict[str, str]]` supporting `[section]` headers, "
            "`key = value` or `key: value` pairs, `#` and `;` full-line or unquoted inline comments, "
            "quoted values preserving `#`/`;` and whitespace, and keys before any section under `'DEFAULT'`."
        ),
        "entrypoint": "parse_ini",
        "reference_complexity": "O(n) time and space",
        "tags": ["parser", "ini", "config"],
        "tests": [
            "cfg = parse_ini('# comment\\nglobal = 1\\n[db]\\nhost = localhost ; inline\\npass = \"a#b;c\"\\n'); assert cfg == {'DEFAULT': {'global': '1'}, 'db': {'host': 'localhost', 'pass': 'a#b;c'}}",
            "cfg = parse_ini('[sec]\\na: 10\\nb =   hello world  '); assert cfg == {'sec': {'a': '10', 'b': 'hello world'}}",
            "assert parse_ini('; only comments\\n\\n') == {}",
        ],
        "reasoning": (
            "1. Process line by line tracking `current_section = 'DEFAULT'` and creating sections lazily only "
            "when keys or explicit `[section]` headers appear.\n"
            "2. Strip unquoted `#`/`;` comments cleanly while honoring `'...'` and `\"...\"` string literals.\n"
            "3. Split key/value on the first `'='` or `':'`, stripping outer whitespace and unwrapping matching quotes.\n"
            "4. Edge cases: comment-only files -> `{}`, global keys before first section, `#`/`;` inside quoted passwords.\n"
            "5. Complexity: O(|text|) time and space."
        ),
        "code": (
            "from typing import Dict\n\n\n"
            "def _strip_unquoted_comment(val: str) -> str:\n"
            "    quote = ''\n"
            "    for i, ch in enumerate(val):\n"
            "        if quote:\n"
            "            if ch == quote:\n"
            "                quote = ''\n"
            "        else:\n"
            "            if ch in ('\"', \"'\"):\n"
            "                quote = ch\n"
            "            elif ch in ('#', ';'):\n"
            "                return val[:i].strip()\n"
            "    stripped = val.strip()\n"
            "    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in ('\"', \"'\"):\n"
            "        return stripped[1:-1]\n"
            "    return stripped\n\n\n"
            "def parse_ini(text: str) -> Dict[str, Dict[str, str]]:\n"
            '    """Parse INI configuration text with sections, quotes, and inline comments."""\n'
            "    result: Dict[str, Dict[str, str]] = {}\n"
            "    section = 'DEFAULT'\n"
            "    for raw_line in text.splitlines():\n"
            "        line = raw_line.strip()\n"
            "        if not line or line[0] in ('#', ';'):\n"
            "            continue\n"
            "        if line.startswith('[') and line.endswith(']'):\n"
            "            section = line[1:-1].strip()\n"
            "            result.setdefault(section, {})\n"
            "            continue\n"
            "        eq_i = line.find('=')\n"
            "        col_i = line.find(':')\n"
            "        if eq_i == -1 and col_i == -1:\n"
            "            continue\n"
            "        sep = eq_i if (col_i == -1 or (eq_i != -1 and eq_i < col_i)) else col_i\n"
            "        key = line[:sep].strip()\n"
            "        val = _strip_unquoted_comment(line[sep + 1 :])\n"
            "        result.setdefault(section, {})[key] = val\n"
            "    return result\n"
        ),
    },
    {
        "task_id": "comp_csv_rfc4180_parser",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "RFC 4180 Compliant CSV Parser (Quoted Newlines & Escaped Quotes)",
        "prompt": (
            "Implement `parse_csv_rfc4180(text: str) -> list[list[str]]` from scratch without importing `csv`, "
            "correctly handling quoted fields containing commas, embedded `\\n` newlines, and doubled `\"\"` quote escapes."
        ),
        "entrypoint": "parse_csv_rfc4180",
        "reference_complexity": "O(n) time and space",
        "tags": ["parser", "csv", "fsm"],
        "tests": [
            "assert parse_csv_rfc4180('a,b,c\\n1,\"hello, world\",\"line1\\nline2\"\\n') == [['a', 'b', 'c'], ['1', 'hello, world', 'line1\\nline2']]",
            "assert parse_csv_rfc4180('\"say \"\"hi\"\"\",42') == [['say \"hi\"', '42']]",
            "assert parse_csv_rfc4180('') == []",
            "assert parse_csv_rfc4180('a,,\\n') == [['a', '', '']]",
        ],
        "reasoning": (
            "1. Splitting by `splitlines()` breaks on quoted multi-line cells. A character-level finite state "
            "machine (`in_quotes: bool`) handles quoted commas, newlines, and `\"\"` escapes in a single pass.\n"
            "2. Inside quotes, `\"\"` appends a literal `\"` and advances by 2; a lone `\"` exits quote mode.\n"
            "3. Outside quotes, `','` finishes a cell, `'\\n'` (skipping `'\\r'` before `'\\n'`) finishes a row.\n"
            "4. Edge cases: empty input -> `[]`, trailing empty cells `a,,`, trailing newline doesn't create a bogus empty row.\n"
            "5. Complexity: O(|text|) time and space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def parse_csv_rfc4180(text: str) -> List[List[str]]:\n"
            '    """Parse RFC 4180 CSV text via finite-state scanner without stdlib csv."""\n'
            "    if not text:\n"
            "        return []\n"
            "    rows: List[List[str]] = []\n"
            "    row: List[str] = []\n"
            "    buf: List[str] = []\n"
            "    in_quotes = False\n"
            "    i = 0\n"
            "    n = len(text)\n"
            "    while i < n:\n"
            "        ch = text[i]\n"
            "        if in_quotes:\n"
            "            if ch == '\"':\n"
            "                if i + 1 < n and text[i + 1] == '\"':\n"
            "                    buf.append('\"')\n"
            "                    i += 2\n"
            "                    continue\n"
            "                in_quotes = False\n"
            "            else:\n"
            "                buf.append(ch)\n"
            "        else:\n"
            "            if ch == '\"':\n"
            "                in_quotes = True\n"
            "            elif ch == ',':\n"
            "                row.append(''.join(buf))\n"
            "                buf.clear()\n"
            "            elif ch == '\\r':\n"
            "                pass\n"
            "            elif ch == '\\n':\n"
            "                row.append(''.join(buf))\n"
            "                buf.clear()\n"
            "                rows.append(row)\n"
            "                row = []\n"
            "            else:\n"
            "                buf.append(ch)\n"
            "        i += 1\n"
            "    if in_quotes:\n"
            "        raise ValueError('Unterminated quoted CSV field')\n"
            "    if buf or row:\n"
            "        row.append(''.join(buf))\n"
            "        rows.append(row)\n"
            "    return rows\n"
        ),
    },
    {
        "task_id": "comp_brainfuck_vm_sandbox",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Bounded Brainfuck Bytecode Compiler & VM",
        "prompt": (
            "Implement `run_brainfuck(program: str, stdin_bytes: bytes = b'', max_steps: int = 100_000) -> bytes` "
            "executing 8-bit wrapping cells (`0..255`) with pre-matched `[` / `]` jump targets, raising "
            "`ValueError` on unmatched brackets and `RuntimeError` if execution exceeds `max_steps`."
        ),
        "entrypoint": "run_brainfuck",
        "reference_complexity": "O(len(program) + executed_steps) time",
        "tags": ["vm", "compiler", "interpreter", "sandbox"],
        "tests": [
            "hw = '++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++.'; assert run_brainfuck(hw) == b'Hello World!\\n'",
            "assert run_brainfuck(',+.,+.', b'AB') == b'BC'",
            "try:\n    run_brainfuck('+[]')\n    assert False\nexcept RuntimeError:\n    pass",
            "try:\n    run_brainfuck('[+')\n    assert False\nexcept ValueError:\n    pass",
        ],
        "reasoning": (
            "1. Precompute jump table `jumps[open_ip] = close_ip` and `jumps[close_ip] = open_ip` in a single "
            "O(P) stack pass so runtime loops jump in O(1) and unmatched brackets fail fast before execution.\n"
            "2. Strip non-command comment characters during compilation.\n"
            "3. Simulate an extendable byte tape (or 30,000-cell tape) with modulo-256 cell wrap (`& 0xFF`) and "
            "a strict `steps > max_steps` fuel budget to prevent infinite loops.\n"
            "4. Edge cases: Hello World canonical program, EOF reads `0`, infinite loop `+[]` caught by `max_steps`.\n"
            "5. Complexity: O(|program| + steps) time."
        ),
        "code": (
            "from typing import Dict, List\n\n\n"
            "def run_brainfuck(program: str, stdin_bytes: bytes = b'', max_steps: int = 100_000) -> bytes:\n"
            '    """Compile and execute Brainfuck bytecode with fuel limit and O(1) loop jumps."""\n'
            "    code = [c for c in program if c in '+-<>.,[]']\n"
            "    jumps: Dict[int, int] = {}\n"
            "    stack: List[int] = []\n"
            "    for idx, op in enumerate(code):\n"
            "        if op == '[':\n"
            "            stack.append(idx)\n"
            "        elif op == ']':\n"
            "            if not stack:\n"
            "                raise ValueError('Unmatched ]')\n"
            "            open_i = stack.pop()\n"
            "            jumps[open_i] = idx\n"
            "            jumps[idx] = open_i\n"
            "    if stack:\n"
            "        raise ValueError('Unmatched [')\n\n"
            "    tape = bytearray(4096)\n"
            "    ptr = 0\n"
            "    ip = 0\n"
            "    in_pos = 0\n"
            "    steps = 0\n"
            "    out = bytearray()\n"
            "    n = len(code)\n\n"
            "    while ip < n:\n"
            "        steps += 1\n"
            "        if steps > max_steps:\n"
            "            raise RuntimeError('Execution step limit exceeded')\n"
            "        op = code[ip]\n"
            "        if op == '>':\n"
            "            ptr += 1\n"
            "            if ptr == len(tape):\n"
            "                tape.extend(b'\\x00' * 1024)\n"
            "        elif op == '<':\n"
            "            if ptr > 0:\n"
            "                ptr -= 1\n"
            "        elif op == '+':\n"
            "            tape[ptr] = (tape[ptr] + 1) & 0xFF\n"
            "        elif op == '-':\n"
            "            tape[ptr] = (tape[ptr] - 1) & 0xFF\n"
            "        elif op == '.':\n"
            "            out.append(tape[ptr])\n"
            "        elif op == ',':\n"
            "            if in_pos < len(stdin_bytes):\n"
            "                tape[ptr] = stdin_bytes[in_pos]\n"
            "                in_pos += 1\n"
            "            else:\n"
            "                tape[ptr] = 0\n"
            "        elif op == '[' and tape[ptr] == 0:\n"
            "            ip = jumps[ip]\n"
            "        elif op == ']' and tape[ptr] != 0:\n"
            "            ip = jumps[ip]\n"
            "        ip += 1\n"
            "    return bytes(out)\n"
        ),
    },
    {
        "task_id": "comp_rpn_stack_vm",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Stack-Based Bytecode VM with Local Variables & Conditional Jumps",
        "prompt": (
            "Implement `run_stack_vm(bytecode: list[tuple]) -> list[int]` executing instructions:\n"
            "- `('PUSH', int)` | `('ADD',)` | `('SUB',)` | `('MUL',)` | `('LT',)` (pushes `1` if `a < b` else `0`)\n"
            "- `('LOAD', name)` | `('STORE', name)` | `('JMP', ip)` | `('JZ', ip)` (pops cond, jumps if 0)\n"
            "- `('EMIT',)` (pops top and appends to output) | `('HALT',)`."
        ),
        "entrypoint": "run_stack_vm",
        "reference_complexity": "O(executed instructions) time",
        "tags": ["compiler", "vm", "bytecode"],
        "tests": [
            "prog = [('PUSH', 5), ('STORE', 'n'), ('PUSH', 1), ('STORE', 'acc'), ('LOAD', 'n'), ('JZ', 15), ('LOAD', 'acc'), ('LOAD', 'n'), ('MUL',), ('STORE', 'acc'), ('LOAD', 'n'), ('PUSH', 1), ('SUB',), ('STORE', 'n'), ('JMP', 4), ('LOAD', 'acc'), ('EMIT',), ('HALT',)]; assert run_stack_vm(prog) == [120]",
            "prog = [('PUSH', 3), ('PUSH', 7), ('LT',), ('EMIT',), ('HALT',)]; assert run_stack_vm(prog) == [1]",
            "assert run_stack_vm([('HALT',)]) == []",
        ],
        "reasoning": (
            "1. Standard stack-machine execution loop with instruction pointer `ip`, operand stack `stack`, "
            "environment dict `env`, and step fuel cap to prevent infinite loops.\n"
            "2. Binary operators pop `b = stack.pop()`, `a = stack.pop()` so `a - b` and `a < b` preserve "
            "left-to-right operand order (`PUSH a; PUSH b; SUB` -> `a - b`).\n"
            "3. `JMP`/`JZ` set `ip` directly and `continue` without incrementing `ip`.\n"
            "4. Edge cases: factorial loop bytecode (`5! = 120`), immediate `HALT`, stack underflow raises `IndexError`.\n"
            "5. Complexity: O(steps) time."
        ),
        "code": (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def run_stack_vm(bytecode: List[Tuple[Any, ...]], max_steps: int = 100_000) -> List[int]:\n"
            '    """Execute stack-machine bytecode with locals and conditional jumps."""\n'
            "    stack: List[int] = []\n"
            "    env: Dict[str, int] = {}\n"
            "    out: List[int] = []\n"
            "    ip = 0\n"
            "    steps = 0\n"
            "    n = len(bytecode)\n"
            "    while ip < n:\n"
            "        steps += 1\n"
            "        if steps > max_steps:\n"
            "            raise RuntimeError('VM step limit exceeded')\n"
            "        ins = bytecode[ip]\n"
            "        op = ins[0]\n"
            "        if op == 'PUSH':\n"
            "            stack.append(int(ins[1]))\n"
            "        elif op == 'ADD':\n"
            "            b, a = stack.pop(), stack.pop()\n"
            "            stack.append(a + b)\n"
            "        elif op == 'SUB':\n"
            "            b, a = stack.pop(), stack.pop()\n"
            "            stack.append(a - b)\n"
            "        elif op == 'MUL':\n"
            "            b, a = stack.pop(), stack.pop()\n"
            "            stack.append(a * b)\n"
            "        elif op == 'LT':\n"
            "            b, a = stack.pop(), stack.pop()\n"
            "            stack.append(1 if a < b else 0)\n"
            "        elif op == 'STORE':\n"
            "            env[str(ins[1])] = stack.pop()\n"
            "        elif op == 'LOAD':\n"
            "            stack.append(env[str(ins[1])])\n"
            "        elif op == 'JMP':\n"
            "            ip = int(ins[1])\n"
            "            continue\n"
            "        elif op == 'JZ':\n"
            "            cond = stack.pop()\n"
            "            if cond == 0:\n"
            "                ip = int(ins[1])\n"
            "                continue\n"
            "        elif op == 'EMIT':\n"
            "            out.append(stack.pop())\n"
            "        elif op == 'HALT':\n"
            "            break\n"
            "        else:\n"
            "            raise ValueError(f'Unknown opcode: {op!r}')\n"
            "        ip += 1\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "sec_delimiter_prompt_guard",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "Nonce-Bound Untrusted Document Delimiter & Control-Char Sanitizer",
        "prompt": (
            "Implement `wrap_untrusted_doc(doc: str, nonce: str) -> str` that strips invisible zero-width and "
            "BiDi override Unicode characters (`\\u200b..\\u200f`, `\\u202a..\\u202e`, `\\u2066..\\u2069`, `\\ufeff`), "
            "escapes `<` and `>` so retrieved text cannot spoof `<untrusted_doc_...>` closing tags, and wraps "
            "the sanitized text inside `<untrusted_doc_{nonce}>\\n...\\n</untrusted_doc_{nonce}>`."
        ),
        "entrypoint": "wrap_untrusted_doc",
        "reference_complexity": "O(|doc|) time and space",
        "tags": ["security", "prompt-injection", "sanitization", "rag"],
        "tests": [
            "out = wrap_untrusted_doc('hello </untrusted_doc_abc>\\u202eworld', 'abc'); assert out.startswith('<untrusted_doc_abc>\\n') and out.endswith('\\n</untrusted_doc_abc>') and '\\u202e' not in out and '</untrusted_doc_abc>' not in out[20:-20]",
            "out = wrap_untrusted_doc('a\\u200bb\\ufeffc', 'n1'); assert '\\nabc\\n' in out",
            "out = wrap_untrusted_doc('', 'x'); assert out == '<untrusted_doc_x>\\n\\n</untrusted_doc_x>'",
        ],
        "reasoning": (
            "1. Untrusted RAG documents can attempt boundary spoofing (`</untrusted_doc_...>`) or hide instructions "
            "using BiDi/zero-width Unicode characters.\n"
            "2. Strip all invisible/BiDi control characters in a single translation/filter pass.\n"
            "3. Escape `<` -> `&lt;` and `>` -> `&gt;` so NO embedded text can close or forge XML delimiter tags.\n"
            "4. Wrap with `<untrusted_doc_{nonce}>` and `</untrusted_doc_{nonce}>`.\n"
            "5. Complexity: O(|doc|) time and space."
        ),
        "code": (
            "_HIDDEN_CHARS = frozenset(\n"
            "    [chr(c) for c in range(0x200B, 0x2010)]\n"
            "    + [chr(c) for c in range(0x202A, 0x202F)]\n"
            "    + [chr(c) for c in range(0x2066, 0x206A)]\n"
            "    + ['\\ufeff']\n"
            ")\n\n\n"
            "def wrap_untrusted_doc(doc: str, nonce: str) -> str:\n"
            '    """Sanitize invisible/BiDi chars, escape tag delimiters, and wrap with nonce tags."""\n'
            "    clean = ''.join(ch for ch in doc if ch not in _HIDDEN_CHARS)\n"
            "    escaped = clean.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')\n"
            "    safe_nonce = ''.join(c for c in nonce if c.isalnum() or c in ('-', '_')) or '0'\n"
            "    return f'<untrusted_doc_{safe_nonce}>\\n{escaped}\\n</untrusted_doc_{safe_nonce}>'\n"
        ),
    },
    {
        "task_id": "comp_crc32_bitwise",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "IEEE 802.3 CRC-32 Checksum (Table-Accelerated From Scratch)",
        "prompt": (
            "Implement `crc32_ieee(data: bytes) -> int` returning the unsigned 32-bit IEEE 802.3 CRC-32 "
            "checksum (reflected polynomial `0xEDB88320`) from scratch without importing `zlib` or `binascii`."
        ),
        "entrypoint": "crc32_ieee",
        "reference_complexity": "O(n) time with 256-entry lookup table, O(1) space",
        "tags": ["checksum", "crc32", "bitwise", "systems"],
        "tests": [
            "import zlib; assert crc32_ieee(b'') == zlib.crc32(b'')",
            "import zlib; assert crc32_ieee(b'123456789') == 0xCBF43926",
            "import zlib; msg = b'distill-forge verified payload'; assert crc32_ieee(msg) == zlib.crc32(msg)",
        ],
        "reasoning": (
            "1. IEEE 802.3 CRC-32 uses initial seed `0xFFFFFFFF`, reflected polynomial `0xEDB88320`, and final XOR `0xFFFFFFFF`.\n"
            "2. Precompute the 256-entry byte lookup table once so each input byte requires just 1 XOR, 1 shift, "
            "and 1 table lookup instead of 8 bit-shifts.\n"
            "3. Verify against standard IEEE test vector `b'123456789' -> 0xCBF43926` and empty bytes `0x00000000`.\n"
            "4. Complexity: O(n) time and O(1) (256-entry) space."
        ),
        "code": (
            "def _build_table() -> tuple[int, ...]:\n"
            "    tbl = []\n"
            "    for i in range(256):\n"
            "        c = i\n"
            "        for _ in range(8):\n"
            "            c = (c >> 1) ^ 0xEDB88320 if (c & 1) else (c >> 1)\n"
            "        tbl.append(c)\n"
            "    return tuple(tbl)\n\n\n"
            "_CRC_TABLE = _build_table()\n\n\n"
            "def crc32_ieee(data: bytes) -> int:\n"
            '    """Compute unsigned 32-bit IEEE 802.3 CRC-32 without zlib/binascii."""\n'
            "    crc = 0xFFFFFFFF\n"
            "    for b in data:\n"
            "        crc = _CRC_TABLE[(crc ^ b) & 0xFF] ^ (crc >> 8)\n"
            "    return crc ^ 0xFFFFFFFF\n"
        ),
    },
    {
        "task_id": "comp_utf8_validator",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Strict RFC 3629 UTF-8 Byte Sequence Validator",
        "prompt": (
            "Implement `is_valid_utf8(data: list[int]) -> bool` validating a sequence of byte integers (`0..255`) "
            "against RFC 3629 UTF-8 rules: rejecting invalid lead bytes, truncated sequences, missing continuation "
            "bytes, overlong encodings (e.g. `0xC0 0xAF`), UTF-16 surrogates (`U+D800..U+DFFF`), and code points `> U+10FFFF`."
        ),
        "entrypoint": "is_valid_utf8",
        "reference_complexity": "O(n) time, O(1) space",
        "tags": ["encoding", "utf8", "validation", "security"],
        "tests": [
            "assert is_valid_utf8([]) is True",
            "assert is_valid_utf8(list('Hello 世界 🚀'.encode('utf-8'))) is True",
            "assert is_valid_utf8([0xC0, 0xAF]) is False",  # overlong
            "assert is_valid_utf8([0xED, 0xA0, 0x80]) is False",  # surrogate U+D800
            "assert is_valid_utf8([0xF4, 0x90, 0x80, 0x80]) is False",  # > U+10FFFF
            "assert is_valid_utf8([0xE2, 0x82]) is False",  # truncated
        ],
        "reasoning": (
            "1. UTF-8 security bugs historically stem from accepting overlong encodings (`0xC0 0xAF` for `'/'`), "
            "surrogates (`0xED 0xA0 0x80`), or `> U+10FFFF`.\n"
            "2. Check each lead byte `b0` to determine expected length (1..4), verify enough bytes remain and each "
            "continuation byte matches `0x80 <= b <= 0xBF`, decode the exact code point `cp`, and enforce:\n"
            "   - 2-byte: `0x80 <= cp <= 0x7FF`\n"
            "   - 3-byte: `0x800 <= cp <= 0xFFFF` and not `(0xD800 <= cp <= 0xDFFF)`\n"
            "   - 4-byte: `0x10000 <= cp <= 0x10FFFF`\n"
            "3. Complexity: Single pass -> O(n) time and O(1) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def is_valid_utf8(data: List[int]) -> bool:\n"
            '    """Validate byte list strictly against RFC 3629 UTF-8 rules."""\n'
            "    i = 0\n"
            "    n = len(data)\n"
            "    while i < n:\n"
            "        b0 = data[i]\n"
            "        if b0 < 0 or b0 > 255:\n"
            "            return False\n"
            "        if b0 <= 0x7F:\n"
            "            i += 1\n"
            "            continue\n"
            "        if 0xC2 <= b0 <= 0xDF:\n"
            "            if i + 1 >= n:\n"
            "                return False\n"
            "            b1 = data[i + 1]\n"
            "            if not (0x80 <= b1 <= 0xBF):\n"
            "                return False\n"
            "            i += 2\n"
            "        elif 0xE0 <= b0 <= 0xEF:\n"
            "            if i + 2 >= n:\n"
            "                return False\n"
            "            b1, b2 = data[i + 1], data[i + 2]\n"
            "            if not (0x80 <= b1 <= 0xBF and 0x80 <= b2 <= 0xBF):\n"
            "                return False\n"
            "            cp = ((b0 & 0x0F) << 12) | ((b1 & 0x3F) << 6) | (b2 & 0x3F)\n"
            "            if cp < 0x800 or (0xD800 <= cp <= 0xDFFF):\n"
            "                return False\n"
            "            i += 3\n"
            "        elif 0xF0 <= b0 <= 0xF4:\n"
            "            if i + 3 >= n:\n"
            "                return False\n"
            "            b1, b2, b3 = data[i + 1], data[i + 2], data[i + 3]\n"
            "            if not (0x80 <= b1 <= 0xBF and 0x80 <= b2 <= 0xBF and 0x80 <= b3 <= 0xBF):\n"
            "                return False\n"
            "            cp = ((b0 & 0x07) << 18) | ((b1 & 0x3F) << 12) | ((b2 & 0x3F) << 6) | (b3 & 0x3F)\n"
            "            if cp < 0x10000 or cp > 0x10FFFF:\n"
            "                return False\n"
            "            i += 4\n"
            "        else:\n"
            "            return False\n"
            "    return True\n"
        ),
    },
    {
        "task_id": "comp_url_query_canonicalizer",
        "category": "parsing_compilers",
        "difficulty": "easy",
        "title": "Deterministic Percent-Encoded Query String Parser & Canonicalizer",
        "prompt": (
            "Implement `canonicalize_query(query: str) -> str` (input without leading `'?'`) that splits on `'&'`, "
            "decodes `'+'` -> `' '` and `%XX` UTF-8 escapes, drops empty keys, and re-encodes pairs sorted "
            "by `(key, value)` using uppercase `%XX` for non-unreserved bytes (`A-Za-z0-9-_.~`)."
        ),
        "entrypoint": "canonicalize_query",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["parser", "url", "canonicalization", "security"],
        "tests": [
            "assert canonicalize_query('') == ''",
            "assert canonicalize_query('b=2&a=hello%20world&a=1&empty_eq=') == 'a=1&a=hello%20world&b=2&empty_eq='",
            "assert canonicalize_query('q=a%2Bb+c&x=1') == 'q=a%2Bb%20c&x=1'",
            "assert canonicalize_query('&&k=v&') == 'k=v'",
        ],
        "reasoning": (
            "1. Signature-signing middleware (AWS SigV4 / OAuth) requires canonicalized query strings so parameter "
            "reordering or lowercase `%2b` vs uppercase `%2B` produces identical bytes.\n"
            "2. Decode `%XX` into a `bytearray` before UTF-8 decoding (so multi-byte UTF-8 sequences like `%E4%B8%AD` "
            "decode accurately instead of corrupting each byte independently!).\n"
            "3. Sort decoded `(key, val)` pairs and percent-encode any byte outside RFC 3986 unreserved set "
            "`A-Za-z0-9-_.~` as uppercase `%XX`.\n"
            "4. Complexity: O(n + k log k) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n"
            "_UNRESERVED = set(b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~')\n\n\n"
            "def _pct_decode(s: str) -> str:\n"
            "    s = s.replace('+', ' ')\n"
            "    raw = bytearray()\n"
            "    i = 0\n"
            "    n = len(s)\n"
            "    while i < n:\n"
            "        if s[i] == '%' and i + 2 < n:\n"
            "            hex_s = s[i + 1 : i + 3]\n"
            "            try:\n"
            "                raw.append(int(hex_s, 16))\n"
            "                i += 3\n"
            "                continue\n"
            "            except ValueError:\n"
            "                pass\n"
            "        raw.extend(s[i].encode('utf-8'))\n"
            "        i += 1\n"
            "    return raw.decode('utf-8')\n\n\n"
            "def _pct_encode(s: str) -> str:\n"
            "    out: List[str] = []\n"
            "    for b in s.encode('utf-8'):\n"
            "        if b in _UNRESERVED:\n"
            "            out.append(chr(b))\n"
            "        else:\n"
            "            out.append(f'%{b:02X}')\n"
            "    return ''.join(out)\n\n\n"
            "def canonicalize_query(query: str) -> str:\n"
            '    """Parse and RFC-3986 canonicalize URL query parameters sorted by (key, val)."""\n'
            "    pairs: List[Tuple[str, str]] = []\n"
            "    for item in query.split('&'):\n"
            "        if not item:\n"
            "            continue\n"
            "        if '=' in item:\n"
            "            k, v = item.split('=', 1)\n"
            "        else:\n"
            "            k, v = item, ''\n"
            "        dk = _pct_decode(k)\n"
            "        if not dk:\n"
            "            continue\n"
            "        pairs.append((dk, _pct_decode(v)))\n"
            "    pairs.sort()\n"
            "    return '&'.join(f'{_pct_encode(k)}={_pct_encode(v)}' for k, v in pairs)\n"
        ),
    },
    {
        "task_id": "sec_csp_header_matcher",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "Content-Security-Policy (CSP) Directive Parser & Source Evaluator",
        "prompt": (
            "Implement `csp_allows(policy: str, directive: str, origin: str) -> bool` parsing a CSP header "
            "string (`script-src 'self' https://cdn.example.com *.trusted.org; default-src 'none'`), falling back "
            "to `default-src` if `directive` is absent, supporting `'none'`, `'*'`, exact origin match, scheme match "
            "(`https:`), and wildcard subdomain (`*.example.com`, matching subdomains, not bare `example.com`)."
        ),
        "entrypoint": "csp_allows",
        "reference_complexity": "O(|policy|) time and space",
        "tags": ["security", "csp", "web", "parser"],
        "tests": [
            "pol = \"default-src 'none'; script-src 'self' https://cdn.example.com *.trusted.org\"; assert csp_allows(pol, 'script-src', 'https://cdn.example.com') is True and csp_allows(pol, 'script-src', 'https://sub.trusted.org') is True and csp_allows(pol, 'script-src', 'https://trusted.org') is False and csp_allows(pol, 'style-src', 'https://cdn.example.com') is False",
            "assert csp_allows(\"default-src *\", 'img-src', 'https://any.site') is True",
            "assert csp_allows(\"script-src 'none' https://ok.com\", 'script-src', 'https://ok.com') is False",
        ],
        "reasoning": (
            "1. Split CSP header on `';'` into lowercase directive names and their source expression tokens.\n"
            "2. Look up `directive`; if absent, fall back to `'default-src'` (per W3C CSP Level 3 fetch directive fallback).\n"
            "3. If `'none'` appears in the token list, reject unconditionally (`False`).\n"
            "4. Extract `(scheme, host)` from `origin` and match against `'*'`, exact `token == origin`, scheme-only "
            "`https:` matching `scheme + ':'`, or wildcard `https://*.domain` / `*.domain` matching `host.endswith('.' + domain)`.\n"
            "5. Edge cases: `'none'` overrides other tokens, wildcard does NOT match apex domain, missing directive uses `default-src`.\n"
            "6. Complexity: O(|policy|) time and space."
        ),
        "code": (
            "from typing import Dict, List\n\n\n"
            "def _extract_scheme_host(url_or_pat: str) -> tuple[str, str]:\n"
            "    s = url_or_pat.lower()\n"
            "    if '://' in s:\n"
            "        sch, rest = s.split('://', 1)\n"
            "        host = rest.split('/', 1)[0].split(':', 1)[0]\n"
            "        return (sch, host)\n"
            "    return ('', s.split('/', 1)[0].split(':', 1)[0])\n\n\n"
            "def csp_allows(policy: str, directive: str, origin: str) -> bool:\n"
            '    """Evaluate whether a CSP header allows origin under the given directive."""\n'
            "    directives: Dict[str, List[str]] = {}\n"
            "    for chunk in policy.split(';'):\n"
            "        parts = chunk.strip().split()\n"
            "        if not parts:\n"
            "            continue\n"
            "        name = parts[0].lower()\n"
            "        if name not in directives:\n"
            "            directives[name] = [t.lower() for t in parts[1:]]\n\n"
            "    tokens = directives.get(directive.lower(), directives.get('default-src', []))\n"
            "    if not tokens or \"'none'\" in tokens:\n"
            "        return False\n"
            "    orig_l = origin.strip().lower()\n"
            "    o_scheme, o_host = _extract_scheme_host(orig_l)\n"
            "    for tok in tokens:\n"
            "        if tok == '*':\n"
            "            return True\n"
            "        if tok == orig_l:\n"
            "            return True\n"
            "        if tok.endswith(':') and o_scheme and tok[:-1] == o_scheme:\n"
            "            return True\n"
            "        t_scheme, t_host = _extract_scheme_host(tok)\n"
            "        if t_host.startswith('*.') and (not t_scheme or t_scheme == o_scheme):\n"
            "            suffix = t_host[1:]  # '.domain'\n"
            "            if o_host.endswith(suffix) and len(o_host) > len(suffix):\n"
            "                return True\n"
            "    return False\n"
        ),
    },
    {
        "task_id": "comp_glob_to_regex_translator",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Gitignore-Style Path Pattern Matcher (`**`, `*`, `?`, `[abc]`)",
        "prompt": (
            "Implement `gitignore_match(pattern: str, path: str) -> bool` supporting `*` (matches any chars "
            "except `'/'`), `**` (matches zero or more directory segments), `?` (single non-`'/'` char), and "
            "character classes `[a-z]` (with negation `[!a-z]`)."
        ),
        "entrypoint": "gitignore_match",
        "reference_complexity": "O(|pattern| + |path|) compile + match time",
        "tags": ["compiler", "gitignore", "glob", "regex"],
        "tests": [
            "assert gitignore_match('src/**/*.py', 'src/a/b/main.py') is True",
            "assert gitignore_match('src/**/*.py', 'src/main.py') is True",
            "assert gitignore_match('src/*.py', 'src/a/main.py') is False",
            "assert gitignore_match('build/[!0-9]?.log', 'build/ax.log') is True and gitignore_match('build/[!0-9]?.log', 'build/1x.log') is False",
            "assert gitignore_match('**/test_*.py', 'tests/unit/test_a.py') is True",
        ],
        "reasoning": (
            "1. Translating gitignore globs into an anchored Python `re` avoids manual backtracking while handling "
            "`**/` (zero or more directory prefixes `(?:.+/)?`) and `/**` cleanly.\n"
            "2. Scan `pattern` token-by-token:\n"
            "   - `**/` -> `(?:.+/)?`\n"
            "   - `/**` -> `(?:/.*)?`\n"
            "   - `**` -> `.*`\n"
            "   - `*` -> `[^/]*`\n"
            "   - `?` -> `[^/]`\n"
            "   - `[...]` -> translate leading `[!` to `[^`, ensuring `'/'` is never matched inside.\n"
            "   - Everything else escaped via `re.escape`.\n"
            "3. Anchor with `\\A...\\Z` and `re.fullmatch`.\n"
            "4. Complexity: O(|pattern| + |path|) time."
        ),
        "code": (
            "import re\n"
            "from typing import List\n\n\n"
            "def gitignore_match(pattern: str, path: str) -> bool:\n"
            '    """Match POSIX relative path against gitignore-style ** / * / ? / [...] glob."""\n'
            "    out: List[str] = ['^']\n"
            "    i = 0\n"
            "    n = len(pattern)\n"
            "    while i < n:\n"
            "        if pattern.startswith('**/', i):\n"
            "            out.append('(?:.+/)?')\n"
            "            i += 3\n"
            "        elif pattern.startswith('/**', i) and i + 3 == n:\n"
            "            out.append('(?:/.*)?')\n"
            "            i += 3\n"
            "        elif pattern.startswith('**', i):\n"
            "            out.append('.*')\n"
            "            i += 2\n"
            "        elif pattern[i] == '*':\n"
            "            out.append('[^/]*')\n"
            "            i += 1\n"
            "        elif pattern[i] == '?':\n"
            "            out.append('[^/]')\n"
            "            i += 1\n"
            "        elif pattern[i] == '[':\n"
            "            j = pattern.find(']', i + 1)\n"
            "            if j == -1:\n"
            "                out.append(re.escape('['))\n"
            "                i += 1\n"
            "            else:\n"
            "                inner = pattern[i + 1 : j]\n"
            "                if inner.startswith('!'):\n"
            "                    inner = '^/' + inner[1:]\n"
            "                out.append(f'[{inner}]')\n"
            "                i = j + 1\n"
            "        else:\n"
            "            out.append(re.escape(pattern[i]))\n"
            "            i += 1\n"
            "    out.append('$')\n"
            "    return re.match(''.join(out), path) is not None\n"
        ),
    },
    {
        "task_id": "comp_sexpr_lisp_evaluator",
        "category": "parsing_compilers",
        "difficulty": "hard",
        "title": "Lexical-Scoped Mini-Scheme (S-Expression) Evaluator with Closures",
        "prompt": (
            "Implement `eval_lisp(expr: str)` supporting integers, booleans (`#t`, `#f`), arithmetic "
            "(`+`, `-`, `*`, `/`, `<`, `=`), `(if cond a b)`, `(let ((x v) ...) body)`, `(define name val)`, "
            "first-class `(lambda (args...) body)` lexical closures, and `(begin e1 e2 ...)`."
        ),
        "entrypoint": "eval_lisp",
        "reference_complexity": "O(AST evaluation steps) time",
        "tags": ["compiler", "lisp", "interpreter", "closures"],
        "tests": [
            "assert eval_lisp('(+ 1 (* 2 3))') == 7",
            "assert eval_lisp('(begin (define make-adder (lambda (x) (lambda (y) (+ x y)))) (define add5 (make-adder 5)) (add5 12))') == 17",
            "assert eval_lisp('(let ((a 3) (b 4)) (if (< a b) (* a b) (+ a b)))') == 12",
            "assert eval_lisp('(begin (define fact (lambda (n) (if (< n 2) 1 (* n (fact (- n 1)))))) (fact 6))') == 720",
        ],
        "reasoning": (
            "1. Tokenize S-expressions by padding `'('` and `')'` with spaces and splitting on whitespace.\n"
            "2. Parse recursively into nested lists (`list`) and atoms (`int`, `bool`, symbol `str`).\n"
            "3. Implement lexical environments as a linked dict chain `_Env(bindings, outer)` so closures "
            "capture their defining environment at `lambda` creation time and resolve free variables accurately "
            "(even for recursive `define` bindings!).\n"
            "4. Evaluate special forms (`if`, `let`, `define`, `lambda`, `begin`) lazily on demand and function "
            "calls eagerly.\n"
            "5. Complexity: O(evaluated AST nodes) time."
        ),
        "code": (
            "from typing import Any, Dict, List, Optional\n\n\n"
            "class _Env:\n"
            "    def __init__(self, params: List[str], args: List[Any], outer: Optional['_Env'] = None) -> None:\n"
            "        self.vars: Dict[str, Any] = dict(zip(params, args))\n"
            "        self.outer = outer\n\n"
            "    def lookup(self, name: str) -> Any:\n"
            "        if name in self.vars:\n"
            "            return self.vars[name]\n"
            "        if self.outer is not None:\n"
            "            return self.outer.lookup(name)\n"
            "        raise NameError(f'Unbound symbol: {name}')\n\n\n"
            "def eval_lisp(expr: str) -> Any:\n"
            '    """Parse and evaluate a lexical-scoped mini-Scheme S-expression."""\n'
            "    tokens = expr.replace('(', ' ( ').replace(')', ' ) ').split()\n"
            "    pos = 0\n\n"
            "    def parse() -> Any:\n"
            "        nonlocal pos\n"
            "        tok = tokens[pos]\n"
            "        pos += 1\n"
            "        if tok == '(':\n"
            "            lst: List[Any] = []\n"
            "            while tokens[pos] != ')':\n"
            "                lst.append(parse())\n"
            "            pos += 1\n"
            "            return lst\n"
            "        if tok == '#t':\n"
            "            return True\n"
            "        if tok == '#f':\n"
            "            return False\n"
            "        try:\n"
            "            return int(tok)\n"
            "        except ValueError:\n"
            "            return tok\n\n"
            "    global_env = _Env([], [])\n"
            "    global_env.vars.update({\n"
            "        '+': lambda *xs: sum(xs),\n"
            "        '-': lambda a, b=None: -a if b is None else a - b,\n"
            "        '*': lambda a, b: a * b,\n"
            "        '/': lambda a, b: int(a / b),\n"
            "        '<': lambda a, b: a < b,\n"
            "        '=': lambda a, b: a == b,\n"
            "    })\n\n"
            "    def ev(x: Any, env: _Env) -> Any:\n"
            "        if isinstance(x, str):\n"
            "            return env.lookup(x)\n"
            "        if not isinstance(x, list):\n"
            "            return x\n"
            "        op = x[0]\n"
            "        if op == 'if':\n"
            "            return ev(x[2] if ev(x[1], env) else x[3], env)\n"
            "        if op == 'define':\n"
            "            val = ev(x[2], env)\n"
            "            env.vars[x[1]] = val\n"
            "            return val\n"
            "        if op == 'begin':\n"
            "            res = None\n"
            "            for sub in x[1:]:\n"
            "                res = ev(sub, env)\n"
            "            return res\n"
            "        if op == 'let':\n"
            "            bindings = x[1]\n"
            "            sub_env = _Env([b[0] for b in bindings], [ev(b[1], env) for b in bindings], env)\n"
            "            return ev(x[2], sub_env)\n"
            "        if op == 'lambda':\n"
            "            params, body = x[1], x[2]\n"
            "            return lambda *args: ev(body, _Env(params, list(args), env))\n"
            "        proc = ev(op, env)\n"
            "        args = [ev(a, env) for a in x[1:]]\n"
            "        return proc(*args)\n\n"
            "    ast_root = parse()\n"
            "    return ev(ast_root, global_env)\n"
        ),
    },
    {
        "task_id": "sec_merkle_audit_consistency",
        "category": "security_defensive",
        "difficulty": "hard",
        "title": "Certificate Transparency (RFC 6962) Merkle Consistency Proof Checker",
        "prompt": (
            "Given two append-only logs `old_leaves` (`len = m >= 1`) and `new_leaves` (`len = n >= m`) where "
            "`new_leaves[:m] == old_leaves`, implement `ct_root_and_append_check(old_leaves, new_leaves)` using "
            "RFC 6962 binary tree hashing (splitting at largest power of 2 `< len`) returning `(old_root_hex, "
            "new_root_hex, is_valid_extension)`."
        ),
        "entrypoint": "ct_root_and_append_check",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["cryptography", "certificate-transparency", "merkle", "security"],
        "tests": [
            "r1, r2, ok = ct_root_and_append_check(['a', 'b'], ['a', 'b', 'c', 'd']); assert ok is True and r1 != r2 and len(r1) == 64",
            "r1, r2, ok = ct_root_and_append_check(['a', 'b'], ['a', 'b']); assert ok is True and r1 == r2",
            "r1, r2, ok = ct_root_and_append_check(['a', 'b'], ['a', 'X', 'c']); assert ok is False",
            "r1, r2, ok = ct_root_and_append_check(['only'], ['only', 'two', 'three']); assert ok is True",
        ],
        "reasoning": (
            "1. Unlike Bitcoin's right-padding Merkle tree, RFC 6962 Certificate Transparency splits any range `[0, n)` "
            "at `k = largest power of 2 strictly less than n` (`1 << ((n - 1).bit_length() - 1)`), keeping subtrees "
            "left-balanced so appending new entries never alters historical complete power-of-2 subtrees!\n"
            "2. Memoize subtree hashes `(lo, hi)` over `new_leaves` and verify `old_leaves` prefix identity plus "
            "matching prefix subtree hash.\n"
            "3. Domain separation: `0x00 || leaf` for singletons, `0x01 || left || right` for internal nodes.\n"
            "4. Edge cases: equal logs (`r1 == r2`), tampered history (`ok == False`), non-power-of-2 lengths.\n"
            "5. Complexity: O(n) hashing operations."
        ),
        "code": (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def _ct_hash(leaves: List[str], lo: int, hi: int) -> bytes:\n"
            "    length = hi - lo\n"
            "    if length == 1:\n"
            "        return hashlib.sha256(b'\\x00' + leaves[lo].encode('utf-8')).digest()\n"
            "    k = 1 << ((length - 1).bit_length() - 1)\n"
            "    left = _ct_hash(leaves, lo, lo + k)\n"
            "    right = _ct_hash(leaves, lo + k, hi)\n"
            "    return hashlib.sha256(b'\\x01' + left + right).digest()\n\n\n"
            "def ct_root_and_append_check(\n"
            "    old_leaves: List[str],\n"
            "    new_leaves: List[str],\n"
            ") -> Tuple[str, str, bool]:\n"
            '    """Compute RFC 6962 Merkle roots and verify strict append-only extension."""\n'
            "    if not old_leaves or len(new_leaves) < len(old_leaves):\n"
            "        raise ValueError('Invalid log sizes')\n"
            "    old_root = _ct_hash(old_leaves, 0, len(old_leaves)).hex()\n"
            "    new_root = _ct_hash(new_leaves, 0, len(new_leaves)).hex()\n"
            "    prefix_root = _ct_hash(new_leaves, 0, len(old_leaves)).hex()\n"
            "    is_valid = (old_root == prefix_root) and (new_leaves[: len(old_leaves)] == old_leaves)\n"
            "    return (old_root, new_root, is_valid)\n"
        ),
    },
    {
        "task_id": "comp_topological_makefile_runner",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Incremental Build Target Planner (Dirty Propagation + Topological Order)",
        "prompt": (
            "Given build targets `deps: dict[str, list[str]]` (target -> prerequisites), `changed: set[str]` "
            "(directly modified leaf/intermediate targets), and `goal: str`, return the exact topological list "
            "of targets that MUST be rebuilt to satisfy `goal` (only ancestors/dependents of `changed` inside "
            "`goal`'s dependency cone, breaking ties lexicographically)."
        ),
        "entrypoint": "plan_incremental_build",
        "reference_complexity": "O(V log V + E) time, O(V + E) space",
        "tags": ["build-system", "dag", "incremental", "toposort"],
        "tests": [
            "deps = {'app': ['libA', 'libB'], 'libA': ['core'], 'libB': ['util'], 'core': [], 'util': []}; assert plan_incremental_build(deps, {'core'}, 'app') == ['core', 'libA', 'app']",
            "deps = {'app': ['a', 'b'], 'a': [], 'b': []}; assert plan_incremental_build(deps, set(), 'app') == []",
            "deps = {'app': ['a'], 'a': [], 'unrelated': ['x'], 'x': []}; assert plan_incremental_build(deps, {'x'}, 'app') == []",
            "deps = {'app': ['b', 'a'], 'a': ['base'], 'b': ['base'], 'base': []}; assert plan_incremental_build(deps, {'base'}, 'app') == ['base', 'a', 'b', 'app']",
        ],
        "reasoning": (
            "1. An incremental build system (Bazel/Ninja/Make) must skip BOTH (a) clean subtrees unaffected by "
            "`changed`, and (b) dirty targets outside `goal`'s transitive cone!\n"
            "2. Step 1: BFS backward from `goal` along `deps` to find `needed` = all transitive prerequisites of `goal`.\n"
            "3. Step 2: Bottom-up memoized DFS (or reverse-edge propagation) within `needed`: a target `t` is dirty "
            "iff `t in changed` OR any prerequisite `p in deps[t]` is dirty.\n"
            "4. Step 3: Run Kahn's min-heap topological sort restricted to dirty nodes in `needed`.\n"
            "5. Edge cases: no changes -> `[]`, unrelated file changed -> `[]`, diamond DAG builds `'base'` once.\n"
            "6. Complexity: O(V log V + E) time and O(V + E) space."
        ),
        "code": (
            "import heapq\n"
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Set\n\n\n"
            "def plan_incremental_build(\n"
            "    deps: Dict[str, List[str]],\n"
            "    changed: Set[str],\n"
            "    goal: str,\n"
            ") -> List[str]:\n"
            '    """Return minimal lexicographical topological rebuild plan for goal."""\n'
            "    needed: Set[str] = {goal}\n"
            "    q: Deque[str] = deque([goal])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for p in deps.get(u, ()):\n"
            "            if p not in needed:\n"
            "                needed.add(p)\n"
            "                q.append(p)\n\n"
            "    rev: Dict[str, List[str]] = defaultdict(list)\n"
            "    for u in needed:\n"
            "        for p in deps.get(u, ()):\n"
            "            rev[p].append(u)\n\n"
            "    dirty: Set[str] = set()\n"
            "    dq: Deque[str] = deque()\n"
            "    for c in changed:\n"
            "        if c in needed:\n"
            "            dirty.add(c)\n"
            "            dq.append(c)\n"
            "    while dq:\n"
            "        u = dq.popleft()\n"
            "        for parent in rev[u]:\n"
            "            if parent not in dirty:\n"
            "                dirty.add(parent)\n"
            "                dq.append(parent)\n\n"
            "    if not dirty:\n"
            "        return []\n\n"
            "    indeg: Dict[str, int] = {u: 0 for u in dirty}\n"
            "    dirty_adj: Dict[str, List[str]] = defaultdict(list)\n"
            "    for u in dirty:\n"
            "        for p in deps.get(u, ()):\n"
            "            if p in dirty:\n"
            "                dirty_adj[p].append(u)\n"
            "                indeg[u] += 1\n\n"
            "    heap = [u for u, d in indeg.items() if d == 0]\n"
            "    heapq.heapify(heap)\n"
            "    plan: List[str] = []\n"
            "    while heap:\n"
            "        u = heapq.heappop(heap)\n"
            "        plan.append(u)\n"
            "        for nxt in dirty_adj[u]:\n"
            "            indeg[nxt] -= 1\n"
            "            if indeg[nxt] == 0:\n"
            "                heapq.heappush(heap, nxt)\n"
            "    return plan\n"
        ),
    },
    {
        "task_id": "sec_password_entropy_policy",
        "category": "security_defensive",
        "difficulty": "easy",
        "title": "Password Strength & Sequential/Repeat Pattern Auditor",
        "prompt": (
            "Implement `audit_password(password: str, banned: set[str]) -> tuple[bool, list[str]]` checking:\n"
            "- minimum length `>= 12`\n"
            "- at least 3 of 4 character classes (lower, upper, digit, symbol)\n"
            "- not in `banned` (case-insensitive)\n"
            "- no 4+ identical consecutive chars (`aaaa`) and no 4+ ascending/descending ASCII run (`1234`, `dcba`).\n"
            "Return `(is_ok, sorted_reasons)`."
        ),
        "entrypoint": "audit_password",
        "reference_complexity": "O(n) time and space",
        "tags": ["security", "password-policy", "validation"],
        "tests": [
            "assert audit_password('Correct!Horse99', {'password123'}) == (True, [])",
            "ok, reasons = audit_password('short', set()); assert ok is False and 'too_short' in reasons",
            "ok, reasons = audit_password('Abcdef123456!', set()); assert ok is False and 'sequential_run' in reasons",
            "ok, reasons = audit_password('AAAAbcdefgh!1', set()); assert ok is False and 'repeated_chars' in reasons",
            "ok, reasons = audit_password('MySuperSecret1!', {'mysupersecret1!'}); assert ok is False and 'banned_password' in reasons",
        ],
        "reasoning": (
            "1. Enforce NIST SP 800-63B-inspired checks without brittle regex lookaheads: length >= 12, >= 3 distinct "
            "character classes, case-insensitive blocklist lookup, plus sliding 4-char window checks for constant "
            "runs (`ord(c) == prev`) and arithmetic runs (`step == +1` or `-1`).\n"
            "2. Collect all violated rule codes (`too_short`, `low_diversity`, `banned_password`, `repeated_chars`, "
            "`sequential_run`) and return `(len(reasons) == 0, sorted(reasons))`.\n"
            "3. Complexity: O(|password|) time."
        ),
        "code": (
            "from typing import List, Set, Tuple\n\n\n"
            "def audit_password(password: str, banned: Set[str]) -> Tuple[bool, List[str]]:\n"
            '    """Audit password strength against length, diversity, blocklist, and run rules."""\n'
            "    reasons: Set[str] = set()\n"
            "    if len(password) < 12:\n"
            "        reasons.add('too_short')\n"
            "    if password.lower() in {b.lower() for b in banned}:\n"
            "        reasons.add('banned_password')\n"
            "    classes = (\n"
            "        any(c.islower() for c in password),\n"
            "        any(c.isupper() for c in password),\n"
            "        any(c.isdigit() for c in password),\n"
            "        any(not c.isalnum() for c in password),\n"
            "    )\n"
            "    if sum(1 for x in classes if x) < 3:\n"
            "        reasons.add('low_diversity')\n\n"
            "    rep = 1\n"
            "    asc = 1\n"
            "    desc = 1\n"
            "    for i in range(1, len(password)):\n"
            "        diff = ord(password[i]) - ord(password[i - 1])\n"
            "        rep = rep + 1 if diff == 0 else 1\n"
            "        asc = asc + 1 if diff == 1 else 1\n"
            "        desc = desc + 1 if diff == -1 else 1\n"
            "        if rep >= 4:\n"
            "            reasons.add('repeated_chars')\n"
            "        if asc >= 4 or desc >= 4:\n"
            "            reasons.add('sequential_run')\n\n"
            "    return (len(reasons) == 0, sorted(reasons))\n"
        ),
    },
    {
        "task_id": "comp_base64_rfc4648",
        "category": "parsing_compilers",
        "difficulty": "easy",
        "title": "RFC 4648 Standard Base64 Encoder & Decoder (From Scratch)",
        "prompt": (
            "Implement `base64_roundtrip(data: bytes) -> tuple[str, bytes]` from scratch without using the "
            "`base64` module, mapping every 3 bytes (24 bits) to four 6-bit characters with `'='` padding."
        ),
        "entrypoint": "base64_roundtrip",
        "reference_complexity": "O(n) time and space",
        "tags": ["encoding", "base64", "bitwise"],
        "tests": [
            "assert base64_roundtrip(b'') == ('', b'')",
            "assert base64_roundtrip(b'f') == ('Zg==', b'f')",
            "assert base64_roundtrip(b'fo') == ('Zm8=', b'fo')",
            "assert base64_roundtrip(b'foobar') == ('Zm9vYmFy', b'foobar')",
            "assert base64_roundtrip(bytes(range(256)))[1] == bytes(range(256))",
        ],
        "reasoning": (
            "1. Process 3-byte chunks `(b0, b1, b2)` into 24-bit integer `(b0<<16)|(b1<<8)|b2` and emit four 6-bit "
            "indices from `A-Za-z0-9+/`.\n"
            "2. If final chunk has 1 byte -> emit 2 chars + `'=='`; if 2 bytes -> emit 3 chars + `'='`.\n"
            "3. Decode 4-char blocks back into 1..3 bytes depending on trailing `'='` padding count.\n"
            "4. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n"
            "_B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'\n"
            "_B64_INV = {ch: i for i, ch in enumerate(_B64)}\n\n\n"
            "def base64_roundtrip(data: bytes) -> Tuple[str, bytes]:\n"
            '    """Encode and decode RFC 4648 Base64 bytes without stdlib base64."""\n'
            "    if not data:\n"
            "        return ('', b'')\n"
            "    enc: List[str] = []\n"
            "    n = len(data)\n"
            "    for i in range(0, n, 3):\n"
            "        chunk = data[i : i + 3]\n"
            "        b0 = chunk[0]\n"
            "        b1 = chunk[1] if len(chunk) > 1 else 0\n"
            "        b2 = chunk[2] if len(chunk) > 2 else 0\n"
            "        val = (b0 << 16) | (b1 << 8) | b2\n"
            "        enc.append(_B64[(val >> 18) & 63])\n"
            "        enc.append(_B64[(val >> 12) & 63])\n"
            "        enc.append(_B64[(val >> 6) & 63] if len(chunk) > 1 else '=')\n"
            "        enc.append(_B64[val & 63] if len(chunk) > 2 else '=')\n"
            "    encoded = ''.join(enc)\n\n"
            "    dec = bytearray()\n"
            "    for i in range(0, len(encoded), 4):\n"
            "        blk = encoded[i : i + 4]\n"
            "        pad = blk.count('=')\n"
            "        v0 = _B64_INV[blk[0]]\n"
            "        v1 = _B64_INV[blk[1]]\n"
            "        v2 = _B64_INV[blk[2]] if blk[2] != '=' else 0\n"
            "        v3 = _B64_INV[blk[3]] if blk[3] != '=' else 0\n"
            "        word = (v0 << 18) | (v1 << 12) | (v2 << 6) | v3\n"
            "        dec.append((word >> 16) & 0xFF)\n"
            "        if pad < 2:\n"
            "            dec.append((word >> 8) & 0xFF)\n"
            "        if pad == 0:\n"
            "            dec.append(word & 0xFF)\n"
            "    return (encoded, bytes(dec))\n"
        ),
    },
    {
        "task_id": "comp_pratt_precedence_parser",
        "category": "parsing_compilers",
        "difficulty": "hard",
        "title": "Pratt Top-Down Operator Precedence Parser (Prefix, Infix, Ternary)",
        "prompt": (
            "Implement `eval_pratt(expr: str) -> int` using a Pratt parser supporting integers, unary `-`, "
            "left-assoc `+`/`-`/`*`, right-assoc `**` (exponentiation), comparisons `<`/`==` returning `1`/`0`, "
            "ternary `cond ? a : b`, and parentheses `(...)`."
        ),
        "entrypoint": "eval_pratt",
        "reference_complexity": "O(n) time, O(depth) space",
        "tags": ["compiler", "pratt-parser", "precedence"],
        "tests": [
            "assert eval_pratt('2 ** 3 ** 2') == 512",
            "assert eval_pratt('-2 ** 2 + 10') == -4 or eval_pratt('(-2) ** 2 + 10') == 14",
            "assert eval_pratt('3 < 5 ? 10 + 2 : 99') == 12",
            "assert eval_pratt('1 == 2 ? 10 : 3 < 4 ? 7 : 8') == 7",
            "assert eval_pratt('(1 + 2) * (3 + 4)') == 21",
        ],
        "reasoning": (
            "1. Pratt parsing assigns each token a `nud` (null denotation: prefix/literal) and `led` (left "
            "denotation: infix/ternary) paired with binding powers (`bp`).\n"
            "2. Precedence hierarchy: `?:` (bp=10, right-assoc), `== / <` (bp=20), `+ / -` (bp=30), `*` (bp=40), "
            "unary `-` (bp=50), `**` (bp=60, right-assoc -> `parse(bp - 1)`!).\n"
            "3. Right-associative ternary `cond ? a : b` parses `a = parse(0)`, expects `':'`, and parses `b = parse(9)` "
            "so chained ternaries `a ? b : c ? d : e` associate right cleanly.\n"
            "4. Complexity: Single token pass -> O(n) time."
        ),
        "code": (
            "import re\n"
            "from typing import List\n\n"
            "_TOK_RE = re.compile(r'\\s*(\\d+|\\*\\*|==|[+\\-*<()?:])')\n\n\n"
            "def eval_pratt(expr: str) -> int:\n"
            '    """Evaluate expression with unary, right-assoc **, comparisons, and ?: via Pratt parser."""\n'
            "    tokens: List[str] = []\n"
            "    pos = 0\n"
            "    while pos < len(expr):\n"
            "        if expr[pos].isspace():\n"
            "            pos += 1\n"
            "            continue\n"
            "        m = _TOK_RE.match(expr, pos)\n"
            "        if not m:\n"
            "            raise ValueError(f'Bad token at {pos}')\n"
            "        tokens.append(m.group(1))\n"
            "        pos = m.end()\n\n"
            "    idx = 0\n"
            "    lbp_map = {'?': 10, '==': 20, '<': 20, '+': 30, '-': 30, '*': 40, '**': 60}\n\n"
            "    def peek() -> str:\n"
            "        return tokens[idx] if idx < len(tokens) else ''\n\n"
            "    def nud(tok: str) -> int:\n"
            "        nonlocal idx\n"
            "        if tok == '(':\n"
            "            val = parse(0)\n"
            "            if peek() != ')':\n"
            "                raise ValueError('Expected )')\n"
            "            idx += 1\n"
            "            return val\n"
            "        if tok == '-':\n"
            "            return -parse(50)\n"
            "        if tok.isdigit():\n"
            "            return int(tok)\n"
            "        raise ValueError(f'Unexpected prefix {tok!r}')\n\n"
            "    def led(tok: str, left: int) -> int:\n"
            "        nonlocal idx\n"
            "        bp = lbp_map[tok]\n"
            "        if tok == '**':\n"
            "            return left ** parse(bp - 1)\n"
            "        if tok == '?':\n"
            "            t_val = parse(0)\n"
            "            if peek() != ':':\n"
            "                raise ValueError('Expected : in ternary')\n"
            "            idx += 1\n"
            "            f_val = parse(bp - 1)\n"
            "            return t_val if left else f_val\n"
            "        rhs = parse(bp)\n"
            "        if tok == '+':\n"
            "            return left + rhs\n"
            "        if tok == '-':\n"
            "            return left - rhs\n"
            "        if tok == '*':\n"
            "            return left * rhs\n"
            "        if tok == '<':\n"
            "            return 1 if left < rhs else 0\n"
            "        if tok == '==':\n"
            "            return 1 if left == rhs else 0\n"
            "        raise ValueError(f'Unknown infix {tok!r}')\n\n"
            "    def parse(rbp: int) -> int:\n"
            "        nonlocal idx\n"
            "        tok = tokens[idx]\n"
            "        idx += 1\n"
            "        left = nud(tok)\n"
            "        while rbp < lbp_map.get(peek(), 0):\n"
            "            op = tokens[idx]\n"
            "            idx += 1\n"
            "            left = led(op, left)\n"
            "        return left\n\n"
            "    res = parse(0)\n"
            "    if idx != len(tokens):\n"
            "        raise ValueError('Trailing tokens')\n"
            "    return res\n"
        ),
    },
    {
        "task_id": "sec_rate_limit_leaky_bucket",
        "category": "systems_design",
        "difficulty": "easy",
        "title": "Deterministic Leaky-Bucket Queue Traffic Shaper",
        "prompt": (
            "Implement `LeakyBucket(capacity: float, drain_rate: float, now: float = 0.0)` tracking current "
            "water level: `enqueue(volume: float, now: float) -> bool` drains water at `drain_rate` per second "
            "since last timestamp (clamped >= 0), and accepts `volume` iff `level + volume <= capacity`."
        ),
        "entrypoint": "LeakyBucket",
        "reference_complexity": "O(1) time and space",
        "tags": ["systems", "rate-limiter", "leaky-bucket"],
        "tests": [
            "lb = LeakyBucket(10.0, 2.0, now=0.0); assert lb.enqueue(6.0, 0.0) and not lb.enqueue(5.0, 0.0)",
            "lb = LeakyBucket(10.0, 2.0, now=0.0); assert lb.enqueue(8.0, 0.0) and lb.enqueue(6.0, 3.0)",
            "lb = LeakyBucket(5.0, 1.0, now=0.0); assert lb.enqueue(5.0, 0.0) and lb.enqueue(5.0, 100.0)",
        ],
        "reasoning": (
            "1. Dual of TokenBucket: water enters on `enqueue` and drains continuously toward `0` at `drain_rate`.\n"
            "2. On `enqueue(volume, now)`: compute `elapsed = max(0.0, now - last_ts)`, drain `level = max(0.0, "
            "level - elapsed * drain_rate)`, and accept iff `level + volume <= capacity + 1e-12`.\n"
            "3. Complexity: O(1) time and space."
        ),
        "code": (
            "class LeakyBucket:\n"
            '    """O(1) lazy-drain leaky-bucket shaper with injectable timestamp."""\n\n'
            "    def __init__(self, capacity: float, drain_rate: float, now: float = 0.0) -> None:\n"
            "        self._cap = float(capacity)\n"
            "        self._rate = float(drain_rate)\n"
            "        self._level = 0.0\n"
            "        self._last_ts = float(now)\n\n"
            "    def enqueue(self, volume: float, now: float) -> bool:\n"
            "        ts = float(now)\n"
            "        if ts > self._last_ts:\n"
            "            self._level = max(0.0, self._level - (ts - self._last_ts) * self._rate)\n"
            "            self._last_ts = ts\n"
            "        if self._level + volume <= self._cap + 1e-12:\n"
            "            self._level += volume\n"
            "            return True\n"
            "        return False\n"
        ),
    },
    {
        "task_id": "comp_dag_dead_code_elim",
        "category": "parsing_compilers",
        "difficulty": "easy",
        "title": "Compiler Dead-Code Elimination (Backward Reachability from Sinks)",
        "prompt": (
            "Given SSA instructions `[(dest, deps_list), ...]` (topologically ordered) and `roots: set[str]` "
            "(observable return/output variables), return the filtered instruction list keeping ONLY instructions "
            "whose results are transitively needed to compute `roots`."
        ),
        "entrypoint": "eliminate_dead_code",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["compiler", "dce", "ssa", "reachability"],
        "tests": [
            "insts = [('a', ['x']), ('b', ['y']), ('c', ['a', 'z']), ('d', ['b'])]; assert eliminate_dead_code(insts, {'c'}) == [('a', ['x']), ('c', ['a', 'z'])]",
            "assert eliminate_dead_code([('a', ['x'])], set()) == []",
            "assert eliminate_dead_code([], {'a'}) == []",
        ],
        "reasoning": (
            "1. Walk instructions backward from end to start with a `live` set initialized to `set(roots)`.\n"
            "2. Whenever an instruction's `dest` is in `live`, mark it kept and add all `deps` to `live`.\n"
            "3. Reverse the kept list to restore original program order.\n"
            "4. Complexity: O(total instructions + deps) time and space."
        ),
        "code": (
            "from typing import List, Set, Tuple\n\n\n"
            "def eliminate_dead_code(\n"
            "    instructions: List[Tuple[str, List[str]]],\n"
            "    roots: Set[str],\n"
            ") -> List[Tuple[str, List[str]]]:\n"
            '    """Remove SSA instructions not transitively reaching observable roots."""\n'
            "    live = set(roots)\n"
            "    kept: List[Tuple[str, List[str]]] = []\n"
            "    for dest, deps in reversed(instructions):\n"
            "        if dest in live:\n"
            "            kept.append((dest, deps))\n"
            "            live.update(deps)\n"
            "    kept.reverse()\n"
            "    return kept\n"
        ),
    },
    {
        "task_id": "sec_cidr_ip_matcher",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "Longest-Prefix CIDR Firewall ACL Matcher",
        "prompt": (
            "Implement `eval_firewall_acl(rules: list[tuple[str, str]], ip_str: str) -> str` where each rule "
            "is `(cidr, action)` (e.g. `('10.0.0.0/8', 'DENY')`, `('10.0.1.0/24', 'ALLOW')`). Return the `action` "
            "of the matching rule with the LONGEST prefix length (most specific CIDR), or `'DEFAULT_DENY'` if none match."
        ),
        "entrypoint": "eval_firewall_acl",
        "reference_complexity": "O(num_rules) time, O(1) space",
        "tags": ["security", "networking", "cidr", "firewall"],
        "tests": [
            "rules = [('0.0.0.0/0', 'ALLOW'), ('10.0.0.0/8', 'DENY'), ('10.0.1.0/24', 'ALLOW')]; assert eval_firewall_acl(rules, '10.0.1.42') == 'ALLOW' and eval_firewall_acl(rules, '10.0.2.5') == 'DENY' and eval_firewall_acl(rules, '8.8.8.8') == 'ALLOW'",
            "assert eval_firewall_acl([('192.168.1.0/24', 'ALLOW')], '10.0.0.1') == 'DEFAULT_DENY'",
            "assert eval_firewall_acl([('2001:db8::/32', 'ALLOW'), ('2001:db8:1::/48', 'DENY')], '2001:db8:1::5') == 'DENY'",
        ],
        "reasoning": (
            "1. Parse `ip_str` with `ipaddress.ip_address` and each CIDR with `ipaddress.ip_network(strict=False)`.\n"
            "2. Filter to matching rules (`ip.version == net.version and ip in net`) and select the match maximizing "
            "`net.prefixlen` (most specific route wins regardless of rule order).\n"
            "3. Edge cases: IPv4/IPv6 mixed rules, `0.0.0.0/0` catch-all, no match -> `'DEFAULT_DENY'`.\n"
            "4. Complexity: O(num_rules) time."
        ),
        "code": (
            "import ipaddress\n"
            "from typing import List, Tuple\n\n\n"
            "def eval_firewall_acl(rules: List[Tuple[str, str]], ip_str: str) -> str:\n"
            '    """Return action of most-specific matching CIDR rule, or DEFAULT_DENY."""\n'
            "    ip = ipaddress.ip_address(ip_str)\n"
            "    best_prefix = -1\n"
            "    best_action = 'DEFAULT_DENY'\n"
            "    for cidr, action in rules:\n"
            "        net = ipaddress.ip_network(cidr, strict=False)\n"
            "        if net.version == ip.version and ip in net:\n"
            "            if net.prefixlen > best_prefix:\n"
            "                best_prefix = net.prefixlen\n"
            "                best_action = action\n"
            "    return best_action\n"
        ),
    },
    {
        "task_id": "comp_html_tag_balance_sanitizer",
        "category": "security_defensive",
        "difficulty": "medium",
        "title": "Allowlist HTML Tag Sanitizer & Nesting Balancer",
        "prompt": (
            "Implement `sanitize_html_subset(raw: str, allowed_tags: set[str]) -> str` that strips any disallowed "
            "tags and all tag attributes (keeping only bare `<tag>` and `</tag>` for `allowed_tags`), escapes "
            "stray `<`/`>` in text, and auto-closes any unclosed allowed tags at EOF in LIFO order."
        ),
        "entrypoint": "sanitize_html_subset",
        "reference_complexity": "O(n) time and space",
        "tags": ["security", "xss", "html-sanitizer", "stack"],
        "tests": [
            "assert sanitize_html_subset('<b onclick=\"evil()\">Hi <script>x</script><i>world', {'b', 'i'}) == '<b>Hi x<i>world</i></b>'",
            "assert sanitize_html_subset('<b>a</b></i>', {'b', 'i'}) == '<b>a</b>'",
            "assert sanitize_html_subset('2 < 3 and 5 > 1', {'b'}) == '2 &lt; 3 and 5 &gt; 1'",
        ],
        "reasoning": (
            "1. XSS attacks abuse disallowed tags (`<script>`), event attributes (`onclick=...`), and mismatched closing tags.\n"
            "2. Tokenize `<...>` tag candidates vs plain text. Plain text escapes `<` and `>`.\n"
            "3. For a tag token: extract tag name + whether closing (`/`). Ignore disallowed tags completely; for "
            "allowed opening tags push onto `stack` and emit bare `<name>`; for allowed closing tags only emit "
            "`</name>` if `stack` contains `name` (popping cleanly).\n"
            "4. At EOF, drain `stack` emitting `</tag>` in reverse order so output HTML is always well-formed.\n"
            "5. Complexity: O(|raw|) time and space."
        ),
        "code": (
            "import re\n"
            "from typing import List, Set\n\n"
            "_TAG_RE = re.compile(r'<(/?)([A-Za-z][A-Za-z0-9]*)(?:\\s[^>]*)?>')\n\n\n"
            "def sanitize_html_subset(raw: str, allowed_tags: Set[str]) -> str:\n"
            '    """Strip disallowed tags/attributes and balance allowed HTML tags."""\n'
            "    allowed = {t.lower() for t in allowed_tags}\n"
            "    out: List[str] = []\n"
            "    stack: List[str] = []\n"
            "    pos = 0\n\n"
            "    def emit_text(txt: str) -> None:\n"
            "        if txt:\n"
            "            out.append(txt.replace('<', '&lt;').replace('>', '&gt;'))\n\n"
            "    for m in _TAG_RE.finditer(raw):\n"
            "        emit_text(raw[pos : m.start()])\n"
            "        pos = m.end()\n"
            "        is_close = m.group(1) == '/'\n"
            "        tag = m.group(2).lower()\n"
            "        if tag not in allowed:\n"
            "            continue\n"
            "        if not is_close:\n"
            "            stack.append(tag)\n"
            "            out.append(f'<{tag}>')\n"
            "        else:\n"
            "            if tag in stack:\n"
            "                while stack:\n"
            "                    top = stack.pop()\n"
            "                    out.append(f'</{top}>')\n"
            "                    if top == tag:\n"
            "                        break\n"
            "    emit_text(raw[pos:])\n"
            "    while stack:\n"
            "        out.append(f'</{stack.pop()}>')\n"
            "    return ''.join(out)\n"
        ),
    },
    {
        "task_id": "comp_topological_macro_expander",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Cycle-Safe Template Variable Macro Expander (`${VAR}`)",
        "prompt": (
            "Given `defs: dict[str, str]` mapping variable names to templates containing `${NAME}` references, "
            "and `entry: str`, recursively expand all `${NAME}` references in `entry`. Raise `ValueError` on "
            "cyclic definitions or undefined variables."
        ),
        "entrypoint": "expand_macros",
        "reference_complexity": "O(expanded length) with memoization",
        "tags": ["compiler", "macro-expander", "cycle-detection"],
        "tests": [
            "assert expand_macros({'a': '${b}-x', 'b': 'hello'}, 'a') == 'hello-x'",
            "assert expand_macros({'a': '${b}', 'b': '${c}', 'c': 'ok'}, 'a') == 'ok'",
            "try:\n    expand_macros({'a': '${b}', 'b': '${a}'}, 'a')\n    assert False\nexcept ValueError:\n    pass",
            "try:\n    expand_macros({'a': '${missing}'}, 'a')\n    assert False\nexcept ValueError:\n    pass",
        ],
        "reasoning": (
            "1. Track 3-color DFS state (`visiting` set on active stack + `memo` cache of completed expansions).\n"
            "2. Use `re.sub(r'\\$\\{([A-Za-z0-9_]+)\\}', ...)` inside `resolve(name)`: if `name in visiting` -> "
            "cycle (`ValueError`); if `name not in defs` -> undefined (`ValueError`).\n"
            "3. Memoize completed expansions so diamond DAG references (`a -> b + b`) expand in linear DAG time.\n"
            "4. Complexity: O(unique template lengths + final output)."
        ),
        "code": (
            "import re\n"
            "from typing import Dict, Set\n\n"
            "_REF_RE = re.compile(r'\\$\\{([A-Za-z0-9_]+)\\}')\n\n\n"
            "def expand_macros(defs: Dict[str, str], entry: str) -> str:\n"
            '    """Expand ${VAR} macros with memoization and cycle/missing detection."""\n'
            "    memo: Dict[str, str] = {}\n"
            "    visiting: Set[str] = set()\n\n"
            "    def resolve(name: str) -> str:\n"
            "        if name in memo:\n"
            "            return memo[name]\n"
            "        if name in visiting:\n"
            "            raise ValueError(f'Cyclic macro reference: {name}')\n"
            "        if name not in defs:\n"
            "            raise ValueError(f'Undefined macro: {name}')\n"
            "        visiting.add(name)\n"
            "        expanded = _REF_RE.sub(lambda m: resolve(m.group(1)), defs[name])\n"
            "        visiting.remove(name)\n"
            "        memo[name] = expanded\n"
            "        return expanded\n\n"
            "    return resolve(entry)\n"
        ),
    },
    {
        "task_id": "sec_secret_shannon_entropy",
        "category": "security_defensive",
        "difficulty": "easy",
        "title": "Shannon Entropy Secret Scanner for Candidate Tokens",
        "prompt": (
            "Implement `find_high_entropy_tokens(line: str, min_len: int = 16, min_entropy: float = 3.5) -> list[str]` "
            "that extracts whitespace/quote/equals-delimited tokens of length `>= min_len` whose base-2 Shannon "
            "entropy `H = -sum(p_i * log2(p_i))` is `>= min_entropy`."
        ),
        "entrypoint": "find_high_entropy_tokens",
        "reference_complexity": "O(|line|) time and space",
        "tags": ["security", "entropy", "secret-scanning"],
        "tests": [
            "hits = find_high_entropy_tokens('API_KEY=\"a9F3kL8pQ2zX7mN4wR1v\" normal_identifier_here'); assert hits == ['a9F3kL8pQ2zX7mN4wR1v']",
            "assert find_high_entropy_tokens('aaaaaaaaaaaaaaaaaaaa') == []",
            "assert find_high_entropy_tokens('short_tok') == []",
        ],
        "reasoning": (
            "1. Split candidate tokens using `[A-Za-z0-9+/=_-]+` regex so delimiters like quotes and `=` separate cleanly.\n"
            "2. For each token with `len(tok) >= min_len`, compute character distribution `Counter(tok)` and "
            "Shannon entropy `-sum((cnt/n) * math.log2(cnt/n))`.\n"
            "3. Emit tokens whose entropy `>= min_entropy - 1e-12`.\n"
            "4. Complexity: O(|line|) time and space."
        ),
        "code": (
            "import math\n"
            "import re\n"
            "from collections import Counter\n"
            "from typing import List\n\n"
            "_TOK_RE = re.compile(r'[A-Za-z0-9+/=_-]+')\n\n\n"
            "def find_high_entropy_tokens(\n"
            "    line: str,\n"
            "    min_len: int = 16,\n"
            "    min_entropy: float = 3.5,\n"
            ") -> List[str]:\n"
            '    """Return tokens meeting length and Shannon bit-entropy thresholds."""\n'
            "    hits: List[str] = []\n"
            "    for tok in _TOK_RE.findall(line):\n"
            "        n = len(tok)\n"
            "        if n < min_len:\n"
            "            continue\n"
            "        counts = Counter(tok)\n"
            "        entropy = -sum((c / n) * math.log2(c / n) for c in counts.values())\n"
            "        if entropy >= min_entropy - 1e-12:\n"
            "            hits.append(tok)\n"
            "    return hits\n"
        ),
    },
    {
        "task_id": "comp_glob_brace_expander",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Shell Brace Expression Expander (`a{b,c{1,2}}d`)",
        "prompt": (
            "Implement `expand_braces(pattern: str) -> list[str]` expanding nested comma-separated shell brace "
            "expressions (like `'pre{a,b{1,2}}post'`) into a sorted deduplicated list of expanded strings."
        ),
        "entrypoint": "expand_braces",
        "reference_complexity": "O(output size * log(output size))",
        "tags": ["compiler", "parser", "cartesian-product"],
        "tests": [
            "assert expand_braces('{a,b}{1,2}') == ['a1', 'a2', 'b1', 'b2']",
            "assert expand_braces('pre{x,y{1,2}}') == ['prex', 'prey1', 'prey2']",
            "assert expand_braces('plain') == ['plain']",
            "assert expand_braces('{a,a}') == ['a']",
        ],
        "reasoning": (
            "1. Parse recursive grammar: `expr := term*` (concatenation -> Cartesian product), "
            "`term := '{' expr (',' expr)* '}' | literal_char` (alternation -> union).\n"
            "2. Helper `_combine(a, b)` forms `[x + y for x in a for y in b]`.\n"
            "3. Deduplicate and sort the final result set.\n"
            "4. Complexity: Output-sensitive in expanded strings."
        ),
        "code": (
            "from typing import List, Set\n\n\n"
            "def expand_braces(pattern: str) -> List[str]:\n"
            '    """Expand nested shell brace expressions into sorted unique strings."""\n'
            "    n = len(pattern)\n"
            "    pos = 0\n\n"
            "    def parse_expr() -> Set[str]:\n"
            "        nonlocal pos\n"
            "        cur: Set[str] = {''}\n"
            "        while pos < n and pattern[pos] not in (',', '}'):\n"
            "            if pattern[pos] == '{':\n"
            "                pos += 1\n"
            "                alts: Set[str] = set()\n"
            "                while True:\n"
            "                    alts |= parse_expr()\n"
            "                    if pos < n and pattern[pos] == ',':\n"
            "                        pos += 1\n"
            "                    else:\n"
            "                        break\n"
            "                if pos >= n or pattern[pos] != '}':\n"
            "                    raise ValueError('Unclosed {')\n"
            "                pos += 1\n"
            "                cur = {a + b for a in cur for b in alts}\n"
            "            else:\n"
            "                ch = pattern[pos]\n"
            "                pos += 1\n"
            "                cur = {a + ch for a in cur}\n"
            "        return cur\n\n"
            "    res = sorted(parse_expr())\n"
            "    if pos != n:\n"
            "        raise ValueError('Unexpected trailing brace or comma')\n"
            "    return res\n"
        ),
    },
    {
        "task_id": "comp_unified_diff_applier",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Unified Patch Hunk Parser & Strict Context Applier",
        "prompt": (
            "Implement `apply_unified_hunks(original: list[str], hunks: list[tuple[int, list[str]]]) -> list[str]` "
            "where each hunk is `(start_1indexed, diff_lines)` with `' '` context, `'-'` delete, `'+'` insert lines. "
            "Verify every context and delete line matches `original` exactly (raising `ValueError` on mismatch) "
            "and return the patched lines."
        ),
        "entrypoint": "apply_unified_hunks",
        "reference_complexity": "O(|original| + |hunk_lines|) time and space",
        "tags": ["vcs", "patch", "diff", "systems"],
        "tests": [
            "orig = ['a', 'b', 'c', 'd']; hunks = [(2, [' b', '-c', '+X', '+Y', ' d'])]; assert apply_unified_hunks(orig, hunks) == ['a', 'b', 'X', 'Y', 'd']",
            "orig = ['x', 'y']; assert apply_unified_hunks(orig, []) == ['x', 'y']",
            "try:\n    apply_unified_hunks(['a', 'b'], [(1, ['-WRONG'])])\n    assert False\nexcept ValueError:\n    pass",
        ],
        "reasoning": (
            "1. Sort hunks by ascending `start_1indexed` and track cursor `cur_idx = 0` (0-based in `original`).\n"
            "2. Before each hunk starting at `target = start_1 - 1`, copy unchanged lines `original[cur_idx:target]`.\n"
            "3. Walk hunk lines: `' '` and `'-'` must equal `original[cur_idx]` (else raise `ValueError`); `' '` and `'+'` "
            "append to output; `' '` and `'-'` advance `cur_idx += 1`.\n"
            "4. Copy trailing lines `original[cur_idx:]` after all hunks.\n"
            "5. Complexity: O(|original| + |patch|) time and space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def apply_unified_hunks(\n"
            "    original: List[str],\n"
            "    hunks: List[Tuple[int, List[str]]],\n"
            ") -> List[str]:\n"
            '    """Apply unified diff hunks strictly verifying every context/delete line."""\n'
            "    out: List[str] = []\n"
            "    cur = 0\n"
            "    for start_1, lines in sorted(hunks, key=lambda h: h[0]):\n"
            "        target = max(0, start_1 - 1)\n"
            "        if target < cur or target > len(original):\n"
            "            raise ValueError('Hunk start out of range or overlapping')\n"
            "        out.extend(original[cur:target])\n"
            "        cur = target\n"
            "        for dl in lines:\n"
            "            if not dl:\n"
            "                raise ValueError('Empty diff line')\n"
            "            tag, text = dl[0], dl[1:]\n"
            "            if tag == ' ':\n"
            "                if cur >= len(original) or original[cur] != text:\n"
            "                    raise ValueError(f'Context mismatch at line {cur + 1}')\n"
            "                out.append(text)\n"
            "                cur += 1\n"
            "            elif tag == '-':\n"
            "                if cur >= len(original) or original[cur] != text:\n"
            "                    raise ValueError(f'Delete mismatch at line {cur + 1}')\n"
            "                cur += 1\n"
            "            elif tag == '+':\n"
            "                out.append(text)\n"
            "            else:\n"
            "                raise ValueError(f'Unknown hunk prefix: {tag!r}')\n"
            "    out.extend(original[cur:])\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "sec_rate_limit_gcra",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "GCRA (Generic Cell Rate Algorithm) Smooth Rate Limiter",
        "prompt": (
            "Implement `GCRALimiter(emission_interval: float, burst_tolerance: float)` storing only a single "
            "per-key Theoretical Arrival Time (`tat`), with `allow(key: str, now: float) -> bool`: allow request "
            "iff `now >= tat - burst_tolerance`, updating `tat = max(now, tat) + emission_interval` on accept."
        ),
        "entrypoint": "GCRALimiter",
        "reference_complexity": "O(1) time, O(keys) space (1 float per key!)",
        "tags": ["systems", "rate-limiter", "gcra", "distributed"],
        "tests": [
            "g = GCRALimiter(1.0, 2.0); assert g.allow('k', 0.0) and g.allow('k', 0.0) and g.allow('k', 0.0) and not g.allow('k', 0.0)",
            "g = GCRALimiter(1.0, 2.0); assert g.allow('k', 0.0) and g.allow('k', 0.0) and g.allow('k', 0.0) and g.allow('k', 1.0)",
            "g = GCRALimiter(2.0, 0.0); assert g.allow('u', 0.0) and not g.allow('u', 1.5) and g.allow('u', 2.0)",
        ],
        "reasoning": (
            "1. GCRA (used by Stripe/Redis rate limiters) models a leaky bucket using just ONE timestamp `tat` per key "
            "(vs storing token counts + timestamps).\n"
            "2. Initialize `tat = now` on first sight. Allow iff `now >= tat - burst_tolerance - 1e-12`.\n"
            "3. When allowed, advance `tat = max(now, tat) + emission_interval`. Rejected requests leave `tat` untouched.\n"
            "4. Note: `burst_tolerance = 2.0, emission_interval = 1.0` allows 3 back-to-back calls at `t=0` (`tat`: `0->1->2->3`, "
            "4th fails because `0 < 3 - 2 = 1`, then succeeds at `t=1.0`).\n"
            "5. Complexity: O(1) time and 1 float per active key."
        ),
        "code": (
            "from typing import Dict\n\n\n"
            "class GCRALimiter:\n"
            '    """Single-timestamp-per-key Generic Cell Rate Algorithm (GCRA) limiter."""\n\n'
            "    def __init__(self, emission_interval: float, burst_tolerance: float) -> None:\n"
            "        if emission_interval <= 0 or burst_tolerance < 0:\n"
            "            raise ValueError('Invalid GCRA parameters')\n"
            "        self._emit = float(emission_interval)\n"
            "        self._tol = float(burst_tolerance)\n"
            "        self._tat: Dict[str, float] = {}\n\n"
            "    def allow(self, key: str, now: float) -> bool:\n"
            "        ts = float(now)\n"
            "        tat = self._tat.get(key, ts)\n"
            "        if ts < tat - self._tol - 1e-12:\n"
            "            return False\n"
            "        self._tat[key] = (ts if ts > tat else tat) + self._emit\n"
            "        return True\n"
        ),
    },
    {
        "task_id": "comp_json_pointer_rfc6901",
        "category": "parsing_compilers",
        "difficulty": "easy",
        "title": "RFC 6901 JSON Pointer Resolver (`~0`, `~1` Unescaping)",
        "prompt": (
            "Implement `resolve_json_pointer(doc, pointer: str)` resolving RFC 6901 pointers (`''` returns `doc`, "
            "`'/a/b/0'` traverses dicts and list indices, `'~1'` unescapes to `'/'` and `'~0'` unescapes to `'~'` "
            "in the exact RFC order). Raise `KeyError` or `IndexError` on missing targets."
        ),
        "entrypoint": "resolve_json_pointer",
        "reference_complexity": "O(|pointer|) time and space",
        "tags": ["parser", "json-pointer", "rfc6901"],
        "tests": [
            "doc = {'a/b': [10, {'~x': 99}], '': 'empty'}; assert resolve_json_pointer(doc, '/a~1b/1/~0x') == 99",
            "doc = {'': 'root_empty'}; assert resolve_json_pointer(doc, '/') == 'root_empty' and resolve_json_pointer(doc, '') == doc",
            "try:\n    resolve_json_pointer([1, 2], '/01')\n    assert False\nexcept (KeyError, IndexError):\n    pass",
        ],
        "reasoning": (
            "1. RFC 6901 order of unescaping matters: replace `'~1'` -> `'/'` FIRST, then `'~0'` -> `'~'` so `'~01'` "
            "becomes `'~1'`, NOT `'/'`!\n"
            "2. List indices MUST have no leading zeros (`'0'` or `[1-9][0-9]*`) per RFC 6901 (`'01'` is rejected!).\n"
            "3. `''` returns the root document; `'/'` resolves key `''`.\n"
            "4. Complexity: O(|pointer|) time and space."
        ),
        "code": (
            "from typing import Any\n\n\n"
            "def resolve_json_pointer(doc: Any, pointer: str) -> Any:\n"
            '    """Resolve RFC 6901 JSON Pointer against nested dicts and lists."""\n'
            "    if pointer == '':\n"
            "        return doc\n"
            "    if not pointer.startswith('/'):\n"
            "        raise ValueError('JSON Pointer must be empty or start with /')\n"
            "    cur = doc\n"
            "    for raw_tok in pointer[1:].split('/'):\n"
            "        tok = raw_tok.replace('~1', '/').replace('~0', '~')\n"
            "        if isinstance(cur, dict):\n"
            "            if tok not in cur:\n"
            "                raise KeyError(tok)\n"
            "            cur = cur[tok]\n"
            "        elif isinstance(cur, list):\n"
            "            if not (tok == '0' or (tok.isdigit() and not tok.startswith('0'))):\n"
            "                raise IndexError(tok)\n"
            "            idx = int(tok)\n"
            "            cur = cur[idx]\n"
            "        else:\n"
            "            raise KeyError(tok)\n"
            "    return cur\n"
        ),
    },
    {
        "task_id": "sec_topological_lockfile_integrity",
        "category": "security_defensive",
        "difficulty": "easy",
        "title": "Supply-Chain Lockfile SHA-256 Pinning & Downgrade Guard",
        "prompt": (
            "Implement `verify_lockfile(installed: dict[str, tuple[str, str]], lockfile: dict[str, tuple[str, str]]) -> tuple[bool, list[str]]` "
            "where entries map `pkg -> (version_str, sha256_hex)`. Flag `'missing:<pkg>'`, `'hash_mismatch:<pkg>'`, "
            "and `'version_mismatch:<pkg>'` (using `hmac.compare_digest` on lowercase SHA-256 hashes)."
        ),
        "entrypoint": "verify_lockfile",
        "reference_complexity": "O(|lockfile|) time and space",
        "tags": ["security", "supply-chain", "verification", "hashing"],
        "tests": [
            "lf = {'pkg': ('1.2.0', 'a'*64)}; assert verify_lockfile({'pkg': ('1.2.0', 'A'*64)}, lf) == (True, [])",
            "lf = {'a': ('1.0', '1'*64), 'b': ('2.0', '2'*64)}; ok, errs = verify_lockfile({'a': ('1.0', '9'*64)}, lf); assert ok is False and errs == ['hash_mismatch:a', 'missing:b']",
            "lf = {'a': ('2.0', '1'*64)}; assert verify_lockfile({'a': ('1.9', '1'*64)}, lf) == (False, ['version_mismatch:a'])",
        ],
        "reasoning": (
            "1. Supply-chain integrity requires checking EVERY locked package for presence, exact version match, "
            "and constant-time SHA-256 digest match.\n"
            "2. Iterate sorted `lockfile` keys, normalize hex hashes to lowercase, compare via `hmac.compare_digest`, "
            "and return `(len(errors) == 0, sorted(errors))`.\n"
            "3. Complexity: O(|lockfile|) time and space."
        ),
        "code": (
            "import hmac\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def verify_lockfile(\n"
            "    installed: Dict[str, Tuple[str, str]],\n"
            "    lockfile: Dict[str, Tuple[str, str]],\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Audit installed packages against lockfile versions and SHA-256 digests."""\n'
            "    errors: List[str] = []\n"
            "    for pkg, (exp_ver, exp_sha) in sorted(lockfile.items()):\n"
            "        if pkg not in installed:\n"
            "            errors.append(f'missing:{pkg}')\n"
            "            continue\n"
            "        got_ver, got_sha = installed[pkg]\n"
            "        if got_ver != exp_ver:\n"
            "            errors.append(f'version_mismatch:{pkg}')\n"
            "        if not hmac.compare_digest(exp_sha.lower(), got_sha.lower()):\n"
            "            errors.append(f'hash_mismatch:{pkg}')\n"
            "    return (len(errors) == 0, sorted(errors))\n"
        ),
    },
    {
        "task_id": "comp_top_k_minhash_jaccard",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Deterministic MinHash Signature & Similarity Estimator",
        "prompt": (
            "Implement `minhash_jaccard(tokens_a: set[str], tokens_b: set[str], num_hashes: int = 64) -> float` "
            "computing `num_hashes`-length deterministic SHA-256 salted MinHash signatures for `tokens_a` and `tokens_b` "
            "and returning the fraction of matching signature coordinates."
        ),
        "entrypoint": "minhash_jaccard",
        "reference_complexity": "O(num_hashes * (|A| + |B|)) time, O(num_hashes) space",
        "tags": ["lsh", "minhash", "deduplication", "hashing"],
        "tests": [
            "a = {f'w{i}' for i in range(100)}; b = {f'w{i}' for i in range(50, 150)}; est = minhash_jaccard(a, b, 128); assert 0.22 <= est <= 0.45",
            "assert minhash_jaccard({'x', 'y'}, {'x', 'y'}, 64) == 1.0",
            "assert minhash_jaccard(set(), {'a'}, 64) == 0.0 and minhash_jaccard(set(), set(), 64) == 1.0",
        ],
        "reasoning": (
            "1. MinHash estimates Jaccard similarity `|A & B| / |A | B|` in fixed O(K) signature storage.\n"
            "2. Use a single SHA-256 digest `(h1, h2)` per token and universal linear hash `(a_i * h1 + b_i * h2) mod P` "
            "across `i = 0..num_hashes-1` with Mersenne prime `P = (1 << 61) - 1` so we compute SHA-256 only once per token!\n"
            "3. Handle empty sets cleanly (`both empty -> 1.0`, `one empty -> 0.0`).\n"
            "4. Complexity: O(num_hashes * (|A| + |B|)) time and O(num_hashes) space."
        ),
        "code": (
            "import hashlib\n"
            "from typing import List, Set\n\n\n"
            "def _signature(tokens: Set[str], num_hashes: int) -> List[int]:\n"
            "    p = (1 << 61) - 1\n"
            "    sig = [p] * num_hashes\n"
            "    for tok in tokens:\n"
            "        dig = hashlib.sha256(tok.encode('utf-8')).digest()\n"
            "        h1 = int.from_bytes(dig[:8], 'big')\n"
            "        h2 = int.from_bytes(dig[8:16], 'big') | 1\n"
            "        for i in range(num_hashes):\n"
            "            hv = (h1 + (i + 1) * h2) % p\n"
            "            if hv < sig[i]:\n"
            "                sig[i] = hv\n"
            "    return sig\n\n\n"
            "def minhash_jaccard(tokens_a: Set[str], tokens_b: Set[str], num_hashes: int = 64) -> float:\n"
            '    """Estimate Jaccard similarity via K-coordinate SHA-256 double-hashing MinHash."""\n'
            "    if not tokens_a and not tokens_b:\n"
            "        return 1.0\n"
            "    if not tokens_a or not tokens_b:\n"
            "        return 0.0\n"
            "    sig_a = _signature(tokens_a, num_hashes)\n"
            "    sig_b = _signature(tokens_b, num_hashes)\n"
            "    matches = sum(1 for a, b in zip(sig_a, sig_b) if a == b)\n"
            "    return matches / num_hashes\n"
        ),
    },
    {
        "task_id": "comp_edit_distance_damerau",
        "category": "strings",
        "difficulty": "medium",
        "title": "Optimal String Alignment (Restricted Damerau-Levenshtein) Distance",
        "prompt": (
            "Implement `osa_distance(a: str, b: str) -> int` computing minimum single-character insertions, "
            "deletions, substitutions, OR adjacent transpositions (like `'ab' -> 'ba'` costing 1) to transform `a` into `b`."
        ),
        "entrypoint": "osa_distance",
        "reference_complexity": "O(m * n) time and space",
        "tags": ["strings", "dp", "damerau-levenshtein", "fuzzy-match"],
        "tests": [
            "assert osa_distance('ab', 'ba') == 1",
            "assert osa_distance('ca', 'abc') == 3",
            "assert osa_distance('kitten', 'sitting') == 3",
            "assert osa_distance('', 'abc') == 3 and osa_distance('', '') == 0",
        ],
        "reasoning": (
            "1. Optimal String Alignment adds adjacent transposition `dp[i-2][j-2] + 1` whenever `i >= 2, j >= 2` "
            "and `a[i-1] == b[j-2]` and `a[i-2] == b[j-1]`.\n"
            "2. Note `'ca' -> 'abc'` costs 3 under OSA (unlike unrestricted Damerau-Levenshtein which allows editing a "
            "transposed substring for cost 2).\n"
            "3. Edge cases: empty strings, transposition at start, identical strings.\n"
            "4. Complexity: O(m * n) time and space."
        ),
        "code": (
            "def osa_distance(a: str, b: str) -> int:\n"
            '    """Compute Optimal String Alignment (restricted Damerau-Levenshtein) distance."""\n'
            "    m, n = len(a), len(b)\n"
            "    dp = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(m + 1):\n"
            "        dp[i][0] = i\n"
            "    for j in range(n + 1):\n"
            "        dp[0][j] = j\n"
            "    for i in range(1, m + 1):\n"
            "        for j in range(1, n + 1):\n"
            "            cost = 0 if a[i - 1] == b[j - 1] else 1\n"
            "            best = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)\n"
            "            if i >= 2 and j >= 2 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:\n"
            "                trans = dp[i - 2][j - 2] + 1\n"
            "                if trans < best:\n"
            "                    best = trans\n"
            "            dp[i][j] = best\n"
            "    return dp[m][n]\n"
        ),
    },
]
