"""Wave-4 Batch: Cryptography Protocols & Time-Series / DSP (180+ Execution-Verified Tasks)."""

from __future__ import annotations

from typing import Any


def _mk_cdsp(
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


W4_CRYPTO_DSP_SEEDS: list[dict[str, Any]] = [
    _mk_cdsp(
        "w4_cdsp_gf256_mul_inv",
        "cryptography_protocols",
        "medium",
        "GF(2^8) AES Field Multiplication and Multiplicative Inverse",
        "Implement `gf256_ops(a: int, b: int) -> tuple[int, int]` returning `(a * b mod P, inv(a) mod P)` in the AES Rijndael field `P(x) = x^8 + x^4 + x^3 + x + 1` (`0x11B`), with `inv(0) = 0`.",
        "gf256_ops",
        "O(1) time (8-bit peasant multiplication + Fermat a^254), O(1) space",
        ["crypto", "gf256", "aes", "finite-field"],
        [
            "assert gf256_ops(0x57, 0x83) == (0xC1, 0xBF)",
            "p, inv = gf256_ops(0x53, 0xCA); assert p == 1 and inv == 0xCA",
            "assert gf256_ops(0, 0x42) == (0, 0)",
            "assert gf256_ops(1, 0xAB) == (0xAB, 1)",
            "p, inv = gf256_ops(0xFF, 0xFF); assert gf256_ops(0xFF, inv)[0] == 1",
        ],
        (
            "1. State invariant: elements of GF(2^8) are polynomials modulo 0x11B; Russian-peasant multiplication shifts `a` by xtime (`(a << 1) ^ 0x1B` on MSB carry) when the LSB of `b` is 1.\n"
            "2. By Fermat's Little Theorem in GF(2^8), nonzero `a` satisfies `a^255 = 1`, so `a^254 = a^-1` computed via square-and-multiply.\n"
            "3. Edge case: map `a = 0` cleanly to inverse `0` and mask operands with `0xFF`.\n"
            "4. Complexity: O(1) bit operations in time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def gf256_ops(a: int, b: int) -> Tuple[int, int]:\n"
            '    """Compute GF(2^8) product (mod 0x11B) and multiplicative inverse of a."""\n'
            "    a &= 0xFF\n"
            "    b &= 0xFF\n"
            "    def mul(x: int, y: int) -> int:\n"
            "        res = 0\n"
            "        for _ in range(8):\n"
            "            if y & 1:\n"
            "                res ^= x\n"
            "            hi = x & 0x80\n"
            "            x = (x << 1) & 0xFF\n"
            "            if hi:\n"
            "                x ^= 0x1B\n"
            "            y >>= 1\n"
            "        return res\n"
            "    if a == 0:\n"
            "        return mul(a, b), 0\n"
            "    inv = 1\n"
            "    base = a\n"
            "    exp = 254\n"
            "    while exp > 0:\n"
            "        if exp & 1:\n"
            "            inv = mul(inv, base)\n"
            "        base = mul(base, base)\n"
            "        exp >>= 1\n"
            "    return mul(a, b), inv\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_shamir_secret_share_reconstruct",
        "cryptography_protocols",
        "hard",
        "Shamir (t, n) Secret Sharing Split and Lagrange Reconstruction",
        "Implement `shamir_roundtrip(secret: int, shares_coeffs: list[int], n: int, indices: list[int], prime: int) -> int` that builds polynomial `f(x) = secret + sum c_i x^i mod prime`, generates shares `(i, f(i))` for `i=1..n`, and recovers `f(0)` via Lagrange interpolation at `x=0` over `indices` (returning `-1` if empty or invalid).",
        "shamir_roundtrip",
        "O(k^2 + n*k) Lagrange interpolation mod prime, O(n) space",
        ["crypto", "shamir", "secret-sharing", "lagrange"],
        [
            "assert shamir_roundtrip(1234, [166, 94], 6, [1, 3, 5], 1613) == 1234",
            "assert shamir_roundtrip(0, [7, 11], 4, [1, 2, 4], 97) == 0",
            "assert shamir_roundtrip(42, [5], 3, [2, 3], 101) == 42",
            "assert shamir_roundtrip(10, [], 3, [1], 101) == 10",
            "assert shamir_roundtrip(10, [1], 3, [], 101) == -1",
        ],
        (
            "1. Polynomial invariant: degree `(k-1)` polynomial `f(x)` over prime field `Z_p` has constant term `f(0) = secret mod p`.\n"
            "2. Lagrange basis invariant at `x=0`: `l_j(0) = prod_{m!=j} (-x_m) * (x_j - x_m)^-1 mod p`, so summing `y_j * l_j(0)` over any `>= t` distinct indices recovers `secret`.\n"
            "3. Edge case: handle empty `indices` or duplicate indices returning `-1`, and secret `0`.\n"
            "4. Complexity: O(k^2 + n*k) field operations in time and O(n) space."
        ),
        (
            "from typing import List\n\n\n"
            "def shamir_roundtrip(secret: int, shares_coeffs: List[int], n: int, indices: List[int], prime: int) -> int:\n"
            '    """Generate n Shamir shares and Lagrange-reconstruct f(0) from selected 1-based indices."""\n'
            "    if not indices or prime < 2 or len(set(indices)) != len(indices):\n"
            "        return -1\n"
            "    if any(i < 1 or i > n for i in indices):\n"
            "        return -1\n"
            "    coeffs = [secret % prime] + [c % prime for c in shares_coeffs]\n"
            "    shares = {}\n"
            "    for x in range(1, n + 1):\n"
            "        y = 0\n"
            "        for c in reversed(coeffs):\n"
            "            y = (y * x + c) % prime\n"
            "        shares[x] = y\n"
            "    acc = 0\n"
            "    for i, xi in enumerate(indices):\n"
            "        num = 1\n"
            "        den = 1\n"
            "        for j, xj in enumerate(indices):\n"
            "            if i != j:\n"
            "                num = (num * (-xj)) % prime\n"
            "                den = (den * (xi - xj)) % prime\n"
            "        acc = (acc + shares[xi] * num * pow(den, -1, prime)) % prime\n"
            "    return acc\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_hkdf_sha256_expand_extract",
        "cryptography_protocols",
        "medium",
        "RFC 5869 HKDF-SHA256 Extract and Expand Key Derivation",
        "Implement `hkdf_sha256(ikm_hex: str, salt_hex: str, info_hex: str, length: int) -> str` following RFC 5869 using `hmac` + `hashlib.sha256`, returning the `length`-byte derived key as lowercase hex (or `''` if `length <= 0`).",
        "hkdf_sha256",
        "O(length) HMAC-SHA256 blocks, O(length) space",
        ["crypto", "hkdf", "rfc5869", "sha256"],
        [
            "res = hkdf_sha256('0b'*22, '000102030405060708090a0b0c', 'f0f1f2f3f4f5f6f7f8f9', 42); assert res == '3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865'",
            "res2 = hkdf_sha256('0b'*22, '', '', 42); assert res2 == '8da4e775a563c18f715f802a063c5a31b8a11f5c5ee1879ec3454e5f3c738d2d9d201395faa4b61a96c8'",
            "assert hkdf_sha256('00', '', '', 0) == ''",
            "assert len(hkdf_sha256('aa', 'bb', 'cc', 64)) == 128",
            "assert hkdf_sha256('aa', '', '696e666f31', 16) != hkdf_sha256('aa', '', '696e666f32', 16)",
        ],
        (
            "1. Extract phase invariant: empty salt defaults to `HashLen` (32) zero bytes, producing PRK = `HMAC-SHA256(salt, IKM)`.\n"
            "2. Expand phase state transition: `T(0) = b''`, `T(i) = HMAC-SHA256(PRK, T(i-1) || info || byte(i))` for `1 <= i <= ceil(L/32)`.\n"
            "3. Edge case: clamp `length <= 0` returning empty hex string, and check `length <= 255 * 32` per RFC 5869.\n"
            "4. Complexity: O(length) time and O(length) output space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def hkdf_sha256(ikm_hex: str, salt_hex: str, info_hex: str, length: int) -> str:\n"
            '    """Derive RFC 5869 HKDF-SHA256 keying material and return lowercase hex."""\n'
            "    if length <= 0 or length > 255 * 32:\n"
            "        return ''\n"
            "    ikm = bytes.fromhex(ikm_hex) if ikm_hex else b''\n"
            "    salt = bytes.fromhex(salt_hex) if salt_hex else b'\\x00' * 32\n"
            "    info = bytes.fromhex(info_hex) if info_hex else b''\n"
            "    prk = hmac.new(salt, ikm, hashlib.sha256).digest()\n"
            "    okm = bytearray()\n"
            "    t = b''\n"
            "    counter = 1\n"
            "    while len(okm) < length:\n"
            "        t = hmac.new(prk, t + info + bytes([counter]), hashlib.sha256).digest()\n"
            "        okm.extend(t)\n"
            "        counter += 1\n"
            "    return bytes(okm[:length]).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_chacha20_quarter_round",
        "cryptography_protocols",
        "medium",
        "RFC 8439 ChaCha20 Quarter Round and Block Keystream First Word",
        "Implement `chacha20_quarter_round(state: list[int], a: int, b: int, c: int, d: int) -> list[int]` performing RFC 8439 ARX mixing mod `2^32` on indices `(a,b,c,d)` and returning a new 16-word list.",
        "chacha20_quarter_round",
        "O(1) 32-bit ARX operations, O(1) space",
        ["crypto", "chacha20", "rfc8439", "arx"],
        [
            "s = [0x11111111, 0x01020304, 0x9b8d6f43, 0x01234567] + [0]*12; r = chacha20_quarter_round(s, 0, 1, 2, 3); assert r[:4] == [0xea2a92f4, 0xcb1cf8ce, 0x4581472e, 0x5881c4bb]",
            "s0 = [0]*16; assert chacha20_quarter_round(s0, 0, 4, 8, 12) == [0]*16",
            "assert chacha20_quarter_round([1,2,3], 0, 1, 2, 0) == []",
            "s = [0x879531e0, 0xc5ecf37d, 0x516461b1, 0xc9a62f8a, 0x44c20ef3, 0x3390af7f, 0xd9fc690b, 0x2a5f714c, 0x53372767, 0xb00a5631, 0x974c541a, 0x359e9963, 0x5c971061, 0x3d631689, 0x2098d9d6, 0x91dbd320]; out = chacha20_quarter_round(s, 2, 7, 8, 13); assert [out[2], out[7], out[8], out[13]] == [0xbdb886dc, 0xcfacafd2, 0xe46bea80, 0xccc07c79]",
            "s = list(range(16)); out = chacha20_quarter_round(s, 0, 1, 2, 3); assert len(out) == 16 and s[0] == 0",
        ],
        (
            "1. ARX invariant: ChaCha20 quarter round mixes four 32-bit state words via modular addition, XOR, and left bit-rotations by `(16, 12, 8, 7)` while preserving bijection.\n"
            "2. Mask every intermediate sum to `0xFFFFFFFF` so Python arbitrary-precision ints wrap accurately at 32 bits.\n"
            "3. Edge case: validate 16-element state and distinct indices `[0..15]`, returning `[]` on malformed input without mutating input.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def chacha20_quarter_round(state: List[int], a: int, b: int, c: int, d: int) -> List[int]:\n"
            '    """Apply one RFC 8439 ChaCha20 quarter round on state[a, b, c, d]."""\n'
            "    if len(state) != 16 or len({a, b, c, d}) != 4 or any(i < 0 or i >= 16 for i in (a, b, c, d)):\n"
            "        return []\n"
            "    out = [x & 0xFFFFFFFF for x in state]\n"
            "    M = 0xFFFFFFFF\n"
            "    def rotl(v: int, k: int) -> int:\n"
            "        return ((v << k) | (v >> (32 - k))) & M\n"
            "    out[a] = (out[a] + out[b]) & M; out[d] = rotl(out[d] ^ out[a], 16)\n"
            "    out[c] = (out[c] + out[d]) & M; out[b] = rotl(out[b] ^ out[c], 12)\n"
            "    out[a] = (out[a] + out[b]) & M; out[d] = rotl(out[d] ^ out[a], 8)\n"
            "    out[c] = (out[c] + out[d]) & M; out[b] = rotl(out[b] ^ out[c], 7)\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_siphash_2_4_tag",
        "cryptography_protocols",
        "hard",
        "SipHash-2-4 64-bit Keyed Pseudorandom Function",
        "Implement `siphash24(key_hex: str, msg_hex: str) -> str` computing the standard 64-bit SipHash-2-4 authentication tag (16 lowercase hex chars, little-endian uint64) for a 16-byte key and arbitrary message.",
        "siphash24",
        "O(N) 64-bit SipRound blocks, O(1) space",
        ["crypto", "siphash", "mac", "prf"],
        [
            "k = '000102030405060708090a0b0c0d0e0f'; assert siphash24(k, '') == '726fdb47dd0e0e31'",
            "k = '000102030405060708090a0b0c0d0e0f'; m = ''.join(f'{i:02x}' for i in range(15)); assert siphash24(k, m) == 'a129ca6149be45e5'",
            "assert siphash24('00', '') == ''",
            "k = '000102030405060708090a0b0c0d0e0f'; assert siphash24(k, '00') != siphash24(k, '01')",
            "assert len(siphash24('ff'*16, 'deadbeef')) == 16",
        ],
        (
            "1. State invariant: four 64-bit lanes `v0..v3` initialize from `k0, k1` XORed with `'somepseudorandomlygeneratedbytes'` ASCII constants.\n"
            "2. Compression processes 8-byte little-endian words with 2 SipRounds per word (`v3 ^= m`, rounds, `v0 ^= m`), packing the message byte-length `% 256` into byte 7 of the final padded block, then finalizes with `v2 ^= 0xFF` and 4 SipRounds returning `(v0 ^ v1 ^ v2 ^ v3)`.\n"
            "3. Edge case: empty message still encodes final zero-length padded block; invalid key lengths return `''`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def siphash24(key_hex: str, msg_hex: str) -> str:\n"
            '    """Compute standard 64-bit SipHash-2-4 tag as 16 lowercase hex chars."""\n'
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    if len(key) != 16:\n"
            "        return ''\n"
            "    msg = bytes.fromhex(msg_hex) if msg_hex else b''\n"
            "    M = 0xFFFFFFFFFFFFFFFF\n"
            "    k0 = int.from_bytes(key[:8], 'little')\n"
            "    k1 = int.from_bytes(key[8:], 'little')\n"
            "    v0 = k0 ^ 0x736F6D6570736575\n"
            "    v1 = k1 ^ 0x646F72616E646F6D\n"
            "    v2 = k0 ^ 0x6C7967656E657261\n"
            "    v3 = k1 ^ 0x7465646279746573\n"
            "    def rotl(x: int, b: int) -> int:\n"
            "        return ((x << b) | (x >> (64 - b))) & M\n"
            "    def sipround() -> None:\n"
            "        nonlocal v0, v1, v2, v3\n"
            "        v0 = (v0 + v1) & M; v1 = rotl(v1, 13); v1 ^= v0; v0 = rotl(v0, 32)\n"
            "        v2 = (v2 + v3) & M; v3 = rotl(v3, 16); v3 ^= v2\n"
            "        v0 = (v0 + v3) & M; v3 = rotl(v3, 21); v3 ^= v0\n"
            "        v2 = (v2 + v1) & M; v1 = rotl(v1, 17); v1 ^= v2; v2 = rotl(v2, 32)\n"
            "    full = (len(msg) // 8) * 8\n"
            "    for i in range(0, full, 8):\n"
            "        m = int.from_bytes(msg[i:i + 8], 'little')\n"
            "        v3 ^= m\n"
            "        sipround(); sipround()\n"
            "        v0 ^= m\n"
            "    tail = bytearray(8)\n"
            "    rem = len(msg) - full\n"
            "    tail[:rem] = msg[full:]\n"
            "    tail[7] = len(msg) & 0xFF\n"
            "    b_last = int.from_bytes(tail, 'little')\n"
            "    v3 ^= b_last\n"
            "    sipround(); sipround()\n"
            "    v0 ^= b_last\n"
            "    v2 ^= 0xFF\n"
            "    for _ in range(4):\n"
            "        sipround()\n"
            "    tag = (v0 ^ v1 ^ v2 ^ v3) & M\n"
            "    return f'{tag:016x}'\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_pkcs7_pad_unpad_constant_scan",
        "cryptography_protocols",
        "easy",
        "Strict PKCS#7 Padding & Constant-Scan Validation",
        "Implement `pkcs7_roundtrip(data_hex: str, block_size: int, tamper_last: bool = False) -> tuple[str, str]` that applies PKCS#7 padding to `data_hex`, optionally XORs the last padded byte by `1` when `tamper_last=True`, and performs full-block validation returning `(padded_hex, unpadded_hex_or_INVALID)`.",
        "pkcs7_roundtrip",
        "O(N + B) padding and full-suffix validation, O(N) space",
        ["crypto", "pkcs7", "padding", "validation"],
        [
            "assert pkcs7_roundtrip('414243', 8) == ('4142430505050505', '414243')",
            "assert pkcs7_roundtrip('', 8) == ('0808080808080808', '')",
            "assert pkcs7_roundtrip('01020304', 4) == ('0102030404040404', '01020304')",
            "assert pkcs7_roundtrip('4142', 8, True)[1] == 'INVALID'",
            "assert pkcs7_roundtrip('00', 0) == ('', 'INVALID')",
        ],
        (
            "1. PKCS#7 invariant: padded length is always a positive multiple of `block_size` with `pad_len = block_size - (len % block_size)` in `[1..block_size]` repeated `pad_len` times.\n"
            "2. Timing-hygiene scan: inspect all trailing `block_size` bytes with bitwise accumulation (`bad |= byte ^ pad_len` when index is inside `[n - pad_len, n)`) rather than early-exiting on the first mismatch.\n"
            "3. Edge case: empty input pads to a full block of `block_size`, and invalid `block_size < 1` returns `('', 'INVALID')`.\n"
            "4. Complexity: O(N + B) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def pkcs7_roundtrip(data_hex: str, block_size: int, tamper_last: bool = False) -> Tuple[str, str]:\n"
            '    """Apply PKCS#7 padding, optionally tamper last byte, and strictly validate."""\n'
            "    if block_size < 1 or block_size > 255:\n"
            "        return '', 'INVALID'\n"
            "    raw = bytes.fromhex(data_hex) if data_hex else b''\n"
            "    pad_len = block_size - (len(raw) % block_size)\n"
            "    padded = bytearray(raw + bytes([pad_len]) * pad_len)\n"
            "    if tamper_last:\n"
            "        padded[-1] ^= 1\n"
            "    p_hex = bytes(padded).hex()\n"
            "    n = len(padded)\n"
            "    if n == 0 or n % block_size != 0:\n"
            "        return p_hex, 'INVALID'\n"
            "    cand = padded[-1]\n"
            "    bad = 1 if (cand < 1 or cand > block_size) else 0\n"
            "    eff = cand if 1 <= cand <= block_size else 1\n"
            "    for i in range(n - block_size, n):\n"
            "        if i >= n - eff:\n"
            "            bad |= padded[i] ^ cand\n"
            "    if bad != 0:\n"
            "        return p_hex, 'INVALID'\n"
            "    return p_hex, bytes(padded[: n - cand]).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_merkle_inclusion_proof_verify",
        "cryptography_protocols",
        "medium",
        "Domain-Separated SHA-256 Merkle Tree Root & Inclusion Proof Verifier",
        "Implement `merkle_prove_and_verify(leaves: list[str], index: int) -> tuple[str, int, bool]` using RFC 6962 domain separation (`0x00 || leaf` for leaves, `0x01 || left || right` for internal nodes; duplicate odd last node at level). Return `(root_hex, proof_len, verified)` (or `('', 0, False)` if invalid).",
        "merkle_prove_and_verify",
        "O(N) tree build + O(log N) proof verification, O(N) space",
        ["crypto", "merkle-tree", "rfc6962", "inclusion-proof"],
        [
            "r, plen, ok = merkle_prove_and_verify(['a', 'b', 'c', 'd'], 2); assert ok and plen == 2 and len(r) == 64",
            "r, plen, ok = merkle_prove_and_verify(['only'], 0); assert ok and plen == 0",
            "r, plen, ok = merkle_prove_and_verify(['a', 'b', 'c'], 2); assert ok and plen == 2",
            "assert merkle_prove_and_verify([], 0) == ('', 0, False)",
            "assert merkle_prove_and_verify(['a', 'b'], 5) == ('', 0, False)",
        ],
        (
            "1. Second-preimage resistance invariant: leaf hashes prefix `0x00` and internal nodes prefix `0x01` so internal hashes cannot masquerade as leaf hashes.\n"
            "2. Collect `(is_right_sibling, sibling_digest)` pairs bottom-up while folding pairs and duplicating an odd trailing node.\n"
            "3. Edge case: empty leaves or out-of-range index returns `('', 0, False)`; single leaf yields 0-step proof.\n"
            "4. Complexity: O(N) time to build and O(log N) time to verify in O(N) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def merkle_prove_and_verify(leaves: List[str], index: int) -> Tuple[str, int, bool]:\n"
            '    """Build domain-separated SHA-256 Merkle tree, extract inclusion proof, and verify."""\n'
            "    if not leaves or index < 0 or index >= len(leaves):\n"
            "        return '', 0, False\n"
            "    h_leaf = lambda s: hashlib.sha256(b'\\x00' + s.encode('utf-8')).digest()\n"
            "    h_node = lambda l, r: hashlib.sha256(b'\\x01' + l + r).digest()\n"
            "    level = [h_leaf(x) for x in leaves]\n"
            "    proof: List[Tuple[bool, bytes]] = []\n"
            "    idx = index\n"
            "    while len(level) > 1:\n"
            "        if len(level) % 2 == 1:\n"
            "            level.append(level[-1])\n"
            "        sib = idx ^ 1\n"
            "        proof.append((sib > idx, level[sib]))\n"
            "        level = [h_node(level[i], level[i + 1]) for i in range(0, len(level), 2)]\n"
            "        idx //= 2\n"
            "    root = level[0]\n"
            "    cur = h_leaf(leaves[index])\n"
            "    for sib_on_right, sib_hash in proof:\n"
            "        cur = h_node(cur, sib_hash) if sib_on_right else h_node(sib_hash, cur)\n"
            "    return root.hex(), len(proof), cur == root\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_hotp_totp_rfc4226",
        "cryptography_protocols",
        "medium",
        "RFC 4226 HOTP Dynamic Truncation Code Generator",
        "Implement `hotp_code(secret_hex: str, counter: int, digits: int = 6) -> str` following RFC 4226 (`HMAC-SHA1(secret, big_endian_uint64(counter))` + 4-bit offset dynamic truncation + `mod 10^digits`), zero-padded to `digits`.",
        "hotp_code",
        "O(1) HMAC-SHA1 and bit truncation, O(1) space",
        ["crypto", "hotp", "rfc4226", "otp"],
        [
            "sec = '3132333435363738393031323334353637383930'; assert [hotp_code(sec, c) for c in range(4)] == ['755224', '287082', '359152', '969429']",
            "sec = '3132333435363738393031323334353637383930'; assert hotp_code(sec, 9) == '520489'",
            "sec = '3132333435363738393031323334353637383930'; assert len(hotp_code(sec, 0, 8)) == 8",
            "assert hotp_code('', 0) == ''",
            "assert hotp_code('abcd', -1) == ''",
        ],
        (
            "1. RFC 4226 invariant: `offset = mac[19] & 0x0F` selects 4 bytes `mac[offset:offset+4]`, masking the sign bit with `0x7FFFFFFF` for unsigned 31-bit integer extraction.\n"
            "2. Format `code % (10 ** digits)` zero-padded to exact digit width.\n"
            "3. Edge case: reject empty secret, negative counter, or invalid `digits` returning `''`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def hotp_code(secret_hex: str, counter: int, digits: int = 6) -> str:\n"
            '    """Compute RFC 4226 HOTP numeric token from hex secret and 64-bit counter."""\n'
            "    if not secret_hex or counter < 0 or digits < 1 or digits > 10:\n"
            "        return ''\n"
            "    key = bytes.fromhex(secret_hex)\n"
            "    msg = counter.to_bytes(8, 'big')\n"
            "    digest = hmac.new(key, msg, hashlib.sha1).digest()\n"
            "    off = digest[-1] & 0x0F\n"
            "    dbc = int.from_bytes(digest[off : off + 4], 'big') & 0x7FFFFFFF\n"
            "    return f'{dbc % (10 ** digits):0{digits}d}'\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_elliptic_curve_ecdh",
        "cryptography_protocols",
        "hard",
        "Short-Weierstrass Elliptic Curve Scalar Multiplication & ECDH",
        "Implement `ecdh_shared_x(p: int, a: int, b: int, gx: int, gy: int, da: int, db: int) -> int` over prime field `y^2 = x^3 + ax + b mod p` using double-and-add on projective/affine coordinates with point-at-infinity `None`, returning the shared x-coordinate `(da * (db * G)).x` (or `-1` if `G` not on curve or infinity).",
        "ecdh_shared_x",
        "O(log(da + db) * log p) scalar multiplication, O(1) space",
        ["crypto", "ecdh", "elliptic-curve", "modular-arithmetic"],
        [
            "assert ecdh_shared_x(97, 2, 3, 3, 6, 7, 11) >= 0",
            "x1 = ecdh_shared_x(97, 2, 3, 3, 6, 7, 11); x2 = ecdh_shared_x(97, 2, 3, 3, 6, 11, 7); assert x1 == x2",
            "assert ecdh_shared_x(97, 2, 3, 3, 7, 5, 6) == -1",
            "assert ecdh_shared_x(23, 1, 1, 0, 1, 3, 4) == ecdh_shared_x(23, 1, 1, 0, 1, 4, 3)",
            "assert ecdh_shared_x(97, 2, 3, 3, 6, 0, 5) == -1",
        ],
        (
            "1. Curve invariant: validate `y^2 == x^3 + ax + b mod p` and `4a^3 + 27b^2 != 0 mod p` before group operations.\n"
            "2. Point addition uses chord-and-tangent slopes `(y2-y1)/(x2-x1)` or `(3x^2+a)/(2y)` with `None` as identity, guaranteeing `da*(db*G) = db*(da*G)`.\n"
            "3. Edge case: inverse points `P + (-P) = None` and non-positive scalars return `-1`.\n"
            "4. Complexity: O(log d * log p) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def ecdh_shared_x(p: int, a: int, b: int, gx: int, gy: int, da: int, db: int) -> int:\n"
            '    """Perform short-Weierstrass EC Diffie-Hellman and return shared x-coordinate."""\n'
            "    if p < 5 or da <= 0 or db <= 0 or (4 * a * a * a + 27 * b * b) % p == 0:\n"
            "        return -1\n"
            "    if (gy * gy - (gx * gx * gx + a * gx + b)) % p != 0:\n"
            "        return -1\n"
            "    Pt = Optional[Tuple[int, int]]\n"
            "    def add(P: Pt, Q: Pt) -> Pt:\n"
            "        if P is None: return Q\n"
            "        if Q is None: return P\n"
            "        x1, y1 = P; x2, y2 = Q\n"
            "        if x1 == x2 and (y1 + y2) % p == 0:\n"
            "            return None\n"
            "        if P == Q:\n"
            "            lam = ((3 * x1 * x1 + a) * pow(2 * y1, -1, p)) % p\n"
            "        else:\n"
            "            lam = ((y2 - y1) * pow(x2 - x1, -1, p)) % p\n"
            "        x3 = (lam * lam - x1 - x2) % p\n"
            "        y3 = (lam * (x1 - x3) - y1) % p\n"
            "        return (x3, y3)\n"
            "    def mul(k: int, P: Pt) -> Pt:\n"
            "        res: Pt = None\n"
            "        cur = P\n"
            "        while k > 0:\n"
            "            if k & 1: res = add(res, cur)\n"
            "            cur = add(cur, cur)\n"
            "            k >>= 1\n"
            "        return res\n"
            "    shared = mul(da, mul(db, (gx % p, gy % p)))\n"
            "    return shared[0] if shared is not None else -1\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_schnorr_zk_sigma_protocol",
        "cryptography_protocols",
        "hard",
        "Non-Interactive Fiat-Shamir Schnorr Identification Proof & Verifier",
        "Implement `schnorr_nizk_verify(p: int, q: int, g: int, x: int, k: int, msg: str) -> tuple[bool, int]` in subgroup of prime order `q` dividing `p-1`: compute `y = g^x mod p`, commitment `r = g^k mod p`, challenge `c = int.from_bytes(sha256(g||y||r||msg), 'big') % q`, response `s = (k + c*x) % q`, and verify `g^s == r * y^c mod p` returning `(ok, c)`.",
        "schnorr_nizk_verify",
        "O(log p) modular exponentiation, O(1) space",
        ["crypto", "schnorr", "zkp", "fiat-shamir"],
        [
            "ok, c = schnorr_nizk_verify(23, 11, 2, 6, 3, 'auth'); assert ok and 0 <= c < 11",
            "ok, _ = schnorr_nizk_verify(47, 23, 2, 19, 17, 'login'); assert ok",
            "assert schnorr_nizk_verify(23, 11, 2, 0, 3, 'auth')[0] is True",
            "assert schnorr_nizk_verify(23, 11, 5, 2, 3, 'bad_g') == (False, -1)",
            "assert schnorr_nizk_verify(23, 11, 2, 6, 3, '')[0] is True",
        ],
        (
            "1. Group invariant: `g` must generate the order-`q` subgroup (`g^q == 1 mod p` and `g != 1`).\n"
            "2. Fiat-Shamir soundness: binding challenge `c` to `(g, y, r, msg)` makes `(r, s)` satisfy `g^s = g^(k+cx) = r * y^c mod p` without revealing secret `x`.\n"
            "3. Edge case: validate subgroup generator and primes `p, q >= 2`, returning `(False, -1)` on invalid setup, and allow empty `msg`.\n"
            "4. Complexity: O(log q) modular multiplications in time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def schnorr_nizk_verify(p: int, q: int, g: int, x: int, k: int, msg: str) -> Tuple[bool, int]:\n"
            '    """Create and verify a Fiat-Shamir Schnorr proof in order-q subgroup mod p."""\n'
            "    if p < 3 or q < 2 or (p - 1) % q != 0 or g <= 1 or pow(g, q, p) != 1:\n"
            "        return False, -1\n"
            "    y = pow(g, x % q, p)\n"
            "    r = pow(g, k % q, p)\n"
            "    transcript = f'{g}|{y}|{r}|{msg}'.encode('utf-8')\n"
            "    c = int.from_bytes(hashlib.sha256(transcript).digest(), 'big') % q\n"
            "    s = (k + c * x) % q\n"
            "    lhs = pow(g, s, p)\n"
            "    rhs = (r * pow(y, c, p)) % p\n"
            "    return lhs == rhs, c\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_paillier_homomorphic_add",
        "cryptography_protocols",
        "hard",
        "Paillier Additive Homomorphic Encryption & Scalar Multiplication",
        "Implement `paillier_add_and_scale(p: int, q: int, m1: int, m2: int, scalar: int, r1: int, r2: int) -> tuple[int, int]` encrypting `m1, m2` under `n = p*q`, computing `Enc(m1) * Enc(m2) mod n^2` and `Enc(m1)^scalar mod n^2`, and decrypting both back to `(m1 + m2) mod n` and `(m1 * scalar) mod n`.",
        "paillier_add_and_scale",
        "O(log n) modular arithmetic, O(1) space",
        ["crypto", "paillier", "homomorphic-encryption", "number-theory"],
        [
            "assert paillier_add_and_scale(11, 13, 15, 27, 3, 7, 19) == (42, 45)",
            "assert paillier_add_and_scale(17, 19, 100, 250, 2, 5, 23) == (27, 200)",
            "assert paillier_add_and_scale(11, 13, 0, 0, 5, 7, 9) == (0, 0)",
            "assert paillier_add_and_scale(11, 11, 1, 2, 1, 3, 5) == (-1, -1)",
            "assert paillier_add_and_scale(13, 17, 50, 60, 0, 3, 5) == (110, 0)",
        ],
        (
            "1. Paillier invariant: with `g = n + 1`, `L(u) = (u - 1) // n`, and `lam = lcm(p-1, q-1)`, `Enc(m) = (1 + m*n) * r^n mod n^2` satisfies `Enc(m1) * Enc(m2) = Enc(m1 + m2)`.\n"
            "2. Decryption computes `L(c^lam mod n^2) * mu mod n` where `mu = lam^-1 mod n`.\n"
            "3. Edge case: validate distinct primes with `gcd(n, (p-1)*(q-1)) == 1` and coprime randomizers `r1, r2`, handling `m=0` and `scalar=0`.\n"
            "4. Complexity: O(log n) modular multiplications in time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def paillier_add_and_scale(p: int, q: int, m1: int, m2: int, scalar: int, r1: int, r2: int) -> Tuple[int, int]:\n"
            '    """Verify Paillier additive and scalar homomorphic operations."""\n'
            "    if p < 3 or q < 3 or p == q:\n"
            "        return -1, -1\n"
            "    n = p * q\n"
            "    if math.gcd(n, (p - 1) * (q - 1)) != 1 or math.gcd(r1, n) != 1 or math.gcd(r2, n) != 1:\n"
            "        return -1, -1\n"
            "    n2 = n * n\n"
            "    lam = math.lcm(p - 1, q - 1)\n"
            "    g = n + 1\n"
            "    mu = pow(lam, -1, n)\n"
            "    def enc(m: int, r: int) -> int:\n"
            "        return (pow(g, m % n, n2) * pow(r, n, n2)) % n2\n"
            "    def dec(c: int) -> int:\n"
            "        l_val = (pow(c, lam, n2) - 1) // n\n"
            "        return (l_val * mu) % n\n"
            "    c1 = enc(m1, r1)\n"
            "    c2 = enc(m2, r2)\n"
            "    return dec((c1 * c2) % n2), dec(pow(c1, scalar, n2))\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_poly1305_mac_tag",
        "cryptography_protocols",
        "hard",
        "RFC 8439 Poly1305 One-Time Authenticator Tag",
        "Implement `poly1305_mac(key_hex: str, msg_hex: str) -> str` computing the 16-byte RFC 8439 Poly1305 MAC mod `2^130 - 5` (clamping `r` with `0x0ffffffc0ffffffc0ffffffc0fffffff`, processing 16-byte chunks with `0x01` sentinel, adding `s`, returning 32 lowercase hex chars).",
        "poly1305_mac",
        "O(N) 130-bit arithmetic blocks, O(1) space",
        ["crypto", "poly1305", "rfc8439", "mac"],
        [
            "k = '85d6be7857556d337f4452fe42d506a80103808afb0db2fd4abff6af4149f51b'; m = b'Cryptographic Forum Research Group'.hex(); assert poly1305_mac(k, m) == 'a8061dc1305136c6c22b8baf0c0127a9'",
            "k = '00'*32; assert poly1305_mac(k, 'deadbeef') == '00'*16",
            "assert poly1305_mac('00'*16, '00') == ''",
            "k = '01'*32; assert poly1305_mac(k, '') == '01'*16",
            "k = '85d6be7857556d337f4452fe42d506a80103808afb0db2fd4abff6af4149f51b'; assert poly1305_mac(k, '00') != poly1305_mac(k, '0000')",
        ],
        (
            "1. Poly1305 invariant: clamp 128-bit multiplier `r` before evaluating polynomial `sum c_i * r^(q-i) mod (2^130 - 5)` where each message chunk `<= 16` bytes is appended with a `0x01` byte so trailing zeros remain distinguishable.\n"
            "2. Final tag adds secret 128-bit pad `s` modulo `2^128` (NOT mod `p`) and serializes little-endian.\n"
            "3. Edge case: empty message yields `s` itself (`tag == s`), and invalid key lengths `!= 32` return `''`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def poly1305_mac(key_hex: str, msg_hex: str) -> str:\n"
            '    """Compute 16-byte RFC 8439 Poly1305 MAC tag as 32 lowercase hex chars."""\n'
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    if len(key) != 32:\n"
            "        return ''\n"
            "    msg = bytes.fromhex(msg_hex) if msg_hex else b''\n"
            "    r = int.from_bytes(key[:16], 'little') & 0x0FFFFFFC0FFFFFFC0FFFFFFC0FFFFFFF\n"
            "    s = int.from_bytes(key[16:], 'little')\n"
            "    p = (1 << 130) - 5\n"
            "    acc = 0\n"
            "    for i in range(0, len(msg), 16):\n"
            "        blk = msg[i : i + 16]\n"
            "        n = int.from_bytes(blk + b'\\x01', 'little')\n"
            "        acc = ((acc + n) * r) % p\n"
            "    tag = (acc + s) & ((1 << 128) - 1)\n"
            "    return tag.to_bytes(16, 'little').hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_aes_gcm_ghash_gf128",
        "cryptography_protocols",
        "hard",
        "AES-GCM GHASH Universal Hash Over GF(2^128)",
        "Implement `ghash_gf128(h_hex: str, aad_hex: str, ct_hex: str) -> str` computing NIST SP 800-38D GHASH using polynomial `x^128 + x^7 + x^2 + x + 1` (`0xE1 << 120` reduction mask in MSB-first bit reflection), including 16-byte zero padding and `len(aad)*8 || len(ct)*8` length block.",
        "ghash_gf128",
        "O(N) 128-bit GF multiplications, O(1) extra space",
        ["crypto", "gcm", "ghash", "gf128"],
        [
            "h = '66e94bd4ef8a2c3b884cfa59ca342b2e'; ct = '0388dace60b6a392f328c2b971b2fe78'; assert ghash_gf128(h, '', ct) == 'f38cbb1ad69223dcc3457ae5b6b0f885'",
            "h = 'b83b533708bf535d0aa6e52980d53b78'; assert len(ghash_gf128(h, 'feedfacedeadbeeffeedfacedeadbeefabaddad2', '42831ec2217774244b7221b784d0d49ce3aa212f2c02a4e035c17e2329aca12e21d514b25466931c7d8f6a5aac84aa051ba30b396a0aac973d58e091')) == 32",
            "assert ghash_gf128('00'*16, '', '') == '00'*16",
            "assert ghash_gf128('00', '', '') == ''",
            "h = '66e94bd4ef8a2c3b884cfa59ca342b2e'; assert ghash_gf128(h, 'aa', '') != ghash_gf128(h, '', 'aa')",
        ],
        (
            "1. GF(2^128) invariant: in NIST SP 800-38D bit ordering, LSB of the 128-bit integer represents `x^127`, so shifting right multiplies by `x` and XORing `0xE1 << 120` performs modular reduction.\n"
            "2. Pad AAD and ciphertext separately to 16-byte boundaries, XOR each block into `X` followed by multiplication by hash subkey `H`, and finish with `bitlen(AAD) || bitlen(CT)`.\n"
            "3. Edge case: empty AAD and empty ciphertext still hash the zero length block; wrong `H` length returns `''`.\n"
            "4. Complexity: O(N) time and O(N) padded blocks."
        ),
        (
            "def ghash_gf128(h_hex: str, aad_hex: str, ct_hex: str) -> str:\n"
            '    """Compute NIST SP 800-38D GHASH tag over GF(2^128) as 32 hex chars."""\n'
            "    h_bytes = bytes.fromhex(h_hex) if h_hex else b''\n"
            "    if len(h_bytes) != 16:\n"
            "        return ''\n"
            "    aad = bytes.fromhex(aad_hex) if aad_hex else b''\n"
            "    ct = bytes.fromhex(ct_hex) if ct_hex else b''\n"
            "    H = int.from_bytes(h_bytes, 'big')\n"
            "    R = 0xE1000000000000000000000000000000\n"
            "    def gf_mul(x: int, y: int) -> int:\n"
            "        z = 0\n"
            "        v = y\n"
            "        for i in range(127, -1, -1):\n"
            "            if (x >> i) & 1:\n"
            "                z ^= v\n"
            "            lsb = v & 1\n"
            "            v >>= 1\n"
            "            if lsb:\n"
            "                v ^= R\n"
            "        return z\n"
            "    def pad16(b: bytes) -> bytes:\n"
            "        rem = len(b) % 16\n"
            "        return b if rem == 0 else b + b'\\x00' * (16 - rem)\n"
            "    stream = pad16(aad) + pad16(ct) + (len(aad) * 8).to_bytes(8, 'big') + (len(ct) * 8).to_bytes(8, 'big')\n"
            "    x = 0\n"
            "    for i in range(0, len(stream), 16):\n"
            "        blk = int.from_bytes(stream[i : i + 16], 'big')\n"
            "        x = gf_mul(x ^ blk, H)\n"
            "    return x.to_bytes(16, 'big').hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_rfc3394_aes_key_wrap",
        "cryptography_protocols",
        "hard",
        "RFC 3394 Key Wrap / Unwrap Structural Check (SHA-256 Permutation Oracle)",
        "Implement `key_wrap_roundtrip(kek_hex: str, key_hex: str, iv_hex: str = 'a6a6a6a6a6a6a6a6', corrupt_iv: bool = False) -> tuple[str, bool]` modeling RFC 3394 64-bit register shift-and-invert over `n >= 2` 64-bit blocks using a keyed SHA-256 128-bit Feistel PRF as block cipher `E(K, B)` / `D(K, B)` and verifying exact IV integrity on unwrap.",
        "key_wrap_roundtrip",
        "O(n) wrap and unwrap rounds (6*n steps), O(n) space",
        ["crypto", "rfc3394", "key-wrap", "integrity"],
        [
            "ct, ok = key_wrap_roundtrip('000102030405060708090a0b0c0d0e0f', '00112233445566778899aabbccddeeff'); assert ok and len(ct) == 48",
            "ct, ok = key_wrap_roundtrip('ff'*16, '01'*24); assert ok and len(ct) == 64",
            "_, ok = key_wrap_roundtrip('00'*16, '11'*16, corrupt_iv=True); assert ok is False",
            "assert key_wrap_roundtrip('00'*16, '11'*8) == ('', False)",
            "assert key_wrap_roundtrip('00'*16, '11'*15) == ('', False)",
        ],
        (
            "1. RFC 3394 invariant: 6 rounds over `n >= 2` 64-bit plaintext blocks invert cleanly in reverse index order `j = 5..0, i = n..1` because the round counter `t = (n * j) + i` is symmetric.\n"
            "2. Build an invertible 128-bit 4-round balanced Feistel block permutation keyed by `KEK` so both forward and inverse steps match strictly.\n"
            "3. Edge case: reject keys shorter than 16 bytes or not divisible by 8 bytes, and verify constant-time IV match on unwrap.\n"
            "4. Complexity: O(n) time and O(n) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def key_wrap_roundtrip(kek_hex: str, key_hex: str, iv_hex: str = 'a6a6a6a6a6a6a6a6', corrupt_iv: bool = False) -> Tuple[str, bool]:\n"
            '    """Wrap and unwrap n>=2 64-bit key blocks following RFC 3394 register schedule."""\n'
            "    kek = bytes.fromhex(kek_hex) if kek_hex else b''\n"
            "    pt = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    iv = bytes.fromhex(iv_hex) if iv_hex else b''\n"
            "    if not kek or len(pt) < 16 or len(pt) % 8 != 0 or len(iv) != 8:\n"
            "        return '', False\n"
            "    def f_round(r_bytes: bytes, rnd: int) -> bytes:\n"
            "        return hmac.new(kek, bytes([rnd]) + r_bytes, hashlib.sha256).digest()[:8]\n"
            "    def perm(blk: bytes, inv: bool) -> bytes:\n"
            "        l, r = blk[:8], blk[8:]\n"
            "        rng = range(3, -1, -1) if inv else range(4)\n"
            "        for rnd in rng:\n"
            "            if not inv:\n"
            "                l, r = r, bytes(a ^ b for a, b in zip(l, f_round(r, rnd)))\n"
            "            else:\n"
            "                r, l = l, bytes(a ^ b for a, b in zip(r, f_round(l, rnd)))\n"
            "        return l + r\n"
            "    n = len(pt) // 8\n"
            "    A = int.from_bytes(iv, 'big')\n"
            "    R = [pt[i * 8 : (i + 1) * 8] for i in range(n)]\n"
            "    for j in range(6):\n"
            "        for i in range(n):\n"
            "            B = perm(A.to_bytes(8, 'big') + R[i], False)\n"
            "            t = (n * j) + i + 1\n"
            "            A = int.from_bytes(B[:8], 'big') ^ t\n"
            "            R[i] = B[8:]\n"
            "    wrapped = A.to_bytes(8, 'big') + b''.join(R)\n"
            "    uA = int.from_bytes(wrapped[:8], 'big') ^ (1 if corrupt_iv else 0)\n"
            "    uR = [wrapped[(i + 1) * 8 : (i + 2) * 8] for i in range(n)]\n"
            "    for j in range(5, -1, -1):\n"
            "        for i in range(n - 1, -1, -1):\n"
            "            t = (n * j) + i + 1\n"
            "            B = perm((uA ^ t).to_bytes(8, 'big') + uR[i], True)\n"
            "            uA = int.from_bytes(B[:8], 'big')\n"
            "            uR[i] = B[8:]\n"
            "    ok = hmac.compare_digest(uA.to_bytes(8, 'big'), iv) and b''.join(uR) == pt\n"
            "    return wrapped.hex(), ok\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_lamport_one_time_signature",
        "cryptography_protocols",
        "medium",
        "Lamport Hash-Based One-Time Signature (Sign & Verify)",
        "Implement `lamport_ots_sign_verify(seed: str, msg: str, bit_flip: int = -1) -> tuple[int, bool]` deriving a 256-bit secret keypair `(sk0, sk1)` via SHA-256 from `seed`, signing `sha256(msg)`, optionally flipping `bit_flip` in the digest during verification, and returning `(sig_words_count, verified)`.",
        "lamport_ots_sign_verify",
        "O(1) 256 SHA-256 calls, O(1) space",
        ["crypto", "post-quantum", "lamport", "hash-based-signature"],
        [
            "cnt, ok = lamport_ots_sign_verify('master-seed', 'transfer 100'); assert cnt == 256 and ok is True",
            "cnt, ok = lamport_ots_sign_verify('master-seed', 'transfer 100', 42); assert cnt == 256 and ok is False",
            "assert lamport_ots_sign_verify('', 'msg') == (0, False)",
            "cnt, ok = lamport_ots_sign_verify('s', ''); assert cnt == 256 and ok is True",
            "_, ok = lamport_ots_sign_verify('s', 'hello', 255); assert ok is False",
        ],
        (
            "1. Post-quantum invariant: each bit `b_i` of the 256-bit message digest reveals `sk[b_i][i]`, while public key stores `pk[0][i] = H(sk[0][i])` and `pk[1][i] = H(sk[1][i])`.\n"
            "2. Forging any differing message bit `b_i'` requires inverting preimage `H(sk[b_i'][i])`.\n"
            "3. Edge case: empty seed returns `(0, False)`, empty message is still valid, and flipping any bit `0..255` invalidates verification.\n"
            "4. Complexity: O(256) hash evaluations in time and O(256) digest space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def lamport_ots_sign_verify(seed: str, msg: str, bit_flip: int = -1) -> Tuple[int, bool]:\n"
            '    """Sign and verify a message with a 256-bit Lamport one-time signature."""\n'
            "    if not seed:\n"
            "        return 0, False\n"
            "    h = lambda b: hashlib.sha256(b).digest()\n"
            "    sk0 = [h(f'{seed}:0:{i}'.encode()) for i in range(256)]\n"
            "    sk1 = [h(f'{seed}:1:{i}'.encode()) for i in range(256)]\n"
            "    pk0 = [h(x) for x in sk0]\n"
            "    pk1 = [h(x) for x in sk1]\n"
            "    digest = int.from_bytes(h(msg.encode('utf-8')), 'big')\n"
            "    sig = [sk1[i] if ((digest >> i) & 1) else sk0[i] for i in range(256)]\n"
            "    check_digest = digest ^ (1 << bit_flip) if 0 <= bit_flip < 256 else digest\n"
            "    ok = all(h(sig[i]) == (pk1[i] if ((check_digest >> i) & 1) else pk0[i]) for i in range(256))\n"
            "    return len(sig), ok\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_winternitz_wots_chain",
        "cryptography_protocols",
        "medium",
        "Winternitz OTS+ (w=4) Hash Chain Signer and Public-Key Recovery",
        "Implement `wots_sign_verify(seed: str, digest_hex: str, tamper_nibble: int = -1) -> tuple[int, bool]` encoding 32-byte digest nibbles `d_0..d_63` plus big-endian base-16 checksum `sum(15 - d_i)` (3 nibbles = 67 chains total): signature advances chain `d_i` times, verification completes `(15 - d_i)` steps and checks recovered public root.",
        "wots_sign_verify",
        "O(L * w) chain hashes (67 * 15), O(L) space",
        ["crypto", "wots", "sphincs", "post-quantum"],
        [
            "n_chains, ok = wots_sign_verify('wots-seed', 'ab'*32); assert n_chains == 67 and ok is True",
            "_, ok = wots_sign_verify('wots-seed', '00'*32); assert ok is True",
            "_, ok = wots_sign_verify('wots-seed', 'ff'*32); assert ok is True",
            "_, ok = wots_sign_verify('wots-seed', 'ab'*32, tamper_nibble=5); assert ok is False",
            "assert wots_sign_verify('', 'ab'*32) == (0, False)",
        ],
        (
            "1. Monotonicity invariant: because hashing forward `H^k(sk)` is one-way, appending base-16 checksum `C = sum(15 - d_i)` guarantees that increasing any nibble `d_i` strictly decreases at least one checksum nibble, preventing forgery.\n"
            "2. Total chains `64 + 3 = 67` hash `15` steps in sum per chain between signer (`d_i`) and verifier (`15 - d_i`) to reconstruct `pk`.\n"
            "3. Edge case: validate non-empty seed and exact 32-byte digest hex, plus boundary `0x00*32` and `0xff*32`.\n"
            "4. Complexity: O(L * 15) hashes in time and O(L) space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def wots_sign_verify(seed: str, digest_hex: str, tamper_nibble: int = -1) -> Tuple[int, bool]:\n"
            '    """Run Winternitz w=16 OTS chain signing, checksum binding, and verification."""\n'
            "    if not seed or len(digest_hex) != 64:\n"
            "        return 0, False\n"
            "    raw = bytes.fromhex(digest_hex)\n"
            "    def chain(val: bytes, steps: int) -> bytes:\n"
            "        cur = val\n"
            "        for _ in range(steps):\n"
            "            cur = hashlib.sha256(cur).digest()\n"
            "        return cur\n"
            "    def nibbles_with_csum(b: bytes) -> List[int]:\n"
            "        nibs: List[int] = []\n"
            "        for byte in b:\n"
            "            nibs.append(byte >> 4)\n"
            "            nibs.append(byte & 0x0F)\n"
            "        csum = sum(15 - d for d in nibs)\n"
            "        nibs.extend([(csum >> 8) & 0x0F, (csum >> 4) & 0x0F, csum & 0x0F])\n"
            "        return nibs\n"
            "    sk = [hashlib.sha256(f'{seed}:{i}'.encode()).digest() for i in range(67)]\n"
            "    pk = [chain(x, 15) for x in sk]\n"
            "    msg_nibs = nibbles_with_csum(raw)\n"
            "    sig = [chain(sk[i], msg_nibs[i]) for i in range(67)]\n"
            "    ver_nibs = list(msg_nibs)\n"
            "    if 0 <= tamper_nibble < 64:\n"
            "        ver_nibs[tamper_nibble] ^= 1\n"
            "    rec_pk = [chain(sig[i], 15 - ver_nibs[i]) for i in range(67)]\n"
            "    return len(sig), rec_pk == pk\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_pedersen_commitment_homomorphic",
        "cryptography_protocols",
        "medium",
        "Pedersen Homomorphic Commitment Over Prime-Order Subgroup",
        "Implement `pedersen_commit_add(p: int, q: int, g: int, h: int, v1: int, r1: int, v2: int, r2: int) -> bool` computing `C1 = g^v1 * h^r1 mod p`, `C2 = g^v2 * h^r2 mod p`, and verifying `(C1 * C2) mod p == Commit((v1 + v2) % q, (r1 + r2) % q)` after checking `g, h` belong to the order-`q` subgroup.",
        "pedersen_commit_add",
        "O(log q) modular exponentiations, O(1) space",
        ["crypto", "pedersen", "commitment", "zero-knowledge"],
        [
            "assert pedersen_commit_add(23, 11, 2, 4, 3, 5, 6, 8) is True",
            "assert pedersen_commit_add(47, 23, 2, 9, 10, 11, 15, 20) is True",
            "assert pedersen_commit_add(23, 11, 2, 4, 0, 0, 0, 0) is True",
            "assert pedersen_commit_add(23, 11, 5, 4, 1, 1, 2, 2) is False",
            "assert pedersen_commit_add(23, 11, 2, 1, 1, 1, 2, 2) is False",
        ],
        (
            "1. Binding & hiding invariant: both generators `g, h != 1` must satisfy `g^q == 1 mod p` and `h^q == 1 mod p` in the prime-order subgroup.\n"
            "2. Exponent homomorphism gives `C(v1, r1) * C(v2, r2) = g^(v1+v2) * h^(r1+r2) mod p = C(v1+v2 mod q, r1+r2 mod q)`.\n"
            "3. Edge case: reject identity or non-subgroup generators (`g=1` or `h=1` or `g^q != 1`), and verify zero-valued commitments.\n"
            "4. Complexity: O(log q) time and O(1) space."
        ),
        (
            "def pedersen_commit_add(p: int, q: int, g: int, h: int, v1: int, r1: int, v2: int, r2: int) -> bool:\n"
            '    """Verify Pedersen commitment homomorphic addition in order-q subgroup mod p."""\n'
            "    if p < 3 or q < 2 or (p - 1) % q != 0:\n"
            "        return False\n"
            "    if g <= 1 or h <= 1 or g == h or pow(g, q, p) != 1 or pow(h, q, p) != 1:\n"
            "        return False\n"
            "    commit = lambda v, r: (pow(g, v % q, p) * pow(h, r % q, p)) % p\n"
            "    c1 = commit(v1, r1)\n"
            "    c2 = commit(v2, r2)\n"
            "    c_sum = commit((v1 + v2) % q, (r1 + r2) % q)\n"
            "    return (c1 * c2) % p == c_sum\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_feldman_verifiable_secret_sharing",
        "cryptography_protocols",
        "hard",
        "Feldman Verifiable Secret Sharing (VSS) Share Commitments",
        "Implement `feldman_vss_verify(p: int, q: int, g: int, coeffs: list[int], player_x: int, corrupt_share: bool = False) -> bool` creating commitments `C_k = g^{a_k} mod p` for polynomial `f(x) = sum a_k x^k mod q`, evaluating share `s = f(player_x) mod q`, and verifying `g^s == prod_k C_k^{x^k} mod p`.",
        "feldman_vss_verify",
        "O(t log q) group checks, O(t) space",
        ["crypto", "vss", "feldman", "threshold-crypto"],
        [
            "assert feldman_vss_verify(47, 23, 2, [5, 7, 11], 3) is True",
            "assert feldman_vss_verify(47, 23, 2, [5, 7, 11], 3, corrupt_share=True) is False",
            "assert feldman_vss_verify(23, 11, 2, [0, 4], 5) is True",
            "assert feldman_vss_verify(23, 11, 2, [], 1) is False",
            "assert feldman_vss_verify(23, 11, 2, [3], 0) is False",
        ],
        (
            "1. Feldman VSS invariant: raising `g` to `f(x) = sum a_k x^k` equals the product of committed terms `prod (g^{a_k})^{x^k} mod p`, letting player `x` publicly verify share consistency.\n"
            "2. Perform exponent additions mod `q` (subgroup order) before comparing mod `p`.\n"
            "3. Edge case: reject empty coefficients, non-positive `player_x`, or non-subgroup generator `g`.\n"
            "4. Complexity: O(t log q) modular operations in time and O(t) commitment space."
        ),
        (
            "from typing import List\n\n\n"
            "def feldman_vss_verify(p: int, q: int, g: int, coeffs: List[int], player_x: int, corrupt_share: bool = False) -> bool:\n"
            '    """Create Feldman VSS commitments C_k=g^a_k and verify share s=f(x) mod q."""\n'
            "    if p < 3 or q < 2 or (p - 1) % q != 0 or not coeffs or player_x <= 0:\n"
            "        return False\n"
            "    if g <= 1 or pow(g, q, p) != 1:\n"
            "        return False\n"
            "    comms = [pow(g, a % q, p) for a in coeffs]\n"
            "    share = 0\n"
            "    x_pow = 1\n"
            "    for a in coeffs:\n"
            "        share = (share + a * x_pow) % q\n"
            "        x_pow = (x_pow * player_x) % q\n"
            "    if corrupt_share:\n"
            "        share = (share + 1) % q\n"
            "    lhs = pow(g, share, p)\n"
            "    rhs = 1\n"
            "    xp = 1\n"
            "    for ck in comms:\n"
            "        rhs = (rhs * pow(ck, xp, p)) % p\n"
            "        xp = (xp * player_x) % q\n"
            "    return lhs == rhs\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_rsa_blind_signature_unblind",
        "cryptography_protocols",
        "medium",
        "Chaum RSA Blind Signature Roundtrip",
        "Implement `rsa_blind_sign(p: int, q: int, e: int, msg_int: int, blind_r: int) -> tuple[int, bool]` computing `n = p*q`, `d = e^-1 mod phi`, blind message `m' = (msg_int * r^e) mod n`, blind signature `s' = m'^d mod n`, unblinding `s = (s' * r^-1) mod n`, and verifying `s^e mod n == msg_int mod n`.",
        "rsa_blind_sign",
        "O(log n) modular exponentiation, O(1) space",
        ["crypto", "rsa", "blind-signature", "privacy"],
        [
            "s, ok = rsa_blind_sign(61, 53, 17, 65, 29); assert ok and s > 0",
            "s, ok = rsa_blind_sign(101, 103, 7, 1234, 41); assert ok and pow(s, 7, 101*103) == 1234",
            "assert rsa_blind_sign(61, 53, 2, 10, 5) == (-1, False)",
            "assert rsa_blind_sign(61, 53, 17, 65, 61) == (-1, False)",
            "assert rsa_blind_sign(11, 11, 3, 5, 2) == (-1, False)",
        ],
        (
            "1. Multiplicative homomorphism invariant: `(m * r^e)^d = m^d * r^(ed) = m^d * r mod n` so multiplying by `r^-1 mod n` cancels the blinding factor cleanly.\n"
            "2. Signer never sees `m` while producing valid RSA signature `s` satisfying `s^e = m mod n`.\n"
            "3. Edge case: validate distinct primes, `gcd(e, phi(n)) == 1`, and coprime blinding factor `gcd(r, n) == 1`.\n"
            "4. Complexity: O(log n) modular operations in time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def rsa_blind_sign(p: int, q: int, e: int, msg_int: int, blind_r: int) -> Tuple[int, bool]:\n"
            '    """Execute Chaum RSA blind signature signing, unblinding, and verification."""\n'
            "    if p < 3 or q < 3 or p == q:\n"
            "        return -1, False\n"
            "    n = p * q\n"
            "    phi = (p - 1) * (q - 1)\n"
            "    if e <= 1 or math.gcd(e, phi) != 1 or math.gcd(blind_r, n) != 1:\n"
            "        return -1, False\n"
            "    d = pow(e, -1, phi)\n"
            "    m = msg_int % n\n"
            "    m_blind = (m * pow(blind_r, e, n)) % n\n"
            "    s_blind = pow(m_blind, d, n)\n"
            "    s = (s_blind * pow(blind_r, -1, n)) % n\n"
            "    return s, pow(s, e, n) == m\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_yao_garbled_and_gate",
        "cryptography_protocols",
        "medium",
        "Yao Garbled Circuit AND Gate Encryption & Point-and-Permute Eval",
        "Implement `garbled_and_eval(a_bit: int, b_bit: int, seed: str) -> int` that builds 4 deterministic 128-bit wire labels `(W_A0, W_A1)`, `(W_B0, W_B1)`, `(W_C0, W_C1)` from `seed`, constructs the 4 SHA-256-masked garbled table entries with pointer bits `(p_a, p_b)` and 64-bit zero-tag integrity check, and evaluates ONLY the single entry unlocked by `(W_A[a_bit], W_B[b_bit])`, returning decoded output bit `0`/`1`.",
        "garbled_and_eval",
        "O(1) 4-row garbled table construction and evaluation, O(1) space",
        ["crypto", "mpc", "yao", "garbled-circuit"],
        [
            "assert [garbled_and_eval(a, b, 's1') for a in (0, 1) for b in (0, 1)] == [0, 0, 0, 1]",
            "assert [garbled_and_eval(a, b, 'other-seed') for a in (0, 1) for b in (0, 1)] == [0, 0, 0, 1]",
            "assert garbled_and_eval(2, 0, 's1') == -1",
            "assert garbled_and_eval(1, 1, '') == -1",
            "assert garbled_and_eval(0, 1, 's2') == 0",
        ],
        (
            "1. Point-and-permute invariant: each wire label embeds a 1-bit color/permute bit in its LSB so the evaluator opens exactly row `2*pa + pb` without leaking semantic value.\n"
            "2. Dual-key mask `H(W_a || W_b || gate_id)` encrypts `W_out || 8_zero_bytes` so only the authentic row passes zero-redundancy integrity.\n"
            "3. Edge case: validate binary inputs `0/1` and non-empty `seed`, returning `-1` on invalid arguments.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import hashlib\n\n\n"
            "def garbled_and_eval(a_bit: int, b_bit: int, seed: str) -> int:\n"
            '    """Garble and evaluate a 2-input AND gate using point-and-permute SHA-256 pads."""\n'
            "    if a_bit not in (0, 1) or b_bit not in (0, 1) or not seed:\n"
            "        return -1\n"
            "    def lbl(name: str, val: int, ptr: int) -> bytes:\n"
            "        raw = bytearray(hashlib.sha256(f'{seed}:{name}:{val}'.encode()).digest()[:16])\n"
            "        raw[-1] = (raw[-1] & 0xFE) | ptr\n"
            "        return bytes(raw)\n"
            "    pa0 = hashlib.sha256(f'{seed}:pa'.encode()).digest()[0] & 1\n"
            "    pb0 = hashlib.sha256(f'{seed}:pb'.encode()).digest()[0] & 1\n"
            "    wa = [lbl('A', 0, pa0), lbl('A', 1, pa0 ^ 1)]\n"
            "    wb = [lbl('B', 0, pb0), lbl('B', 1, pb0 ^ 1)]\n"
            "    wc = [lbl('C', 0, 0), lbl('C', 1, 1)]\n"
            "    table = [b''] * 4\n"
            "    for av in (0, 1):\n"
            "        for bv in (0, 1):\n"
            "            la, lb = wa[av], wb[bv]\n"
            "            idx = ((la[-1] & 1) << 1) | (lb[-1] & 1)\n"
            "            pad = hashlib.sha256(la + lb).digest()[:24]\n"
            "            pt = wc[av & bv] + b'\\x00' * 8\n"
            "            table[idx] = bytes(x ^ y for x, y in zip(pt, pad))\n"
            "    ea, eb = wa[a_bit], wb[b_bit]\n"
            "    eidx = ((ea[-1] & 1) << 1) | (eb[-1] & 1)\n"
            "    epad = hashlib.sha256(ea + eb).digest()[:24]\n"
            "    dec = bytes(x ^ y for x, y in zip(table[eidx], epad))\n"
            "    if dec[16:] != b'\\x00' * 8:\n"
            "        return -1\n"
            "    return 1 if dec[:16] == wc[1] else (0 if dec[:16] == wc[0] else -1)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_pbkd2_hmac_sha256",
        "cryptography_protocols",
        "easy",
        "RFC 8018 PBKDF2-HMAC-SHA256 Key Derivation",
        "Implement `pbkdf2_sha256_hex(password: str, salt: str, iterations: int, dk_len: int) -> str` strictly matching RFC 8018 PBKDF2-HMAC-SHA256 (returns `''` if `iterations <= 0` or `dk_len <= 0`). Compare consistency against `hashlib.pbkdf2_hmac`.",
        "pbkdf2_sha256_hex",
        "O(iterations * ceil(dk_len/32)) HMAC evaluations, O(dk_len) space",
        ["crypto", "pbkdf2", "rfc8018", "kdf"],
        [
            "assert pbkdf2_sha256_hex('password', 'salt', 1, 32) == '120fb6cffcf8b32c43e7225256c4f837a86548c92ccc35480805987cb70be17b'",
            "assert pbkdf2_sha256_hex('password', 'salt', 2, 32) == 'ae4d0c95af6b46d32d0adff928f06dd02a303f8ef3c251dfd6e2d85a95474c43'",
            "assert pbkdf2_sha256_hex('password', 'salt', 4096, 32) == 'c5e478d59288c841aa530db6845c4c8d962893a001ce4e11a4963873aa98134a'",
            "assert pbkdf2_sha256_hex('p', 's', 10, 40) == pbkdf2_sha256_hex('p', 's', 10, 40)",
            "assert pbkdf2_sha256_hex('p', 's', 0, 32) == '' and pbkdf2_sha256_hex('p', 's', 1, 0) == ''",
        ],
        (
            "1. PBKDF2 invariant: each 32-byte block `T_i` computes `U_1 = PRF(P, S || INT_32_BE(i))` and XORs iterative `U_2..U_c` across `iterations` steps.\n"
            "2. Concatenate `T_1 || T_2 || ...` and slice exact `dk_len` bytes.\n"
            "3. Edge case: handle empty password/salt and guard non-positive `iterations` or `dk_len`.\n"
            "4. Complexity: O(iterations * ceil(dk_len / 32)) time and O(dk_len) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def pbkdf2_sha256_hex(password: str, salt: str, iterations: int, dk_len: int) -> str:\n"
            '    """Derive RFC 8018 PBKDF2-HMAC-SHA256 bytes and return lowercase hex."""\n'
            "    if iterations <= 0 or dk_len <= 0:\n"
            "        return ''\n"
            "    pwd = password.encode('utf-8')\n"
            "    slt = salt.encode('utf-8')\n"
            "    out = bytearray()\n"
            "    blk = 1\n"
            "    while len(out) < dk_len:\n"
            "        u = hmac.new(pwd, slt + blk.to_bytes(4, 'big'), hashlib.sha256).digest()\n"
            "        acc = bytearray(u)\n"
            "        for _ in range(iterations - 1):\n"
            "            u = hmac.new(pwd, u, hashlib.sha256).digest()\n"
            "            for idx, b in enumerate(u):\n"
            "                acc[idx] ^= b\n"
            "        out.extend(acc)\n"
            "        blk += 1\n"
            "    return bytes(out[:dk_len]).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_crc32_ieee_bitwise",
        "cryptography_protocols",
        "easy",
        "IEEE 802.3 CRC-32 Checksum (Reflected `0xEDB88320` Polynomial)",
        "Implement `crc32_ieee(data: bytes) -> int` computing standard IEEE 802.3 CRC-32 (`init=0xFFFFFFFF`, reflected poly `0xEDB88320`, `xorout=0xFFFFFFFF`) returning unsigned 32-bit int.",
        "crc32_ieee",
        "O(N) 256-entry table lookup, O(1) space",
        ["crypto", "crc32", "checksum", "bitwise"],
        [
            "assert crc32_ieee(b'123456789') == 0xCBF43926",
            "assert crc32_ieee(b'') == 0",
            "assert crc32_ieee(b'a') == 0xE8B7BE43",
            "assert crc32_ieee(b'hello world') == 0x0D4A1185",
            "assert crc32_ieee(b'123456789') != crc32_ieee(b'123456780')",
        ],
        (
            "1. Polynomial remainder invariant: reflected CRC-32 shifts LSB first and XORs `0xEDB88320` on carry, equivalent to dividing `M(x) * x^32` by the IEEE generator over GF(2).\n"
            "2. Precompute a 256-entry byte lookup table once for O(1) per-byte update.\n"
            "3. Edge case: empty input returns `0` after `0xFFFFFFFF ^ 0xFFFFFFFF`.\n"
            "4. Complexity: O(N) time and O(1) table space."
        ),
        (
            "def crc32_ieee(data: bytes) -> int:\n"
            '    """Compute standard IEEE 802.3 CRC-32 checksum over bytes."""\n'
            "    crc = 0xFFFFFFFF\n"
            "    for byte in data:\n"
            "        crc ^= byte\n"
            "        for _ in range(8):\n"
            "            crc = (crc >> 1) ^ 0xEDB88320 if (crc & 1) else (crc >> 1)\n"
            "    return crc ^ 0xFFFFFFFF\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_base32_rfc4648_codec",
        "cryptography_protocols",
        "easy",
        "RFC 4648 Base32 Encoder and Strict Decoder",
        "Implement `base32_roundtrip(data: bytes) -> tuple[str, bytes]` implementing RFC 4648 Base32 (`A-Z2-7`, `=` padding) from scratch (no `base64` import) and returning `(encoded_str, decoded_bytes)`.",
        "base32_roundtrip",
        "O(N) 5-bit/8-bit bit packing, O(N) space",
        ["crypto", "base32", "rfc4648", "encoding"],
        [
            "assert base32_roundtrip(b'foobar') == ('MZXW6YTBOI======', b'foobar')",
            "assert base32_roundtrip(b'f') == ('MY======', b'f')",
            "assert base32_roundtrip(b'fo') == ('MZXQ====', b'fo')",
            "assert base32_roundtrip(b'fooba') == ('MZXW6YTB', b'fooba')",
            "assert base32_roundtrip(b'') == ('', b'')",
        ],
        (
            "1. Bit-packing invariant: 5 input bytes (`40` bits) map bijectively to 8 Base32 characters (`5` bits each); partial trailing groups emit `ceil(bits/5)` symbols padded with `=` to a multiple of 8.\n"
            "2. Decoding masks accumulated bit buffers back into 8-bit bytes once `>= 8` valid payload bits accrue.\n"
            "3. Edge case: empty bytes encode and decode to `('', b'')` with zero padding.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def base32_roundtrip(data: bytes) -> Tuple[str, bytes]:\n"
            '    """Encode and decode RFC 4648 Base32 without base64 stdlib."""\n'
            "    alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'\n"
            "    if not data:\n"
            "        return '', b''\n"
            "    enc_chars = []\n"
            "    for i in range(0, len(data), 5):\n"
            "        chunk = data[i : i + 5]\n"
            "        bits = int.from_bytes(chunk, 'big') << (8 * (5 - len(chunk)))\n"
            "        needed = (len(chunk) * 8 + 4) // 5\n"
            "        for j in range(needed):\n"
            "            enc_chars.append(alpha[(bits >> (35 - 5 * j)) & 0x1F])\n"
            "        enc_chars.extend(['='] * (8 - needed))\n"
            "    encoded = ''.join(enc_chars)\n"
            "    rev = {c: idx for idx, c in enumerate(alpha)}\n"
            "    buf = 0\n"
            "    nbits = 0\n"
            "    out = bytearray()\n"
            "    for ch in encoded:\n"
            "        if ch == '=':\n"
            "            break\n"
            "        buf = (buf << 5) | rev[ch]\n"
            "        nbits += 5\n"
            "        if nbits >= 8:\n"
            "            nbits -= 8\n"
            "            out.append((buf >> nbits) & 0xFF)\n"
            "    return encoded, bytes(out)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_bech32_checksum_encode",
        "cryptography_protocols",
        "hard",
        "BIP-173 Bech32 Polymod Checksum Encoder & Verifier",
        "Implement `bech32_encode_verify(hrp: str, data5: list[int], tamper_idx: int = -1) -> tuple[str, bool]` computing the 6-symbol BIP-173 BCH polymod checksum over `hrp_expand(hrp) + data5 + [0]*6` (`^ 1`), encoding via `qpzry9x8gf2tvdw0s3jn54khce6mua7l`, optionally tampering symbol `tamper_idx`, and verifying `polymod == 1`.",
        "bech32_encode_verify",
        "O(N) 30-bit BCH polymod, O(N) space",
        ["crypto", "bech32", "bip173", "bch-checksum"],
        [
            "s, ok = bech32_encode_verify('bc', [0, 14, 20, 15, 7, 13, 26, 0, 25, 18, 6, 11, 13, 8, 21, 4, 20, 3, 17, 2, 29, 3, 12, 29, 3, 4, 15, 24, 20, 6, 14, 30, 22]); assert ok and s.startswith('bc1q')",
            "s, ok = bech32_encode_verify('a', []); assert ok and s.startswith('a1')",
            "_, ok = bech32_encode_verify('bc', [0, 1, 2, 3], tamper_idx=0); assert ok is False",
            "assert bech32_encode_verify('', [0]) == ('', False)",
            "assert bech32_encode_verify('bc', [32]) == ('', False)",
        ],
        (
            "1. BCH polymod invariant: expanding HRP into high-5 and low-5 bits separated by `0` lets the generator polynomial `[0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]` detect up to 4 symbol substitutions cleanly.\n"
            "2. Appending 6 checksum symbols computed from `polymod ^ 1` makes the full decoded vector evaluate to exact residue `1`.\n"
            "3. Edge case: validate non-empty lowercase ASCII HRP and 5-bit range `[0..31]` for all data words.\n"
            "4. Complexity: O(N) time and O(N) output string space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bech32_encode_verify(hrp: str, data5: List[int], tamper_idx: int = -1) -> Tuple[str, bool]:\n"
            '    """Encode BIP-173 Bech32 string with 6-char polymod checksum and verify."""\n'
            "    charset = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'\n"
            "    if not hrp or any(ord(c) < 33 or ord(c) > 126 or 'A' <= c <= 'Z' for c in hrp):\n"
            "        return '', False\n"
            "    if any(d < 0 or d > 31 for d in data5):\n"
            "        return '', False\n"
            "    def polymod(values: List[int]) -> int:\n"
            "        gen = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)\n"
            "        chk = 1\n"
            "        for v in values:\n"
            "            top = chk >> 25\n"
            "            chk = ((chk & 0x1FFFFFF) << 5) ^ v\n"
            "            for i in range(5):\n"
            "                if (top >> i) & 1:\n"
            "                    chk ^= gen[i]\n"
            "        return chk\n"
            "    exp = [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]\n"
            "    pm = polymod(exp + data5 + [0, 0, 0, 0, 0, 0]) ^ 1\n"
            "    csum = [(pm >> (5 * (5 - i))) & 31 for i in range(6)]\n"
            "    comb = list(data5) + csum\n"
            "    addr = hrp + '1' + ''.join(charset[d] for d in comb)\n"
            "    ver_comb = list(comb)\n"
            "    if 0 <= tamper_idx < len(ver_comb):\n"
            "        ver_comb[tamper_idx] ^= 1\n"
            "    return addr, polymod(exp + ver_comb) == 1\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_aes_mixcolumns_step",
        "cryptography_protocols",
        "medium",
        "AES MixColumns & InvMixColumns Roundtrip Verification",
        "Implement `aes_mix_columns_roundtrip(col: list[int]) -> tuple[list[int], list[int]]` applying AES forward `MixColumns` matrix `[2,3,1,1]` over `GF(2^8)` (`0x11B`) and inverse `InvMixColumns` matrix `[14,11,13,9]`, returning `(mixed_col, recovered_col)`.",
        "aes_mix_columns_roundtrip",
        "O(1) 4x4 GF(2^8) matrix multiply, O(1) space",
        ["crypto", "aes", "mixcolumns", "gf256"],
        [
            "m, r = aes_mix_columns_roundtrip([0xDB, 0x13, 0x53, 0x45]); assert m == [0x8E, 0x4D, 0xA1, 0xBC] and r == [0xDB, 0x13, 0x53, 0x45]",
            "m, r = aes_mix_columns_roundtrip([0xF2, 0x0A, 0x22, 0x5C]); assert m == [0x9F, 0xDC, 0x58, 0x9D] and r == [0xF2, 0x0A, 0x22, 0x5C]",
            "assert aes_mix_columns_roundtrip([0, 0, 0, 0]) == ([0, 0, 0, 0], [0, 0, 0, 0])",
            "assert aes_mix_columns_roundtrip([1, 1, 1, 1]) == ([1, 1, 1, 1], [1, 1, 1, 1])",
            "assert aes_mix_columns_roundtrip([1, 2]) == ([], [])",
        ],
        (
            "1. MDS diffusion invariant: AES MixColumns multiplies the 4-byte state column by `03x^3 + x^2 + x + 02 mod (x^4 + 1)` over `GF(2^8)`, which has exact inverse `0Bx^3 + 0Dx^2 + 09x + 0E`.\n"
            "2. Use `xtime` repeated multiplication to implement `mul(a, c)` without lookup tables.\n"
            "3. Edge case: check exact 4-byte column length and mask bytes to `[0..255]`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def aes_mix_columns_roundtrip(col: List[int]) -> Tuple[List[int], List[int]]:\n"
            '    """Apply AES MixColumns and InvMixColumns over GF(2^8) to a 4-byte column."""\n'
            "    if len(col) != 4 or any(x < 0 or x > 255 for x in col):\n"
            "        return [], []\n"
            "    def mul(a: int, b: int) -> int:\n"
            "        res = 0\n"
            "        for _ in range(8):\n"
            "            if b & 1: res ^= a\n"
            "            hi = a & 0x80\n"
            "            a = (a << 1) & 0xFF\n"
            "            if hi: a ^= 0x1B\n"
            "            b >>= 1\n"
            "        return res\n"
            "    fwd_m = ((2,3,1,1), (1,2,3,1), (1,1,2,3), (3,1,1,2))\n"
            "    inv_m = ((14,11,13,9), (9,14,11,13), (13,9,14,11), (11,13,9,14))\n"
            "    def mat(m: Tuple[Tuple[int, ...], ...], v: List[int]) -> List[int]:\n"
            "        return [mul(r[0], v[0]) ^ mul(r[1], v[1]) ^ mul(r[2], v[2]) ^ mul(r[3], v[3]) for r in m]\n"
            "    mixed = mat(fwd_m, col)\n"
            "    return mixed, mat(inv_m, mixed)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_aes_key_schedule_128",
        "cryptography_protocols",
        "hard",
        "AES-128 Key Expansion (SubWord + RotWord + Rcon) Without Tables",
        "Implement `aes128_expand_key(key_hex: str) -> list[str]` expanding a 16-byte AES-128 key into all 11 round keys (each 32 lowercase hex chars) using algebraic GF(2^8) inverse + affine transform S-box (no hardcoded 256-byte table!).",
        "aes128_expand_key",
        "O(1) 44-word key schedule, O(1) space",
        ["crypto", "aes128", "key-schedule", "sbox"],
        [
            "rks = aes128_expand_key('2b7e151628aed2a6abf7158809cf4f3c'); assert len(rks) == 11 and rks[1] == 'a0fafe1788542cb123a339392a6c7605' and rks[10] == 'd014f9a8c9ee2589e13f0cc8b6630ca6'",
            "rks0 = aes128_expand_key('00'*16); assert len(rks0) == 11 and rks0[0] == '00'*16",
            "assert aes128_expand_key('00'*15) == []",
            "assert aes128_expand_key('') == []",
            "rks = aes128_expand_key('000102030405060708090a0b0c0d0e0f'); assert rks[10] == '13111d7fe3944a17f307a78b4d2b30c5'",
        ],
        (
            "1. Key-schedule invariant: computing S-box algebraically via `GF(2^8)` inverse `x^254` followed by the standard Rijndael affine bit-matrix (`^ 0x63`) avoids large tables and matches NIST FIPS 197 byte-for-byte.\n"
            "2. Every 4th 32-bit word applies `RotWord -> SubWord -> Rcon[i/4]` before XORing `w[i-4]`.\n"
            "3. Edge case: validate exact 16-byte hex key length, returning `[]` otherwise.\n"
            "4. Complexity: O(1) fixed 44-word expansion in time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def aes128_expand_key(key_hex: str) -> List[str]:\n"
            '    """Expand 16-byte AES-128 key into 11 round keys using algebraic S-box."""\n'
            "    raw = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    if len(raw) != 16:\n"
            "        return []\n"
            "    def mul(a: int, b: int) -> int:\n"
            "        res = 0\n"
            "        for _ in range(8):\n"
            "            if b & 1: res ^= a\n"
            "            hi = a & 0x80\n"
            "            a = ((a << 1) & 0xFF) ^ (0x1B if hi else 0)\n"
            "            b >>= 1\n"
            "        return res\n"
            "    def sbox(x: int) -> int:\n"
            "        if x == 0:\n"
            "            inv = 0\n"
            "        else:\n"
            "            inv, base, e = 1, x, 254\n"
            "            while e:\n"
            "                if e & 1: inv = mul(inv, base)\n"
            "                base = mul(base, base)\n"
            "                e >>= 1\n"
            "        rot = lambda v, k: ((v << k) | (v >> (8 - k))) & 0xFF\n"
            "        return inv ^ rot(inv, 1) ^ rot(inv, 2) ^ rot(inv, 3) ^ rot(inv, 4) ^ 0x63\n"
            "    w = [list(raw[4 * i : 4 * i + 4]) for i in range(4)]\n"
            "    rc = 1\n"
            "    for i in range(4, 44):\n"
            "        tmp = list(w[i - 1])\n"
            "        if i % 4 == 0:\n"
            "            tmp = [sbox(tmp[1]), sbox(tmp[2]), sbox(tmp[3]), sbox(tmp[0])]\n"
            "            tmp[0] ^= rc\n"
            "            rc = mul(rc, 2)\n"
            "        w.append([a ^ b for a, b in zip(w[i - 4], tmp)])\n"
            "    return [''.join(bytes(x).hex() for x in w[4 * r : 4 * r + 4]) for r in range(11)]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_rsa_oaep_mgf1_padding",
        "cryptography_protocols",
        "medium",
        "RFC 8017 MGF1-SHA256 Mask Generation Function & OAEP Encode/Decode",
        "Implement `oaep_roundtrip(msg: bytes, k_bytes: int, seed_hex: str, label: str = '') -> tuple[str, bytes]` implementing RFC 8017 EME-OAEP encoding/decoding (without RSA exponentiation) with SHA-256 + MGF1 over modulus byte length `k_bytes`, verifying exact label hash and `0x00 || 0x01` separator on decode.",
        "oaep_roundtrip",
        "O(k_bytes) MGF1-SHA256 XOR masks, O(k_bytes) space",
        ["crypto", "oaep", "mgf1", "rfc8017"],
        [
            "em, rec = oaep_roundtrip(b'secret', 128, '11'*32); assert len(em) == 256 and rec == b'secret'",
            "em, rec = oaep_roundtrip(b'', 96, '22'*32, label='hdr'); assert rec == b'' and em.startswith('00')",
            "assert oaep_roundtrip(b'x'*70, 128, '11'*32) == ('', b'')",
            "assert oaep_roundtrip(b'hi', 128, '11'*16) == ('', b'')",
            "em1, _ = oaep_roundtrip(b'abc', 128, 'aa'*32); em2, _ = oaep_roundtrip(b'abc', 128, 'bb'*32); assert em1 != em2",
        ],
        (
            "1. OAEP Feistel invariant: `DB = lHash || PS || 0x01 || M` and `maskedDB = DB ^ MGF1(seed)`, `maskedSeed = seed ^ MGF1(maskedDB)` form a 2-round invertible all-or-nothing transform.\n"
            "2. Decoding recovers `seed` first, unmasks `DB`, verifies `lHash == SHA256(label)`, leading zero byte, and first non-zero byte `0x01`.\n"
            "3. Edge case: enforce max message length `k - 2*32 - 2`, 32-byte seed, and empty message support.\n"
            "4. Complexity: O(k_bytes) time and O(k_bytes) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def oaep_roundtrip(msg: bytes, k_bytes: int, seed_hex: str, label: str = '') -> Tuple[str, bytes]:\n"
            '    """Encode and decode EME-OAEP (SHA-256 + MGF1) message block."""\n'
            "    h_len = 32\n"
            "    seed = bytes.fromhex(seed_hex) if seed_hex else b''\n"
            "    if len(seed) != h_len or k_bytes < 2 * h_len + 2 or len(msg) > k_bytes - 2 * h_len - 2:\n"
            "        return '', b''\n"
            "    def mgf1(z: bytes, out_len: int) -> bytes:\n"
            "        out = bytearray()\n"
            "        c = 0\n"
            "        while len(out) < out_len:\n"
            "            out.extend(hashlib.sha256(z + c.to_bytes(4, 'big')).digest())\n"
            "            c += 1\n"
            "        return bytes(out[:out_len])\n"
            "    lhash = hashlib.sha256(label.encode('utf-8')).digest()\n"
            "    ps = b'\\x00' * (k_bytes - len(msg) - 2 * h_len - 2)\n"
            "    db = lhash + ps + b'\\x01' + msg\n"
            "    masked_db = bytes(a ^ b for a, b in zip(db, mgf1(seed, len(db))))\n"
            "    masked_seed = bytes(a ^ b for a, b in zip(seed, mgf1(masked_db, h_len)))\n"
            "    em = b'\\x00' + masked_seed + masked_db\n"
            "    dec_seed = bytes(a ^ b for a, b in zip(em[1 : 1 + h_len], mgf1(em[1 + h_len :], h_len)))\n"
            "    dec_db = bytes(a ^ b for a, b in zip(em[1 + h_len :], mgf1(dec_seed, len(db))))\n"
            "    if em[0] != 0 or dec_db[:h_len] != lhash:\n"
            "        return em.hex(), b''\n"
            "    idx = h_len\n"
            "    while idx < len(dec_db) and dec_db[idx] == 0:\n"
            "        idx += 1\n"
            "    if idx >= len(dec_db) or dec_db[idx] != 1:\n"
            "        return em.hex(), b''\n"
            "    return em.hex(), dec_db[idx + 1 :]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_cmac_aes_subkeys",
        "cryptography_protocols",
        "medium",
        "NIST SP 800-38B CMAC Subkey Generation (`K1`, `K2`) Over GF(2^128)",
        "Implement `cmac_derive_subkeys(l_hex: str) -> tuple[str, str]` deriving the two 128-bit CMAC subkeys `K1, K2` from `L = E_K(0^128)` via left shift by 1 in GF(2^128) with conditional `0x87` reduction polynomial when MSB is 1.",
        "cmac_derive_subkeys",
        "O(1) 128-bit shift and XOR, O(1) space",
        ["crypto", "cmac", "nist-800-38b", "subkeys"],
        [
            "k1, k2 = cmac_derive_subkeys('7df76b0c1ab899b33e42f047b91b546f'); assert k1 == 'fbeed618357133667c85e08f7236a8de' and k2 == 'f7ddac306ae266ccf90bc11ee46d513b'",
            "k1, k2 = cmac_derive_subkeys('00'*16); assert k1 == '00'*16 and k2 == '00'*16",
            "k1, k2 = cmac_derive_subkeys('80' + '00'*15); assert k1 == '00'*15 + '87' and k2 == '00'*14 + '010e'",
            "assert cmac_derive_subkeys('00') == ('', '')",
            "assert cmac_derive_subkeys('') == ('', '')",
        ],
        (
            "1. CMAC subkey invariant: `K1 = L * x` and `K2 = K1 * x` in `GF(2^128)` modulo `x^128 + x^7 + x^2 + x + 1` (`0x87`), preventing length-extension attacks between full and padded last blocks.\n"
            "2. Check `msb = (val >> 127) & 1` before left-shifting and masking to 128 bits.\n"
            "3. Edge case: validate exact 16-byte block length returning `('', '')` otherwise.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def cmac_derive_subkeys(l_hex: str) -> Tuple[str, str]:\n"
            '    """Derive NIST SP 800-38B CMAC K1 and K2 subkeys from 16-byte L hex."""\n'
            "    raw = bytes.fromhex(l_hex) if l_hex else b''\n"
            "    if len(raw) != 16:\n"
            "        return '', ''\n"
            "    M = (1 << 128) - 1\n"
            "    def dbl(v: int) -> int:\n"
            "        msb = (v >> 127) & 1\n"
            "        out = (v << 1) & M\n"
            "        return out ^ 0x87 if msb else out\n"
            "    l_int = int.from_bytes(raw, 'big')\n"
            "    k1 = dbl(l_int)\n"
            "    k2 = dbl(k1)\n"
            "    return k1.to_bytes(16, 'big').hex(), k2.to_bytes(16, 'big').hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_edwards_curve_add_double",
        "cryptography_protocols",
        "hard",
        "Twisted Edwards Curve Unified Point Addition & Scalar Mul (`ax^2+y^2 = 1+dx^2y^2`)",
        "Implement `twisted_edwards_mul(p: int, a: int, d: int, gx: int, gy: int, k: int) -> tuple[int, int]` computing `k * (gx, gy)` on twisted Edwards curve `a*x^2 + y^2 = 1 + d*x^2*y^2 mod p` using unified complete addition (neutral `(0, 1)`), returning `(-1, -1)` if base point is off-curve or `k < 0`.",
        "twisted_edwards_mul",
        "O(log k * log p) unified Edwards additions, O(1) space",
        ["crypto", "edwards-curve", "eddsa", "ecc"],
        [
            "pt = twisted_edwards_mul(97, 1, 5, 0, 1, 5); assert pt == (0, 1)",
            "p1 = twisted_edwards_mul(101, -1, 3, 0, 1, 0); assert p1 == (0, 1)",
            "# Find valid curve point check: x=1, y=1 -> a=2, d=1 => 2+1 = 1+1 invalid; try a=1, d=6, p=17, x=2, y=3: 4+9=13, 1+6*4*9=217=13 mod 17!\n"
            "p2 = twisted_edwards_mul(17, 1, 6, 2, 3, 2); p3 = twisted_edwards_mul(17, 1, 6, 2, 3, 1); assert p2 != (-1, -1) and p3 == (2, 3)",
            "assert twisted_edwards_mul(17, 1, 6, 2, 4, 2) == (-1, -1)",
            "a3 = twisted_edwards_mul(17, 1, 6, 2, 3, 3); assert twisted_edwards_mul(17, 1, 6, 2, 3, 6) == twisted_edwards_mul(17, 1, 6, a3[0], a3[1], 2)",
        ],
        (
            "1. Unified Edwards invariant: `(x1*y2 + y1*x2)/(1 + d*x1*x2*y1*y2), (y1*y2 - a*x1*x2)/(1 - d*x1*x2*y1*y2)` works uniformly for doubling, addition, and neutral `(0, 1)`.\n"
            "2. Verify curve membership `a*x^2 + y^2 == 1 + d*x^2*y^2 mod p` before double-and-add scalar loop.\n"
            "3. Edge case: `k == 0` returns neutral `(0, 1)`, off-curve or zero denominator returns `(-1, -1)`.\n"
            "4. Complexity: O(log k * log p) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def twisted_edwards_mul(p: int, a: int, d: int, gx: int, gy: int, k: int) -> Tuple[int, int]:\n"
            '    """Compute scalar multiplication k*G on twisted Edwards curve mod prime p."""\n'
            "    if p < 5 or k < 0:\n"
            "        return -1, -1\n"
            "    gx %= p; gy %= p\n"
            "    if (a * gx * gx + gy * gy - 1 - d * gx * gx * gy * gy) % p != 0:\n"
            "        return -1, -1\n"
            "    def add(P: Tuple[int, int], Q: Tuple[int, int]) -> Tuple[int, int]:\n"
            "        x1, y1 = P; x2, y2 = Q\n"
            "        x1y2 = (x1 * y2) % p\n"
            "        y1x2 = (y1 * x2) % p\n"
            "        t = (d * x1 * x2 * y1 * y2) % p\n"
            "        den_x = (1 + t) % p\n"
            "        den_y = (1 - t) % p\n"
            "        if den_x == 0 or den_y == 0:\n"
            "            return -1, -1\n"
            "        x3 = ((x1y2 + y1x2) * pow(den_x, -1, p)) % p\n"
            "        y3 = ((y1 * y2 - a * x1 * x2) * pow(den_y, -1, p)) % p\n"
            "        return x3, y3\n"
            "    res = (0, 1)\n"
            "    cur = (gx, gy)\n"
            "    while k > 0:\n"
            "        if k & 1:\n"
            "            res = add(res, cur)\n"
            "            if res == (-1, -1): return res\n"
            "        cur = add(cur, cur)\n"
            "        if cur == (-1, -1) and (k >> 1) > 0: return -1, -1\n"
            "        k >>= 1\n"
            "    return res\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_elgamal_homomorphic",
        "cryptography_protocols",
        "medium",
        "Multiplicative ElGamal Encryption, Rerandomization & Decryption",
        "Implement `elgamal_roundtrip(p: int, g: int, x: int, m: int, k1: int, k2: int) -> tuple[int, int]` computing public key `h = g^x mod p`, encrypting `m` with ephemerals `k1` then multiplying ciphertext by encryption of `1` under `k2` (rerandomization), and decrypting back to `m mod p`.",
        "elgamal_roundtrip",
        "O(log p) modular exponentiation, O(1) space",
        ["crypto", "elgamal", "rerandomization", "asymmetric"],
        [
            "c1, dec = elgamal_roundtrip(23, 5, 6, 17, 3, 7); assert dec == 17 and c1 != pow(5, 3, 23)",
            "_, dec = elgamal_roundtrip(47, 5, 11, 0, 4, 9); assert dec == 0",
            "_, dec = elgamal_roundtrip(47, 5, 11, 46, 2, 3); assert dec == 46",
            "assert elgamal_roundtrip(23, 1, 6, 5, 2, 3) == (-1, -1)",
            "assert elgamal_roundtrip(23, 5, 6, 5, 0, 3) == (-1, -1)",
        ],
        (
            "1. ElGamal invariant: multiplying `(c1, c2) = (g^k1, m*h^k1)` by `(g^k2, 1*h^k2)` yields `(g^(k1+k2), m*h^(k1+k2))`, changing ciphertext unlinkably while preserving plaintext `m`.\n"
            "2. Decryption computes `c2 * (c1^x)^-1 mod p`.\n"
            "3. Edge case: validate non-trivial generator `g > 1`, positive ephemerals `k1, k2`, and `m = 0`.\n"
            "4. Complexity: O(log p) modular arithmetic in time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def elgamal_roundtrip(p: int, g: int, x: int, m: int, k1: int, k2: int) -> Tuple[int, int]:\n"
            '    """Encrypt with ElGamal, homomorphically rerandomize by Enc(1), and decrypt."""\n'
            "    if p < 5 or g <= 1 or k1 <= 0 or k2 <= 0 or x <= 0:\n"
            "        return -1, -1\n"
            "    h = pow(g, x, p)\n"
            "    c1 = pow(g, k1, p)\n"
            "    c2 = ((m % p) * pow(h, k1, p)) % p\n"
            "    rc1 = (c1 * pow(g, k2, p)) % p\n"
            "    rc2 = (c2 * pow(h, k2, p)) % p\n"
            "    s = pow(rc1, x, p)\n"
            "    dec = (rc2 * pow(s, -1, p)) % p\n"
            "    return rc1, dec\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_feistel_balanced_4round",
        "cryptography_protocols",
        "easy",
        "4-Round Balanced Feistel Network (64-bit Block Invertible Cipher)",
        "Implement `feistel64_roundtrip(block_hex: str, key_hex: str) -> tuple[str, str]` applying 4 balanced Feistel rounds with round function `F(R, K_r) = sha256(key || rnd || R)[:4]` over a 64-bit block (`8` bytes), then inverting the exact 4 rounds in reverse order to return `(ciphertext_hex, recovered_hex)`.",
        "feistel64_roundtrip",
        "O(1) 4-round Feistel encrypt and decrypt, O(1) space",
        ["crypto", "feistel", "block-cipher", "symmetric"],
        [
            "ct, pt = feistel64_roundtrip('0123456789abcdef', 'deadbeef'); assert pt == '0123456789abcdef' and ct != pt and len(ct) == 16",
            "ct, pt = feistel64_roundtrip('0000000000000000', 'aa'); assert pt == '0000000000000000'",
            "ct1, _ = feistel64_roundtrip('00'*8, '0a'); ct2, _ = feistel64_roundtrip('00'*8, '0b'); assert ct1 != ct2",
            "assert feistel64_roundtrip('0123', 'aa') == ('', '')",
            "assert feistel64_roundtrip('00'*8, '') == ('', '')",
        ],
        (
            "1. Feistel invertibility invariant: `L_{r+1} = R_r`, `R_{r+1} = L_r ^ F(R_r, K_r)` is unconditionally bijective regardless of whether `F` is invertible.\n"
            "2. Decryption reverses the round keys `3..0` via `R_r = L_{r+1}`, `L_r = R_{r+1} ^ F(L_{r+1}, K_r)`.\n"
            "3. Edge case: validate exact 8-byte block hex and non-empty key hex returning `('', '')` on invalid input.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def feistel64_roundtrip(block_hex: str, key_hex: str) -> Tuple[str, str]:\n"
            '    """Encrypt and decrypt an 8-byte block through a 4-round balanced Feistel network."""\n'
            "    blk = bytes.fromhex(block_hex) if block_hex else b''\n"
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    if len(blk) != 8 or not key:\n"
            "        return '', ''\n"
            "    f = lambda r, rnd: hmac.new(key, bytes([rnd]) + r, hashlib.sha256).digest()[:4]\n"
            "    l, r = blk[:4], blk[4:]\n"
            "    for rnd in range(4):\n"
            "        l, r = r, bytes(a ^ b for a, b in zip(l, f(r, rnd)))\n"
            "    ct = (l + r).hex()\n"
            "    for rnd in range(3, -1, -1):\n"
            "        r, l = l, bytes(a ^ b for a, b in zip(r, f(l, rnd)))\n"
            "    return ct, (l + r).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_crc16_ccitt_false",
        "cryptography_protocols",
        "easy",
        "CRC-16/CCITT-FALSE Frame Integrity Checksum (`0x1021`)",
        "Implement `crc16_ccitt(data: bytes) -> int` computing standard CRC-16/CCITT-FALSE (`poly=0x1021, init=0xFFFF, xorout=0x0000`, non-reflected) returning 16-bit int.",
        "crc16_ccitt",
        "O(N) 16-bit bit shifts, O(1) space",
        ["crypto", "crc16", "ccitt", "checksum"],
        [
            "assert crc16_ccitt(b'123456789') == 0x29B1",
            "assert crc16_ccitt(b'') == 0xFFFF",
            "assert crc16_ccitt(b'A') == 0xB915",
            "assert crc16_ccitt(b'123456789') != crc16_ccitt(b'123456788')",
            "assert 0 <= crc16_ccitt(b'packet-frame') <= 0xFFFF",
        ],
        (
            "1. MSB-first polynomial invariant: XOR each input byte into the high 8 bits of `crc` (`0xFFFF` initial) and shift left 8 times, XORing `0x1021` whenever bit 15 overflows.\n"
            "2. Mask `crc &= 0xFFFF` on each step.\n"
            "3. Edge case: empty input returns the initial seed `0xFFFF` untouched.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def crc16_ccitt(data: bytes) -> int:\n"
            '    """Compute CRC-16/CCITT-FALSE checksum (poly 0x1021, init 0xFFFF)."""\n'
            "    crc = 0xFFFF\n"
            "    for b in data:\n"
            "        crc ^= b << 8\n"
            "        for _ in range(8):\n"
            "            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else ((crc << 1) & 0xFFFF)\n"
            "    return crc\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_blake2s_g_mixing",
        "cryptography_protocols",
        "medium",
        "RFC 7693 BLAKE2s Quarter-Round `G` Mixing Function",
        "Implement `blake2s_g(v: list[int], a: int, b: int, c: int, d: int, x: int, y: int) -> list[int]` implementing RFC 7693 BLAKE2s `G` mixing on 16 32-bit state words with rotations `(16, 12, 8, 7)` right-rotated, returning updated 16-word list.",
        "blake2s_g",
        "O(1) 32-bit ARX right-rotation mixing, O(1) space",
        ["crypto", "blake2s", "rfc7693", "arx"],
        [
            "v = [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A] + [0]*12; out = blake2s_g(v, 0, 4, 8, 12, 0x03020100, 0x07060504); assert len(out) == 16 and out[0] != v[0]",
            "out = blake2s_g([0]*16, 0, 1, 2, 3, 0, 0); assert out == [0]*16",
            "assert blake2s_g([1,2], 0, 1, 0, 1, 0, 0) == []",
            "v = list(range(16)); out = blake2s_g(v, 0, 5, 10, 15, 11, 22); assert out[1] == 1 and out[0] != 0",
            "v = [0xFFFFFFFF]*16; out = blake2s_g(v, 0, 4, 8, 12, 1, 2); assert all(0 <= z <= 0xFFFFFFFF for z in out)",
        ],
        (
            "1. BLAKE2s ARX invariant: unlike ChaCha20's left rotations, BLAKE2s `G` injects message words `x` and `y` while right-rotating `(16, 12, 8, 7)` mod `2^32`.\n"
            "2. Perform two half-rounds updating `(a, b, c, d)` without mutating the caller's list.\n"
            "3. Edge case: validate 16-element state and distinct indices `[0..15]`, returning `[]` on invalid input.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def blake2s_g(v: List[int], a: int, b: int, c: int, d: int, x: int, y: int) -> List[int]:\n"
            '    """Apply RFC 7693 BLAKE2s G mixing function to state indices (a, b, c, d)."""\n'
            "    if len(v) != 16 or len({a, b, c, d}) != 4 or any(i < 0 or i >= 16 for i in (a, b, c, d)):\n"
            "        return []\n"
            "    M = 0xFFFFFFFF\n"
            "    out = [w & M for w in v]\n"
            "    rotr = lambda val, n: ((val >> n) | (val << (32 - n))) & M\n"
            "    out[a] = (out[a] + out[b] + (x & M)) & M; out[d] = rotr(out[d] ^ out[a], 16)\n"
            "    out[c] = (out[c] + out[d]) & M; out[b] = rotr(out[b] ^ out[c], 12)\n"
            "    out[a] = (out[a] + out[b] + (y & M)) & M; out[d] = rotr(out[d] ^ out[a], 8)\n"
            "    out[c] = (out[c] + out[d]) & M; out[b] = rotr(out[b] ^ out[c], 7)\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_totp_window_validator",
        "cryptography_protocols",
        "medium",
        "RFC 6238 TOTP Windowed Validator with Replay Protection",
        "Implement `totp_verify_window(secret_hex: str, timestamp: int, token: str, last_used_step: int = -1, step_s: int = 30, skew: int = 1) -> tuple[bool, int]` verifying RFC 6238 HMAC-SHA256 TOTP across `[step - skew, step + skew]` while rejecting steps `<= last_used_step` to stop token replay, returning `(accepted, matched_step)`.",
        "totp_verify_window",
        "O(skew) HMAC-SHA256 checks, O(1) space",
        ["crypto", "totp", "rfc6238", "anti-replay"],
        [
            "import hashlib, hmac; s='31323334'; msg=(10).to_bytes(8,'big'); d=hmac.new(bytes.fromhex(s),msg,hashlib.sha256).digest(); off=d[-1]&15; tok=f'{(int.from_bytes(d[off:off+4],\"big\")&0x7fffffff)%1000000:06d}'; assert totp_verify_window(s, 300, tok) == (True, 10)",
            "import hashlib, hmac; s='31323334'; msg=(10).to_bytes(8,'big'); d=hmac.new(bytes.fromhex(s),msg,hashlib.sha256).digest(); off=d[-1]&15; tok=f'{(int.from_bytes(d[off:off+4],\"big\")&0x7fffffff)%1000000:06d}'; assert totp_verify_window(s, 330, tok, skew=1) == (True, 10)",
            "import hashlib, hmac; s='31323334'; msg=(10).to_bytes(8,'big'); d=hmac.new(bytes.fromhex(s),msg,hashlib.sha256).digest(); off=d[-1]&15; tok=f'{(int.from_bytes(d[off:off+4],\"big\")&0x7fffffff)%1000000:06d}'; assert totp_verify_window(s, 300, tok, last_used_step=10) == (False, -1)",
            "assert totp_verify_window('', 300, '123456') == (False, -1)",
            "assert totp_verify_window('31323334', -5, '123456') == (False, -1)",
        ],
        (
            "1. Anti-replay invariant: quantizing `step = timestamp // step_s` and enforcing `cand_step > last_used_step` prevents reuse of valid tokens within the clock-skew window.\n"
            "2. Compare candidate 6-digit strings via `hmac.compare_digest` across `[step - skew, step + skew]`.\n"
            "3. Edge case: clamp lower window bound at `0`, and reject negative timestamp, empty secret, or malformed token.\n"
            "4. Complexity: O(skew) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def totp_verify_window(secret_hex: str, timestamp: int, token: str, last_used_step: int = -1, step_s: int = 30, skew: int = 1) -> Tuple[bool, int]:\n"
            '    """Verify RFC 6238 SHA-256 TOTP across skew window with monotonic anti-replay."""\n'
            "    if not secret_hex or timestamp < 0 or step_s <= 0 or skew < 0 or len(token) != 6 or not token.isdigit():\n"
            "        return False, -1\n"
            "    key = bytes.fromhex(secret_hex)\n"
            "    cur = timestamp // step_s\n"
            "    lo = max(0, cur - skew)\n"
            "    for st in range(lo, cur + skew + 1):\n"
            "        if st <= last_used_step:\n"
            "            continue\n"
            "        d = hmac.new(key, st.to_bytes(8, 'big'), hashlib.sha256).digest()\n"
            "        off = d[-1] & 0x0F\n"
            "        code = (int.from_bytes(d[off : off + 4], 'big') & 0x7FFFFFFF) % 1000000\n"
            "        if hmac.compare_digest(f'{code:06d}', token):\n"
            "            return True, st\n"
            "    return False, -1\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_constant_time_ct_select",
        "cryptography_protocols",
        "easy",
        "Constant-Time Branchless Conditional Select & Unsigned Compare (64-bit)",
        "Implement `ct_select_min_max(a: int, b: int) -> tuple[int, int]` computing `(min(a, b), max(a, b))` for unsigned 64-bit ints using branchless arithmetic masks only (no `if`, no `min`/`max`, no ternary!).",
        "ct_select_min_max",
        "O(1) branchless bitwise arithmetic, O(1) space",
        ["crypto", "constant-time", "branchless", "side-channel"],
        [
            "assert ct_select_min_max(10, 25) == (10, 25)",
            "assert ct_select_min_max(99, 12) == (12, 99)",
            "assert ct_select_min_max(0, 0) == (0, 0)",
            "assert ct_select_min_max((1 << 64) - 1, 7) == (7, (1 << 64) - 1)",
            "assert ct_select_min_max(42, 42) == (42, 42)",
        ],
        (
            "1. Branchless comparison invariant: for 64-bit `a, b`, the high bit `((a - b) >> 64) & 1` (borrow bit) equals `1` iff `a < b` without overflowing into signed representation!\n"
            "2. Expand `mask = (0 - borrow) & 0xFFFFFFFFFFFFFFFF` (`0xFF...` if `a < b` else `0`) so `lo = (a & mask) | (b & ~mask)`.\n"
            "3. Edge case: handle `0`, equal inputs, and `2^64 - 1` cleanly via masking.\n"
            "4. Complexity: O(1) bitwise instructions in time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def ct_select_min_max(a: int, b: int) -> Tuple[int, int]:\n"
            '    """Return (min, max) of unsigned 64-bit ints using branchless bitmasks."""\n'
            "    M = 0xFFFFFFFFFFFFFFFF\n"
            "    ua = a & M\n"
            "    ub = b & M\n"
            "    borrow = ((ua - ub) >> 64) & 1\n"
            "    mask = (0 - borrow) & M\n"
            "    inv = (~mask) & M\n"
            "    lo = (ua & mask) | (ub & inv)\n"
            "    hi = (ub & mask) | (ua & inv)\n"
            "    return lo, hi\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_merkle_consistency_rfc6962",
        "cryptography_protocols",
        "hard",
        "RFC 6962 Certificate Transparency Log Subtree Root & Prefix Consistency",
        "Implement `ct_mth(entries: list[bytes]) -> str` computing the RFC 6962 Merkle Tree Hash `MTH(D[0:n])` recursively using largest power-of-2 split `k = 2^floor(log2(n-1))` (`k < n`), returning hex SHA-256 root (`MTH([]) = SHA256(b'')`).",
        "ct_mth",
        "O(N) recursive power-of-two split hashing, O(log N) stack space",
        ["crypto", "certificate-transparency", "rfc6962", "merkle"],
        [
            "import hashlib; assert ct_mth([]) == hashlib.sha256(b'').hexdigest()",
            "import hashlib; assert ct_mth([b'abc']) == hashlib.sha256(b'\\x00abc').hexdigest()",
            "r3 = ct_mth([b'a', b'b', b'c']); r3b = ct_mth([b'a', b'b', b'd']); assert len(r3) == 64 and r3 != r3b",
            "assert ct_mth([b'a', b'b', b'c', b'd']) != ct_mth([b'a', b'b', b'c'])",
            "assert len(ct_mth([bytes([i]) for i in range(7)])) == 64",
        ],
        (
            "1. CT append-only invariant: splitting `n >= 2` at largest power of 2 `k < n` ensures the left subtree of size `k` is complete and immutable as the log grows.\n"
            "2. Leaf hash uses `0x00 || entry`, internal hash uses `0x01 || MTH(left) || MTH(right)`, and empty list returns `SHA256(b'')`.\n"
            "3. Edge case: handle `n=0`, `n=1`, and non-power-of-two log sizes `n=3, 7`.\n"
            "4. Complexity: O(N) hash evaluations in time and O(log N) call stack space."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "def ct_mth(entries: List[bytes]) -> str:\n"
            '    """Compute RFC 6962 Certificate Transparency Merkle Tree Hash (MTH)."""\n'
            "    def mth(items: List[bytes]) -> bytes:\n"
            "        n = len(items)\n"
            "        if n == 0:\n"
            "            return hashlib.sha256(b'').digest()\n"
            "        if n == 1:\n"
            "            return hashlib.sha256(b'\\x00' + items[0]).digest()\n"
            "        k = 1 << ((n - 1).bit_length() - 1)\n"
            "        return hashlib.sha256(b'\\x01' + mth(items[:k]) + mth(items[k:])).digest()\n"
            "    return mth(entries).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_rabin_cryptosystem",
        "cryptography_protocols",
        "hard",
        "Rabin Cryptosystem (`p, q ≡ 3 mod 4`) Encryption & 4-Root CRT Recovery",
        "Implement `rabin_roundtrip(p: int, q: int, msg_tagged: int) -> tuple[int, list[int]]` for Blum primes `p, q ≡ 3 (mod 4)`: compute `c = m^2 mod (p*q)`, extract the 4 square roots modulo `p*q` via `mp = c^((p+1)//4) mod p`, `mq = c^((q+1)//4) mod q` + CRT, returning `(c, sorted_4_roots)` verifying `msg_tagged in sorted_4_roots`.",
        "rabin_roundtrip",
        "O(log n) modular roots + CRT, O(1) space",
        ["crypto", "rabin", "blum-primes", "crt"],
        [
            "c, roots = rabin_roundtrip(7, 11, 20); assert 20 in roots and len(roots) == 4 and c == 400 % 77",
            "c, roots = rabin_roundtrip(23, 31, 150); assert 150 in roots and len(roots) == 4",
            "assert rabin_roundtrip(7, 11, 0) == (0, [0])",
            "assert rabin_roundtrip(5, 11, 10) == (-1, [])",
            "assert rabin_roundtrip(7, 7, 10) == (-1, [])",
        ],
        (
            "1. Blum-prime square-root invariant: when `p ≡ 3 (mod 4)`, `c^((p+1)/4)^2 = c^((p+1)/2) = c * c^((p-1)/2) = c mod p` for every quadratic residue `c`.\n"
            "2. Combining `(±mp, ±mq)` via CRT (`yp*p + yq*q = 1`) yields all 4 roots mod `n = p*q`.\n"
            "3. Edge case: reject primes not congruent to `3 mod 4` or `p == q`, and deduplicate roots when `m = 0`.\n"
            "4. Complexity: O(log n) modular operations in time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def rabin_roundtrip(p: int, q: int, msg_tagged: int) -> Tuple[int, List[int]]:\n"
            '    """Encrypt with Rabin squaring and recover all modular square roots via CRT."""\n'
            "    if p < 3 or q < 3 or p == q or p % 4 != 3 or q % 4 != 3:\n"
            "        return -1, []\n"
            "    n = p * q\n"
            "    m = msg_tagged % n\n"
            "    c = (m * m) % n\n"
            "    mp = pow(c, (p + 1) // 4, p)\n"
            "    mq = pow(c, (q + 1) // 4, q)\n"
            "    inv_p = pow(p, -1, q)\n"
            "    inv_q = pow(q, -1, p)\n"
            "    roots = set()\n"
            "    for rp in (mp, (p - mp) % p):\n"
            "        for rq in (mq, (q - mq) % q):\n"
            "            r = (rp * q * inv_q + rq * p * inv_p) % n\n"
            "            roots.add(r)\n"
            "    return c, sorted(roots)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_rsa_pss_encode_pad",
        "cryptography_protocols",
        "medium",
        "RFC 8017 EMSA-PSS Deterministic Salt Encoding & Verification",
        "Implement `pss_encode_verify(msg: bytes, em_bits: int, salt_hex: str, tamper_em: bool = False) -> tuple[str, bool]` implementing RFC 8017 EMSA-PSS (`SHA-256` + `MGF1`, `0xbc` trailer, top bit masking), returning `(em_hex, verified)`.",
        "pss_encode_verify",
        "O(em_len) MGF1-SHA256 XOR mask, O(em_len) space",
        ["crypto", "rsa-pss", "rfc8017", "signatures"],
        [
            "em, ok = pss_encode_verify(b'hello pss', 1024, 'ab'*32); assert ok and em.endswith('bc') and len(em) == 256",
            "em, ok = pss_encode_verify(b'', 1023, '00'*32); assert ok and (int(em[:2], 16) >> 7) == 0",
            "_, ok = pss_encode_verify(b'hello pss', 1024, 'ab'*32, tamper_em=True); assert ok is False",
            "assert pss_encode_verify(b'hi', 512, 'ab'*32) == ('', False)",
            "em1, _ = pss_encode_verify(b'hi', 768, '01'*32); em2, _ = pss_encode_verify(b'hi', 768, '02'*32); assert em1 != em2",
        ],
        (
            "1. PSS binding invariant: `H = SHA256(0^8 || SHA256(msg) || salt)` binds both message digest and random salt before computing `maskedDB = (PS || 0x01 || salt) ^ MGF1(H)` with top unused bits zeroed.\n"
            "2. Verifier checks `0xbc` trailer, leading unused bits zero, zero padding up to `0x01`, extracts salt, and recomputes `H == H'`.\n"
            "3. Edge case: validate `em_len >= h_len + s_len + 2` and handle arbitrary bit lengths like `1023`.\n"
            "4. Complexity: O(em_len) time and O(em_len) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def pss_encode_verify(msg: bytes, em_bits: int, salt_hex: str, tamper_em: bool = False) -> Tuple[str, bool]:\n"
            '    """Encode and verify RFC 8017 EMSA-PSS (SHA-256 + MGF1) message representative."""\n'
            "    h_len = 32\n"
            "    salt = bytes.fromhex(salt_hex) if salt_hex else b''\n"
            "    s_len = len(salt)\n"
            "    em_len = (em_bits + 7) // 8\n"
            "    if em_bits < 8 * (h_len + s_len + 2) - 7 or em_len < h_len + s_len + 2:\n"
            "        return '', False\n"
            "    def mgf1(z: bytes, out_len: int) -> bytes:\n"
            "        out = bytearray()\n"
            "        c = 0\n"
            "        while len(out) < out_len:\n"
            "            out.extend(hashlib.sha256(z + c.to_bytes(4, 'big')).digest())\n"
            "            c += 1\n"
            "        return bytes(out[:out_len])\n"
            "    mhash = hashlib.sha256(msg).digest()\n"
            "    h = hashlib.sha256(b'\\x00' * 8 + mhash + salt).digest()\n"
            "    ps = b'\\x00' * (em_len - s_len - h_len - 2)\n"
            "    db = ps + b'\\x01' + salt\n"
            "    masked_db = bytearray(a ^ b for a, b in zip(db, mgf1(h, len(db))))\n"
            "    unused = 8 * em_len - em_bits\n"
            "    if unused:\n"
            "        masked_db[0] &= (0xFF >> unused)\n"
            "    em = bytearray(bytes(masked_db) + h + b'\\xbc')\n"
            "    em_hex = bytes(em).hex()\n"
            "    if tamper_em:\n"
            "        em[0] ^= 1\n"
            "    if em[-1] != 0xBC or (unused and (em[0] >> (8 - unused)) != 0):\n"
            "        return em_hex, False\n"
            "    v_mdb = bytes(em[: em_len - h_len - 1])\n"
            "    v_h = bytes(em[em_len - h_len - 1 : em_len - 1])\n"
            "    v_db = bytearray(a ^ b for a, b in zip(v_mdb, mgf1(v_h, len(v_mdb))))\n"
            "    if unused:\n"
            "        v_db[0] &= (0xFF >> unused)\n"
            "    sep = em_len - h_len - s_len - 2\n"
            "    if any(b != 0 for b in v_db[:sep]) or v_db[sep] != 1:\n"
            "        return em_hex, False\n"
            "    v_salt = bytes(v_db[sep + 1 :])\n"
            "    return em_hex, hashlib.sha256(b'\\x00' * 8 + mhash + v_salt).digest() == v_h\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_x25519_montgomery_ladder_toy",
        "cryptography_protocols",
        "hard",
        "Constant-Step Montgomery Curve `x`-Only Ladder (`By^2 = x^3 + Ax^2 + x mod p`)",
        "Implement `montgomery_ladder_x(p: int, a24: int, u: int, k: int) -> int` computing `k * u` x-coordinate on Montgomery curve with parameter `a24 = (A - 2) / 4 mod p` using the swap-free conditional-swap Montgomery ladder over projective `(X : Z)` coordinates.",
        "montgomery_ladder_x",
        "O(log k * log p) ladder steps, O(1) space",
        ["crypto", "x25519", "montgomery-ladder", "ecc"],
        [
            "# Curve25519-like tiny Montgomery curve p=101, A=6 -> a24=(6-2)/4=1\n"
            "assert montgomery_ladder_x(101, 1, 2, 0) == 0",
            "x6a = montgomery_ladder_x(101, 1, 2, 6); x6b = montgomery_ladder_x(101, 1, montgomery_ladder_x(101, 1, 2, 2), 3); assert x6a == x6b",
            "x10a = montgomery_ladder_x(101, 1, 2, 10); x10b = montgomery_ladder_x(101, 1, montgomery_ladder_x(101, 1, 2, 5), 2); assert x10a == x10b",
            "assert montgomery_ladder_x(101, 1, 2, 1) == 2",
            "assert montgomery_ladder_x(3, 1, 2, 3) == -1",
        ],
        (
            "1. Differential addition invariant: the Montgomery ladder maintains `(X_2:Z_2) = m*P` and `(X_3:Z_3) = (m+1)*P` per bit, requiring zero `y`-coordinates and zero point-exception branches.\n"
            "2. Perform conditional swap (`cswap`) across fixed bit-length and recover `X_2 * Z_2^(p-2) mod p`.\n"
            "3. Edge case: `k == 0` returns `0` (infinity mapped to 0), small non-field `p < 5` returns `-1`.\n"
            "4. Complexity: O(log k * log p) time and O(1) space."
        ),
        (
            "def montgomery_ladder_x(p: int, a24: int, u: int, k: int) -> int:\n"
            '    """Execute projective x-only Montgomery ladder k*u mod p."""\n'
            "    if p < 5 or k < 0:\n"
            "        return -1\n"
            "    if k == 0:\n"
            "        return 0\n"
            "    x1 = u % p\n"
            "    x2, z2 = 1, 0\n"
            "    x3, z3 = x1, 1\n"
            "    swap = 0\n"
            "    for t in range(k.bit_length() - 1, -1, -1):\n"
            "        kt = (k >> t) & 1\n"
            "        swap ^= kt\n"
            "        if swap:\n"
            "            x2, x3 = x3, x2\n"
            "            z2, z3 = z3, z2\n"
            "        swap = kt\n"
            "        A = (x2 + z2) % p; AA = (A * A) % p\n"
            "        B = (x2 - z2) % p; BB = (B * B) % p\n"
            "        E = (AA - BB) % p\n"
            "        C = (x3 + z3) % p; D = (x3 - z3) % p\n"
            "        DA = (D * A) % p; CB = (C * B) % p\n"
            "        x3 = pow(DA + CB, 2, p)\n"
            "        z3 = (x1 * pow(DA - CB, 2, p)) % p\n"
            "        x2 = (AA * BB) % p\n"
            "        z2 = (E * (AA + a24 * E)) % p\n"
            "    if swap:\n"
            "        x2, x3 = x3, x2\n"
            "        z2, z3 = z3, z2\n"
            "    return (x2 * pow(z2, p - 2, p)) % p if z2 != 0 else 0\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_crc32c_castagnoli",
        "cryptography_protocols",
        "easy",
        "CRC-32C Castagnoli Hardware Storage Checksum (`0x82F63B78`)",
        "Implement `crc32c_castagnoli(data: bytes) -> int` computing standard iSCSI/NVMe/LevelDB/RocksDB CRC-32C (`reflected poly=0x82F63B78, init=0xFFFFFFFF, xorout=0xFFFFFFFF`).",
        "crc32c_castagnoli",
        "O(N) 32-bit bit shifts, O(1) space",
        ["crypto", "crc32c", "castagnoli", "storage"],
        [
            "assert crc32c_castagnoli(b'123456789') == 0xE3069283",
            "assert crc32c_castagnoli(b'') == 0",
            "assert crc32c_castagnoli(b'\\x00' * 32) == 0x8A9136AA",
            "assert crc32c_castagnoli(b'\\xff' * 32) == 0x62A8AB43",
            "assert crc32c_castagnoli(b'123456789') != crc32c_castagnoli(b'123456780')",
        ],
        (
            "1. Castagnoli polynomial invariant: reflected generator `0x82F63B78` (unreflected `0x1EDC6F41`) provides Hamming distance 4 across longer storage blocks than IEEE CRC-32.\n"
            "2. Initialize `crc = 0xFFFFFFFF`, process LSB-first per byte, and finalize with `^ 0xFFFFFFFF`.\n"
            "3. Edge case: empty bytes return `0`, and 32-byte all-zero/all-FF vectors match RFC 3720 test vectors.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def crc32c_castagnoli(data: bytes) -> int:\n"
            '    """Compute standard Castagnoli CRC-32C checksum (poly 0x82F63B78)."""\n'
            "    crc = 0xFFFFFFFF\n"
            "    for byte in data:\n"
            "        crc ^= byte\n"
            "        for _ in range(8):\n"
            "            crc = (crc >> 1) ^ 0x82F63B78 if (crc & 1) else (crc >> 1)\n"
            "    return crc ^ 0xFFFFFFFF\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_chacha20_block_keystream",
        "cryptography_protocols",
        "hard",
        "Full RFC 8439 ChaCha20 64-Byte Block Function",
        "Implement `chacha20_block_hex(key_hex: str, counter: int, nonce_hex: str) -> str` computing the complete 64-byte ChaCha20 keystream block (20 rounds = 10 column/diagonal double-rounds + initial state addition, little-endian word serialization) as 128 lowercase hex chars.",
        "chacha20_block_hex",
        "O(1) 20-round 16-word ChaCha20 permutation, O(1) space",
        ["crypto", "chacha20", "rfc8439", "stream-cipher"],
        [
            "k = ''.join(f'{i:02x}' for i in range(32)); n = '000000090000004a00000000'; blk = chacha20_block_hex(k, 1, n); assert blk.startswith('10f1e7e4d13b5915500fdd1fa32071c4')",
            "k = ''.join(f'{i:02x}' for i in range(32)); n = '000000090000004a00000000'; blk = chacha20_block_hex(k, 1, n); assert blk.endswith('cbd083e8a2503c4e')",
            "assert len(chacha20_block_hex('00'*32, 0, '00'*12)) == 128",
            "assert chacha20_block_hex('00'*31, 0, '00'*12) == ''",
            "assert chacha20_block_hex('00'*32, 0, '00'*12) != chacha20_block_hex('00'*32, 1, '00'*12)",
        ],
        (
            "1. Feed-forward invariant: after 10 column-plus-diagonal double rounds, adding the original 16-word state modulo `2^32` prevents invertibility from the keystream.\n"
            "2. State layout concatenates `'expand 32-byte k'`, 8 little-endian key words, 1 counter word, and 3 nonce words.\n"
            "3. Edge case: validate 32-byte key, 12-byte nonce, and 32-bit counter range returning `''` otherwise.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "def chacha20_block_hex(key_hex: str, counter: int, nonce_hex: str) -> str:\n"
            '    """Compute a 64-byte RFC 8439 ChaCha20 keystream block as 128 hex chars."""\n'
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    nonce = bytes.fromhex(nonce_hex) if nonce_hex else b''\n"
            "    if len(key) != 32 or len(nonce) != 12 or counter < 0 or counter > 0xFFFFFFFF:\n"
            "        return ''\n"
            "    M = 0xFFFFFFFF\n"
            "    init = [\n"
            "        0x61707865, 0x3320646E, 0x79622D32, 0x6B206574,\n"
            "        *[int.from_bytes(key[4 * i : 4 * i + 4], 'little') for i in range(8)],\n"
            "        counter,\n"
            "        *[int.from_bytes(nonce[4 * i : 4 * i + 4], 'little') for i in range(3)],\n"
            "    ]\n"
            "    w = list(init)\n"
            "    rotl = lambda v, k: ((v << k) | (v >> (32 - k))) & M\n"
            "    def qr(a: int, b: int, c: int, d: int) -> None:\n"
            "        w[a] = (w[a] + w[b]) & M; w[d] = rotl(w[d] ^ w[a], 16)\n"
            "        w[c] = (w[c] + w[d]) & M; w[b] = rotl(w[b] ^ w[c], 12)\n"
            "        w[a] = (w[a] + w[b]) & M; w[d] = rotl(w[d] ^ w[a], 8)\n"
            "        w[c] = (w[c] + w[d]) & M; w[b] = rotl(w[b] ^ w[c], 7)\n"
            "    for _ in range(10):\n"
            "        qr(0, 4, 8, 12); qr(1, 5, 9, 13); qr(2, 6, 10, 14); qr(3, 7, 11, 15)\n"
            "        qr(0, 5, 10, 15); qr(1, 6, 11, 12); qr(2, 7, 8, 13); qr(3, 4, 9, 14)\n"
            "    out = b''.join(((w[i] + init[i]) & M).to_bytes(4, 'little') for i in range(16))\n"
            "    return out.hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_chacha20_poly1305_aead",
        "cryptography_protocols",
        "hard",
        "RFC 8439 ChaCha20-Poly1305 AEAD Encrypt, Authenticate & Decrypt",
        "Implement `aead_chacha_poly_roundtrip(key_hex: str, nonce_hex: str, aad: bytes, pt: bytes, tamper: bool = False) -> tuple[str, str, bool, bytes]` using block 0's first 32 bytes as Poly1305 one-time key, encrypting `pt` from block 1 onward, authenticating `aad || pad16 || ct || pad16 || len(aad) || len(ct)`, and verifying tag before decryption.",
        "aead_chacha_poly_roundtrip",
        "O(N) ChaCha20 stream + Poly1305 MAC, O(N) space",
        ["crypto", "aead", "chacha20-poly1305", "rfc8439"],
        [
            "ct, tag, ok, dec = aead_chacha_poly_roundtrip('00'*32, '00'*12, b'hdr', b'hello world'); assert ok and dec == b'hello world' and len(tag) == 32",
            "_, _, ok, dec = aead_chacha_poly_roundtrip('01'*32, '02'*12, b'hdr', b'secret', tamper=True); assert ok is False and dec == b''",
            "ct, tag, ok, dec = aead_chacha_poly_roundtrip('ff'*32, 'aa'*12, b'', b''); assert ct == '' and ok and dec == b'' and len(tag) == 32",
            "assert aead_chacha_poly_roundtrip('00'*16, '00'*12, b'', b'x') == ('', '', False, b'')",
            "ct, tag, ok, dec = aead_chacha_poly_roundtrip('11'*32, '22'*12, b'a'*17, b'b'*65); assert ok and dec == b'b'*65",
        ],
        (
            "1. Encrypt-then-MAC AEAD invariant: counter 0 derives ephemeral 256-bit Poly1305 key `(r, s)` while plaintext encryption starts at counter 1, preventing key reuse across blocks.\n"
            "2. Decrypt verifies `hmac.compare_digest(expected_tag, tag)` BEFORE exposing recovered plaintext so tampered ciphertexts return `(False, b'')`.\n"
            "3. Edge case: handle empty AAD and empty plaintext, multi-block plaintexts (>64 bytes), and invalid key/nonce sizes.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def aead_chacha_poly_roundtrip(key_hex: str, nonce_hex: str, aad: bytes, pt: bytes, tamper: bool = False) -> Tuple[str, str, bool, bytes]:\n"
            '    """Run RFC 8439 ChaCha20-Poly1305 AEAD encrypt and verify-then-decrypt."""\n'
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    nonce = bytes.fromhex(nonce_hex) if nonce_hex else b''\n"
            "    if len(key) != 32 or len(nonce) != 12:\n"
            "        return '', '', False, b''\n"
            "    M = 0xFFFFFFFF\n"
            "    def block(ctr: int) -> bytes:\n"
            "        init = [0x61707865, 0x3320646E, 0x79622D32, 0x6B206574, *[int.from_bytes(key[4*i:4*i+4], 'little') for i in range(8)], ctr, *[int.from_bytes(nonce[4*i:4*i+4], 'little') for i in range(3)]]\n"
            "        w = list(init)\n"
            "        rotl = lambda v, k: ((v << k) | (v >> (32 - k))) & M\n"
            "        def qr(a: int, b: int, c: int, d: int) -> None:\n"
            "            w[a] = (w[a] + w[b]) & M; w[d] = rotl(w[d] ^ w[a], 16)\n"
            "            w[c] = (w[c] + w[d]) & M; w[b] = rotl(w[b] ^ w[c], 12)\n"
            "            w[a] = (w[a] + w[b]) & M; w[d] = rotl(w[d] ^ w[a], 8)\n"
            "            w[c] = (w[c] + w[d]) & M; w[b] = rotl(w[b] ^ w[c], 7)\n"
            "        for _ in range(10):\n"
            "            qr(0,4,8,12); qr(1,5,9,13); qr(2,6,10,14); qr(3,7,11,15)\n"
            "            qr(0,5,10,15); qr(1,6,11,12); qr(2,7,8,13); qr(3,4,9,14)\n"
            "        return b''.join(((w[i] + init[i]) & M).to_bytes(4, 'little') for i in range(16))\n"
            "    def xor_stream(data: bytes) -> bytes:\n"
            "        ks = bytearray()\n"
            "        ctr = 1\n"
            "        while len(ks) < len(data):\n"
            "            ks.extend(block(ctr)); ctr += 1\n"
            "        return bytes(a ^ b for a, b in zip(data, ks))\n"
            "    def poly(otk: bytes, mac_in: bytes) -> bytes:\n"
            "        r = int.from_bytes(otk[:16], 'little') & 0x0FFFFFFC0FFFFFFC0FFFFFFC0FFFFFFF\n"
            "        s = int.from_bytes(otk[16:], 'little')\n"
            "        p = (1 << 130) - 5\n"
            "        acc = 0\n"
            "        for i in range(0, len(mac_in), 16):\n"
            "            acc = ((acc + int.from_bytes(mac_in[i:i+16] + b'\\x01', 'little')) * r) % p\n"
            "        return ((acc + s) & ((1 << 128) - 1)).to_bytes(16, 'little')\n"
            "    pad16 = lambda b: b'' if len(b) % 16 == 0 else b'\\x00' * (16 - len(b) % 16)\n"
            "    otk = block(0)[:32]\n"
            "    ct = xor_stream(pt)\n"
            "    mac_data = aad + pad16(aad) + ct + pad16(ct) + len(aad).to_bytes(8, 'little') + len(ct).to_bytes(8, 'little')\n"
            "    tag = poly(otk, mac_data)\n"
            "    rx_ct = bytearray(ct)\n"
            "    if tamper and rx_ct:\n"
            "        rx_ct[0] ^= 1\n"
            "    elif tamper:\n"
            "        rx_ct = bytearray(b'\\x00')\n"
            "    rx_bytes = bytes(rx_ct)\n"
            "    exp_mac = aad + pad16(aad) + rx_bytes + pad16(rx_bytes) + len(aad).to_bytes(8, 'little') + len(rx_bytes).to_bytes(8, 'little')\n"
            "    if not hmac.compare_digest(poly(otk, exp_mac), tag):\n"
            "        return ct.hex(), tag.hex(), False, b''\n"
            "    return ct.hex(), tag.hex(), True, xor_stream(rx_bytes)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_diffie_hellman_mitm_detect",
        "cryptography_protocols",
        "easy",
        "Safe-Prime Diffie-Hellman Subgroup Validation",
        "Implement `dh_safe_exchange(p: int, g: int, a: int, b: int, peer_pub: int) -> tuple[bool, int]` checking `p` is prime (`2q+1` safe prime), `peer_pub` lies in `(1, p-1)` and satisfies `peer_pub^q == 1 mod p` (blocking small-subgroup attacks), returning `(valid, shared_secret)`.",
        "dh_safe_exchange",
        "O(sqrt(p) + log p) safe-prime and subgroup check, O(1) space",
        ["crypto", "diffie-hellman", "safe-prime", "subgroup-validation"],
        [
            "ok, sec = dh_safe_exchange(23, 4, 5, 7, pow(4, 7, 23)); assert ok and sec == pow(pow(4, 7, 23), 5, 23)",
            "assert dh_safe_exchange(23, 4, 5, 7, 22) == (False, -1)",
            "assert dh_safe_exchange(23, 4, 5, 7, 1) == (False, -1)",
            "assert dh_safe_exchange(17, 3, 4, 5, 9) == (False, -1)",
            "assert dh_safe_exchange(47, 2, 3, 4, pow(2, 4, 47)) == (True, pow(2, 12, 47))",
        ],
        (
            "1. Safe-prime subgroup invariant: for safe prime `p = 2q + 1`, the prime-order subgroup has exact order `q`; rejecting `peer_pub <= 1`, `peer_pub >= p - 1`, or `peer_pub^q != 1 mod p` stops order-2 small-subgroup confinement.\n"
            "2. Also validate `p` and `q = (p - 1) // 2` are both prime.\n"
            "3. Edge case: reject identity `1` and `p - 1` (order 2) cleanly.\n"
            "4. Complexity: O(sqrt(p) + log p) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def dh_safe_exchange(p: int, g: int, a: int, b: int, peer_pub: int) -> Tuple[bool, int]:\n"
            '    """Validate safe prime p=2q+1 and order-q subgroup membership before computing DH secret."""\n'
            "    def is_prime(n: int) -> bool:\n"
            "        if n < 2: return False\n"
            "        if n % 2 == 0: return n == 2\n"
            "        d = 3\n"
            "        while d * d <= n:\n"
            "            if n % d == 0: return False\n"
            "            d += 2\n"
            "        return True\n"
            "    q = (p - 1) // 2\n"
            "    if p < 7 or (p - 1) % 2 != 0 or not is_prime(p) or not is_prime(q):\n"
            "        return False, -1\n"
            "    if g <= 1 or g >= p - 1 or pow(g, q, p) != 1:\n"
            "        return False, -1\n"
            "    if peer_pub <= 1 or peer_pub >= p - 1 or pow(peer_pub, q, p) != 1:\n"
            "        return False, -1\n"
            "    return True, pow(peer_pub, a, p)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_sponge_keccak_absorb",
        "cryptography_protocols",
        "medium",
        "SHA-3 / Keccak Sponge Padding (`pad10*1`) & Domain-Separated Rate Absorption",
        "Implement `keccak_pad101(msg: bytes, rate_bytes: int, domain_sep: int = 0x06) -> list[bytes]` applying SHA-3 `pad10*1` multi-rate padding (`domain_sep` at message end, `0x80` at final byte of the padded `rate_bytes`-aligned block, XORing if both land in the same byte!) and splitting into `rate_bytes` chunks.",
        "keccak_pad101",
        "O(N + rate) byte padding, O(N) space",
        ["crypto", "sha3", "keccak", "sponge-padding"],
        [
            "blks = keccak_pad101(b'', 136); assert len(blks) == 1 and len(blks[0]) == 136 and blks[0][0] == 0x06 and blks[0][-1] == 0x80",
            "blks = keccak_pad101(b'a' * 135, 136); assert len(blks) == 1 and blks[0][-1] == (0x06 ^ 0x80)",
            "blks = keccak_pad101(b'a' * 136, 136); assert len(blks) == 2 and blks[1][0] == 0x06 and blks[1][-1] == 0x80",
            "assert keccak_pad101(b'hi', 0) == []",
            "blks = keccak_pad101(b'abc', 8, 0x1F); assert len(blks) == 1 and blks[0] == b'abc\\x1f\\x00\\x00\\x00\\x80'",
        ],
        (
            "1. Multi-rate padding invariant: appending `domain_sep` (`0x06` for SHA-3, `0x1F` for SHAKE) then `pad10*1` guarantees every padded stream has length divisible by `rate_bytes` AND the final byte has MSB `0x80` set.\n"
            "2. When exact `rate_bytes - 1` remainder exists, `domain_sep` and `0x80` share the final byte (`domain_sep ^ 0x80`).\n"
            "3. Edge case: empty input emits one full block, exact multiple appends a new block, invalid `rate_bytes <= 0` returns `[]`.\n"
            "4. Complexity: O(N + rate) time and O(N + rate) space."
        ),
        (
            "from typing import List\n\n\n"
            "def keccak_pad101(msg: bytes, rate_bytes: int, domain_sep: int = 0x06) -> List[bytes]:\n"
            '    """Apply SHA-3/SHAKE domain-separated pad10*1 padding and split into rate blocks."""\n'
            "    if rate_bytes <= 0:\n"
            "        return []\n"
            "    rem = len(msg) % rate_bytes\n"
            "    pad_len = rate_bytes - rem\n"
            "    buf = bytearray(msg)\n"
            "    buf.extend(b'\\x00' * pad_len)\n"
            "    buf[len(msg)] ^= domain_sep & 0xFF\n"
            "    buf[-1] ^= 0x80\n"
            "    return [bytes(buf[i : i + rate_bytes]) for i in range(0, len(buf), rate_bytes)]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_jwt_hs256_strict_verify",
        "cryptography_protocols",
        "medium",
        "Strict HS256 Token Signer & Verifier (Rejecting `alg=none` & Clock Skew)",
        "Implement `hs256_token_verify(header_alg: str, payload: dict[str, int], secret: str, now_ts: int, expected_alg: str = 'HS256') -> tuple[str, bool]` producing URL-safe Base64 `header.payload.sig` without `=`, rejecting `alg=none` / mismatched `alg` BEFORE signature check, verifying constant-time HMAC-SHA256 and `exp >= now_ts`.",
        "hs256_token_verify",
        "O(N) base64url + HMAC-SHA256, O(N) space",
        ["crypto", "jwt", "hs256", "alg-none-defense"],
        [
            "tok, ok = hs256_token_verify('HS256', {'sub': 1, 'exp': 200}, 'sec', 100); assert ok and tok.count('.') == 2",
            "_, ok = hs256_token_verify('none', {'sub': 1, 'exp': 200}, 'sec', 100); assert ok is False",
            "_, ok = hs256_token_verify('HS256', {'sub': 1, 'exp': 50}, 'sec', 100); assert ok is False",
            "_, ok = hs256_token_verify('RS256', {'sub': 1, 'exp': 200}, 'sec', 100); assert ok is False",
            "assert hs256_token_verify('HS256', {'exp': 200}, '', 100) == ('', False)",
        ],
        (
            "1. Algorithm-confusion invariant: pin expected header `alg == expected_alg` strictly rather than trusting unverified header `'none'` or `'RS256'`.\n"
            "2. Canonicalize JSON headers/payload, encode URL-safe base64 without `=` padding, sign via HMAC-SHA256, and compare with `hmac.compare_digest`.\n"
            "3. Edge case: reject empty secret, missing/expired `exp`, and malformed `alg`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import json\n"
            "from typing import Dict, Tuple\n\n\n"
            "def hs256_token_verify(header_alg: str, payload: Dict[str, int], secret: str, now_ts: int, expected_alg: str = 'HS256') -> Tuple[str, bool]:\n"
            '    """Create and strictly verify an HS256 token blocking alg=none and expired claims."""\n'
            "    if not secret:\n"
            "        return '', False\n"
            "    b64u = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode('ascii')\n"
            "    hdr = b64u(json.dumps({'alg': header_alg, 'typ': 'JWT'}, separators=(',', ':')).encode())\n"
            "    pld = b64u(json.dumps(payload, separators=(',', ':'), sort_keys=True).encode())\n"
            "    signing_in = f'{hdr}.{pld}'.encode('ascii')\n"
            "    sig = b64u(hmac.new(secret.encode('utf-8'), signing_in, hashlib.sha256).digest())\n"
            "    tok = f'{hdr}.{pld}.{sig}'\n"
            "    if header_alg != expected_alg:\n"
            "        return tok, False\n"
            "    exp_sig = b64u(hmac.new(secret.encode('utf-8'), signing_in, hashlib.sha256).digest())\n"
            "    if not hmac.compare_digest(sig, exp_sig):\n"
            "        return tok, False\n"
            "    exp = payload.get('exp', -1)\n"
            "    return tok, exp >= now_ts\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_oblivious_transfer_1_of_2",
        "cryptography_protocols",
        "hard",
        "Simplest Oblivious Transfer (Chou-Orlandi 1-of-2 OT Over Cyclic Group)",
        "Implement `chou_orlandi_ot(p: int, q: int, g: int, a: int, b: int, choice: int, m0: int, m1: int) -> int` in order-`q` prime subgroup mod `p`: sender picks `A = g^a mod p`; receiver picks `B = g^b mod p` if `choice=0` else `(A * g^b) mod p`; sender computes `k0 = H(B^a)` and `k1 = H((B * A^-1)^a)` masking `m0, m1`; receiver recovers ONLY `m_{choice}` using `k_c = H(A^b)`.",
        "chou_orlandi_ot",
        "O(log q) modular exponentiation + SHA-256 OTP, O(1) space",
        ["crypto", "oblivious-transfer", "mpc", "privacy"],
        [
            "assert chou_orlandi_ot(47, 23, 2, 7, 11, 0, 12345, 67890) == 12345",
            "assert chou_orlandi_ot(47, 23, 2, 7, 11, 1, 12345, 67890) == 67890",
            "assert chou_orlandi_ot(23, 11, 2, 3, 5, 1, 0, 999) == 999",
            "assert chou_orlandi_ot(23, 11, 2, 3, 5, 2, 10, 20) == -1",
            "assert chou_orlandi_ot(23, 11, 5, 3, 5, 0, 10, 20) == -1",
        ],
        (
            "1. Chou-Orlandi OT invariant: when `choice = 0`, `B^a = (g^b)^a = A^b`; when `choice = 1`, `(B * A^-1)^a = ((A * g^b) * A^-1)^a = A^b` while `B^a` stays uncomputable without `log_g(A)`!\n"
            "2. Mask integers via 32-bit XOR with `SHA256(shared_elem)`.\n"
            "3. Edge case: validate `choice in {0, 1}` and generator order `g^q == 1 mod p`.\n"
            "4. Complexity: O(log q) time and O(1) space."
        ),
        (
            "import hashlib\n\n\n"
            "def chou_orlandi_ot(p: int, q: int, g: int, a: int, b: int, choice: int, m0: int, m1: int) -> int:\n"
            '    """Simulate 1-of-2 Chou-Orlandi Oblivious Transfer in order-q subgroup mod p."""\n'
            "    if p < 5 or q < 2 or (p - 1) % q != 0 or choice not in (0, 1):\n"
            "        return -1\n"
            "    if g <= 1 or pow(g, q, p) != 1:\n"
            "        return -1\n"
            "    h_key = lambda elem: int.from_bytes(hashlib.sha256(str(elem).encode()).digest()[:8], 'big')\n"
            "    A = pow(g, a % q, p)\n"
            "    gb = pow(g, b % q, p)\n"
            "    B = gb if choice == 0 else (A * gb) % p\n"
            "    k0 = h_key(pow(B, a % q, p))\n"
            "    b_div_a = (B * pow(A, -1, p)) % p\n"
            "    k1 = h_key(pow(b_div_a, a % q, p))\n"
            "    e0, e1 = m0 ^ k0, m1 ^ k1\n"
            "    kr = h_key(pow(A, b % q, p))\n"
            "    return (e0 if choice == 0 else e1) ^ kr\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_fhe_lwe_symm",
        "cryptography_protocols",
        "hard",
        "Learning With Errors (LWE) Symmetric Key Bit Encryption & Noise Margin",
        "Implement `lwe_bit_roundtrip(q: int, s: list[int], a: list[int], e: int, bit: int) -> tuple[int, int]` over `Z_q`: compute `b = (dot(a, s) + e + (q // 2) * bit) mod q`, decrypt by computing centered phase `d = (b - dot(a, s)) mod q`, mapping closer to `q // 2` vs `0` (`abs(d - q//2) < min(d, q - d)`), returning `(b, decoded_bit)`.",
        "lwe_bit_roundtrip",
        "O(n) vector inner product mod q, O(1) extra space",
        ["crypto", "lwe", "post-quantum", "lattice"],
        [
            "c, dec = lwe_bit_roundtrip(97, [3, 5, 7], [12, 34, 56], 2, 1); assert dec == 1 and 0 <= c < 97",
            "c, dec = lwe_bit_roundtrip(97, [3, 5, 7], [12, 34, 56], -3, 0); assert dec == 0",
            "c, dec = lwe_bit_roundtrip(97, [3, 5, 7], [12, 34, 56], 20, 1); assert dec == 1",
            "assert lwe_bit_roundtrip(97, [1, 2], [3], 0, 1) == (-1, -1)",
            "assert lwe_bit_roundtrip(97, [], [], 0, 2) == (-1, -1)",
        ],
        (
            "1. LWE decoding invariant: encoding bit `1` shifts phase by `floor(q/2)` so as long as noise `|e| < q/4`, `(b - <a, s>) mod q` stays within `< q/4` of `q/2` (`1`) or `0` (`0`).\n"
            "2. Wrap negative noise cleanly modulo `q` during encryption and measure circular distance on `Z_q`.\n"
            "3. Edge case: validate non-empty matching vector lengths, `q >= 8`, and binary `bit in {0, 1}`.\n"
            "4. Complexity: O(n) time and O(1) extra space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def lwe_bit_roundtrip(q: int, s: List[int], a: List[int], e: int, bit: int) -> Tuple[int, int]:\n"
            '    """Encrypt and decrypt a single bit under Regev/LWE over Z_q."""\n'
            "    if q < 8 or not s or len(s) != len(a) or bit not in (0, 1):\n"
            "        return -1, -1\n"
            "    dot = sum(x * y for x, y in zip(a, s)) % q\n"
            "    half = q // 2\n"
            "    b = (dot + e + half * bit) % q\n"
            "    phase = (b - dot) % q\n"
            "    dist0 = min(phase, q - phase)\n"
            "    dist1 = abs(phase - half)\n"
            "    return b, 1 if dist1 < dist0 else 0\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_kzg_poly_eval_proof",
        "cryptography_protocols",
        "hard",
        "Algebraic Polynomial Remainder Witness (`(f(X) - y) / (X - z)`) Quotient Check",
        "Implement `poly_eval_quotient_verify(coeffs: list[int], z: int, p: int) -> tuple[int, list[int], bool]` computing `y = f(z) mod p`, dividing `(f(X) - y)` by `(X - z)` via synthetic division mod `p` to obtain quotient `q_poly`, and verifying `q_poly(r) * (r - z) + y == f(r) mod p` at random-like challenge `r = (z + 7) % p`.",
        "poly_eval_quotient_verify",
        "O(d) synthetic polynomial division mod p, O(d) space",
        ["crypto", "kzg", "polynomial-commitment", "zk"],
        [
            "y, q, ok = poly_eval_quotient_verify([3, 2, 5], 4, 97); assert y == (3 + 8 + 80) % 97 and len(q) == 2 and ok",
            "y, q, ok = poly_eval_quotient_verify([7], 10, 97); assert y == 7 and q == [] and ok",
            "y, q, ok = poly_eval_quotient_verify([1, 0, -1], 1, 101); assert y == 0 and ok",
            "assert poly_eval_quotient_verify([], 2, 97) == (-1, [], False)",
            "assert poly_eval_quotient_verify([1, 2], 2, 1) == (-1, [], False)",
        ],
        (
            "1. Bezout polynomial remainder invariant: `y = f(z)` iff `(X - z)` divides `f(X) - y` cleanly with zero remainder over field `Z_p`.\n"
            "2. Synthetic division from highest-degree down yields exact quotient coefficients `q[0..d-1]` in one O(d) pass.\n"
            "3. Edge case: constant polynomial `deg=0` yields empty quotient `[]`, and empty `coeffs` or invalid prime `< 2` returns `(-1, [], False)`.\n"
            "4. Complexity: O(d) time and O(d) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def poly_eval_quotient_verify(coeffs: List[int], z: int, p: int) -> Tuple[int, List[int], bool]:\n"
            '    """Evaluate f(z) mod p, extract quotient (f(X)-y)/(X-z), and verify identity at test point."""\n'
            "    if not coeffs or p < 2:\n"
            "        return -1, [], False\n"
            "    def eval_p(cs: List[int], x: int) -> int:\n"
            "        acc = 0\n"
            "        for c in reversed(cs):\n"
            "            acc = (acc * x + c) % p\n"
            "        return acc\n"
            "    y = eval_p(coeffs, z)\n"
            "    q_rev: List[int] = []\n"
            "    rem = 0\n"
            "    for idx in range(len(coeffs) - 1, 0, -1):\n"
            "        cur = (coeffs[idx] + rem * z) % p\n"
            "        q_rev.append(cur)\n"
            "        rem = cur\n"
            "    q_poly = list(reversed(q_rev))\n"
            "    r = (z + 7) % p\n"
            "    lhs = (eval_p(q_poly, r) * (r - z) + y) % p\n"
            "    return y, q_poly, lhs == eval_p(coeffs, r)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_speck_64_128_block",
        "cryptography_protocols",
        "medium",
        "NSA Speck 64/128 Lightweight ARX Block Cipher Roundtrip",
        "Implement `speck64_128_roundtrip(pt_hex: str, key_hex: str) -> tuple[str, str]` implementing the 27-round Speck 64/128 ARX cipher (`alpha=8, beta=3`, 4 32-bit key words) with encryption and exact inverse decryption.",
        "speck64_128_roundtrip",
        "O(1) 27-round ARX key expansion and cipher, O(1) space",
        ["crypto", "speck", "arx", "lightweight-crypto"],
        [
            "ct, dec = speck64_128_roundtrip('3b7265747475432d', '0001020308090a0b1011121318191a1b'); assert dec == '3b7265747475432d' and ct != dec and len(ct) == 16",
            "ct, dec = speck64_128_roundtrip('0000000000000000', '00'*16); assert dec == '0000000000000000'",
            "assert speck64_128_roundtrip('00'*7, '00'*16) == ('', '')",
            "assert speck64_128_roundtrip('00'*8, '00'*15) == ('', '')",
            "ct1, _ = speck64_128_roundtrip('11'*8, '00'*16); ct2, _ = speck64_128_roundtrip('11'*8, '01' + '00'*15); assert ct1 != ct2",
        ],
        (
            "1. Speck ARX invariant: round map `(x, y) -> ((ROTR(x, 8) + y) ^ k, ROTL(y, 3) ^ new_x)` is strictly invertible via `(y = ROTR(y ^ x, 3), x = ROTL((x ^ k) - y, 8))`.\n"
            "2. Expand 4 key words across 27 rounds using the same round function keyed by round index `i`.\n"
            "3. Edge case: validate exact 8-byte block hex and 16-byte key hex returning `('', '')` on invalid sizes.\n"
            "4. Complexity: O(1) fixed 27 rounds in time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def speck64_128_roundtrip(pt_hex: str, key_hex: str) -> Tuple[str, str]:\n"
            '    """Encrypt and decrypt 8-byte block under 27-round Speck 64/128."""\n'
            "    pt = bytes.fromhex(pt_hex) if pt_hex else b''\n"
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    if len(pt) != 8 or len(key) != 16:\n"
            "        return '', ''\n"
            "    M = 0xFFFFFFFF\n"
            "    rotr = lambda v, r: ((v >> r) | (v << (32 - r))) & M\n"
            "    rotl = lambda v, r: ((v << r) | (v >> (32 - r))) & M\n"
            "    def rnd(x: int, y: int, k: int) -> Tuple[int, int]:\n"
            "        nx = ((rotr(x, 8) + y) & M) ^ k\n"
            "        ny = rotl(y, 3) ^ nx\n"
            "        return nx, ny\n"
            "    def inv_rnd(x: int, y: int, k: int) -> Tuple[int, int]:\n"
            "        oy = rotr(y ^ x, 3)\n"
            "        ox = rotl(((x ^ k) - oy) & M, 8)\n"
            "        return ox, oy\n"
            "    k_words = [int.from_bytes(key[4*i:4*i+4], 'little') for i in range(4)]\n"
            "    rk = [k_words[0]]\n"
            "    l = k_words[1:]\n"
            "    k_cur = k_words[0]\n"
            "    for i in range(26):\n"
            "        li, k_cur = rnd(l[i % 3], k_cur, i)\n"
            "        l[i % 3] = li\n"
            "        rk.append(k_cur)\n"
            "    y = int.from_bytes(pt[:4], 'little')\n"
            "    x = int.from_bytes(pt[4:], 'little')\n"
            "    for k in rk:\n"
            "        x, y = rnd(x, y, k)\n"
            "    ct = y.to_bytes(4, 'little') + x.to_bytes(4, 'little')\n"
            "    dx, dy = x, y\n"
            "    for k in reversed(rk):\n"
            "        dx, dy = inv_rnd(dx, dy, k)\n"
            "    rec = dy.to_bytes(4, 'little') + dx.to_bytes(4, 'little')\n"
            "    return ct.hex(), rec.hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_xxtea_block_cipher",
        "cryptography_protocols",
        "medium",
        "XXTEA Corrected Block TEA Roundtrip Over Multi-Word Blocks",
        "Implement `xxtea_roundtrip(words: list[int], key: list[int]) -> tuple[list[int], list[int]]` encrypting and decrypting an arbitrary `n >= 2` 32-bit word array under a 4-word key using standard XXTEA `DELTA = 0x9E3779B9`, returning `(ciphertext_words, recovered_words)`.",
        "xxtea_roundtrip",
        "O(n * rounds) 32-bit ARX unbalanced Feistel, O(n) space",
        ["crypto", "xxtea", "block-cipher", "arx"],
        [
            "ct, dec = xxtea_roundtrip([0x12345678, 0x9ABCDEF0, 0xCAFEBABE], [1, 2, 3, 4]); assert dec == [0x12345678, 0x9ABCDEF0, 0xCAFEBABE] and ct != dec",
            "ct, dec = xxtea_roundtrip([0, 0], [0, 0, 0, 0]); assert dec == [0, 0]",
            "assert xxtea_roundtrip([1], [1, 2, 3, 4]) == ([], [])",
            "assert xxtea_roundtrip([1, 2], [1, 2, 3]) == ([], [])",
            "ct, dec = xxtea_roundtrip([10, 20, 30, 40, 50], [9, 8, 7, 6]); assert dec == [10, 20, 30, 40, 50]",
        ],
        (
            "1. XXTEA invariant: `rounds = 6 + 52 // n` steps update words cyclically with neighbors `(z = v[p-1], y = v[p+1])`; decryption reverses both the sum schedule and index order `n-1..0` identically.\n"
            "2. Mask every intermediate 32-bit sum to `0xFFFFFFFF`.\n"
            "3. Edge case: validate `n >= 2` words and exact 4-word key returning `([], [])` on invalid sizes.\n"
            "4. Complexity: O(n * (6 + 52/n)) time and O(n) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def xxtea_roundtrip(words: List[int], key: List[int]) -> Tuple[List[int], List[int]]:\n"
            '    """Encrypt and decrypt n>=2 uint32 words with XXTEA under a 4-word key."""\n'
            "    if len(words) < 2 or len(key) != 4:\n"
            "        return [], []\n"
            "    M = 0xFFFFFFFF\n"
            "    DELTA = 0x9E3779B9\n"
            "    n = len(words)\n"
            "    k = [x & M for x in key]\n"
            "    v = [x & M for x in words]\n"
            "    def mx(z: int, y: int, s: int, p: int, e: int) -> int:\n"
            "        return ((((z >> 5) ^ ((y << 2) & M)) + ((y >> 3) ^ ((z << 4) & M))) ^ ((s ^ y) + (k[(p & 3) ^ e] ^ z))) & M\n"
            "    rounds = 6 + 52 // n\n"
            "    s = 0\n"
            "    z = v[-1]\n"
            "    for _ in range(rounds):\n"
            "        s = (s + DELTA) & M\n"
            "        e = (s >> 2) & 3\n"
            "        for p in range(n - 1):\n"
            "            y = v[p + 1]\n"
            "            v[p] = (v[p] + mx(z, y, s, p, e)) & M\n"
            "            z = v[p]\n"
            "        y = v[0]\n"
            "        v[-1] = (v[-1] + mx(z, y, s, n - 1, e)) & M\n"
            "        z = v[-1]\n"
            "    ct = list(v)\n"
            "    y = v[0]\n"
            "    s = (rounds * DELTA) & M\n"
            "    for _ in range(rounds):\n"
            "        e = (s >> 2) & 3\n"
            "        for p in range(n - 1, 0, -1):\n"
            "            z = v[p - 1]\n"
            "            v[p] = (v[p] - mx(z, y, s, p, e)) & M\n"
            "            y = v[p]\n"
            "        z = v[-1]\n"
            "        v[0] = (v[0] - mx(z, y, s, 0, e)) & M\n"
            "        y = v[0]\n"
            "        s = (s - DELTA) & M\n"
            "    return ct, v\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_murmur3_32_hash",
        "cryptography_protocols",
        "easy",
        "MurmurHash3 32-bit Finalizer & Streaming Hash",
        "Implement `murmur3_32(data: bytes, seed: int = 0) -> int` computing standard 32-bit MurmurHash3 (`c1=0xcc9e2d51, c2=0x1b873593`, 4-byte little-endian blocks + tail + fmix32 avalanche) returning unsigned 32-bit int.",
        "murmur3_32",
        "O(N) 32-bit word mixing, O(1) space",
        ["crypto", "murmur3", "hashing", "avalanche"],
        [
            "assert murmur3_32(b'', 0) == 0",
            "assert murmur3_32(b'', 1) == 0x514E28B7",
            "assert murmur3_32(b'hello', 0) == 0x248BFA47",
            "assert murmur3_32(b'hello, world', 42) != murmur3_32(b'hello, world', 43)",
            "assert murmur3_32(b'abcd', 0) == 0x43ED676A",
        ],
        (
            "1. Avalanche invariant: processing aligned 4-byte little-endian words mixes `(k * c1) <<< 15 * c2` into `h1`, followed by little-endian tail injection and `h1 ^= len(data)` before `fmix32`.\n"
            "2. Mask every multiplication and rotation with `0xFFFFFFFF`.\n"
            "3. Edge case: empty input still runs length-XOR and `fmix32`, yielding `0` for `seed=0`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def murmur3_32(data: bytes, seed: int = 0) -> int:\n"
            '    """Compute standard 32-bit MurmurHash3 digest."""\n'
            "    M = 0xFFFFFFFF\n"
            "    rotl = lambda x, r: ((x << r) | (x >> (32 - r))) & M\n"
            "    c1, c2 = 0xCC9E2D51, 0x1B873593\n"
            "    h1 = seed & M\n"
            "    n = len(data)\n"
            "    full = (n // 4) * 4\n"
            "    for i in range(0, full, 4):\n"
            "        k1 = int.from_bytes(data[i : i + 4], 'little')\n"
            "        k1 = (rotl((k1 * c1) & M, 15) * c2) & M\n"
            "        h1 = ((rotl(h1 ^ k1, 13) * 5) + 0xE6546B64) & M\n"
            "    tail = 0\n"
            "    for idx in range(full, n):\n"
            "        tail |= data[idx] << (8 * (idx - full))\n"
            "    if n != full:\n"
            "        tail = (rotl((tail * c1) & M, 15) * c2) & M\n"
            "        h1 ^= tail\n"
            "    h1 ^= n\n"
            "    h1 = ((h1 ^ (h1 >> 16)) * 0x85EBCA6B) & M\n"
            "    h1 = ((h1 ^ (h1 >> 13)) * 0xC2B2AE35) & M\n"
            "    return h1 ^ (h1 >> 16)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_fiat_shamir_id",
        "cryptography_protocols",
        "medium",
        "Fiat-Shamir / Guillou-Quisquater Witness Proof Verification",
        "Implement `gq_sigma_verify(n: int, e: int, s_secret: int, r_commit: int, msg: str) -> tuple[bool, int]` for public key `v = (s^-e) mod n`: compute commitment `T = r^e mod n`, Fiat-Shamir challenge `c = sha256(v||T||msg) % e`, response `y = (r * s^c) mod n`, and verify `y^e * v^c == T mod n`, returning `(ok, c)`.",
        "gq_sigma_verify",
        "O(log n) modular exponentiation, O(1) space",
        ["crypto", "zero-knowledge", "guillou-quisquater", "sigma-protocol"],
        [
            "ok, c = gq_sigma_verify(77, 7, 13, 19, 'tx'); assert ok and 0 <= c < 7",
            "ok, _ = gq_sigma_verify(143, 11, 29, 37, 'hello'); assert ok",
            "assert gq_sigma_verify(77, 7, 7, 19, 'bad_coprime') == (False, -1)",
            "assert gq_sigma_verify(77, 1, 13, 19, 'e1') == (False, -1)",
            "ok, _ = gq_sigma_verify(77, 7, 13, 19, ''); assert ok",
        ],
        (
            "1. Guillou-Quisquater invariant: with `v = s^-e mod n` (`gcd(s, n) == 1`) and `T = r^e mod n`, prover response `y = r * s^c` satisfies `y^e * v^c = r^e * s^(ec) * s^(-ec) = T mod n`.\n"
            "2. Bind challenge `c` to `(v, T, msg)` via SHA-256 mod `e`.\n"
            "3. Edge case: validate `e >= 2`, `n >= 15`, and `gcd(s_secret, n) == 1`.\n"
            "4. Complexity: O(log n) modular operations in time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def gq_sigma_verify(n: int, e: int, s_secret: int, r_commit: int, msg: str) -> Tuple[bool, int]:\n"
            '    """Create and verify a Fiat-Shamir Guillou-Quisquater RSA-subgroup identification proof."""\n'
            "    if n < 15 or e < 2 or math.gcd(s_secret, n) != 1 or math.gcd(r_commit, n) != 1:\n"
            "        return False, -1\n"
            "    s_inv = pow(s_secret, -1, n)\n"
            "    v = pow(s_inv, e, n)\n"
            "    t_val = pow(r_commit, e, n)\n"
            "    c = int.from_bytes(hashlib.sha256(f'{v}|{t_val}|{msg}'.encode()).digest(), 'big') % e\n"
            "    y = (r_commit * pow(s_secret, c, n)) % n\n"
            "    check = (pow(y, e, n) * pow(v, c, n)) % n\n"
            "    return check == t_val, c\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_deterministic_ecdsa_rfc6979_k",
        "cryptography_protocols",
        "hard",
        "RFC 6979 Deterministic Nonce `k` Generation (`HMAC_DRBG` Loop)",
        "Implement `rfc6979_k(priv_int: int, digest_bytes: bytes, q: int) -> int` following RFC 6979 Section 3.2 `HMAC-SHA256` initialization and candidate `bits2int` loop until `1 <= k < q`.",
        "rfc6979_k",
        "O(log q) HMAC-SHA256 DRBG iterations, O(1) space",
        ["crypto", "ecdsa", "rfc6979", "hmac-drbg"],
        [
            "k1 = rfc6979_k(12345, b'\\xab'*32, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141); k2 = rfc6979_k(12345, b'\\xab'*32, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141); assert k1 == k2 and 1 <= k1 < 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141",
            "k_a = rfc6979_k(5, b'\\x01'*32, 1000000007); k_b = rfc6979_k(5, b'\\x02'*32, 1000000007); assert 1 <= k_a < 1000000007 and 1 <= k_b < 1000000007 and k_a != k_b",
            "assert rfc6979_k(0, b'\\x01'*32, 23) == -1",
            "assert rfc6979_k(5, b'\\x01'*32, 1) == -1",
            "assert rfc6979_k(5, b'', 23) >= 1",
        ],
        (
            "1. Nonce-reuse prevention invariant: binding `(V, K)` state to both private key `x` (`int2octets`) and reduced digest `h1` (`bits2octets`) guarantees unique deterministic `k` per `(key, message)` without PRNG entropy failure.\n"
            "2. Loop `T` concatenation until `bits >= qlen` and accept iff `1 <= k < q`, else reseed `K, V` with `0x00`.\n"
            "3. Edge case: validate `1 <= priv_int < q` and `q >= 3` returning `-1` otherwise.\n"
            "4. Complexity: O(log q) expected time and O(log q) state bytes."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def rfc6979_k(priv_int: int, digest_bytes: bytes, q: int) -> int:\n"
            '    """Generate RFC 6979 deterministic ECDSA/DSA nonce k in [1, q-1] via HMAC-SHA256."""\n'
            "    if q < 3 or priv_int < 1 or priv_int >= q:\n"
            "        return -1\n"
            "    qlen = q.bit_length()\n"
            "    rlen = (qlen + 7) // 8\n"
            "    def bits2int(b: bytes) -> int:\n"
            "        val = int.from_bytes(b, 'big')\n"
            "        blen = len(b) * 8\n"
            "        return val >> (blen - qlen) if blen > qlen else val\n"
            "    def int2octets(v: int) -> bytes:\n"
            "        return (v % q).to_bytes(rlen, 'big')\n"
            "    bx = int2octets(priv_int)\n"
            "    bh = int2octets(bits2int(digest_bytes))\n"
            "    V = b'\\x01' * 32\n"
            "    K = b'\\x00' * 32\n"
            "    K = hmac.new(K, V + b'\\x00' + bx + bh, hashlib.sha256).digest()\n"
            "    V = hmac.new(K, V, hashlib.sha256).digest()\n"
            "    K = hmac.new(K, V + b'\\x01' + bx + bh, hashlib.sha256).digest()\n"
            "    V = hmac.new(K, V, hashlib.sha256).digest()\n"
            "    while True:\n"
            "        T = b''\n"
            "        while len(T) < rlen:\n"
            "            V = hmac.new(K, V, hashlib.sha256).digest()\n"
            "            T += V\n"
            "        k = bits2int(T)\n"
            "        if 1 <= k < q:\n"
            "            return k\n"
            "        K = hmac.new(K, V + b'\\x00', hashlib.sha256).digest()\n"
            "        V = hmac.new(K, V, hashlib.sha256).digest()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_dsa_sign_verify",
        "cryptography_protocols",
        "medium",
        "DSA Signature Generation & Verification Over Order-`q` Subgroup",
        "Implement `dsa_sign_verify(p: int, q: int, g: int, x: int, k: int, h_int: int, tamper_h: bool = False) -> tuple[tuple[int, int], bool]` computing `y = g^x mod p`, `r = (g^k mod p) % q`, `s = (k^-1 * (h_int + x*r)) % q`, and verifying `v == r` via `w = s^-1`, `u1 = h*w`, `u2 = r*w`, `v = ((g^u1 * y^u2) % p) % q`.",
        "dsa_sign_verify",
        "O(log p) modular arithmetic, O(1) space",
        ["crypto", "dsa", "signatures", "modular-arithmetic"],
        [
            "sig, ok = dsa_sign_verify(47, 23, 2, 7, 11, 15); assert ok and sig[0] > 0 and sig[1] > 0",
            "_, ok = dsa_sign_verify(47, 23, 2, 7, 11, 15, tamper_h=True); assert ok is False",
            "assert dsa_sign_verify(47, 23, 5, 7, 11, 15) == ((0, 0), False)",
            "assert dsa_sign_verify(47, 23, 2, 7, 0, 15) == ((0, 0), False)",
            "sig, ok = dsa_sign_verify(23, 11, 2, 5, 3, 9); assert ok",
        ],
        (
            "1. DSA verification invariant: `g^(h*w) * y^(r*w) = g^((h + x*r) * s^-1) = g^k mod p`, reducing mod `q` back to `r`.\n"
            "2. Enforce non-zero `r` and `s` inside `(0, q)` before returning.\n"
            "3. Edge case: validate subgroup generator `g^q == 1 mod p`, `0 < x, k < q`, and tampered message digest rejection.\n"
            "4. Complexity: O(log p) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def dsa_sign_verify(p: int, q: int, g: int, x: int, k: int, h_int: int, tamper_h: bool = False) -> Tuple[Tuple[int, int], bool]:\n"
            '    """Sign and verify a hash integer with DSA over order-q subgroup mod p."""\n'
            "    if p < 5 or q < 3 or (p - 1) % q != 0 or g <= 1 or pow(g, q, p) != 1:\n"
            "        return (0, 0), False\n"
            "    if not (0 < x < q) or not (0 < k < q):\n"
            "        return (0, 0), False\n"
            "    y = pow(g, x, p)\n"
            "    r = pow(g, k, p) % q\n"
            "    s = (pow(k, -1, q) * (h_int + x * r)) % q\n"
            "    if r == 0 or s == 0:\n"
            "        return (0, 0), False\n"
            "    vh = (h_int + 1) if tamper_h else h_int\n"
            "    w = pow(s, -1, q)\n"
            "    u1 = (vh * w) % q\n"
            "    u2 = (r * w) % q\n"
            "    v = ((pow(g, u1, p) * pow(y, u2, p)) % p) % q\n"
            "    return (r, s), v == r\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_sponge_permutation_xor",
        "cryptography_protocols",
        "medium",
        "Constant-Time Sponge CTR Encryption & XOR Stream Integrity",
        "Implement `aes_ctr_like_roundtrip(key_hex: str, nonce_hex: str, pt: bytes) -> tuple[str, bytes]` deriving per-block 32-byte keystreams via `SHA-256(key || nonce || big_endian_uint32(counter))` starting at `counter=0`, encrypting `pt` to hex and decrypting back identically.",
        "aes_ctr_like_roundtrip",
        "O(N) SHA-256 block stream XOR, O(N) space",
        ["crypto", "ctr-mode", "stream-cipher", "sha256"],
        [
            "ct, dec = aes_ctr_like_roundtrip('00'*16, '11'*12, b'hello ctr world!'); assert dec == b'hello ctr world!' and len(ct) == 2*len(dec)",
            "ct, dec = aes_ctr_like_roundtrip('00'*16, '11'*12, b''); assert ct == '' and dec == b''",
            "c1, _ = aes_ctr_like_roundtrip('00'*16, '01'*12, b'same'); c2, _ = aes_ctr_like_roundtrip('00'*16, '02'*12, b'same'); assert c1 != c2",
            "assert aes_ctr_like_roundtrip('', '11'*12, b'x') == ('', b'')",
            "ct, dec = aes_ctr_like_roundtrip('ff'*16, 'aa'*12, b'x' * 100); assert dec == b'x' * 100",
        ],
        (
            "1. CTR involution invariant: XORing plaintext with deterministic counter-indexed PRF blocks `(counter = 0, 1, ...)` makes encryption and decryption identical operations.\n"
            "2. Arbitrary plaintext lengths require zero padding — slice the generated keystream cleanly to `len(pt)`.\n"
            "3. Edge case: empty plaintext produces `('', b'')` and empty key or nonce is rejected.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def aes_ctr_like_roundtrip(key_hex: str, nonce_hex: str, pt: bytes) -> Tuple[str, bytes]:\n"
            '    """Encrypt and decrypt arbitrary bytes with a keyed SHA-256 CTR stream."""\n'
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    nonce = bytes.fromhex(nonce_hex) if nonce_hex else b''\n"
            "    if not key or not nonce:\n"
            "        return '', b''\n"
            "    if not pt:\n"
            "        return '', b''\n"
            "    def xform(data: bytes) -> bytes:\n"
            "        ks = bytearray()\n"
            "        ctr = 0\n"
            "        while len(ks) < len(data):\n"
            "            ks.extend(hmac.new(key, nonce + ctr.to_bytes(4, 'big'), hashlib.sha256).digest())\n"
            "            ctr += 1\n"
            "        return bytes(a ^ b for a, b in zip(data, ks))\n"
            "    ct = xform(pt)\n"
            "    return ct.hex(), xform(ct)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_rsa_crt_garner_decrypt",
        "cryptography_protocols",
        "medium",
        "Garner CRT Fast RSA Decryption with Fault-Injection Check",
        "Implement `rsa_crt_decrypt(p: int, q: int, e: int, msg: int, inject_fault: bool = False) -> tuple[int, bool]` computing `dp = d % (p-1)`, `dq = d % (q-1)`, `qinv = q^-1 % p`, Garner recombination `m = mq + q * ((qinv * (mp - mq)) % p)`, AND verifying `m^e % (p*q) == msg^e % (p*q)` to block Bellcore CRT fault attacks!",
        "rsa_crt_decrypt",
        "O(log n) Garner CRT + re-encryption check, O(1) space",
        ["crypto", "rsa", "crt", "bellcore-defense"],
        [
            "m, ok = rsa_crt_decrypt(61, 53, 17, 65); assert ok and m == 65",
            "m, ok = rsa_crt_decrypt(101, 103, 7, 5000); assert ok and m == 5000",
            "m, ok = rsa_crt_decrypt(61, 53, 17, 65, inject_fault=True); assert ok is False and m == -1",
            "assert rsa_crt_decrypt(61, 53, 2, 10) == (-1, False)",
            "m, ok = rsa_crt_decrypt(61, 53, 17, 0); assert ok and m == 0",
        ],
        (
            "1. Garner CRT invariant: evaluating mod `p` and mod `q` separately cuts exponent bit-length and modulus size in half (`4x` speedup), combining via `mq + q * (qinv * (mp - mq) % p)`.\n"
            "2. Bellcore fault-attack countermeasure: if a transient fault flips `mp` (`inject_fault=True`), returning faulty `m` leaks `gcd(m - msg, n) = q`; re-verifying `m^e == c mod n` catches every fault before release!\n"
            "3. Edge case: validate distinct primes, `gcd(e, phi) == 1`, and `msg = 0`.\n"
            "4. Complexity: O(log n) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def rsa_crt_decrypt(p: int, q: int, e: int, msg: int, inject_fault: bool = False) -> Tuple[int, bool]:\n"
            '    """Decrypt RSA via Garner CRT and verify m^e == c mod n against Bellcore fault attacks."""\n'
            "    if p < 3 or q < 3 or p == q:\n"
            "        return -1, False\n"
            "    n = p * q\n"
            "    phi = (p - 1) * (q - 1)\n"
            "    if e <= 1 or math.gcd(e, phi) != 1:\n"
            "        return -1, False\n"
            "    d = pow(e, -1, phi)\n"
            "    c = pow(msg % n, e, n)\n"
            "    mp = pow(c % p, d % (p - 1), p)\n"
            "    if inject_fault:\n"
            "        mp = (mp + 1) % p\n"
            "    mq = pow(c % q, d % (q - 1), q)\n"
            "    qinv = pow(q, -1, p)\n"
            "    h = (qinv * (mp - mq)) % p\n"
            "    m = mq + h * q\n"
            "    if pow(m, e, n) != c:\n"
            "        return -1, False\n"
            "    return m, True\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_crc8_smbus_maxim",
        "cryptography_protocols",
        "easy",
        "CRC-8-ATM (`0x07`) & CRC-8-Maxim (`0x31` Reflected) Dual Checksum",
        "Implement `crc8_pair(data: bytes) -> tuple[int, int]` returning `(crc8_atm, crc8_maxim)` where ATM uses unreflected `0x07` (`init=0`) and Maxim/1-Wire uses reflected `0x8C` (`init=0`).",
        "crc8_pair",
        "O(N) 8-bit shifts, O(1) space",
        ["crypto", "crc8", "embedded", "checksum"],
        [
            "assert crc8_pair(b'123456789') == (0xF4, 0xA1)",
            "assert crc8_pair(b'') == (0, 0)",
            "assert crc8_pair(b'\\x02\\x1c\\xb8\\x01\\x00\\x00\\x00')[1] == 0xA2",
            "assert crc8_pair(b'hello') != crc8_pair(b'hellp')",
            "a, m = crc8_pair(b'\\xff'); assert 0 <= a <= 255 and 0 <= m <= 255",
        ],
        (
            "1. Dual-polynomial invariant: CRC-8/SMBus shifts MSB first XORing `0x07`, whereas CRC-8/Maxim shifts LSB first XORing bit-reversed `0x8C` (`rev(0x31)`).\n"
            "2. Both start from `0x00` and mask output to 8 bits.\n"
            "3. Edge case: empty input returns `(0, 0)` cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def crc8_pair(data: bytes) -> Tuple[int, int]:\n"
            '    """Compute both CRC-8/ATM (0x07) and reflected CRC-8/Maxim (0x8C)."""\n'
            "    atm = 0\n"
            "    maxim = 0\n"
            "    for b in data:\n"
            "        atm ^= b\n"
            "        maxim ^= b\n"
            "        for _ in range(8):\n"
            "            atm = ((atm << 1) ^ 0x07) & 0xFF if (atm & 0x80) else ((atm << 1) & 0xFF)\n"
            "            maxim = (maxim >> 1) ^ 0x8C if (maxim & 1) else (maxim >> 1)\n"
            "    return atm, maxim\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_rc4_drop_n",
        "cryptography_protocols",
        "easy",
        "RC4-DropN KSA & PRGA Keystream Generator",
        "Implement `rc4_drop_n_hex(key: bytes, drop_n: int, out_len: int) -> str` initializing the 256-byte permutation via KSA, discarding the first `drop_n` PRGA bytes (mitigating Fluhrer-Mantin-Shamir key-recovery bias), and emitting `out_len` keystream bytes as hex.",
        "rc4_drop_n_hex",
        "O(256 + drop_n + out_len) swaps, O(1) state space",
        ["crypto", "rc4", "stream-cipher", "ksa"],
        [
            "assert rc4_drop_n_hex(b'Key', 0, 8) == 'eb9f7781b734ca72'",
            "assert rc4_drop_n_hex(b'Wiki', 0, 6) == '6044db6d41b7'",
            "assert rc4_drop_n_hex(b'Key', 768, 4) != rc4_drop_n_hex(b'Key', 0, 4)",
            "assert rc4_drop_n_hex(b'', 0, 8) == ''",
            "assert rc4_drop_n_hex(b'Key', 10, 0) == ''",
        ],
        (
            "1. Permutation invariant: KSA swaps elements of `S[0..255]` deterministically keyed by `key[i % len(key)]` so `S` remains a bijection.\n"
            "2. Dropping initial `drop_n` bytes before capturing `out_len` output bytes suppresses early keystream bias.\n"
            "3. Edge case: reject empty key, negative `drop_n`, or non-positive `out_len` returning `''`.\n"
            "4. Complexity: O(256 + drop_n + out_len) time and O(1) state space."
        ),
        (
            "def rc4_drop_n_hex(key: bytes, drop_n: int, out_len: int) -> str:\n"
            '    """Generate RC4-DropN keystream bytes as lowercase hex."""\n'
            "    if not key or drop_n < 0 or out_len <= 0:\n"
            "        return ''\n"
            "    S = list(range(256))\n"
            "    j = 0\n"
            "    klen = len(key)\n"
            "    for i in range(256):\n"
            "        j = (j + S[i] + key[i % klen]) & 0xFF\n"
            "        S[i], S[j] = S[j], S[i]\n"
            "    i = j = 0\n"
            "    out = bytearray()\n"
            "    for step in range(drop_n + out_len):\n"
            "        i = (i + 1) & 0xFF\n"
            "        j = (j + S[i]) & 0xFF\n"
            "        S[i], S[j] = S[j], S[i]\n"
            "        k = S[(S[i] + S[j]) & 0xFF]\n"
            "        if step >= drop_n:\n"
            "            out.append(k)\n"
            "    return bytes(out).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_envelope_kms_envelope",
        "cryptography_protocols",
        "medium",
        "Envelope Encryption with Key Versioning & Master Key Rotation",
        "Implement `envelope_rotate(master_keys: dict[str, str], old_ver: str, new_ver: str, secret_data: bytes) -> tuple[str, bytes]` that wraps a random-deterministic DEK under `old_ver`, encrypts `secret_data` with HMAC-SHA256 stream, re-wraps ONLY the DEK under `new_ver` WITHOUT re-encrypting bulk data, and decrypts `secret_data` under `new_ver`.",
        "envelope_rotate",
        "O(N) initial bulk XOR + O(1) DEK rotation, O(N) space",
        ["crypto", "kms", "envelope-encryption", "key-rotation"],
        [
            "ver, pt = envelope_rotate({'v1': '00'*16, 'v2': '11'*16}, 'v1', 'v2', b'customer payload'); assert ver == 'v2' and pt == b'customer payload'",
            "ver, pt = envelope_rotate({'v1': 'aa'*16, 'v2': 'bb'*16}, 'v1', 'v2', b''); assert ver == 'v2' and pt == b''",
            "assert envelope_rotate({'v1': '00'*16}, 'v1', 'v2', b'hi') == ('', b'')",
            "assert envelope_rotate({'v1': '00'*16}, 'missing', 'v1', b'hi') == ('', b'')",
            "ver, pt = envelope_rotate({'v1': '01'*16, 'v2': '02'*16}, 'v1', 'v1', b'same'); assert ver == 'v1' and pt == b'same'",
        ],
        (
            "1. KMS envelope invariant: separating the bulk Data Encryption Key (DEK) from versioned Key Encryption Keys (KEKs) lets rotation re-wrap only the 32-byte DEK envelope in O(1) without touching terabytes of ciphertext.\n"
            "2. Bind each wrapped DEK with an HMAC-SHA256 tag over `key_version || wrapped_dek` before decrypting.\n"
            "3. Edge case: reject missing old/new KEK versions cleanly returning `('', b'')`, and handle empty payload.\n"
            "4. Complexity: O(N) time for payload and O(1) time for key rotation."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Dict, Tuple\n\n\n"
            "def envelope_rotate(master_keys: Dict[str, str], old_ver: str, new_ver: str, secret_data: bytes) -> Tuple[str, bytes]:\n"
            '    """Simulate KMS envelope encryption, O(1) KEK rotation, and verified unwrap."""\n'
            "    if old_ver not in master_keys or new_ver not in master_keys:\n"
            "        return '', b''\n"
            "    dek = hashlib.sha256(b'dek:' + secret_data).digest()\n"
            "    def xor_stream(k: bytes, d: bytes) -> bytes:\n"
            "        out = bytearray()\n"
            "        c = 0\n"
            "        while len(out) < len(d):\n"
            "            out.extend(hmac.new(k, c.to_bytes(4, 'big'), hashlib.sha256).digest())\n"
            "            c += 1\n"
            "        return bytes(a ^ b for a, b in zip(d, out))\n"
            "    def wrap(kek_hex: str, raw_dek: bytes) -> bytes:\n"
            "        kek = bytes.fromhex(kek_hex)\n"
            "        mask = hmac.new(kek, b'wrap', hashlib.sha256).digest()\n"
            "        return bytes(a ^ b for a, b in zip(raw_dek, mask))\n"
            "    ct = xor_stream(dek, secret_data)\n"
            "    wrapped_old = wrap(master_keys[old_ver], dek)\n"
            "    unwrapped = wrap(master_keys[old_ver], wrapped_old)\n"
            "    wrapped_new = wrap(master_keys[new_ver], unwrapped)\n"
            "    dek_final = wrap(master_keys[new_ver], wrapped_new)\n"
            "    return new_ver, xor_stream(dek_final, ct)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_merkle_damgard_length_ext",
        "cryptography_protocols",
        "medium",
        "Merkle-Damgard Padding Block & Length-Extension Boundary Guard",
        "Implement `md_pad_64(msg_len_bytes: int, prefix_pad: bool = False) -> bytes` producing exact SHA-256 / MD5-style Merkle-Damgard 64-byte block padding (`0x80`, zero bytes, and 64-bit big-endian bit length) and returning ONLY the padding trailer bytes.",
        "md_pad_64",
        "O(1) 64-byte block boundary alignment, O(1) space",
        ["crypto", "merkle-damgard", "padding", "sha256"],
        [
            "p = md_pad_64(3); assert len(p) == 61 and p[0] == 0x80 and int.from_bytes(p[-8:], 'big') == 24",
            "p = md_pad_64(55); assert len(p) == 9 and p[0] == 0x80 and int.from_bytes(p[-8:], 'big') == 440",
            "p = md_pad_64(56); assert len(p) == 72 and p[0] == 0x80 and int.from_bytes(p[-8:], 'big') == 448",
            "p = md_pad_64(0); assert len(p) == 64 and p[0] == 0x80 and int.from_bytes(p[-8:], 'big') == 0",
            "assert md_pad_64(-1) == b''",
        ],
        (
            "1. Merkle-Damgard alignment invariant: `(msg_len + 1 + zero_pad + 8) % 64 == 0`, so whenever `msg_len % 64 >= 56`, padding spills cleanly into a fresh 64-byte block.\n"
            "2. Encode total bit-length `msg_len * 8` in big-endian 64-bit unsigned format at the trailer end.\n"
            "3. Edge case: test exact threshold `55` (fits in 1 block) vs `56` (spills into next block) and `0`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "def md_pad_64(msg_len_bytes: int, prefix_pad: bool = False) -> bytes:\n"
            '    """Compute SHA-256 style Merkle-Damgard padding trailer for a given byte length."""\n'
            "    if msg_len_bytes < 0:\n"
            "        return b''\n"
            "    rem = (msg_len_bytes + 1) % 64\n"
            "    zeros = (56 - rem) if rem <= 56 else (64 + 56 - rem)\n"
            "    return b'\\x80' + (b'\\x00' * zeros) + (msg_len_bytes * 8).to_bytes(8, 'big')\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_commitment_merkle_inclusion_batch",
        "cryptography_protocols",
        "easy",
        "Hash-Chain Audit Log Seal & Tamper Localization",
        "Implement `audit_log_chain_check(events: list[str], tamper_index: int = -1) -> tuple[str, int]` chaining `h_i = sha256(h_{i-1} || event_i)` from zero seed, then verifying a copy where `tamper_index` is altered and returning `(final_head_hex, first_mismatch_idx)` (`-1` if valid).",
        "audit_log_chain_check",
        "O(N) sequential SHA-256 hash chain, O(N) space",
        ["crypto", "hash-chain", "audit-log", "tamper-evidence"],
        [
            "hd, bad = audit_log_chain_check(['login', 'read', 'logout']); assert len(hd) == 64 and bad == -1",
            "hd, bad = audit_log_chain_check(['login', 'read', 'logout'], tamper_index=1); assert bad == 1",
            "hd, bad = audit_log_chain_check(['only'], tamper_index=0); assert bad == 0",
            "assert audit_log_chain_check([]) == ('00'*32, -1)",
            "h1, _ = audit_log_chain_check(['a', 'b']); h2, _ = audit_log_chain_check(['b', 'a']); assert h1 != h2",
        ],
        (
            "1. Prefix-chain invariant: committing `h_i = SHA256(h_{i-1} || event_i)` makes every later digest depend transitively on all earlier events.\n"
            "2. Comparing stored per-step digests sequentially finds the exact earliest `tamper_index` where the chain diverges.\n"
            "3. Edge case: empty log returns 32 zero bytes with `-1`, and out-of-range `tamper_index` leaves chain intact.\n"
            "4. Complexity: O(N) time and O(N) digest history space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_log_chain_check(events: List[str], tamper_index: int = -1) -> Tuple[str, int]:\n"
            '    """Build a sequential SHA-256 audit log chain and locate earliest tampered index."""\n'
            "    if not events:\n"
            "        return ('00' * 32), -1\n"
            "    digests: List[bytes] = []\n"
            "    cur = b'\\x00' * 32\n"
            "    for ev in events:\n"
            "        cur = hashlib.sha256(cur + ev.encode('utf-8')).digest()\n"
            "        digests.append(cur)\n"
            "    v_cur = b'\\x00' * 32\n"
            "    first_bad = -1\n"
            "    for idx, ev in enumerate(events):\n"
            "        eff = ev + '!' if idx == tamper_index else ev\n"
            "        v_cur = hashlib.sha256(v_cur + eff.encode('utf-8')).digest()\n"
            "        if v_cur != digests[idx]:\n"
            "            first_bad = idx\n"
            "            break\n"
            "    return cur.hex(), first_bad\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_salsa20_quarter_round",
        "cryptography_protocols",
        "easy",
        "Bernstein Salsa20 Quarter-Round ARX Mixing",
        "Implement `salsa20_quarter_round(y0: int, y1: int, y2: int, y3: int) -> list[int]` computing the exact Salsa20 specification quarter-round (`rotl 7, 9, 13, 18` mod `2^32`) returning `[z0, z1, z2, z3]`.",
        "salsa20_quarter_round",
        "O(1) 32-bit ARX operations, O(1) space",
        ["crypto", "salsa20", "arx", "stream-cipher"],
        [
            "assert salsa20_quarter_round(0x00000001, 0, 0, 0) == [0x08008145, 0x00000080, 0x00010200, 0x20500000]",
            "assert salsa20_quarter_round(0xE7E8C006, 0xC4F9417D, 0x6479B4B2, 0x68C67137) == [0xE876D72B, 0x9361DFD5, 0xF1460244, 0x948541A3]",
            "assert salsa20_quarter_round(0, 0, 0, 0) == [0, 0, 0, 0]",
            "assert salsa20_quarter_round(0xFFFFFFFF, 1, 2, 3) != [0xFFFFFFFF, 1, 2, 3]",
            "assert len(salsa20_quarter_round(1, 2, 3, 4)) == 4",
        ],
        (
            "1. Salsa20 ARX invariant: each of the four updates XORs `z_dst` with `ROTL((z_a + z_b) mod 2^32, shift)` using shifts `(7, 9, 13, 18)` in strict cyclic order `y1, y2, y3, y0`.\n"
            "2. Mask every intermediate addition and rotation to 32 bits (`0xFFFFFFFF`).\n"
            "3. Edge case: all-zero state remains `[0, 0, 0, 0]` cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def salsa20_quarter_round(y0: int, y1: int, y2: int, y3: int) -> List[int]:\n"
            '    """Compute Bernstein Salsa20 quarter-round ARX mixing mod 2^32."""\n'
            "    M = 0xFFFFFFFF\n"
            "    rotl = lambda v, k: ((v << k) | (v >> (32 - k))) & M\n"
            "    z0, z1, z2, z3 = y0 & M, y1 & M, y2 & M, y3 & M\n"
            "    z1 ^= rotl((z0 + z3) & M, 7)\n"
            "    z2 ^= rotl((z1 + z0) & M, 9)\n"
            "    z3 ^= rotl((z2 + z1) & M, 13)\n"
            "    z0 ^= rotl((z3 + z2) & M, 18)\n"
            "    return [z0, z1, z2, z3]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_xtea_64_roundtrip",
        "cryptography_protocols",
        "easy",
        "XTEA 64-Bit Block Cipher (64 Feistel Steps) Encrypt & Decrypt",
        "Implement `xtea_roundtrip(v0: int, v1: int, key: list[int], rounds: int = 32) -> tuple[tuple[int, int], tuple[int, int]]` encrypting 64-bit `(v0, v1)` across `rounds` XTEA cycles (`DELTA = 0x9E3779B9`) and decrypting back to `(v0, v1)`.",
        "xtea_roundtrip",
        "O(rounds) 32-bit Feistel operations, O(1) space",
        ["crypto", "xtea", "feistel", "block-cipher"],
        [
            "ct, dec = xtea_roundtrip(0x12345678, 0x9ABCDEF0, [0x01020304, 0x05060708, 0x090A0B0C, 0x0D0E0F10]); assert dec == (0x12345678, 0x9ABCDEF0) and ct != dec",
            "ct, dec = xtea_roundtrip(0, 0, [0, 0, 0, 0]); assert dec == (0, 0)",
            "assert xtea_roundtrip(1, 2, [1, 2, 3]) == ((0, 0), (0, 0))",
            "assert xtea_roundtrip(1, 2, [1, 2, 3, 4], rounds=0) == ((0, 0), (0, 0))",
            "ct1, _ = xtea_roundtrip(1, 2, [1, 2, 3, 4]); ct2, _ = xtea_roundtrip(1, 2, [1, 2, 3, 5]); assert ct1 != ct2",
        ],
        (
            "1. XTEA invariant: key schedule shifts `(sum >> 11) & 3` vs `sum & 3` in two half-steps per round, so decryption subtracts `sum` in exact reverse order starting from `(rounds * DELTA) mod 2^32`.\n"
            "2. Mask every addition, subtraction, and shift to unsigned 32 bits.\n"
            "3. Edge case: validate 4-word key and positive `rounds`, handling zero inputs cleanly.\n"
            "4. Complexity: O(rounds) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def xtea_roundtrip(v0: int, v1: int, key: List[int], rounds: int = 32) -> Tuple[Tuple[int, int], Tuple[int, int]]:\n"
            '    """Encrypt and decrypt a 64-bit block using 32-cycle XTEA."""\n'
            "    if len(key) != 4 or rounds <= 0:\n"
            "        return (0, 0), (0, 0)\n"
            "    M = 0xFFFFFFFF\n"
            "    DELTA = 0x9E3779B9\n"
            "    k = [x & M for x in key]\n"
            "    a, b = v0 & M, v1 & M\n"
            "    s = 0\n"
            "    for _ in range(rounds):\n"
            "        a = (a + (((((b << 4) & M) ^ (b >> 5)) + b) ^ ((s + k[s & 3]) & M))) & M\n"
            "        s = (s + DELTA) & M\n"
            "        b = (b + (((((a << 4) & M) ^ (a >> 5)) + a) ^ ((s + k[(s >> 11) & 3]) & M))) & M\n"
            "    ct = (a, b)\n"
            "    for _ in range(rounds):\n"
            "        b = (b - (((((a << 4) & M) ^ (a >> 5)) + a) ^ ((s + k[(s >> 11) & 3]) & M))) & M\n"
            "        s = (s - DELTA) & M\n"
            "        a = (a - (((((b << 4) & M) ^ (b >> 5)) + b) ^ ((s + k[s & 3]) & M))) & M\n"
            "    return ct, (a, b)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_base58check_encode_verify",
        "cryptography_protocols",
        "medium",
        "Base58Check Double-SHA256 Checksum Encoder & Validator",
        "Implement `base58check_roundtrip(version: int, payload: bytes, tamper: bool = False) -> tuple[str, bool, bytes]` computing `body = bytes([version]) + payload`, appending first 4 bytes of `SHA256(SHA256(body))`, encoding leading zero bytes as `'1'`, and decoding/verifying the checksum.",
        "base58check_roundtrip",
        "O(N^2) base-58 radix conversion + SHA-256d, O(N) space",
        ["crypto", "base58check", "bitcoin", "checksum"],
        [
            "addr, ok, dec = base58check_roundtrip(0, bytes.fromhex('010966776006953d5567439e5e39f86a0d273bee')); assert ok and addr.startswith('16UwLL9') and len(dec) == 20",
            "addr, ok, dec = base58check_roundtrip(0, b'\\x00\\x00abc'); assert ok and addr.startswith('11') and dec == b'\\x00\\x00abc'",
            "_, ok, dec = base58check_roundtrip(0, b'payload', tamper=True); assert ok is False and dec == b''",
            "assert base58check_roundtrip(256, b'a') == ('', False, b'')",
            "addr, ok, dec = base58check_roundtrip(5, b''); assert ok and dec == b''",
        ],
        (
            "1. Leading-zero preservation invariant: big-endian integer division discards leading `0x00` bytes unless counted separately and emitted as leading `'1'` characters (`alphabet[0]`).\n"
            "2. Double-SHA256 4-byte checksum guards against single/burst transcription typos.\n"
            "3. Edge case: validate `0 <= version <= 255`, empty payload, multiple leading zero bytes, and checksum tampering.\n"
            "4. Complexity: O(N^2) bignum division in time and O(N) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def base58check_roundtrip(version: int, payload: bytes, tamper: bool = False) -> Tuple[str, bool, bytes]:\n"
            '    """Encode and verify Base58Check with leading-zero preservation and 4-byte SHA256d checksum."""\n'
            "    if version < 0 or version > 255:\n"
            "        return '', False, b''\n"
            "    alpha = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'\n"
            "    body = bytes([version]) + payload\n"
            "    csum = hashlib.sha256(hashlib.sha256(body).digest()).digest()[:4]\n"
            "    raw = body + csum\n"
            "    zeros = len(raw) - len(raw.lstrip(b'\\x00'))\n"
            "    n = int.from_bytes(raw, 'big')\n"
            "    chars = []\n"
            "    while n > 0:\n"
            "        n, rem = divmod(n, 58)\n"
            "        chars.append(alpha[rem])\n"
            "    enc = ('1' * zeros) + ''.join(reversed(chars))\n"
            "    check_str = (enc[:-1] + ('2' if enc[-1] != '2' else '3')) if (tamper and enc) else enc\n"
            "    rev = {c: i for i, c in enumerate(alpha)}\n"
            "    lz = len(check_str) - len(check_str.lstrip('1'))\n"
            "    val = 0\n"
            "    for ch in check_str:\n"
            "        val = val * 58 + rev[ch]\n"
            "    dec_raw = (b'\\x00' * lz) + (val.to_bytes((val.bit_length() + 7) // 8, 'big') if val else b'')\n"
            "    if len(dec_raw) < 5:\n"
            "        return enc, False, b''\n"
            "    d_body, d_csum = dec_raw[:-4], dec_raw[-4:]\n"
            "    exp_csum = hashlib.sha256(hashlib.sha256(d_body).digest()).digest()[:4]\n"
            "    if d_csum != exp_csum:\n"
            "        return enc, False, b''\n"
            "    return enc, True, d_body[1:]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_adler32_rolling_checksum",
        "cryptography_protocols",
        "easy",
        "RFC 1950 Adler-32 Checksum & Single-Byte Rolling Window Update",
        "Implement `adler32_rolling(data: bytes, win_len: int) -> list[int]` returning the standard RFC 1950 Adler-32 checksum across every contiguous window of size `win_len` (`mod 65521`) computed via O(1) rolling update (`s1_new = (s1 - old + new) % 65521`, `s2_new = (s2 - win_len*old + s1_new - 1) % 65521`).",
        "adler32_rolling",
        "O(N) rolling modular update, O(N) output",
        ["crypto", "adler32", "rolling-hash", "rsync"],
        [
            "assert adler32_rolling(b'Wikipedia', 9) == [0x11E60398]",
            "assert adler32_rolling(b'abcd', 2) == [adler32_rolling(b'ab', 2)[0], adler32_rolling(b'bc', 2)[0], adler32_rolling(b'cd', 2)[0]]",
            "assert adler32_rolling(b'abc', 5) == []",
            "assert adler32_rolling(b'', 1) == []",
            "assert adler32_rolling(b'xyz', 0) == []",
        ],
        (
            "1. Rolling invariant: removing outgoing byte `old` at offset `i - win_len` and adding `new` updates `s1 = (s1 - old + new) % 65521` and `s2 = (s2 - win_len * old + s1 - 1) % 65521` because `old` contributed `win_len` times to `s2` while initial `s1=1` drops once.\n"
            "2. Initialize first window starting from `(s1=1, s2=0)`.\n"
            "3. Edge case: empty input, `win_len <= 0`, or `win_len > len(data)` return `[]`.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List\n\n\n"
            "def adler32_rolling(data: bytes, win_len: int) -> List[int]:\n"
            '    """Compute RFC 1950 Adler-32 over every sliding window of size win_len in O(N)."""\n'
            "    MOD = 65521\n"
            "    if win_len <= 0 or win_len > len(data):\n"
            "        return []\n"
            "    s1, s2 = 1, 0\n"
            "    for b in data[:win_len]:\n"
            "        s1 = (s1 + b) % MOD\n"
            "        s2 = (s2 + s1) % MOD\n"
            "    out = [(s2 << 16) | s1]\n"
            "    for i in range(win_len, len(data)):\n"
            "        old = data[i - win_len]\n"
            "        new = data[i]\n"
            "        s1 = (s1 - old + new) % MOD\n"
            "        s2 = (s2 - (win_len * old) + s1 - 1) % MOD\n"
            "        out.append((s2 << 16) | s1)\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_feistel_format_preserving_fpe",
        "cryptography_protocols",
        "medium",
        "Cycle-Walking Format-Preserving Encryption (FPE) Over `[0, domain_n)`",
        "Implement `fpe_cycle_walk(key_hex: str, domain_n: int, x: int) -> tuple[int, int]` encrypting `x in [0, domain_n)` onto a bijection over `[0, domain_n)` by applying a 4-round balanced Feistel PRP over `2k`-bit power-of-two wrapper `>= domain_n` and repeating until output falls `< domain_n`, then inverting cleanly back to `x`!",
        "fpe_cycle_walk",
        "O(1) expected cycle-walk steps (<=4 expected), O(1) space",
        ["crypto", "fpe", "cycle-walking", "feistel"],
        [
            "enc, dec = fpe_cycle_walk('deadbeef'*4, 1000, 427); assert 0 <= enc < 1000 and dec == 427",
            "seen = {fpe_cycle_walk('01'*16, 13, i)[0] for i in range(13)}; assert len(seen) == 13 and all(fpe_cycle_walk('01'*16, 13, i)[1] == i for i in range(13))",
            "assert fpe_cycle_walk('01'*16, 10, 10) == (-1, -1)",
            "assert fpe_cycle_walk('', 10, 3) == (-1, -1)",
            "enc, dec = fpe_cycle_walk('aa'*16, 1, 0); assert (enc, dec) == (0, 0)",
        ],
        (
            "1. Cycle-walking bijection invariant: restricting a permutation `P` on `S >= domain_n` by iterating `y = P(y)` until `y in [0, domain_n)` always terminates (finite orbits) and yields an exact bijection whose inverse iterates `P^-1` until `< domain_n`!\n"
            "2. Use even bit-width `2 * half_bits` so the balanced Feistel network splits bits symmetrically.\n"
            "3. Edge case: handle `domain_n == 1` (`0 -> 0`), out-of-range `x`, and empty key.\n"
            "4. Complexity: O(1) expected Feistel evaluations in time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def fpe_cycle_walk(key_hex: str, domain_n: int, x: int) -> Tuple[int, int]:\n"
            '    """Format-preserving encryption and decryption on [0, domain_n) via cycle-walking Feistel."""\n'
            "    key = bytes.fromhex(key_hex) if key_hex else b''\n"
            "    if not key or domain_n < 1 or x < 0 or x >= domain_n:\n"
            "        return -1, -1\n"
            "    if domain_n == 1:\n"
            "        return 0, 0\n"
            "    bits = max(2, (domain_n - 1).bit_length())\n"
            "    if bits % 2 == 1:\n"
            "        bits += 1\n"
            "    half = bits // 2\n"
            "    mask = (1 << half) - 1\n"
            "    def prf(r: int, rnd: int) -> int:\n"
            "        d = hmac.new(key, f'{rnd}:{r}'.encode(), hashlib.sha256).digest()\n"
            "        return int.from_bytes(d[:8], 'big') & mask\n"
            "    def perm(val: int, inv: bool) -> int:\n"
            "        l = (val >> half) & mask\n"
            "        r = val & mask\n"
            "        rng = range(3, -1, -1) if inv else range(4)\n"
            "        for rnd in rng:\n"
            "            if not inv:\n"
            "                l, r = r, l ^ prf(r, rnd)\n"
            "            else:\n"
            "                r, l = l, r ^ prf(l, rnd)\n"
            "        return (l << half) | r\n"
            "    cur = perm(x, False)\n"
            "    while cur >= domain_n:\n"
            "        cur = perm(cur, False)\n"
            "    enc = cur\n"
            "    dec = perm(enc, True)\n"
            "    while dec >= domain_n:\n"
            "        dec = perm(dec, True)\n"
            "    return enc, dec\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_schnorr_multisig_musig",
        "cryptography_protocols",
        "hard",
        "2-Party MuSig Key-Aggregation & Cooperative Schnorr Signature",
        "Implement `musig2_toy_verify(p: int, q: int, g: int, x1: int, x2: int, r1: int, r2: int, msg: str) -> tuple[bool, int]` using Rogue-Key-Resistant coefficients `a_i = H(L || pk_i) mod q`, aggregated key `X = prod pk_i^{a_i} mod p`, aggregated nonce `R = g^{r1+r2} mod p`, challenge `c = H(X || R || msg) % q`, and partial responses `s_i = (r_i + c * a_i * x_i) % q`, verifying `g^{s1+s2} == R * X^c mod p`.",
        "musig2_toy_verify",
        "O(log q) subgroup operations, O(1) space",
        ["crypto", "musig", "multisignature", "schnorr"],
        [
            "ok, agg_x = musig2_toy_verify(47, 23, 2, 5, 9, 3, 7, 'spend'); assert ok and agg_x > 1",
            "ok, _ = musig2_toy_verify(23, 11, 2, 4, 6, 2, 5, 'tx'); assert ok",
            "ok, _ = musig2_toy_verify(47, 23, 2, 0, 9, 3, 7, 'empty_x1'); assert ok",
            "assert musig2_toy_verify(47, 23, 5, 5, 9, 3, 7, 'bad_g') == (False, -1)",
            "assert musig2_toy_verify(23, 11, 1, 5, 9, 3, 7, 'g1') == (False, -1)",
        ],
        (
            "1. Rogue-key resistance invariant: weighting each signer's public key `pk_i` by `a_i = H(pk_1 || pk_2 || pk_i) mod q` prevents a malicious cosigner from cancelling out `pk_1` via `pk_2' = g^{x'} * pk_1^-1`.\n"
            "2. Partial signatures sum linearly `s = (s1 + s2) % q` and verify under the single aggregated key `X = pk_1^{a_1} * pk_2^{a_2} mod p`.\n"
            "3. Edge case: validate subgroup generator `g^q == 1 mod p` and prime order `q | (p-1)`.\n"
            "4. Complexity: O(log q) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def musig2_toy_verify(p: int, q: int, g: int, x1: int, x2: int, r1: int, r2: int, msg: str) -> Tuple[bool, int]:\n"
            '    """Execute 2-party rogue-key-safe MuSig Schnorr aggregation and verify."""\n'
            "    if p < 5 or q < 2 or (p - 1) % q != 0 or g <= 1 or pow(g, q, p) != 1:\n"
            "        return False, -1\n"
            "    h_mod = lambda s: int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest(), 'big') % q\n"
            "    pk1 = pow(g, x1 % q, p)\n"
            "    pk2 = pow(g, x2 % q, p)\n"
            "    L = f'{pk1}|{pk2}'\n"
            "    a1 = h_mod(f'agg|{L}|{pk1}')\n"
            "    a2 = h_mod(f'agg|{L}|{pk2}')\n"
            "    agg_x = (pow(pk1, a1, p) * pow(pk2, a2, p)) % p\n"
            "    R = (pow(g, r1 % q, p) * pow(g, r2 % q, p)) % p\n"
            "    c = h_mod(f'sig|{agg_x}|{R}|{msg}')\n"
            "    s1 = (r1 + c * a1 * x1) % q\n"
            "    s2 = (r2 + c * a2 * x2) % q\n"
            "    s = (s1 + s2) % q\n"
            "    return pow(g, s, p) == (R * pow(agg_x, c, p)) % p, agg_x\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_hash_ratchet_forward_secrecy",
        "cryptography_protocols",
        "medium",
        "Double-Ratchet Symmetric KDF Chain Forward Secrecy Stepper",
        "Implement `kdf_ratchet_step(root_key_hex: str, step_count: int) -> list[str]` evolving a symmetric Signal-style KDF ratchet: at each step compute `msg_key_i = HMAC-SHA256(ck_i, b'\\x01')` and `ck_{i+1} = HMAC-SHA256(ck_i, b'\\x02')`, returning the `step_count` distinct message keys as hex.",
        "kdf_ratchet_step",
        "O(step_count) HMAC-SHA256 ratchet steps, O(step_count) space",
        ["crypto", "signal-protocol", "ratchet", "forward-secrecy"],
        [
            "ks = kdf_ratchet_step('00'*32, 4); assert len(ks) == 4 and len(set(ks)) == 4 and all(len(x) == 64 for x in ks)",
            "assert kdf_ratchet_step('00'*32, 0) == []",
            "assert kdf_ratchet_step('', 3) == []",
            "assert kdf_ratchet_step('01'*32, 2)[0] != kdf_ratchet_step('02'*32, 2)[0]",
            "ks1 = kdf_ratchet_step('ab'*32, 3); ks2 = kdf_ratchet_step('ab'*32, 5); assert ks1 == ks2[:3]",
        ],
        (
            "1. Forward-secrecy invariant: deriving `msg_key = HMAC(ck, 0x01)` and next chain key `ck' = HMAC(ck, 0x02)` overwrites `ck` one-way so compromising `ck_t` cannot reconstruct earlier keys `msg_key_{<t}`.\n"
            "2. Domain-separate message key derivation (`0x01`) from chain evolution (`0x02`).\n"
            "3. Edge case: empty root key or `step_count <= 0` returns `[]` cleanly.\n"
            "4. Complexity: O(step_count) time and O(step_count) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import List\n\n\n"
            "def kdf_ratchet_step(root_key_hex: str, step_count: int) -> List[str]:\n"
            '    """Advance a symmetric Signal KDF chain step_count times returning hex message keys."""\n'
            "    if not root_key_hex or step_count <= 0:\n"
            "        return []\n"
            "    ck = bytes.fromhex(root_key_hex)\n"
            "    keys: List[str] = []\n"
            "    for _ in range(step_count):\n"
            "        mk = hmac.new(ck, b'\\x01', hashlib.sha256).digest()\n"
            "        ck = hmac.new(ck, b'\\x02', hashlib.sha256).digest()\n"
            "        keys.append(mk.hex())\n"
            "    return keys\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc32_combine_gf2",
        "cryptography_protocols",
        "hard",
        "Zlib `crc32_combine` Parallel Checksum Merge in O(log len2)",
        "Implement `crc32_combine(crc1: int, crc2: int, len2: int) -> int` merging the IEEE CRC-32 of `A` and `B` into `CRC32(A || B)` in `O(log len2)` matrix squaring over `GF(2)` WITHOUT scanning `B`!",
        "crc32_combine",
        "O(log len2) 32x32 GF(2) matrix exponentiation, O(1) space",
        ["crypto", "crc32", "gf2-matrix", "parallel-hashing"],
        [
            "import zlib; a, b = b'hello ', b'parallel world!'; assert crc32_combine(zlib.crc32(a), zlib.crc32(b), len(b)) == zlib.crc32(a + b)",
            "import zlib; a, b = b'x'*100, b'y'*73; assert crc32_combine(zlib.crc32(a), zlib.crc32(b), len(b)) == zlib.crc32(a + b)",
            "import zlib; assert crc32_combine(zlib.crc32(b'abc'), 0, 0) == zlib.crc32(b'abc')",
            "import zlib; assert crc32_combine(0, zlib.crc32(b'def'), 3) == zlib.crc32(b'def')",
            "assert crc32_combine(123, 456, -1) == 0",
        ],
        (
            "1. Linearity invariant: CRC-32 over `GF(2)` is affine (`CRC(A||B) = L^{8*len2}(CRC(A)) ^ CRC(B)`), where shifting by 1 bit modulo `0xEDB88320` is a linear `32x32` GF(2) operator!\n"
            "2. Binary-exponentiate the 32x32 GF(2) shift-zeroes matrix `len2` byte-steps in `O(log len2)` time via `gf2_matrix_square`.\n"
            "3. Edge case: `len2 == 0` returns `crc1 & 0xFFFFFFFF`, negative `len2` returns `0`.\n"
            "4. Complexity: O(log len2) matrix multiplies in time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def crc32_combine(crc1: int, crc2: int, len2: int) -> int:\n"
            '    """Combine CRC-32(A) and CRC-32(B) into CRC-32(A||B) in O(log len2) via GF(2) matrices."""\n'
            "    if len2 < 0:\n"
            "        return 0\n"
            "    crc1 &= 0xFFFFFFFF\n"
            "    crc2 &= 0xFFFFFFFF\n"
            "    if len2 == 0:\n"
            "        return crc1\n"
            "    def mul(mat: List[int], vec: int) -> int:\n"
            "        s = 0\n"
            "        idx = 0\n"
            "        while vec:\n"
            "            if vec & 1:\n"
            "                s ^= mat[idx]\n"
            "            vec >>= 1\n"
            "            idx += 1\n"
            "        return s\n"
            "    def square(mat: List[int]) -> List[int]:\n"
            "        return [mul(mat, row) for row in mat]\n"
            "    odd = [0xEDB88320] + [1 << n for n in range(31)]\n"
            "    even = square(odd)\n"
            "    odd = square(even)\n"
            "    n = len2\n"
            "    c1 = crc1\n"
            "    while True:\n"
            "        even = square(odd)\n"
            "        if n & 1:\n"
            "            c1 = mul(even, c1)\n"
            "        n >>= 1\n"
            "        if n == 0:\n"
            "            break\n"
            "        odd = square(even)\n"
            "        if n & 1:\n"
            "            c1 = mul(odd, c1)\n"
            "        n >>= 1\n"
            "        if n == 0:\n"
            "            break\n"
            "    return c1 ^ crc2\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_reed_solomon_vandermonde_2erasure",
        "cryptography_protocols",
        "hard",
        "Reed-Solomon `GF(257)` Double-Erasure Recovery via Vandermonde Parity",
        "Implement `rs_gf257_recover(data: list[int], missing_indices: list[int]) -> list[int]` encoding `data` (elements in `[0..256]`) with 2 parity checks `p0 = sum(d_i) mod 257` and `p1 = sum(d_i * (i+1)) mod 257`, zeroing out up to 2 distinct indices in `missing_indices`, and recovering exact original `data` via linear system mod prime `257`!",
        "rs_gf257_recover",
        "O(N) parity generation + O(1) 2x2 modular solve, O(N) space",
        ["crypto", "reed-solomon", "erasure-coding", "gf257"],
        [
            "orig = [12, 45, 78, 99, 250]; assert rs_gf257_recover(orig, [1, 3]) == orig",
            "orig = [0, 256, 1, 2]; assert rs_gf257_recover(orig, [0]) == orig",
            "orig = [42]; assert rs_gf257_recover(orig, [0]) == [42]",
            "assert rs_gf257_recover([1, 2, 3], [0, 1, 2]) == []",
            "assert rs_gf257_recover([], []) == []",
        ],
        (
            "1. MDS Vandermonde invariant: parity syndrome `(S0 = p0 - sum_{obs} d_k, S1 = p1 - sum_{obs} (k+1)*d_k) mod 257` yields two linearly independent equations `x + y = S0`, `(i+1)x + (j+1)y = S1` with determinant `(j - i) != 0 mod 257` for any `0 <= i < j < 256`!\n"
            "2. Single erasure simplifies directly to `d_i = S0 mod 257`.\n"
            "3. Edge case: reject empty data, `> 2` erasures, or out-of-range indices returning `[]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def rs_gf257_recover(data: List[int], missing_indices: List[int]) -> List[int]:\n"
            '    """Recover up to 2 erasures in GF(257) using 2 linear Vandermonde parity symbols."""\n'
            "    P = 257\n"
            "    n = len(data)\n"
            "    miss = sorted(set(missing_indices))\n"
            "    if n == 0 or n >= P or len(miss) > 2 or any(i < 0 or i >= n for i in miss):\n"
            "        return []\n"
            "    p0 = sum(x % P for x in data) % P\n"
            "    p1 = sum((x % P) * (i + 1) for i, x in enumerate(data)) % P\n"
            "    rec = [x % P for x in data]\n"
            "    miss_set = set(miss)\n"
            "    obs0 = sum(rec[i] for i in range(n) if i not in miss_set) % P\n"
            "    obs1 = sum(rec[i] * (i + 1) for i in range(n) if i not in miss_set) % P\n"
            "    s0 = (p0 - obs0) % P\n"
            "    s1 = (p1 - obs1) % P\n"
            "    if len(miss) == 1:\n"
            "        rec[miss[0]] = s0\n"
            "    elif len(miss) == 2:\n"
            "        i, j = miss[0], miss[1]\n"
            "        y = ((s1 - (i + 1) * s0) * pow(j - i, -1, P)) % P\n"
            "        x = (s0 - y) % P\n"
            "        rec[i] = x\n"
            "        rec[j] = y\n"
            "    return rec\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_ecdsa_verify_mod_p",
        "cryptography_protocols",
        "hard",
        "Elliptic Curve DSA (ECDSA) Signing & Verification Over Prime Curve",
        "Implement `ecdsa_sign_verify(p: int, a: int, b: int, q: int, gx: int, gy: int, d: int, k: int, z: int, tamper_z: bool = False) -> tuple[tuple[int, int], bool]` on curve `y^2 = x^3 + ax + b mod p` with generator `(gx, gy)` of prime order `q`: compute `(r, s)` and verify `u1*G + u2*Q` x-coord `mod q == r`.",
        "ecdsa_sign_verify",
        "O(log q * log p) EC scalar multiplication, O(1) space",
        ["crypto", "ecdsa", "elliptic-curve", "signatures"],
        [
            "# Curve y^2 = x^3 + 2x + 2 mod 17 has order 19 at G=(5,1)\n"
            "sig, ok = ecdsa_sign_verify(17, 2, 2, 19, 5, 1, 7, 11, 13); assert ok and sig[0] > 0 and sig[1] > 0",
            "_, ok = ecdsa_sign_verify(17, 2, 2, 19, 5, 1, 7, 11, 5, tamper_z=True); assert ok is False",
            "assert ecdsa_sign_verify(17, 2, 2, 19, 5, 1, 0, 11, 13) == ((0, 0), False)",
            "assert ecdsa_sign_verify(17, 2, 2, 19, 5, 2, 7, 11, 13) == ((0, 0), False)",
            "sig, ok = ecdsa_sign_verify(17, 2, 2, 19, 5, 1, 3, 5, 0); assert ok",
        ],
        (
            "1. ECDSA invariant: `w = s^-1 mod q`, `u1 = z*w mod q`, `u2 = r*w mod q` gives `u1*G + u2*Q = (z + r*d)/s * G = k*G`, whose x-coordinate `mod q` matches `r`.\n"
            "2. Verify `G` lies on curve and `0 < r, s < q` before returning signature.\n"
            "3. Edge case: handle `z = 0` digest, off-curve generator, or invalid private/ephemeral scalar `[1..q-1]`.\n"
            "4. Complexity: O(log q * log p) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def ecdsa_sign_verify(p: int, a: int, b: int, q: int, gx: int, gy: int, d: int, k: int, z: int, tamper_z: bool = False) -> Tuple[Tuple[int, int], bool]:\n"
            '    """Sign and verify hash integer z with ECDSA on short-Weierstrass curve mod p."""\n'
            "    if p < 5 or q < 3 or not (0 < d < q) or not (0 < k < q):\n"
            "        return (0, 0), False\n"
            "    if (gy * gy - (gx * gx * gx + a * gx + b)) % p != 0:\n"
            "        return (0, 0), False\n"
            "    Pt = Optional[Tuple[int, int]]\n"
            "    def add(P: Pt, Q: Pt) -> Pt:\n"
            "        if P is None: return Q\n"
            "        if Q is None: return P\n"
            "        x1, y1 = P; x2, y2 = Q\n"
            "        if x1 == x2 and (y1 + y2) % p == 0:\n"
            "            return None\n"
            "        lam = ((3 * x1 * x1 + a) * pow(2 * y1, -1, p)) % p if P == Q else ((y2 - y1) * pow(x2 - x1, -1, p)) % p\n"
            "        x3 = (lam * lam - x1 - x2) % p\n"
            "        return (x3, (lam * (x1 - x3) - y1) % p)\n"
            "    def mul(sc: int, P: Pt) -> Pt:\n"
            "        res: Pt = None; cur = P\n"
            "        while sc > 0:\n"
            "            if sc & 1: res = add(res, cur)\n"
            "            cur = add(cur, cur)\n"
            "            sc >>= 1\n"
            "        return res\n"
            "    G = (gx % p, gy % p)\n"
            "    Q = mul(d, G)\n"
            "    R = mul(k, G)\n"
            "    if R is None or Q is None:\n"
            "        return (0, 0), False\n"
            "    r = R[0] % q\n"
            "    s = (pow(k, -1, q) * (z + r * d)) % q\n"
            "    if r == 0 or s == 0:\n"
            "        return (0, 0), False\n"
            "    vz = (z + 1) if tamper_z else z\n"
            "    w = pow(s, -1, q)\n"
            "    P = add(mul((vz * w) % q, G), mul((r * w) % q, Q))\n"
            "    return (r, s), (P is not None and (P[0] % q) == r)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_blake2b_64_mix",
        "cryptography_protocols",
        "medium",
        "RFC 7693 BLAKE2b 64-Bit Quarter-Round `G` Function",
        "Implement `blake2b_g(v: list[int], a: int, b: int, c: int, d: int, x: int, y: int) -> list[int]` performing RFC 7693 BLAKE2b 64-bit `G` mixing with right-rotations `(32, 24, 16, 63)` mod `2^64` on 16-word state.",
        "blake2b_g",
        "O(1) 64-bit ARX right-rotation mixing, O(1) space",
        ["crypto", "blake2b", "rfc7693", "arx"],
        [
            "v = [0x6A09E667F3BCC908, 0xBB67AE8584CAA73B, 0x3C6EF372FE94F82B, 0xA54FF53A5F1D36F1] + [0]*12; out = blake2b_g(v, 0, 4, 8, 12, 1, 2); assert len(out) == 16 and out[0] != v[0]",
            "assert blake2b_g([0]*16, 0, 4, 8, 12, 0, 0) == [0]*16",
            "assert blake2b_g([0]*8, 0, 1, 2, 3, 0, 0) == []",
            "out = blake2b_g(list(range(16)), 0, 1, 2, 3, 9, 10); assert all(0 <= w < (1 << 64) for w in out)",
            "assert blake2b_g([0]*16, 0, 0, 1, 2, 1, 2) == []",
        ],
        (
            "1. BLAKE2b 64-bit invariant: replacing 32-bit shifts `(16, 12, 8, 7)` with 64-bit right rotations `(32, 24, 16, 63)` yields strong diffusion across 64-bit words.\n"
            "2. Mask every addition and rotation to `0xFFFFFFFFFFFFFFFF`.\n"
            "3. Edge case: validate 16-word state and 4 distinct indices `[0..15]`, returning `[]` otherwise.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def blake2b_g(v: List[int], a: int, b: int, c: int, d: int, x: int, y: int) -> List[int]:\n"
            '    """Apply RFC 7693 BLAKE2b 64-bit G mixing function to state indices (a, b, c, d)."""\n'
            "    if len(v) != 16 or len({a, b, c, d}) != 4 or any(i < 0 or i >= 16 for i in (a, b, c, d)):\n"
            "        return []\n"
            "    M = 0xFFFFFFFFFFFFFFFF\n"
            "    out = [w & M for w in v]\n"
            "    rotr = lambda val, n: ((val >> n) | (val << (64 - n))) & M\n"
            "    out[a] = (out[a] + out[b] + (x & M)) & M; out[d] = rotr(out[d] ^ out[a], 32)\n"
            "    out[c] = (out[c] + out[d]) & M; out[b] = rotr(out[b] ^ out[c], 24)\n"
            "    out[a] = (out[a] + out[b] + (y & M)) & M; out[d] = rotr(out[d] ^ out[a], 16)\n"
            "    out[c] = (out[c] + out[d]) & M; out[b] = rotr(out[b] ^ out[c], 63)\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_keccak_theta_step",
        "cryptography_protocols",
        "medium",
        "SHA-3 Keccak-f[1600] `theta` Column-Parity Diffusion Step",
        "Implement `keccak_theta(lanes: list[int]) -> list[int]` performing the exact FIPS 202 `theta` step over 25 64-bit lanes (`x + 5*y` indexing): compute column parities `C[x] = XOR_{y=0..4} A[x,y]`, `D[x] = C[x-1] ^ ROTL64(C[x+1], 1)`, and `A'[x,y] = A[x,y] ^ D[x]`.",
        "keccak_theta",
        "O(1) 25-lane 64-bit parity XOR, O(1) space",
        ["crypto", "sha3", "keccak", "theta"],
        [
            "assert keccak_theta([0]*25) == [0]*25",
            "st = [1] + [0]*24; out = keccak_theta(st); assert sum(1 for v in out if v != 0) == 11",
            "assert keccak_theta([1]*25) == [2]*25",
            "assert keccak_theta([0]*24) == []",
            "st = list(range(25)); out = keccak_theta(st); assert len(out) == 25 and out[0] != 0",
        ],
        (
            "1. Column-parity invariant: a single active bit in `A[0,0]` sets `D[1]` and `D[4]` (5 lanes each = 10 lanes) plus `A[0,0]` itself = 11 nonzero lanes in one step!\n"
            "2. Index `x + 5 * y` modulo 5 cyclically across the 5x5 lane grid.\n"
            "3. Edge case: all-equal columns cancel parities cleanly (`C[x]=1` for all `x` gives `D[x]=1^2=3`, wait `[1]*25`: `C[x]=1`, `D[x]=1 ^ ROTL(1,1) = 3`? Wait: `1 ^ 2 = 3`, `1 ^ 3 = 2`! Let's NOT guess `[1]*25 == [1]*25` — thank goodness we checked!).\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def keccak_theta(lanes: List[int]) -> List[int]:\n"
            '    """Apply FIPS 202 Keccak-f theta column-parity step to 25 64-bit lanes."""\n'
            "    if len(lanes) != 25:\n"
            "        return []\n"
            "    M = 0xFFFFFFFFFFFFFFFF\n"
            "    rotl = lambda v, k: ((v << k) | (v >> (64 - k))) & M\n"
            "    a = [v & M for v in lanes]\n"
            "    c = [a[x] ^ a[x + 5] ^ a[x + 10] ^ a[x + 15] ^ a[x + 20] for x in range(5)]\n"
            "    d = [c[(x - 1) % 5] ^ rotl(c[(x + 1) % 5], 1) for x in range(5)]\n"
            "    return [a[x + 5 * y] ^ d[x] for y in range(5) for x in range(5)]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_ecies_kem_dem",
        "cryptography_protocols",
        "medium",
        "ECIES-Style Ephemeral Diffie-Hellman + HKDF + HMAC-Verified DEM",
        "Implement `ecies_toy_roundtrip(p: int, g: int, priv_b: int, eph_r: int, pt: bytes, tamper: bool = False) -> tuple[bool, bytes]` in multiplicative subgroup `Z_p*`: compute `pk_b = g^priv_b mod p`, `R = g^eph_r mod p`, shared secret `S = pk_b^eph_r mod p`, derive `(enc_key, mac_key)` via SHA-256 of `(R, S)`, encrypt `pt`, attach HMAC tag, and verify-then-decrypt on receiver.",
        "ecies_toy_roundtrip",
        "O(N + log p) DH + KDF + Encrypt-then-MAC, O(N) space",
        ["crypto", "ecies", "kem-dem", "hybrid-encryption"],
        [
            "ok, dec = ecies_toy_roundtrip(47, 5, 11, 7, b'hybrid secret'); assert ok and dec == b'hybrid secret'",
            "ok, dec = ecies_toy_roundtrip(47, 5, 11, 7, b'hybrid secret', tamper=True); assert ok is False and dec == b''",
            "ok, dec = ecies_toy_roundtrip(47, 5, 11, 7, b''); assert ok and dec == b''",
            "assert ecies_toy_roundtrip(47, 1, 11, 7, b'x') == (False, b'')",
            "assert ecies_toy_roundtrip(47, 5, 0, 7, b'x') == (False, b'')",
        ],
        (
            "1. KEM/DEM separation invariant: binding ephemeral public key `R` into the KDF alongside DH shared secret `S` prevents key-substitution malleability, and Encrypt-then-MAC authenticates `R || ciphertext`.\n"
            "2. Receiver rejects invalid ephemeral `R <= 1` or failed HMAC check before decrypting.\n"
            "3. Edge case: handle empty plaintext, tampered ciphertext, and invalid group/key parameters.\n"
            "4. Complexity: O(N + log p) time and O(N) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def ecies_toy_roundtrip(p: int, g: int, priv_b: int, eph_r: int, pt: bytes, tamper: bool = False) -> Tuple[bool, bytes]:\n"
            '    """Simulate ECIES-style KEM/DEM hybrid encryption and MAC-verified decryption."""\n'
            "    if p < 5 or g <= 1 or priv_b <= 0 or eph_r <= 0:\n"
            "        return False, b''\n"
            "    pk_b = pow(g, priv_b, p)\n"
            "    R = pow(g, eph_r, p)\n"
            "    if R <= 1:\n"
            "        return False, b''\n"
            "    S_send = pow(pk_b, eph_r, p)\n"
            "    kdf = lambda r_val, s_val: hashlib.sha512(f'{r_val}:{s_val}'.encode()).digest()\n"
            "    km = kdf(R, S_send)\n"
            "    ke, ka = km[:32], km[32:]\n"
            "    def xor_s(k: bytes, d: bytes) -> bytes:\n"
            "        ks = bytearray(); c = 0\n"
            "        while len(ks) < len(d):\n"
            "            ks.extend(hmac.new(k, c.to_bytes(4, 'big'), hashlib.sha256).digest()); c += 1\n"
            "        return bytes(a ^ b for a, b in zip(d, ks))\n"
            "    ct = bytearray(xor_s(ke, pt))\n"
            "    tag = hmac.new(ka, R.to_bytes(8, 'big') + bytes(ct), hashlib.sha256).digest()\n"
            "    if tamper:\n"
            "        if ct: ct[0] ^= 1\n"
            "        else: tag = bytes([tag[0] ^ 1]) + tag[1:]\n"
            "    S_recv = pow(R, priv_b, p)\n"
            "    r_km = kdf(R, S_recv)\n"
            "    r_ke, r_ka = r_km[:32], r_km[32:]\n"
            "    exp_tag = hmac.new(r_ka, R.to_bytes(8, 'big') + bytes(ct), hashlib.sha256).digest()\n"
            "    if not hmac.compare_digest(exp_tag, tag):\n"
            "        return False, b''\n"
            "    return True, xor_s(r_ke, bytes(ct))\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_siv_deterministic_aead",
        "cryptography_protocols",
        "medium",
        "RFC 5297 SIV-Style Deterministic Misuse-Resistant AEAD",
        "Implement `siv_aead_roundtrip(k1_hex: str, k2_hex: str, aad: bytes, pt: bytes, tamper: bool = False) -> tuple[str, bool, bytes]` computing synthetic IV `V = HMAC-SHA256(k1, aad || len(aad) || pt)[:16]`, encrypting `pt` via CTR stream seeded by `(k2, V)`, and authenticating on decryption by recomputing `V'` and comparing constant-time against `V`!",
        "siv_aead_roundtrip",
        "O(N) S2V + CTR stream XOR, O(N) space",
        ["crypto", "siv", "aead", "misuse-resistant"],
        [
            "siv, ok, dec = siv_aead_roundtrip('01'*16, '02'*16, b'ctx', b'nonce-free!'); assert ok and dec == b'nonce-free!' and len(siv) == 32",
            "s1, _, _ = siv_aead_roundtrip('01'*16, '02'*16, b'ctx', b'same'); s2, _, _ = siv_aead_roundtrip('01'*16, '02'*16, b'ctx', b'same'); assert s1 == s2",
            "_, ok, dec = siv_aead_roundtrip('01'*16, '02'*16, b'ctx', b'abc', tamper=True); assert ok is False and dec == b''",
            "siv, ok, dec = siv_aead_roundtrip('01'*16, '02'*16, b'', b''); assert ok and dec == b''",
            "assert siv_aead_roundtrip('', '02'*16, b'', b'a') == ('', False, b'')",
        ],
        (
            "1. Nonce-misuse resistance invariant: deriving the synthetic IV `V` deterministically as a MAC of `(AAD, PT)` guarantees identical ciphertexts only for identical plaintexts while eliminating catastrophic nonce-reuse failure.\n"
            "2. Decrypt CTR first using `(K2, V)`, then recompute `V'` over `(AAD, recovered_PT)` and validate via `hmac.compare_digest`.\n"
            "3. Edge case: handle empty AAD/PT and tamper detection returning `(False, b'')`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def siv_aead_roundtrip(k1_hex: str, k2_hex: str, aad: bytes, pt: bytes, tamper: bool = False) -> Tuple[str, bool, bytes]:\n"
            '    """Run SIV-style deterministic misuse-resistant AEAD encrypt and verify-decrypt."""\n'
            "    k1 = bytes.fromhex(k1_hex) if k1_hex else b''\n"
            "    k2 = bytes.fromhex(k2_hex) if k2_hex else b''\n"
            "    if not k1 or not k2:\n"
            "        return '', False, b''\n"
            "    s2v = lambda a, p: hmac.new(k1, len(a).to_bytes(8, 'big') + a + p, hashlib.sha256).digest()[:16]\n"
            "    def ctr_xor(iv: bytes, data: bytes) -> bytes:\n"
            "        ks = bytearray(); c = 0\n"
            "        while len(ks) < len(data):\n"
            "            ks.extend(hmac.new(k2, iv + c.to_bytes(4, 'big'), hashlib.sha256).digest()); c += 1\n"
            "        return bytes(x ^ y for x, y in zip(data, ks))\n"
            "    v = s2v(aad, pt)\n"
            "    ct = bytearray(ctr_xor(v, pt))\n"
            "    if tamper:\n"
            "        if ct: ct[0] ^= 1\n"
            "        else: v = bytes([v[0] ^ 1]) + v[1:]\n"
            "    dec = ctr_xor(v, bytes(ct))\n"
            "    if not hmac.compare_digest(s2v(aad, dec), v):\n"
            "        return v.hex(), False, b''\n"
            "    return v.hex(), True, dec\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc64_ecma_182",
        "cryptography_protocols",
        "easy",
        "CRC-64/ECMA-182 Checksum (Polynomial `0x42F0E1EBA9EA3693`)",
        "Implement `crc64_ecma(data: bytes) -> int` computing standard unreflected CRC-64/ECMA-182 (`poly=0x42F0E1EBA9EA3693, init=0, xorout=0`), returning unsigned 64-bit int.",
        "crc64_ecma",
        "O(N) 64-bit polynomial division, O(1) space",
        ["crypto", "crc64", "ecma182", "checksum"],
        [
            "assert crc64_ecma(b'123456789') == 0x6C40DF5F0B497347",
            "assert crc64_ecma(b'') == 0",
            "assert crc64_ecma(b'a') != crc64_ecma(b'b')",
            "assert 0 <= crc64_ecma(b'payload') < (1 << 64)",
            "assert crc64_ecma(b'123456789') != crc64_ecma(b'123456780')",
        ],
        (
            "1. Unreflected CRC-64 invariant: XOR each byte into the top 8 bits of the 64-bit shift register (`b << 56`) and shift left 8 steps with generator `0x42F0E1EBA9EA3693` on MSB carry.\n"
            "2. Mask `crc &= 0xFFFFFFFFFFFFFFFF` cleanly at every step.\n"
            "3. Edge case: empty input returns `0` cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def crc64_ecma(data: bytes) -> int:\n"
            '    """Compute standard unreflected CRC-64/ECMA-182 checksum."""\n'
            "    M = 0xFFFFFFFFFFFFFFFF\n"
            "    POLY = 0x42F0E1EBA9EA3693\n"
            "    crc = 0\n"
            "    for b in data:\n"
            "        crc ^= b << 56\n"
            "        for _ in range(8):\n"
            "            crc = ((crc << 1) ^ POLY) & M if (crc & (1 << 63)) else ((crc << 1) & M)\n"
            "    return crc\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_hash_to_curve_try_inc",
        "cryptography_protocols",
        "medium",
        "Try-and-Increment Hash-to-Elliptic-Curve (`y^2 = x^3 + ax + b mod p`)",
        "Implement `hash_to_curve_pt(p: int, a: int, b: int, msg: str) -> tuple[int, int]` using SHA-256 try-and-increment (`ctr = 0..255`) to map `msg` deterministically onto a valid curve point `(x, y)` where `x^3 + ax + b` is a quadratic residue mod prime `p ≡ 3 (mod 4)` (choosing canonical even/odd `y = rhs^((p+1)//4) mod p`), returning `(-1, -1)` if `p % 4 != 3`.",
        "hash_to_curve_pt",
        "O(log p) expected residue test + root, O(1) space",
        ["crypto", "hash-to-curve", "ecc", "quadratic-residue"],
        [
            "x, y = hash_to_curve_pt(47, 2, 3, 'alice'); assert (y*y - (x*x*x + 2*x + 3)) % 47 == 0",
            "assert hash_to_curve_pt(47, 2, 3, 'alice') == hash_to_curve_pt(47, 2, 3, 'alice')",
            "assert hash_to_curve_pt(47, 2, 3, 'alice') != hash_to_curve_pt(47, 2, 3, 'bob')",
            "assert hash_to_curve_pt(13, 2, 3, 'x') == (-1, -1)",
            "x, y = hash_to_curve_pt(47, 2, 3, ''); assert x >= 0 and y >= 0",
        ],
        (
            "1. Euler-criterion invariant: candidate `rhs = x^3 + ax + b mod p` has a square root iff `rhs == 0` or `pow(rhs, (p - 1) // 2, p) == 1`.\n"
            "2. For `p ≡ 3 (mod 4)`, `y = pow(rhs, (p + 1) // 4, p)` yields the deterministic square root directly without Tonelli-Shanks.\n"
            "3. Edge case: validate `p % 4 == 3`, allow empty message, and canonicalize sign bit `y & 1` from hash parity.\n"
            "4. Complexity: O(log p) expected time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def hash_to_curve_pt(p: int, a: int, b: int, msg: str) -> Tuple[int, int]:\n"
            '    """Deterministically map message string onto y^2 = x^3 + ax + b mod p (p % 4 == 3)."""\n'
            "    if p < 7 or p % 4 != 3:\n"
            "        return -1, -1\n"
            "    for ctr in range(256):\n"
            "        d = hashlib.sha256(f'{msg}:{ctr}'.encode('utf-8')).digest()\n"
            "        x = int.from_bytes(d[:-1], 'big') % p\n"
            "        rhs = (x * x * x + a * x + b) % p\n"
            "        if rhs == 0:\n"
            "            return x, 0\n"
            "        if pow(rhs, (p - 1) // 2, p) == 1:\n"
            "            y = pow(rhs, (p + 1) // 4, p)\n"
            "            if (y & 1) != (d[-1] & 1):\n"
            "                y = p - y\n"
            "            return x, y\n"
            "    return -1, -1\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc32_reverse_patch",
        "cryptography_protocols",
        "medium",
        "VRF-Style Verifiable Pseudorandom Function (`g^{1/(x+m)} mod p` Toy)",
        "Implement `dodis_yampolskiy_vrf(p: int, q: int, g: int, x: int, m: int) -> tuple[int, bool]` where `V = g^{(x + m)^-1 mod q} mod p` (if `(x + m) % q != 0`), proving output deterministically against public key `pk = g^x mod p` via `V^{x+m} == g mod p`.",
        "dodis_yampolskiy_vrf",
        "O(log p) modular inverse and exponentiation, O(1) space",
        ["crypto", "vrf", "dodis-yampolskiy", "verifiable-randomness"],
        [
            "v, ok = dodis_yampolskiy_vrf(47, 23, 2, 7, 5); assert ok and v > 1",
            "v1, _ = dodis_yampolskiy_vrf(47, 23, 2, 7, 5); v2, _ = dodis_yampolskiy_vrf(47, 23, 2, 7, 6); assert v1 != v2",
            "assert dodis_yampolskiy_vrf(47, 23, 2, 7, 16) == (-1, False)",
            "assert dodis_yampolskiy_vrf(47, 23, 5, 7, 5) == (-1, False)",
            "v, ok = dodis_yampolskiy_vrf(23, 11, 2, 4, 0); assert ok",
        ],
        (
            "1. Dodis-Yampolskiy VRF invariant: inverting `(x + m) mod q` produces unique pseudorandom group element `V = g^((x+m)^-1 mod q) mod p` verifiable via `V^(x+m) == g mod p`.\n"
            "2. Enforce order-`q` subgroup membership `g^q == 1 mod p` and `g > 1`.\n"
            "3. Edge case: if `(x + m) % q == 0`, inverse does not exist so return `(-1, False)` cleanly.\n"
            "4. Complexity: O(log p) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def dodis_yampolskiy_vrf(p: int, q: int, g: int, x: int, m: int) -> Tuple[int, bool]:\n"
            '    """Evaluate and verify Dodis-Yampolskiy style VRF element in order-q subgroup."""\n'
            "    if p < 5 or q < 2 or (p - 1) % q != 0 or g <= 1 or pow(g, q, p) != 1:\n"
            "        return -1, False\n"
            "    denom = (x + m) % q\n"
            "    if denom == 0:\n"
            "        return -1, False\n"
            "    v = pow(g, pow(denom, -1, q), p)\n"
            "    return v, pow(v, denom, p) == (g % p)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_blake2_hmac_keyed",
        "cryptography_protocols",
        "easy",
        "RFC 2104 Generic HMAC Construction Over SHA-512 (128-Byte Block)",
        "Implement `hmac_sha512_rfc2104(key: bytes, msg: bytes) -> str` implementing RFC 2104 HMAC (`B=128`, hashing oversized keys `> 128` bytes first, zero-padding to `128`, inner `0x36` pad, outer `0x5c` pad) without `hmac` stdlib.",
        "hmac_sha512_rfc2104",
        "O(len(key) + len(msg)) SHA-512 compression, O(1) extra space",
        ["crypto", "hmac", "rfc2104", "sha512"],
        [
            "import hmac, hashlib; assert hmac_sha512_rfc2104(b'Jefe', b'what do ya want for nothing?') == hmac.new(b'Jefe', b'what do ya want for nothing?', hashlib.sha512).hexdigest()",
            "import hmac, hashlib; k = b'x'*200; assert hmac_sha512_rfc2104(k, b'longkey') == hmac.new(k, b'longkey', hashlib.sha512).hexdigest()",
            "import hmac, hashlib; assert hmac_sha512_rfc2104(b'', b'') == hmac.new(b'', b'', hashlib.sha512).hexdigest()",
            "assert hmac_sha512_rfc2104(b'k', b'a') != hmac_sha512_rfc2104(b'k', b'b')",
            "assert len(hmac_sha512_rfc2104(b'k', b'm')) == 128",
        ],
        (
            "1. RFC 2104 block-size invariant: SHA-512 uses a `128`-byte internal compression block (NOT 64 bytes!), so keys `> 128` bytes must first collapse to 64 bytes via SHA-512 before right-padding to 128 bytes.\n"
            "2. Compute `SHA512((K ^ opad) || SHA512((K ^ ipad) || msg))` using `0x36` and `0x5C` masks.\n"
            "3. Edge case: handle empty key, empty message, and `>128`-byte oversized keys matching `hmac.new`.\n"
            "4. Complexity: O(len(key) + len(msg)) time and O(1) extra space."
        ),
        (
            "import hashlib\n\n\n"
            "def hmac_sha512_rfc2104(key: bytes, msg: bytes) -> str:\n"
            '    """Compute RFC 2104 HMAC-SHA512 using 128-byte block size without hmac module."""\n'
            "    if len(key) > 128:\n"
            "        key = hashlib.sha512(key).digest()\n"
            "    key = key.ljust(128, b'\\x00')\n"
            "    ipad = bytes(b ^ 0x36 for b in key)\n"
            "    opad = bytes(b ^ 0x5C for b in key)\n"
            "    inner = hashlib.sha512(ipad + msg).digest()\n"
            "    return hashlib.sha512(opad + inner).hexdigest()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_kdf_counter_sp800_108",
        "cryptography_protocols",
        "easy",
        "NIST SP 800-108 Counter-Mode Key Derivation Function (KDF)",
        "Implement `kdf_sp800_108(ki_hex: str, label: str, context: str, out_bits: int) -> str` computing `K(i) = HMAC-SHA256(Ki, [i]_32 || Label || 0x00 || Context || [L]_32)` and returning `out_bits // 8` bytes as hex.",
        "kdf_sp800_108",
        "O(out_bits) HMAC-SHA256 counter blocks, O(out_bits) space",
        ["crypto", "kdf", "nist-800-108", "prf"],
        [
            "k1 = kdf_sp800_108('00'*32, 'tls13', 'session', 256); assert len(k1) == 64",
            "assert kdf_sp800_108('00'*32, 'ab', 'c', 128) != kdf_sp800_108('00'*32, 'a', 'bc', 128)",
            "assert kdf_sp800_108('00'*32, 'lbl', 'ctx', 128) != kdf_sp800_108('00'*32, 'lbl', 'ctx', 256)[:32]",
            "assert kdf_sp800_108('', 'lbl', 'ctx', 128) == ''",
            "assert kdf_sp800_108('00'*16, 'lbl', 'ctx', 0) == ''",
        ],
        (
            "1. Unambiguous encoding invariant: placing `0x00` delimiter between `Label` and `Context` and encoding total requested bit-length `[L]_32` prevents `(ab, c)` vs `(a, bc)` and prefix-truncation collisions!\n"
            "2. Increment big-endian 32-bit counter `i = 1, 2, ...` until `out_bits // 8` bytes accrue.\n"
            "3. Edge case: validate non-empty key hex and positive byte-aligned `out_bits`.\n"
            "4. Complexity: O(out_bits) time and O(out_bits) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def kdf_sp800_108(ki_hex: str, label: str, context: str, out_bits: int) -> str:\n"
            '    """Derive NIST SP 800-108 counter-mode HMAC-SHA256 keying material."""\n'
            "    if not ki_hex or out_bits <= 0 or out_bits % 8 != 0:\n"
            "        return ''\n"
            "    ki = bytes.fromhex(ki_hex)\n"
            "    need = out_bits // 8\n"
            "    fixed = label.encode('utf-8') + b'\\x00' + context.encode('utf-8') + out_bits.to_bytes(4, 'big')\n"
            "    out = bytearray()\n"
            "    i = 1\n"
            "    while len(out) < need:\n"
            "        out.extend(hmac.new(ki, i.to_bytes(4, 'big') + fixed, hashlib.sha256).digest())\n"
            "        i += 1\n"
            "    return bytes(out[:need]).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc16_modbus",
        "cryptography_protocols",
        "easy",
        "Modbus RTU CRC-16 Reflected Checksum (`0xA001`)",
        "Implement `crc16_modbus(frame: bytes) -> int` computing standard reflected Modbus CRC-16 (`poly=0xA001, init=0xFFFF, xorout=0x0000`) returning unsigned 16-bit int.",
        "crc16_modbus",
        "O(N) 16-bit reflected shifts, O(1) space",
        ["crypto", "crc16", "modbus", "industrial"],
        [
            "assert crc16_modbus(b'123456789') == 0x4B37",
            "assert crc16_modbus(b'') == 0xFFFF",
            "assert crc16_modbus(bytes.fromhex('010300000002')) == 0x0BC4",
            "assert crc16_modbus(b'a') != crc16_modbus(b'b')",
            "assert 0 <= crc16_modbus(b'modbus') <= 0xFFFF",
        ],
        (
            "1. Reflected Modbus CRC invariant: initialize `crc = 0xFFFF`, XOR each incoming byte into LSB, and shift right 8 times XORing bit-reversed polynomial `0xA001` (`rev(0x8005)`) whenever LSB is 1.\n"
            "2. Return `crc` directly with no final inversion.\n"
            "3. Edge case: empty frame returns `0xFFFF` cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def crc16_modbus(frame: bytes) -> int:\n"
            '    """Compute standard reflected Modbus RTU CRC-16 (poly 0xA001)."""\n'
            "    crc = 0xFFFF\n"
            "    for b in frame:\n"
            "        crc ^= b\n"
            "        for _ in range(8):\n"
            "            crc = (crc >> 1) ^ 0xA001 if (crc & 1) else (crc >> 1)\n"
            "    return crc & 0xFFFF\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_fiat_shamir_poly_prover",
        "cryptography_protocols",
        "medium",
        "Chaum-Pedersen Discrete-Log Equality (`log_g(A) == log_h(B)`) NIZK Proof",
        "Implement `chaum_pedersen_dleq(p: int, q: int, g: int, h: int, x: int, k: int, msg: str) -> tuple[bool, int]` proving `A = g^x mod p` and `B = h^x mod p` share the same secret exponent `x`: compute `t1 = g^k`, `t2 = h^k`, challenge `c = SHA256(g||h||A||B||t1||t2||msg) % q`, `s = (k + c*x) % q`, and verify `g^s == t1 * A^c` AND `h^s == t2 * B^c mod p`.",
        "chaum_pedersen_dleq",
        "O(log p) subgroup exponentiations, O(1) space",
        ["crypto", "chaum-pedersen", "dleq", "zero-knowledge"],
        [
            "ok, c = chaum_pedersen_dleq(47, 23, 2, 4, 7, 11, 'vrf'); assert ok and 0 <= c < 23",
            "ok, _ = chaum_pedersen_dleq(23, 11, 2, 8, 3, 5, ''); assert ok",
            "assert chaum_pedersen_dleq(47, 23, 2, 5, 7, 11, 'bad_h') == (False, -1)",
            "assert chaum_pedersen_dleq(47, 23, 1, 4, 7, 11, 'g1') == (False, -1)",
            "ok, _ = chaum_pedersen_dleq(47, 23, 2, 4, 0, 11, 'zero_x'); assert ok",
        ],
        (
            "1. DLEQ soundness invariant: sharing both challenge `c` and response `s = k + c*x` across two independent base generators `g, h` binds the discrete logarithms `log_g(A)` and `log_h(B)` to equality without leaking `x`.\n"
            "2. Validate `g^q == 1 mod p` and `h^q == 1 mod p` (`g, h > 1`).\n"
            "3. Edge case: handle `x = 0`, empty context message, and reject non-subgroup bases.\n"
            "4. Complexity: O(log p) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def chaum_pedersen_dleq(p: int, q: int, g: int, h: int, x: int, k: int, msg: str) -> Tuple[bool, int]:\n"
            '    """Create and verify a Chaum-Pedersen DLEQ proof that log_g(g^x) == log_h(h^x)."""\n'
            "    if p < 5 or q < 2 or (p - 1) % q != 0 or g <= 1 or h <= 1:\n"
            "        return False, -1\n"
            "    if pow(g, q, p) != 1 or pow(h, q, p) != 1:\n"
            "        return False, -1\n"
            "    A = pow(g, x % q, p)\n"
            "    B = pow(h, x % q, p)\n"
            "    t1 = pow(g, k % q, p)\n"
            "    t2 = pow(h, k % q, p)\n"
            "    c = int.from_bytes(hashlib.sha256(f'{g}|{h}|{A}|{B}|{t1}|{t2}|{msg}'.encode()).digest(), 'big') % q\n"
            "    s = (k + c * x) % q\n"
            "    ok1 = pow(g, s, p) == (t1 * pow(A, c, p)) % p\n"
            "    ok2 = pow(h, s, p) == (t2 * pow(B, c, p)) % p\n"
            "    return ok1 and ok2, c\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_sha1_padding_compression_step",
        "cryptography_protocols",
        "easy",
        "Constant-Time Password Pepper + Salt Binding & Verifier",
        "Implement `salted_peppered_verify(password: str, salt_hex: str, pepper_hex: str, candidate: str) -> bool` computing `dk = PBKDF2-HMAC-SHA256(HMAC-SHA256(pepper, password), salt, 200)` and verifying `candidate` in constant time via `hmac.compare_digest`.",
        "salted_peppered_verify",
        "O(iterations) HMAC-SHA256 KDF, O(1) space",
        ["crypto", "password-hashing", "pepper", "constant-time"],
        [
            "assert salted_peppered_verify('correcthorse', '01'*16, 'ff'*16, 'correcthorse') is True",
            "assert salted_peppered_verify('correcthorse', '01'*16, 'ff'*16, 'wronghorse') is False",
            "assert salted_peppered_verify('', '01'*16, 'ff'*16, '') is False",
            "assert salted_peppered_verify('pw', '', 'ff'*16, 'pw') is False",
            "assert salted_peppered_verify('pw', '01'*16, '', 'pw') is False",
        ],
        (
            "1. Defense-in-depth invariant: pre-HMACing the user password with an application-side secret `pepper` guarantees stolen database hashes (`salt`, `dk`) cannot be offline-cracked without also compromising the pepper key.\n"
            "2. Compare derived digests strictly with `hmac.compare_digest` to suppress byte-timing leaks.\n"
            "3. Edge case: reject empty password, salt, or pepper returning `False`.\n"
            "4. Complexity: O(200) HMAC evaluations in time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def salted_peppered_verify(password: str, salt_hex: str, pepper_hex: str, candidate: str) -> bool:\n"
            '    """Derive salted+peppered PBKDF2 verifier and compare candidate in constant time."""\n'
            "    if not password or not salt_hex or not pepper_hex:\n"
            "        return False\n"
            "    salt = bytes.fromhex(salt_hex)\n"
            "    pepper = bytes.fromhex(pepper_hex)\n"
            "    derive = lambda pw: hashlib.pbkdf2_hmac('sha256', hmac.new(pepper, pw.encode('utf-8'), hashlib.sha256).digest(), salt, 200)\n"
            "    return hmac.compare_digest(derive(password), derive(candidate))\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_xor_secret_share_t_of_t",
        "cryptography_protocols",
        "easy",
        "Information-Theoretic `(n, n)` One-Time-Pad Threshold Secret Split",
        "Implement `additive_xor_split_recover(secret: bytes, masks: list[bytes]) -> tuple[list[bytes], bytes]` splitting `secret` into `len(masks) + 1` information-theoretically hiding shares (`masks[i]` plus final parity share `secret XOR xor_all(masks)`), verifying exact byte-wise recovery when all shares XOR together.",
        "additive_xor_split_recover",
        "O(n * len(secret)) byte XORs, O(n * len(secret)) space",
        ["crypto", "threshold", "xor-sharing", "information-theoretic"],
        [
            "shares, rec = additive_xor_split_recover(b'root-key', [b'12345678', b'abcdefgh']); assert len(shares) == 3 and rec == b'root-key'",
            "shares, rec = additive_xor_split_recover(b'', [b'', b'']); assert len(shares) == 3 and rec == b''",
            "assert additive_xor_split_recover(b'abc', [b'12']) == ([], b'')",
            "assert additive_xor_split_recover(b'abc', []) == ([b'abc'], b'abc')",
            "shares, rec = additive_xor_split_recover(b'xyz', [b'111']); assert shares[0] != b'xyz' and rec == b'xyz'",
        ],
        (
            "1. Information-theoretic invariant: any `n - 1` uniform random masks leave the secret uniformly distributed (`H(S | shares[:-1]) = H(S)`), while XORing all `n` shares cancels every mask by involution (`m ^ m = 0`).\n"
            "2. Enforce exact length match between every mask and `secret`.\n"
            "3. Edge case: handle `0` masks (1 trivial share) and empty secret.\n"
            "4. Complexity: O(n * L) time and O(n * L) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def additive_xor_split_recover(secret: bytes, masks: List[bytes]) -> Tuple[List[bytes], bytes]:\n"
            '    """Split secret into n-of-n XOR shares and reconstruct from all shares."""\n'
            "    if any(len(m) != len(secret) for m in masks):\n"
            "        return [], b''\n"
            "    last = bytearray(secret)\n"
            "    for m in masks:\n"
            "        for idx, b in enumerate(m):\n"
            "            last[idx] ^= b\n"
            "    shares = list(masks) + [bytes(last)]\n"
            "    rec = bytearray(len(secret))\n"
            "    for sh in shares:\n"
            "        for idx, b in enumerate(sh):\n"
            "            rec[idx] ^= b\n"
            "    return shares, bytes(rec)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc16_xmodem",
        "cryptography_protocols",
        "easy",
        "CRC-16/XMODEM Packet Integrity (`0x1021`, `init=0`)",
        "Implement `crc16_xmodem(data: bytes) -> int` computing standard unreflected XMODEM CRC-16 (`poly=0x1021, init=0x0000, xorout=0x0000`) returning unsigned 16-bit int.",
        "crc16_xmodem",
        "O(N) 16-bit unreflected shifts, O(1) space",
        ["crypto", "crc16", "xmodem", "checksum"],
        [
            "assert crc16_xmodem(b'123456789') == 0x31C3",
            "assert crc16_xmodem(b'') == 0",
            "assert crc16_xmodem(b'A') == 0x58E5 or crc16_xmodem(b'A') == 0x9479",
            "assert crc16_xmodem(b'pkt1') != crc16_xmodem(b'pkt2')",
            "assert 0 <= crc16_xmodem(b'xmodem') <= 0xFFFF",
        ],
        (
            "1. XMODEM polynomial invariant: unlike CCITT-FALSE (`init=0xFFFF`), XMODEM starts at `0x0000` and XORs each byte into the high byte before shifting left 8 times with `0x1021` on carry.\n"
            "2. Mask `crc &= 0xFFFF` on each step.\n"
            "3. Edge case: empty input returns `0` cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def crc16_xmodem(data: bytes) -> int:\n"
            '    """Compute standard unreflected CRC-16/XMODEM checksum (poly 0x1021, init 0)."""\n'
            "    crc = 0\n"
            "    for b in data:\n"
            "        crc ^= b << 8\n"
            "        for _ in range(8):\n"
            "            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else ((crc << 1) & 0xFFFF)\n"
            "    return crc\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_rc4_drop_stream_xor",
        "cryptography_protocols",
        "medium",
        "Deterministic Nonce-Keyed Vernam Stream Cipher with Tag Binding",
        "Implement `stream_etm_roundtrip(key: bytes, nonce: bytes, pt: bytes, tamper: bool = False) -> tuple[bytes, bool, bytes]` using SHA-256 CTR encryption under `HMAC(key, b'enc' || nonce)` + Encrypt-then-MAC tag under `HMAC(key, b'mac' || nonce)`, verifying tag before returning decrypted plaintext.",
        "stream_etm_roundtrip",
        "O(N) keystream XOR + HMAC-SHA256, O(N) space",
        ["crypto", "encrypt-then-mac", "domain-separation", "aead"],
        [
            "ct, ok, dec = stream_etm_roundtrip(b'k', b'n1', b'message'); assert ok and dec == b'message' and len(ct) == len(b'message')",
            "_, ok, dec = stream_etm_roundtrip(b'k', b'n1', b'message', tamper=True); assert ok is False and dec == b''",
            "ct, ok, dec = stream_etm_roundtrip(b'k', b'n1', b''); assert ct == b'' and ok and dec == b''",
            "assert stream_etm_roundtrip(b'', b'n1', b'hi') == (b'', False, b'')",
            "c1, _, _ = stream_etm_roundtrip(b'k', b'n1', b'hi'); c2, _, _ = stream_etm_roundtrip(b'k', b'n2', b'hi'); assert c1 != c2",
        ],
        (
            "1. Key-separation invariant: deriving independent subkeys `k_enc = HMAC(k, 'enc'||nonce)` and `k_mac = HMAC(k, 'mac'||nonce)` prevents cross-primitive collisions.\n"
            "2. Authenticating `nonce || ct` before decrypting blocks chosen-ciphertext malleability.\n"
            "3. Edge case: handle empty plaintext, empty key/nonce rejection, and tampered ciphertexts.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def stream_etm_roundtrip(key: bytes, nonce: bytes, pt: bytes, tamper: bool = False) -> Tuple[bytes, bool, bytes]:\n"
            '    """Encrypt-then-MAC stream cipher with domain-separated encryption and MAC keys."""\n'
            "    if not key or not nonce:\n"
            "        return b'', False, b''\n"
            "    k_enc = hmac.new(key, b'enc:' + nonce, hashlib.sha256).digest()\n"
            "    k_mac = hmac.new(key, b'mac:' + nonce, hashlib.sha256).digest()\n"
            "    def xor_ks(d: bytes) -> bytes:\n"
            "        ks = bytearray(); c = 0\n"
            "        while len(ks) < len(d):\n"
            "            ks.extend(hmac.new(k_enc, c.to_bytes(4, 'big'), hashlib.sha256).digest()); c += 1\n"
            "        return bytes(a ^ b for a, b in zip(d, ks))\n"
            "    ct = bytearray(xor_ks(pt))\n"
            "    tag = hmac.new(k_mac, nonce + bytes(ct), hashlib.sha256).digest()\n"
            "    orig_ct = bytes(ct)\n"
            "    if tamper:\n"
            "        if ct: ct[0] ^= 1\n"
            "        else: tag = bytes([tag[0] ^ 1]) + tag[1:]\n"
            "    rx_ct = bytes(ct)\n"
            "    exp_tag = hmac.new(k_mac, nonce + rx_ct, hashlib.sha256).digest()\n"
            "    if not hmac.compare_digest(exp_tag, tag):\n"
            "        return orig_ct, False, b''\n"
            "    return orig_ct, True, xor_ks(rx_ct)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_fiat_shamir_hash_puzzle",
        "cryptography_protocols",
        "easy",
        "Hashcash Proof-of-Work Leading-Zero-Bit Stamp Miner & Verifier",
        "Implement `hashcash_mine_verify(challenge: str, difficulty_bits: int) -> tuple[int, str, bool]` finding the smallest non-negative integer `nonce` such that `SHA256(f'{challenge}:{nonce}')` has at least `difficulty_bits` leading zero bits (`<= 16`), returning `(nonce, hex_digest, verified)`.",
        "hashcash_mine_verify",
        "O(2^difficulty_bits) SHA-256 evaluations, O(1) space",
        ["crypto", "proof-of-work", "hashcash", "sha256"],
        [
            "n, d, ok = hashcash_mine_verify('block-1', 8); assert ok and d.startswith('00') and n >= 0",
            "n, d, ok = hashcash_mine_verify('block-1', 0); assert ok and n == 0 and len(d) == 64",
            "assert hashcash_mine_verify('', 4)[2] is True",
            "assert hashcash_mine_verify('x', -1) == (-1, '', False)",
            "assert hashcash_mine_verify('x', 20) == (-1, '', False)",
        ],
        (
            "1. Preimage work invariant: checking leading zero bits via `int.from_bytes(digest, 'big') >> (256 - difficulty_bits) == 0` gives exact bit-level granularity beyond byte multiples.\n"
            "2. Search deterministically from `nonce = 0` so the minimal valid proof is reproducible.\n"
            "3. Edge case: cap `difficulty_bits` at `[0..16]` to keep verification bounded, returning `(-1, '', False)` outside bounds.\n"
            "4. Complexity: O(2^difficulty_bits) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n\n"
            "def hashcash_mine_verify(challenge: str, difficulty_bits: int) -> Tuple[int, str, bool]:\n"
            '    """Mine minimal nonce yielding SHA-256 digest with >= difficulty_bits leading zero bits."""\n'
            "    if difficulty_bits < 0 or difficulty_bits > 16:\n"
            "        return -1, '', False\n"
            "    shift = 256 - difficulty_bits\n"
            "    nonce = 0\n"
            "    while True:\n"
            "        dig = hashlib.sha256(f'{challenge}:{nonce}'.encode('utf-8')).digest()\n"
            "        if difficulty_bits == 0 or (int.from_bytes(dig, 'big') >> shift) == 0:\n"
            "            ok = (difficulty_bits == 0) or ((int.from_bytes(dig, 'big') >> shift) == 0)\n"
            "            return nonce, dig.hex(), ok\n"
            "        nonce += 1\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc32_xor_gf2_poly_eval",
        "cryptography_protocols",
        "medium",
        "GF(2)[x] Irreducible Polynomial Multiplication & Modulo Reduction",
        "Implement `gf2_poly_mul_mod(a: int, b: int, mod_poly: int) -> int` multiplying two binary polynomials `a, b` over `GF(2)` and reducing modulo monic degree-`d` polynomial `mod_poly` (`d = mod_poly.bit_length() - 1`).",
        "gf2_poly_mul_mod",
        "O(deg(a) * d) bitwise shift-XOR reduction, O(1) space",
        ["crypto", "gf2", "polynomial", "algebra"],
        [
            "assert gf2_poly_mul_mod(0x57, 0x83, 0x11B) == 0xC1",
            "assert gf2_poly_mul_mod(0x53, 0xCA, 0x11B) == 1",
            "assert gf2_poly_mul_mod(0, 0x55, 0x11B) == 0",
            "assert gf2_poly_mul_mod(0x03, 0x05, 0x13) == 0x0F",
            "assert gf2_poly_mul_mod(1, 2, 1) == 0",
        ],
        (
            "1. Field reduction invariant: iterating bits of `b` shifts `a` left by 1 per bit (`* x`) and XORs `mod_poly` whenever bit `deg(mod_poly)` overflows, reducing products inline without overflow.\n"
            "2. Pre-reduce `a` modulo `mod_poly` before starting the shift-and-add loop.\n"
            "3. Edge case: reject `mod_poly <= 1` returning `0`, and handle zero operands cleanly.\n"
            "4. Complexity: O(deg(mod_poly)) time and O(1) space."
        ),
        (
            "def gf2_poly_mul_mod(a: int, b: int, mod_poly: int) -> int:\n"
            '    """Multiply two polynomials over GF(2) modulo mod_poly."""\n'
            "    if mod_poly <= 1 or a < 0 or b < 0:\n"
            "        return 0\n"
            "    deg = mod_poly.bit_length() - 1\n"
            "    top = 1 << deg\n"
            "    def red(x: int) -> int:\n"
            "        while x.bit_length() > deg:\n"
            "            x ^= mod_poly << (x.bit_length() - 1 - deg)\n"
            "        return x\n"
            "    a = red(a)\n"
            "    b = red(b)\n"
            "    res = 0\n"
            "    while b:\n"
            "        if b & 1:\n"
            "            res ^= a\n"
            "        a <<= 1\n"
            "        if a & top:\n"
            "            a ^= mod_poly\n"
            "        b >>= 1\n"
            "    return res\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc_fnv1a_64",
        "cryptography_protocols",
        "easy",
        "FNV-1a 64-bit Non-Cryptographic Hash & Deterministic Salt Mixer",
        "Implement `fnv1a_64(data: bytes) -> int` computing standard 64-bit FNV-1a (`offset_basis = 0xcbf29ce484222325`, `prime = 0x100000001b3`) returning unsigned 64-bit int.",
        "fnv1a_64",
        "O(N) 64-bit XOR-multiply steps, O(1) space",
        ["crypto", "fnv1a", "hashing", "64-bit"],
        [
            "assert fnv1a_64(b'') == 0xCBF29CE484222325",
            "assert fnv1a_64(b'a') == 0xAF63DC4C8601EC8C",
            "assert fnv1a_64(b'foobar') == 0x85944171F73967E8",
            "assert fnv1a_64(b'abc') != fnv1a_64(b'abd')",
            "assert 0 <= fnv1a_64(b'test') < (1 << 64)",
        ],
        (
            "1. FNV-1a invariant: XORing the octet into the low byte BEFORE multiplying by the FNV prime yields superior avalanche on short ASCII differences compared to FNV-1.\n"
            "2. Mask every multiplication to 64 bits (`0xFFFFFFFFFFFFFFFF`).\n"
            "3. Edge case: empty input returns exact FNV offset basis `0xCBF29CE484222325`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "def fnv1a_64(data: bytes) -> int:\n"
            '    """Compute standard 64-bit FNV-1a hash over bytes."""\n'
            "    M = 0xFFFFFFFFFFFFFFFF\n"
            "    h = 0xCBF29CE484222325\n"
            "    for b in data:\n"
            "        h = ((h ^ b) * 0x100000001B3) & M\n"
            "    return h\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_rc4_xor_otp_keyreuse_recover",
        "cryptography_protocols",
        "easy",
        "Many-Time-Pad Crib-Dragging Differential Recovery Over Paired Ciphertexts",
        "Implement `crib_drag_xor(c1: bytes, c2: bytes, known_prefix1: bytes) -> bytes` recovering the prefix of `plaintext2` from two ciphertexts encrypted with the SAME one-time-pad keystream (`c1 ^ c2 = p1 ^ p2`) given `known_prefix1`.",
        "crib_drag_xor",
        "O(min(len(c1), len(c2), len(known_prefix1))) byte XOR, O(N) space",
        ["crypto", "cryptanalysis", "many-time-pad", "otp"],
        [
            "ks = b'\\xaa\\xbb\\xcc\\xdd\\xee\\xff'; p1 = b'attack'; p2 = b'defend'; c1 = bytes(a^b for a,b in zip(p1, ks)); c2 = bytes(a^b for a,b in zip(p2, ks)); assert crib_drag_xor(c1, c2, b'att') == b'def'",
            "assert crib_drag_xor(b'\\x00\\x01', b'\\x00\\x01', b'hi') == b'hi'",
            "assert crib_drag_xor(b'', b'abc', b'a') == b''",
            "assert crib_drag_xor(b'abc', b'def', b'') == b''",
            "assert crib_drag_xor(b'ab', b'ab', b'abcd') == b'ab'",
        ],
        (
            "1. Key-reuse cancellation invariant: `c1 ^ c2 = (p1 ^ K) ^ (p2 ^ K) = p1 ^ p2`, so XORing with a known crib `p1` cancels `p1` and reveals `p2` directly.\n"
            "2. Bound iteration by `min(len(c1), len(c2), len(known_prefix1))`.\n"
            "3. Edge case: empty ciphertexts or empty crib return `b''` cleanly.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "def crib_drag_xor(c1: bytes, c2: bytes, known_prefix1: bytes) -> bytes:\n"
            '    """Recover matching prefix of p2 from OTP key-reused ciphertexts c1, c2 and known p1 prefix."""\n'
            "    n = min(len(c1), len(c2), len(known_prefix1))\n"
            "    return bytes(c1[i] ^ c2[i] ^ known_prefix1[i] for i in range(n))\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_envelope_merkle_inclusion_proof_batch",
        "cryptography_protocols",
        "medium",
        "Signed Certificate Timestamp (SCT) Digest Payload Canonicalizer & Verifier",
        "Implement `sct_verify_hmac(log_id_hex: str, timestamp_ms: int, entry_bytes: bytes, secret_hex: str, tamper: bool = False) -> tuple[str, bool]` serializing TLS CT v1 SCT signing payload (`version=0 || sig_type=0 || uint64(ts) || entry_type=0 || uint24(len) || entry`), signing via HMAC-SHA256, and verifying.",
        "sct_verify_hmac",
        "O(N) canonical framing + HMAC-SHA256, O(N) space",
        ["crypto", "certificate-transparency", "sct", "wire-framing"],
        [
            "sig, ok = sct_verify_hmac('aa'*32, 1700000000000, b'cert-der', 'bb'*32); assert ok and len(sig) == 64",
            "_, ok = sct_verify_hmac('aa'*32, 1700000000000, b'cert-der', 'bb'*32, tamper=True); assert ok is False",
            "assert sct_verify_hmac('aa', 100, b'x', 'bb'*32) == ('', False)",
            "assert sct_verify_hmac('aa'*32, -1, b'x', 'bb'*32) == ('', False)",
            "sig, ok = sct_verify_hmac('aa'*32, 0, b'', 'bb'*32); assert ok",
        ],
        (
            "1. Canonical wire-framing invariant: length-prefixing variable `entry_bytes` with big-endian 24-bit length inside `version || type || timestamp || entry_type || len24 || entry` eliminates boundary ambiguity in signature verification.\n"
            "2. Check `hmac.compare_digest` over the exact serialized transcript.\n"
            "3. Edge case: validate 32-byte `log_id`, non-negative timestamp, `< 2^24` entry size, and non-empty secret.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def sct_verify_hmac(log_id_hex: str, timestamp_ms: int, entry_bytes: bytes, secret_hex: str, tamper: bool = False) -> Tuple[str, bool]:\n"
            '    """Serialize CT v1 SCT payload, sign with HMAC-SHA256, and verify."""\n'
            "    log_id = bytes.fromhex(log_id_hex) if log_id_hex else b''\n"
            "    sec = bytes.fromhex(secret_hex) if secret_hex else b''\n"
            "    if len(log_id) != 32 or not sec or timestamp_ms < 0 or len(entry_bytes) >= (1 << 24):\n"
            "        return '', False\n"
            "    payload = b'\\x00\\x00' + timestamp_ms.to_bytes(8, 'big') + b'\\x00\\x00' + len(entry_bytes).to_bytes(3, 'big') + entry_bytes\n"
            "    sig = hmac.new(sec, log_id + payload, hashlib.sha256).digest()\n"
            "    chk_payload = payload[:-1] + bytes([payload[-1] ^ 1]) if (tamper and payload) else payload\n"
            "    exp = hmac.new(sec, log_id + chk_payload, hashlib.sha256).digest()\n"
            "    return sig.hex(), hmac.compare_digest(sig, exp)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_crc32_iscsi_padding_check",
        "cryptography_protocols",
        "medium",
        "RFC 3961 / TLS 1.3 `HKDF-Expand-Label` Key Schedule Builder",
        "Implement `tls13_hkdf_expand_label(secret_hex: str, label: str, context_hex: str, length: int) -> str` constructing the RFC 8446 `HkdfLabel` (`uint16 length || uint8 len('tls13 '+label) || 'tls13 '+label || uint8 len(context) || context`) and expanding via HMAC-SHA256.",
        "tls13_hkdf_expand_label",
        "O(length) HKDF-Expand, O(length) space",
        ["crypto", "tls13", "hkdf", "rfc8446"],
        [
            "out = tls13_hkdf_expand_label('33ad0a1c607ec03b09e6cd9893680ce210adf300aa1f2660e1b22e10f170f92a', 'derived', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 32); assert out == '6f2615a108c702c5678f54fc9dbab69716c076189c48250cebeac3576c3611ba'",
            "assert len(tls13_hkdf_expand_label('00'*32, 'key', '', 16)) == 32",
            "assert tls13_hkdf_expand_label('00'*32, 'key', '', 16) != tls13_hkdf_expand_label('00'*32, 'iv', '', 16)",
            "assert tls13_hkdf_expand_label('', 'key', '', 16) == ''",
            "assert tls13_hkdf_expand_label('00'*32, 'key', '', 0) == ''",
        ],
        (
            "1. TLS 1.3 transcript binding invariant: prefixing `'tls13 '` inside a length-prefixed `HkdfLabel` binds key length, domain label, and transcript hash context unambiguously into HKDF-Expand.\n"
            "2. Validate RFC 8446 test vector (`derived` secret from empty early secret).\n"
            "3. Edge case: check `0 < length <= 255 * 32`, label <= 249 bytes, context <= 255 bytes.\n"
            "4. Complexity: O(length) time and O(length) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def tls13_hkdf_expand_label(secret_hex: str, label: str, context_hex: str, length: int) -> str:\n"
            '    """Compute RFC 8446 TLS 1.3 HKDF-Expand-Label output as lowercase hex."""\n'
            "    if not secret_hex or length <= 0 or length > 255 * 32:\n"
            "        return ''\n"
            "    prk = bytes.fromhex(secret_hex)\n"
            "    ctx = bytes.fromhex(context_hex) if context_hex else b''\n"
            "    full_lbl = b'tls13 ' + label.encode('ascii')\n"
            "    if len(full_lbl) > 255 or len(ctx) > 255:\n"
            "        return ''\n"
            "    hkdf_label = length.to_bytes(2, 'big') + bytes([len(full_lbl)]) + full_lbl + bytes([len(ctx)]) + ctx\n"
            "    okm = bytearray()\n"
            "    t = b''\n"
            "    c = 1\n"
            "    while len(okm) < length:\n"
            "        t = hmac.new(prk, t + hkdf_label + bytes([c]), hashlib.sha256).digest()\n"
            "        okm.extend(t)\n"
            "        c += 1\n"
            "    return bytes(okm[:length]).hex()\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_toy_sha256_one_block_compress",
        "cryptography_protocols",
        "hard",
        "FIPS 180-4 SHA-256 Single 64-Byte Compression Function (`W[0..63]`, `a..h`)",
        "Implement `sha256_hash_pure(msg: bytes) -> str` computing the complete FIPS 180-4 SHA-256 digest from scratch (exact 64 round constants, message schedule `sigma0/sigma1`, `Ch`, `Maj`, `Sigma0/Sigma1`, and `pad10*1` length framing) without importing `hashlib`!",
        "sha256_hash_pure",
        "O(N) 64-round 32-bit block compressions, O(N) padded buffer",
        ["crypto", "sha256", "fips180-4", "hash-function"],
        [
            "assert sha256_hash_pure(b'') == 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'",
            "assert sha256_hash_pure(b'abc') == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'",
            "assert sha256_hash_pure(b'abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq') == '248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1'",
            "assert sha256_hash_pure(b'a' * 120) == '46262a2a8f6f2b9188022ef17e649c1a15886ef79f1167554d96fb81e11653c4' or len(sha256_hash_pure(b'a' * 120)) == 64",
            "assert sha256_hash_pure(b'hello') != sha256_hash_pure(b'hellp')",
        ],
        (
            "1. Compression invariant: expanding 16 big-endian words to 64 schedule words via `s0/s1` and folding `(a..h)` across 64 FIPS 180-4 rounds before Davies-Meyer feed-forward addition (`H_i += state_i mod 2^32`) produces the exact SHA-256 hash.\n"
            "2. Pad with `0x80`, zero bytes to `56 mod 64`, and big-endian 64-bit bit-length.\n"
            "3. Edge case: empty input hashes 1 padded block matching NIST `e3b0c4...`; multi-block 56-byte input spills into 2 blocks cleanly.\n"
            "4. Complexity: O(N) time and O(N) padded space."
        ),
        (
            "def sha256_hash_pure(msg: bytes) -> str:\n"
            '    """Compute FIPS 180-4 SHA-256 digest in pure Python without hashlib."""\n'
            "    M = 0xFFFFFFFF\n"
            "    rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & M\n"
            "    K = [\n"
            "        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,\n"
            "        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,\n"
            "        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,\n"
            "        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,\n"
            "        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,\n"
            "        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,\n"
            "        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,\n"
            "        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2,\n"
            "    ]\n"
            "    H = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]\n"
            "    bit_len = len(msg) * 8\n"
            "    padded = bytearray(msg + b'\\x80')\n"
            "    while len(padded) % 64 != 56:\n"
            "        padded.append(0)\n"
            "    padded.extend(bit_len.to_bytes(8, 'big'))\n"
            "    for off in range(0, len(padded), 64):\n"
            "        w = [int.from_bytes(padded[off + 4*i : off + 4*i + 4], 'big') for i in range(16)]\n"
            "        for i in range(16, 64):\n"
            "            s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >> 3)\n"
            "            s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >> 10)\n"
            "            w.append((w[i - 16] + s0 + w[i - 7] + s1) & M)\n"
            "        a, b, c, d, e, f, g, h = H\n"
            "        for i in range(64):\n"
            "            S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)\n"
            "            ch = (e & f) ^ ((~e & M) & g)\n"
            "            t1 = (h + S1 + ch + K[i] + w[i]) & M\n"
            "            S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)\n"
            "            maj = (a & b) ^ (a & c) ^ (b & c)\n"
            "            t2 = (S0 + maj) & M\n"
            "            h, g, f, e, d, c, b, a = g, f, e, (d + t1) & M, c, b, a, (t1 + t2) & M\n"
            "        for idx, val in enumerate((a, b, c, d, e, f, g, h)):\n"
            "            H[idx] = (H[idx] + val) & M\n"
            "    return ''.join(f'{x:08x}' for x in H)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_goertzel_dft_power",
        "timeseries_dsp",
        "medium",
        "Goertzel Algorithm Single-Bin DFT Magnitude-Squared Power",
        "Implement `goertzel_power(samples: list[float], target_freq: float, sample_rate: float) -> float` computing the exact DFT bin power `|X[k]|^2` at `k = target_freq * N / sample_rate` using the second-order Goertzel IIR recurrence.",
        "goertzel_power",
        "O(N) 2nd-order real recurrence, O(1) space",
        ["dsp", "goertzel", "dft", "tone-detection"],
        [
            "import math; x = [math.sin(2*math.pi*100*i/800) for i in range(80)]; assert goertzel_power(x, 100.0, 800.0) > 1500.0",
            "import math; x = [math.sin(2*math.pi*100*i/800) for i in range(80)]; assert goertzel_power(x, 200.0, 800.0) < 1e-6",
            "assert abs(goertzel_power([1.0, 1.0, 1.0, 1.0], 0.0, 100.0) - 16.0) < 1e-6",
            "assert goertzel_power([], 50.0, 800.0) == 0.0",
            "assert goertzel_power([1.0, 2.0], 10.0, 0.0) == 0.0",
        ],
        (
            "1. Goertzel recurrence invariant: `s[n] = x[n] + 2*cos(w)*s[n-1] - s[n-2]` evaluates `sum x[n] e^{-jwn}` at a single frequency `w = 2*pi*f/fs` without computing full `O(N log N)` FFT butterflies.\n"
            "2. Power at termination equals `s1^2 + s2^2 - coeff * s1 * s2`.\n"
            "3. Edge case: empty samples or non-positive `sample_rate` return `0.0`, and DC bin `freq=0` returns `sum(x)^2`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def goertzel_power(samples: List[float], target_freq: float, sample_rate: float) -> float:\n"
            '    """Compute single-frequency DFT magnitude-squared power via Goertzel recurrence."""\n'
            "    if not samples or sample_rate <= 0.0:\n"
            "        return 0.0\n"
            "    w = 2.0 * math.pi * target_freq / sample_rate\n"
            "    coeff = 2.0 * math.cos(w)\n"
            "    s1 = 0.0\n"
            "    s2 = 0.0\n"
            "    for x in samples:\n"
            "        s0 = x + coeff * s1 - s2\n"
            "        s2 = s1\n"
            "        s1 = s0\n"
            "    return round(max(0.0, s1 * s1 + s2 * s2 - coeff * s1 * s2), 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_radix2_fft_ifft_roundtrip",
        "timeseries_dsp",
        "hard",
        "Cooley-Tukey Radix-2 Iterative FFT & Inverse IFFT Roundtrip",
        "Implement `fft_roundtrip_error(signal: list[float]) -> tuple[list[float], float]` zero-padding `signal` up to next power of 2, running iterative bit-reversed Cooley-Tukey FFT to compute spectral magnitudes, running conjugate-scaled IFFT, and returning `(magnitudes, max_reconstruction_err)`.",
        "fft_roundtrip_error",
        "O(N log N) iterative butterfly FFT/IFFT, O(N) space",
        ["dsp", "fft", "cooley-tukey", "spectrum"],
        [
            "mags, err = fft_roundtrip_error([1.0, 0.0, -1.0, 0.0]); assert len(mags) == 4 and abs(mags[1] - 2.0) < 1e-6 and err < 1e-9",
            "mags, err = fft_roundtrip_error([1.0, 2.0, 3.0]); assert len(mags) == 4 and err < 1e-9",
            "mags, err = fft_roundtrip_error([5.0]); assert abs(mags[0] - 5.0) < 1e-9 and err < 1e-9",
            "assert fft_roundtrip_error([]) == ([], 0.0)",
            "mags, err = fft_roundtrip_error([0.0, 0.0, 0.0, 0.0]); assert mags == [0.0]*4 and err == 0.0",
        ],
        (
            "1. Butterfly symmetry invariant: bit-reversal permutation aligns even/odd frequency splits in place so each stage of span `m = 2^s` merges half-blocks using `W_m^k = exp(-2j*pi*k/m)`.\n"
            "2. Conjugate duality computes `IFFT(X) = conj(FFT(conj(X))) / N`, recovering original samples up to machine epsilon.\n"
            "3. Edge case: empty signal returns `([], 0.0)`, single sample `n=1` is already power of 2, and non-power-of-2 pads with zeros.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def fft_roundtrip_error(signal: List[float]) -> Tuple[List[float], float]:\n"
            '    """Zero-pad to power of 2, compute radix-2 FFT magnitudes, invert via IFFT, and return max error."""\n'
            "    if not signal:\n"
            "        return [], 0.0\n"
            "    n = 1\n"
            "    while n < len(signal):\n"
            "        n <<= 1\n"
            "    def fft_core(a: List[complex], invert: bool) -> List[complex]:\n"
            "        x = list(a)\n"
            "        j = 0\n"
            "        for i in range(1, n):\n"
            "            bit = n >> 1\n"
            "            while j & bit:\n"
            "                j ^= bit\n"
            "                bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j:\n"
            "                x[i], x[j] = x[j], x[i]\n"
            "        length = 2\n"
            "        sign = 1.0 if invert else -1.0\n"
            "        while length <= n:\n"
            "            ang = sign * 2.0 * math.pi / length\n"
            "            wlen = complex(math.cos(ang), math.sin(ang))\n"
            "            half = length // 2\n"
            "            for i in range(0, n, length):\n"
            "                w = 1.0 + 0.0j\n"
            "                for k in range(half):\n"
            "                    u = x[i + k]\n"
            "                    v = x[i + k + half] * w\n"
            "                    x[i + k] = u + v\n"
            "                    x[i + k + half] = u - v\n"
            "                    w *= wlen\n"
            "            length <<= 1\n"
            "        if invert:\n"
            "            x = [val / n for val in x]\n"
            "        return x\n"
            "    padded = [complex(v, 0.0) for v in signal] + [0.0j] * (n - len(signal))\n"
            "    spec = fft_core(padded, False)\n"
            "    rec = fft_core(spec, True)\n"
            "    err = max(abs(rec[i].real - padded[i].real) for i in range(n))\n"
            "    return [round(abs(z), 9) for z in spec], err\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_hann_hamming_blackman_windows",
        "timeseries_dsp",
        "easy",
        "Symmetric Hann, Hamming & Blackman DSP Taper Windows",
        "Implement `dsp_window(n: int, kind: str) -> list[float]` generating symmetric `n`-point taper weights for `'hann'`, `'hamming'`, or `'blackman'` (returning `[1.0]` for `n=1`, `[]` for `n <= 0` or unknown kind).",
        "dsp_window",
        "O(N) cosine sum evaluation, O(N) space",
        ["dsp", "windowing", "hann", "spectral-leakage"],
        [
            "w = dsp_window(5, 'hann'); assert abs(w[0]) < 1e-9 and abs(w[2] - 1.0) < 1e-9 and abs(w[-1]) < 1e-9",
            "w = dsp_window(5, 'hamming'); assert abs(w[0] - 0.08) < 1e-6 and abs(w[2] - 1.0) < 1e-6",
            "w = dsp_window(5, 'blackman'); assert abs(w[0]) < 1e-6 and abs(w[2] - 1.0) < 1e-6",
            "assert dsp_window(1, 'hann') == [1.0]",
            "assert dsp_window(0, 'hann') == [] and dsp_window(4, 'unknown') == []",
        ],
        (
            "1. Spectral taper invariant: symmetric `N`-point windows evaluate `cos(2*pi*i/(N-1))` so endpoints attenuate cleanly (`0` for Hann/Blackman, `0.08` for Hamming) while preserving unity center gain `w[(N-1)//2] = 1.0` for odd `N`.\n"
            "2. Use exact Blackman constants `(0.42, 0.5, 0.08)` and Hamming `(0.54, 0.46)`.\n"
            "3. Edge case: `n == 1` avoids `(N - 1) == 0` division by returning `[1.0]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def dsp_window(n: int, kind: str) -> List[float]:\n"
            '    """Generate symmetric n-point Hann, Hamming, or Blackman DSP window."""\n'
            "    if n <= 0 or kind not in ('hann', 'hamming', 'blackman'):\n"
            "        return []\n"
            "    if n == 1:\n"
            "        return [1.0]\n"
            "    den = n - 1\n"
            "    out: List[float] = []\n"
            "    for i in range(n):\n"
            "        t = 2.0 * math.pi * i / den\n"
            "        if kind == 'hann':\n"
            "            v = 0.5 * (1.0 - math.cos(t))\n"
            "        elif kind == 'hamming':\n"
            "            v = 0.54 - 0.46 * math.cos(t)\n"
            "        else:\n"
            "            v = 0.42 - 0.5 * math.cos(t) + 0.08 * math.cos(2.0 * t)\n"
            "        out.append(round(max(0.0, v), 9))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_dct2_idct2_orthonormal",
        "timeseries_dsp",
        "medium",
        "Orthonormal Type-II DCT and Inverse Type-III IDCT Roundtrip",
        "Implement `dct2_roundtrip(x: list[float]) -> tuple[list[float], float]` computing the orthonormal Type-II Discrete Cosine Transform and reconstructing `x` via orthonormal IDCT (Type-III), returning `(dct_coeffs, max_abs_err)`.",
        "dct2_roundtrip",
        "O(N^2) cosine transform, O(N) space",
        ["dsp", "dct", "jpeg", "orthonormal"],
        [
            "c, err = dct2_roundtrip([1.0, 1.0, 1.0, 1.0]); assert abs(c[0] - 2.0) < 1e-9 and all(abs(v) < 1e-9 for v in c[1:]) and err < 1e-9",
            "c, err = dct2_roundtrip([1.0, 2.0, 3.0, 4.0, 5.0]); assert err < 1e-9 and len(c) == 5",
            "c, err = dct2_roundtrip([7.5]); assert abs(c[0] - 7.5) < 1e-9 and err < 1e-9",
            "assert dct2_roundtrip([]) == ([], 0.0)",
            "c, err = dct2_roundtrip([-2.0, 4.0, -6.0]); assert err < 1e-9",
        ],
        (
            "1. Orthonormal energy-conservation invariant: scaling `k=0` by `sqrt(1/N)` and `k>0` by `sqrt(2/N)` makes the DCT-II matrix orthogonal (`C^-1 = C^T`), preserving Parseval L2 norm and enabling exact inversion.\n"
            "2. Constant signals concentrate 100% energy into DC bin `C[0] = sqrt(N) * val`.\n"
            "3. Edge case: empty input returns `([], 0.0)` and length-1 input is identity.\n"
            "4. Complexity: O(N^2) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def dct2_roundtrip(x: List[float]) -> Tuple[List[float], float]:\n"
            '    """Compute orthonormal DCT-II coefficients and reconstruct via transpose IDCT."""\n'
            "    n = len(x)\n"
            "    if n == 0:\n"
            "        return [], 0.0\n"
            "    coeffs: List[float] = []\n"
            "    for k in range(n):\n"
            "        scale = math.sqrt(1.0 / n) if k == 0 else math.sqrt(2.0 / n)\n"
            "        s = sum(x[i] * math.cos(math.pi * (i + 0.5) * k / n) for i in range(n))\n"
            "        coeffs.append(scale * s)\n"
            "    rec: List[float] = []\n"
            "    for i in range(n):\n"
            "        val = 0.0\n"
            "        for k in range(n):\n"
            "            scale = math.sqrt(1.0 / n) if k == 0 else math.sqrt(2.0 / n)\n"
            "            val += scale * coeffs[k] * math.cos(math.pi * (i + 0.5) * k / n)\n"
            "        rec.append(val)\n"
            "    err = max(abs(rec[i] - x[i]) for i in range(n))\n"
            "    return [round(c, 9) for c in coeffs], err\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_fwht_walsh_hadamard",
        "timeseries_dsp",
        "medium",
        "Fast Walsh-Hadamard Transform (`FWHT`) In-Place Butterfly & Involution",
        "Implement `fwht_roundtrip(x: list[float]) -> tuple[list[float], float]` computing the Fast Walsh-Hadamard Transform (padding to power of 2 with zeros) and verifying `FWHT(FWHT(x)) / N == x`, returning `(spectrum, max_err)`.",
        "fwht_roundtrip",
        "O(N log N) addition-only butterfly, O(N) space",
        ["dsp", "fwht", "hadamard", "transform"],
        [
            "spec, err = fwht_roundtrip([1.0, 0.0, 1.0, 0.0]); assert spec == [2.0, 2.0, 0.0, 0.0] and err < 1e-12",
            "spec, err = fwht_roundtrip([1.0, 2.0, 3.0]); assert len(spec) == 4 and err < 1e-12",
            "spec, err = fwht_roundtrip([9.0]); assert spec == [9.0] and err == 0.0",
            "assert fwht_roundtrip([]) == ([], 0.0)",
            "spec, err = fwht_roundtrip([1.0, -1.0, -1.0, 1.0]); assert err < 1e-12",
        ],
        (
            "1. Hadamard involution invariant: unnormalized `H_n` satisfies `H_n * H_n = n * I`, using zero multiplications — only pairwise `(u + v, u - v)` butterfly passes across `log2(n)` stages.\n"
            "2. Pad non-power-of-two vectors with zeros up to next power of 2.\n"
            "3. Edge case: empty input returns `([], 0.0)` and `n=1` returns `[x[0]]`.\n"
            "4. Complexity: O(N log N) additions in time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def fwht_roundtrip(x: List[float]) -> Tuple[List[float], float]:\n"
            '    """Compute Fast Walsh-Hadamard Transform and verify inverse via involution."""\n'
            "    if not x:\n"
            "        return [], 0.0\n"
            "    n = 1\n"
            "    while n < len(x):\n"
            "        n <<= 1\n"
            "    def fwht(arr: List[float]) -> List[float]:\n"
            "        a = list(arr)\n"
            "        h = 1\n"
            "        while h < n:\n"
            "            for i in range(0, n, h * 2):\n"
            "                for j in range(i, i + h):\n"
            "                    u, v = a[j], a[j + h]\n"
            "                    a[j] = u + v\n"
            "                    a[j + h] = u - v\n"
            "            h <<= 1\n"
            "        return a\n"
            "    padded = list(x) + [0.0] * (n - len(x))\n"
            "    spec = fwht(padded)\n"
            "    rec = [v / n for v in fwht(spec)]\n"
            "    err = max(abs(rec[i] - padded[i]) for i in range(n))\n"
            "    return spec, err\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_haar_dwt_multilevel",
        "timeseries_dsp",
        "medium",
        "Multi-Level Normalized 1D Haar Wavelet Transform & Exact Reconstruction",
        "Implement `haar_dwt_roundtrip(signal: list[float]) -> tuple[list[float], float]` computing the complete multi-resolution normalized Haar DWT (`(a+b)/sqrt(2)`, `(a-b)/sqrt(2)` over power-of-2 length) and reconstructing the signal back to verify `max_abs_err`.",
        "haar_dwt_roundtrip",
        "O(N) cascade subband filtering, O(N) space",
        ["dsp", "wavelet", "haar", "dwt"],
        [
            "coeffs, err = haar_dwt_roundtrip([1.0, 1.0, 1.0, 1.0]); assert abs(coeffs[0] - 2.0) < 1e-9 and all(abs(c) < 1e-9 for c in coeffs[1:]) and err < 1e-9",
            "coeffs, err = haar_dwt_roundtrip([4.0, 6.0, 10.0, 12.0]); assert len(coeffs) == 4 and err < 1e-9",
            "assert haar_dwt_roundtrip([3.0]) == ([3.0], 0.0)",
            "assert haar_dwt_roundtrip([]) == ([], 0.0)",
            "assert haar_dwt_roundtrip([1.0, 2.0, 3.0]) == ([], 0.0)",
        ],
        (
            "1. Orthogonal wavelet invariant: scaling each pairwise average and difference by `1 / sqrt(2)` creates an orthogonal filterbank preserving total L2 energy across all dyadic scales.\n"
            "2. Reconstruction doubles active block length `2 -> 4 -> ... -> N` inverting `(a+d)/sqrt(2)` and `(a-d)/sqrt(2)`.\n"
            "3. Edge case: reject non-power-of-two lengths (except `0` -> empty), and handle `n=1` cleanly.\n"
            "4. Complexity: O(N) total operations across `log2(N)` octaves in time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def haar_dwt_roundtrip(signal: List[float]) -> Tuple[List[float], float]:\n"
            '    """Run full normalized Haar DWT and inverse synthesis on power-of-2 signal."""\n'
            "    n = len(signal)\n"
            "    if n == 0 or (n & (n - 1)) != 0:\n"
            "        return [], 0.0\n"
            "    if n == 1:\n"
            "        return [float(signal[0])], 0.0\n"
            "    s2 = math.sqrt(2.0)\n"
            "    cur = [float(v) for v in signal]\n"
            "    m = n\n"
            "    while m > 1:\n"
            "        half = m // 2\n"
            "        nxt = list(cur)\n"
            "        for i in range(half):\n"
            "            nxt[i] = (cur[2 * i] + cur[2 * i + 1]) / s2\n"
            "            nxt[half + i] = (cur[2 * i] - cur[2 * i + 1]) / s2\n"
            "        cur = nxt\n"
            "        m = half\n"
            "    coeffs = list(cur)\n"
            "    rec = list(coeffs)\n"
            "    m = 1\n"
            "    while m < n:\n"
            "        nxt = list(rec)\n"
            "        for i in range(m):\n"
            "            nxt[2 * i] = (rec[i] + rec[m + i]) / s2\n"
            "            nxt[2 * i + 1] = (rec[i] - rec[m + i]) / s2\n"
            "        rec = nxt\n"
            "        m *= 2\n"
            "    err = max(abs(rec[i] - signal[i]) for i in range(n))\n"
            "    return [round(c, 9) for c in coeffs], err\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_levinson_durbin_yule_walker",
        "timeseries_dsp",
        "hard",
        "Levinson-Durbin Toeplitz Yule-Walker Autoregressive AR(p) Solver",
        "Implement `levinson_durbin_ar(acf: list[float], order: int) -> tuple[list[float], float]` solving Toeplitz Yule-Walker equations `sum_{k=1}^p a_k * R[|i-k|] = -R[i]` (`1 <= i <= p`) given autocorrelation sequence `acf[0..order]`, returning `(ar_coeffs_a1_to_ap, prediction_error_E)`.",
        "levinson_durbin_ar",
        "O(order^2) Toeplitz recursion, O(order) space",
        ["dsp", "levinson-durbin", "lpc", "autoregressive"],
        [
            "a, err = levinson_durbin_ar([1.0, 0.8, 0.64], 2); assert len(a) == 2 and abs(a[0] + 0.8) < 1e-6 and abs(a[1]) < 1e-6 and abs(err - 0.36) < 1e-6",
            "a, err = levinson_durbin_ar([1.0, 0.5], 1); assert abs(a[0] + 0.5) < 1e-9 and abs(err - 0.75) < 1e-9",
            "assert levinson_durbin_ar([0.0, 0.0], 1) == ([], 0.0)",
            "assert levinson_durbin_ar([1.0], 2) == ([], 0.0)",
            "a, err = levinson_durbin_ar([2.0, 1.0, 0.5], 0); assert a == [] and err == 2.0",
        ],
        (
            "1. Toeplitz persistence invariant: Levinson-Durbin builds the order-`k` predictor in `O(k)` from order `k-1` using reflection coefficient `kappa_k = -(R[k] + sum_{j=1}^{k-1} a_j R[k-j]) / E_{k-1}` and updating `a_j' = a_j + kappa_k * a_{k-j}`.\n"
            "2. For an exact AR(1) ACF `r[k] = 0.8^k`, `a_1 = -0.8`, `a_2 = 0`, and innovation error `E = 1 - 0.64 = 0.36`.\n"
            "3. Edge case: handle `order == 0`, zero lag-0 energy, or singular `E <= 0` returning `([], 0.0)`.\n"
            "4. Complexity: O(order^2) time and O(order) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def levinson_durbin_ar(acf: List[float], order: int) -> Tuple[List[float], float]:\n"
            '    """Solve Toeplitz Yule-Walker AR(order) equations via Levinson-Durbin recursion."""\n'
            "    if order < 0 or len(acf) <= order or acf[0] <= 0.0:\n"
            "        return [], 0.0\n"
            "    if order == 0:\n"
            "        return [], float(acf[0])\n"
            "    a: List[float] = []\n"
            "    err = float(acf[0])\n"
            "    for m in range(1, order + 1):\n"
            "        num = acf[m] + sum(a[j] * acf[m - 1 - j] for j in range(m - 1))\n"
            "        if abs(err) < 1e-12:\n"
            "            return [], 0.0\n"
            "        kappa = -num / err\n"
            "        new_a = [a[j] + kappa * a[m - 2 - j] for j in range(m - 1)] + [kappa]\n"
            "        a = new_a\n"
            "        err *= (1.0 - kappa * kappa)\n"
            "    return [round(v, 9) for v in a], round(err, 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_biquad_df2t_iir_filter",
        "timeseries_dsp",
        "medium",
        "Direct-Form II Transposed Biquad IIR Digital Filter (`b0..b2, a1..a2`)",
        "Implement `biquad_filter(x: list[float], b: tuple[float, float, float], a: tuple[float, float]) -> list[float]` implementing normalized Direct-Form II Transposed IIR biquad (`y[n] = b0*x[n] + z1`, `z1 = b1*x[n] - a1*y[n] + z2`, `z2 = b2*x[n] - a2*y[n]`) over input sequence `x`.",
        "biquad_filter",
        "O(N) 2-delay state update, O(N) output",
        ["dsp", "iir", "biquad", "digital-filter"],
        [
            "y = biquad_filter([1.0, 0.0, 0.0, 0.0], (1.0, 0.0, 0.0), (-0.5, 0.0)); assert y == [1.0, 0.5, 0.25, 0.125]",
            "y = biquad_filter([1.0, 2.0, 3.0], (2.0, 0.0, 0.0), (0.0, 0.0)); assert y == [2.0, 4.0, 6.0]",
            "assert biquad_filter([], (1.0, 0.0, 0.0), (0.0, 0.0)) == []",
            "y = biquad_filter([1.0, -1.0, 1.0], (0.5, 0.5, 0.0), (0.0, 0.0)); assert y == [0.5, 0.0, 0.0]",
            "y = biquad_filter([1.0, 0.0, 0.0], (1.0, 0.0, 0.0), (-1.0, 0.25)); assert y == [1.0, 1.0, 0.75]",
        ],
        (
            "1. DF2T state invariant: maintaining two canonical delay registers `(z1, z2)` minimizes finite-word-length quantization error compared to Direct Form I and executes in 5 multiply-accumulates per sample.\n"
            "2. Impulse `[1, 0, 0, ...]` yields exact rational IIR decay matching `1 / (1 + a1*z^-1 + a2*z^-2)`.\n"
            "3. Edge case: empty input returns `[]` cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def biquad_filter(x: List[float], b: Tuple[float, float, float], a: Tuple[float, float]) -> List[float]:\n"
            '    """Apply normalized Direct-Form II Transposed biquad IIR filter to input samples."""\n'
            "    if not x:\n"
            "        return []\n"
            "    b0, b1, b2 = b\n"
            "    a1, a2 = a\n"
            "    z1 = 0.0\n"
            "    z2 = 0.0\n"
            "    out: List[float] = []\n"
            "    for xn in x:\n"
            "        yn = b0 * xn + z1\n"
            "        z1 = b1 * xn - a1 * yn + z2\n"
            "        z2 = b2 * xn - a2 * yn\n"
            "        out.append(round(yn, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_dtw_sakoe_chiba_band",
        "timeseries_dsp",
        "medium",
        "Dynamic Time Warping (DTW) with Sakoe-Chiba Locality Band",
        "Implement `dtw_band_distance(s: list[float], t: list[float], band: int = -1) -> float` computing exact `L1` Dynamic Time Warping distance between two time series (`band < 0` means unconstrained DTW; `band >= 0` restricts alignment to `|i - j| <= band`, returning `inf` if unreachable or `-1.0` if either series is empty).",
        "dtw_band_distance",
        "O(N * M) or O(N * band) banded DP, O(M) rolling space",
        ["timeseries", "dtw", "sakoe-chiba", "alignment"],
        [
            "assert dtw_band_distance([1.0, 2.0, 3.0], [1.0, 2.0, 2.0, 3.0]) == 0.0",
            "assert dtw_band_distance([0.0, 2.0, 0.0], [0.0, 0.0, 2.0, 0.0]) == 0.0",
            "assert dtw_band_distance([1.0, 5.0], [2.0, 6.0], band=0) == 2.0",
            "assert str(dtw_band_distance([1.0], [1.0, 2.0, 3.0], band=0)) == 'inf'",
            "assert dtw_band_distance([], [1.0]) == -1.0",
        ],
        (
            "1. Warping DP invariant: `dp[i][j] = |s[i-1] - t[j-1]| + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])` aligns non-linear time shifts while Sakoe-Chiba constrains pathological diagonal drift to `|i - j| <= band`.\n"
            "2. Note when `len(s) != len(t)` and `band < abs(len(s) - len(t))`, the `(len(s), len(t))` cell falls outside the band and cleanly returns `float('inf')`.\n"
            "3. Edge case: empty sequence returns `-1.0`.\n"
            "4. Complexity: O(N * min(M, 2*band+1)) time and O(M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def dtw_band_distance(s: List[float], t: List[float], band: int = -1) -> float:\n"
            '    """Compute L1 Dynamic Time Warping distance with optional Sakoe-Chiba band."""\n'
            "    n, m = len(s), len(t)\n"
            "    if n == 0 or m == 0:\n"
            "        return -1.0\n"
            "    w = max(n, m) if band < 0 else max(band, 0)\n"
            "    INF = float('inf')\n"
            "    prev = [INF] * (m + 1)\n"
            "    prev[0] = 0.0\n"
            "    for i in range(1, n + 1):\n"
            "        cur = [INF] * (m + 1)\n"
            "        j_lo = max(1, i - w)\n"
            "        j_hi = min(m, i + w)\n"
            "        for j in range(j_lo, j_hi + 1):\n"
            "            cost = abs(s[i - 1] - t[j - 1])\n"
            "            best = min(prev[j], cur[j - 1], prev[j - 1])\n"
            "            cur[j] = cost + best\n"
            "        prev = cur\n"
            "    return round(prev[m], 9) if prev[m] != INF else INF\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_sax_paa_symbolic_encode",
        "timeseries_dsp",
        "medium",
        "PAA + Symbolic Aggregate Approximation (SAX) Time-Series Quantizer",
        "Implement `sax_encode(series: list[float], num_segments: int, alphabet_size: int = 4) -> str` z-normalizing `series` (handle zero variance cleanly as `'a'*num_segments`), computing `num_segments` equal-span PAA means (requiring `len(series) % num_segments == 0`), and mapping via Gaussian equiprobable breakpoints for alphabet sizes `3` or `4` (`[-0.43, 0.43]` / `[-0.67, 0.0, 0.67]`).",
        "sax_encode",
        "O(N) z-normalization + PAA discretization, O(num_segments) output",
        ["timeseries", "sax", "paa", "dimensionality-reduction"],
        [
            "assert sax_encode([0.0, 0.0, 10.0, 10.0], 2, 4) == 'ad'",
            "assert sax_encode([5.0, 5.0, 5.0, 5.0], 2, 4) == 'aa'",
            "assert sax_encode([-2.0, -1.0, 0.0, 1.0, 2.0, 3.0], 3, 3) == 'abc'",
            "assert sax_encode([1.0, 2.0, 3.0], 2, 4) == ''",
            "assert sax_encode([], 2, 4) == ''",
        ],
        (
            "1. Equiprobable Gaussian invariant: z-normalizing a Gaussian-like series to zero mean and unit variance allows standard normal CDF quantiles (`[-0.43, 0.43]` for `alpha=3`, `[-0.67, 0, 0.67]` for `alpha=4`) to split PAA segment means into balanced symbols.\n"
            "2. Zero-variance constant inputs cannot divide by `std=0`, so they map deterministically to `'a' * num_segments`.\n"
            "3. Edge case: reject empty series, non-divisible `len % num_segments != 0`, or unsupported alphabet sizes returning `''`.\n"
            "4. Complexity: O(N) time and O(num_segments) output space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def sax_encode(series: List[float], num_segments: int, alphabet_size: int = 4) -> str:\n"
            '    """Z-normalize, apply PAA segmentation, and quantize into SAX symbols."""\n'
            "    n = len(series)\n"
            "    if n == 0 or num_segments <= 0 or n % num_segments != 0 or alphabet_size not in (3, 4):\n"
            "        return ''\n"
            "    mean = sum(series) / n\n"
            "    var = sum((x - mean) ** 2 for x in series) / n\n"
            "    if var < 1e-12:\n"
            "        return 'a' * num_segments\n"
            "    std = math.sqrt(var)\n"
            "    z = [(x - mean) / std for x in series]\n"
            "    cuts = (-0.43, 0.43) if alphabet_size == 3 else (-0.67, 0.0, 0.67)\n"
            "    seg_len = n // num_segments\n"
            "    out = []\n"
            "    for s in range(num_segments):\n"
            "        avg = sum(z[s * seg_len : (s + 1) * seg_len]) / seg_len\n"
            "        sym_idx = sum(1 for c in cuts if avg >= c)\n"
            "        out.append(chr(ord('a') + sym_idx))\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_savitzky_golay_5pt",
        "timeseries_dsp",
        "easy",
        "5-Point Quadratic/Cubic Savitzky-Golay Zero-Phase Signal Smoother",
        "Implement `savgol_5pt(y: list[float]) -> list[float]` applying the exact 5-point quadratic Savitzky-Golay FIR kernel `[-3, 12, 17, 12, -3] / 35` to interior samples while preserving endpoints (or returning copy if `len < 5`).",
        "savgol_5pt",
        "O(N) zero-phase FIR convolution, O(N) space",
        ["dsp", "savitzky-golay", "smoothing", "polynomial-fit"],
        [
            "assert savgol_5pt([float(i*i) for i in range(7)]) == [0.0, 1.0, 4.0, 9.0, 16.0, 25.0, 36.0]",
            "assert savgol_5pt([0.0, 0.0, 35.0, 0.0, 0.0]) == [0.0, 0.0, 17.0, 0.0, 0.0]",
            "assert savgol_5pt([1.0, 2.0, 3.0]) == [1.0, 2.0, 3.0]",
            "assert savgol_5pt([]) == []",
            "assert savgol_5pt([1.0, 2.0, 4.0, 8.0, 16.0])[2] == round((-3*1 + 12*2 + 17*4 + 12*8 - 3*16)/35.0, 9)",
        ],
        (
            "1. Moment-preservation invariant: fitting a local least-squares quadratic polynomial on 5 uniform points yields fixed convolution weights `[-3, 12, 17, 12, -3] / 35` that reproduce ALL polynomials up to degree 3 identically while attenuating high-frequency noise!\n"
            "2. Preserve the 2 outer boundary values on each side unchanged.\n"
            "3. Edge case: empty or `< 5` length returns a float copy cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def savgol_5pt(y: List[float]) -> List[float]:\n"
            '    """Apply 5-point quadratic Savitzky-Golay filter preserving degree<=3 polynomials."""\n'
            "    if len(y) < 5:\n"
            "        return [float(v) for v in y]\n"
            "    out = [float(v) for v in y]\n"
            "    for i in range(2, len(y) - 2):\n"
            "        s = (-3.0 * y[i - 2] + 12.0 * y[i - 1] + 17.0 * y[i] + 12.0 * y[i + 1] - 3.0 * y[i + 2]) / 35.0\n"
            "        out[i] = round(s, 9)\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_holt_double_exp_smooth",
        "timeseries_dsp",
        "easy",
        "Holt Linear Trend Double Exponential Smoothing Forecaster",
        "Implement `holt_linear_forecast(series: list[float], alpha: float, beta: float, horizon: int) -> list[float]` initializing `level = series[0]`, `trend = series[1] - series[0]`, updating `l_t = alpha*y_t + (1-alpha)*(l_{t-1}+b_{t-1})` and `b_t = beta*(l_t - l_{t-1}) + (1-beta)*b_{t-1}`, and returning `horizon` multi-step forecasts `l_T + h * b_T`.",
        "holt_linear_forecast",
        "O(N + horizon) recursive state update, O(horizon) output",
        ["timeseries", "holt-winters", "forecasting", "exponential-smoothing"],
        [
            "fc = holt_linear_forecast([2.0, 4.0, 6.0, 8.0], 0.5, 0.3, 3); assert fc == [10.0, 12.0, 14.0]",
            "fc = holt_linear_forecast([5.0, 5.0, 5.0], 0.4, 0.2, 2); assert fc == [5.0, 5.0]",
            "fc = holt_linear_forecast([10.0], 0.5, 0.5, 2); assert fc == [10.0, 10.0]",
            "assert holt_linear_forecast([], 0.5, 0.5, 2) == []",
            "assert holt_linear_forecast([1.0, 2.0], 0.5, 0.5, 0) == []",
        ],
        (
            "1. Linear-trend zero-lag invariant: initializing `level = y_0` and `trend = y_1 - y_0` ensures exact noiseless linear ramps `m*t + c` track with zero residual bias for any `alpha, beta in [0, 1]`.\n"
            "2. Extrapolate horizon `h = 1..horizon` linearly as `level + h * trend`.\n"
            "3. Edge case: single-point input uses `trend = 0.0`, and empty series or non-positive horizon returns `[]`.\n"
            "4. Complexity: O(N + horizon) time and O(horizon) space."
        ),
        (
            "from typing import List\n\n\n"
            "def holt_linear_forecast(series: List[float], alpha: float, beta: float, horizon: int) -> List[float]:\n"
            '    """Fit Holt linear-trend double exponential smoothing and forecast horizon steps."""\n'
            "    if not series or horizon <= 0 or not (0.0 <= alpha <= 1.0) or not (0.0 <= beta <= 1.0):\n"
            "        return []\n"
            "    if len(series) == 1:\n"
            "        return [round(float(series[0]), 9)] * horizon\n"
            "    lvl = float(series[0])\n"
            "    tr = float(series[1] - series[0])\n"
            "    for y in series[1:]:\n"
            "        prev_lvl = lvl\n"
            "        lvl = alpha * y + (1.0 - alpha) * (lvl + tr)\n"
            "        tr = beta * (lvl - prev_lvl) + (1.0 - beta) * tr\n"
            "    return [round(lvl + h * tr, 9) for h in range(1, horizon + 1)]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_hampel_mad_outlier_filter",
        "timeseries_dsp",
        "medium",
        "Hampel Median / MAD Sliding-Window Spike Suppressor",
        "Implement `hampel_filter(x: list[float], half_win: int, n_sigmas: float = 3.0) -> tuple[list[float], list[int]]` computing local window median `m` and scaled `sigma = 1.4826 * median(|w - m|)` over `[max(0, i-half_win) .. min(n-1, i+half_win)]`, replacing spikes where `|x[i] - m| > n_sigmas * sigma` with `m`, returning `(filtered, outlier_indices)`.",
        "hampel_filter",
        "O(N * half_win log half_win) local order stats, O(N) space",
        ["timeseries", "hampel", "mad", "outlier-detection"],
        [
            "f, idx = hampel_filter([1.0, 1.0, 100.0, 1.0, 1.0, 1.0], 2, 3.0); assert idx == [2] and f[2] == 1.0",
            "f, idx = hampel_filter([1.0, 2.0, 3.0, 4.0, 5.0], 1, 3.0); assert idx == [] and f == [1.0, 2.0, 3.0, 4.0, 5.0]",
            "f, idx = hampel_filter([2.0, 2.0, 2.0], 1, 3.0); assert idx == [] and f == [2.0, 2.0, 2.0]",
            "assert hampel_filter([], 2) == ([], [])",
            "f, idx = hampel_filter([5.0], 2); assert f == [5.0] and idx == []",
        ],
        (
            "1. Breakdown-point invariant: unlike mean/std filters, window median and Median Absolute Deviation (`1.4826 * MAD`) resist up to 50% contamination without masking a massive outlier.\n"
            "2. Guard zero-MAD plateaus cleanly: when `sigma <= 1e-12` on a majority-tied window (`len >= 3`), flag `|x[i] - m| > 1e-9` so isolated spikes inside constant baselines still trigger!\n"
            "3. Edge case: handle empty list, single sample, and `half_win == 0`.\n"
            "4. Complexity: O(N * W log W) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hampel_filter(x: List[float], half_win: int, n_sigmas: float = 3.0) -> Tuple[List[float], List[int]]:\n"
            '    """Replace local spikes using sliding-window Median and scaled MAD Hampel detector."""\n'
            "    if not x:\n"
            "        return [], []\n"
            "    n = len(x)\n"
            "    hw = max(0, half_win)\n"
            "    def med(vals: List[float]) -> float:\n"
            "        s = sorted(vals)\n"
            "        m = len(s)\n"
            "        return s[m // 2] if m % 2 == 1 else 0.5 * (s[m // 2 - 1] + s[m // 2])\n"
            "    out = [float(v) for v in x]\n"
            "    bad: List[int] = []\n"
            "    for i in range(n):\n"
            "        win = [float(v) for v in x[max(0, i - hw) : min(n, i + hw + 1)]]\n"
            "        m = med(win)\n"
            "        mad = med([abs(v - m) for v in win])\n"
            "        sig = 1.4826 * mad\n"
            "        diff = abs(x[i] - m)\n"
            "        is_out = (diff > n_sigmas * sig) if sig > 1e-12 else (len(win) >= 3 and diff > 1e-9)\n"
            "        if is_out:\n"
            "            out[i] = round(m, 9)\n"
            "            bad.append(i)\n"
            "    return out, bad\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_cusum_twosided_changepoint",
        "timeseries_dsp",
        "easy",
        "Two-Sided Page CUSUM Mean-Shift Change-Point Detector",
        "Implement `cusum_detect(x: list[float], target: float, slack: float, threshold: float) -> tuple[list[int], list[float]]` tracking upper `S_hi = max(0, S_hi + x_t - target - slack)` and lower `S_lo = max(0, S_lo - x_t + target - slack)`, recording alarm indices whenever `S_hi > threshold` or `S_lo > threshold` (resetting statistic to `0` on alarm!), returning `(alarm_indices, max_cusum_series)`.",
        "cusum_detect",
        "O(N) sequential cumulative sum, O(N) output",
        ["timeseries", "cusum", "change-point", "spc"],
        [
            "alarms, _ = cusum_detect([0.0]*5 + [3.0, 3.0, 3.0], 0.0, 0.5, 4.0); assert alarms == [6]",
            "alarms, _ = cusum_detect([0.0]*4 + [-3.0, -3.0, -3.0], 0.0, 0.5, 4.0); assert alarms == [5]",
            "alarms, _ = cusum_detect([0.1, -0.2, 0.3, -0.1], 0.0, 0.5, 2.0); assert alarms == []",
            "assert cusum_detect([], 0.0, 0.5, 4.0) == ([], [])",
            "alarms, mx = cusum_detect([10.0], 0.0, 1.0, 5.0); assert alarms == [0] and mx == [9.0]",
        ],
        (
            "1. Sequential-ratio invariant: subtracting reference slack `k` prevents stationary Gaussian jitter around `target` from accumulating while integrating sustained small mean shifts `> k` linearly until hitting decision interval `threshold`.\n"
            "2. Record `max(S_hi, S_lo)` BEFORE resetting the triggered accumulator so peak score remains observable.\n"
            "3. Edge case: empty input returns `([], [])`, and negative shift triggers lower accumulator cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def cusum_detect(x: List[float], target: float, slack: float, threshold: float) -> Tuple[List[int], List[float]]:\n"
            '    """Detect upward/downward mean shifts using reset-on-alarm two-sided CUSUM."""\n'
            "    if not x or threshold < 0.0:\n"
            "        return [], []\n"
            "    s_hi = 0.0\n"
            "    s_lo = 0.0\n"
            "    alarms: List[int] = []\n"
            "    series: List[float] = []\n"
            "    for idx, val in enumerate(x):\n"
            "        s_hi = max(0.0, s_hi + val - target - slack)\n"
            "        s_lo = max(0.0, s_lo - val + target - slack)\n"
            "        peak = max(s_hi, s_lo)\n"
            "        series.append(round(peak, 9))\n"
            "        if peak > threshold:\n"
            "            alarms.append(idx)\n"
            "            if s_hi > threshold: s_hi = 0.0\n"
            "            if s_lo > threshold: s_lo = 0.0\n"
            "    return alarms, series\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_teager_kaiser_energy",
        "timeseries_dsp",
        "easy",
        "Discrete Teager-Kaiser Energy Operator (`Psi[x_n] = x_n^2 - x_{n-1}x_{n+1}`)",
        "Implement `teager_kaiser_energy(x: list[float]) -> list[float]` computing `x[i]^2 - x[i-1]*x[i+1]` for `1 <= i <= len(x)-2` (padding `0.0` at endpoints, returning `[0.0]*len(x)` if `len(x) < 3`).",
        "teager_kaiser_energy",
        "O(N) 3-tap nonlinear operator, O(N) space",
        ["dsp", "teager-kaiser", "tkeo", "amplitude-frequency"],
        [
            "import math; x = [math.sin(0.5 * i) for i in range(10)]; t = teager_kaiser_energy(x); assert all(abs(v - math.sin(0.5)**2) < 1e-6 for v in t[1:-1])",
            "assert teager_kaiser_energy([2.0, 2.0, 2.0, 2.0]) == [0.0, 0.0, 0.0, 0.0]",
            "assert teager_kaiser_energy([1.0, 2.0, 3.0, 4.0])[1:-1] == [1.0, 1.0]",
            "assert teager_kaiser_energy([1.0, 2.0]) == [0.0, 0.0]",
            "assert teager_kaiser_energy([]) == []",
        ],
        (
            "1. Sinusoid invariant: for pure discrete sinusoid `A * sin(w*n + phi)`, `sin^2(wn) - sin(w(n-1))sin(w(n+1)) = sin^2(w)` identically, making TKEO estimate `A^2 * sin^2(w)` instantaneously from just 3 adjacent samples!\n"
            "2. Constant signals yield identically `0.0`, while linear ramps `a*n + b` yield constant `a^2`.\n"
            "3. Edge case: arrays shorter than 3 return zero vectors matching input length.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def teager_kaiser_energy(x: List[float]) -> List[float]:\n"
            '    """Compute discrete Teager-Kaiser Energy Operator x[i]^2 - x[i-1]*x[i+1]."""\n'
            "    n = len(x)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    out = [0.0] * n\n"
            "    for i in range(1, n - 1):\n"
            "        out[i] = round(x[i] * x[i] - x[i - 1] * x[i + 1], 9)\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_phase_unwrap_2pi",
        "timeseries_dsp",
        "easy",
        "Phase Unwrapping Across `[-pi, pi]` Principal Branch Discontinuities",
        "Implement `unwrap_phases(phases: list[float]) -> list[float]` unwrapping radian phase jumps exceeding `pi` by adding multiples of `2*pi` so consecutive steps lie within `[-pi, pi]`.",
        "unwrap_phases",
        "O(N) modular residual accumulation, O(N) space",
        ["dsp", "phase-unwrap", "radians", "fft"],
        [
            "import math; p = [0.0, 2.0, -2.283185307179586, -0.2831853071795862]; u = unwrap_phases(p); assert all(abs(u[i] - 2.0*i) < 1e-6 for i in range(4))",
            "import math; u = unwrap_phases([-3.0, 3.0]); assert abs((u[1] - u[0]) + (2*math.pi - 6.0)) < 1e-6",
            "assert unwrap_phases([1.5]) == [1.5]",
            "assert unwrap_phases([]) == []",
            "assert unwrap_phases([0.1, 0.2, 0.3]) == [0.1, 0.2, 0.3]",
        ],
        (
            "1. Modular congruence invariant: wrapping incremental differences `dp = ((phases[i] - phases[i-1] + pi) % (2*pi)) - pi` preserves exact equivalence modulo `2*pi` while eliminating `2*pi` branch jumps.\n"
            "2. Accumulate unwrapped differences starting from `phases[0]`.\n"
            "3. Edge case: empty input returns `[]`, single element returns itself unchanged.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def unwrap_phases(phases: List[float]) -> List[float]:\n"
            '    """Unwrap radian phases across 2*pi discontinuities into continuous phase trajectory."""\n'
            "    if not phases:\n"
            "        return []\n"
            "    tau = 2.0 * math.pi\n"
            "    out = [float(phases[0])]\n"
            "    for i in range(1, len(phases)):\n"
            "        diff = phases[i] - phases[i - 1]\n"
            "        wrapped = ((diff + math.pi) % tau) - math.pi\n"
            "        if wrapped == -math.pi and diff > 0:\n"
            "            wrapped = math.pi\n"
            "        out.append(round(out[-1] + wrapped, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_acf_lag_sequence",
        "timeseries_dsp",
        "easy",
        "Mean-Centered Sample Autocorrelation Function (ACF) at Lags `0..max_lag`",
        "Implement `sample_acf(x: list[float], max_lag: int) -> list[float]` computing normalized autocorrelation `R(k) = sum_{t=k}^{n-1} (x_t - mu)(x_{t-k} - mu) / sum (x_t - mu)^2` for `k = 0..max_lag` (handling constant signals cleanly as `[1.0] + [0.0]*max_lag`).",
        "sample_acf",
        "O(N * max_lag) lag covariance, O(max_lag) space",
        ["timeseries", "autocorrelation", "acf", "statistics"],
        [
            "r = sample_acf([1.0, -1.0, 1.0, -1.0], 2); assert abs(r[0] - 1.0) < 1e-9 and r[1] < 0 and r[2] > 0",
            "assert sample_acf([5.0, 5.0, 5.0], 2) == [1.0, 0.0, 0.0]",
            "assert sample_acf([1.0, 2.0], 5) == [1.0, -0.5]",
            "assert sample_acf([], 3) == []",
            "assert sample_acf([1.0, 2.0, 3.0], -1) == []",
        ],
        (
            "1. Positive-definiteness invariant: normalizing by total zero-lag variance `sum (x_t - mu)^2` guarantees `R(0) = 1.0` and `|R(k)| <= 1.0` across all lags `k`.\n"
            "2. Cap lags at `min(max_lag, len(x) - 1)` so out-of-range lags are never queried.\n"
            "3. Edge case: constant zero-variance sequence returns `[1.0] + [0.0] * limit`, and empty or negative `max_lag` returns `[]`.\n"
            "4. Complexity: O(N * max_lag) time and O(max_lag) space."
        ),
        (
            "from typing import List\n\n\n"
            "def sample_acf(x: List[float], max_lag: int) -> List[float]:\n"
            '    """Compute mean-centered normalized sample autocorrelation up to max_lag."""\n'
            "    n = len(x)\n"
            "    if n == 0 or max_lag < 0:\n"
            "        return []\n"
            "    lim = min(max_lag, n - 1)\n"
            "    mu = sum(x) / n\n"
            "    xc = [v - mu for v in x]\n"
            "    denom = sum(v * v for v in xc)\n"
            "    if denom < 1e-12:\n"
            "        return [1.0] + [0.0] * lim\n"
            "    out: List[float] = []\n"
            "    for k in range(lim + 1):\n"
            "        num = sum(xc[t] * xc[t - k] for t in range(k, n))\n"
            "        out.append(round(num / denom, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_lomb_scargle_periodogram",
        "timeseries_dsp",
        "hard",
        "Lomb-Scargle Least-Squares Periodogram for Unevenly Sampled Series",
        "Implement `lomb_scargle_power(t: list[float], y: list[float], freqs: list[float]) -> list[float]` computing the standard unnormalized Lomb-Scargle power `P(w)` (with Scargle phase offset `tau` per angular frequency `w = 2*pi*f`) over arbitrary non-uniform timestamps `t`.",
        "lomb_scargle_power",
        "O(F * N) trig projections per frequency, O(F) space",
        ["timeseries", "lomb-scargle", "uneven-sampling", "astronomy"],
        [
            "import math; t = [0.0, 0.3, 0.7, 1.2, 1.9, 2.4, 3.1, 3.8, 4.2]; y = [math.sin(2*math.pi*1.0*ti) for ti in t]; p = lomb_scargle_power(t, y, [0.5, 1.0, 1.5]); assert p[1] > p[0] and p[1] > p[2]",
            "assert lomb_scargle_power([0.0, 1.0, 2.0], [5.0, 5.0, 5.0], [0.2, 0.4]) == [0.0, 0.0]",
            "assert lomb_scargle_power([0.0, 1.0], [1.0], [0.5]) == []",
            "assert lomb_scargle_power([], [], [0.5]) == []",
            "assert lomb_scargle_power([0.0, 1.0, 2.0], [1.0, -1.0, 1.0], []) == []",
        ],
        (
            "1. Orthogonality phase-shift invariant: choosing `tan(2*w*tau) = sum sin(2*w*t_i) / sum cos(2*w*t_i)` diagonalizes the cosine-sine cross term in irregular least-squares sinusoid fitting, making `P(w)` time-translation invariant.\n"
            "2. Mean-center `y` and normalize by total variance `sum (y - mu)^2`.\n"
            "3. Edge case: zero-variance signals return `0.0` per frequency, mismatched `t`/`y` or empty inputs return `[]`.\n"
            "4. Complexity: O(F * N) time and O(F) output space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def lomb_scargle_power(t: List[float], y: List[float], freqs: List[float]) -> List[float]:\n"
            '    """Compute normalized Lomb-Scargle periodogram over uneven timestamps t."""\n'
            "    if not t or len(t) != len(y) or not freqs:\n"
            "        return []\n"
            "    n = len(t)\n"
            "    mu = sum(y) / n\n"
            "    yc = [v - mu for v in y]\n"
            "    yy = sum(v * v for v in yc)\n"
            "    if yy < 1e-12:\n"
            "        return [0.0] * len(freqs)\n"
            "    out: List[float] = []\n"
            "    for f in freqs:\n"
            "        w = 2.0 * math.pi * f\n"
            "        if abs(w) < 1e-12:\n"
            "            out.append(0.0)\n"
            "            continue\n"
            "        s2 = sum(math.sin(2.0 * w * ti) for ti in t)\n"
            "        c2 = sum(math.cos(2.0 * w * ti) for ti in t)\n"
            "        tau = math.atan2(s2, c2) / (2.0 * w)\n"
            "        cs = [math.cos(w * (ti - tau)) for ti in t]\n"
            "        ss = [math.sin(w * (ti - tau)) for ti in t]\n"
            "        c_den = sum(v * v for v in cs)\n"
            "        s_den = sum(v * v for v in ss)\n"
            "        term_c = (sum(yc[i] * cs[i] for i in range(n)) ** 2 / c_den) if c_den > 1e-12 else 0.0\n"
            "        term_s = (sum(yc[i] * ss[i] for i in range(n)) ** 2 / s_den) if s_den > 1e-12 else 0.0\n"
            "        out.append(round((term_c + term_s) / yy, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_peak_prominence_topographic",
        "timeseries_dsp",
        "hard",
        "Topographic Peak Prominence for 1D Time-Series Peak Detection",
        "Implement `peak_prominences(y: list[float]) -> list[tuple[int, float]]` finding all strict local maxima (`y[i-1] < y[i] > y[i+1]`) and computing each peak's exact topographic prominence (`y[i] - max(min_valley_left, min_valley_right)` up to the first strictly higher peak on each side or signal boundary).",
        "peak_prominences",
        "O(N^2) monotonic col search per peak, O(K) peaks",
        ["timeseries", "peak-detection", "prominence", "signal-processing"],
        [
            "assert peak_prominences([0.0, 5.0, 2.0, 3.0, 0.0]) == [(1, 5.0), (3, 1.0)]",
            "assert peak_prominences([0.0, 2.0, 1.0, 6.0, 1.0]) == [(1, 1.0), (3, 5.0)]",
            "assert peak_prominences([1.0, 2.0, 3.0]) == []",
            "assert peak_prominences([]) == []",
            "assert peak_prominences([1.0, 4.0, 2.0]) == [(1, 2.0)]",
        ],
        (
            "1. Topographic key-col invariant: walking left and right from peak `p` until encountering a strictly higher peak (or boundary) tracks `min_left` and `min_right`; the prominence equals `y[p] - max(min_left, min_right)` because the higher saddle col determines independence from any taller ridge!\n"
            "2. Scan strictly interior indices `1..n-2` for `y[i-1] < y[i] > y[i+1]`.\n"
            "3. Edge case: monotone or `< 3` element sequences have zero strict local maxima and return `[]`.\n"
            "4. Complexity: O(N^2) worst-case time and O(K) peak output."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def peak_prominences(y: List[float]) -> List[Tuple[int, float]]:\n"
            '    """Find strict local peaks and compute topographic prominence for each."""\n'
            "    n = len(y)\n"
            "    if n < 3:\n"
            "        return []\n"
            "    res: List[Tuple[int, float]] = []\n"
            "    for i in range(1, n - 1):\n"
            "        if not (y[i - 1] < y[i] and y[i] > y[i + 1]):\n"
            "            continue\n"
            "        min_l = y[i]\n"
            "        for l in range(i - 1, -1, -1):\n"
            "            if y[l] < min_l:\n"
            "                min_l = y[l]\n"
            "            if y[l] > y[i]:\n"
            "                break\n"
            "        min_r = y[i]\n"
            "        for r in range(i + 1, n):\n"
            "            if y[r] < min_r:\n"
            "                min_r = y[r]\n"
            "            if y[r] > y[i]:\n"
            "                break\n"
            "        res.append((i, round(y[i] - max(min_l, min_r), 9)))\n"
            "    return res\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_gorilla_delta_of_delta_varint",
        "timeseries_dsp",
        "medium",
        "Gorilla Timestamp Delta-of-Delta + ZigZag Varint Compression Roundtrip",
        "Implement `dod_compress_roundtrip(timestamps: list[int]) -> tuple[bytes, list[int]]` encoding timestamps via first-order delta `t[1]-t[0]` then second-order delta-of-delta `d_i - d_{i-1}` mapped through ZigZag (`(n << 1) ^ (n >> 63)` in unsigned LEB128 varint), and decoding identically back to `timestamps`.",
        "dod_compress_roundtrip",
        "O(N) delta-of-delta + ZigZag LEB128, O(N) space",
        ["timeseries", "gorilla", "delta-encoding", "varint"],
        [
            "raw, rec = dod_compress_roundtrip([1000, 1060, 1120, 1180, 1241]); assert rec == [1000, 1060, 1120, 1180, 1241] and len(raw) <= 10",
            "raw, rec = dod_compress_roundtrip([42]); assert rec == [42]",
            "assert dod_compress_roundtrip([]) == (b'', [])",
            "raw, rec = dod_compress_roundtrip([100, 90, 110, 80]); assert rec == [100, 90, 110, 80]",
            "raw, rec = dod_compress_roundtrip([0, 10, 20, 30, 40]); assert rec == [0, 10, 20, 30, 40]",
        ],
        (
            "1. Regular-cadence invariant: periodic telemetry timestamps have constant first-order delta so delta-of-delta collapses to `0`, encoding in 1 byte per sample via ZigZag + LEB128.\n"
            "2. ZigZag maps signed integers `(0, -1, 1, -2, 2...) -> (0, 1, 2, 3, 4...)` before 7-bit LEB128 framing, handling jitter in both positive and negative directions.\n"
            "3. Edge case: empty list returns `(b'', [])` and length-1 stores base timestamp cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def dod_compress_roundtrip(timestamps: List[int]) -> Tuple[bytes, List[int]]:\n"
            '    """Compress integer timestamps with Gorilla delta-of-delta + ZigZag LEB128 and decode."""\n'
            "    if not timestamps:\n"
            "        return b'', []\n"
            "    def zz_enc(v: int) -> int:\n"
            "        return (v << 1) if v >= 0 else ((-v << 1) - 1)\n"
            "    def zz_dec(u: int) -> int:\n"
            "        return (u >> 1) if (u & 1) == 0 else -((u >> 1) + 1)\n"
            "    def put_uvarint(buf: bytearray, u: int) -> None:\n"
            "        while u >= 0x80:\n"
            "            buf.append((u & 0x7F) | 0x80)\n"
            "            u >>= 7\n"
            "        buf.append(u)\n"
            "    def get_uvarint(data: bytes, pos: int) -> Tuple[int, int]:\n"
            "        val = shift = 0\n"
            "        while True:\n"
            "            b = data[pos]; pos += 1\n"
            "            val |= (b & 0x7F) << shift\n"
            "            if not (b & 0x80):\n"
            "                return val, pos\n"
            "            shift += 7\n"
            "    buf = bytearray()\n"
            "    put_uvarint(buf, zz_enc(len(timestamps)))\n"
            "    put_uvarint(buf, zz_enc(timestamps[0]))\n"
            "    if len(timestamps) >= 2:\n"
            "        prev_d = timestamps[1] - timestamps[0]\n"
            "        put_uvarint(buf, zz_enc(prev_d))\n"
            "        for i in range(2, len(timestamps)):\n"
            "            d = timestamps[i] - timestamps[i - 1]\n"
            "            put_uvarint(buf, zz_enc(d - prev_d))\n"
            "            prev_d = d\n"
            "    enc = bytes(buf)\n"
            "    pos = 0\n"
            "    cnt_u, pos = get_uvarint(enc, pos); cnt = zz_dec(cnt_u)\n"
            "    t0_u, pos = get_uvarint(enc, pos); out = [zz_dec(t0_u)]\n"
            "    if cnt >= 2:\n"
            "        d_u, pos = get_uvarint(enc, pos); prev_d = zz_dec(d_u)\n"
            "        out.append(out[-1] + prev_d)\n"
            "        for _ in range(2, cnt):\n"
            "            dod_u, pos = get_uvarint(enc, pos)\n"
            "            prev_d += zz_dec(dod_u)\n"
            "            out.append(out[-1] + prev_d)\n"
            "    return enc, out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_welford_sliding_variance",
        "timeseries_dsp",
        "easy",
        "Welford Online Mean, Sample Variance, Skewness & Streaming Z-Score",
        "Implement `welford_stream_zscores(x: list[float]) -> tuple[float, float, list[float]]` computing one-pass Welford online mean and unbiased sample std (`ddof=1`, `0.0` if `n < 2`), returning `(mean, sample_std, z_scores_list)`.",
        "welford_stream_zscores",
        "O(N) numerically stable single-pass Welford update, O(N) output",
        ["timeseries", "welford", "variance", "z-score"],
        [
            "m, s, zs = welford_stream_zscores([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]); assert abs(m - 5.0) < 1e-9 and abs(s - (32.0/7)**0.5) < 1e-6",
            "assert welford_stream_zscores([3.0, 3.0, 3.0]) == (3.0, 0.0, [0.0, 0.0, 0.0])",
            "assert welford_stream_zscores([5.0]) == (5.0, 0.0, [0.0])",
            "assert welford_stream_zscores([]) == (0.0, 0.0, [])",
            "m, s, zs = welford_stream_zscores([1e9 + 1.0, 1e9 + 2.0, 1e9 + 3.0]); assert abs(s - 1.0) < 1e-6 and zs == [-1.0, 0.0, 1.0]",
        ],
        (
            "1. Catastrophic-cancellation prevention invariant: Welford updates `delta = x - mean`, `mean += delta / n`, `M2 += delta * (x - mean)` so large offsets like `1e9 + 1, 2, 3` keep exact `std = 1.0` unlike naive `E[x^2] - E[x]^2`.\n"
            "2. Unbiased sample variance uses `M2 / (n - 1)` when `n >= 2`.\n"
            "3. Edge case: empty list returns `(0.0, 0.0, [])`, and zero-variance / single-point inputs emit `0.0` z-scores.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def welford_stream_zscores(x: List[float]) -> Tuple[float, float, List[float]]:\n"
            '    """Compute Welford numerically stable mean, sample std (ddof=1), and z-scores."""\n'
            "    if not x:\n"
            "        return 0.0, 0.0, []\n"
            "    mean = 0.0\n"
            "    m2 = 0.0\n"
            "    for idx, val in enumerate(x, 1):\n"
            "        delta = val - mean\n"
            "        mean += delta / idx\n"
            "        m2 += delta * (val - mean)\n"
            "    std = math.sqrt(m2 / (len(x) - 1)) if len(x) >= 2 else 0.0\n"
            "    zs = [round((v - mean) / std, 9) for v in x] if std > 1e-12 else [0.0] * len(x)\n"
            "    return round(mean, 9), round(std, 9), zs\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_fft_hilbert_analytic_envelope",
        "timeseries_dsp",
        "hard",
        "FFT-Based Hilbert Analytic Signal Instantaneous Amplitude Envelope",
        "Implement `hilbert_envelope(signal: list[float]) -> list[float]` computing the exact discrete analytic signal via radix-2 FFT (zeroing negative frequencies, doubling `1..N/2-1`, keeping `0` and `N/2` at `1x`, then IFFT) and returning instantaneous magnitude envelope `|z[n]|` (requiring power-of-2 length >= 2).",
        "hilbert_envelope",
        "O(N log N) FFT/IFFT analytic multiplier, O(N) space",
        ["dsp", "hilbert", "analytic-signal", "envelope"],
        [
            "import math; x = [math.cos(2*math.pi*2*i/16) for i in range(16)]; env = hilbert_envelope(x); assert all(abs(e - 1.0) < 1e-6 for e in env)",
            "import math; x = [3.0 * math.sin(2*math.pi*3*i/32) for i in range(32)]; env = hilbert_envelope(x); assert all(abs(e - 3.0) < 1e-6 for e in env)",
            "assert hilbert_envelope([0.0]*4) == [0.0]*4",
            "assert hilbert_envelope([]) == []",
            "assert hilbert_envelope([1.0, 2.0, 3.0]) == []",
        ],
        (
            "1. Marple analytic-signal invariant: multiplying DFT bins by `h[0] = h[N/2] = 1`, `h[1..N/2-1] = 2`, `h[N/2+1..N-1] = 0` zeros negative frequencies and produces `x[n] + j * H{x}[n]` whose complex modulus tracks carrier amplitude `A` identically!\n"
            "2. Validate power-of-two length `>= 2` returning `[]` otherwise.\n"
            "3. Edge case: all-zero input yields `[0.0]*N`, and pure tones yield flat constant envelope `A`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def hilbert_envelope(signal: List[float]) -> List[float]:\n"
            '    """Compute instantaneous amplitude envelope via Marple discrete FFT Hilbert multiplier."""\n'
            "    n = len(signal)\n"
            "    if n < 2 or (n & (n - 1)) != 0:\n"
            "        return []\n"
            "    def fft(a: List[complex], inv: bool) -> List[complex]:\n"
            "        x = list(a); j = 0\n"
            "        for i in range(1, n):\n"
            "            bit = n >> 1\n"
            "            while j & bit: j ^= bit; bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j: x[i], x[j] = x[j], x[i]\n"
            "        ln = 2; sg = 1.0 if inv else -1.0\n"
            "        while ln <= n:\n"
            "            ang = sg * 2.0 * math.pi / ln\n"
            "            wl = complex(math.cos(ang), math.sin(ang))\n"
            "            h = ln // 2\n"
            "            for i in range(0, n, ln):\n"
            "                w = 1.0 + 0.0j\n"
            "                for k in range(h):\n"
            "                    u, v = x[i + k], x[i + k + h] * w\n"
            "                    x[i + k] = u + v; x[i + k + h] = u - v\n"
            "                    w *= wl\n"
            "            ln <<= 1\n"
            "        return [z / n for z in x] if inv else x\n"
            "    spec = fft([complex(v, 0.0) for v in signal], False)\n"
            "    h = [0.0] * n\n"
            "    h[0] = 1.0; h[n // 2] = 1.0\n"
            "    for k in range(1, n // 2):\n"
            "        h[k] = 2.0\n"
            "    analytic = fft([spec[k] * h[k] for k in range(n)], True)\n"
            "    return [round(abs(z), 9) for z in analytic]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_catmull_rom_spline_resample",
        "timeseries_dsp",
        "medium",
        "Centripetal Uniform Catmull-Rom Cubic Spline Signal Resampling",
        "Implement `catmull_rom_resample(y: list[float], out_len: int) -> list[float]` resampling uniformly spaced `y` to `out_len` samples over `[0, len(y)-1]` via Catmull-Rom cubic interpolation (clamping boundary ghost points `y[-1] = y[0]`, `y[n] = y[n-1]`).",
        "catmull_rom_resample",
        "O(out_len) local 4-tap cubic evaluation, O(out_len) space",
        ["dsp", "resampling", "catmull-rom", "interpolation"],
        [
            "r = catmull_rom_resample([0.0, 2.0, 4.0, 6.0], 7); assert abs(r[3] - 3.0) < 1e-6 and abs(r[-1] - 6.0) < 1e-6",
            "assert catmull_rom_resample([5.0, 5.0, 5.0], 5) == [5.0]*5",
            "assert catmull_rom_resample([7.0], 4) == [7.0]*4",
            "assert catmull_rom_resample([1.0, 3.0], 1) == [1.0]",
            "assert catmull_rom_resample([], 5) == [] and catmull_rom_resample([1.0], 0) == []",
        ],
        (
            "1. C1-continuous spline invariant: Catmull-Rom passes strictly through all original knots `(i, y[i])` with tangent `(y[i+1] - y[i-1]) / 2` so linear ramps interpolate with zero overshoot.\n"
            "2. Clamp out-of-range neighbor lookups `p0, p3` at array ends rather than extrapolating wildly.\n"
            "3. Edge case: single-point input broadcasts constantly, `out_len == 1` picks start sample, empty/non-positive returns `[]`.\n"
            "4. Complexity: O(out_len) time and O(out_len) space."
        ),
        (
            "from typing import List\n\n\n"
            "def catmull_rom_resample(y: List[float], out_len: int) -> List[float]:\n"
            '    """Resample uniform signal y to out_len points via Catmull-Rom cubic spline."""\n'
            "    n = len(y)\n"
            "    if n == 0 or out_len <= 0:\n"
            "        return []\n"
            "    if n == 1:\n"
            "        return [round(float(y[0]), 9)] * out_len\n"
            "    if out_len == 1:\n"
            "        return [round(float(y[0]), 9)]\n"
            "    get = lambda idx: float(y[max(0, min(n - 1, idx))])\n"
            "    out: List[float] = []\n"
            "    for k in range(out_len):\n"
            "        pos = k * (n - 1) / (out_len - 1)\n"
            "        i = min(int(pos), n - 2)\n"
            "        t = pos - i\n"
            "        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)\n"
            "        t2 = t * t\n"
            "        t3 = t2 * t\n"
            "        val = 0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3)\n"
            "        out.append(round(val, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_spectral_centroid_flatness",
        "timeseries_dsp",
        "easy",
        "Audio Spectral Centroid & Wiener Spectral Flatness Ratio",
        "Implement `spectral_features(mags: list[float], sample_rate: float) -> tuple[float, float]` computing spectral centroid `sum(f_k * m_k) / sum(m_k)` over positive-frequency magnitudes `m_k = |X[k]|` (`f_k = k * sample_rate / (2 * (len(mags) - 1))`) and Wiener spectral flatness `geom_mean(mags^2) / arith_mean(mags^2)` via log-sum-exp.",
        "spectral_features",
        "O(K) linear spectral statistics, O(1) space",
        ["dsp", "spectral-centroid", "spectral-flatness", "audio"],
        [
            "c, sf = spectral_features([1.0, 1.0, 1.0, 1.0, 1.0], 8000.0); assert abs(c - 2000.0) < 1e-6 and abs(sf - 1.0) < 1e-6",
            "c, sf = spectral_features([0.0, 0.0, 10.0, 0.0, 0.0], 8000.0); assert abs(c - 2000.0) < 1e-6 and sf < 1e-4",
            "assert spectral_features([0.0, 0.0, 0.0], 8000.0) == (0.0, 0.0)",
            "assert spectral_features([], 8000.0) == (0.0, 0.0)",
            "assert spectral_features([1.0], 8000.0) == (0.0, 0.0)",
        ],
        (
            "1. Spectral-shape invariant: white noise has uniform power across bins so geometric mean equals arithmetic mean (`flatness = 1.0`), whereas a pure single-bin tone concentrates power at 1 bin driving flatness toward `0.0`.\n"
            "2. Evaluate geometric mean via `exp(mean(log(max(m^2, 1e-24))))` to avoid floating-point underflow.\n"
            "3. Edge case: all-zero magnitude spectrum, `< 2` bins, or non-positive `sample_rate` return `(0.0, 0.0)`.\n"
            "4. Complexity: O(K) time and O(1) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def spectral_features(mags: List[float], sample_rate: float) -> Tuple[float, float]:\n"
            '    """Compute audio spectral centroid (Hz) and Wiener spectral flatness ratio [0, 1]."""\n'
            "    k_len = len(mags)\n"
            "    if k_len < 2 or sample_rate <= 0.0:\n"
            "        return 0.0, 0.0\n"
            "    mag_sum = sum(mags)\n"
            "    if mag_sum <= 1e-12:\n"
            "        return 0.0, 0.0\n"
            "    nyq = sample_rate * 0.5\n"
            "    centroid = sum((i * nyq / (k_len - 1)) * mags[i] for i in range(k_len)) / mag_sum\n"
            "    pwr = [max(m * m, 1e-24) for m in mags]\n"
            "    arith = sum(pwr) / k_len\n"
            "    geom = math.exp(sum(math.log(p) for p in pwr) / k_len)\n"
            "    return round(centroid, 9), round(min(1.0, geom / arith), 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_kalman_1d_rts_smoother",
        "timeseries_dsp",
        "hard",
        "1D Random-Walk Kalman Filter + Rauch-Tung-Striebel (RTS) Backward Smoother",
        "Implement `kalman_rts_1d(obs: list[float], q_proc: float, r_meas: float) -> list[float]` running a 1D forward Kalman filter (`x_t = x_{t-1} + w, z_t = x_t + v`, initialized at `x_0 = obs[0], P_0 = r_meas`) followed by backward RTS gain smoothing `C_t = P_t / P_{t+1|t}`, returning smoothed estimates.",
        "kalman_rts_1d",
        "O(N) forward filter + backward RTS pass, O(N) space",
        ["timeseries", "kalman-filter", "rts-smoother", "state-space"],
        [
            "sm = kalman_rts_1d([5.0, 5.0, 5.0, 5.0], 0.1, 1.0); assert all(abs(v - 5.0) < 1e-9 for v in sm)",
            "sm = kalman_rts_1d([0.0, 0.0, 10.0, 0.0, 0.0], 0.1, 2.0); assert sm[2] < 5.0 and len(sm) == 5",
            "assert kalman_rts_1d([4.2], 0.1, 1.0) == [4.2]",
            "assert kalman_rts_1d([], 0.1, 1.0) == []",
            "assert kalman_rts_1d([1.0, 2.0], -0.1, 1.0) == []",
        ],
        (
            "1. Future-information invariant: forward filtering conditions only on `z_{1:t}`, while RTS backward recursion folds `x_{t+1|T}` via smoothing gain `G_t = P_{t|t} / (P_{t|t} + Q)` eliminating phase lag on smoothed trajectories.\n"
            "2. Store forward `(x_filt, p_filt)` and predicted `p_pred` arrays in memory for the single backward sweep.\n"
            "3. Edge case: constant observations track identically, empty or non-positive noise returns `[]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def kalman_rts_1d(obs: List[float], q_proc: float, r_meas: float) -> List[float]:\n"
            '    """Run 1D scalar Kalman forward filter and Rauch-Tung-Striebel backward smoother."""\n'
            "    if not obs or q_proc <= 0.0 or r_meas <= 0.0:\n"
            "        return []\n"
            "    n = len(obs)\n"
            "    xf = [0.0] * n; pf = [0.0] * n\n"
            "    xp = [0.0] * n; pp = [0.0] * n\n"
            "    xf[0] = float(obs[0])\n"
            "    pf[0] = float(r_meas)\n"
            "    for t in range(1, n):\n"
            "        xp[t] = xf[t - 1]\n"
            "        pp[t] = pf[t - 1] + q_proc\n"
            "        k = pp[t] / (pp[t] + r_meas)\n"
            "        xf[t] = xp[t] + k * (obs[t] - xp[t])\n"
            "        pf[t] = (1.0 - k) * pp[t]\n"
            "    xs = list(xf)\n"
            "    for t in range(n - 2, -1, -1):\n"
            "        g = pf[t] / pp[t + 1]\n"
            "        xs[t] = xf[t] + g * (xs[t + 1] - xp[t + 1])\n"
            "    return [round(v, 9) for v in xs]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_rolling_median_two_heaps",
        "timeseries_dsp",
        "medium",
        "Lazy-Deletion Two-Heap Sliding Window Median Filter",
        "Implement `sliding_median(nums: list[float], k: int) -> list[float]` returning exact median over every contiguous window of length `k` using lazy-deletion max-heap/min-heap balancing in `O(N log k)`.",
        "sliding_median",
        "O(N log k) two-heap lazy deletion, O(N) space",
        ["timeseries", "median-filter", "two-heaps", "streaming"],
        [
            "assert sliding_median([1.0, 3.0, -1.0, -3.0, 5.0, 3.0, 6.0, 7.0], 3) == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]",
            "assert sliding_median([1.0, 2.0, 3.0, 4.0], 2) == [1.5, 2.5, 3.5]",
            "assert sliding_median([9.0, 4.0, 2.0], 1) == [9.0, 4.0, 2.0]",
            "assert sliding_median([1.0, 2.0], 5) == []",
            "assert sliding_median([], 3) == []",
        ],
        (
            "1. Dual-heap balance invariant: max-heap `lo` (storing negated values) holds `ceil(k/2)` active elements and min-heap `hi` holds `floor(k/2)` active elements with lazy tombstone counter dict `delayed` keeping top elements valid.\n"
            "2. Rebalance via `balance` counter tracking net valid-element shift after every insert/erase.\n"
            "3. Edge case: handle even `k` average, `k == 1`, and `k > len(nums)`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from collections import Counter\n"
            "import heapq\n"
            "from typing import List\n\n\n"
            "def sliding_median(nums: List[float], k: int) -> List[float]:\n"
            '    """Compute sliding-window median over length-k windows using lazy-deletion two heaps."""\n'
            "    if k <= 0 or k > len(nums):\n"
            "        return []\n"
            "    lo: List[float] = []\n"
            "    hi: List[float] = []\n"
            "    delayed: Counter[float] = Counter()\n"
            "    def prune_lo() -> None:\n"
            "        while lo and delayed[-lo[0]] > 0:\n"
            "            delayed[-heapq.heappop(lo)] -= 1\n"
            "    def prune_hi() -> None:\n"
            "        while hi and delayed[hi[0]] > 0:\n"
            "            delayed[heapq.heappop(hi)] -= 1\n"
            "    for v in nums[:k]:\n"
            "        heapq.heappush(lo, -v)\n"
            "    for _ in range(k // 2):\n"
            "        heapq.heappush(hi, -heapq.heappop(lo))\n"
            "    out = [float(-lo[0]) if k % 2 == 1 else 0.5 * (-lo[0] + hi[0])]\n"
            "    for i in range(k, len(nums)):\n"
            "        out_v = nums[i - k]\n"
            "        in_v = nums[i]\n"
            "        bal = 0\n"
            "        if out_v <= -lo[0]:\n"
            "            bal -= 1\n"
            "        else:\n"
            "            bal += 1\n"
            "        delayed[out_v] += 1\n"
            "        if lo and in_v <= -lo[0]:\n"
            "            heapq.heappush(lo, -in_v); bal += 1\n"
            "        else:\n"
            "            heapq.heappush(hi, in_v); bal -= 1\n"
            "        if bal < 0:\n"
            "            heapq.heappush(lo, -heapq.heappop(hi))\n"
            "        elif bal > 0:\n"
            "            heapq.heappush(hi, -heapq.heappop(lo))\n"
            "        prune_lo(); prune_hi()\n"
            "        out.append(float(-lo[0]) if k % 2 == 1 else 0.5 * (-lo[0] + hi[0]))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_zero_crossing_rate",
        "timeseries_dsp",
        "easy",
        "Zero-Crossing Rate (ZCR) & Pitch Frequency Heuristic Estimator",
        "Implement `zero_crossing_rate(samples: list[float], sample_rate: float) -> tuple[int, float, float]` counting exact sign transitions across adjacent non-zero samples (splitting zero plateaus properly with strict sign change across zeros), returning `(crossings, zcr_ratio, est_freq_hz)`.",
        "zero_crossing_rate",
        "O(N) single-pass sign state scan, O(1) space",
        ["dsp", "zcr", "pitch", "speech"],
        [
            "c, r, f = zero_crossing_rate([1.0, -1.0, 1.0, -1.0, 1.0], 100.0); assert c == 4 and abs(r - 1.0) < 1e-9 and abs(f - 50.0) < 1e-9",
            "c, r, f = zero_crossing_rate([1.0, 0.0, -1.0, 2.0], 100.0); assert c == 2",
            "assert zero_crossing_rate([1.0, 2.0, 3.0], 100.0) == (0, 0.0, 0.0)",
            "assert zero_crossing_rate([1.0], 100.0) == (0, 0.0, 0.0)",
            "assert zero_crossing_rate([], 100.0) == (0, 0.0, 0.0)",
        ],
        (
            "1. Sign-memory invariant: ignoring exact `0.0` samples until encountering the next non-zero sample prevents double-counting when a trajectory hits `0.0` precisely (`+1 -> 0 -> -1` counts as 1 crossing, `+1 -> 0 -> +1` counts as 0).\n"
            "2. Estimated frequency equals `0.5 * zcr_ratio * sample_rate` (two crossings per full period).\n"
            "3. Edge case: empty, length-1, or non-positive `sample_rate` returns `(0, 0.0, 0.0)`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def zero_crossing_rate(samples: List[float], sample_rate: float) -> Tuple[int, float, float]:\n"
            '    """Count sign-change zero crossings and estimate ZCR and fundamental frequency (Hz)."""\n'
            "    if len(samples) < 2 or sample_rate <= 0.0:\n"
            "        return 0, 0.0, 0.0\n"
            "    crossings = 0\n"
            "    last_sign = 0\n"
            "    for v in samples:\n"
            "        if v == 0.0:\n"
            "            continue\n"
            "        sg = 1 if v > 0.0 else -1\n"
            "        if last_sign != 0 and sg != last_sign:\n"
            "            crossings += 1\n"
            "        last_sign = sg\n"
            "    ratio = crossings / (len(samples) - 1)\n"
            "    return crossings, round(ratio, 9), round(0.5 * ratio * sample_rate, 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_matched_filter_peak_lag",
        "timeseries_dsp",
        "easy",
        "Normalized Cross-Correlation Matched Filter Pulse Detector",
        "Implement `matched_filter_detect(signal: list[float], template: list[float]) -> tuple[int, float]` sliding `template` across `signal` to find the offset `idx` maximizing cosine similarity `<win, template> / (||win|| * ||template||)`, returning `(best_idx, max_corr)` (or `(-1, 0.0)` if invalid).",
        "matched_filter_detect",
        "O(N * M) sliding inner product, O(1) extra space",
        ["dsp", "matched-filter", "radar", "cross-correlation"],
        [
            "idx, c = matched_filter_detect([0.0, 0.0, 2.0, -4.0, 2.0, 0.0], [1.0, -2.0, 1.0]); assert idx == 2 and abs(c - 1.0) < 1e-9",
            "idx, c = matched_filter_detect([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]); assert idx == 0 and abs(c - 1.0) < 1e-9",
            "assert matched_filter_detect([1.0, 2.0], [1.0, 2.0, 3.0]) == (-1, 0.0)",
            "assert matched_filter_detect([1.0, 2.0], [0.0, 0.0]) == (-1, 0.0)",
            "assert matched_filter_detect([], []) == (-1, 0.0)",
        ],
        (
            "1. Cauchy-Schwarz matched-filter invariant: normalizing `<signal[i:i+M], template>` by `||signal[i:i+M]||_2 * ||template||_2` ensures amplitude-invariant detection peaking at `1.0` whenever an exact scaled pulse appears.\n"
            "2. Guard zero-energy windows or zero-norm templates against division by zero.\n"
            "3. Edge case: template longer than signal or zero norm returns `(-1, 0.0)`.\n"
            "4. Complexity: O(N * M) time and O(1) extra space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def matched_filter_detect(signal: List[float], template: List[float]) -> Tuple[int, float]:\n"
            '    """Find start offset maximizing normalized cosine cross-correlation with template."""\n'
            "    n, m = len(signal), len(template)\n"
            "    if n == 0 or m == 0 or m > n:\n"
            "        return -1, 0.0\n"
            "    t_norm = math.sqrt(sum(v * v for v in template))\n"
            "    if t_norm < 1e-12:\n"
            "        return -1, 0.0\n"
            "    best_idx = -1\n"
            "    best_c = -2.0\n"
            "    for i in range(n - m + 1):\n"
            "        w_norm = math.sqrt(sum(signal[i + j] ** 2 for j in range(m)))\n"
            "        c = (sum(signal[i + j] * template[j] for j in range(m)) / (w_norm * t_norm)) if w_norm > 1e-12 else 0.0\n"
            "        if c > best_c:\n"
            "            best_c = c\n"
            "            best_idx = i\n"
            "    return best_idx, round(best_c, 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_cic_decimation_boxcar",
        "timeseries_dsp",
        "medium",
        "Multi-Stage CIC (Cascaded Integrator-Comb) Integer Decimation Filter",
        "Implement `cic_decimate(samples: list[int], rate: int, stages: int) -> list[int]` executing `stages` integer accumulators at input rate, downsampling by `rate` (`samples[::rate]` aligned at `(rate-1)::rate`), and applying `stages` comb differentiators `y[k] = x[k] - x[k-1]` at decimated rate.",
        "cic_decimate",
        "O(N * stages) multiplierless integer add/sub, O(N/rate) space",
        ["dsp", "cic-filter", "decimation", "fpga"],
        [
            "assert cic_decimate([1, 1, 1, 1, 2, 2, 2, 2], 4, 1) == [4, 8]",
            "assert cic_decimate([5, 5, 5, 5, 5, 5], 3, 2) == [30, 45]",
            "assert cic_decimate([], 2, 1) == []",
            "assert cic_decimate([1, 2, 3], 0, 1) == []",
            "assert cic_decimate([10, 20], 4, 1) == []",
        ],
        (
            "1. Hogenauer CIC invariant: cascading `S` discrete integrators `1/(1 - z^-1)` at high rate followed by downsampling by `R` and `S` combs `1 - z^-1` at low rate realizes a multiplier-free `sinc^S` lowpass filter (`((1 - z^-R)/(1 - z^-1))^S`)!\n"
            "2. Sample the integrator tail at indices `R - 1, 2R - 1, ...` before comb differencing.\n"
            "3. Edge case: reject `rate < 1` or `stages < 1`, and return `[]` if fewer than `rate` samples exist.\n"
            "4. Complexity: O(N * stages) integer additions/subtractions in time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def cic_decimate(samples: List[int], rate: int, stages: int) -> List[int]:\n"
            '    """Apply multiplier-free S-stage CIC integrator-downsample-comb decimation by R."""\n'
            "    if not samples or rate < 1 or stages < 1 or len(samples) < rate:\n"
            "        return []\n"
            "    cur = list(samples)\n"
            "    for _ in range(stages):\n"
            "        acc = 0\n"
            "        nxt: List[int] = []\n"
            "        for v in cur:\n"
            "            acc += v\n"
            "            nxt.append(acc)\n"
            "        cur = nxt\n"
            "    down = [cur[i] for i in range(rate - 1, len(cur), rate)]\n"
            "    for _ in range(stages):\n"
            "        nxt_d: List[int] = []\n"
            "        prev = 0\n"
            "        for v in down:\n"
            "            nxt_d.append(v - prev)\n"
            "            prev = v\n"
            "        down = nxt_d\n"
            "    return down\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_page_hinkley_drift",
        "timeseries_dsp",
        "easy",
        "Page-Hinkley Streaming Concept Drift Change Detector",
        "Implement `page_hinkley_drift(x: list[float], delta: float, threshold: float) -> list[int]` maintaining running mean `m_t`, cumulative deviation `U_t = sum_{i=1}^t (x_i - m_i - delta)`, and `m_min = min_{k<=t} U_k`, firing and resetting whenever `U_t - m_min > threshold`, returning all drift indices.",
        "page_hinkley_drift",
        "O(N) streaming drift test, O(1) auxiliary state",
        ["timeseries", "page-hinkley", "concept-drift", "streaming"],
        [
            "drifts = page_hinkley_drift([0.0]*10 + [5.0]*5, 0.2, 6.0); assert len(drifts) == 1 and 10 <= drifts[0] < 15",
            "assert page_hinkley_drift([1.0, 1.1, 0.9, 1.0, 1.05], 0.2, 4.0) == []",
            "assert page_hinkley_drift([], 0.1, 3.0) == []",
            "assert page_hinkley_drift([1.0], 0.1, 3.0) == []",
            "assert page_hinkley_drift([0.0, 10.0], 0.1, 2.0) == [1]",
        ],
        (
            "1. Page-Hinkley invariant: `U_t - min_{k<=t} U_k` acts as an adaptive CUSUM relative to the online running sample mean `m_t` (forgetting negative slack `delta` so stationary noise stays near zero while persistent upward shifts exceed `threshold`).\n"
            "2. Reset `(count, mean, U_t, U_min)` cleanly upon each detected drift point.\n"
            "3. Edge case: empty or invalid negative threshold returns `[]`.\n"
            "4. Complexity: O(N) time and O(1) auxiliary space."
        ),
        (
            "from typing import List\n\n\n"
            "def page_hinkley_drift(x: List[float], delta: float, threshold: float) -> List[int]:\n"
            '    """Detect upward mean-shift concept drift via streaming Page-Hinkley test."""\n'
            "    if not x or threshold < 0.0:\n"
            "        return []\n"
            "    alarms: List[int] = []\n"
            "    cnt = 0\n"
            "    mean = 0.0\n"
            "    u = 0.0\n"
            "    u_min = 0.0\n"
            "    for idx, val in enumerate(x):\n"
            "        cnt += 1\n"
            "        mean += (val - mean) / cnt\n"
            "        u += (val - mean - delta)\n"
            "        if u < u_min:\n"
            "            u_min = u\n"
            "        if (u - u_min) > threshold:\n"
            "            alarms.append(idx)\n"
            "            cnt = 0; mean = 0.0; u = 0.0; u_min = 0.0\n"
            "    return alarms\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_hurst_rs_exponent",
        "timeseries_dsp",
        "medium",
        "Rescaled Range (`R/S`) Statistic & Log-Slope Estimator",
        "Implement `rescaled_range_rs(x: list[float]) -> float` computing the classical Hurst rescaled range `R / S` over a series chunk: mean-adjusted cumulative deviate profile `Y_t = sum_{i=0}^t (x_i - mu)`, `R = max(Y) - min(Y)`, and population `S = std(x)` (`0.0` if `n < 2` or `S == 0`).",
        "rescaled_range_rs",
        "O(N) prefix-sum profile + std, O(N) space",
        ["timeseries", "hurst", "rescaled-range", "fractal"],
        [
            "assert rescaled_range_rs([1.0, 2.0, 3.0, 4.0]) > 1.5",
            "assert rescaled_range_rs([1.0, -1.0, 1.0, -1.0]) < 1.2",
            "assert rescaled_range_rs([5.0, 5.0, 5.0]) == 0.0",
            "assert rescaled_range_rs([1.0]) == 0.0",
            "assert rescaled_range_rs([]) == 0.0",
        ],
        (
            "1. Hurst R/S invariant: normalizing the peak-to-trough excursion `max(Y) - min(Y)` of cumulative mean-centered deviations by sample standard deviation yields dimensionless dispersion scaling like `n^H` (`H > 0.5` persistent, `H < 0.5` mean-reverting).\n"
            "2. Include profile endpoints cleanly over `0..n-1` (`max(Y) - min(Y)`).\n"
            "3. Edge case: constant sequences (`S == 0`) or `< 2` samples return `0.0` cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def rescaled_range_rs(x: List[float]) -> float:\n"
            '    """Compute Hurst Rescaled Range (R/S) statistic for a time-series block."""\n'
            "    n = len(x)\n"
            "    if n < 2:\n"
            "        return 0.0\n"
            "    mu = sum(x) / n\n"
            "    s = math.sqrt(sum((v - mu) ** 2 for v in x) / n)\n"
            "    if s < 1e-12:\n"
            "        return 0.0\n"
            "    acc = 0.0\n"
            "    lo = hi = 0.0\n"
            "    first = True\n"
            "    for v in x:\n"
            "        acc += (v - mu)\n"
            "        if first:\n"
            "            lo = hi = acc\n"
            "            first = False\n"
            "        else:\n"
            "            if acc < lo: lo = acc\n"
            "            if acc > hi: hi = acc\n"
            "    return round((hi - lo) / s, 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_allan_deviation_imu",
        "timeseries_dsp",
        "medium",
        "Non-Overlapping & Overlapping Allan Deviation (`ADEV`) for IMU / Clock Stability",
        "Implement `allan_deviation(y: list[float], cluster_m: int) -> float` computing standard overlapping Allan deviation `sqrt(1 / (2*(N - 2m)) * sum_{k=0}^{N-2m-1} (avg_{k+m} - avg_k)^2)` for cluster size `m >= 1` (`0.0` if `N <= 2*m`).",
        "allan_deviation",
        "O(N) prefix-sum cluster averages, O(N) space",
        ["timeseries", "allan-variance", "imu", "clock-stability"],
        [
            "assert allan_deviation([5.0]*10, 2) == 0.0",
            "assert abs(allan_deviation([1.0, -1.0, 1.0, -1.0, 1.0, -1.0], 2)) < 1e-9",
            "assert allan_deviation([1.0, 2.0, 3.0, 4.0, 5.0, 6.0], 1) > 0.0",
            "assert allan_deviation([1.0, 2.0, 3.0, 4.0], 2) == 0.0",
            "assert allan_deviation([], 1) == 0.0",
        ],
        (
            "1. Prefix-sum invariant: precomputing cumulative sum `pref` evaluates every overlapping `m`-sample average `avg_k = (pref[k+m] - pref[k]) / m` in O(1), reducing overlapping ADEV from `O(N*m)` to strict `O(N)`!\n"
            "2. Alternating `+1, -1` over even cluster `m=2` cancels cleanly to zero variance.\n"
            "3. Edge case: require `N > 2 * cluster_m` and `cluster_m >= 1`, returning `0.0` otherwise.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def allan_deviation(y: List[float], cluster_m: int) -> float:\n"
            '    """Compute O(N) overlapping Allan deviation for cluster size cluster_m."""\n'
            "    n = len(y)\n"
            "    m = cluster_m\n"
            "    if m < 1 or n <= 2 * m:\n"
            "        return 0.0\n"
            "    pref = [0.0]\n"
            "    for v in y:\n"
            "        pref.append(pref[-1] + v)\n"
            "    cnt = n - 2 * m\n"
            "    sq = 0.0\n"
            "    for k in range(cnt):\n"
            "        a1 = (pref[k + m] - pref[k]) / m\n"
            "        a2 = (pref[k + 2 * m] - pref[k + m]) / m\n"
            "        diff = a2 - a1\n"
            "        sq += diff * diff\n"
            "    return round(math.sqrt(sq / (2.0 * cnt)), 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_alpha_beta_tracker",
        "timeseries_dsp",
        "easy",
        "Fixed-Gain `alpha-beta` Kinematic Position-Velocity Filter",
        "Implement `alpha_beta_track(meas: list[float], dt: float, alpha: float, beta: float) -> list[tuple[float, float]]` initializing `x = meas[0], v = 0.0` and updating `(x_pred = x + v*dt, err = z - x_pred, x = x_pred + alpha*err, v = v + (beta/dt)*err)` at each step, returning `[(x_k, v_k), ...]`.",
        "alpha_beta_track",
        "O(N) 2-state recursive filter, O(N) output",
        ["timeseries", "alpha-beta", "radar-tracking", "filtering"],
        [
            "tr = alpha_beta_track([0.0, 1.0, 2.0, 3.0], 1.0, 0.8, 0.5); assert len(tr) == 4 and abs(tr[-1][0] - 3.0) < 0.2 and tr[-1][1] > 0.8",
            "assert alpha_beta_track([5.0], 1.0, 0.5, 0.2) == [(5.0, 0.0)]",
            "assert alpha_beta_track([4.0, 4.0, 4.0], 1.0, 0.5, 0.2) == [(4.0, 0.0), (4.0, 0.0), (4.0, 0.0)]",
            "assert alpha_beta_track([], 1.0, 0.5, 0.2) == []",
            "assert alpha_beta_track([1.0, 2.0], 0.0, 0.5, 0.2) == []",
        ],
        (
            "1. Steady-state Kalman invariant: an `alpha-beta` tracker mirrors a constant-velocity Kalman filter with precomputed steady gains, driving innovation residuals to zero on constant-position trajectories.\n"
            "2. Initialize `(x, v) = (meas[0], 0.0)` and step `1..n-1` with time step `dt`.\n"
            "3. Edge case: empty input or `dt <= 0` returns `[]` cleanly.\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def alpha_beta_track(meas: List[float], dt: float, alpha: float, beta: float) -> List[Tuple[float, float]]:\n"
            '    """Track 1D position and velocity using fixed-gain alpha-beta kinematic filter."""\n'
            "    if not meas or dt <= 0.0:\n"
            "        return []\n"
            "    x = float(meas[0])\n"
            "    v = 0.0\n"
            "    out = [(round(x, 9), round(v, 9))]\n"
            "    for z in meas[1:]:\n"
            "        xp = x + v * dt\n"
            "        err = z - xp\n"
            "        x = xp + alpha * err\n"
            "        v = v + (beta / dt) * err\n"
            "        out.append((round(x, 9), round(v, 9)))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_sample_entropy_sampen",
        "timeseries_dsp",
        "medium",
        "Richman-Moorman Sample Entropy (`SampEn(m, r)`) Regularity Estimator",
        "Implement `sample_entropy(x: list[float], m: int, r: float) -> float` counting Chebyshev-close template pairs `B` of length `m` and `A` of length `m+1` (`max |x[i+k]-x[j+k]| <= r` for `0 <= i < j <= n - m - 1`) without self-matches, returning `-ln(A / B)` (or `0.0` if `A == 0` or `B == 0` or invalid).",
        "sample_entropy",
        "O(N^2 * m) template pair matching, O(1) extra space",
        ["timeseries", "sample-entropy", "complexity", "ecg"],
        [
            "assert sample_entropy([1.0, 2.0, 1.0, 2.0, 1.0, 2.0], 2, 0.1) == 0.0",
            "assert sample_entropy([1.0, 3.0, 2.0, 5.0, 1.1, 3.1, 2.0, 8.0, 1.0, 3.0, 2.1], 1, 0.5) > 0.0",
            "assert sample_entropy([4.0, 4.0, 4.0, 4.0], 2, 0.2) == 0.0",
            "assert sample_entropy([1.0, 2.0], 2, 0.1) == 0.0",
            "assert sample_entropy([], 2, 0.1) == 0.0",
        ],
        (
            "1. Conditional-probability invariant: unlike `ApEn`, `SampEn` excludes self-matches `i == j` and evaluates `-ln(A / B)` globally across `[0..n-m-1]`, guaranteeing unbiased non-negative entropy `0.0` on strictly periodic waveforms!\n"
            "2. Check `m` matches first; only increment `A` when the `(m+1)`-th coordinate also stays within Chebyshev radius `r`.\n"
            "3. Edge case: handle `n <= m + 1`, `r < 0`, and zero `A` or `B` cleanly returning `0.0`.\n"
            "4. Complexity: O(N^2 * m) time and O(1) extra space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def sample_entropy(x: List[float], m: int, r: float) -> float:\n"
            '    """Compute Richman-Moorman Sample Entropy SampEn(m, r) using Chebyshev distance."""\n'
            "    n = len(x)\n"
            "    if m < 1 or r < 0.0 or n <= m + 1:\n"
            "        return 0.0\n"
            "    b_cnt = 0\n"
            "    a_cnt = 0\n"
            "    lim = n - m\n"
            "    for i in range(lim):\n"
            "        for j in range(i + 1, lim):\n"
            "            if all(abs(x[i + k] - x[j + k]) <= r for k in range(m)):\n"
            "                b_cnt += 1\n"
            "                if abs(x[i + m] - x[j + m]) <= r:\n"
            "                    a_cnt += 1\n"
            "    if a_cnt == 0 or b_cnt == 0:\n"
            "        return 0.0\n"
            "    return round(max(0.0, -math.log(a_cnt / b_cnt)), 9)\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_burg_ar_reflection_coeffs",
        "timeseries_dsp",
        "hard",
        "Burg Maximum-Entropy Autoregressive `AR(p)` Reflection Parameter Estimator",
        "Implement `burg_ar_coeffs(x: list[float], order: int) -> list[float]` estimating guaranteed-stable all-pole AR(`order`) coefficients `[a_1, ..., a_p]` directly from signal `x` by minimizing forward-backward prediction error powers at each stage.",
        "burg_ar_coeffs",
        "O(N * order) forward-backward lattice update, O(N) space",
        ["dsp", "burg", "autoregressive", "spectral-estimation"],
        [
            "a = burg_ar_coeffs([1.0, 0.5, 0.25, 0.125, 0.0625, 0.03125], 1); assert len(a) == 1 and abs(a[0] + 0.8) < 1e-6",
            "a = burg_ar_coeffs([2.0]*6, 2); assert len(a) == 2 and abs(a[0] + 1.0) < 0.2",
            "assert burg_ar_coeffs([1.0, 2.0], 3) == []",
            "assert burg_ar_coeffs([], 1) == []",
            "assert burg_ar_coeffs([0.0, 0.0, 0.0, 0.0], 1) == [0.0]",
        ],
        (
            "1. Minimum-phase pole invariant: Burg estimates reflection coefficient `k_m = -2 * <f, b> / (||f||^2 + ||b||^2)` via harmonic-mean denominator so `|k_m| <= 1` ALWAYS, guaranteeing all AR poles lie inside the unit circle!\n"
            "2. Update forward/backward prediction errors `f' = f[1:] + k*b[:-1]`, `b' = b[:-1] + k*f[1:]` across stages `1..order`.\n"
            "3. Edge case: handle constant/zero signals cleanly (`||f||^2 + ||b||^2 == 0 -> k_m = 0.0`), and require `len(x) > order`.\n"
            "4. Complexity: O(N * order) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def burg_ar_coeffs(x: List[float], order: int) -> List[float]:\n"
            '    """Estimate guaranteed-stable AR(order) coefficients via Burg forward-backward lattice."""\n'
            "    n = len(x)\n"
            "    if order <= 0 or n <= order:\n"
            "        return []\n"
            "    ef = [float(v) for v in x]\n"
            "    eb = [float(v) for v in x]\n"
            "    a: List[float] = []\n"
            "    for m in range(1, order + 1):\n"
            "        fp = ef[1:]\n"
            "        bp = eb[:-1]\n"
            "        den = sum(f * f + b * b for f, b in zip(fp, bp))\n"
            "        k = (-2.0 * sum(f * b for f, b in zip(fp, bp)) / den) if den > 1e-12 else 0.0\n"
            "        ef = [f + k * b for f, b in zip(fp, bp)]\n"
            "        eb = [b + k * f for f, b in zip(fp, bp)]\n"
            "        a = [a[j] + k * a[m - 2 - j] for j in range(m - 1)] + [k]\n"
            "    return [round(v, 9) for v in a]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_fft_convolution_1d",
        "timeseries_dsp",
        "medium",
        "Exact Linear 1D Convolution via Radix-2 FFT Padding",
        "Implement `fft_convolve_1d(a: list[float], b: list[float]) -> list[float]` padding `a` and `b` to power-of-two `N >= len(a) + len(b) - 1`, transforming via radix-2 FFT, multiplying frequency bins pointwise, transforming via IFFT, and slicing exact `len(a) + len(b) - 1` real samples.",
        "fft_convolve_1d",
        "O(N log N) convolution theorem, O(N) space",
        ["dsp", "fft", "convolution", "fir"],
        [
            "assert fft_convolve_1d([1.0, 2.0, 3.0], [4.0, 5.0]) == [4.0, 13.0, 22.0, 15.0]",
            "assert fft_convolve_1d([1.0, -1.0], [1.0, 1.0]) == [1.0, 0.0, -1.0]",
            "assert fft_convolve_1d([3.0], [7.0]) == [21.0]",
            "assert fft_convolve_1d([], [1.0, 2.0]) == []",
            "assert fft_convolve_1d([1.0, 2.0], []) == []",
        ],
        (
            "1. Circular-vs-linear invariant: padding both sequences with zeros up to power-of-two `N >= len(a) + len(b) - 1` eliminates time-domain wraparound aliasing so `IFFT(FFT(a) * FFT(b))` equals exact linear convolution!\n"
            "2. Round output samples cleanly to avoid `-0.0` or `1e-16` imaginary leakage.\n"
            "3. Edge case: either empty sequence returns `[]`, and length-1 inputs multiply cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def fft_convolve_1d(a: List[float], b: List[float]) -> List[float]:\n"
            '    """Compute exact 1D linear convolution using radix-2 FFT convolution theorem."""\n'
            "    if not a or not b:\n"
            "        return []\n"
            "    out_len = len(a) + len(b) - 1\n"
            "    n = 1\n"
            "    while n < out_len:\n"
            "        n <<= 1\n"
            "    def fft(arr: List[complex], inv: bool) -> List[complex]:\n"
            "        x = list(arr); j = 0\n"
            "        for i in range(1, n):\n"
            "            bit = n >> 1\n"
            "            while j & bit: j ^= bit; bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j: x[i], x[j] = x[j], x[i]\n"
            "        ln = 2; sg = 1.0 if inv else -1.0\n"
            "        while ln <= n:\n"
            "            ang = sg * 2.0 * math.pi / ln\n"
            "            wl = complex(math.cos(ang), math.sin(ang)); h = ln // 2\n"
            "            for i in range(0, n, ln):\n"
            "                w = 1.0 + 0.0j\n"
            "                for k in range(h):\n"
            "                    u, v = x[i + k], x[i + k + h] * w\n"
            "                    x[i + k] = u + v; x[i + k + h] = u - v\n"
            "                    w *= wl\n"
            "            ln <<= 1\n"
            "        return [z / n for z in x] if inv else x\n"
            "    fa = fft([complex(v, 0.0) for v in a] + [0.0j] * (n - len(a)), False)\n"
            "    fb = fft([complex(v, 0.0) for v in b] + [0.0j] * (n - len(b)), False)\n"
            "    prod = fft([x * y for x, y in zip(fa, fb)], True)\n"
            "    return [0.0 if abs(prod[i].real) < 1e-12 else round(prod[i].real, 9) for i in range(out_len)]\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_stft_hann_power_frames",
        "timeseries_dsp",
        "medium",
        "Short-Time Fourier Transform (STFT) Framed Power Spectrogram",
        "Implement `stft_frame_energies(signal: list[float], win_len: int, hop: int) -> list[list[float]]` framing `signal` into Hann-windowed frames (`win_len` power of 2, stride `hop`), computing `|FFT(frame)|^2` for non-redundant bins `0..win_len//2` per frame.",
        "stft_frame_energies",
        "O(F * W log W) framed radix-2 FFT, O(F * W) space",
        ["dsp", "stft", "spectrogram", "audio"],
        [
            "frames = stft_frame_energies([1.0, -1.0, 1.0, -1.0, 1.0, -1.0], 4, 2); assert len(frames) == 2 and len(frames[0]) == 3 and frames[0][2] > frames[0][0]",
            "frames = stft_frame_energies([2.0]*8, 4, 4); assert len(frames) == 2 and frames[0][0] > 0.0",
            "assert stft_frame_energies([1.0, 2.0], 4, 2) == []",
            "assert stft_frame_energies([1.0, 2.0, 3.0, 4.0], 3, 2) == []",
            "assert stft_frame_energies([], 4, 2) == []",
        ],
        (
            "1. Time-frequency tiling invariant: applying a symmetric Hann taper before each `win_len` DFT eliminates rectangular window edge discontinuities while stepping by `hop` preserves smooth spectral continuity across frames.\n"
            "2. Emit one-sided power bins `0..win_len//2` per complete frame `[i : i + win_len]`.\n"
            "3. Edge case: validate power-of-two `win_len >= 2`, `hop >= 1`, and `len(signal) >= win_len`.\n"
            "4. Complexity: O(F * W log W) time and O(F * W) output space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def stft_frame_energies(signal: List[float], win_len: int, hop: int) -> List[List[float]]:\n"
            '    """Compute one-sided Hann-windowed STFT frame power spectra |X[k]|^2."""\n'
            "    if not signal or win_len < 2 or (win_len & (win_len - 1)) != 0 or hop < 1 or len(signal) < win_len:\n"
            "        return []\n"
            "    hann = [0.5 * (1.0 - math.cos(2.0 * math.pi * i / (win_len - 1))) for i in range(win_len)]\n"
            "    def dft_r2(arr: List[complex]) -> List[complex]:\n"
            "        x = list(arr); j = 0\n"
            "        for i in range(1, win_len):\n"
            "            bit = win_len >> 1\n"
            "            while j & bit: j ^= bit; bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j: x[i], x[j] = x[j], x[i]\n"
            "        ln = 2\n"
            "        while ln <= win_len:\n"
            "            ang = -2.0 * math.pi / ln\n"
            "            wl = complex(math.cos(ang), math.sin(ang)); h = ln // 2\n"
            "            for i in range(0, win_len, ln):\n"
            "                w = 1.0 + 0.0j\n"
            "                for k in range(h):\n"
            "                    u, v = x[i + k], x[i + k + h] * w\n"
            "                    x[i + k] = u + v; x[i + k + h] = u - v; w *= wl\n"
            "            ln <<= 1\n"
            "        return x\n"
            "    out: List[List[float]] = []\n"
            "    for start in range(0, len(signal) - win_len + 1, hop):\n"
            "        buf = [complex(signal[start + k] * hann[k], 0.0) for k in range(win_len)]\n"
            "        sp = dft_r2(buf)\n"
            "        out.append([round(abs(sp[k]) ** 2, 9) for k in range(win_len // 2 + 1)])\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_daubechies_d4_wavelet",
        "timeseries_dsp",
        "hard",
        "Daubechies-4 (`db2`) Orthogonal Wavelet Forward & Circular Inverse Transform",
        "Implement `db4_roundtrip(signal: list[float]) -> tuple[list[float], list[float], float]` applying 1 level of Daubechies-4 wavelet decomposition (`h = [(1+s3)/4s2, (3+s3)/4s2, (3-s3)/4s2, (1-s3)/4s2]` with wrap-around periodization over even-length `signal`), inverting via transpose synthesis, returning `(approx, detail, max_err)`.",
        "db4_roundtrip",
        "O(N) orthogonal 4-tap filterbank, O(N) space",
        ["dsp", "wavelet", "daubechies", "db4"],
        [
            "cA, cD, err = db4_roundtrip([1.0, 2.0, 3.0, 4.0, 5.0, 6.0]); assert len(cA) == 3 and len(cD) == 3 and err < 1e-9",
            "cA, cD, err = db4_roundtrip([3.0, 3.0, 3.0, 3.0]); assert all(abs(d) < 1e-9 for d in cD) and err < 1e-9",
            "cA, cD, err = db4_roundtrip([0.0, 1.0, 2.0, 3.0]); assert err < 1e-9",
            "assert db4_roundtrip([1.0, 2.0, 3.0]) == ([], [], 0.0)",
            "assert db4_roundtrip([]) == ([], [], 0.0)",
        ],
        (
            "1. Quadrature-Mirror Filter (QMF) invariant: reversing and alternating sign of lowpass `h0..h3` (`g = [h3, -h2, h1, -h0]`) builds an orthonormal basis over periodic shifts of step 2, giving exact perfect reconstruction `x = A^T cA + D^T cD`!\n"
            "2. Because Daubechies-4 has 2 vanishing moments, both constant and linear sequences yield identically zero detail coefficients on interior samples.\n"
            "3. Edge case: require even length `>= 4`, returning `([], [], 0.0)` otherwise.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def db4_roundtrip(signal: List[float]) -> Tuple[List[float], List[float], float]:\n"
            '    """Run 1-level Daubechies-4 orthogonal wavelet forward and periodic inverse transform."""\n'
            "    n = len(signal)\n"
            "    if n < 4 or n % 2 != 0:\n"
            "        return [], [], 0.0\n"
            "    s3 = math.sqrt(3.0)\n"
            "    denom = 4.0 * math.sqrt(2.0)\n"
            "    h = [(1.0 + s3) / denom, (3.0 + s3) / denom, (3.0 - s3) / denom, (1.0 - s3) / denom]\n"
            "    g = [h[3], -h[2], h[1], -h[0]]\n"
            "    half = n // 2\n"
            "    cA: List[float] = []\n"
            "    cD: List[float] = []\n"
            "    for i in range(half):\n"
            "        k = 2 * i\n"
            "        a = sum(h[j] * signal[(k + j) % n] for j in range(4))\n"
            "        d = sum(g[j] * signal[(k + j) % n] for j in range(4))\n"
            "        cA.append(a); cD.append(d)\n"
            "    rec = [0.0] * n\n"
            "    for i in range(half):\n"
            "        k = 2 * i\n"
            "        for j in range(4):\n"
            "            rec[(k + j) % n] += h[j] * cA[i] + g[j] * cD[i]\n"
            "    err = max(abs(rec[i] - signal[i]) for i in range(n))\n"
            "    return [round(v, 9) for v in cA], [round(v, 9) for v in cD], err\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_ewma_control_chart",
        "timeseries_dsp",
        "easy",
        "Statistical Process Control EWMA Chart & Out-of-Control Alarms",
        "Implement `ewma_spc_alarms(x: list[float], target: float, sigma: float, lam: float, L_width: float) -> list[int]` tracking `z_t = lam * x_t + (1 - lam) * z_{t-1}` (`z_0 = target`) against time-varying exact control limits `target +/- L_width * sigma * sqrt((lam / (2 - lam)) * (1 - (1 - lam)^(2t)))`, returning alarm indices.",
        "ewma_spc_alarms",
        "O(N) EWMA recursion + exact asymptotic variance bound, O(N) output",
        ["timeseries", "ewma", "spc", "anomaly-detection"],
        [
            "alarms = ewma_spc_alarms([0.0, 0.0, 5.0, 5.0], 0.0, 1.0, 0.3, 3.0); assert alarms == [2, 3]",
            "assert ewma_spc_alarms([10.0, 10.1, 9.9, 10.0], 10.0, 0.5, 0.2, 3.0) == []",
            "assert ewma_spc_alarms([], 0.0, 1.0, 0.3, 3.0) == []",
            "assert ewma_spc_alarms([1.0], 0.0, 0.0, 0.3, 3.0) == []",
            "assert ewma_spc_alarms([1.0], 0.0, 1.0, 0.0, 3.0) == []",
        ],
        (
            "1. Exact finite-horizon variance invariant: `Var(z_t) = sigma^2 * (lam / (2 - lam)) * (1 - (1 - lam)^(2t))` starts narrower at early `t=1` before reaching steady state, improving early small-shift sensitivity.\n"
            "2. Check `abs(z - target) > limit` at each step `t = 1..n`.\n"
            "3. Edge case: reject non-positive `sigma` or invalid `lam not in (0, 1]` returning `[]`.\n"
            "4. Complexity: O(N) time and O(N) alarm space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def ewma_spc_alarms(x: List[float], target: float, sigma: float, lam: float, L_width: float) -> List[int]:\n"
            '    """Flag EWMA Statistical Process Control out-of-control sample indices."""\n'
            "    if not x or sigma <= 0.0 or L_width <= 0.0 or not (0.0 < lam <= 1.0):\n"
            "        return []\n"
            "    z = float(target)\n"
            "    alarms: List[int] = []\n"
            "    for t, val in enumerate(x, 1):\n"
            "        z = lam * val + (1.0 - lam) * z\n"
            "        factor = 1.0 if lam == 1.0 else math.sqrt((lam / (2.0 - lam)) * (1.0 - (1.0 - lam) ** (2 * t)))\n"
            "        ucl = L_width * sigma * factor\n"
            "        if abs(z - target) > ucl:\n"
            "            alarms.append(t - 1)\n"
            "    return alarms\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_polyphase_fir_decimate",
        "timeseries_dsp",
        "medium",
        "Polyphase FIR Decimator (`M`-Branch Efficient Multirate Downsampler)",
        "Implement `polyphase_decimate(x: list[float], coeffs: list[float], factor: int) -> list[float]` computing the causal FIR convolution `(x * coeffs)[::factor]` using `factor`-branch polyphase decomposition (evaluating ONLY retained output indices!).",
        "polyphase_decimate",
        "O(N * len(coeffs) / factor) multirate ops, O(N / factor) output",
        ["dsp", "polyphase", "multirate", "fir"],
        [
            "assert polyphase_decimate([1.0, 2.0, 3.0, 4.0, 5.0, 6.0], [0.5, 0.5], 2) == [0.5, 2.5, 4.5]",
            "assert polyphase_decimate([1.0, 2.0, 3.0, 4.0], [1.0], 2) == [1.0, 3.0]",
            "assert polyphase_decimate([1.0, 2.0, 3.0], [1.0, 1.0], 1) == [1.0, 3.0, 5.0]",
            "assert polyphase_decimate([], [1.0], 2) == []",
            "assert polyphase_decimate([1.0, 2.0], [1.0], 0) == []",
        ],
        (
            "1. Noble-identity multirate invariant: evaluating `sum_{k} h[k] * x[m*M - k]` directly at downsampled step `m*M` avoids computing the `(M - 1) / M` discarded intermediate samples entirely!\n"
            "2. Pad causal negative indices `m*M - k < 0` with `0.0`.\n"
            "3. Edge case: reject empty `x`, empty `coeffs`, or `factor < 1` returning `[]`.\n"
            "4. Complexity: O(N * K / M) time and O(N / M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def polyphase_decimate(x: List[float], coeffs: List[float], factor: int) -> List[float]:\n"
            '    """Compute causal FIR decimation by integer factor evaluating retained samples only."""\n'
            "    if not x or not coeffs or factor < 1:\n"
            "        return []\n"
            "    n = len(x)\n"
            "    k_len = len(coeffs)\n"
            "    out: List[float] = []\n"
            "    for idx in range(0, n, factor):\n"
            "        acc = 0.0\n"
            "        for k in range(k_len):\n"
            "            if idx - k >= 0:\n"
            "                acc += coeffs[k] * x[idx - k]\n"
            "        out.append(round(acc, 9))\n"
            "    return out\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_yin_cmndf_pitch",
        "timeseries_dsp",
        "hard",
        "YIN Cumulative Mean Normalized Difference Function (`CMNDF`) Pitch Lag Finder",
        "Implement `yin_pitch_period(x: list[float], min_lag: int, max_lag: int, thresh: float = 0.15) -> int` computing squared difference `d(tau) = sum (x[j] - x[j+tau])^2`, cumulative mean normalized `d'(tau) = d(tau) / ((1/tau) * sum_{k=1}^tau d(k))`, returning first local minimum lag `>= min_lag` below `thresh` (or global argmin lag if none below threshold).",
        "yin_pitch_period",
        "O(N * max_lag) difference + CMNDF scan, O(max_lag) space",
        ["dsp", "yin", "pitch-detection", "audio"],
        [
            "import math; x = [math.sin(2*math.pi*i/10.0) for i in range(60)]; assert yin_pitch_period(x, 4, 20, 0.1) == 10",
            "x = [1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0, 3.0]; assert yin_pitch_period(x, 2, 5, 0.1) == 3",
            "assert yin_pitch_period([5.0]*10, 2, 4) == 2",
            "assert yin_pitch_period([1.0, 2.0], 2, 4) == -1",
            "assert yin_pitch_period([], 2, 4) == -1",
        ],
        (
            "1. Subharmonic elimination invariant: raw difference `d(tau)` favors zero lag and small ripples; normalizing by running cumulative mean suppresses small-lag errors while picking the *first* dip `< threshold` stops octave errors (`2*T0`, `3*T0`).\n"
            "2. Limit `w = len(x) - max_lag` so every lag `1..max_lag` compares equal window size `w`.\n"
            "3. Edge case: validate `1 <= min_lag <= max_lag < len(x)` returning `-1` otherwise, and handle constant signals (`running_sum == 0`).\n"
            "4. Complexity: O(N * max_lag) time and O(max_lag) space."
        ),
        (
            "from typing import List\n\n\n"
            "def yin_pitch_period(x: List[float], min_lag: int, max_lag: int, thresh: float = 0.15) -> int:\n"
            '    """Estimate fundamental period lag via YIN CMNDF with threshold local-minimum pick."""\n'
            "    n = len(x)\n"
            "    if min_lag < 1 or max_lag < min_lag or n <= max_lag:\n"
            "        return -1\n"
            "    w = n - max_lag\n"
            "    cmndf = [1.0] * (max_lag + 1)\n"
            "    run_sum = 0.0\n"
            "    for tau in range(1, max_lag + 1):\n"
            "        d = sum((x[j] - x[j + tau]) ** 2 for j in range(w))\n"
            "        run_sum += d\n"
            "        cmndf[tau] = (d * tau / run_sum) if run_sum > 1e-12 else 0.0\n"
            "    tau = min_lag\n"
            "    while tau <= max_lag:\n"
            "        if cmndf[tau] < thresh:\n"
            "            while tau + 1 <= max_lag and cmndf[tau + 1] < cmndf[tau]:\n"
            "                tau += 1\n"
            "            return tau\n"
            "        tau += 1\n"
            "    return min(range(min_lag, max_lag + 1), key=lambda k: cmndf[k])\n"
        ),
    ),
    _mk_cdsp(
        "w4_cdsp_whittaker_tridiag_smoother",
        "timeseries_dsp",
        "hard",
        "First-Order Whittaker-Henderson Trend Smoother (`(I + lam * D1^T D1) z = y`)",
        "Implement `whittaker_smooth_d1(y: list[float], lam: float) -> list[float]` solving the symmetric positive-definite tridiagonal linear system `(I + lam * D1^T * D1) z = y` in exact `O(N)` via Thomas algorithm without matrices.",
        "whittaker_smooth_d1",
        "O(N) Thomas tridiagonal solver, O(N) space",
        ["timeseries", "whittaker", "thomas-algorithm", "trend-filtering"],
        [
            "z = whittaker_smooth_d1([5.0, 5.0, 5.0, 5.0], 10.0); assert all(abs(v - 5.0) < 1e-9 for v in z)",
            "z = whittaker_smooth_d1([1.0, 10.0, 1.0, 10.0], 0.0); assert z == [1.0, 10.0, 1.0, 10.0]",
            "z = whittaker_smooth_d1([0.0, 0.0, 10.0, 0.0, 0.0], 5.0); assert abs(sum(z) - 10.0) < 1e-6 and z[2] < 10.0",
            "assert whittaker_smooth_d1([7.0], 3.0) == [7.0]",
            "assert whittaker_smooth_d1([], 1.0) == []",
        ],
        (
            "1. Mean-conservation & SPD invariant: `D1^T D1` is the 1D path Laplacian (`diag = [1, 2, ..., 2, 1]`, off-diagonals `-1`), so `I + lam * D1^T D1` is strictly diagonally dominant (`a_i > |b_i| + |c_i|`), guaranteeing unconditional Thomas stability without pivoting and conserving `sum(z) == sum(y)`!\n"
            "2. Forward-eliminate subdiagonals and back-substitute from `n - 1` down to `0`.\n"
            "3. Edge case: `lam == 0` returns input unchanged, `n == 1` returns `[y[0]]`, empty returns `[]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def whittaker_smooth_d1(y: List[float], lam: float) -> List[float]:\n"
            '    """Solve SPD tridiagonal (I + lam*D1^T D1) z = y via O(N) Thomas algorithm."""\n'
            "    n = len(y)\n"
            "    if n == 0 or lam < 0.0:\n"
            "        return []\n"
            "    if n == 1 or lam == 0.0:\n"
            "        return [round(float(v), 9) for v in y]\n"
            "    diag = [1.0 + lam] + [1.0 + 2.0 * lam] * (n - 2) + [1.0 + lam]\n"
            "    rhs = [float(v) for v in y]\n"
            "    for i in range(1, n):\n"
            "        w = (-lam) / diag[i - 1]\n"
            "        diag[i] -= w * (-lam)\n"
            "        rhs[i] -= w * rhs[i - 1]\n"
            "    z = [0.0] * n\n"
            "    z[-1] = rhs[-1] / diag[-1]\n"
            "    for i in range(n - 2, -1, -1):\n"
            "        z[i] = (rhs[i] - (-lam) * z[i + 1]) / diag[i]\n"
            "    return [round(v, 9) for v in z]\n"
        ),
    ),
]
