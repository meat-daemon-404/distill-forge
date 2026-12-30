"""Curated Defensive Security & C++20/Rust/Go Executable Systems Patterns seeds (60 problems)."""

from __future__ import annotations

from typing import Any


def _mk_sec_sys(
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


SEC_SYS_PATTERNS_SEEDS: list[dict[str, Any]] = [
    # --- Defensive Security (30) ---
    _mk_sec_sys(
        "sec_ssrf_ip_cidr_blocker",
        "security_defensive",
        "SSRF Defense: Block Private, Loopback, Link-Local, Multicast & CGNAT IPs",
        "Implement `is_safe_public_ip(ip_str: str) -> bool` using Python's `ipaddress.ip_address` that rejects malformed IPs, IPv4-mapped IPv6 private addresses (`::ffff:127.0.0.1`), loopback, private (`10/8`, `172.16/12`, `192.168/16`), link-local (`169.254/16` cloud metadata!), CGNAT (`100.64/10`), multicast, and reserved ranges.",
        "is_safe_public_ip",
        [
            "assert is_safe_public_ip('93.184.216.34') is True",
            "assert is_safe_public_ip('169.254.169.254') is False and is_safe_public_ip('::ffff:127.0.0.1') is False",
            "assert is_safe_public_ip('100.64.0.1') is False and is_safe_public_ip('10.0.0.5') is False",
            "assert is_safe_public_ip('not-an-ip') is False",
        ],
        (
            "1. Unwrap `addr.ipv4_mapped` whenever present (`isinstance(addr, IPv6Address)`) BEFORE checking flags — otherwise attackers bypass naive IPv4 checks using `::ffff:169.254.169.254`!\n"
            "2. Enforce `addr.is_global` AND explicitly reject CGNAT `100.64.0.0/10` (`is_global` in older stdlib versions varies for CGNAT!), loopback, private, link-local, multicast, unspecified, and reserved.\n"
            "3. Catch `ValueError` on malformed inputs returning `False` (fail-closed).\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import ipaddress\n\n\n"
            "def is_safe_public_ip(ip_str: str) -> bool:\n"
            '    """Fail-closed SSRF validator rejecting private, loopback, metadata, CGNAT, and mapped IPs."""\n'
            "    try:\n"
            "        addr = ipaddress.ip_address(ip_str.strip())\n"
            "    except ValueError:\n"
            "        return False\n"
            "    if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:\n"
            "        addr = addr.ipv4_mapped\n"
            "    cgnat = ipaddress.ip_network('100.64.0.0/10')\n"
            "    if isinstance(addr, ipaddress.IPv4Address) and addr in cgnat:\n"
            "        return False\n"
            "    return bool(\n"
            "        addr.is_global\n"
            "        and not addr.is_private\n"
            "        and not addr.is_loopback\n"
            "        and not addr.is_link_local\n"
            "        and not addr.is_multicast\n"
            "        and not addr.is_reserved\n"
            "        and not addr.is_unspecified\n"
            "    )\n"
        ),
    ),
    _mk_sec_sys(
        "sec_path_jail_canonical_guard",
        "security_defensive",
        "Path Traversal Sandbox Guard: Reject Null Bytes, UNC Paths & Escapes Outside Root",
        "Implement `resolve_jailed_path(base_root: str, untrusted_rel: str) -> str | None` purely via string normalization: reject null bytes (`\\x00`), drive letters (`C:`), leading slashes/UNC paths (`//`, `\\\\`), and any normalized segment escaping `base_root`, returning normalized full path `'base_root/...'` or `None`.",
        "resolve_jailed_path",
        [
            "assert resolve_jailed_path('/var/app/uploads', 'sub/../img.png') == '/var/app/uploads/img.png'",
            "assert resolve_jailed_path('/var/app/uploads', '../../etc/passwd') is None",
            "assert resolve_jailed_path('/var/app/uploads', '/etc/passwd') is None",
            "assert resolve_jailed_path('/var/app/uploads', 'a\\x00b.txt') is None",
        ],
        (
            "1. Fail-closed checks BEFORE path joining: reject empty strings, null bytes (`\\x00`), Windows drive prefixes (`:`), and leading slashes (`/` or `\\`) which silently override `base_root` in `os.path.join`!\n"
            "2. Walk segments over `'/'` normalized `untrusted_rel` tracking stack depth: if `'..'` attempts to pop past depth `0`, return `None` immediately!\n"
            "3. Cleanly join surviving relative segments under stripped `base_root`.\n"
            "4. Complexity: O(L) time and O(L) stack space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def resolve_jailed_path(base_root: str, untrusted_rel: str) -> Optional[str]:\n"
            '    """Validate and resolve untrusted relative path strictly inside base_root."""\n'
            "    if not untrusted_rel or '\\x00' in untrusted_rel:\n"
            "        return None\n"
            "    rel = untrusted_rel.replace('\\\\', '/')\n"
            "    if rel.startswith('/') or (len(rel) >= 2 and rel[1] == ':'):\n"
            "        return None\n"
            "    stack: List[str] = []\n"
            "    for seg in rel.split('/'):\n"
            "        if not seg or seg == '.':\n"
            "            continue\n"
            "        if seg == '..':\n"
            "            if not stack:\n"
            "                return None\n"
            "            stack.pop()\n"
            "        else:\n"
            "            stack.append(seg)\n"
            "    if not stack:\n"
            "        return None\n"
            "    root = base_root.replace('\\\\', '/').rstrip('/')\n"
            "    return f\"{root}/{'/'.join(stack)}\"\n"
        ),
    ),
    _mk_sec_sys(
        "sec_csp_header_policy_auditor",
        "security_defensive",
        "Content-Security-Policy (CSP) Security Auditor",
        "Parse a CSP header string `policy: str` into directives and flag high-risk misconfigurations: `'UNSAFE_INLINE_SCRIPT'`, `'UNSAFE_EVAL'`, `'WILDCARD_SOURCE'` (`*`), `'HTTP_DOWNGRADE'` (`http:`), and `'MISSING_DEFAULT_SRC'`. Return sorted violation codes.",
        "audit_csp_policy",
        [
            "assert audit_csp_policy(\"default-src 'self'; script-src 'self' 'unsafe-inline'\") == ['UNSAFE_INLINE_SCRIPT']",
            "assert audit_csp_policy(\"script-src 'unsafe-eval' *; img-src http:\") == ['HTTP_DOWNGRADE', 'MISSING_DEFAULT_SRC', 'UNSAFE_EVAL', 'WILDCARD_SOURCE']",
            "assert audit_csp_policy(\"default-src 'none'; script-src 'self'; style-src 'self'\") == []",
            "assert audit_csp_policy('') == ['MISSING_DEFAULT_SRC']",
        ],
        (
            "1. Split CSP header on `';'`, lowercasing directive names and tokenizing whitespace-separated sources.\n"
            "2. Flag missing `'default-src'`, `'unsafe-eval'` anywhere, `'unsafe-inline'` in `script-src` (or `default-src` fallback), literal `'*'` source, and unencrypted `'http:'` source schemes.\n"
            "3. Deduplicate and sort violation codes deterministically.\n"
            "4. Complexity: O(L log L) time and O(L) space."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def audit_csp_policy(policy: str) -> List[str]:\n"
            '    """Audit Content-Security-Policy header for unsafe-inline, unsafe-eval, *, and http:."""\n'
            "    dirs: Dict[str, List[str]] = {}\n"
            "    for chunk in policy.split(';'):\n"
            "        toks = chunk.strip().split()\n"
            "        if toks:\n"
            "            dirs[toks[0].lower()] = [t.lower() for t in toks[1:]]\n"
            "    issues: Set[str] = set()\n"
            "    if 'default-src' not in dirs:\n"
            "        issues.add('MISSING_DEFAULT_SRC')\n"
            "    for d, srcs in dirs.items():\n"
            "        if \"'unsafe-eval'\" in srcs:\n"
            "            issues.add('UNSAFE_EVAL')\n"
            "        if \"'unsafe-inline'\" in srcs and d in ('script-src', 'default-src'):\n"
            "            issues.add('UNSAFE_INLINE_SCRIPT')\n"
            "        if '*' in srcs:\n"
            "            issues.add('WILDCARD_SOURCE')\n"
            "        if any(s == 'http:' or s.startswith('http://') for s in srcs):\n"
            "            issues.add('HTTP_DOWNGRADE')\n"
            "    return sorted(issues)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_jwt_hs256_strict_verifier",
        "security_defensive",
        "Strict JWT HS256 Verifier (Reject `alg=none`, Key Confusion, Expired Tokens)",
        "Implement `verify_jwt_hs256(token: str, secret: bytes, now_ts: int, expected_aud: str) -> tuple[bool, dict | str]` using `hmac`, `hashlib`, `base64`, and `json`: strictly require 3 dot-separated base64url parts, `header['alg'] == 'HS256'`, constant-time `hmac.compare_digest` signature match, valid `exp > now_ts`, and `aud == expected_aud`.",
        "verify_jwt_hs256",
        [
            "import base64, hmac, hashlib, json\n"
            "def _mk(alg, pl, sec):\n"
            "    b = lambda o: base64.urlsafe_b64encode(json.dumps(o, separators=(',',':')).encode()).rstrip(b'=').decode()\n"
            "    msg = f'{b({\"alg\":alg,\"typ\":\"JWT\"})}.{b(pl)}'\n"
            "    sig = base64.urlsafe_b64encode(hmac.new(sec, msg.encode(), hashlib.sha256).digest()).rstrip(b'=').decode()\n"
            "    return f'{msg}.{sig}'\n"
            "tok = _mk('HS256', {'sub':'u1','aud':'api','exp':200}, b'sec')\n"
            "assert verify_jwt_hs256(tok, b'sec', 100, 'api') == (True, {'sub':'u1','aud':'api','exp':200})",
            "assert verify_jwt_hs256('eyJhbGciOiJub25lIn0.eyJhdWQiOiJhcGkiLCJleHAiOjk5OX0.', b'sec', 1, 'api')[0] is False",
            "assert verify_jwt_hs256('bad.token', b'sec', 1, 'api')[0] is False",
            "import base64, hmac, hashlib, json; b=lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).rstrip(b'=').decode(); msg=f'{b({\"alg\":\"HS256\"})}.{b({\"aud\":\"api\",\"exp\":50})}'; sig=base64.urlsafe_b64encode(hmac.new(b's',msg.encode(),hashlib.sha256).digest()).rstrip(b'=').decode(); assert verify_jwt_hs256(f'{msg}.{sig}', b's', 100, 'api') == (False, 'expired')",
        ],
        (
            "1. CRITICAL JWT vulnerability defense: ALWAYS verify `header.get('alg') == 'HS256'` via an explicit allowlist BEFORE trusting anything — rejecting `'none'` or `'RS256'` algorithm confusion!\n"
            "2. Pad base64url segments cleanly (`'=' * (-len(s) % 4)`), compute HMAC-SHA256 over `f'{h_b64}.{p_b64}'`, and verify with `hmac.compare_digest`.\n"
            "3. Enforce integer `exp > now_ts` and exact `aud == expected_aud`.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import json\n"
            "from typing import Any, Tuple\n\n\n"
            "def verify_jwt_hs256(token: str, secret: bytes, now_ts: int, expected_aud: str) -> Tuple[bool, Any]:\n"
            '    """Strictly verify HS256 JWT signature, algorithm allowlist, exp, and aud claims."""\n'
            "    parts = token.split('.')\n"
            "    if len(parts) != 3:\n"
            "        return (False, 'malformed')\n"
            "    h_b64, p_b64, s_b64 = parts\n"
            "    def b64d(s: str) -> bytes:\n"
            "        return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))\n"
            "    try:\n"
            "        hdr = json.loads(b64d(h_b64).decode('utf-8'))\n"
            "        payload = json.loads(b64d(p_b64).decode('utf-8'))\n"
            "        sig = b64d(s_b64)\n"
            "    except Exception:\n"
            "        return (False, 'decode_error')\n"
            "    if not isinstance(hdr, dict) or hdr.get('alg') != 'HS256':\n"
            "        return (False, 'bad_alg')\n"
            "    expected_sig = hmac.new(secret, f'{h_b64}.{p_b64}'.encode('ascii'), hashlib.sha256).digest()\n"
            "    if not hmac.compare_digest(sig, expected_sig):\n"
            "        return (False, 'bad_sig')\n"
            "    if not isinstance(payload, dict) or not isinstance(payload.get('exp'), int) or payload['exp'] <= now_ts:\n"
            "        return (False, 'expired')\n"
            "    if payload.get('aud') != expected_aud:\n"
            "        return (False, 'bad_aud')\n"
            "    return (True, payload)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_pkce_s256_oauth_verify",
        "security_defensive",
        "OAuth 2.0 PKCE `S256` Code Challenge Generator & Verifier",
        "Implement `verify_pkce_s256(code_verifier: str, code_challenge: str) -> bool`: validate RFC-7636 verifier length (`43 <= len <= 128`) and allowed charset `[A-Za-z0-9._~-]`, compute unpadded base64url SHA-256 of ASCII `code_verifier`, and compare with `hmac.compare_digest`.",
        "verify_pkce_s256",
        [
            "import base64, hashlib; v = 'dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'; ch = base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode(); assert verify_pkce_s256(v, ch) is True",
            "assert verify_pkce_s256('too_short', 'anything') is False",
            "assert verify_pkce_s256('a' * 50, 'wrong_challenge') is False",
            "assert verify_pkce_s256('a' * 42 + '!', 'x') is False",
        ],
        (
            "1. Enforce RFC-7636 syntax invariant: `43 <= len(code_verifier) <= 128` using strictly unreserved characters `[A-Za-z0-9._~-]`.\n"
            "2. Hash ASCII bytes with SHA-256, encode via `base64.urlsafe_b64encode`, and strip trailing `'='` padding.\n"
            "3. Compare derived challenge against stored `code_challenge` using constant-time `hmac.compare_digest`.\n"
            "4. Complexity: O(L) time and O(1) extra space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import re\n\n\n"
            "def verify_pkce_s256(code_verifier: str, code_challenge: str) -> bool:\n"
            '    """Verify OAuth 2.0 RFC-7636 PKCE S256 verifier against stored challenge."""\n'
            "    if not re.fullmatch(r'[A-Za-z0-9._~-]{43,128}', code_verifier):\n"
            "        return False\n"
            "    digest = hashlib.sha256(code_verifier.encode('ascii')).digest()\n"
            "    derived = base64.urlsafe_b64encode(digest).rstrip(b'=').decode('ascii')\n"
            "    return hmac.compare_digest(derived, code_challenge)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_totp_rfc6238_verifier",
        "security_defensive",
        "RFC-6238 TOTP 6-Digit One-Time Password Generator & Skew-Window Verifier",
        "Implement `verify_totp_code(secret_b32: str, code: str, unix_ts: int, step: int = 30, skew: int = 1) -> bool` using `base64.b32decode`, `hmac.new(..., sha1)`, and dynamic truncation across time steps `[t - skew .. t + skew]` with constant-time comparison.",
        "verify_totp_code",
        [
            "import base64, hashlib, hmac, struct\n"
            "sec = base64.b32encode(b'12345678901234567890').decode()\n"
            "assert verify_totp_code(sec, '287082', 59, 30, 0) is True",
            "sec = base64.b32encode(b'12345678901234567890').decode(); assert verify_totp_code(sec, '287082', 70, 30, 1) is True",
            "sec = base64.b32encode(b'12345678901234567890').decode(); assert verify_totp_code(sec, '000000', 59, 30, 1) is False",
            "assert verify_totp_code('INVALID!', '123456', 59) is False",
        ],
        (
            "1. Validate `code` is exact 6 ASCII digits and decode padded Base32 secret safely catching `binascii.Error`/`ValueError`.\n"
            "2. For counter `c` in `range(ctr - skew, ctr + skew + 1)`, compute `HMAC-SHA1(key, struct.pack('>Q', c))`, take dynamic offset `h[19] & 0x0F`, extract 31-bit big-endian integer `(int & 0x7FFFFFFF) % 1_000_000`, and zero-pad to 6 chars.\n"
            "3. Compare every window candidate via `hmac.compare_digest` without early-exiting on first match.\n"
            "4. Complexity: O(skew) time and O(1) space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import struct\n\n\n"
            "def verify_totp_code(\n"
            "    secret_b32: str,\n"
            "    code: str,\n"
            "    unix_ts: int,\n"
            "    step: int = 30,\n"
            "    skew: int = 1,\n"
            ") -> bool:\n"
            '    """Verify 6-digit RFC-6238 TOTP code across +/- skew time steps."""\n'
            "    if len(code) != 6 or not code.isdigit():\n"
            "        return False\n"
            "    try:\n"
            "        norm = secret_b32.strip().upper().replace(' ', '')\n"
            "        norm += '=' * (-len(norm) % 8)\n"
            "        key = base64.b32decode(norm)\n"
            "    except Exception:\n"
            "        return False\n"
            "    ctr = unix_ts // max(1, step)\n"
            "    matched = False\n"
            "    for c in range(max(0, ctr - skew), ctr + skew + 1):\n"
            "        h = hmac.new(key, struct.pack('>Q', c), hashlib.sha1).digest()\n"
            "        off = h[-1] & 0x0F\n"
            "        num = (struct.unpack('>I', h[off:off + 4])[0] & 0x7FFFFFFF) % 1_000_000\n"
            "        if hmac.compare_digest(f'{num:06d}', code):\n"
            "            matched = True\n"
            "    return matched\n"
        ),
    ),
    _mk_sec_sys(
        "sec_pbkdf2_password_hash_verify",
        "security_defensive",
        "PBKDF2-HMAC-SHA256 Password Verifier (`$pbkdf2$iters$salt_hex$dk_hex`)",
        "Implement `verify_pbkdf2_password(password: str, stored_hash: str) -> bool` supporting `'pbkdf2_sha256$<iters>$<salt_hex>$<dk_hex>'`, enforcing `iters >= 100000`, deriving key with `hashlib.pbkdf2_hmac`, and comparing in constant time via `hmac.compare_digest`.",
        "verify_pbkdf2_password",
        [
            "import hashlib; dk = hashlib.pbkdf2_hmac('sha256', b'pw123', bytes.fromhex('00112233'), 100000).hex(); rec = f'pbkdf2_sha256$100000$00112233${dk}'; assert verify_pbkdf2_password('pw123', rec) is True and verify_pbkdf2_password('bad', rec) is False",
            "assert verify_pbkdf2_password('pw', 'pbkdf2_sha256$10$00$00') is False",
            "assert verify_pbkdf2_password('pw', 'malformed') is False",
            "assert verify_pbkdf2_password('', 'pbkdf2_sha256$100000$nothex$00') is False",
        ],
        (
            "1. Reject weak downgrade hashes (`iters < 100_000`) and malformed format records upfront.\n"
            "2. Decode `salt_hex` and expected `dk_hex` safely, derive key via `hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iters)`, and verify via `hmac.compare_digest`.\n"
            "3. Fail closed (`False`) on any decoding error or length mismatch.\n"
            "4. Complexity: O(iters) KDF cost and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def verify_pbkdf2_password(password: str, stored_hash: str) -> bool:\n"
            '    """Verify salted PBKDF2-HMAC-SHA256 hash enforcing minimum work factor."""\n'
            "    parts = stored_hash.split('$')\n"
            "    if len(parts) != 4 or parts[0] != 'pbkdf2_sha256':\n"
            "        return False\n"
            "    try:\n"
            "        iters = int(parts[1])\n"
            "        if iters < 100_000:\n"
            "            return False\n"
            "        salt = bytes.fromhex(parts[2])\n"
            "        expected = bytes.fromhex(parts[3])\n"
            "    except ValueError:\n"
            "        return False\n"
            "    derived = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iters, dklen=len(expected))\n"
            "    return hmac.compare_digest(derived, expected)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_trojan_source_bidi_detector",
        "security_defensive",
        "Trojan-Source Code Security Scanner: Detect Bidirectional Unicode Override Controls",
        "Detect CVE-2021-42574 Trojan Source attacks by scanning source code lines for invisible bidirectional control codepoints (`U+202A..U+202E`, `U+2066..U+2069`, `U+200E`, `U+200F`, `U+061C`) or mixed-script suspicious zero-width joiners (`U+200B..U+200D`, `U+FEFF` mid-file), returning `[(line_no_1based, hex_codepoint)]`.",
        "scan_bidi_trojan_source",
        [
            "assert scan_bidi_trojan_source('is_admin = False  # \\u202e check') == [(1, 'U+202E')]",
            "assert scan_bidi_trojan_source('safe_ascii = 1\\nprint(safe_ascii)') == []",
            "assert scan_bidi_trojan_source('a\\n\\u2066b') == [(2, 'U+2066')]",
            "assert scan_bidi_trojan_source('') == []",
        ],
        (
            "1. Trojan Source attacks embed invisible Unicode bidi overrides (`RLO U+202E`, `LRI U+2066..PDI U+2069`) inside comments/strings so visually rendered code hides malicious logic!\n"
            "2. Define exact frozenset of dangerous bidi and zero-width characters and scan line-by-line emitting `(1based_line, f'U+{ord(ch):04X}')`.\n"
            "3. Handle multi-line source and empty files cleanly.\n"
            "4. Complexity: O(N) character scan time and O(hits) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def scan_bidi_trojan_source(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect dangerous bidirectional and zero-width Unicode controls in source code."""\n'
            "    bad = {\n"
            "        0x061C, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F,\n"
            "        0x202A, 0x202B, 0x202C, 0x202D, 0x202E,\n"
            "        0x2066, 0x2067, 0x2068, 0x2069,\n"
            "    }\n"
            "    hits: List[Tuple[int, str]] = []\n"
            "    for lno, line in enumerate(source.splitlines(), start=1):\n"
            "        for ch in line:\n"
            "            cp = ord(ch)\n"
            "            if cp in bad:\n"
            "                hits.append((lno, f'U+{cp:04X}'))\n"
            "    return hits\n"
        ),
    ),
    _mk_sec_sys(
        "sec_zip_slip_archive_validator",
        "security_defensive",
        "Zip-Slip Archive Validator: Reject Traversal, Symlink & Over-Quota Extraction",
        "Audit archive manifest entries `entries: list[tuple[str, int, bool]]` `(member_path, uncompressed_bytes, is_symlink)` against `max_total_bytes` and `max_files`: reject symlinks, absolute paths, Windows drive paths, `..` escapes, and zip-bombs (`total_bytes > max_total_bytes` or `len > max_files`). Return `(safe, sorted_rejection_reasons)`.",
        "audit_archive_extraction",
        [
            "assert audit_archive_extraction([('src/a.py', 100, False)], 1000, 10) == (True, [])",
            "assert audit_archive_extraction([('../../evil.sh', 10, False), ('link', 0, True)], 1000, 10) == (False, ['SYMLINK:link', 'TRAVERSAL:../../evil.sh'])",
            "assert audit_archive_extraction([('a', 600, False), ('b', 600, False)], 1000, 10) == (False, ['QUOTA_BYTES'])",
            "assert audit_archive_extraction([], 1000, 10) == (True, [])",
        ],
        (
            "1. Validate file-count limit BEFORE unpacking entries, then inspect each member for symlinks (`SYMLINK:<p>`), absolute/drive prefixes or `..` segments (`TRAVERSAL:<p>`), and cumulative byte budget (`QUOTA_BYTES`).\n"
            "2. Checking `uncompressed_bytes` sum prevents 10KB-to-10GB zip-bomb DoS attacks.\n"
            "3. Handle empty archives cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_archive_extraction(\n"
            "    entries: List[Tuple[str, int, bool]],\n"
            "    max_total_bytes: int,\n"
            "    max_files: int,\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Audit archive member entries against Zip-Slip, symlink, and zip-bomb risks."""\n'
            "    errs: List[str] = []\n"
            "    if len(entries) > max_files:\n"
            "        errs.append('QUOTA_FILES')\n"
            "    tot = 0\n"
            "    for path, sz, is_link in entries:\n"
            "        if is_link:\n"
            "            errs.append(f'SYMLINK:{path}')\n"
            "        norm = path.replace('\\\\', '/')\n"
            "        if norm.startswith('/') or re.match(r'^[A-Za-z]:', norm) or '..' in norm.split('/'):\n"
            "            errs.append(f'TRAVERSAL:{path}')\n"
            "        tot += max(0, sz)\n"
            "    if tot > max_total_bytes:\n"
            "        errs.append('QUOTA_BYTES')\n"
            "    errs.sort()\n"
            "    return (len(errs) == 0, errs)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_open_redirect_allowlist_guard",
        "security_defensive",
        "Open-Redirect Guard: Validate Safe Relative Paths or Trusted Exact Hosts",
        "Implement `is_safe_redirect_target(target: str, allowed_hosts: set[str]) -> bool` accepting ONLY single-leading-slash relative paths (`'/dashboard'`, rejecting protocol-relative `'//evil.com'`, `'/\\evil.com'`, and whitespace/control chars) OR `'https://'` URLs whose lowercased hostname matches `allowed_hosts` (excluding userinfo `'@'` tricks like `https://trusted.com@evil.com`).",
        "is_safe_redirect_target",
        [
            "assert is_safe_redirect_target('/settings?tab=1', {'app.dev'}) is True",
            "assert is_safe_redirect_target('//evil.com', {'app.dev'}) is False and is_safe_redirect_target('/\\\\evil.com', {'app.dev'}) is False",
            "assert is_safe_redirect_target('https://app.dev/cb', {'app.dev'}) is True",
            "assert is_safe_redirect_target('https://app.dev@evil.com/cb', {'app.dev'}) is False",
        ],
        (
            "1. Reject empty targets, whitespace/control chars (`\\r`, `\\n`, `\\t`), and backslashes (`'/\\evil.com'`, which browsers normalize to `//evil.com`!).\n"
            "2. Relative redirects MUST start with `'/'` and NOT `'//'` or `'/\\'`; `https://` redirects strip path/query/fragment, reject `'@'` credential authority spoofing, strip optional `:port`, and match `host.lower() in allowed_hosts`.\n"
            "3. Fail closed on `http://`, `javascript:`, and `data:`.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import Set\n\n\n"
            "def is_safe_redirect_target(target: str, allowed_hosts: Set[str]) -> bool:\n"
            '    """Fail-closed open-redirect validator blocking //, /\\\\, @-authority, and foreign hosts."""\n'
            "    if not target or any(ord(c) < 32 for c in target) or '\\\\' in target:\n"
            "        return False\n"
            "    if target.startswith('/'):\n"
            "        return not target.startswith('//')\n"
            "    if not target.lower().startswith('https://'):\n"
            "        return False\n"
            "    rest = target[8:].split('/', 1)[0].split('?', 1)[0].split('#', 1)[0]\n"
            "    if '@' in rest or not rest:\n"
            "        return False\n"
            "    host = rest.split(':', 1)[0].lower()\n"
            "    return host in {h.lower() for h in allowed_hosts}\n"
        ),
    ),
    _mk_sec_sys(
        "sec_rbac_abac_deny_override",
        "security_defensive",
        "RBAC + Explicit-Deny ABAC Policy Evaluator (`Deny > Allow > Default-Deny`)",
        "Given user attributes `user: dict` (`role`, `tenant`), resource attributes `res: dict` (`tenant`, `owner`), and policy rules `[(effect, role, action, same_tenant_req)]` (`effect in ('ALLOW', 'DENY')`, `'*'` matches any role/action), decide `(allowed: bool, reason: str)` enforcing `DENY` overrides `ALLOW`, `same_tenant_req` requires `user['tenant'] == res['tenant']`, and default-deny if zero rules allow.",
        "evaluate_rbac_abac",
        [
            "rules = [('ALLOW','editor','write',True), ('DENY','*','write',False)]; assert evaluate_rbac_abac({'role':'editor','tenant':'t1'}, {'tenant':'t1'}, 'write', rules)[0] is False",
            "rules = [('ALLOW','editor','write',True)]; assert evaluate_rbac_abac({'role':'editor','tenant':'t1'}, {'tenant':'t2'}, 'write', rules)[0] is False",
            "rules = [('ALLOW','editor','write',True)]; assert evaluate_rbac_abac({'role':'editor','tenant':'t1'}, {'tenant':'t1'}, 'write', rules) == (True, 'ALLOW')",
            "assert evaluate_rbac_abac({'role':'guest','tenant':'t1'}, {'tenant':'t1'}, 'read', []) == (False, 'DEFAULT_DENY')",
        ],
        (
            "1. Evaluate every matching rule (`role in ('*', user_role)` and `action in ('*', req_action)` and `(not same_tenant_req or user_tenant == res_tenant)`).\n"
            "2. Explicit `DENY` precedence: ANY matching `DENY` immediately overrides all `ALLOW` grants (`(False, 'EXPLICIT_DENY')`)!\n"
            "3. Otherwise permit iff at least one `ALLOW` matched (`'ALLOW'`), defaulting to `(False, 'DEFAULT_DENY')`.\n"
            "4. Complexity: O(|rules|) time and O(1) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def evaluate_rbac_abac(\n"
            "    user: Dict[str, str],\n"
            "    resource: Dict[str, str],\n"
            "    action: str,\n"
            "    rules: List[Tuple[str, str, str, bool]],\n"
            ") -> Tuple[bool, str]:\n"
            '    """Evaluate RBAC+ABAC rules with explicit-DENY override and default-deny."""\n'
            "    has_allow = False\n"
            "    u_role = user.get('role', '')\n"
            "    same_ten = user.get('tenant') == resource.get('tenant') and bool(user.get('tenant'))\n"
            "    for effect, r_role, r_act, req_ten in rules:\n"
            "        if r_role not in ('*', u_role) or r_act not in ('*', action):\n"
            "            continue\n"
            "        if req_ten and not same_ten:\n"
            "            continue\n"
            "        if effect == 'DENY':\n"
            "            return (False, 'EXPLICIT_DENY')\n"
            "        if effect == 'ALLOW':\n"
            "            has_allow = True\n"
            "    return (True, 'ALLOW') if has_allow else (False, 'DEFAULT_DENY')\n"
        ),
    ),
    _mk_sec_sys(
        "sec_svg_xss_sanitizer",
        "security_defensive",
        "SVG Upload Sanitizer: Strip `<script>`, `<foreignObject>`, `on*` & `javascript:` Hrefs",
        "Sanitize SVG XML strings using `html.parser.HTMLParser`: drop `<script>`, `<foreignObject>`, and `<iframe>` elements (including inner content!), strip any `on*` event handler attribute and any `href`/`xlink:href` containing `javascript:` or `data:text/html`, keeping safe geometry tags (`svg`, `path`, `rect`, `circle`, `g`).",
        "sanitize_svg_markup",
        [
            "s = '<svg><script>alert(1)</script><rect onload=\"x()\" width=\"10\"/></svg>'; out = sanitize_svg_markup(s); assert '<script>' not in out and 'onload' not in out and '<rect' in out",
            "assert '<foreignObject' not in sanitize_svg_markup('<svg><foreignObject><b>xss</b></foreignObject></svg>')",
            "assert 'javascript:' not in sanitize_svg_markup('<svg><a href=\"javascript:evil()\"><circle r=\"5\"/></a></svg>')",
            "assert sanitize_svg_markup('') == ''",
        ],
        (
            "1. Uploaded SVGs execute full JavaScript inside browsers unless sanitized!\n"
            "2. Allowlist SVG structural/shape primitives (`svg`, `g`, `path`, `rect`, `circle`, `line`, `polyline`, `polygon`, `text`, `a`), drop `script`/`foreignObject`/`iframe` subtrees completely, reject any attribute starting with `'on'` (`onload`, `onclick`), and validate `href`/`xlink:href` URLs against `javascript:` or `data:text/html`.\n"
            "3. Handle self-closing tags and empty strings cleanly.\n"
            "4. Complexity: O(N) scan time and O(N) buffer space."
        ),
        (
            "import html\n"
            "from html.parser import HTMLParser\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sanitize_svg_markup(raw_svg: str) -> str:\n"
            '    """Sanitize uploaded SVG markup removing script/foreignObject/on* handlers."""\n'
            "    if not raw_svg:\n"
            "        return ''\n"
            "    safe_tags = {'svg', 'g', 'path', 'rect', 'circle', 'line', 'polyline', 'polygon', 'text', 'a'}\n"
            "    drop_tags = {'script', 'foreignobject', 'iframe'}\n\n"
            "    class _Svg(HTMLParser):\n"
            "        def __init__(self) -> None:\n"
            "            super().__init__(convert_charrefs=True)\n"
            "            self.out: List[str] = []\n"
            "            self.skip = 0\n\n"
            "        def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in drop_tags:\n"
            "                self.skip += 1\n"
            "                return\n"
            "            if self.skip or t not in safe_tags:\n"
            "                return\n"
            "            clean_a: List[str] = []\n"
            "            for k, v in attrs:\n"
            "                kl = k.lower()\n"
            "                if kl.startswith('on') or v is None:\n"
            "                    continue\n"
            "                if kl in ('href', 'xlink:href') and v.strip().lower().startswith(('javascript:', 'data:text/html')):\n"
            "                    continue\n"
            "                clean_a.append(f' {k}=\"{html.escape(v, quote=True)}\"')\n"
            "            self.out.append(f'<{tag}{\"\".join(clean_a)}>')\n\n"
            "        def handle_endtag(self, tag: str) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in drop_tags:\n"
            "                self.skip = max(0, self.skip - 1)\n"
            "                return\n"
            "            if not self.skip and t in safe_tags:\n"
            "                self.out.append(f'</{tag}>')\n\n"
            "        def handle_data(self, data: str) -> None:\n"
            "            if not self.skip:\n"
            "                self.out.append(html.escape(data, quote=False))\n\n"
            "    p = _Svg()\n"
            "    p.feed(raw_svg)\n"
            "    p.close()\n"
            "    return ''.join(p.out)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_webhook_replay_nonce_window",
        "security_defensive",
        "Webhook Anti-Replay Gate: Timestamp Skew Bound + Bounded Nonce Cache",
        "Validate incoming signed webhook deliveries `[(delivery_ts, nonce)]` given `now_ts`, `max_skew_sec`, and previously seen nonces: reject stale/future timestamps (`abs(now_ts - ts) > max_skew_sec`) AND reject replayed `nonce` values seen earlier within the active window. Return `list[bool]`.",
        "verify_webhook_anti_replay",
        [
            "assert verify_webhook_anti_replay([(100,'n1'),(105,'n1'),(200,'n2')], 110, 20) == [True, False, False]",
            "assert verify_webhook_anti_replay([(80,'old')], 110, 20) == [False]",
            "assert verify_webhook_anti_replay([], 100, 10) == []",
            "assert verify_webhook_anti_replay([(100,'a'),(100,'b')], 100, 0) == [True, True]",
        ],
        (
            "1. Anti-replay defense requires BOTH a bounded timestamp freshness window AND a seen-nonce set — timestamp checks alone allow instant replay within `max_skew_sec`, while nonce caches alone require unbounded infinite retention!\n"
            "2. Check `abs(now_ts - ts) <= max_skew_sec` AND `nonce not in seen`, inserting `nonce` into `seen` only on acceptance.\n"
            "3. Handle `max_skew_sec == 0` exact-timestamp match and empty streams cleanly.\n"
            "4. Complexity: O(N) time and O(N) nonce set space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def verify_webhook_anti_replay(\n"
            "    deliveries: List[Tuple[int, str]],\n"
            "    now_ts: int,\n"
            "    max_skew_sec: int,\n"
            ") -> List[bool]:\n"
            '    """Enforce bounded timestamp freshness and nonce replay prevention."""\n'
            "    seen: Set[str] = set()\n"
            "    out: List[bool] = []\n"
            "    for ts, nonce in deliveries:\n"
            "        if abs(now_ts - ts) <= max_skew_sec and nonce and nonce not in seen:\n"
            "            seen.add(nonce)\n"
            "            out.append(True)\n"
            "        else:\n"
            "            out.append(False)\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sec_xml_billion_laughs_guard",
        "security_defensive",
        "XML Entity Bomb & External DOCTYPE (`XXE`) Static Guard",
        "Audit untrusted XML payload `xml_text: str` before parsing: reject `'<!ENTITY'` declarations, `'<!DOCTYPE'` external `SYSTEM`/`PUBLIC` DTDs, and reject payloads exceeding `max_depth` nested tags (preventing stack exhaustion). Return `(is_safe, violation_codes)`.",
        "audit_xml_safety",
        [
            "assert audit_xml_safety('<root><item>ok</item></root>', 5) == (True, [])",
            "assert audit_xml_safety('<!DOCTYPE x SYSTEM \"file:///etc/passwd\"><x/>', 5) == (False, ['FORBIDDEN_DTD'])",
            "assert audit_xml_safety('<!ENTITY lol \"lol\"><r/>', 5) == (False, ['FORBIDDEN_ENTITY'])",
            "assert audit_xml_safety('<a><b><c/></b></a>', 2) == (False, ['DEPTH_EXCEEDED'])",
        ],
        (
            "1. Disabling external entities and inline `<!ENTITY` DTD expansion prevents both SSRF/local-file XXE leaks and Billion-Laughs exponential memory amplification.\n"
            "2. Check case-insensitive `'<!entity'` and `'<!doctype'` patterns, then track open/close/self-closing tag depth across `<tag>` tokens guarding `depth > max_depth`.\n"
            "3. Handle self-closing `<tag/>` tags properly so depth does not accumulate falsely.\n"
            "4. Complexity: O(L) time and O(1) space."
        ),
        (
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_xml_safety(xml_text: str, max_depth: int = 32) -> Tuple[bool, List[str]]:\n"
            '    """Fail-closed static XML check blocking DTD/ENTITY XXE and excessive tag nesting."""\n'
            "    errs: List[str] = []\n"
            "    low = xml_text.lower()\n"
            "    if '<!entity' in low:\n"
            "        errs.append('FORBIDDEN_ENTITY')\n"
            "    if '<!doctype' in low:\n"
            "        errs.append('FORBIDDEN_DTD')\n"
            "    depth = 0\n"
            "    peak = 0\n"
            "    for tag in re.findall(r'<([^!?][^>]*)>', xml_text):\n"
            "        t = tag.strip()\n"
            "        if t.startswith('/'):\n"
            "            depth = max(0, depth - 1)\n"
            "        elif t.endswith('/'):\n"
            "            if depth + 1 > peak:\n"
            "                peak = depth + 1\n"
            "        else:\n"
            "            depth += 1\n"
            "            if depth > peak:\n"
            "                peak = depth\n"
            "    if peak > max_depth:\n"
            "        errs.append('DEPTH_EXCEEDED')\n"
            "    errs.sort()\n"
            "    return (len(errs) == 0, errs)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_cors_origin_validator",
        "security_defensive",
        "CORS Origin Header Validator (Ban Null Origin, Wildcard + Credentials Trap)",
        "Implement `evaluate_cors_headers(origin: str, allow_credentials: bool, allowed_origins: set[str]) -> dict`: reject `origin == 'null'`, never return `Access-Control-Allow-Origin: '*'` alongside `allow_credentials=True`, and reflect exact `origin` ONLY when matched in `allowed_origins` (case-sensitive scheme+host+port).",
        "evaluate_cors_headers",
        [
            "assert evaluate_cors_headers('https://app.io', True, {'https://app.io'}) == {'allowed':True,'acao':'https://app.io','acac':'true'}",
            "assert evaluate_cors_headers('null', True, {'null', 'https://app.io'}) == {'allowed':False,'acao':'','acac':''}",
            "assert evaluate_cors_headers('https://evil.io', False, {'*'}) == {'allowed':True,'acao':'*','acac':''}",
            "assert evaluate_cors_headers('https://evil.io', True, {'*'}) == {'allowed':False,'acao':'','acac':''}",
        ],
        (
            "1. CRITICAL CORS misconfigurations: trusting `Origin: null` allows sandboxed iframe CSRF; echoing `*` or arbitrary origins with `Access-Control-Allow-Credentials: true` leaks authenticated responses!\n"
            "2. Explicitly reject `'null'` even if mistakenly configured, allow `'*'` ONLY when `not allow_credentials`, and reflect exact matched origin otherwise.\n"
            "3. Fail closed returning `allowed=False` for unrecognized origins.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Any, Dict, Set\n\n\n"
            "def evaluate_cors_headers(\n"
            "    origin: str,\n"
            "    allow_credentials: bool,\n"
            "    allowed_origins: Set[str],\n"
            ") -> Dict[str, Any]:\n"
            '    """Safely evaluate CORS Access-Control headers preventing null/wildcard-cred flaws."""\n'
            "    if not origin or origin.lower() == 'null':\n"
            "        return {'allowed': False, 'acao': '', 'acac': ''}\n"
            "    if origin in allowed_origins:\n"
            "        return {'allowed': True, 'acao': origin, 'acac': 'true' if allow_credentials else ''}\n"
            "    if '*' in allowed_origins and not allow_credentials:\n"
            "        return {'allowed': True, 'acao': '*', 'acac': ''}\n"
            "    return {'allowed': False, 'acao': '', 'acac': ''}\n"
        ),
    ),
    _mk_sec_sys(
        "sec_gcra_rate_limiter",
        "security_defensive",
        "GCRA Leaky-Bucket Rate Limiter (Generic Cell Rate Algorithm)",
        "Implement stateless Generic Cell Rate Algorithm (GCRA) over request timestamps `ts_list: list[float]` with `emission_interval = 1.0 / rate_per_sec` and `delay_tolerance = burst * emission_interval`: maintain Theoretical Arrival Time `tat`, allowing request iff `ts >= tat - delay_tolerance` and updating `tat = max(ts, tat) + emission_interval`. Return `list[bool]`.",
        "gcra_allow_requests",
        [
            "assert gcra_allow_requests([0.0, 0.1, 0.2, 0.3], rate_per_sec=1.0, burst=2) == [True, True, True, False]",
            "assert gcra_allow_requests([0.0, 2.0, 2.1], rate_per_sec=1.0, burst=1) == [True, True, True]",
            "assert gcra_allow_requests([], 5.0, 2) == []",
            "assert gcra_allow_requests([0.0, 0.5, 1.0], rate_per_sec=1.0, burst=0) == [True, False, True]",
        ],
        (
            "1. GCRA tracks a single scalar timestamp `tat` instead of two bucket counters (`tokens`, `last_ts`) — making distributed Redis atomic scripts trivial and leak-free!\n"
            "2. Allow burst `burst` extras beyond steady `rate_per_sec`: `limit_at = tat - burst * emission_interval`; if `ts + 1e-12 >= limit_at`, accept and set `tat = max(ts, tat) + emission_interval`, else reject without advancing `tat`.\n"
            "3. Handle `burst == 0` (strict pacing) and empty traces cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List\n\n\n"
            "def gcra_allow_requests(\n"
            "    timestamps: List[float],\n"
            "    rate_per_sec: float,\n"
            "    burst: int,\n"
            ") -> List[bool]:\n"
            '    """Simulate exact GCRA rate limiting returning per-request allow decisions."""\n'
            "    if not timestamps or rate_per_sec <= 0.0:\n"
            "        return [False] * len(timestamps) if timestamps else []\n"
            "    t_emit = 1.0 / rate_per_sec\n"
            "    tau = max(0, burst) * t_emit\n"
            "    tat = float(timestamps[0])\n"
            "    out: List[bool] = []\n"
            "    for ts in timestamps:\n"
            "        if ts + 1e-12 < tat - tau:\n"
            "            out.append(False)\n"
            "        else:\n"
            "            tat = max(ts, tat) + t_emit\n"
            "            out.append(True)\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sec_sql_identifier_allowlist_quote",
        "security_defensive",
        "Dynamic SQL Column/Order-By Guard: Identifier Regex Allowlist + Double-Quote",
        "SQL bind parameters cannot bind column names or `ORDER BY` directions! Implement `build_safe_order_by(sort_col: str, sort_dir: str, allowed_cols: set[str]) -> str | None` verifying `sort_col in allowed_cols` AND strict regex `^[A-Za-z_][A-Za-z0-9_]*$`, mapping direction strictly to `'ASC'` or `'DESC'`, and returning `f'ORDER BY \"{sort_col}\" {dir}'` or `None`.",
        "build_safe_order_by",
        [
            "assert build_safe_order_by('created_at', 'desc', {'created_at', 'score'}) == 'ORDER BY \"created_at\" DESC'",
            "assert build_safe_order_by('score; DROP TABLE x--', 'ASC', {'score'}) is None",
            "assert build_safe_order_by('secret_col', 'asc', {'score'}) is None",
            "assert build_safe_order_by('score', 'ASC; --', {'score'}) is None",
        ],
        (
            "1. Because SQLite/SQL bind parameters (`?`) only accept scalar literals, dynamic `ORDER BY` clauses require strict allowlist validation.\n"
            "2. Enforce BOTH exact membership in `allowed_cols` AND syntactic identifier regex `^[A-Za-z_][A-Za-z0-9_]*$`, and reject any direction not strictly `'asc'`/`'desc'` (case-insensitive).\n"
            "3. Fail closed returning `None` on injection attempts.\n"
            "4. Complexity: O(L) time and O(1) space."
        ),
        (
            "import re\n"
            "from typing import Optional, Set\n\n\n"
            "def build_safe_order_by(sort_col: str, sort_dir: str, allowed_cols: Set[str]) -> Optional[str]:\n"
            '    """Validate dynamic SQL ORDER BY column/direction against strict allowlist."""\n'
            "    if sort_col not in allowed_cols or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', sort_col):\n"
            "        return None\n"
            "    d = sort_dir.strip().upper()\n"
            "    if d not in ('ASC', 'DESC'):\n"
            "        return None\n"
            "    return f'ORDER BY \"{sort_col}\" {d}'\n"
        ),
    ),
    _mk_sec_sys(
        "sec_redos_nested_quantifier_lint",
        "security_defensive",
        "Static ReDoS Detector: Flag Catastrophic Nested Quantifiers (`(a+)+`, `(.*)*`)",
        "Detect regex patterns vulnerable to catastrophic backtracking (ReDoS): scan regex string `pattern: str` (ignoring escaped literals `\\(` / `\\+` and `[...]` char classes) for quantified groups `(...)+` or `(...)*` whose interior contains an unescaped quantifier `+`, `*`, or `{m,}`. Return `(is_vulnerable, suspicious_groups)`.",
        "detect_redos_pattern",
        [
            "assert detect_redos_pattern('(a+)+$')[0] is True",
            "assert detect_redos_pattern('([a-z]+)*x')[0] is True",
            "assert detect_redos_pattern('^[a-z0-9_-]{3,16}$') == (False, [])",
            "assert detect_redos_pattern('(\\\\+)+') == (False, [])",
        ],
        (
            "1. Catastrophic exponential backtracking occurs when a group containing a variable-length quantifier (`+`, `*`, `{m,}`) is itself repeated outside (`+`, `*`, `{m,}`).\n"
            "2. Lex `pattern` tracking backslash escapes and `[...]` character classes while keeping a stack of group start positions; when closing `)` is immediately followed by an outer repetition operator, check whether an inner unescaped repetition existed inside that group!\n"
            "3. Escaped literal `\\+` inside `(\\+)+` is safe and must NOT false-positive!\n"
            "4. Complexity: O(L) regex scan time and O(depth) stack space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def detect_redos_pattern(pattern: str) -> Tuple[bool, List[str]]:\n"
            '    """Detect nested quantifiers inside regex groups prone to exponential ReDoS."""\n'
            "    stk: List[Tuple[int, bool]] = []\n"
            "    hits: List[str] = []\n"
            "    in_cc = False\n"
            "    i = 0\n"
            "    n = len(pattern)\n"
            "    while i < n:\n"
            "        ch = pattern[i]\n"
            "        if ch == '\\\\':\n"
            "            i += 2\n"
            "            continue\n"
            "        if in_cc:\n"
            "            if ch == ']':\n"
            "                in_cc = False\n"
            "            i += 1\n"
            "            continue\n"
            "        if ch == '[':\n"
            "            in_cc = True\n"
            "        elif ch == '(':\n"
            "            stk.append([i, False])  # type: ignore[arg-type]\n"
            "        elif ch in ('+', '*') and stk:\n"
            "            stk[-1] = (stk[-1][0], True)\n"
            "        elif ch == ')' and stk:\n"
            "            start, has_inner_q = stk.pop()\n"
            "            nxt = pattern[i + 1] if i + 1 < n else ''\n"
            "            is_outer_q = nxt in ('+', '*', '{')\n"
            "            if has_inner_q and is_outer_q:\n"
            "                hits.append(pattern[start:i + 2])\n"
            "            if (has_inner_q or is_outer_q) and stk:\n"
            "                stk[-1] = (stk[-1][0], True)\n"
            "        i += 1\n"
            "    return (len(hits) > 0, hits)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_csrf_double_submit_hmac",
        "security_defensive",
        "Stateless Signed Double-Submit CSRF Token Generator & Verifier",
        "Bind CSRF tokens cryptographically to the user's `session_id`: token format `'<nonce>.<hmac_sha256_hex(secret, session_id + \":\" + nonce)>'`. Verify constant-time signature AND exact `cookie_token == header_token` match.",
        "verify_csrf_double_submit",
        [
            "import hmac, hashlib; s=b'key'; tok='abc.'+hmac.new(s,b'sid1:abc',hashlib.sha256).hexdigest(); assert verify_csrf_double_submit(s, 'sid1', tok, tok) is True",
            "import hmac, hashlib; s=b'key'; tok='abc.'+hmac.new(s,b'sid1:abc',hashlib.sha256).hexdigest(); assert verify_csrf_double_submit(s, 'sid2', tok, tok) is False",
            "assert verify_csrf_double_submit(b'key', 'sid1', 'a.b', 'a.c') is False",
            "assert verify_csrf_double_submit(b'key', 'sid1', '', '') is False",
        ],
        (
            "1. Unsigned double-submit CSRF cookies are weak against subdomain cookie-tossing; binding `HMAC(secret, session_id + ':' + nonce)` defeats cross-session token injection!\n"
            "2. Check `cookie_tok == header_tok` with `hmac.compare_digest`, split `nonce, sig` on `'.'`, recompute expected HMAC hex, and compare in constant time.\n"
            "3. Fail closed on empty sessions or malformed tokens.\n"
            "4. Complexity: O(L) HMAC time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def verify_csrf_double_submit(\n"
            "    secret: bytes,\n"
            "    session_id: str,\n"
            "    cookie_token: str,\n"
            "    header_token: str,\n"
            ") -> bool:\n"
            '    """Verify session-bound signed double-submit CSRF token in constant time."""\n'
            "    if not session_id or not cookie_token or not hmac.compare_digest(cookie_token, header_token):\n"
            "        return False\n"
            "    if '.' not in cookie_token:\n"
            "        return False\n"
            "    nonce, sig = cookie_token.split('.', 1)\n"
            "    if not nonce or not sig:\n"
            "        return False\n"
            "    exp = hmac.new(secret, f'{session_id}:{nonce}'.encode('utf-8'), hashlib.sha256).hexdigest()\n"
            "    return hmac.compare_digest(sig.lower(), exp)\n"
        ),
    ),
    # --- C++20 / Rust / Go Executable Systems Models (30) ---
    _mk_sec_sys(
        "sys_raii_scope_drop_order",
        "systems_patterns",
        "C++20 / Rust RAII Guard: Deterministic Reverse-Declaration Stack Drop Order",
        "Simulate stack-allocated RAII scope frames over ops `('enter', scope_id)`, `('alloc', var_name)`, and `('exit', scope_id)`: when a scope exits, every variable declared inside THAT scope MUST be dropped in exact LIFO reverse declaration order (`C++` destructor / `Rust` Drop order!). Return ordered `[dropped_var_names]`.",
        "simulate_raii_drop_order",
        [
            "ops = [('enter','s0'),('alloc','a'),('alloc','b'),('enter','s1'),('alloc','c'),('exit','s1'),('alloc','d'),('exit','s0')]; assert simulate_raii_drop_order(ops) == ['c', 'd', 'b', 'a']",
            "assert simulate_raii_drop_order([]) == []",
            "assert simulate_raii_drop_order([('enter','s0'),('exit','s0')]) == []",
            "assert simulate_raii_drop_order([('enter','a'),('alloc','x'),('exit','a')]) == ['x']",
        ],
        (
            "1. RAII safety invariant: stack locals are destroyed in exact reverse order of initialization when their lexical scope closes (crucial when `b` holds a reference to `a`!).\n"
            "2. Maintain a stack of scope variable lists `[[]]`; `'enter'` pushes a new frame, `'alloc'` appends to top frame, and `'exit'` pops the top frame and appends `reversed(frame)` to output.\n"
            "3. Handle nested empty scopes cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_raii_drop_order(ops: List[Tuple[str, str]]) -> List[str]:\n"
            '    """Simulate C++/Rust deterministic LIFO RAII variable drop order on scope exit."""\n'
            "    frames: List[List[str]] = []\n"
            "    dropped: List[str] = []\n"
            "    for op, arg in ops:\n"
            "        if op == 'enter':\n"
            "            frames.append([])\n"
            "        elif op == 'alloc' and frames:\n"
            "            frames[-1].append(arg)\n"
            "        elif op == 'exit' and frames:\n"
            "            dropped.extend(reversed(frames.pop()))\n"
            "    return dropped\n"
        ),
    ),
    _mk_sec_sys(
        "sys_rust_borrow_checker_aliasing",
        "systems_patterns",
        "Rust Borrow Checker Aliasing Simulator (XOR Mutability Rule)",
        "Enforce Rust's aliasing rule (`many immutable &T OR one mutable &mut T`, never overlapping) across ops `('immut', ref_id, var)`, `('mut', ref_id, var)`, `('drop', ref_id, '')`: track active shared borrows and exclusive mutable borrow per variable, returning `(ok, sorted_conflict_ref_ids)`.",
        "check_rust_borrow_rules",
        [
            "assert check_rust_borrow_rules([('immut','r1','x'),('immut','r2','x'),('drop','r1',''),('drop','r2',''),('mut','m1','x')]) == (True, [])",
            "assert check_rust_borrow_rules([('immut','r1','x'),('mut','m1','x')]) == (False, ['m1'])",
            "assert check_rust_borrow_rules([('mut','m1','x'),('immut','r1','x')]) == (False, ['r1'])",
            "assert check_rust_borrow_rules([('mut','m1','x'),('mut','m2','x')]) == (False, ['m2'])",
        ],
        (
            "1. Rust memory safety prevents data races and iterator invalidation via XOR ownership: a variable may have either `>= 0` active `&T` shared borrows OR `1` active `&mut T` exclusive borrow.\n"
            "2. Track `shared[var]: set[ref_id]` and `exclusive[var]: str | None` plus reverse `ref_map` for `'drop'` cleanup.\n"
            "3. Record conflicting `ref_id` cleanly whenever an `'immut'` meets an active `'mut'`, or `'mut'` meets any active borrow.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def check_rust_borrow_rules(ops: List[Tuple[str, str, str]]) -> Tuple[bool, List[str]]:\n"
            '    """Verify Rust aliasing XOR mutability rules across borrow/drop operations."""\n'
            "    shared: Dict[str, Set[str]] = defaultdict(set)\n"
            "    excl: Dict[str, Optional[str]] = {}\n"
            "    owners: Dict[str, Tuple[str, str]] = {}\n"
            "    bad: List[str] = []\n"
            "    for op, rid, var in ops:\n"
            "        if op == 'immut':\n"
            "            if excl.get(var) is not None:\n"
            "                bad.append(rid)\n"
            "            else:\n"
            "                shared[var].add(rid)\n"
            "                owners[rid] = (var, 'immut')\n"
            "        elif op == 'mut':\n"
            "            if excl.get(var) is not None or shared[var]:\n"
            "                bad.append(rid)\n"
            "            else:\n"
            "                excl[var] = rid\n"
            "                owners[rid] = (var, 'mut')\n"
            "        elif op == 'drop' and rid in owners:\n"
            "            v, kind = owners.pop(rid)\n"
            "            if kind == 'immut':\n"
            "                shared[v].discard(rid)\n"
            "            else:\n"
            "                excl[v] = None\n"
            "    bad.sort()\n"
            "    return (len(bad) == 0, bad)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_spsc_lockfree_ring_buffer",
        "systems_patterns",
        "Lock-Free SPSC Ring Buffer Model (Head/Tail Modulo Wrap + Full/Empty Disambiguation)",
        "Model a fixed-capacity `cap >= 1` single-producer single-consumer ring buffer of `cap + 1` slots (or explicit `count`) over `ops: list[tuple[str, int]]` (`('push', val)` returns `True/False` on overflow; `('pop', 0)` returns `val` or `None` on empty). Return `list[Any]` of op outcomes.",
        "simulate_spsc_ring",
        [
            "assert simulate_spsc_ring(2, [('push',10),('push',20),('push',30),('pop',0),('push',40),('pop',0),('pop',0),('pop',0)]) == [True, True, False, 10, True, 20, 40, None]",
            "assert simulate_spsc_ring(1, [('pop',0),('push',7),('pop',0)]) == [None, True, 7]",
            "assert simulate_spsc_ring(2, []) == []",
            "assert simulate_spsc_ring(0, [('push',1),('pop',0)]) == [False, None]",
        ],
        (
            "1. Store `slots = [None] * (cap + 1)` with distinct `head` (read cursor) and `tail` (write cursor) indices: buffer is EMPTY iff `head == tail`, and FULL iff `(tail + 1) % (cap + 1) == head`!\n"
            "2. Leaving 1 sentinel slot guarantees producer only mutates `tail` and consumer only mutates `head`, eliminating shared counters between cores.\n"
            "3. Guard `cap <= 0` returning `False`/`None` cleanly.\n"
            "4. Complexity: O(N) total time (`O(1)` per push/pop) and O(cap) buffer space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def simulate_spsc_ring(cap: int, ops: List[Tuple[str, int]]) -> List[Any]:\n"
            '    """Simulate SPSC circular ring buffer with 1-slot empty/full disambiguation."""\n'
            "    if cap <= 0:\n"
            "        return [False if op == 'push' else None for op, _ in ops]\n"
            "    m = cap + 1\n"
            "    buf = [0] * m\n"
            "    head = 0\n"
            "    tail = 0\n"
            "    out: List[Any] = []\n"
            "    for op, val in ops:\n"
            "        if op == 'push':\n"
            "            nxt = (tail + 1) % m\n"
            "            if nxt == head:\n"
            "                out.append(False)\n"
            "            else:\n"
            "                buf[tail] = val\n"
            "                tail = nxt\n"
            "                out.append(True)\n"
            "        elif op == 'pop':\n"
            "            if head == tail:\n"
            "                out.append(None)\n"
            "            else:\n"
            "                out.append(buf[head])\n"
            "                head = (head + 1) % m\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sys_c_abi_struct_layout_padding",
        "systems_patterns",
        "C/C++/Rust `repr(C)` Struct Field Offsets, Internal Padding & `sizeof` Calculator",
        "Given field sizes and alignments `fields: list[tuple[str, int, int]]` `(name, size_bytes, align_bytes)` (powers of 2), compute exact `repr(C)` layout: align each field offset up to `align`, pad total struct size up to `max(align)` across fields, and return `(total_sizeof, struct_align, padding_bytes, [(name, offset)])`.",
        "compute_c_struct_layout",
        [
            "assert compute_c_struct_layout([('a',1,1),('b',4,4),('c',1,1)]) == (12, 4, 6, [('a',0),('b',4),('c',8)])",
            "assert compute_c_struct_layout([('b',4,4),('a',1,1),('c',1,1)]) == (8, 4, 2, [('b',0),('a',4),('c',5)])",
            "assert compute_c_struct_layout([]) == (0, 1, 0, [])",
            "assert compute_c_struct_layout([('x',8,8)]) == (8, 8, 0, [('x',0)])",
        ],
        (
            "1. C ABI alignment invariant: every field starts at the smallest offset `>= cursor` divisible by `align`: `(cursor + align - 1) & ~(align - 1)`.\n"
            "2. Struct alignment equals `max(align)` across all fields so arrays of structs stay aligned, rounding total size up to a multiple of `struct_align`!\n"
            "3. Notice how reordering `char, int, char` (`12B`, 6B wasted) -> `int, char, char` (`8B`, 2B wasted) matches real systems optimization!\n"
            "4. Complexity: O(F) time and O(F) layout space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compute_c_struct_layout(\n"
            "    fields: List[Tuple[str, int, int]],\n"
            ") -> Tuple[int, int, int, List[Tuple[str, int]]]:\n"
            '    """Compute C/Rust repr(C) field byte offsets, trailing padding, and sizeof."""\n'
            "    if not fields:\n"
            "        return (0, 1, 0, [])\n"
            "    cursor = 0\n"
            "    max_align = 1\n"
            "    raw_sum = 0\n"
            "    offsets: List[Tuple[str, int]] = []\n"
            "    for name, sz, al in fields:\n"
            "        a = max(1, al)\n"
            "        if a > max_align:\n"
            "            max_align = a\n"
            "        off = ((cursor + a - 1) // a) * a\n"
            "        offsets.append((name, off))\n"
            "        cursor = off + sz\n"
            "        raw_sum += sz\n"
            "    total_sz = ((cursor + max_align - 1) // max_align) * max_align\n"
            "    return (total_sz, max_align, total_sz - raw_sum, offsets)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_cpp20_std_expected_monad",
        "systems_patterns",
        "C++23 `std::expected` / Rust `Result<T, E>` Railway Pipeline (`and_then` / `or_else`)",
        "Simulate a railway-oriented error pipeline starting from `initial: tuple[bool, Any]` (`(True, val)` or `(False, err)`) over stage tuples `('map', kind, arg)` / `('and_then_gt', threshold, err_msg)` / `('or_else_default', fallback_val)`. On `Ok`, apply `'add'`/`'mul'`/`'and_then_gt'`; on `Err`, bypass transforms until `'or_else_default'` recovers cleanly. Return final `(ok, val_or_err)`.",
        "run_expected_pipeline",
        [
            "ops = [('map','mul',2), ('and_then_gt',10,'too_small'), ('map','add',1)]; assert run_expected_pipeline((True, 3), ops) == (False, 'too_small')",
            "ops = [('and_then_gt',10,'small'), ('or_else_default',99), ('map','add',1)]; assert run_expected_pipeline((True, 3), ops) == (True, 100)",
            "assert run_expected_pipeline((False, 'init_err'), [('map','add',5)]) == (False, 'init_err')",
            "assert run_expected_pipeline((True, 7), [('map','add',3), ('and_then_gt',5,'e')]) == (True, 10)",
        ],
        (
            "1. Railway-oriented `Result` / `std::expected` keeps happy-path transforms short-circuiting over errors without nested `if err != nil` clutter.\n"
            "2. Maintain `(ok, val)` state: `'map'` and `'and_then_gt'` run ONLY when `ok` is `True`; `'or_else_default'` switches `(False, _)` back to `(True, fallback_val)`.\n"
            "3. Handle empty pipelines and initial errors cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_expected_pipeline(\n"
            "    initial: Tuple[bool, Any],\n"
            "    stages: List[Tuple[Any, ...]],\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Execute Result/std::expected monadic stages without exception control flow."""\n'
            "    ok, val = initial\n"
            "    for st in stages:\n"
            "        op = st[0]\n"
            "        if op == 'map' and ok:\n"
            "            if st[1] == 'add':\n"
            "                val = val + st[2]\n"
            "            elif st[1] == 'mul':\n"
            "                val = val * st[2]\n"
            "        elif op == 'and_then_gt' and ok:\n"
            "            if not (val > st[1]):\n"
            "                ok, val = False, st[2]\n"
            "        elif op == 'or_else_default' and not ok:\n"
            "            ok, val = True, st[1]\n"
            "    return (ok, val)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_arena_bump_allocator_aligned",
        "systems_patterns",
        "Arena / Bump Allocator with Alignment & Reset-Epoch Reuse",
        "Model a fast linear bump arena of `capacity` bytes supporting `('alloc', size, align)` (align cursor up to power-of-2 `align`, bump by `size`, returning offset or `-1` if `offset + size > capacity`) and `('reset', 0, 0)` (resets cursor to `0` in O(1)!). Return list of allocation offsets.",
        "simulate_bump_arena",
        [
            "assert simulate_bump_arena(32, [('alloc',5,1),('alloc',4,8),('alloc',30,1),('reset',0,0),('alloc',8,4)]) == [0, 8, -1, 0]",
            "assert simulate_bump_arena(16, [('alloc',16,1),('alloc',1,1)]) == [0, -1]",
            "assert simulate_bump_arena(64, []) == []",
            "assert simulate_bump_arena(10, [('alloc',0,4)]) == [0]",
        ],
        (
            "1. Arena allocation aligns `cursor` via `(cursor + align - 1) & ~(align - 1)` when `align` is power of 2.\n"
            "2. Check `aligned + size <= capacity` BEFORE advancing `cursor` so failed allocations never corrupt free space.\n"
            "3. `'reset'` zeroes `cursor` in O(1), reclaiming the entire frame/request arena at once!\n"
            "4. Complexity: O(N) time (`O(1)` per op) and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_bump_arena(capacity: int, ops: List[Tuple[str, int, int]]) -> List[int]:\n"
            '    """Simulate aligned linear bump/arena allocator with O(1) bulk reset."""\n'
            "    cursor = 0\n"
            "    out: List[int] = []\n"
            "    for op, sz, al in ops:\n"
            "        if op == 'reset':\n"
            "            cursor = 0\n"
            "        elif op == 'alloc':\n"
            "            a = max(1, al)\n"
            "            off = ((cursor + a - 1) // a) * a\n"
            "            if off + sz > capacity:\n"
            "                out.append(-1)\n"
            "            else:\n"
            "                out.append(off)\n"
            "                cursor = off + sz\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sys_cpp20_ranges_lazy_pipeline",
        "systems_patterns",
        "C++20 `std::ranges` Zero-Allocation Lazy Filter -> Transform -> Take Pipeline",
        "Implement `ranges_filter_map_take(data: Iterable[int], pred, fn, limit: int) -> list[int]` using generator expressions so `pred` and `fn` stop pulling elements from an infinite/instrumented iterator the instant `limit` outputs are produced!",
        "ranges_filter_map_take",
        [
            "cnt = [0]\ndef gen():\n    for i in range(100):\n        cnt[0] += 1\n        yield i\nassert ranges_filter_map_take(gen(), lambda x: x % 2 == 0, lambda x: x * 10, 3) == [0, 20, 40] and cnt[0] == 5",
            "assert ranges_filter_map_take([], lambda x: True, lambda x: x, 5) == []",
            "assert ranges_filter_map_take([1, 2, 3], lambda x: True, lambda x: x, 0) == []",
            "assert ranges_filter_map_take([1, 3, 5], lambda x: x % 2 == 0, lambda x: x, 2) == []",
        ],
        (
            "1. Eager `[fn(x) for x in data if pred(x)][:limit]` consumes all 100 elements unnecessarily and hangs on infinite generators!\n"
            "2. Pulling lazily item-by-item through `(fn(x) for x in data if pred(x))` with an early break at `limit` guarantees only the exact minimal prefix (`5` pulls for 3 evens `0..4`) is ever evaluated!\n"
            "3. Guard `limit <= 0` upfront returning `[]` without touching `data`.\n"
            "4. Complexity: O(elements_pulled) time and O(limit) output space."
        ),
        (
            "from typing import Callable, Iterable, List\n\n\n"
            "def ranges_filter_map_take(\n"
            "    data: Iterable[int],\n"
            "    pred: Callable[[int], bool],\n"
            "    fn: Callable[[int], int],\n"
            "    limit: int,\n"
            ") -> List[int]:\n"
            '    """Lazily compose filter | transform | take stopping upstream pull at limit."""\n'
            "    if limit <= 0:\n"
            "        return []\n"
            "    pipe = (fn(x) for x in data if pred(x))\n"
            "    out: List[int] = []\n"
            "    for item in pipe:\n"
            "        out.append(item)\n"
            "        if len(out) >= limit:\n"
            "            break\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sys_merkle_tree_proof_verify",
        "systems_patterns",
        "Binary Merkle Tree Root & Inclusion Proof Verifier (SHA-256)",
        "Implement `verify_merkle_proof(leaf_data: str, leaf_hash: str | None, proof: list[tuple[str, str]], root_hex: str) -> bool`: hash `leaf_data` as `sha256('leaf:' + leaf_data)` (or use `leaf_hash` if provided), then combine upward with each `(sibling_hex, side)` (`'L'` or `'R'`) hashing `sha256('node:' + left + ':' + right)` and compare against `root_hex`.",
        "verify_merkle_proof",
        [
            "import hashlib\n"
            "hl = lambda x: hashlib.sha256(('leaf:'+x).encode()).hexdigest()\n"
            "hn = lambda l, r: hashlib.sha256(f'node:{l}:{r}'.encode()).hexdigest()\n"
            "h0, h1 = hl('tx0'), hl('tx1')\n"
            "root = hn(h0, h1)\n"
            "assert verify_merkle_proof('tx0', None, [(h1, 'R')], root) is True\n"
            "assert verify_merkle_proof('tx0', None, [(h1, 'L')], root) is False",
            "import hashlib; h0 = hashlib.sha256(b'leaf:only').hexdigest(); assert verify_merkle_proof('only', None, [], h0) is True",
            "assert verify_merkle_proof('x', None, [('bad', 'Z')], '0'*64) is False",
            "assert verify_merkle_proof('x', None, [], '0'*64) is False",
        ],
        (
            "1. Domain-separate leaf hashes (`'leaf:'`) from internal node hashes (`'node:'`) to prevent second-preimage Merkle tree structural attacks!\n"
            "2. Walk proof steps combining `(sibling, cur)` when `side == 'L'` and `(cur, sibling)` when `side == 'R'`, failing closed on invalid side indicators.\n"
            "3. Verify final derived root matches `root_hex` using constant-time `hmac.compare_digest`.\n"
            "4. Complexity: O(log N) proof steps and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def verify_merkle_proof(\n"
            "    leaf_data: str,\n"
            "    leaf_hash: Optional[str],\n"
            "    proof: List[Tuple[str, str]],\n"
            "    root_hex: str,\n"
            ") -> bool:\n"
            '    """Verify domain-separated SHA-256 Merkle inclusion proof."""\n'
            "    cur = leaf_hash or hashlib.sha256(f'leaf:{leaf_data}'.encode('utf-8')).hexdigest()\n"
            "    for sib, side in proof:\n"
            "        if side == 'L':\n"
            "            cur = hashlib.sha256(f'node:{sib}:{cur}'.encode('utf-8')).hexdigest()\n"
            "        elif side == 'R':\n"
            "            cur = hashlib.sha256(f'node:{cur}:{sib}'.encode('utf-8')).hexdigest()\n"
            "        else:\n"
            "            return False\n"
            "    return hmac.compare_digest(cur, root_hex)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_raft_log_append_entries_check",
        "systems_patterns",
        "Raft Consensus Follower `AppendEntries` Log Consistency & Commit Handler",
        "Given follower `log: list[tuple[int, str]]` (`(term, cmd)`, 0-indexed), `prev_log_index: int` (`-1` if empty prefix), `prev_log_term: int`, and leader `entries: list[tuple[int, str]]`, implement Raft's `AppendEntries` log consistency check: reject (`False`) if `prev_log_index >= len(log)` or (`prev_log_index >= 0` and `log[prev_log_index][0] != prev_log_term`); otherwise truncate conflicting suffixes ONLY where terms diverge and append new entries! Return `(accepted, new_log)`.",
        "raft_append_entries",
        [
            "assert raft_append_entries([(1,'a'),(1,'b')], 0, 1, [(2,'c')]) == (True, [(1,'a'),(2,'c')])",
            "assert raft_append_entries([(1,'a')], 2, 1, [(1,'b')]) == (False, [(1,'a')])",
            "assert raft_append_entries([], -1, 0, [(1,'x')]) == (True, [(1,'x')])",
            "assert raft_append_entries([(1,'a'),(2,'b')], 1, 1, [(2,'c')]) == (False, [(1,'a'),(2,'b')])",
        ],
        (
            "1. Raft Log Matching invariant: if two logs match at `prev_log_index` with `prev_log_term`, all preceding entries are identical by induction.\n"
            "2. Crucial Raft Figure 2 Step 3 safety rule: do NOT blindly truncate after `prev_log_index`! Only truncate starting at the FIRST existing entry `pos` whose term differs from the leader's incoming entry, then append remaining entries (preventing stale replayed RPCs from truncating already-applied entries!).\n"
            "3. Handle empty prefix `prev_log_index == -1` cleanly.\n"
            "4. Complexity: O(N + M) time and O(N + M) log space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "Entry = Tuple[int, str]\n\n\n"
            "def raft_append_entries(\n"
            "    log: List[Entry],\n"
            "    prev_log_index: int,\n"
            "    prev_log_term: int,\n"
            "    entries: List[Entry],\n"
            ") -> Tuple[bool, List[Entry]]:\n"
            '    """Execute Raft AppendEntries consistency check and conflict truncation."""\n'
            "    if prev_log_index >= len(log):\n"
            "        return (False, list(log))\n"
            "    if prev_log_index >= 0 and log[prev_log_index][0] != prev_log_term:\n"
            "        return (False, list(log))\n"
            "    out = list(log)\n"
            "    idx = prev_log_index + 1\n"
            "    for i, ent in enumerate(entries):\n"
            "        pos = idx + i\n"
            "        if pos < len(out):\n"
            "            if out[pos][0] != ent[0]:\n"
            "                out = out[:pos] + list(entries[i:])\n"
            "                break\n"
            "        else:\n"
            "            out.extend(entries[i:])\n"
            "            break\n"
            "    return (True, out)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_mvcc_snapshot_isolation_conflict",
        "systems_patterns",
        "MVCC Snapshot Isolation First-Committer-Wins Conflict Detector",
        "Given concurrent transactions `txs: list[tuple[str, int, int, set[str], set[str]]]` `(tx_id, start_ts, commit_ts, read_keys, write_keys)` ordered by increasing `commit_ts`, detect Write-Write conflicts under Snapshot Isolation: transaction `T` aborts iff ANY previously committed transaction `C` had `C.commit_ts > T.start_ts` AND `(C.write_keys & T.write_keys)` is non-empty! Return `(committed_ids, aborted_ids)`.",
        "mvcc_snapshot_isolation",
        [
            "txs = [('t1',0,5,{'a'},{'x'}), ('t2',2,7,{'a'},{'x'}), ('t3',6,9,{'a'},{'x'})]; assert mvcc_snapshot_isolation(txs) == (['t1','t3'], ['t2'])",
            "assert mvcc_snapshot_isolation([('t1',0,5,{'x'},{'a'}),('t2',1,6,{'y'},{'b'})]) == (['t1','t2'], [])",
            "assert mvcc_snapshot_isolation([]) == ([], [])",
            "assert mvcc_snapshot_isolation([('t1',0,5,{'x'},set()),('t2',1,6,{'x'},{'x'})]) == (['t1','t2'], [])",
        ],
        (
            "1. Snapshot Isolation guarantees lock-free consistent reads at `start_ts`, aborting only concurrent writers intersecting on at least one `write_key` (`C.commit_ts > T.start_ts`).\n"
            "2. Note read-only transactions (`write_keys == set()`) NEVER abort under Snapshot Isolation (`t1` vs `t2`!).\n"
            "3. Track `latest_write_commit[key]` across committed transactions in O(|writes|) time per transaction rather than comparing all pairs!\n"
            "4. Complexity: O(sum(|writes|)) time and O(keys) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def mvcc_snapshot_isolation(\n"
            "    txs: List[Tuple[str, int, int, Set[str], Set[str]]],\n"
            ") -> Tuple[List[str], List[str]]:\n"
            '    """Enforce MVCC Snapshot Isolation First-Committer-Wins write-write checks."""\n'
            "    last_commit: Dict[str, int] = {}\n"
            "    committed: List[str] = []\n"
            "    aborted: List[str] = []\n"
            "    for tid, start_ts, commit_ts, _rkeys, wkeys in sorted(txs, key=lambda x: x[2]):\n"
            "        if any(last_commit.get(k, -1) > start_ts for k in wkeys):\n"
            "            aborted.append(tid)\n"
            "        else:\n"
            "            committed.append(tid)\n"
            "            for k in wkeys:\n"
            "                if commit_ts > last_commit.get(k, -1):\n"
            "                    last_commit[k] = commit_ts\n"
            "    return (committed, aborted)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_lsm_sstable_kway_compaction",
        "systems_patterns",
        "LSM-Tree SSTable Level Compaction (Newest-Wins Tombstone Merge)",
        "Given SSTables ordered newest-to-oldest `levels: list[list[tuple[str, str | None]]]` (each sorted ascending by key; `None` represents a tombstone deletion!), k-way merge them keeping ONLY the newest entry per key, then drop tombstones when `drop_tombstones=True` (bottommost level). Return sorted surviving `[(key, val_or_none)]`.",
        "compact_lsm_sstables",
        [
            "s1 = [('a','new'),('b',None)]; s2 = [('a','old'),('b','old'),('c','keep')]; assert compact_lsm_sstables([s1, s2], drop_tombstones=True) == [('a','new'),('c','keep')]",
            "s1 = [('b',None)]; s2 = [('b','v')]; assert compact_lsm_sstables([s1, s2], drop_tombstones=False) == [('b', None)]",
            "assert compact_lsm_sstables([[], []], True) == []",
            "assert compact_lsm_sstables([], True) == []",
        ],
        (
            "1. Seed a min-heap with `(key, level_idx, row_idx, val)` for each non-empty SSTable so `level_idx=0` (newest) naturally sorts BEFORE older SSTables on equal keys!\n"
            "2. Emit ONLY the first (newest) entry seen for each distinct `key`, advancing all SSTable pointers cleanly in O(N log L).\n"
            "3. Only drop `None` tombstones when `drop_tombstones=True` (major compaction to bottom level); intermediate compactions MUST keep tombstones so older levels remain shadowed!\n"
            "4. Complexity: O(N log L) time and O(L + N) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n"
            "KV = Tuple[str, Optional[str]]\n\n\n"
            "def compact_lsm_sstables(sstables: List[List[KV]], drop_tombstones: bool = True) -> List[KV]:\n"
            '    """K-way merge sorted LSM SSTables newest-first with tombstone handling."""\n'
            "    heap: List[Tuple[str, int, int, Optional[str]]] = []\n"
            "    for li, tbl in enumerate(sstables):\n"
            "        if tbl:\n"
            "            heapq.heappush(heap, (tbl[0][0], li, 0, tbl[0][1]))\n"
            "    out: List[KV] = []\n"
            "    last_k: Optional[str] = None\n"
            "    while heap:\n"
            "        k, li, ri, val = heapq.heappop(heap)\n"
            "        if k != last_k:\n"
            "            last_k = k\n"
            "            if val is not None or not drop_tombstones:\n"
            "                out.append((k, val))\n"
            "        nr = ri + 1\n"
            "        if nr < len(sstables[li]):\n"
            "            nk, nv = sstables[li][nr]\n"
            "            heapq.heappush(heap, (nk, li, nr, nv))\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sys_bloom_filter_optimal_sizing",
        "systems_patterns",
        "Bloom Filter Optimal `(m_bits, k_hashes)` & Double-Hashing Membership",
        "Given expected items `n >= 1`, false-positive target `fp` (`0 < fp < 1`), compute optimal bit count `m = ceil(-n * ln(fp) / (ln(2)^2))` and hash count `k = max(1, round((m / n) * ln(2)))`; then insert `keys_in` using Kirsch-Mitzenmacher double hashing (`(h1 + i * h2) % m` from SHA-256) and test `queries`, returning `(m, k, [bool_hits])`.",
        "bloom_filter_eval",
        [
            "m, k, hits = bloom_filter_eval(100, 0.01, ['alpha', 'beta'], ['alpha', 'beta']); assert m == 959 and k == 7 and hits == [True, True]",
            "m, k, hits = bloom_filter_eval(50, 0.01, [], ['missing']); assert hits == [False] and m > 0 and k >= 1",
            "assert bloom_filter_eval(1, 0.1, ['x'], ['x'])[2] == [True]",
            "m, k, _ = bloom_filter_eval(1000, 0.001, [], []); assert m > 14000 and k == 10",
        ],
        (
            "1. Optimal Bloom formulas minimize collision probability at 50% bit saturation: `m = ceil(-n * ln(fp) / ln(2)^2)` and `k = max(1, round((m / n) * ln(2)))`.\n"
            "2. Kirsch-Mitzenmacher theorem proves two 64-bit hashes `(h1, h2)` from a single SHA-256 digest generate `k` independent probes `(h1 + i * h2) % m` with zero loss in asymptotic false-positive rate!\n"
            "3. Zero false negatives invariant: every inserted key MUST return `True`.\n"
            "4. Complexity: O(N * k + Q * k) time and O(m) bits."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "import struct\n"
            "from typing import List, Tuple\n\n\n"
            "def bloom_filter_eval(\n"
            "    n: int,\n"
            "    fp: float,\n"
            "    keys_in: List[str],\n"
            "    queries: List[str],\n"
            ") -> Tuple[int, int, List[bool]]:\n"
            '    """Compute optimal Bloom (m, k) and evaluate membership via double hashing."""\n'
            "    ln2 = math.log(2.0)\n"
            "    m = max(8, math.ceil(-max(1, n) * math.log(fp) / (ln2 * ln2)))\n"
            "    k = max(1, round((m / max(1, n)) * ln2))\n"
            "    bits = bytearray((m + 7) // 8)\n\n"
            "    def probes(key: str) -> List[int]:\n"
            "        dig = hashlib.sha256(key.encode('utf-8')).digest()\n"
            "        h1, h2 = struct.unpack('>QQ', dig[:16])\n"
            "        h2 = h2 | 1\n"
            "        return [(h1 + i * h2) % m for i in range(k)]\n\n"
            "    for key in keys_in:\n"
            "        for b in probes(key):\n"
            "            bits[b >> 3] |= 1 << (b & 7)\n"
            "    hits = [all((bits[b >> 3] >> (b & 7)) & 1 for b in probes(q)) for q in queries]\n"
            "    return (m, k, hits)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_crc32c_and_varint_leb128",
        "systems_patterns",
        "Protocol Buffers / DWARF Unsigned LEB128 Varint Encoder & Decoder",
        "Implement `leb128_roundtrip(nums: list[int]) -> tuple[bytes, list[int]]` encoding non-negative integers into unsigned LEB128 varint bytes (7 data bits per byte little-endian, MSB continuation bit `0x80` set on all bytes except the final byte) and decoding them cleanly back.",
        "leb128_roundtrip",
        [
            "raw, dec = leb128_roundtrip([0, 127, 128, 300, 16384]); assert raw[:4] == b'\\x00\\x7f\\x80\\x01' and dec == [0, 127, 128, 300, 16384]",
            "assert leb128_roundtrip([]) == (b'', [])",
            "assert leb128_roundtrip([2**63 - 1])[1] == [2**63 - 1]",
            "raw, dec = leb128_roundtrip([624485]); assert raw == b'\\xe5\\x8e&' and dec == [624485]",
        ],
        (
            "1. Unsigned LEB128 packs arbitrary-precision non-negative integers compactly: extract 7 bits (`v & 0x7F`), shift `v >>= 7`, and set `0x80` while more non-zero bits remain.\n"
            "2. Decoding accumulates `(b & 0x7F) << shift` incrementing `shift += 7` until encountering a byte with `(b & 0x80) == 0`.\n"
            "3. Guard `0` (`b'\\x00'`) and huge 64-bit integers cleanly.\n"
            "4. Complexity: O(total_bits) time and O(encoded_bytes) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def leb128_roundtrip(nums: List[int]) -> Tuple[bytes, List[int]]:\n"
            '    """Encode non-negative integers to unsigned LEB128 bytes and decode back."""\n'
            "    buf = bytearray()\n"
            "    for v in nums:\n"
            "        x = max(0, v)\n"
            "        while True:\n"
            "            byte = x & 0x7F\n"
            "            x >>= 7\n"
            "            if x:\n"
            "                buf.append(byte | 0x80)\n"
            "            else:\n"
            "                buf.append(byte)\n"
            "                break\n"
            "    dec: List[int] = []\n"
            "    i = 0\n"
            "    while i < len(buf):\n"
            "        val = 0\n"
            "        shift = 0\n"
            "        while True:\n"
            "            b = buf[i]\n"
            "            i += 1\n"
            "            val |= (b & 0x7F) << shift\n"
            "            if not (b & 0x80):\n"
            "                break\n"
            "            shift += 7\n"
            "        dec.append(val)\n"
            "    return (bytes(buf), dec)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_zigzag_sint_codec",
        "systems_patterns",
        "Signed ZigZag Encoding + LEB128 (`0 -> 0, -1 -> 1, 1 -> 2, -2 -> 3`)",
        "Implement `zigzag_encode_decode(vals: list[int]) -> tuple[list[int], list[int]]` mapping signed integers `n` to unsigned `((n << 1) ^ (n >> 63))` (general arbitrary-width: `(n << 1) if n >= 0 else ((-n << 1) - 1)`) and decoding unsigned `u` via `(u >> 1) ^ -(u & 1)`, verifying round-trip identity.",
        "zigzag_encode_decode",
        [
            "assert zigzag_encode_decode([0, -1, 1, -2, 2]) == ([0, 1, 2, 3, 4], [0, -1, 1, -2, 2])",
            "assert zigzag_encode_decode([]) == ([], [])",
            "assert zigzag_encode_decode([-1000000, 1000000])[1] == [-1000000, 1000000]",
            "assert zigzag_encode_decode([-2**60, 2**60])[1] == [-2**60, 2**60]",
        ],
        (
            "1. Raw two's-complement negative integers (`-1 = 0xFFFF...`) bloat varints to 10 bytes; ZigZag interleaves negative and positive integers (`0, -1, 1, -2 -> 0, 1, 2, 3`) so small negative numbers fit in 1 byte!\n"
            "2. Arbitrary-precision Python integers lack fixed 64-bit sign extension, so compute `u = (n << 1) if n >= 0 else ((-n << 1) - 1)` and exact inverse `(u >> 1) ^ -(u & 1)`!\n"
            "3. Verify round-trip across 0, small negatives, and 60-bit magnitudes.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def zigzag_encode_decode(vals: List[int]) -> Tuple[List[int], List[int]]:\n"
            '    """ZigZag encode signed arbitrary-width integers and decode back."""\n'
            "    enc = [((n << 1) if n >= 0 else ((-n << 1) - 1)) for n in vals]\n"
            "    dec = [((u >> 1) ^ -(u & 1)) for u in enc]\n"
            "    return (enc, dec)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_sso_small_string_optimizer",
        "systems_patterns",
        "C++ `std::string` Small-String Optimization (SSO) Heap Allocation Profiler",
        "Simulate `std::string` SSO with `inline_cap = 15` bytes (`<= 15` UTF-8 bytes stay inline with `0` heap allocs; `> 15` bytes allocate aligned `ceil_pow2(len + 1)` on heap). Given `strings: list[str]`, return `(inline_count, heap_count, total_heap_bytes)`.",
        "profile_sso_allocations",
        [
            "assert profile_sso_allocations(['hi', '123456789012345', '1234567890123456']) == (2, 1, 32)",
            "assert profile_sso_allocations([]) == (0, 0, 0)",
            "assert profile_sso_allocations(['']) == (1, 0, 0)",
            "assert profile_sso_allocations(['a' * 20, 'b' * 31]) == (0, 2, 64)",
        ],
        (
            "1. Measure exact UTF-8 byte length `b = len(s.encode('utf-8'))` rather than `len(s)` because multi-byte Unicode consumes extra buffer space!\n"
            "2. Strings with `b <= inline_cap` (`15`, leaving room for `\\0` in a 16B buffer!) avoid heap `malloc` entirely.\n"
            "3. Longer strings allocate `b + 1` bytes rounded up to the next power of 2 (`1 << ((b + 1) - 1).bit_length()`).\n"
            "4. Complexity: O(N * L) UTF-8 byte sizing and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def profile_sso_allocations(strings: List[str], inline_cap: int = 15) -> Tuple[int, int, int]:\n"
            '    """Count inline vs heap allocations under C++ Small-String Optimization."""\n'
            "    inl = 0\n"
            "    heap = 0\n"
            "    tot_bytes = 0\n"
            "    for s in strings:\n"
            "        n = len(s.encode('utf-8'))\n"
            "        if n <= inline_cap:\n"
            "            inl += 1\n"
            "        else:\n"
            "            heap += 1\n"
            "            tot_bytes += 1 << n.bit_length()\n"
            "    return (inl, heap, tot_bytes)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_soa_vs_aos_cache_lines",
        "systems_patterns",
        "Data-Oriented Design: SoA vs AoS CPU Cache-Line Fetch Reduction",
        "Given `n` particle structs each containing fields `field_sizes: list[int]` (packed tightly, e.g. `[12, 12, 4, 4]` = 32B stride), `cache_line_bytes = 64`, and a hot loop touching ONLY field `hot_field_idx`, compare sequential AoS vs SoA cache lines fetched (`ceil(n * total_stride / line)` vs `ceil(n * hot_size / line)`) assuming aligned arrays (`n == 0 -> (0, 0)`).",
        "compare_aos_vs_soa_cache_lines",
        [
            "assert compare_aos_vs_soa_cache_lines(1024, [12, 12, 4, 4], 3, 64) == (512, 64)",
            "assert compare_aos_vs_soa_cache_lines(0, [8, 8], 0, 64) == (0, 0)",
            "assert compare_aos_vs_soa_cache_lines(1, [4, 28], 0, 64) == (1, 1)",
            "assert compare_aos_vs_soa_cache_lines(16, [4, 60], 0, 64) == (16, 1)",
        ],
        (
            "1. In Array-of-Structs (AoS), scanning `N` structs touches `N * sum(field_sizes)` bytes because cold sibling fields pollute every 64B cache line!\n"
            "2. In Structure-of-Arrays (SoA), packing the hot field contiguously fetches only `ceil(N * hot_size / cache_line_bytes)` cache lines (and unlocks SIMD vectorization!).\n"
            "3. Guard `n <= 0` returning `(0, 0)` cleanly.\n"
            "4. Complexity: O(|fields|) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def compare_aos_vs_soa_cache_lines(\n"
            "    n: int,\n"
            "    field_sizes: List[int],\n"
            "    hot_idx: int,\n"
            "    cache_line_bytes: int = 64,\n"
            ") -> Tuple[int, int]:\n"
            '    """Compute cache lines fetched under AoS vs SoA memory layouts."""\n'
            "    if n <= 0 or not field_sizes:\n"
            "        return (0, 0)\n"
            "    stride = sum(field_sizes)\n"
            "    hot = field_sizes[hot_idx]\n"
            "    cl = max(1, cache_line_bytes)\n"
            "    return (math.ceil((n * stride) / cl), math.ceil((n * hot) / cl))\n"
        ),
    ),
    _mk_sec_sys(
        "sys_false_sharing_cache_line_audit",
        "systems_patterns",
        "Multicore Cache False-Sharing Detector (Threads Touching Same 64B Cache Line)",
        "Given worker counter offsets `writes: list[tuple[int, int, int]]` `(thread_id, byte_offset, size_bytes)` and `line_size = 64`, identify cache-line indices `(offset // line_size .. (offset + size - 1) // line_size)` written by `>= 2` distinct threads, returning sorted offending cache-line indices.",
        "detect_false_sharing_lines",
        [
            "assert detect_false_sharing_lines([(0, 0, 8), (1, 8, 8), (2, 64, 8)], 64) == [0]",
            "assert detect_false_sharing_lines([(0, 0, 8), (1, 64, 8)], 64) == []",
            "assert detect_false_sharing_lines([(0, 0, 8), (0, 16, 8)], 64) == []",
            "assert detect_false_sharing_lines([], 64) == []",
        ],
        (
            "1. Cache coherency invalidates entire `64`-byte MESI cache lines whenever TWO DIFFERENT threads write adjacent independent variables inside the same line!\n"
            "2. Map each write's spanned cache lines `[start // line .. end // line]` to the set of writing `thread_id`s; flag lines with `len(threads) >= 2`.\n"
            "3. Multiple writes from the SAME thread (`tid=0`) share no cache contention.\n"
            "4. Complexity: O(W) time and O(L) cache-line map space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def detect_false_sharing_lines(\n"
            "    writes: List[Tuple[int, int, int]],\n"
            "    line_size: int = 64,\n"
            ") -> List[int]:\n"
            '    """Detect cache lines written by 2+ distinct threads (false sharing)."""\n'
            "    ls = max(1, line_size)\n"
            "    writers: Dict[int, Set[int]] = defaultdict(set)\n"
            "    for tid, off, sz in writes:\n"
            "        if sz <= 0:\n"
            "            continue\n"
            "        for cl in range(off // ls, (off + sz - 1) // ls + 1):\n"
            "            writers[cl].add(tid)\n"
            "    return sorted(cl for cl, tids in writers.items() if len(tids) >= 2)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_consistent_hash_virtual_nodes",
        "systems_patterns",
        "Consistent Hashing Ring with Virtual Nodes & Minimal Rebalance Assignment",
        "Using SHA-256 64-bit ring hashes, place `vnodes` virtual replicas (`f'{node}#{i}'`) per physical node onto a sorted ring and route `keys: list[str]` clockwise (`bisect_left` wrapping to `0`). Return `{key: physical_node}`.",
        "consistent_hash_route",
        [
            "r1 = consistent_hash_route(['n1','n2','n3'], 50, ['k1','k2','k3','k4']); r2 = consistent_hash_route(['n1','n2','n3','n4'], 50, ['k1','k2','k3','k4']); assert set(r1.keys()) == {'k1','k2','k3','k4'} and all(v in {'n1','n2','n3','n4'} for v in r2.values())",
            "assert consistent_hash_route([], 10, ['k1']) == {}",
            "assert consistent_hash_route(['n1'], 10, []) == {}",
            "assert consistent_hash_route(['solo'], 5, ['a','b']) == {'a':'solo', 'b':'solo'}",
        ],
        (
            "1. Compute deterministic 64-bit SHA-256 tokens `int.from_bytes(sha256(f'{node}#{i}').digest()[:8], 'big')` for each virtual node and sort the ring.\n"
            "2. Route each key via `bisect_left` on ring positions wrapping `(idx % len(ring))` back to `0`!\n"
            "3. Guard empty node lists or empty key lists cleanly.\n"
            "4. Complexity: O(N*V log(N*V) + K log(N*V)) time and O(N*V) ring space."
        ),
        (
            "import hashlib\n"
            "from bisect import bisect_left\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def consistent_hash_route(\n"
            "    nodes: List[str],\n"
            "    vnodes: int,\n"
            "    keys: List[str],\n"
            ") -> Dict[str, str]:\n"
            '    """Route keys across consistent-hashing ring with virtual nodes."""\n'
            "    if not nodes or not keys or vnodes <= 0:\n"
            "        return {}\n"
            "    def h64(s: str) -> int:\n"
            "        return int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest()[:8], 'big')\n\n"
            "    ring: List[Tuple[int, str]] = sorted((h64(f'{n}#{i}'), n) for n in nodes for i in range(vnodes))\n"
            "    pos = [p for p, _ in ring]\n"
            "    m = len(ring)\n"
            "    return {k: ring[bisect_left(pos, h64(k)) % m][1] for k in keys}\n"
        ),
    ),
    _mk_sec_sys(
        "sys_b_plus_tree_leaf_split_sim",
        "systems_patterns",
        "B+ Tree Leaf Page Split Helper (Keep Separator Key in Right Leaf)",
        "Simulate splitting an overfull sorted B+ tree leaf page `keys: list[int]` when `len(keys) > max_keys`: split at `mid = len(keys) // 2` returning `(left_leaf, right_leaf, promoted_separator)` where `promoted_separator == right_leaf[0]` (unlike B-trees, B+ trees retain the separator in the right leaf!).",
        "split_bplus_leaf",
        [
            "assert split_bplus_leaf([10, 20, 30, 40]) == ([10, 20], [30, 40], 30)",
            "assert split_bplus_leaf([1, 2, 3]) == ([1], [2, 3], 2)",
            "assert split_bplus_leaf([5, 9]) == ([5], [9], 9)",
            "assert split_bplus_leaf([10, 20, 30, 40, 50]) == ([10, 20], [30, 40, 50], 30)",
        ],
        (
            "1. B-Tree vs B+ Tree split invariant: internal nodes in B+ trees serve purely as routing guides, so every data key MUST remain present in some leaf for fast sequential range scans!\n"
            "2. Split sorted leaf slice at `mid = len(keys) // 2` into `keys[:mid]` and `keys[mid:]`, promoting `right[0]` upward to the parent index node.\n"
            "3. Handle odd and even key counts cleanly.\n"
            "4. Complexity: O(K) time and O(K) slice space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def split_bplus_leaf(keys: List[int]) -> Tuple[List[int], List[int], int]:\n"
            '    """Split B+ tree leaf page keeping separator key in right leaf for range scans."""\n'
            "    mid = len(keys) // 2\n"
            "    left = list(keys[:mid])\n"
            "    right = list(keys[mid:])\n"
            "    return (left, right, right[0])\n"
        ),
    ),
    _mk_sec_sys(
        "sys_write_ahead_log_checkpoint_recovery",
        "systems_patterns",
        "ARIES-Lite Write-Ahead Log (WAL) Recovery With Checkpoints & Uncommitted Undo",
        "Replay WAL records `[(lsn, tx_id, op, key, val)]` (`op in ('BEGIN','SET','COMMIT','ABORT')`) applying ONLY `'SET'` mutations belonging to transactions that reached `'COMMIT'` (ignoring uncommitted in-flight or `'ABORT'`ed transactions!), returning final sorted `{key: val}`.",
        "recover_wal_committed_state",
        [
            "wal = [(1,'t1','BEGIN','',''),(2,'t1','SET','a','1'),(3,'t2','BEGIN','',''),(4,'t2','SET','a','999'),(5,'t1','COMMIT','','')]; assert recover_wal_committed_state(wal) == {'a': '1'}",
            "wal = [(1,'t1','SET','x','10'),(2,'t1','ABORT','','')]; assert recover_wal_committed_state(wal) == {}",
            "assert recover_wal_committed_state([]) == {}",
            "wal = [(1,'t1','SET','k','v1'),(2,'t1','COMMIT','',''),(3,'t2','SET','k','v2'),(4,'t2','COMMIT','','')]; assert recover_wal_committed_state(wal) == {'k': 'v2'}",
        ],
        (
            "1. Crash-recovery atomicity invariant: perform an analysis pass collecting `committed_txs = {tx for _, tx, op, _, _ in wal if op == 'COMMIT'}`.\n"
            "2. Perform redo pass in exact LSN order applying `'SET'` records ONLY where `tx_id in committed_txs` so partial crashed writes and explicit aborts never corrupt durable state!\n"
            "3. Handle empty WALs and sequential updates to the same key cleanly.\n"
            "4. Complexity: O(N) time and O(N + K) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def recover_wal_committed_state(\n"
            "    wal: List[Tuple[int, str, str, str, str]],\n"
            ") -> Dict[str, str]:\n"
            '    """Replay WAL applying ONLY mutations from committed transactions in LSN order."""\n'
            "    committed = {tx for _lsn, tx, op, _k, _v in wal if op == 'COMMIT'}\n"
            "    state: Dict[str, str] = {}\n"
            "    for _lsn, tx, op, k, v in wal:\n"
            "        if op == 'SET' and tx in committed:\n"
            "            state[k] = v\n"
            "    return state\n"
        ),
    ),
    _mk_sec_sys(
        "sys_go_channel_select_round_robin",
        "systems_patterns",
        "Go-Style Channel Buffer & Priority/Fair Select Dispatcher",
        "Simulate `k` bounded Go channels (`cap >= 1` each) with `ops: list[tuple[str, int, int]]`: `('send', ch, val)` enqueues if `len < cap` (returns `True/False`), `('select', start_ch, 0)` non-blockingly polls channels cyclically starting at `start_ch` (fair Go `select` prevents channel-0 starvation!) popping the first non-empty channel's `(ch, val)` or `None`. Return list of select results.",
        "simulate_go_select_channels",
        [
            "ops = [('send',0,10),('send',1,20),('select',0,0),('select',1,0),('select',0,0)]; assert simulate_go_select_channels(2, 2, ops) == [(0,10), (1,20), None]",
            "assert simulate_go_select_channels(2, 1, [('send',0,1),('send',0,2),('select',0,0)]) == [(0, 1)]",
            "assert simulate_go_select_channels(2, 2, [('select',0,0)]) == [None]",
            "assert simulate_go_select_channels(1, 1, []) == []",
        ],
        (
            "1. Unlike naive `if len(ch0) ... elif len(ch1)`, Go's `select` polls ready cases fairly starting from rotated offset `start_ch` so lower-indexed channels cannot starve peers.\n"
            "2. Maintain `k` bounded `deque`s with explicit capacity `cap`.\n"
            "3. Return popped `(channel_idx, val)` or `None` for every `'select'` instruction.\n"
            "4. Complexity: O(N * k) time and O(k * cap) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Optional, Tuple\n\n\n"
            "def simulate_go_select_channels(\n"
            "    k: int,\n"
            "    cap: int,\n"
            "    ops: List[Tuple[str, int, int]],\n"
            ") -> List[Optional[Tuple[int, int]]]:\n"
            '    """Simulate bounded Go channels and cyclic fair non-blocking select."""\n'
            "    chs: List[Deque[int]] = [deque() for _ in range(max(1, k))]\n"
            "    m = len(chs)\n"
            "    res: List[Optional[Tuple[int, int]]] = []\n"
            "    for op, idx, val in ops:\n"
            "        if op == 'send':\n"
            "            if len(chs[idx]) < cap:\n"
            "                chs[idx].append(val)\n"
            "        elif op == 'select':\n"
            "            picked: Optional[Tuple[int, int]] = None\n"
            "            for step in range(m):\n"
            "                c = (idx + step) % m\n"
            "                if chs[c]:\n"
            "                    picked = (c, chs[c].popleft())\n"
            "                    break\n"
            "            res.append(picked)\n"
            "    return res\n"
        ),
    ),
    _mk_sec_sys(
        "sys_clock_second_chance_page_eviction",
        "systems_patterns",
        "OS Page Replacement: CLOCK (Second-Chance) Circular Buffer Policy",
        "Simulate the OS CLOCK page-replacement algorithm with `frames_cap >= 1` frames over `page_refs: list[int]`: track `(page, ref_bit)` frames and a circular `hand`. On hit, set `ref_bit = 1`; on miss with free slot, append `(page, 1)`; on full miss, sweep `hand` clearing `ref_bit = 0` on referenced pages until finding `ref_bit == 0` to replace. Return `(page_faults, final_frame_pages)`.",
        "simulate_clock_page_replacement",
        [
            "assert simulate_clock_page_replacement(3, [1, 2, 3, 1, 4]) == (4, [4, 2, 3])",
            "assert simulate_clock_page_replacement(2, [1, 2, 1, 2]) == (2, [1, 2])",
            "assert simulate_clock_page_replacement(3, []) == (0, [])",
            "assert simulate_clock_page_replacement(1, [1, 2, 1]) == (3, [1])",
        ],
        (
            "1. CLOCK approximates LRU in O(1) amortized hardware operations without maintaining linked lists on every memory read!\n"
            "2. On cache hit at slot `i`, merely flip `ref[i] = 1`; on replacement, rotate `hand = (hand + 1) % cap` giving `ref == 1` pages one second chance (`ref = 0`) and evicting the first `ref == 0` victim.\n"
            "3. Handle empty reference streams and warm-up fills cleanly.\n"
            "4. Complexity: O(N) amortized time and O(cap) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_clock_page_replacement(cap: int, refs: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Simulate OS CLOCK second-chance page replacement returning (faults, pages)."""\n'
            "    if cap <= 0 or not refs:\n"
            "        return (0, [])\n"
            "    pages: List[int] = []\n"
            "    ref_bits: List[int] = []\n"
            "    hand = 0\n"
            "    faults = 0\n"
            "    for p in refs:\n"
            "        if p in pages:\n"
            "            ref_bits[pages.index(p)] = 1\n"
            "            continue\n"
            "        faults += 1\n"
            "        if len(pages) < cap:\n"
            "            pages.append(p)\n"
            "            ref_bits.append(1)\n"
            "        else:\n"
            "            while ref_bits[hand] == 1:\n"
            "                ref_bits[hand] = 0\n"
            "                hand = (hand + 1) % cap\n"
            "            pages[hand] = p\n"
            "            ref_bits[hand] = 1\n"
            "            hand = (hand + 1) % cap\n"
            "    return (faults, pages)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_copy_on_write_fork_pages",
        "systems_patterns",
        "OS Copy-on-Write (CoW) `fork()` Memory Page Reference Tracker",
        "Simulate `n_pages` physical pages initially owned exclusively by `'parent'`, over ops: `('fork', child_id, '')` (shares all parent virtual-to-physical mappings incrementing `refcount`!), `('write', proc_id, page_idx)` (if `refcount[phys] > 1`, decrement `refcount`, allocate a fresh physical copy for `proc_id`, increment new_alloc counter!). Return `(total_cow_copies, unique_phys_pages_live)`.",
        "simulate_cow_fork",
        [
            "ops = [('fork','c1',''), ('write','c1','0'), ('write','parent','1')]; assert simulate_cow_fork(4, ops) == (2, 6)",
            "assert simulate_cow_fork(3, [('fork','c1',''), ('fork','c2','')]) == (0, 3)",
            "assert simulate_cow_fork(2, [('write','parent','0')]) == (0, 2)",
            "assert simulate_cow_fork(0, []) == (0, 0)",
        ],
        (
            "1. Copy-on-Write shares read-only physical frames across `fork()` with `O(1)` page copy (`refcount += 1`), deferring expensive physical page duplication until an actual write occurs on a shared frame (`refcount > 1`)!\n"
            "2. Once `refcount == 1`, subsequent writes mutate in place with ZERO extra copies!\n"
            "3. Handle read-only children and parent exclusive writes cleanly.\n"
            "4. Complexity: O(F * P + W) time and O(procs * P) page-table space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_cow_fork(n_pages: int, ops: List[Tuple[str, str, str]]) -> Tuple[int, int]:\n"
            '    """Simulate Copy-on-Write fork page sharing and lazy write duplication."""\n'
            "    if n_pages <= 0:\n"
            "        return (0, 0)\n"
            "    tables: Dict[str, List[int]] = {'parent': list(range(n_pages))}\n"
            "    next_phys = n_pages\n"
            "    refs: Counter[int] = Counter(tables['parent'])\n"
            "    copies = 0\n"
            "    for op, proc, arg in ops:\n"
            "        if op == 'fork':\n"
            "            tables[proc] = list(tables['parent'])\n"
            "            for ph in tables[proc]:\n"
            "                refs[ph] += 1\n"
            "        elif op == 'write':\n"
            "            vp = int(arg)\n"
            "            ph = tables[proc][vp]\n"
            "            if refs[ph] > 1:\n"
            "                refs[ph] -= 1\n"
            "                tables[proc][vp] = next_phys\n"
            "                refs[next_phys] = 1\n"
            "                next_phys += 1\n"
            "                copies += 1\n"
            "    live = sum(1 for c in refs.values() if c > 0)\n"
            "    return (copies, live)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_tar_ustar_header_checksum",
        "systems_patterns",
        "POSIX `ustar` 512-Byte Tar Header Checksum Verifier",
        "Given a 512-byte POSIX tar header block `hdr: bytes`, verify `len(hdr) == 512`, extract stored octal checksum from bytes `148..156`, recompute unsigned byte sum treating bytes `148..156` as ASCII spaces (`0x20`), and return `(valid_checksum, stripped_filename)`.",
        "verify_tar_header_checksum",
        [
            "b = bytearray(512); b[:5] = b'a.txt'; b[148:156] = b'        '; s = sum(b); b[148:156] = f'{s:06o}\\x00 '.encode(); assert verify_tar_header_checksum(bytes(b)) == (True, 'a.txt')",
            "assert verify_tar_header_checksum(b'short') == (False, '')",
            "b = bytearray(512); b[148:156] = b'000000\\x00 '; assert verify_tar_header_checksum(bytes(b)) == (False, '')",
            "assert verify_tar_header_checksum(bytes(512)) == (False, '')",
        ],
        (
            "1. POSIX `ustar` computes the checksum as the unsigned sum of all 512 bytes while the 8-byte checksum field `[148:156]` itself is filled with ASCII spaces (`32 * 8 = 256`)!\n"
            "2. Parse octal field stripping `\\x00` and spaces safely catching `ValueError` on corrupted non-octal headers.\n"
            "3. Extract null-terminated filename from `[0:100]` decoded as UTF-8/ASCII.\n"
            "4. Complexity: O(1) fixed 512-byte scan and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def verify_tar_header_checksum(hdr: bytes) -> Tuple[bool, str]:\n"
            '    """Verify 512-byte POSIX ustar tar header octal checksum."""\n'
            "    if len(hdr) != 512:\n"
            "        return (False, '')\n"
            "    raw_chk = hdr[148:156].rstrip(b'\\x00 ').decode('ascii', errors='ignore').strip()\n"
            "    if not raw_chk:\n"
            "        return (False, '')\n"
            "    try:\n"
            "        stored = int(raw_chk, 8)\n"
            "    except ValueError:\n"
            "        return (False, '')\n"
            "    computed = sum(hdr[:148]) + 8 * 32 + sum(hdr[156:])\n"
            "    name = hdr[:100].split(b'\\x00', 1)[0].decode('utf-8', errors='replace')\n"
            "    return (computed == stored, name)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_skip_list_or_treap_priority_heap",
        "systems_patterns",
        "C++20 `std::span` Zero-Copy Binary Packet Frame Reader",
        "Parse concatenated `[uint16_be payload_len][payload bytes]` network frames from `stream: bytes` using `memoryview` slicing: extract complete frames `(frames_list, unconsumed_remainder_bytes)` without copying intermediate tails until all whole frames are read.",
        "decode_length_prefixed_frames",
        [
            "assert decode_length_prefixed_frames(b'\\x00\\x02hi\\x00\\x03abc\\x00') == ([b'hi', b'abc'], b'\\x00')",
            "assert decode_length_prefixed_frames(b'\\x00\\x05ab') == ([], b'\\x00\\x05ab')",
            "assert decode_length_prefixed_frames(b'') == ([], b'')",
            "assert decode_length_prefixed_frames(b'\\x00\\x00') == ([b''], b'')",
        ],
        (
            "1. Wrap `stream` in `mv = memoryview(stream)` so header reads and partial-tail bounds checks allocate zero temporary byte slices!\n"
            "2. Loop while `pos + 2 <= len(mv)`: decode big-endian length `ln = (mv[pos] << 8) | mv[pos + 1]`, break cleanly if `pos + 2 + ln > len(mv)` (partial frame), else emit `bytes(mv[pos + 2 : pos + 2 + ln])` and advance cursor.\n"
            "3. Handle zero-length frames and 1-byte truncated length headers cleanly.\n"
            "4. Complexity: O(N) single-pass framing and O(N) output."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def decode_length_prefixed_frames(stream: bytes) -> Tuple[List[bytes], bytes]:\n"
            '    """Decode uint16-BE length-prefixed frames via memoryview zero-copy scanning."""\n'
            "    mv = memoryview(stream)\n"
            "    n = len(mv)\n"
            "    pos = 0\n"
            "    frames: List[bytes] = []\n"
            "    while pos + 2 <= n:\n"
            "        ln = (mv[pos] << 8) | mv[pos + 1]\n"
            "        if pos + 2 + ln > n:\n"
            "            break\n"
            "        frames.append(bytes(mv[pos + 2:pos + 2 + ln]))\n"
            "        pos += 2 + ln\n"
            "    return (frames, bytes(mv[pos:]))\n"
        ),
    ),
    _mk_sec_sys(
        "sys_ieee754_float32_bit_inspect",
        "systems_patterns",
        "C++20 `std::bit_cast`: Decode IEEE-754 Float32 Sign, Exponent & Mantissa Bits",
        "Using `struct.pack('>f', val)` + `struct.unpack('>I', ...)`, extract exact IEEE-754 binary32 fields `(sign_bit, raw_exponent_8b, mantissa_23b)` for any float32 value including `-0.0`, `inf`, and subnormals.",
        "decode_float32_bits",
        [
            "assert decode_float32_bits(1.0) == (0, 127, 0)",
            "assert decode_float32_bits(-0.0) == (1, 0, 0)",
            "assert decode_float32_bits(1.5) == (0, 127, 1 << 22)",
            "assert decode_float32_bits(float('inf')) == (0, 255, 0)",
        ],
        (
            "1. Reinterpret exact 32-bit IEEE-754 representation via `struct.unpack('>I', struct.pack('>f', val))[0]` — catching `-0.0`'s distinct sign bit `1` that `val == 0` hides!\n"
            "2. Bit-slice `(bits >> 31) & 1`, `(bits >> 23) & 0xFF`, and `bits & 0x7FFFFF`.\n"
            "3. Handle `inf` (`exp=255, mant=0`) and normal/subnormal values identically.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import struct\n"
            "from typing import Tuple\n\n\n"
            "def decode_float32_bits(val: float) -> Tuple[int, int, int]:\n"
            '    """Bit-cast Python float to IEEE-754 float32 (sign, exponent, mantissa)."""\n'
            "    bits = struct.unpack('>I', struct.pack('>f', val))[0]\n"
            "    return ((bits >> 31) & 1, (bits >> 23) & 0xFF, bits & 0x7FFFFF)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_endian_swap_and_crc32",
        "systems_patterns",
        "Network Frame Integrity: Pack Header + `zlib.crc32` Trailer & Verify",
        "Implement `pack_and_verify_packet(seq: int, payload: bytes, corrupt_byte_idx: int | None = None) -> tuple[bytes, bool]` packing big-endian `seq` (`>I`) + `len` (`>H`) + `payload` + `zlib.crc32(...)` (`>I`), optionally flipping bit `0x01` at `corrupt_byte_idx`, and verifying trailer CRC32 matches.",
        "pack_and_verify_packet",
        [
            "pkt, ok = pack_and_verify_packet(7, b'hello'); assert ok is True and len(pkt) == 15",
            "pkt, ok = pack_and_verify_packet(7, b'hello', corrupt_byte_idx=6); assert ok is False",
            "pkt, ok = pack_and_verify_packet(0, b''); assert ok is True and len(pkt) == 10",
            "pkt, ok = pack_and_verify_packet(1, b'abc', corrupt_byte_idx=12); assert ok is False",
        ],
        (
            "1. Construct binary frame header `struct.pack('>IH', seq, len(payload))` followed by `payload`, compute `zlib.crc32(body) & 0xFFFFFFFF`, and append `struct.pack('>I', crc)`.\n"
            "2. Optional fault-injection XORs `0x01` into any byte index to prove both payload corruption AND CRC trailer corruption fail verification!\n"
            "3. Recompute CRC32 over `buf[:-4]` and compare against unpacked `buf[-4:]`.\n"
            "4. Complexity: O(L) CRC32 time and O(L) packet space."
        ),
        (
            "import struct\n"
            "import zlib\n"
            "from typing import Optional, Tuple\n\n\n"
            "def pack_and_verify_packet(\n"
            "    seq: int,\n"
            "    payload: bytes,\n"
            "    corrupt_byte_idx: Optional[int] = None,\n"
            ") -> Tuple[bytes, bool]:\n"
            '    """Pack network frame with big-endian header and CRC32 trailer, then verify."""\n'
            "    body = struct.pack('>IH', seq, len(payload)) + payload\n"
            "    crc = zlib.crc32(body) & 0xFFFFFFFF\n"
            "    buf = bytearray(body + struct.pack('>I', crc))\n"
            "    if corrupt_byte_idx is not None and 0 <= corrupt_byte_idx < len(buf):\n"
            "        buf[corrupt_byte_idx] ^= 0x01\n"
            "    stored = struct.unpack('>I', bytes(buf[-4:]))[0]\n"
            "    actual = zlib.crc32(bytes(buf[:-4])) & 0xFFFFFFFF\n"
            "    return (bytes(buf), stored == actual)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_symlink_tar_linkname_escape",
        "security_defensive",
        "Safe Password Policy Strength & Common-Pattern Audit",
        "Evaluate candidate `password: str` against 4 defensive criteria (`min_len >= 12`, mixed uppercase + lowercase, at least 1 digit, at least 1 symbol from `'!@#$%^&*()-_=+[]{};:,.<>?'`, and NOT containing banned substring `'password'` or `'1234'` case-insensitively). Return `(ok, sorted_failed_rules)`.",
        "audit_password_policy",
        [
            "assert audit_password_policy('Str0ng!Pass#99') == (True, [])",
            "assert audit_password_policy('password1234') == (False, ['BANNED_PATTERN', 'NO_SYMBOL', 'NO_UPPER'])",
            "assert audit_password_policy('Short1!') == (False, ['TOO_SHORT'])",
            "assert audit_password_policy('') == (False, ['NO_DIGIT', 'NO_LOWER', 'NO_SYMBOL', 'NO_UPPER', 'TOO_SHORT'])",
        ],
        (
            "1. Enforce NIST-aligned minimum length (`12`), character class diversity (upper, lower, digit, symbol), and banned weak substrings (`'password'`, `'1234'`, `'qwerty'`).\n"
            "2. Evaluate all checks independently so users receive complete actionable feedback rather than stopping on the first failure.\n"
            "3. Sort failure codes deterministically.\n"
            "4. Complexity: O(L) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_password_policy(password: str) -> Tuple[bool, List[str]]:\n"
            '    """Check password against length, character class, and banned substring policies."""\n'
            "    fails: List[str] = []\n"
            "    if len(password) < 12:\n"
            "        fails.append('TOO_SHORT')\n"
            "    if not any(c.isupper() for c in password):\n"
            "        fails.append('NO_UPPER')\n"
            "    if not any(c.islower() for c in password):\n"
            "        fails.append('NO_LOWER')\n"
            "    if not any(c.isdigit() for c in password):\n"
            "        fails.append('NO_DIGIT')\n"
            "    if not any(c in '!@#$%^&*()-_=+[]{};:,.<>?' for c in password):\n"
            "        fails.append('NO_SYMBOL')\n"
            "    low = password.lower()\n"
            "    if any(b in low for b in ('password', '1234', 'qwerty')):\n"
            "        fails.append('BANNED_PATTERN')\n"
            "    fails.sort()\n"
            "    return (len(fails) == 0, fails)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_tool_allowlist_arg_validator",
        "security_defensive",
        "AI Agent Tool-Call Sandbox Guard: Command Allowlist + Shell Metachar Rejection",
        "Validate an AI agent's proposed CLI tool invocation `(exe: str, args: list[str])` against `allowed_exes: set[str]`: allow ONLY base executable names in `allowed_exes` (rejecting paths containing `'/'` or `'\\\\'`!) and reject any arg containing shell metacharacters `(';', '&', '|', '`', '$', '>', '<', '\\n')` or blocked flags `('-c', '--exec')`. Return `(permitted, reason)`.",
        "guard_agent_tool_call",
        [
            "assert guard_agent_tool_call('git', ['status', '-s'], {'git', 'pytest'}) == (True, 'OK')",
            "assert guard_agent_tool_call('/bin/sh', ['-c', 'id'], {'git'})[0] is False",
            "assert guard_agent_tool_call('git', ['status; calc'], {'git'}) == (False, 'UNSAFE_ARG')",
            "assert guard_agent_tool_call('pytest', ['-k', 'test_a'], {'git'}) == (False, 'EXE_NOT_ALLOWED')",
        ],
        (
            "1. Agent execution sandboxes must enforce exact bare binary allowlists (`exe not in allowed_exes` -> deny, automatically blocking `/bin/sh` or `./evil`).\n"
            "2. Inspect every argument for shell command separators (`; & | ` $ > < \\n \\r`) and interpreter escape flags (`-c`, `--exec`) so downstream shell/exec wrappers cannot break out!\n"
            "3. Fail closed returning clear reason tag.\n"
            "4. Complexity: O(total_arg_chars) time and O(1) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def guard_agent_tool_call(exe: str, args: List[str], allowed_exes: Set[str]) -> Tuple[bool, str]:\n"
            '    """Enforce AI agent CLI tool allowlist and reject shell metacharacters/escape flags."""\n'
            "    if '/' in exe or '\\\\' in exe or exe not in allowed_exes:\n"
            "        return (False, 'EXE_NOT_ALLOWED')\n"
            "    bad_chars = set(';&|`$><\\n\\r\\x00')\n"
            "    for a in args:\n"
            "        if a in ('-c', '--exec') or any(ch in bad_chars for ch in a):\n"
            "            return (False, 'UNSAFE_ARG')\n"
            "    return (True, 'OK')\n"
        ),
    ),
    _mk_sec_sys(
        "sys_slab_free_list_allocator",
        "systems_patterns",
        "Fixed-Block Object Pool / Slab Free-List Allocator (O(1) Alloc & Free)",
        "Simulate a pre-allocated pool of `num_slots` equal-sized object slots using an intrusive free-list stack `free_ids` (`0..num_slots-1`, popping lowest/top slot on `alloc`, pushing slot on `free` while guarding double-free!). Return `(alloc_slot_results, active_allocated_set)`.",
        "simulate_fixed_slab_pool",
        [
            "res, live = simulate_fixed_slab_pool(2, [('alloc',0),('alloc',0),('alloc',0),('free',0),('free',0),('alloc',0)]); assert res == [0, 1, -1, 0] and live == {0, 1}",
            "assert simulate_fixed_slab_pool(2, []) == ([], set())",
            "assert simulate_fixed_slab_pool(0, [('alloc',0)]) == ([-1], set())",
            "res, live = simulate_fixed_slab_pool(2, [('free', 99)]); assert res == [] and live == set()",
        ],
        (
            "1. Pre-populate `free_stack = list(reversed(range(num_slots)))` so slot `0` allocates first in O(1) via `.pop()`.\n"
            "2. Maintain `in_use: set[int]` so double-free (`free` on already-free slot) or invalid out-of-range slot frees are rejected safely without corrupting the free list!\n"
            "3. Return `-1` cleanly when pool capacity is exhausted.\n"
            "4. Complexity: O(N) total time (`O(1)` per op) and O(num_slots) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def simulate_fixed_slab_pool(\n"
            "    num_slots: int,\n"
            "    ops: List[Tuple[str, int]],\n"
            ") -> Tuple[List[int], Set[int]]:\n"
            '    """Simulate O(1) fixed-size slab object pool guarding double-frees."""\n'
            "    free = list(reversed(range(max(0, num_slots))))\n"
            "    live: Set[int] = set()\n"
            "    allocs: List[int] = []\n"
            "    for op, arg in ops:\n"
            "        if op == 'alloc':\n"
            "            if not free:\n"
            "                allocs.append(-1)\n"
            "            else:\n"
            "                slot = free.pop()\n"
            "                live.add(slot)\n"
            "                allocs.append(slot)\n"
            "        elif op == 'free':\n"
            "            if arg in live:\n"
            "                live.remove(arg)\n"
            "                free.append(arg)\n"
            "    return (allocs, live)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_constant_time_prefix_padding_compare",
        "security_defensive",
        "Constant-Time API Key Prefix Router & HMAC Secret Digest Compare",
        "Look up an API key `raw_key: str` formatted `'<key_id>.<secret>'` against `key_store: dict[str, str]` (`key_id -> expected_sha256_hex_of_secret`): ALWAYS hash `secret` with SHA-256 even when `key_id` is absent (mitigating timing side-channels!), then compare hex digest via `hmac.compare_digest`.",
        "verify_api_key_constant_time",
        [
            "import hashlib; st = {'k1': hashlib.sha256(b'sec1').hexdigest()}; assert verify_api_key_constant_time('k1.sec1', st) is True",
            "import hashlib; st = {'k1': hashlib.sha256(b'sec1').hexdigest()}; assert verify_api_key_constant_time('k1.wrong', st) is False",
            "assert verify_api_key_constant_time('missing.sec', {}) is False",
            "assert verify_api_key_constant_time('no_dot', {}) is False",
        ],
        (
            "1. Returning early before hashing when `key_id` is missing leaks valid `key_id` existence via timing differences.\n"
            "2. Always hash `secret` with SHA-256 and execute `hmac.compare_digest(actual_digest, expected)` (falling back to a dummy `'0'*64` hex string when `key_id` is absent, tracking `found = key_id in key_store`).\n"
            "3. Handle malformed tokens lacking `'.'` cleanly.\n"
            "4. Complexity: O(L) SHA-256 time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Dict\n\n\n"
            "def verify_api_key_constant_time(raw_key: str, key_store: Dict[str, str]) -> bool:\n"
            '    """Verify key_id.secret against stored SHA-256 digests with dummy-hash timing uniformity."""\n'
            "    if '.' not in raw_key:\n"
            "        return False\n"
            "    kid, sec = raw_key.split('.', 1)\n"
            "    actual = hashlib.sha256(sec.encode('utf-8')).hexdigest()\n"
            "    expected = key_store.get(kid, '0' * 64)\n"
            "    ok = hmac.compare_digest(actual, expected)\n"
            "    return bool(ok and kid in key_store)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_write_buffer_coalesce_iovec",
        "systems_patterns",
        "Vectored I/O (`writev` / Scatter-Gather) Chunk Coalescer",
        "Given outgoing byte buffers `chunks: list[bytes]` and `max_batch_bytes >= 1`, coalesce consecutive non-empty buffers into single `bytes` writes without splitting individual chunks unless a single chunk exceeds `max_batch_bytes` (which emits on its own). Return `list[bytes]`.",
        "coalesce_iovec_buffers",
        [
            "assert coalesce_iovec_buffers([b'ab', b'cd', b'efg', b'h'], 5) == [b'abcd', b'efgh']",
            "assert coalesce_iovec_buffers([b'123456', b'xy'], 4) == [b'123456', b'xy']",
            "assert coalesce_iovec_buffers([b'', b'a', b''], 10) == [b'a']",
            "assert coalesce_iovec_buffers([], 10) == []",
        ],
        (
            "1. Coalescing small adjacent socket buffers reduces syscalls (`writev` / TCP Nagle synergy) while respecting MTU/buffer cap `max_batch_bytes`.\n"
            "2. Skip empty `b''` buffers, accumulate into `cur = bytearray()`, and flush whenever `cur` is non-empty and `len(cur) + len(ch) > max_batch_bytes`.\n"
            "3. Handle oversized single buffers cleanly as standalone flushes.\n"
            "4. Complexity: O(total_bytes) time and O(total_bytes) space."
        ),
        (
            "from typing import List\n\n\n"
            "def coalesce_iovec_buffers(chunks: List[bytes], max_batch_bytes: int) -> List[bytes]:\n"
            '    """Coalesce adjacent non-empty byte chunks up to max_batch_bytes per write."""\n'
            "    out: List[bytes] = []\n"
            "    cur = bytearray()\n"
            "    cap = max(1, max_batch_bytes)\n"
            "    for ch in chunks:\n"
            "        if not ch:\n"
            "            continue\n"
            "        if cur and len(cur) + len(ch) > cap:\n"
            "            out.append(bytes(cur))\n"
            "            cur.clear()\n"
            "        cur.extend(ch)\n"
            "    if cur:\n"
            "        out.append(bytes(cur))\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sys_bitmap_free_allocator_ffs",
        "systems_patterns",
        "Bitset Free-Block Allocator (Find First Clear Bit Over Integer Words)",
        "Manage `num_blocks` (`1..64`) packed inside a single 64-bit integer `bitmap = 0` (`1 = allocated, 0 = free`) over ops `('alloc', 0)` (allocates lowest free block index or `-1`), `('free', idx)` (clears bit `idx`). Return list of allocation results.",
        "simulate_bitset_allocator",
        [
            "assert simulate_bitset_allocator(3, [('alloc',0),('alloc',0),('free',0),('alloc',0),('alloc',0),('alloc',0)]) == [0, 1, 0, 2, -1]",
            "assert simulate_bitset_allocator(2, []) == []",
            "assert simulate_bitset_allocator(0, [('alloc',0)]) == [-1]",
            "assert simulate_bitset_allocator(4, [('free', 10), ('alloc', 0)]) == [0]",
        ],
        (
            "1. Finding the lowest zero bit in `bitmap` is finding the lowest set bit of `~bitmap`: `free_bit = (~bitmap) & -(~bitmap)` in exact O(1) CPU instructions (`tzcnt`)!\n"
            "2. Mask `~bitmap` with `full_mask = (1 << num_blocks) - 1` so bits `>= num_blocks` never leak; if `avail == 0`, return `-1`.\n"
            "3. Guard out-of-range `free` indices cleanly.\n"
            "4. Complexity: O(N) ops (`O(1)` bit manipulation per op) and O(1) state."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_bitset_allocator(num_blocks: int, ops: List[Tuple[str, int]]) -> List[int]:\n"
            '    """Allocate and free block IDs in O(1) using integer bitmask lowest-zero-bit trick."""\n'
            "    nb = max(0, num_blocks)\n"
            "    full_mask = (1 << nb) - 1\n"
            "    used = 0\n"
            "    out: List[int] = []\n"
            "    for op, arg in ops:\n"
            "        if op == 'alloc':\n"
            "            free_bits = (~used) & full_mask\n"
            "            if free_bits == 0:\n"
            "                out.append(-1)\n"
            "            else:\n"
            "                lsb = free_bits & -free_bits\n"
            "                idx = lsb.bit_length() - 1\n"
            "                used |= lsb\n"
            "                out.append(idx)\n"
            "        elif op == 'free' and 0 <= arg < nb:\n"
            "            used &= ~(1 << arg)\n"
            "    return out\n"
        ),
    ),
    _mk_sec_sys(
        "sec_json_depth_and_key_limit_guard",
        "security_defensive",
        "API Payload DoS Guard: Bound JSON Nesting Depth & Total Node Count",
        "Given parsed JSON object `obj: Any`, `max_depth: int`, and `max_nodes: int`, walk iteratively (avoiding Python `RecursionError` on 10,000-deep arrays!) counting total visited nodes and maximum nesting depth. Return `(safe, actual_depth, actual_nodes)` where `safe = depth <= max_depth and nodes <= max_nodes`.",
        "audit_json_complexity_guard",
        [
            "assert audit_json_complexity_guard({'a':[1,{'b':2}]}, 5, 20) == (True, 4, 5)",
            "assert audit_json_complexity_guard([[[[1]]]], 3, 20) == (False, 5, 5)",
            "assert audit_json_complexity_guard([1, 2, 3, 4], 5, 4) == (False, 2, 5)",
            "assert audit_json_complexity_guard(42, 1, 1) == (True, 1, 1)",
        ],
        (
            "1. An iterative explicit stack MUST be used rather than recursion — otherwise a maliciously nested `[[[...]]]` payload crashes the worker with `RecursionError` before the depth check finishes!\n"
            "2. Push `(node, 1)` on an explicit stack; track `max_d` and `cnt`, pushing child values at `d + 1`.\n"
            "3. Short-circuit cleanly or report exact `(safe, max_d, cnt)`.\n"
            "4. Complexity: O(nodes) time and O(nodes) explicit stack space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def audit_json_complexity_guard(obj: Any, max_depth: int, max_nodes: int) -> Tuple[bool, int, int]:\n"
            '    """Iteratively measure JSON nesting depth and total nodes to block stack/DoS bombs."""\n'
            "    stk: List[Tuple[Any, int]] = [(obj, 1)]\n"
            "    peak_d = 0\n"
            "    nodes = 0\n"
            "    while stk:\n"
            "        cur, d = stk.pop()\n"
            "        nodes += 1\n"
            "        if d > peak_d:\n"
            "            peak_d = d\n"
            "        if isinstance(cur, dict):\n"
            "            for v in cur.values():\n"
            "                stk.append((v, d + 1))\n"
            "        elif isinstance(cur, list):\n"
            "            for v in cur:\n"
            "                stk.append((v, d + 1))\n"
            "    return (peak_d <= max_depth and nodes <= max_nodes, peak_d, nodes)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_priority_inversion_inheritance",
        "systems_patterns",
        "RTOS Priority Inheritance Protocol: Compute Effective Thread Priority",
        "Given base thread priorities `base_prio: dict[str, int]` (higher int = higher priority), lock owners `held_by: dict[str, str]` (`mutex -> owner_thread`), and blocked waiters `waiting_on: dict[str, str]` (`thread -> mutex`), propagate priority inheritance iteratively (`owner` inherits `max(eff[waiter])`) even across transitive chains (`T_high -> M1 -> T_med -> M2 -> T_low`). Return `{thread: effective_prio}`.",
        "compute_inherited_priorities",
        [
            "bp = {'low':1,'med':5,'high':10}; held = {'m1':'low','m2':'med'}; wait = {'med':'m1','high':'m2'}; assert compute_inherited_priorities(bp, held, wait) == {'low':10,'med':10,'high':10}",
            "assert compute_inherited_priorities({'t1':3,'t2':8}, {'m':'t1'}, {}) == {'t1':3,'t2':8}",
            "assert compute_inherited_priorities({}, {}, {}) == {}",
            "bp = {'a':2,'b':9}; held = {'m':'a'}; wait = {'b':'m'}; assert compute_inherited_priorities(bp, held, wait)['a'] == 9",
        ],
        (
            "1. Without Priority Inheritance, a medium-priority preemptor starves `T_low` holding `M1`, indirectly starving `T_high` (classic Mars Pathfinder bug!).\n"
            "2. Build waiter-to-holder edges `waiter -> held_by[waiting_on[waiter]]` and iterate fixed-point relaxation up to `len(base_prio)` times (safe even on deadlock cycles!), updating `eff[owner] = max(eff[owner], eff[waiter])`.\n"
            "3. Handle uncontended mutexes and empty thread maps cleanly.\n"
            "4. Complexity: O(V * E) worst-case relaxation and O(V) space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def compute_inherited_priorities(\n"
            "    base_prio: Dict[str, int],\n"
            "    held_by: Dict[str, str],\n"
            "    waiting_on: Dict[str, str],\n"
            ") -> Dict[str, int]:\n"
            '    """Compute RTOS transitive priority inheritance across mutex wait chains."""\n'
            "    eff = dict(base_prio)\n"
            "    if not eff:\n"
            "        return eff\n"
            "    for _ in range(len(eff)):\n"
            "        changed = False\n"
            "        for waiter, mtx in waiting_on.items():\n"
            "            owner = held_by.get(mtx)\n"
            "            if owner in eff and waiter in eff and eff[waiter] > eff[owner]:\n"
            "                eff[owner] = eff[waiter]\n"
            "                changed = True\n"
            "        if not changed:\n"
            "            break\n"
            "    return eff\n"
        ),
    ),
    _mk_sec_sys(
        "sec_unicode_homoglyph_confusable_check",
        "security_defensive",
        "Domain Spoofing Defense: Detect Mixed-Script Latin/Cyrillic IDN Homoglyphs",
        "Detect mixed-script homoglyph domain attacks (e.g. `'gооgle.com'` containing Cyrillic `'о' U+043E` alongside ASCII Latin): inspect labels in `domain: str`, classify characters as `'ASCII_LATIN'`, `'CYRILLIC'`, `'GREEK'`, or `'OTHER'`, and return `(is_mixed_spoof, sorted_non_ascii_codepoints)` when BOTH ASCII letters and Cyrillic/Greek lookalikes appear.",
        "detect_mixed_script_homoglyph",
        [
            "assert detect_mixed_script_homoglyph('g\\u043eogle.com') == (True, ['U+043E'])",
            "assert detect_mixed_script_homoglyph('google.com') == (False, [])",
            "assert detect_mixed_script_homoglyph('\\u043f\\u0440\\u0438\\u0432\\u0435\\u0442.\\u0440\\u0444') == (False, ['U+0432','U+0435','U+0438','U+043F','U+0440','U+0442','U+0444'])",
            "assert detect_mixed_script_homoglyph('') == (False, [])",
        ],
        (
            "1. Pure Cyrillic domains (`привет.ru`) are legitimate IDNs, whereas mixing ASCII Latin letters with Cyrillic (`U+0400..U+04FF`) or Greek (`U+0370..U+03FF`) within a domain signals a visual phishing spoof!\n"
            "2. Scan codepoints collecting `has_latin` (`'a'..'z'`, `'A'..'Z'`) and `non_ascii` confusable codepoints (`CYR` / `GRK`), flagging `has_latin and bool(confusables)`.\n"
            "3. Handle pure-ASCII and empty inputs cleanly.\n"
            "4. Complexity: O(L log L) time and O(L) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def detect_mixed_script_homoglyph(domain: str) -> Tuple[bool, List[str]]:\n"
            '    """Detect mixed ASCII-Latin + Cyrillic/Greek homoglyph domain spoofing."""\n'
            "    has_latin = False\n"
            "    susp: Set[str] = set()\n"
            "    for ch in domain:\n"
            "        cp = ord(ch)\n"
            "        if (65 <= cp <= 90) or (97 <= cp <= 122):\n"
            "            has_latin = True\n"
            "        elif (0x0400 <= cp <= 0x04FF) or (0x0370 <= cp <= 0x03FF):\n"
            "            susp.add(f'U+{cp:04X}')\n"
            "    return (has_latin and len(susp) > 0, sorted(susp))\n"
        ),
    ),
    _mk_sec_sys(
        "sec_http_host_header_injection_check",
        "security_defensive",
        "HTTP Host-Header & CRLF Response-Splitting Injection Validator",
        "Validate incoming HTTP `host` header against `trusted_hosts: set[str]` and reject CRLF injection (`\\r`, `\\n`), whitespace, userinfo `@`, or untrusted ports/hosts. Also validate `header_val` for CRLF splitting. Return `(safe, normalized_host)`.",
        "validate_http_host_header",
        [
            "assert validate_http_host_header('API.Example.com:443', {'api.example.com'}) == (True, 'api.example.com')",
            "assert validate_http_host_header('api.example.com\\r\\nX-Injected: 1', {'api.example.com'}) == (False, '')",
            "assert validate_http_host_header('api.example.com@evil.com', {'api.example.com'}) == (False, '')",
            "assert validate_http_host_header('', {'api.example.com'}) == (False, '')",
        ],
        (
            "1. Fail-closed checks for control characters (`\\r`, `\\n`, `\\x00`, spaces) and `@` authority spoofing BEFORE splitting port suffixes.\n"
            "2. Strip optional numeric port `:443` (validating digits!), lowercase host, and match exact membership in lowercased `trusted_hosts`.\n"
            "3. Reject empty headers or multi-host comma injection cleanly.\n"
            "4. Complexity: O(L) time and O(1) space."
        ),
        (
            "from typing import Set, Tuple\n\n\n"
            "def validate_http_host_header(raw_host: str, trusted_hosts: Set[str]) -> Tuple[bool, str]:\n"
            '    """Validate HTTP Host header against CRLF, @-spoofing, and trusted allowlist."""\n'
            "    if not raw_host or any(ord(c) <= 32 for c in raw_host) or '@' in raw_host or ',' in raw_host:\n"
            "        return (False, '')\n"
            "    host_part = raw_host\n"
            "    if ':' in raw_host:\n"
            "        host_part, port = raw_host.split(':', 1)\n"
            "        if not port.isdigit():\n"
            "            return (False, '')\n"
            "    norm = host_part.lower()\n"
            "    if norm in {h.lower() for h in trusted_hosts}:\n"
            "        return (True, norm)\n"
            "    return (False, '')\n"
        ),
    ),
    _mk_sec_sys(
        "sys_simd_popcount_hamming_index",
        "systems_patterns",
        "Binary Hamming-Distance Vector Index Search (Top-K Nearest 64-Bit Signatures)",
        "Given 64-bit binary embedding signatures `corpus: list[tuple[str, int]]` `(doc_id, sig_u64)`, `query_sig: int`, and `k >= 1`, rank documents by exact bit Hamming distance `(a ^ b).bit_count()` breaking ties by `doc_id`, returning top `k` `[(doc_id, hamming_dist)]`.",
        "knn_binary_hamming",
        [
            "c = [('a',0b1111),('b',0b1100),('c',0b0000)]; assert knn_binary_hamming(c, 0b1110, 2) == [('a',1),('b',1)]",
            "assert knn_binary_hamming([], 0, 3) == []",
            "assert knn_binary_hamming([('x', 5)], 5, 0) == []",
            "assert knn_binary_hamming([('z', 0b10101)], 0b10101, 1) == [('z', 0)]",
        ],
        (
            "1. Binary quantization stores 64-dim embeddings in one 8-byte integer where cosine similarity maps directly to XOR + `bit_count()`!\n"
            "2. Use Python 3.10+ native `int.bit_count()` (`popcnt`) on `(sig ^ query_sig) & 0xFFFFFFFFFFFFFFFF` and sort by `(dist, doc_id)` (or `heapq.nsmallest` for `k << N`).\n"
            "3. Guard `k <= 0` and empty corpora cleanly.\n"
            "4. Complexity: O(N log k) time and O(k) heap space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def knn_binary_hamming(corpus: List[Tuple[str, int]], query_sig: int, k: int) -> List[Tuple[str, int]]:\n"
            '    """Find k-nearest 64-bit binary signatures by XOR bit_count Hamming distance."""\n'
            "    if not corpus or k <= 0:\n"
            "        return []\n"
            "    mask = 0xFFFFFFFFFFFFFFFF\n"
            "    q = query_sig & mask\n"
            "    scored = [(((sig & mask) ^ q).bit_count(), did) for did, sig in corpus]\n"
            "    return [(did, dist) for dist, did in heapq.nsmallest(k, scored)]\n"
        ),
    ),
    _mk_sec_sys(
        "sys_write_combining_dirty_bitmap_pages",
        "systems_patterns",
        "Dirty-Page Bitmap Coalescer: Merge Contiguous Dirty Page Spans for Flush",
        "Given dirty 4KB page indices `dirty_pages: list[int]` (possibly out of order and duplicated) and `max_io_pages >= 1`, deduplicate and sort dirty pages, then group contiguous page runs into `(start_page, page_count)` disk flush extents capped at `max_io_pages` per I/O.",
        "coalesce_dirty_page_extents",
        [
            "assert coalesce_dirty_page_extents([5, 1, 2, 3, 2, 4, 8], 3) == [(1, 3), (4, 2), (8, 1)]",
            "assert coalesce_dirty_page_extents([], 4) == []",
            "assert coalesce_dirty_page_extents([7, 7], 4) == [(7, 1)]",
            "assert coalesce_dirty_page_extents([0, 1, 2], 1) == [(0, 1), (1, 1), (2, 1)]",
        ],
        (
            "1. Sorting & deduplicating dirty page indices (`sorted(set(dirty_pages))`) turns random dirty writes into sequential contiguous disk extents!\n"
            "2. Walk sorted pages extending current run `(start, cnt)` while `p == start + cnt` AND `cnt < max_io_pages` (enforcing hardware max scatter-gather transfer size!).\n"
            "3. Handle empty dirty sets and `max_io_pages == 1` cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) extent space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def coalesce_dirty_page_extents(dirty_pages: List[int], max_io_pages: int) -> List[Tuple[int, int]]:\n"
            '    """Sort, deduplicate, and merge contiguous dirty pages into bounded I/O extents."""\n'
            "    if not dirty_pages:\n"
            "        return []\n"
            "    cap = max(1, max_io_pages)\n"
            "    pages = sorted(set(dirty_pages))\n"
            "    extents: List[Tuple[int, int]] = []\n"
            "    start = pages[0]\n"
            "    cnt = 1\n"
            "    for p in pages[1:]:\n"
            "        if p == start + cnt and cnt < cap:\n"
            "            cnt += 1\n"
            "        else:\n"
            "            extents.append((start, cnt))\n"
            "            start = p\n"
            "            cnt = 1\n"
            "    extents.append((start, cnt))\n"
            "    return extents\n"
        ),
    ),
    _mk_sec_sys(
        "sec_audit_jwt_secrets_entropy_and_mask",
        "security_defensive",
        "Secret Quality Gate: Shannon Entropy Bits/Char & Length Validator",
        "Verify candidate signing secrets `secret: str`: compute Shannon entropy `H = -sum(p * log2(p))` across characters and require `len(secret) >= min_len` AND `H >= min_entropy` (rejecting low-entropy secrets like `'aaaaaaaaaaaaaaaaaaaa'` or `'123412341234'`). Return `(passed, round(entropy, 3))`.",
        "check_secret_entropy",
        [
            "ok, ent = check_secret_entropy('xK9#mP2$vL8@qR5!wZ3&', 16, 3.5); assert ok is True and ent >= 3.5",
            "ok, ent = check_secret_entropy('aaaaaaaaaaaaaaaaaaaa', 16, 3.0); assert ok is False and ent == 0.0",
            "ok, _ = check_secret_entropy('short', 12, 1.0); assert ok is False",
            "assert check_secret_entropy('', 1, 0.0) == (False, 0.0)",
        ],
        (
            "1. Compute character frequency probabilities `p = cnt / n` and sum `-p * math.log2(p)` across distinct symbols.\n"
            "2. Check `len(secret) >= min_len` AND `entropy + 1e-12 >= min_entropy` so repeated single-character strings (`entropy = 0.0`) fail immediately.\n"
            "3. Guard empty strings (`(False, 0.0)`) cleanly.\n"
            "4. Complexity: O(L) time and O(alphabet) space."
        ),
        (
            "import math\n"
            "from collections import Counter\n"
            "from typing import Tuple\n\n\n"
            "def check_secret_entropy(secret: str, min_len: int = 16, min_entropy: float = 3.0) -> Tuple[bool, float]:\n"
            '    """Validate secret string meets minimum length and Shannon entropy threshold."""\n'
            "    n = len(secret)\n"
            "    if n == 0:\n"
            "        return (False, 0.0)\n"
            "    counts = Counter(secret)\n"
            "    ent = -sum((c / n) * math.log2(c / n) for c in counts.values())\n"
            "    return (n >= min_len and ent + 1e-12 >= min_entropy, round(ent, 3))\n"
        ),
    ),
    _mk_sec_sys(
        "sys_elf_or_pe_section_overlap_check",
        "systems_patterns",
        "Binary Linker Section Auditor: Detect Virtual Address Overlaps & Unaligned Bases",
        "Given linker section specs `[(name, vaddr, size, align)]`, verify each `align` is a positive power of 2, each `vaddr % align == 0`, and no two non-empty sections `[vaddr, vaddr + size)` overlap in virtual memory! Return `(valid, sorted_error_tags)`.",
        "audit_binary_sections",
        [
            "assert audit_binary_sections([('.text',0x1000,0x400,0x1000),('.data',0x2000,0x200,0x1000)]) == (True, [])",
            "assert audit_binary_sections([('.text',0x1000,0x1200,0x1000),('.data',0x2000,0x100,0x1000)]) == (False, ['OVERLAP:.data:.text'])",
            "assert audit_binary_sections([('.bad',0x1004,0x100,0x1000)]) == (False, ['UNALIGNED:.bad'])",
            "assert audit_binary_sections([]) == (True, [])",
        ],
        (
            "1. Validate per-section alignment: `align > 0 and (align & (align - 1)) == 0` and `(vaddr % align) == 0`.\n"
            "2. Sort non-empty sections (`size > 0`) by `(vaddr, name)` and scan adjacent pairs `(prev, curr)`: virtual regions overlap iff `curr.vaddr < prev.vaddr + prev.size`!\n"
            "3. Emit canonical sorted tags (`OVERLAP:a:b`, `UNALIGNED:name`).\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_binary_sections(sections: List[Tuple[str, int, int, int]]) -> Tuple[bool, List[str]]:\n"
            '    """Audit binary linker sections for alignment and virtual address overlaps."""\n'
            "    errs: List[str] = []\n"
            "    active: List[Tuple[int, int, str]] = []\n"
            "    for name, va, sz, al in sections:\n"
            "        if al <= 0 or (al & (al - 1)) != 0 or (va % al) != 0:\n"
            "            errs.append(f'UNALIGNED:{name}')\n"
            "        if sz > 0:\n"
            "            active.append((va, va + sz, name))\n"
            "    active.sort()\n"
            "    for i in range(1, len(active)):\n"
            "        ps, pe, pn = active[i - 1]\n"
            "        cs, _ce, cn = active[i]\n"
            "        if cs < pe:\n"
            "            a, b = sorted((pn, cn))\n"
            "            errs.append(f'OVERLAP:{a}:{b}')\n"
            "    errs.sort()\n"
            "    return (len(errs) == 0, errs)\n"
        ),
    ),
    _mk_sec_sys(
        "sec_cookie_flag_hardening_check",
        "security_defensive",
        "HTTP `Set-Cookie` Security Attribute Auditor (`HttpOnly`, `Secure`, `SameSite`)",
        "Parse a `Set-Cookie` header string `header: str` for sensitive session cookies: verify presence of `HttpOnly`, `Secure`, and valid `SameSite=Strict` or `SameSite=Lax` (rejecting `SameSite=None` without `Secure` or missing flags). Return `(hardened: bool, missing_flags_sorted)`.",
        "audit_set_cookie_flags",
        [
            "assert audit_set_cookie_flags('sid=abc; Path=/; HttpOnly; Secure; SameSite=Lax') == (True, [])",
            "assert audit_set_cookie_flags('sid=abc; Path=/') == (False, ['MISSING_HTTPONLY', 'MISSING_SAMESITE', 'MISSING_SECURE'])",
            "assert audit_set_cookie_flags('sid=abc; Secure; HttpOnly; SameSite=None') == (False, ['WEAK_SAMESITE'])",
            "assert audit_set_cookie_flags('') == (False, ['MISSING_HTTPONLY', 'MISSING_SAMESITE', 'MISSING_SECURE'])",
        ],
        (
            "1. Split attributes on `';'` skipping the initial `name=value` pair and normalize attribute tokens case-insensitively.\n"
            "2. Check `'httponly'` and `'secure'` flags directly, plus `'samesite=...'` (allowing `'strict'` or `'lax'`; flagging missing or `'none'`).\n"
            "3. Return deterministic sorted missing/weak attribute codes.\n"
            "4. Complexity: O(L) time and O(A) attribute map space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_set_cookie_flags(header: str) -> Tuple[bool, List[str]]:\n"
            '    """Audit Set-Cookie header for HttpOnly, Secure, and safe SameSite settings."""\n'
            "    parts = [p.strip() for p in header.split(';')[1:] if p.strip()]\n"
            "    flags = set()\n"
            "    samesite = ''\n"
            "    for p in parts:\n"
            "        low = p.lower()\n"
            "        if '=' in low:\n"
            "            k, _, v = low.partition('=')\n"
            "            if k.strip() == 'samesite':\n"
            "                samesite = v.strip()\n"
            "        else:\n"
            "            flags.add(low)\n"
            "    errs: List[str] = []\n"
            "    if 'httponly' not in flags:\n"
            "        errs.append('MISSING_HTTPONLY')\n"
            "    if 'secure' not in flags:\n"
            "        errs.append('MISSING_SECURE')\n"
            "    if not samesite:\n"
            "        errs.append('MISSING_SAMESITE')\n"
            "    elif samesite not in ('strict', 'lax'):\n"
            "        errs.append('WEAK_SAMESITE')\n"
            "    errs.sort()\n"
            "    return (len(errs) == 0, errs)\n"
        ),
    ),
    _mk_sec_sys(
        "sys_skip_zero_copy_ring_log_compactor",
        "systems_patterns",
        "Circular Flight-Recorder Buffer With Fixed Age Window & Byte-Cap Eviction",
        "Simulate a ShadowPlay-style rolling ring buffer holding `(ts_ms, event_id, byte_size)` events with `window_ms` age cap and `max_bytes` total size cap: on each new arrival `(ts, eid, sz)`, append event, evict oldest entries while `ts - oldest_ts > window_ms` OR `total_bytes > max_bytes` (unless only the newest event itself exceeds `max_bytes`, wait: reject if `sz > max_bytes`, else evict old until `<= max_bytes`). Return surviving `[event_id]`.",
        "simulate_shadowplay_ring",
        [
            "ev = [(0,'e1',40),(20,'e2',40),(50,'e3',40),(65,'e4',30)]; assert simulate_shadowplay_ring(ev, 60, 100) == ['e3', 'e4']",
            "assert simulate_shadowplay_ring([(0,'big',200)], 60, 100) == []",
            "assert simulate_shadowplay_ring([], 60, 100) == []",
            "assert simulate_shadowplay_ring([(0,'a',50),(10,'b',50)], 10, 100) == ['a', 'b']",
        ],
        (
            "1. Dual-constraint ring eviction invariant: whenever `ts_now` advances, drop head entries with `ts_now - head_ts > window_ms` first, then drop head entries while `cur_bytes + new_sz > max_bytes`.\n"
            "2. Reject single oversized frames (`new_sz > max_bytes`) cleanly without wiping healthy prior events!\n"
            "3. Handle exact age boundary `ts_now - head_ts == window_ms` (retained!) cleanly.\n"
            "4. Complexity: O(N) amortized deque operations and O(K) ring space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def simulate_shadowplay_ring(\n"
            "    events: List[Tuple[int, str, int]],\n"
            "    window_ms: int,\n"
            "    max_bytes: int,\n"
            ") -> List[str]:\n"
            '    """Simulate ShadowPlay age-windowed and byte-bounded rolling event ring buffer."""\n'
            "    buf: Deque[Tuple[int, str, int]] = deque()\n"
            "    used = 0\n"
            "    for ts, eid, sz in events:\n"
            "        while buf and ts - buf[0][0] > window_ms:\n"
            "            _ots, _oe, osz = buf.popleft()\n"
            "            used -= osz\n"
            "        if sz > max_bytes:\n"
            "            continue\n"
            "        while buf and used + sz > max_bytes:\n"
            "            _ots, _oe, osz = buf.popleft()\n"
            "            used -= osz\n"
            "        buf.append((ts, eid, sz))\n"
            "        used += sz\n"
            "    return [eid for _ts, eid, _sz in buf]\n"
        ),
    ),
]
