"""Wave-3 Deep Expansion: Cryptography & Verifiable Security Primitives (85 unique Python tasks)."""

from __future__ import annotations

from typing import Any


def _mk_c(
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


W3_CRYPTO_SEEDS: list[dict[str, Any]] = [
    _mk_c(
        "w3_crypto_chacha20_quarter_round",
        "security_defensive",
        "medium",
        "RFC 8439 ChaCha20 ARX Quarter-Round State Mixer",
        "Implement RFC 8439 ChaCha20 quarter-round `chacha_quarter_round(state: list[int], a: int, b: int, c: int, d: int) -> list[int]` mutating a copy of 16 uint32 words using mod-2^32 addition, XOR, and left bit-rotations `(16, 12, 8, 7)`.",
        "chacha_quarter_round",
        "O(1) ARX operations and O(16) space",
        ["crypto", "chacha20", "arx", "rfc8439"],
        [
            "st = [0x11111111, 0x01020304, 0x9b8d6f43, 0x01234567] + [0]*12\nout = chacha_quarter_round(st, 0, 1, 2, 3)\nassert (out[0], out[1], out[2], out[3]) == (0xea2a92f4, 0xcb1cf8ce, 0x4581472e, 0x5881c4bb)",
            "st = [0]*16; assert chacha_quarter_round(st, 0, 4, 8, 12) == [0]*16",
            "st = list(range(16)); out = chacha_quarter_round(st, 0, 4, 8, 12); assert st == list(range(16)) and len(out) == 16",
            "st = [0xFFFFFFFF]*4 + [0]*12; out = chacha_quarter_round(st, 0, 1, 2, 3); assert all(0 <= x <= 0xFFFFFFFF for x in out)",
            "st = [1, 2, 3, 4] + [0]*12; out = chacha_quarter_round(st, 0, 1, 2, 3); assert out[4:] == [0]*12",
        ],
        (
            "1. Copy the 16-word uint32 state array to preserve caller immutability.\n"
            "2. ARX 32-bit modular invariant: execute exact RFC 8439 pairs `(a+=b; d^=a; d<<<=16)`, `(c+=d; b^=c; b<<<=12)`, `(a+=b; d^=a; d<<<=8)`, `(c+=d; b^=c; b<<<=7)` masking every word to `0xFFFFFFFF` so Python arbitrary-precision ints match C uint32 wraparound!\n"
            "3. Guard zero and max uint32 edge cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def chacha_quarter_round(state: List[int], a: int, b: int, c: int, d: int) -> List[int]:\n"
            '    """Apply RFC 8439 ChaCha20 ARX quarter-round at indices (a, b, c, d)."""\n'
            "    s = [x & 0xFFFFFFFF for x in state]\n"
            "    def rotl(v: int, k: int) -> int:\n"
            "        return ((v << k) | (v >> (32 - k))) & 0xFFFFFFFF\n"
            "    for r1, r2 in ((16, 12), (8, 7)):\n"
            "        s[a] = (s[a] + s[b]) & 0xFFFFFFFF\n"
            "        s[d] = rotl(s[d] ^ s[a], r1)\n"
            "        s[c] = (s[c] + s[d]) & 0xFFFFFFFF\n"
            "        s[b] = rotl(s[b] ^ s[c], r2)\n"
            "    return s\n"
        ),
    ),
    _mk_c(
        "w3_crypto_siphash_2_4",
        "security_defensive",
        "hard",
        "SipHash-2-4 Keyed 64-Bit PRF for Hash-Flooding Defense",
        "Implement SipHash-2-4 `siphash24(key16: bytes, data: bytes) -> int` returning unsigned 64-bit integer MAC using exact initialization constants `v0..v3`, 8-byte little-endian blocks + length-tagged final block, 2 compression rounds per block, and 4 finalization rounds.",
        "siphash24",
        "O(N) 8-byte block mixing and O(1) space",
        ["crypto", "siphash", "prf", "hash-flooding"],
        [
            "k = bytes(range(16)); msg = bytes(range(15))\nassert siphash24(k, msg) == 0xa129ca6149be45e5",
            "assert siphash24(bytes(16), b'') == 0x1e924b9d737700d7",
            "assert siphash24(bytes(range(16)), b'abc') != siphash24(bytes(range(16)), b'abd')",
            "ok = False\ntry:\n    siphash24(b'short', b'x')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert 0 <= siphash24(b'k'*16, b'x'*64) < (1 << 64)",
        ],
        (
            "1. Validate `len(key16) == 16` and unpack `(k0, k1)` little-endian uint64 words XORed against RFC constants.\n"
            "2. SipRound bit-diffusion invariant: run 2 SipRounds per full 8-byte block, pack trailing `0..7` bytes ORed with `(len(data) & 0xFF) << 56` as the final block, XOR `v2 ^= 0xFF`, and execute 4 finalization SipRounds returning `(v0 ^ v1 ^ v2 ^ v3) & 0xFFFFFFFFFFFFFFFF`!\n"
            "3. Handle empty inputs and exact 8-byte multiples cleanly.\n"
            "4. Complexity: O(|data|) time and O(1) space."
        ),
        (
            "import struct\n\n\n"
            "def siphash24(key16: bytes, data: bytes) -> int:\n"
            '    """Compute 64-bit SipHash-2-4 keyed PRF over data with 16-byte key."""\n'
            "    if len(key16) != 16:\n"
            "        raise ValueError('SipHash-2-4 requires 16-byte key')\n"
            "    m64 = 0xFFFFFFFFFFFFFFFF\n"
            "    k0, k1 = struct.unpack('<QQ', key16)\n"
            "    v0 = k0 ^ 0x736f6d6570736575\n"
            "    v1 = k1 ^ 0x646f72616e646f6d\n"
            "    v2 = k0 ^ 0x6c7967656e657261\n"
            "    v3 = k1 ^ 0x7465646279746573\n"
            "    def rotl(x: int, b: int) -> int:\n"
            "        return ((x << b) | (x >> (64 - b))) & m64\n"
            "    def sipround() -> None:\n"
            "        nonlocal v0, v1, v2, v3\n"
            "        v0 = (v0 + v1) & m64; v1 = rotl(v1, 13); v1 ^= v0; v0 = rotl(v0, 32)\n"
            "        v2 = (v2 + v3) & m64; v3 = rotl(v3, 16); v3 ^= v2\n"
            "        v0 = (v0 + v3) & m64; v3 = rotl(v3, 21); v3 ^= v0\n"
            "        v2 = (v2 + v1) & m64; v1 = rotl(v1, 17); v1 ^= v2; v2 = rotl(v2, 32)\n"
            "    n = len(data)\n"
            "    full = (n // 8) * 8\n"
            "    for off in range(0, full, 8):\n"
            "        m = struct.unpack_from('<Q', data, off)[0]\n"
            "        v3 ^= m; sipround(); sipround(); v0 ^= m\n"
            "    last = (n & 0xFF) << 56\n"
            "    for i, b in enumerate(data[full:]):\n"
            "        last |= b << (8 * i)\n"
            "    v3 ^= last; sipround(); sipround(); v0 ^= last\n"
            "    v2 ^= 0xFF\n"
            "    for _ in range(4):\n"
            "        sipround()\n"
            "    return (v0 ^ v1 ^ v2 ^ v3) & m64\n"
        ),
    ),
    _mk_c(
        "w3_crypto_shamir_secret_gf_p",
        "security_defensive",
        "hard",
        "Shamir `(k, n)` Threshold Secret Sharing & Lagrange Interpolation Over Prime Field `GF(P)`",
        "Implement `shamir_split(secret: int, k: int, n: int, prime: int, coeffs: list[int]) -> list[tuple[int, int]]` evaluating deterministic polynomial `secret + c1*x + ... + c_{k-1}*x^{k-1} mod prime` at `x=1..n`, and `shamir_reconstruct(shares: list[tuple[int, int]], prime: int) -> int` recovering `f(0) mod prime` via Lagrange interpolation at `x=0`.",
        "shamir_reconstruct",
        "O(K^2 log P) Lagrange field inverse recovery",
        ["crypto", "shamir-secret-sharing", "finite-field", "lagrange"],
        [
            "p = 2**127 - 1; sh = shamir_split(123456789, 3, 5, p, [42, 99]); assert shamir_reconstruct(sh[:3], p) == 123456789 and shamir_reconstruct([sh[0], sh[2], sh[4]], p) == 123456789",
            "p = 257; sh = shamir_split(200, 2, 4, p, [17]); assert shamir_reconstruct(sh[1:3], p) == 200",
            "p = 257; sh = shamir_split(200, 3, 4, p, [17, 33]); assert shamir_reconstruct(sh[:2], p) != 200",
            "p = 101; assert shamir_reconstruct(shamir_split(0, 2, 3, p, [55]), p) == 0",
            "ok = False\ntry:\n    shamir_split(10, 4, 2, 101, [1, 2, 3])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `1 <= k <= n`, `len(coeffs) == k - 1`, and `0 <= secret < prime`.\n"
            "2. Finite-field Lagrange invariant: evaluating `f(x)` over distinct `x_i = 1..n` mod prime `P` ensures any `k` shares uniquely determine degree `<= k-1` polynomial at `0` via `sum_i y_i * prod_{j!=i} (-x_j) * pow(x_i - x_j, -1, P) mod P` while `< k` shares reveal zero information!\n"
            "3. Guard duplicate x-coordinates in reconstruction.\n"
            "4. Complexity: O(K^2 log P) reconstruction time."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def shamir_split(\n"
            "    secret: int, k: int, n: int, prime: int, coeffs: List[int]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Split secret into n shares with threshold k over GF(prime) using given coefficients."""\n'
            "    if not (1 <= k <= n) or len(coeffs) != k - 1 or not (0 <= secret < prime):\n"
            "        raise ValueError('invalid Shamir split parameters')\n"
            "    poly = [secret] + list(coeffs)\n"
            "    shares: List[Tuple[int, int]] = []\n"
            "    for x in range(1, n + 1):\n"
            "        y = 0\n"
            "        xp = 1\n"
            "        for c in poly:\n"
            "            y = (y + c * xp) % prime\n"
            "            xp = (xp * x) % prime\n"
            "        shares.append((x, y))\n"
            "    return shares\n\n\n"
            "def shamir_reconstruct(shares: List[Tuple[int, int]], prime: int) -> int:\n"
            '    """Recover secret f(0) mod prime via exact Lagrange basis evaluation at x=0."""\n'
            "    if not shares:\n"
            "        raise ValueError('empty shares')\n"
            "    acc = 0\n"
            "    for i, (xi, yi) in enumerate(shares):\n"
            "        num = 1\n"
            "        den = 1\n"
            "        for j, (xj, _) in enumerate(shares):\n"
            "            if i == j:\n"
            "                continue\n"
            "            if xi == xj:\n"
            "                raise ValueError('duplicate share x')\n"
            "            num = (num * (-xj)) % prime\n"
            "            den = (den * (xi - xj)) % prime\n"
            "        acc = (acc + yi * num * pow(den, -1, prime)) % prime\n"
            "    return acc\n"
        ),
    ),
    _mk_c(
        "w3_crypto_gf256_aes_mixcol",
        "security_defensive",
        "medium",
        "AES `GF(2^8)` Rijndael Field Multiply & MixColumns / InvMixColumns Roundtrip",
        "Implement AES `GF(2^8)` modular multiplication (`xtime` with irreducible polynomial `0x11B`) and apply `aes_mix_column(col: list[int]) -> list[int]` (`[2,3,1,1]`) plus inverse `aes_inv_mix_column(col: list[int]) -> list[int]` (`[14,11,13,9]`) verifying exact bijective roundtrip.",
        "aes_inv_mix_column",
        "O(1) GF(2^8) byte arithmetic",
        ["crypto", "aes", "galois-field", "mixcolumns"],
        [
            "c = [0xdb, 0x13, 0x53, 0x45]\nm = aes_mix_column(c)\nassert m == [0x8e, 0x4d, 0xa1, 0xbc] and aes_inv_mix_column(m) == c",
            "c = [0x00, 0x00, 0x00, 0x00]; assert aes_mix_column(c) == c and aes_inv_mix_column(c) == c",
            "c = [0x01, 0x01, 0x01, 0x01]; assert aes_mix_column(c) == c",
            "c = [0xf2, 0x0a, 0x22, 0x5c]; assert aes_mix_column(c) == [0x9f, 0xdc, 0x58, 0x9d]",
            "c = [0xab, 0xcd, 0xef, 0x01]; assert aes_inv_mix_column(aes_mix_column(c)) == c",
        ],
        (
            "1. Implement Russian-peasant `gf_mul(a, b)` reducing overflow bit `0x100` by `0x1B` inside `GF(2^8)`.\n"
            "2. MDS diffusion invariant: AES MixColumns matrix `[2,3,1,1]` circulant over `GF(2^8)` is invertible with exact inverse `[0x0e, 0x0b, 0x0d, 0x09]`, achieving branch number `5` across 4-byte columns!\n"
            "3. Verify standard FIPS-197 test vectors `[0xdb, 0x13, 0x53, 0x45] -> [0x8e, 0x4d, 0xa1, 0xbc]`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def _gf_mul(a: int, b: int) -> int:\n"
            "    p = 0\n"
            "    for _ in range(8):\n"
            "        if b & 1:\n"
            "            p ^= a\n"
            "        hi = a & 0x80\n"
            "        a = (a << 1) & 0xFF\n"
            "        if hi:\n"
            "            a ^= 0x1B\n"
            "        b >>= 1\n"
            "    return p\n\n\n"
            "def aes_mix_column(col: List[int]) -> List[int]:\n"
            '    """Apply FIPS-197 AES MixColumns matrix [2,3,1,1] over GF(2^8)."""\n'
            "    s0, s1, s2, s3 = col\n"
            "    return [\n"
            "        _gf_mul(2, s0) ^ _gf_mul(3, s1) ^ s2 ^ s3,\n"
            "        s0 ^ _gf_mul(2, s1) ^ _gf_mul(3, s2) ^ s3,\n"
            "        s0 ^ s1 ^ _gf_mul(2, s2) ^ _gf_mul(3, s3),\n"
            "        _gf_mul(3, s0) ^ s1 ^ s2 ^ _gf_mul(2, s3),\n"
            "    ]\n\n\n"
            "def aes_inv_mix_column(col: List[int]) -> List[int]:\n"
            '    """Apply FIPS-197 AES InvMixColumns matrix [14,11,13,9] over GF(2^8)."""\n'
            "    s0, s1, s2, s3 = col\n"
            "    return [\n"
            "        _gf_mul(14, s0) ^ _gf_mul(11, s1) ^ _gf_mul(13, s2) ^ _gf_mul(9, s3),\n"
            "        _gf_mul(9, s0) ^ _gf_mul(14, s1) ^ _gf_mul(11, s2) ^ _gf_mul(13, s3),\n"
            "        _gf_mul(13, s0) ^ _gf_mul(9, s1) ^ _gf_mul(14, s2) ^ _gf_mul(11, s3),\n"
            "        _gf_mul(11, s0) ^ _gf_mul(13, s1) ^ _gf_mul(9, s2) ^ _gf_mul(14, s3),\n"
            "    ]\n"
        ),
    ),
    _mk_c(
        "w3_crypto_x25519_ladder_modp",
        "security_defensive",
        "hard",
        "RFC 7748 X25519 Montgomery Ladder Scalar Multiplication & Key Exchange",
        "Implement `x25519_scalarmult(scalar_bytes: bytes, u_bytes: bytes) -> bytes` over prime `P = 2^255 - 19` (`A24 = 121665`), clamping the 32-byte scalar per RFC 7748 (`k[0] &= 248; k[31] &= 127; k[31] |= 64`) and masking high bit `u[31] &= 127`, executing constant-time `cswap` ladder returning canonical little-endian 32 bytes.",
        "x25519_scalarmult",
        "O(255) field muls and O(1) space",
        ["crypto", "x25519", "curve25519", "rfc7748"],
        [
            "base = bytes([9]) + bytes(31)\nalice_sk = bytes.fromhex('77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a')\nbob_sk = bytes.fromhex('5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb')\nap = x25519_scalarmult(alice_sk, base)\nbp = x2559 = x25519_scalarmult(bob_sk, base)\nassert ap.hex() == '8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a'\nassert x25519_scalarmult(alice_sk, bp) == x25519_scalarmult(bob_sk, ap)",
            "ok = False\ntry:\n    x25519_scalarmult(b'short', bytes(32))\nexcept ValueError:\n    ok = True\nassert ok",
            "assert x25519_scalarmult(bytes(32), bytes([9]) + bytes(31)) != bytes(32)",
            "assert x25519_scalarmult(bytes([1]) + bytes(31), bytes(32)) == bytes(32)",
            "assert len(x25519_scalarmult(bytes(32), bytes(32))) == 32",
        ],
        (
            "1. Clamp scalar bits (`0..2` cleared, `255` cleared, `254` set) and decode `u` modulo `2^255 - 19` ignoring bit `255`.\n"
            "2. Constant-time Montgomery ladder invariant: iterate `t = 254 .. 0` updating `(x_2, z_2, x_3, z_3)` via differential addition & doubling with branchless XOR conditional swap `cswap(swap, a, b)`, finishing with Fermat inversion `pow(z_2, P - 2, P)` so Alice and Bob agree on identical shared secrets!\n"
            "3. Verify RFC 7748 test vector exactly.\n"
            "4. Complexity: O(255) field operations and O(1) space."
        ),
        (
            "def x25519_scalarmult(scalar_bytes: bytes, u_bytes: bytes) -> bytes:\n"
            '    """Compute RFC 7748 X25519 Montgomery ladder scalar multiplication mod 2^255-19."""\n'
            "    if len(scalar_bytes) != 32 or len(u_bytes) != 32:\n"
            "        raise ValueError('X25519 inputs must be 32 bytes')\n"
            "    p = (1 << 255) - 19\n"
            "    kb = bytearray(scalar_bytes)\n"
            "    kb[0] &= 248\n"
            "    kb[31] &= 127\n"
            "    kb[31] |= 64\n"
            "    k = int.from_bytes(kb, 'little')\n"
            "    ub = bytearray(u_bytes)\n"
            "    ub[31] &= 127\n"
            "    x1 = int.from_bytes(ub, 'little') % p\n"
            "    x2, z2 = 1, 0\n"
            "    x3, z3 = x1, 1\n"
            "    swap = 0\n"
            "    def cswap(sw: int, a: int, b: int) -> tuple[int, int]:\n"
            "        mask = -sw\n"
            "        d = mask & (a ^ b)\n"
            "        return a ^ d, b ^ d\n"
            "    for t in range(254, -1, -1):\n"
            "        kt = (k >> t) & 1\n"
            "        swap ^= kt\n"
            "        x2, x3 = cswap(swap, x2, x3)\n"
            "        z2, z3 = cswap(swap, z2, z3)\n"
            "        swap = kt\n"
            "        a = (x2 + z2) % p\n"
            "        aa = (a * a) % p\n"
            "        b = (x2 - z2) % p\n"
            "        bb = (b * b) % p\n"
            "        e = (aa - bb) % p\n"
            "        c = (x3 + z3) % p\n"
            "        d = (x3 - z3) % p\n"
            "        da = (d * a) % p\n"
            "        cb = (c * b) % p\n"
            "        x3 = pow(da + cb, 2, p)\n"
            "        z3 = (x1 * pow(da - cb, 2, p)) % p\n"
            "        x2 = (aa * bb) % p\n"
            "        z2 = (e * (aa + 121665 * e)) % p\n"
            "    x2, x3 = cswap(swap, x2, x3)\n"
            "    z2, z3 = cswap(swap, z2, z3)\n"
            "    res = (x2 * pow(z2, p - 2, p)) % p\n"
            "    return res.to_bytes(32, 'little')\n"
        ),
    ),
    _mk_c(
        "w3_crypto_merkle_consistency_rfc6962",
        "security_defensive",
        "hard",
        "RFC 6962 Append-Only Merkle Tree Consistency Proof Verifier",
        "Implement `verify_merkle_consistency(old_size: int, new_size: int, old_root: bytes, new_root: bytes, proof: list[bytes]) -> bool` checking RFC 6962 §2.1.4.2 append-only tree consistency so a log cannot rewrite history between tree size `old_size` and `new_size` (`0 < old_size < new_size`). Also provide `build_ct_root(leaves: list[bytes]) -> bytes` and `gen_consistency_proof(leaves: list[bytes], old_size: int) -> list[bytes]`.",
        "verify_merkle_consistency",
        "O(log N) consistency verification",
        ["crypto", "merkle-tree", "certificate-transparency", "rfc6962"],
        [
            "leaves = [f'e{i}'.encode() for i in range(7)]\nr_old = build_ct_root(leaves[:3]); r_new = build_ct_root(leaves)\npr = gen_consistency_proof(leaves, 3)\nassert verify_merkle_consistency(3, 7, r_old, r_new, pr) is True",
            "leaves = [f'e{i}'.encode() for i in range(8)]\nr_old = build_ct_root(leaves[:4]); r_new = build_ct_root(leaves)\npr = gen_consistency_proof(leaves, 4)\nassert verify_merkle_consistency(4, 8, r_old, r_new, pr) is True",
            "leaves = [b'a', b'b', b'c']\npr = gen_consistency_proof(leaves, 2)\nassert verify_merkle_consistency(2, 3, build_ct_root([b'a', b'x']), build_ct_root(leaves), pr) is False",
            "assert verify_merkle_consistency(5, 5, b'a'*32, b'a'*32, []) is True",
            "assert verify_merkle_consistency(5, 3, b'a'*32, b'b'*32, []) is False",
        ],
        (
            "1. Compute Merkle tree hashes recursively splitting at `k = largest_power_of_2 < len(entries)` per RFC 6962.\n"
            "2. Prefix-extension consistency invariant: `subproof(m, D[0:n], start)` recurses down the binary partition `k`, verifying both that the old `m`-leaf prefix resolves to `old_root` AND the combined `n`-leaf hash matches `new_root` using the shared `proof` nodes!\n"
            "3. Handle exact power-of-2 `m` (`start == True` seeds `fr = old_root`) and `m == n` cleanly.\n"
            "4. Complexity: O(log N) proof size and verification time."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "def _hl(d: bytes) -> bytes:\n"
            "    return hashlib.sha256(b'\\x00' + d).digest()\n\n\n"
            "def _hn(l: bytes, r: bytes) -> bytes:\n"
            "    return hashlib.sha256(b'\\x01' + l + r).digest()\n\n\n"
            "def _lp2(n: int) -> int:\n"
            "    return 1 << ((n - 1).bit_length() - 1)\n\n\n"
            "def build_ct_root(leaves: List[bytes]) -> bytes:\n"
            '    """Compute RFC 6962 Certificate Transparency Merkle tree root."""\n'
            "    if not leaves:\n"
            "        return hashlib.sha256(b'').digest()\n"
            "    if len(leaves) == 1:\n"
            "        return _hl(leaves[0])\n"
            "    k = _lp2(len(leaves))\n"
            "    return _hn(build_ct_root(leaves[:k]), build_ct_root(leaves[k:]))\n\n\n"
            "def gen_consistency_proof(leaves: List[bytes], old_size: int) -> List[bytes]:\n"
            '    """Generate RFC 6962 Merkle consistency proof from old_size to len(leaves)."""\n'
            "    def sub(m: int, sub_leaves: List[bytes], b: bool) -> List[bytes]:\n"
            "        n = len(sub_leaves)\n"
            "        if m == n:\n"
            "            return [] if b else [build_ct_root(sub_leaves)]\n"
            "        k = _lp2(n)\n"
            "        if m <= k:\n"
            "            return sub(m, sub_leaves[:k], b) + [build_ct_root(sub_leaves[k:])]\n"
            "        return sub(m - k, sub_leaves[k:], False) + [build_ct_root(sub_leaves[:k])]\n"
            "    return sub(old_size, leaves, True)\n\n\n"
            "def verify_merkle_consistency(\n"
            "    old_size: int, new_size: int, old_root: bytes, new_root: bytes, proof: List[bytes]\n"
            ") -> bool:\n"
            '    """Verify RFC 6962 append-only Merkle consistency proof between old_size and new_size."""\n'
            "    if old_size == new_size:\n"
            "        return old_root == new_root and not proof\n"
            "    if not (0 < old_size < new_size) or not proof:\n"
            "        return False\n"
            "    fn, sn = old_size - 1, new_size - 1\n"
            "    idx = 0\n"
            "    while fn & 1:\n"
            "        fn >>= 1\n"
            "        sn >>= 1\n"
            "    if fn == 0:\n"
            "        fr = sr = old_root\n"
            "    else:\n"
            "        fr = sr = proof[0]\n"
            "        idx = 1\n"
            "    for p in proof[idx:]:\n"
            "        if sn == 0:\n"
            "            return False\n"
            "        if (fn & 1) or fn == sn:\n"
            "            fr = _hn(p, fr)\n"
            "            sr = _hn(p, sr)\n"
            "            while fn != 0 and (fn & 1) == 0:\n"
            "                fn >>= 1\n"
            "                sn >>= 1\n"
            "        else:\n"
            "            sr = _hn(sr, p)\n"
            "        fn >>= 1\n"
            "        sn >>= 1\n"
            "    return sn == 0 and fr == old_root and sr == new_root\n"
        ),
    ),
    _mk_c(
        "w3_crypto_scram_sha256_proof",
        "security_defensive",
        "medium",
        "RFC 5802/7677 SCRAM-SHA-256 SaltedKey / ClientProof / ServerSignature Step",
        "Implement RFC 7677 SCRAM-SHA-256 client proof & verification `verify_scram_sha256(password, salt, iters, auth_message, client_proof_b64) -> tuple[bool, str]` deriving `SaltedPassword = PBKDF2-SHA256`, `ClientKey`, `StoredKey`, `ClientSignature`, recovering candidate `ClientKey = ClientProof XOR ClientSignature`, verifying `SHA256(ClientKey) == StoredKey`, and returning `(ok, server_sig_b64)`.",
        "verify_scram_sha256",
        "O(iters) PBKDF2 + O(1) HMAC verify",
        ["crypto", "scram-sha256", "rfc7677", "auth"],
        [
            "import base64, hashlib, hmac\nsalt = b'saltsalt'; iters = 4096; auth = b'n=user,r=c,r=cs,s=s,i=4096,c=biws,r=cs'\nsp = hashlib.pbkdf2_hmac('sha256', b'pencil', salt, iters)\nck = hmac.new(sp, b'Client Key', hashlib.sha256).digest()\nst = hashlib.sha256(ck).digest()\ncs = hmac.new(st, auth, hashlib.sha256).digest()\ncp = base64.b64encode(bytes(a^b for a,b in zip(ck, cs))).decode()\nok, ssig = verify_scram_sha256('pencil', salt, iters, auth, cp)\nassert ok is True and len(base64.b64decode(ssig)) == 32",
            "assert verify_scram_sha256('wrong', b's'*8, 4096, b'msg', 'AAAA'*11)[0] is False",
            "assert verify_scram_sha256('pw', b's'*8, 4096, b'msg', 'not-base64!') == (False, '')",
            "assert verify_scram_sha256('pw', b's'*8, 100, b'msg', 'AAAA') == (False, '')",
            "assert verify_scram_sha256('pw', b's'*8, 4096, b'msg', 'AA==') == (False, '')",
        ],
        (
            "1. Enforce minimum iteration bound `iters >= 4096` and validate exact 32-byte decoded `client_proof`.\n"
            "2. Zero-knowledge-like key recovery invariant: server stores `StoredKey = SHA256(ClientKey)` rather than `ClientKey` itself; XORing `ClientProof ^ ClientSignature` recovers candidate `ClientKey'` whose SHA-256 must match `StoredKey` via `hmac.compare_digest` before issuing `ServerSignature = HMAC(ServerKey, auth_message)`!\n"
            "3. Guard malformed base64 cleanly.\n"
            "4. Complexity: O(iters) PBKDF2 stretching time."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def verify_scram_sha256(\n"
            "    password: str,\n"
            "    salt: bytes,\n"
            "    iters: int,\n"
            "    auth_message: bytes,\n"
            "    client_proof_b64: str,\n"
            ") -> Tuple[bool, str]:\n"
            '    """Verify SCRAM-SHA-256 ClientProof and emit ServerSignature if authentic."""\n'
            "    if iters < 4096:\n"
            "        return False, ''\n"
            "    try:\n"
            "        c_proof = base64.b64decode(client_proof_b64, validate=True)\n"
            "    except Exception:\n"
            "        return False, ''\n"
            "    if len(c_proof) != 32:\n"
            "        return False, ''\n"
            "    salted = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iters, dklen=32)\n"
            "    ck_ref = hmac.new(salted, b'Client Key', hashlib.sha256).digest()\n"
            "    stored = hashlib.sha256(ck_ref).digest()\n"
            "    csig = hmac.new(stored, auth_message, hashlib.sha256).digest()\n"
            "    cand_ck = bytes(a ^ b for a, b in zip(c_proof, csig))\n"
            "    if not hmac.compare_digest(hashlib.sha256(cand_ck).digest(), stored):\n"
            "        return False, ''\n"
            "    skey = hmac.new(salted, b'Server Key', hashlib.sha256).digest()\n"
            "    ssig = hmac.new(skey, auth_message, hashlib.sha256).digest()\n"
            "    return True, base64.b64encode(ssig).decode('ascii')\n"
        ),
    ),
    _mk_c(
        "w3_crypto_envelope_aead_hmac",
        "security_defensive",
        "medium",
        "Encrypt-then-MAC Authenticated Stream Cipher Envelope (`SHA-256-CTR + HMAC-SHA256`)",
        "Implement deterministic authenticated encryption `seal_envelope(enc_key: bytes, mac_key: bytes, nonce16: bytes, plaintext: bytes, aad: bytes) -> bytes` using SHA-256 counter-mode keystream XOR and Encrypt-then-MAC `HMAC-SHA256(mac_key, nonce16 || len(aad) || aad || ciphertext)`, plus `open_envelope(...) -> bytes | None` verifying MAC in constant time BEFORE decrypting!",
        "open_envelope",
        "O(|plaintext| + |aad|) single pass and O(|plaintext|) space",
        ["crypto", "aead", "encrypt-then-mac", "hmac"],
        [
            "ek, mk, n = b'e'*32, b'm'*32, b'n'*16\nct = seal_envelope(ek, mk, n, b'top secret', b'hdr')\nassert open_envelope(ek, mk, n, ct, b'hdr') == b'top secret'",
            "ek, mk, n = b'e'*32, b'm'*32, b'n'*16\nct = bytearray(seal_envelope(ek, mk, n, b'hello', b'aad')); ct[0] ^= 1\nassert open_envelope(ek, mk, n, bytes(ct), b'aad') is None",
            "ek, mk, n = b'e'*32, b'm'*32, b'n'*16\nct = seal_envelope(ek, mk, n, b'hello', b'aad1')\nassert open_envelope(ek, mk, n, ct, b'aad2') is None",
            "ek, mk, n = b'e'*32, b'm'*32, b'n'*16\nct = seal_envelope(ek, mk, n, b'', b'')\nassert open_envelope(ek, mk, n, ct, b'') == b''",
            "assert open_envelope(b'e'*32, b'm'*32, b'n'*16, b'short', b'') is None",
        ],
        (
            "1. Enforce minimum ciphertext length (`>= 32` MAC bytes) on `open_envelope`.\n"
            "2. Encrypt-then-MAC security invariant: authenticate `nonce16 || struct.pack('>Q', len(aad)) || aad || ciphertext` via `HMAC-SHA256`, verify via `hmac.compare_digest` BEFORE generating any decryption keystream (preventing padding/chosen-ciphertext decryption oracles!), and domain-separate CTR blocks by `(enc_key, nonce16, counter)`!\n"
            "3. Handle empty plaintext and AAD cleanly.\n"
            "4. Complexity: O(|plaintext| + |aad|) time and space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n"
            "from typing import Optional\n\n\n"
            "def _keystream(enc_key: bytes, nonce16: bytes, length: int) -> bytes:\n"
            "    out = bytearray()\n"
            "    ctr = 0\n"
            "    while len(out) < length:\n"
            "        blk = hashlib.sha256(enc_key + nonce16 + struct.pack('>Q', ctr)).digest()\n"
            "        out.extend(blk)\n"
            "        ctr += 1\n"
            "    return bytes(out[:length])\n\n\n"
            "def seal_envelope(enc_key: bytes, mac_key: bytes, nonce16: bytes, pt: bytes, aad: bytes) -> bytes:\n"
            '    """Authenticate and encrypt plaintext+aad via SHA256-CTR + Encrypt-then-MAC HMAC."""\n'
            "    ks = _keystream(enc_key, nonce16, len(pt))\n"
            "    ct = bytes(a ^ b for a, b in zip(pt, ks))\n"
            "    mac_in = nonce16 + struct.pack('>Q', len(aad)) + aad + ct\n"
            "    tag = hmac.new(mac_key, mac_in, hashlib.sha256).digest()\n"
            "    return ct + tag\n\n\n"
            "def open_envelope(\n"
            "    enc_key: bytes, mac_key: bytes, nonce16: bytes, sealed: bytes, aad: bytes\n"
            ") -> Optional[bytes]:\n"
            '    """Verify HMAC tag in constant time BEFORE decrypting sealed envelope."""\n'
            "    if len(sealed) < 32:\n"
            "        return None\n"
            "    ct, tag = sealed[:-32], sealed[-32:]\n"
            "    mac_in = nonce16 + struct.pack('>Q', len(aad)) + aad + ct\n"
            "    expected = hmac.new(mac_key, mac_in, hashlib.sha256).digest()\n"
            "    if not hmac.compare_digest(expected, tag):\n"
            "        return None\n"
            "    ks = _keystream(enc_key, nonce16, len(ct))\n"
            "    return bytes(a ^ b for a, b in zip(ct, ks))\n"
        ),
    ),
    _mk_c(
        "w3_crypto_crc32c_castagnoli",
        "security_defensive",
        "medium",
        "Castagnoli CRC-32C Checksum & Byte-Range Incremental Combinator (`crc32c_combine`)",
        "Implement CRC-32C (Castagnoli polynomial `0x82F63B78` reflected, used by RocksDB/gRPC/NVMe/iSCSI) `crc32c(data: bytes) -> int` and zero-copy GF(2) matrix `crc32c_combine(crc1: int, crc2: int, len2: int) -> int` matching `crc32c(part1 + part2)` in `O(log len2)`!",
        "crc32c_combine",
        "O(N) CRC-32C + O(log len2) GF(2) combine",
        ["crypto", "crc32c", "castagnoli", "gf2-matrix"],
        [
            "assert crc32c(b'123456789') == 0xE3069283",
            "assert crc32c_combine(crc32c(b'1234'), crc32c(b'56789'), 5) == 0xE3069283",
            "assert crc32c(b'') == 0 and crc32c_combine(crc32c(b'abc'), 0, 0) == crc32c(b'abc')",
            "assert crc32c_combine(0, crc32c(b'xyz'), 3) == crc32c(b'xyz')",
            "p1, p2 = b'A'*100, b'B'*250; assert crc32c_combine(crc32c(p1), crc32c(p2), len(p2)) == crc32c(p1 + p2)",
        ],
        (
            "1. Precompute/compute reflected CRC-32C (`0x82F63B78`) with standard `0xFFFFFFFF` pre/post inversion matching `0xE3069283` on `b'123456789'`.\n"
            "2. GF(2) affine linearity invariant: `crc32c(A || B) == crc32c(A || 0^|B|) ^ crc32c(0^|A| || B)` reduces combining two precomputed chunk checksums to multiplying `crc1` by `X^(8 * len2) mod P(X)` via repeated GF(2) 32x32 operator squaring in `O(log len2)`!\n"
            "3. Handle `len2 == 0` returning `crc1` cleanly.\n"
            "4. Complexity: O(|data|) checksum and O(log len2) combine."
        ),
        (
            "from typing import List\n\n\n"
            "def crc32c(data: bytes) -> int:\n"
            '    """Compute IEEE/Castagnoli CRC-32C checksum (poly 0x82F63B78)."""\n'
            "    crc = 0xFFFFFFFF\n"
            "    for b in data:\n"
            "        crc ^= b\n"
            "        for _ in range(8):\n"
            "            crc = (crc >> 1) ^ 0x82F63B78 if (crc & 1) else (crc >> 1)\n"
            "    return crc ^ 0xFFFFFFFF\n\n\n"
            "def crc32c_combine(crc1: int, crc2: int, len2: int) -> int:\n"
            '    """Combine CRC-32C checksums of two contiguous chunks in O(log len2) without re-reading data."""\n'
            "    if len2 <= 0:\n"
            "        return crc1 & 0xFFFFFFFF\n"
            "    def gf2_mat_vec(mat: List[int], vec: int) -> int:\n"
            "        s = 0\n"
            "        i = 0\n"
            "        while vec:\n"
            "            if vec & 1:\n"
            "                s ^= mat[i]\n"
            "            vec >>= 1\n"
            "            i += 1\n"
            "        return s\n"
            "    def gf2_sq(sq: List[int], mat: List[int]) -> None:\n"
            "        for n in range(32):\n"
            "            sq[n] = gf2_mat_vec(mat, mat[n])\n"
            "    even = [0] * 32\n"
            "    odd = [0] * 32\n"
            "    odd[0] = 0x82F63B78\n"
            "    row = 1\n"
            "    for n in range(1, 32):\n"
            "        odd[n] = row\n"
            "        row <<= 1\n"
            "    gf2_sq(even, odd)\n"
            "    gf2_sq(odd, even)\n"
            "    c1 = crc1 & 0xFFFFFFFF\n"
            "    rem = len2\n"
            "    while rem > 0:\n"
            "        gf2_sq(even, odd)\n"
            "        if rem & 1:\n"
            "            c1 = gf2_mat_vec(even, c1)\n"
            "        rem >>= 1\n"
            "        if rem == 0:\n"
            "            break\n"
            "        gf2_sq(odd, even)\n"
            "        if rem & 1:\n"
            "            c1 = gf2_mat_vec(odd, c1)\n"
            "        rem >>= 1\n"
            "    return (c1 ^ crc2) & 0xFFFFFFFF\n"
        ),
    ),
    _mk_c(
        "w3_crypto_murmur3_32_x86",
        "security_defensive",
        "medium",
        "MurmurHash3 32-Bit (`x86_32`) Exact Test-Vector Implementation",
        "Implement canonical 32-bit MurmurHash3 `murmurhash3_32(data: bytes, seed: int = 0) -> int` with `c1=0xcc9e2d51`, `c2=0x1b873593`, 4-byte little-endian body chunks, tail byte switch, and `fmix32` avalanche finalizer.",
        "murmurhash3_32",
        "O(N) 4-byte chunk hashing and O(1) space",
        ["crypto", "murmurhash3", "non-crypto-hash", "avalanche"],
        [
            "assert murmurhash3_32(b'', 0) == 0",
            "assert murmurhash3_32(b'', 1) == 0x514e28b7",
            "assert murmurhash3_32(b'hello', 0) == 0x248bfa47",
            "assert murmurhash3_32(b'hello, world', 0x9747b28c) == 0x9a933e00",
            "assert murmurhash3_32(b'abcd', 0) != murmurhash3_32(b'abce', 0)",
        ],
        (
            "1. Mask all intermediate operations to unsigned 32-bit `0xFFFFFFFF`.\n"
            "2. Avalanche finalization invariant: process full 4-byte little-endian blocks with `(c1, rotl 15, c2)` and `rotl 13 * 5 + 0xe6546b64`, fold remaining `1..3` tail bytes in exact little-endian order, XOR `len(data)`, and run `fmix32` so flipping any single bit changes ~50% of output bits!\n"
            "3. Verify standard SMHasher test vectors (`b''`, `b'hello'`).\n"
            "4. Complexity: O(|data|) time and O(1) space."
        ),
        (
            "import struct\n\n\n"
            "def murmurhash3_32(data: bytes, seed: int = 0) -> int:\n"
            '    """Compute canonical 32-bit MurmurHash3 (x86_32) hash."""\n'
            "    m32 = 0xFFFFFFFF\n"
            "    def rotl(x: int, r: int) -> int:\n"
            "        return ((x << r) | (x >> (32 - r))) & m32\n"
            "    c1, c2 = 0xCC9E2D51, 0x1B873593\n"
            "    h1 = seed & m32\n"
            "    n = len(data)\n"
            "    nblocks = n // 4\n"
            "    for i in range(nblocks):\n"
            "        k1 = struct.unpack_from('<I', data, i * 4)[0]\n"
            "        k1 = (k1 * c1) & m32\n"
            "        k1 = rotl(k1, 15)\n"
            "        k1 = (k1 * c2) & m32\n"
            "        h1 ^= k1\n"
            "        h1 = rotl(h1, 13)\n"
            "        h1 = (h1 * 5 + 0xE6546B64) & m32\n"
            "    tail = data[nblocks * 4 :]\n"
            "    k1 = 0\n"
            "    for idx in range(len(tail) - 1, -1, -1):\n"
            "        k1 = (k1 << 8) | tail[idx]\n"
            "    if tail:\n"
            "        k1 = (k1 * c1) & m32\n"
            "        k1 = rotl(k1, 15)\n"
            "        k1 = (k1 * c2) & m32\n"
            "        h1 ^= k1\n"
            "    h1 ^= n\n"
            "    h1 ^= h1 >> 16\n"
            "    h1 = (h1 * 0x85EBCA6B) & m32\n"
            "    h1 ^= h1 >> 13\n"
            "    h1 = (h1 * 0xC2B2AE35) & m32\n"
            "    h1 ^= h1 >> 16\n"
            "    return h1\n"
        ),
    ),
    _mk_c(
        "w3_crypto_constant_time_bsearch",
        "security_defensive",
        "medium",
        "Branchless Constant-Time Select, Byte-Equal & Key-Lookup Primitives",
        "Implement branchless bit-arithmetic helpers `ct_select(cond_0_or_1: int, a: int, b: int) -> int`, `ct_eq_bytes(x: bytes, y: bytes) -> bool` (constant-time length-checked XOR accumulator), and `ct_lookup_slot(table: list[int], target_idx: int) -> int` scanning EVERY table element with bitmasks without secret-dependent early exits or indexing!",
        "ct_lookup_slot",
        "O(N) secret-oblivious scan and O(1) space",
        ["crypto", "constant-time", "side-channel", "oblivious"],
        [
            "assert ct_lookup_slot([10, 20, 30, 40], 2) == 30 and ct_lookup_slot([10, 20], 5) == 0",
            "assert ct_select(1, 99, 11) == 99 and ct_select(0, 99, 11) == 11",
            "assert ct_eq_bytes(b'secret', b'secret') is True and ct_eq_bytes(b'secret', b'secreX') is False",
            "assert ct_eq_bytes(b'a', b'ab') is False and ct_eq_bytes(b'', b'') is True",
            "assert ct_lookup_slot([], 0) == 0",
        ],
        (
            "1. Derive bitmask `mask = -(cond & 1)` (`~0` when `1`, `0` when `0`) so `ct_select` returns `(a & mask) | (b & ~mask)`.\n"
            "2. Cache-timing & branch-oblivious invariant: rather than `return table[secret_idx]` (which leaks cache lines!), `ct_lookup_slot` visits EVERY index `0..N-1` accumulating `acc |= val & match_mask` where `match_mask` is computed purely from arithmetic sign/zero bit collapsing (`is_zero(i ^ target_idx)`) without conditional `if` branches!\n"
            "3. Verify length equality cleanly inside `ct_eq_bytes` accumulating XOR across all bytes.\n"
            "4. Complexity: O(N) full scan and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def ct_select(cond: int, a: int, b: int) -> int:\n"
            '    """Select a if cond==1 else b via branchless bitmask."""\n'
            "    mask = -(cond & 1)\n"
            "    return (a & mask) ^ (b & ~mask)\n\n\n"
            "def ct_eq_bytes(x: bytes, y: bytes) -> bool:\n"
            '    """Compare two byte strings without secret-dependent early exit."""\n'
            "    if len(x) != len(y):\n"
            "        return False\n"
            "    diff = 0\n"
            "    for a, b in zip(x, y):\n"
            "        diff |= a ^ b\n"
            "    return diff == 0\n\n\n"
            "def ct_lookup_slot(table: List[int], target_idx: int) -> int:\n"
            '    """Obliviously select table[target_idx] scanning every slot with branchless masks."""\n'
            "    acc = 0\n"
            "    for i, val in enumerate(table):\n"
            "        d = (i ^ target_idx) & 0xFFFFFFFF\n"
            "        # Collapse 32-bit d==0 to eq=1, else 0 without Python boolean branch\n"
            "        nz = ((d | -d) >> 31) & 1\n"
            "        eq = 1 ^ nz\n"
            "        acc |= val & (-eq)\n"
            "    return acc\n"
        ),
    ),
    _mk_c(
        "w3_crypto_rsa_pss_toy_oaep",
        "security_defensive",
        "hard",
        "PKCS#1 MGF1-SHA256 Mask Generation Function & RSA-OAEP Pad/Unpad Roundtrip",
        "Implement PKCS#1 v2.2 `mgf1_sha256(seed: bytes, mask_len: int) -> bytes` and fixed-size `oaep_pad(msg: bytes, k_bytes: int, seed32: bytes) -> bytes` / `oaep_unpad(em: bytes) -> bytes | None` (`hLen = 32`, empty label SHA-256 hash `lHash`), verifying leading `0x00`, `lHash`, and `0x01` separator without oracle leaks!",
        "oaep_unpad",
        "O(k) MGF1 XOR masking and O(k) space",
        ["crypto", "oaep", "mgf1", "pkcs1"],
        [
            "em = oaep_pad(b'hello RSA!', 128, b's'*32)\nassert len(em) == 128 and em[0] == 0 and oaep_unpad(em) == b'hello RSA!'",
            "em = bytearray(oaep_pad(b'x', 128, b's'*32)); em[50] ^= 1; assert oaep_unpad(bytes(em)) is None",
            "em = bytearray(oaep_pad(b'x', 128, b's'*32)); em[0] = 1; assert oaep_unpad(bytes(em)) is None",
            "em = oaep_pad(b'', 128, b'k'*32); assert oaep_unpad(em) == b''",
            "ok = False\ntry:\n    oaep_pad(b'A'*100, 128, b's'*32)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Implement MGF1-SHA256 appending big-endian 4-byte counter `C = 0, 1, ...` hashed with `seed`.\n"
            "2. Manger padding-oracle resistance invariant: `oaep_pad` enforces `len(msg) <= k - 2*32 - 2`, builds `DB = lHash || 0x00... || 0x01 || msg`, masks symmetrically `maskedDB = DB ^ MGF1(seed)` and `maskedSeed = seed ^ MGF1(maskedDB)`, while `oaep_unpad` completes ALL checks (`y == 0`, `lHash` match via `hmac.compare_digest`, non-zero padding check before `0x01`) uniformly before returning `None` on failure!\n"
            "3. Handle zero-length plaintext cleanly.\n"
            "4. Complexity: O(k) time and O(k) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n"
            "from typing import Optional\n\n\n"
            "def mgf1_sha256(seed: bytes, mask_len: int) -> bytes:\n"
            '    """Compute PKCS#1 v2.2 MGF1 mask generation using SHA-256."""\n'
            "    out = bytearray()\n"
            "    ctr = 0\n"
            "    while len(out) < mask_len:\n"
            "        out.extend(hashlib.sha256(seed + struct.pack('>I', ctr)).digest())\n"
            "        ctr += 1\n"
            "    return bytes(out[:mask_len])\n\n\n"
            "def oaep_pad(msg: bytes, k_bytes: int, seed32: bytes) -> bytes:\n"
            '    """Encode message with deterministic RSA-OAEP SHA-256 padding."""\n'
            "    hlen = 32\n"
            "    if len(seed32) != hlen or len(msg) > k_bytes - 2 * hlen - 2:\n"
            "        raise ValueError('message too long or bad seed')\n"
            "    lhash = hashlib.sha256(b'').digest()\n"
            "    ps = b'\\x00' * (k_bytes - len(msg) - 2 * hlen - 2)\n"
            "    db = lhash + ps + b'\\x01' + msg\n"
            "    db_mask = mgf1_sha256(seed32, len(db))\n"
            "    masked_db = bytes(a ^ b for a, b in zip(db, db_mask))\n"
            "    seed_mask = mgf1_sha256(masked_db, hlen)\n"
            "    masked_seed = bytes(a ^ b for a, b in zip(seed32, seed_mask))\n"
            "    return b'\\x00' + masked_seed + masked_db\n\n\n"
            "def oaep_unpad(em: bytes) -> Optional[bytes]:\n"
            '    """Decode RSA-OAEP SHA-256 block returning None uniformly on any validation failure."""\n'
            "    hlen = 32\n"
            "    if len(em) < 2 * hlen + 2:\n"
            "        return None\n"
            "    y, masked_seed, masked_db = em[0], em[1 : 1 + hlen], em[1 + hlen :]\n"
            "    seed_mask = mgf1_sha256(masked_db, hlen)\n"
            "    seed = bytes(a ^ b for a, b in zip(masked_seed, seed_mask))\n"
            "    db_mask = mgf1_sha256(seed, len(masked_db))\n"
            "    db = bytes(a ^ b for a, b in zip(masked_db, db_mask))\n"
            "    lhash = hashlib.sha256(b'').digest()\n"
            "    lhash_ok = hmac.compare_digest(db[:hlen], lhash)\n"
            "    sep_idx = -1\n"
            "    bad_pad = 0\n"
            "    seen_one = False\n"
            "    for i in range(hlen, len(db)):\n"
            "        b = db[i]\n"
            "        if not seen_one:\n"
            "            if b == 1:\n"
            "                sep_idx = i\n"
            "                seen_one = True\n"
            "            elif b != 0:\n"
            "                bad_pad = 1\n"
            "    if y != 0 or not lhash_ok or not seen_one or bad_pad:\n"
            "        return None\n"
            "    return db[sep_idx + 1 :]\n"
        ),
    ),
    _mk_c(
        "w3_crypto_schnorr_modp_sig",
        "security_defensive",
        "medium",
        "Schnorr Prime-Order Subgroup Signature & Non-Interactive Verification (`mod P`)",
        "Implement Schnorr signatures over prime group `(p=467, q=233, g=4)` (`g^q == 1 mod p`) with SHA-256 Fiat-Shamir challenge `e = SHA256(R || pub || msg) mod q`: `schnorr_sign(sk, k_nonce, msg) -> (R, s)` and `schnorr_verify(pub, msg, sig) -> bool` checking `0 < R < p` and `g^s == R * pub^e (mod p)`.",
        "schnorr_verify",
        "O(log P) modular exponentiation",
        ["crypto", "schnorr", "digital-signature", "fiat-shamir"],
        [
            "sk = 73; pub = pow(4, sk, 467); sig = schnorr_sign(sk, 41, b'hello')\nassert schnorr_verify(pub, b'hello', sig) is True and schnorr_verify(pub, b'tampered', sig) is False",
            "sk = 19; pub = pow(4, sk, 467); r, s = schnorr_sign(sk, 10, b'm'); assert schnorr_verify(pub, b'm', (r, (s + 1) % 233)) is False",
            "assert schnorr_verify(16, b'm', (0, 5)) is False and schnorr_verify(16, b'm', (467, 5)) is False",
            "sk = 100; pub = pow(4, sk, 467); assert schnorr_verify(pub, b'', schnorr_sign(sk, 77, b'')) is True",
            "sk = 200; pub = pow(4, sk, 467); r, s = schnorr_sign(sk, 88, b'a'); assert schnorr_verify(pub, b'a', (r, -1)) is False",
        ],
        (
            "1. Bind commitment `R = g^k mod p`, public key `pub = g^sk mod p`, and `msg` inside `e = int.from_bytes(sha256(...), 'big') % q`.\n"
            "2. Fiat-Shamir verification invariant: `s = (k + e * sk) mod q` guarantees `g^s == g^(k + e*sk) == R * pub^e (mod p)` whenever `0 < R < p` and `0 <= s < q` without revealing `sk`!\n"
            "3. Guard out-of-range `R` or `s` returning `False`.\n"
            "4. Complexity: O(log P) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Tuple\n\n"
            "_P, _Q, _G = 467, 233, 4\n\n\n"
            "def _challenge(r: int, pub: int, msg: bytes) -> int:\n"
            "    h = hashlib.sha256(f'{r}:{pub}:'.encode('ascii') + msg).digest()\n"
            "    return int.from_bytes(h, 'big') % _Q\n\n\n"
            "def schnorr_sign(sk: int, k_nonce: int, msg: bytes) -> Tuple[int, int]:\n"
            '    """Create Schnorr Fiat-Shamir signature (R, s) over subgroup mod 467."""\n'
            "    pub = pow(_G, sk, _P)\n"
            "    r = pow(_G, k_nonce, _P)\n"
            "    e = _challenge(r, pub, msg)\n"
            "    s = (k_nonce + e * sk) % _Q\n"
            "    return r, s\n\n\n"
            "def schnorr_verify(pub: int, msg: bytes, sig: Tuple[int, int]) -> bool:\n"
            '    """Verify Schnorr signature (R, s) checking group bounds and g^s == R * pub^e mod P."""\n'
            "    r, s = sig\n"
            "    if not (0 < r < _P and 0 < pub < _P and 0 <= s < _Q):\n"
            "        return False\n"
            "    e = _challenge(r, pub, msg)\n"
            "    lhs = pow(_G, s, _P)\n"
            "    rhs = (r * pow(pub, e, _P)) % _P\n"
            "    return lhs == rhs\n"
        ),
    ),
    _mk_c(
        "w3_crypto_hkdf_key_hierarchy",
        "security_defensive",
        "easy",
        "Domain-Separated HKDF-SHA256 Master-Key Subkey Tree Deriver",
        "Implement `derive_subkey(master_ikm: bytes, tenant_id: str, purpose: str, key_bytes: int = 32) -> bytes` deriving a domain-separated key via RFC 5869 HKDF-SHA256 with length-prefixed `info = len(tenant)|tenant|len(purpose)|purpose` so cross-tenant or cross-purpose boundary collisions (`'ab'+'c'` vs `'a'+'bc'`) are impossible!",
        "derive_subkey",
        "O(key_bytes / 32) HKDF-SHA256 calls",
        ["crypto", "hkdf", "domain-separation", "key-hierarchy"],
        [
            "k1 = derive_subkey(b'm'*32, 'ab', 'c')\nk2 = derive_subkey(b'm'*32, 'a', 'bc')\nassert k1 != k2 and len(k1) == 32",
            "assert derive_subkey(b'm'*32, 't1', 'enc') == derive_subkey(b'm'*32, 't1', 'enc')",
            "assert derive_subkey(b'm'*32, 't1', 'enc') != derive_subkey(b'm'*32, 't1', 'mac')",
            "assert len(derive_subkey(b'm', 't', 'p', 64)) == 64",
            "ok = False\ntry:\n    derive_subkey(b'm', 't', 'p', 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `1 <= key_bytes <= 255 * 32`.\n"
            "2. Canonical framing invariant: pack `struct.pack('>I', len(tb)) + tb + struct.pack('>I', len(pb)) + pb` inside `info` so injecting delimiters cannot collide `('ab', 'c')` with `('a', 'bc')`!\n"
            "3. Run RFC 5869 Extract (`salt = b'\\x00'*32`) + Expand cleanly.\n"
            "4. Complexity: O(key_bytes / 32) HMAC calls."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n\n\n"
            "def derive_subkey(\n"
            "    master_ikm: bytes, tenant_id: str, purpose: str, key_bytes: int = 32\n"
            ") -> bytes:\n"
            '    """Derive collision-free domain-separated subkey via length-framed HKDF-SHA256."""\n'
            "    if not (1 <= key_bytes <= 255 * 32):\n"
            "        raise ValueError('invalid key_bytes')\n"
            "    tb = tenant_id.encode('utf-8')\n"
            "    pb = purpose.encode('utf-8')\n"
            "    info = struct.pack('>I', len(tb)) + tb + struct.pack('>I', len(pb)) + pb\n"
            "    prk = hmac.new(b'\\x00' * 32, master_ikm, hashlib.sha256).digest()\n"
            "    okm = bytearray()\n"
            "    prev = b''\n"
            "    c = 1\n"
            "    while len(okm) < key_bytes:\n"
            "        prev = hmac.new(prk, prev + info + bytes([c]), hashlib.sha256).digest()\n"
            "        okm.extend(prev)\n"
            "        c += 1\n"
            "    return bytes(okm[:key_bytes])\n"
        ),
    ),
    _mk_c(
        "w3_crypto_pkcs7_padding_ct",
        "security_defensive",
        "medium",
        "PKCS#7 Block Padding & Constant-Time Pad-Oracle-Safe Unpadder",
        "Implement `pkcs7_pad(data: bytes, block_size: int = 16) -> bytes` and `pkcs7_unpad_ct(padded: bytes, block_size: int = 16) -> bytes | None` inspecting ALL trailing `block_size` bytes in constant-time bitmasks (`good_pad`) rather than short-circuiting so attackers gain zero byte-by-byte oracle leaks!",
        "pkcs7_unpad_ct",
        "O(block_size) branchless pad verify",
        ["crypto", "pkcs7", "padding-oracle", "constant-time"],
        [
            "p = pkcs7_pad(b'YELLOW SUBMARINE', 16); assert len(p) == 32 and pkcs7_unpad_ct(p, 16) == b'YELLOW SUBMARINE'",
            "assert pkcs7_unpad_ct(pkcs7_pad(b'abc', 16), 16) == b'abc'",
            "bad = bytearray(pkcs7_pad(b'abc', 16)); bad[-2] ^= 1; assert pkcs7_unpad_ct(bytes(bad), 16) is None",
            "assert pkcs7_unpad_ct(b'A'*15 + b'\\x00', 16) is None and pkcs7_unpad_ct(b'A'*15 + b'\\x11', 16) is None",
            "assert pkcs7_unpad_ct(b'short', 16) is None",
        ],
        (
            "1. On pad, append `pad_len = block_size - (len(data) % block_size)` copies of `bytes([pad_len])` (always `1..block_size`).\n"
            "2. Vaudenay padding-oracle defense invariant: verify `len(padded) % block_size == 0` and non-empty, extract `pad = padded[-1]`, and loop over ALL `i in range(block_size)` accumulating mismatch bits `(padded[-1 - i] ^ pad) & mask_lt(i, pad)` without early `break` so invalid length `0` or corrupted padding byte fails uniformly!\n"
            "3. Return `padded[:-pad]` only when valid.\n"
            "4. Complexity: O(block_size) verify time."
        ),
        (
            "from typing import Optional\n\n\n"
            "def pkcs7_pad(data: bytes, block_size: int = 16) -> bytes:\n"
            '    """Apply RFC 5652 PKCS#7 block padding for block_size in 1..255."""\n'
            "    if not (1 <= block_size <= 255):\n"
            "        raise ValueError('bad block_size')\n"
            "    pad = block_size - (len(data) % block_size)\n"
            "    return data + bytes([pad]) * pad\n\n\n"
            "def pkcs7_unpad_ct(padded: bytes, block_size: int = 16) -> Optional[bytes]:\n"
            '    """Strip PKCS#7 padding scanning trailing block uniformly to resist padding oracles."""\n'
            "    if not padded or (len(padded) % block_size) != 0:\n"
            "        return None\n"
            "    pad = padded[-1]\n"
            "    bad = 1 if (pad == 0 or pad > block_size) else 0\n"
            "    tail = padded[-block_size:]\n"
            "    for i in range(block_size):\n"
            "        b = tail[block_size - 1 - i]\n"
            "        if i < pad:\n"
            "            bad |= b ^ pad\n"
            "    if bad != 0:\n"
            "        return None\n"
            "    return padded[:-pad]\n"
        ),
    ),
    _mk_c(
        "w3_crypto_bech32_checksum",
        "security_defensive",
        "hard",
        "BIP-173 Bech32 Polymod Checksum Encoder & Single-Bit Error Detector",
        "Implement BIP-173 Bech32 checksum (`bech32_encode(hrp: str, data5: list[int]) -> str` and `bech32_verify(addr: str) -> tuple[bool, str, list[int]]`) using exact 5-bit `polymod` BCH generator constants `(0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3)`.",
        "bech32_verify",
        "O(L) GF(32) polymod scan and O(L) space",
        ["crypto", "bech32", "bch-checksum", "bip173"],
        [
            "enc = bech32_encode('bc', [0, 14, 20, 15, 7, 13, 26, 0, 25, 18, 6, 11, 13, 8, 21, 4, 20, 3, 17, 2, 29, 3, 12, 29, 3, 4, 15, 24, 20, 6, 14, 30, 22])\nassert enc == 'bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4'\nok, hrp, data = bech32_verify(enc)\nassert ok and hrp == 'bc' and len(data) == 33",
            "bad = 'bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5'\nassert bech32_verify(bad) == (False, '', [])",
            "assert bech32_verify('BC1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4')[0] is True",
            "assert bech32_verify('Bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4') == (False, '', [])",
            "assert bech32_verify('no_sep') == (False, '', [])",
        ],
        (
            "1. Reject mixed-case addresses per BIP-173 (`addr.lower() != addr and addr.upper() != addr`) and locate the last `'1'` separator.\n"
            "2. BCH polymod invariant: expand HRP into high 3-bit / `0` / low 5-bit chunks, shift 30-bit `chk` over GF(2^5) generator taps, and append 6 base32 checksum chars matching `polymod == 1` on decode (guaranteeing detection of up to 4 substitution errors within window)! \n"
            "3. Verify canonical BIP-173 vector `'bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4'`.\n"
            "4. Complexity: O(|addr|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "_CHARSET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'\n"
            "_GEN = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)\n\n\n"
            "def _polymod(values: List[int]) -> int:\n"
            "    chk = 1\n"
            "    for v in values:\n"
            "        b = chk >> 25\n"
            "        chk = ((chk & 0x1FFFFFF) << 5) ^ v\n"
            "        for i in range(5):\n"
            "            if (b >> i) & 1:\n"
            "                chk ^= _GEN[i]\n"
            "    return chk\n\n\n"
            "def _hrp_expand(hrp: str) -> List[int]:\n"
            "    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]\n\n\n"
            "def bech32_encode(hrp: str, data5: List[int]) -> str:\n"
            '    """Encode human-readable part + 5-bit data into BIP-173 Bech32 string."""\n'
            "    vals = _hrp_expand(hrp) + data5\n"
            "    pm = _polymod(vals + [0, 0, 0, 0, 0, 0]) ^ 1\n"
            "    csum = [(pm >> (5 * (5 - i))) & 31 for i in range(6)]\n"
            "    return hrp + '1' + ''.join(_CHARSET[d] for d in data5 + csum)\n\n\n"
            "def bech32_verify(addr: str) -> Tuple[bool, str, List[int]]:\n"
            '    """Verify BIP-173 Bech32 checksum rejecting mixed case or bad characters."""\n'
            "    if not addr or (addr.lower() != addr and addr.upper() != addr):\n"
            "        return False, '', []\n"
            "    s = addr.lower()\n"
            "    pos = s.rfind('1')\n"
            "    if pos < 1 or pos + 7 > len(s):\n"
            "        return False, '', []\n"
            "    hrp = s[:pos]\n"
            "    if any(ord(c) < 33 or ord(c) > 126 for c in hrp):\n"
            "        return False, '', []\n"
            "    data: List[int] = []\n"
            "    for c in s[pos + 1 :]:\n"
            "        idx = _CHARSET.find(c)\n"
            "        if idx < 0:\n"
            "            return False, '', []\n"
            "        data.append(idx)\n"
            "    if _polymod(_hrp_expand(hrp) + data) != 1:\n"
            "        return False, '', []\n"
            "    return True, hrp, data[:-6]\n"
        ),
    ),
    _mk_c(
        "w3_crypto_cbor_canonical_int_str",
        "security_defensive",
        "medium",
        "Deterministic RFC 8949 Canonical CBOR Encoder/Decoder for WebAuthn / COSE Keys",
        "Implement canonical RFC 8949 CBOR encoder `encode_cbor_canon(obj)` & decoder `decode_cbor_canon(buf)` supporting ints (negatives + uints), `bytes`, `str`, `list`, `bool`/`None`, and `dict` (keys sorted strictly by shortest bytewise canonical CBOR encoding!).",
        "decode_cbor_canon",
        "O(N log N) canonical CBOR sort + O(N) codec",
        ["crypto", "cbor", "webauthn", "rfc8949"],
        [
            "obj = {'b': [1, -5, True], 'a': b'\\x01\\x02'}\nraw = encode_cbor_canon(obj)\nassert decode_cbor_canon(raw) == obj",
            "r1 = encode_cbor_canon({'z': 1, 'aa': 2}); r2 = encode_cbor_canon({'aa': 2, 'z': 1}); assert r1 == r2 and r1.index(b'z') < r1.index(b'aa')",
            "assert decode_cbor_canon(encode_cbor_canon([0, -1, 23, 24, 65536, -1000])) == [0, -1, 23, 24, 65536, -1000]",
            "assert decode_cbor_canon(encode_cbor_canon({'x': None, 'f': False})) == {'x': None, 'f': False}",
            "ok = False\ntry:\n    decode_cbor_canon(b'\\x19\\x01')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Encode major-type + minimal-length integer headers (`<24`, `1B`, `2B`, `4B`, `8B`) per RFC 8949 §4.2.\n"
            "2. Canonical map-ordering invariant: sort dictionary keys by `(len(encoded_key), encoded_key)` (Notice `'z'` length-1 precedes `'aa'` length-2!) so COSE/WebAuthn signature verification digests remain bit-identical across languages!\n"
            "3. Raise `ValueError` on truncated buffers or trailing leftover bytes.\n"
            "4. Complexity: O(|data| log |keys|) encode and O(|data|) decode."
        ),
        (
            "import struct\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def _enc_head(major: int, val: int) -> bytes:\n"
            "    m = major << 5\n"
            "    if val < 24:\n"
            "        return bytes([m | val])\n"
            "    if val <= 0xFF:\n"
            "        return bytes([m | 24, val])\n"
            "    if val <= 0xFFFF:\n"
            "        return bytes([m | 25]) + struct.pack('>H', val)\n"
            "    if val <= 0xFFFFFFFF:\n"
            "        return bytes([m | 26]) + struct.pack('>I', val)\n"
            "    return bytes([m | 27]) + struct.pack('>Q', val)\n\n\n"
            "def encode_cbor_canon(obj: Any) -> bytes:\n"
            '    """Encode Python primitive/container into RFC 8949 canonical deterministic CBOR."""\n'
            "    if obj is False:\n"
            "        return b'\\xf4'\n"
            "    if obj is True:\n"
            "        return b'\\xf5'\n"
            "    if obj is None:\n"
            "        return b'\\xf6'\n"
            "    if isinstance(obj, int):\n"
            "        return _enc_head(0, obj) if obj >= 0 else _enc_head(1, -1 - obj)\n"
            "    if isinstance(obj, bytes):\n"
            "        return _enc_head(2, len(obj)) + obj\n"
            "    if isinstance(obj, str):\n"
            "        b = obj.encode('utf-8')\n"
            "        return _enc_head(3, len(b)) + b\n"
            "    if isinstance(obj, list):\n"
            "        return _enc_head(4, len(obj)) + b''.join(encode_cbor_canon(x) for x in obj)\n"
            "    if isinstance(obj, dict):\n"
            "        pairs = sorted(((encode_cbor_canon(k), encode_cbor_canon(v)) for k, v in obj.items()), key=lambda kv: (len(kv[0]), kv[0]))\n"
            "        return _enc_head(5, len(pairs)) + b''.join(k + v for k, v in pairs)\n"
            "    raise TypeError(f'unsupported CBOR type: {type(obj)}')\n\n\n"
            "def decode_cbor_canon(buf: bytes) -> Any:\n"
            '    """Decode canonical CBOR buffer validating strict length bounds."""\n'
            "    pos = 0\n"
            "    def read_arg(ai: int) -> int:\n"
            "        nonlocal pos\n"
            "        if ai < 24:\n"
            "            return ai\n"
            "        widths = {24: (1, 'B'), 25: (2, '>H'), 26: (4, '>I'), 27: (8, '>Q')}\n"
            "        if ai not in widths:\n"
            "            raise ValueError('bad additional info')\n"
            "        w, fmt = widths[ai]\n"
            "        if pos + w > len(buf):\n"
            "            raise ValueError('truncated CBOR')\n"
            "        val = struct.unpack_from(fmt, buf, pos)[0]\n"
            "        pos += w\n"
            "        return int(val)\n"
            "    def dec() -> Any:\n"
            "        nonlocal pos\n"
            "        if pos >= len(buf):\n"
            "            raise ValueError('unexpected EOF')\n"
            "        ib = buf[pos]\n"
            "        pos += 1\n"
            "        maj, ai = ib >> 5, ib & 0x1F\n"
            "        if maj == 7:\n"
            "            if ai == 20:\n"
            "                return False\n"
            "            if ai == 21:\n"
            "                return True\n"
            "            if ai == 22:\n"
            "                return None\n"
            "            raise ValueError('unsupported simple val')\n"
            "        arg = read_arg(ai)\n"
            "        if maj == 0:\n"
            "            return arg\n"
            "        if maj == 1:\n"
            "            return -1 - arg\n"
            "        if maj in (2, 3):\n"
            "            if pos + arg > len(buf):\n"
            "                raise ValueError('truncated byte/text string')\n"
            "            chunk = buf[pos : pos + arg]\n"
            "            pos += arg\n"
            "            return chunk if maj == 2 else chunk.decode('utf-8')\n"
            "        if maj == 4:\n"
            "            return [dec() for _ in range(arg)]\n"
            "        if maj == 5:\n"
            "            out = {}\n"
            "            for _ in range(arg):\n"
            "                k = dec()\n"
            "                out[k] = dec()\n"
            "            return out\n"
            "        raise ValueError('unsupported CBOR major type')\n"
            "    val = dec()\n"
            "    if pos != len(buf):\n"
            "        raise ValueError('trailing CBOR bytes')\n"
            "    return val\n"
        ),
    ),
    _mk_c(
        "w3_crypto_asn1_der_tlv",
        "security_defensive",
        "medium",
        "Strict X.690 DER ASN.1 TLV Parser Rejecting Non-Minimal Lengths & Trailing Garbage",
        "Parse X.690 DER-encoded ASN.1 TLV objects (`0x02` INTEGER, `0x04` OCTET STRING, `0x06` OID raw, `0x30` SEQUENCE) returning nested Python tuples `(tag, decoded_value)`, strictly rejecting indefinite lengths (`0x80`), non-minimal long-form lengths (`<= 127` encoded in long form or leading zero length bytes), and non-minimal/padded INTEGERs!",
        "parse_der_tlv",
        "O(B) strict single-pass DER parse",
        ["crypto", "asn1", "der", "x509"],
        [
            "seq = bytes.fromhex('300b020105040668656c6c6f21')\nassert parse_der_tlv(seq) == (0x30, [(0x02, 5), (0x04, b'hello!')])",
            "assert parse_der_tlv(bytes.fromhex('0201ff')) == (0x02, -1)",
            "ok = False\ntry:\n    parse_der_tlv(bytes.fromhex('048103616263'))\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    parse_der_tlv(bytes.fromhex('02020005'))\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    parse_der_tlv(bytes.fromhex('04016100'))\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Decode tag byte and length byte distinguishing short form (`b < 0x80`) from definite long form (`0x81..0x84`).\n"
            "2. Bleichenbacher / BER-malleability defense invariant: DER mandates canonical shortest representation — reject `0x80` indefinite lengths, reject long-form lengths for `< 128` or leading `0x00` bytes in length octets, and reject overlong INTEGER leading `0x00`/`0xFF` bytes (`len >= 2` where top 9 bits are all `0` or all `1`)!\n"
            "3. Recursively parse `0x30` SEQUENCE payloads validating exact end alignment.\n"
            "4. Complexity: O(|der_bytes|) time and space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def parse_der_tlv(buf: bytes) -> Tuple[int, Any]:\n"
            '    """Parse strict canonical X.690 DER ASN.1 TLV rejecting malleable length/int encodings."""\n'
            "    def parse_at(start: int, end: int) -> Tuple[Tuple[int, Any], int]:\n"
            "        if start + 2 > end:\n"
            "            raise ValueError('truncated DER header')\n"
            "        tag = buf[start]\n"
            "        lb = buf[start + 1]\n"
            "        pos = start + 2\n"
            "        if lb == 0x80:\n"
            "            raise ValueError('indefinite length forbidden in DER')\n"
            "        if lb < 0x80:\n"
            "            length = lb\n"
            "        else:\n"
            "            nbytes = lb & 0x7F\n"
            "            if pos + nbytes > end:\n"
            "                raise ValueError('truncated DER length')\n"
            "            if buf[pos] == 0:\n"
            "                raise ValueError('non-minimal DER length leading zero')\n"
            "            length = int.from_bytes(buf[pos : pos + nbytes], 'big')\n"
            "            pos += nbytes\n"
            "            if length < 128:\n"
            "                raise ValueError('non-minimal long-form DER length')\n"
            "        v_end = pos + length\n"
            "        if v_end > end:\n"
            "            raise ValueError('DER payload truncated')\n"
            "        payload = buf[pos:v_end]\n"
            "        if tag == 0x02:\n"
            "            if not payload:\n"
            "                raise ValueError('empty DER integer')\n"
            "            if len(payload) >= 2 and ((payload[0] == 0 and (payload[1] & 0x80) == 0) or (payload[0] == 0xFF and (payload[1] & 0x80) != 0)):\n"
            "                raise ValueError('non-minimal DER integer')\n"
            "            return (tag, int.from_bytes(payload, 'big', signed=True)), v_end\n"
            "        if tag == 0x30:\n"
            "            items: List[Any] = []\n"
            "            cur = pos\n"
            "            while cur < v_end:\n"
            "                child, cur = parse_at(cur, v_end)\n"
            "                items.append(child)\n"
            "            return (tag, items), v_end\n"
            "        return (tag, payload), v_end\n"
            "    obj, consumed = parse_at(0, len(buf))\n"
            "    if consumed != len(buf):\n"
            "        raise ValueError('trailing bytes after DER root')\n"
            "    return obj\n"
        ),
    ),
    _mk_c(
        "w3_crypto_lamport_ots_one_time",
        "security_defensive",
        "medium",
        "Post-Quantum Hash-Based Lamport One-Time Signature (Sign & Verify on 256-Bit Digest)",
        "Implement hash-based Lamport-Diffie OTS over SHA-256: `lamport_keygen(seed: bytes)` generates `256` `(sk0, sk1)` 32-byte pairs + public `(pk0, pk1)` SHA-256 hashes; `lamport_sign(sk, msg)` reveals `sk_bit[i]` per digest bit; `lamport_verify(pk, msg, sig)` hashes each revealed preimage against `pk_bit[i]`!",
        "lamport_verify",
        "O(256) SHA-256 evals and O(256) hashes",
        ["crypto", "post-quantum", "lamport-ots", "hash-based-sig"],
        [
            "sk, pk = lamport_keygen(b'master_seed')\nsig = lamport_sign(sk, b'pq message')\nassert lamport_verify(pk, b'pq message', sig) is True and lamport_verify(pk, b'other', sig) is False",
            "sk, pk = lamport_keygen(b'seed')\nsig = lamport_sign(sk, b'a'); sig[0] = b'\\x00'*32\nassert lamport_verify(pk, b'a', sig) is False",
            "sk, pk = lamport_keygen(b'seed')\nassert lamport_verify(pk, b'a', []) is False",
            "sk, pk = lamport_keygen(b'seed1'); _, pk2 = lamport_keygen(b'seed2')\nassert lamport_verify(pk2, b'hi', lamport_sign(sk, b'hi')) is False",
            "sk, pk = lamport_keygen(b's'); assert lamport_verify(pk, b'', lamport_sign(sk, b'')) is True",
        ],
        (
            "1. Derive deterministic `(sk0_i, sk1_i)` secrets from `sha256(seed + i + 0/1)` and publish public commitments `sha256(sk0_i)` / `sha256(sk1_i)`.\n"
            "2. Preimage-commitment security invariant: signing reveals `sk[i][bit_i]` for every bit of `sha256(msg)`; verifying checks `hmac.compare_digest(sha256(sig[i]), pk[i][bit_i])`, meaning forging a signature on a DIFFERENT message requires inverting SHA-256 on at least one flipped bit!\n"
            "3. Guard signature list length `== 256`.\n"
            "4. Complexity: O(256) SHA-256 hashes per operation."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n"
            "from typing import List, Tuple\n\n"
            "PairList = List[Tuple[bytes, bytes]]\n\n\n"
            "def lamport_keygen(seed: bytes) -> Tuple[PairList, PairList]:\n"
            '    """Generate 256-bit Lamport One-Time Signature secret and public key pairs."""\n'
            "    sk: PairList = []\n"
            "    pk: PairList = []\n"
            "    for i in range(256):\n"
            "        s0 = hashlib.sha256(seed + struct.pack('>HB', i, 0)).digest()\n"
            "        s1 = hashlib.sha256(seed + struct.pack('>HB', i, 1)).digest()\n"
            "        sk.append((s0, s1))\n"
            "        pk.append((hashlib.sha256(s0).digest(), hashlib.sha256(s1).digest()))\n"
            "    return sk, pk\n\n\n"
            "def lamport_sign(sk: PairList, msg: bytes) -> List[bytes]:\n"
            '    """Sign SHA-256(msg) bits by revealing corresponding Lamport secret preimages."""\n'
            "    dig = hashlib.sha256(msg).digest()\n"
            "    sig: List[bytes] = []\n"
            "    for i in range(256):\n"
            "        bit = (dig[i >> 3] >> (7 - (i & 7))) & 1\n"
            "        sig.append(sk[i][bit])\n"
            "    return sig\n\n\n"
            "def lamport_verify(pk: PairList, msg: bytes, sig: List[bytes]) -> bool:\n"
            '    """Verify 256 Lamport preimage reveals against public SHA-256 commitments."""\n'
            "    if len(sig) != 256 or len(pk) != 256:\n"
            "        return False\n"
            "    dig = hashlib.sha256(msg).digest()\n"
            "    ok = True\n"
            "    for i in range(256):\n"
            "        bit = (dig[i >> 3] >> (7 - (i & 7))) & 1\n"
            "        if not hmac.compare_digest(hashlib.sha256(sig[i]).digest(), pk[i][bit]):\n"
            "            ok = False\n"
            "    return ok\n"
        ),
    ),
    _mk_c(
        "w3_crypto_hkdf_hmac_sha512",
        "security_defensive",
        "easy",
        "RFC 5869 HKDF-SHA512 High-Security 512-Bit Key Derivation",
        "Implement `hkdf_sha512(ikm: bytes, salt: bytes, info: bytes, length: int) -> bytes` following RFC 5869 with SHA-512 (`HashLen = 64`, max output `255 * 64 = 16320` bytes, defaulting empty `salt` to `64` zero bytes).",
        "hkdf_sha512",
        "O(length / 64) HMAC-SHA512 calls and O(length) space",
        ["crypto", "hkdf", "sha512", "rfc5869"],
        [
            "k = hkdf_sha512(b'secret', b'salt', b'ctx', 64); assert len(k) == 64",
            "assert hkdf_sha512(b's', b'', b'a', 100) == hkdf_sha512(b's', b'\\x00'*64, b'a', 100)",
            "assert hkdf_sha512(b's', b'x', b'a', 32) != hkdf_sha512(b's', b'x', b'b', 32)",
            "ok = False\ntry:\n    hkdf_sha512(b's', b'', b'', 255 * 64 + 1)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    hkdf_sha512(b's', b'', b'', 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `1 <= length <= 255 * 64`.\n"
            "2. RFC 5869 SHA-512 Extract/Expand invariant: zero-pad empty `salt` to exact block digest width `64` bytes for `PRK = HMAC-SHA512(salt, ikm)`, then chain `T(i)` blocks with 1-byte counter `i`!\n"
            "3. Truncate exact `length` bytes from output keying material.\n"
            "4. Complexity: O(length / 64) HMAC-SHA512 calls."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def hkdf_sha512(ikm: bytes, salt: bytes, info: bytes, length: int) -> bytes:\n"
            '    """Derive key material using RFC 5869 HKDF-SHA512."""\n'
            "    if not (1 <= length <= 255 * 64):\n"
            "        raise ValueError('invalid HKDF-SHA512 length')\n"
            "    real_salt = salt if salt else b'\\x00' * 64\n"
            "    prk = hmac.new(real_salt, ikm, hashlib.sha512).digest()\n"
            "    out = bytearray()\n"
            "    prev = b''\n"
            "    idx = 1\n"
            "    while len(out) < length:\n"
            "        prev = hmac.new(prk, prev + info + bytes([idx]), hashlib.sha512).digest()\n"
            "        out.extend(prev)\n"
            "        idx += 1\n"
            "    return bytes(out[:length])\n"
        ),
    ),
    _mk_c(
        "w3_crypto_hotp_rfc4226_resync",
        "security_defensive",
        "easy",
        "RFC 4226 Counter-Based HOTP Verifier with Look-Ahead Counter Resynchronization",
        "Verify a 6-to-8-digit counter-based HOTP token `verify_hotp_resync(secret: bytes, cur_counter: int, code: str, lookahead: int = 5) -> tuple[bool, int]` returning `(True, matched_counter + 1)` on first constant-time match in `[cur_counter .. cur_counter + lookahead]`, else `(False, cur_counter)`.",
        "verify_hotp_resync",
        "O(lookahead) HMAC-SHA1 checks and O(1) space",
        ["crypto", "hotp", "rfc4226", "mfa"],
        [
            "import hmac, hashlib, struct\nsec = b'12345678901234567890'\ndef hotp(c):\n    m = hmac.new(sec, struct.pack('>Q', c), hashlib.sha1).digest()\n    o = m[-1] & 0x0F\n    return f'{(struct.unpack(\">I\", m[o:o+4])[0] & 0x7FFFFFFF) % 1000000:06d}'\nassert verify_hotp_resync(sec, 0, hotp(3), 5) == (True, 4)",
            "import hmac, hashlib, struct\nsec = b'12345678901234567890'\nm = hmac.new(sec, struct.pack('>Q', 0), hashlib.sha1).digest()\no = m[-1] & 0x0F; code0 = f'{(struct.unpack(\">I\", m[o:o+4])[0] & 0x7FFFFFFF) % 1000000:06d}'\nok, nxt = verify_hotp_resync(sec, 0, code0, 2); assert ok and nxt == 1 and verify_hotp_resync(sec, nxt, code0, 2) == (False, 1)",
            "assert verify_hotp_resync(b'k', 0, '12345', 3) == (False, 0)",
            "assert verify_hotp_resync(b'k', 0, 'abcdef', 3) == (False, 0)",
            "assert verify_hotp_resync(b'k', 10, '123456789', 3) == (False, 10)",
        ],
        (
            "1. Validate `code` is ASCII digits of length `6..8`.\n"
            "2. Look-ahead monotonic counter invariant: scan `c` forward from `cur_counter` up to `cur_counter + lookahead`; matching `c` advances server counter strictly past `c` (`c + 1`) so hardware tokens pressed accidentally offline resync automatically while old tokens can never replay!\n"
            "3. Compare via `hmac.compare_digest`.\n"
            "4. Complexity: O(lookahead) HMAC calls and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n"
            "from typing import Tuple\n\n\n"
            "def verify_hotp_resync(\n"
            "    secret: bytes, cur_counter: int, code: str, lookahead: int = 5\n"
            ") -> Tuple[bool, int]:\n"
            '    """Verify 6-8 digit RFC 4226 HOTP token across lookahead window and advance counter."""\n'
            "    digits = len(code)\n"
            "    if not (6 <= digits <= 8) or not code.isascii() or not code.isdigit():\n"
            "        return False, cur_counter\n"
            "    mod = 10**digits\n"
            "    for c in range(cur_counter, cur_counter + lookahead + 1):\n"
            "        mac = hmac.new(secret, struct.pack('>Q', c), hashlib.sha1).digest()\n"
            "        off = mac[-1] & 0x0F\n"
            "        num = (struct.unpack('>I', mac[off : off + 4])[0] & 0x7FFFFFFF) % mod\n"
            "        if hmac.compare_digest(f'{num:0{digits}d}', code):\n"
            "            return True, c + 1\n"
            "    return False, cur_counter\n"
        ),
    ),
    _mk_c(
        "w3_crypto_blinded_rsa_modexp",
        "security_defensive",
        "medium",
        "Blinded RSA Signature Verification & Private-Exponent Blinding Oracle Guard",
        "Given public `(n, e)`, private `d`, message hash `m` (`0 <= m < n`), and secret random blinding factor `r` (`gcd(r, n) == 1`), compute blinded RSA signature `s = (r_inv * pow((m * pow(r, e, n)) % n, d, n)) % n` and verify `pow(s, e, n) == m`!",
        "blinded_rsa_sign_and_verify",
        "O(log n) modular arithmetic and O(1) space",
        ["crypto", "rsa", "blinding", "side-channel"],
        [
            "s, ok = blinded_rsa_sign_and_verify(3233, 17, 2753, 65, 19); assert ok is True and pow(s, 17, 3233) == 65",
            "s, ok = blinded_rsa_sign_and_verify(3233, 17, 2753, 0, 19); assert ok is True and s == 0",
            "s, ok = blinded_rsa_sign_and_verify(3233, 17, 2753, 1234, 7); assert ok is True",
            "ok = False\ntry:\n    blinded_rsa_sign_and_verify(3233, 17, 2753, 65, 61)\nexcept ValueError:\n    ok = True\nassert ok",
            "s, ok = blinded_rsa_sign_and_verify(3233, 17, 1, 65, 19); assert ok is False",
        ],
        (
            "1. Validate `math.gcd(r, n) == 1` so `r` is invertible modulo `n`.\n"
            "2. RSA multiplicative blinding invariant: transforming `m' = m * r^e mod n` masks `m` completely during private `d` exponentiation (thwarting timing & power-analysis attacks), then unblinding by `r^{-1}` recovers exact `(m * r^e)^d * r^{-1} == m^d mod n` verified directly with `pow(s, e, n) == m` (fault-attack defense!)!\n"
            "3. Guard `m == 0` cleanly.\n"
            "4. Complexity: O(log n) modular multiplications."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def blinded_rsa_sign_and_verify(\n"
            "    n: int, e: int, d: int, m: int, r: int\n"
            ") -> Tuple[int, bool]:\n"
            '    """Compute RSA signature via blinding factor r and verify against fault injection."""\n'
            "    if math.gcd(r, n) != 1 or not (0 <= m < n):\n"
            "        raise ValueError('invalid blinding factor or message')\n"
            "    m_blind = (m * pow(r, e, n)) % n\n"
            "    s_blind = pow(m_blind, d, n)\n"
            "    s = (s_blind * pow(r, -1, n)) % n\n"
            "    return s, pow(s, e, n) == m\n"
        ),
    ),
    _mk_c(
        "w3_crypto_fnv1a_64_streaming",
        "security_defensive",
        "easy",
        "64-Bit FNV-1a Streaming Hasher with Deterministic Salt & Length Mixing",
        "Implement `FNV1a64` supporting incremental `.update(chunk: bytes)` calls and `.digest() -> int` (`offset=14695981039346656037`, `prime=1099511628211`) matching single-shot `fnv1a_64(full_bytes)` across arbitrary chunk boundaries.",
        "FNV1a64",
        "O(N) streaming update and O(1) state",
        ["crypto", "fnv1a", "streaming-hash", "64-bit"],
        [
            "h = FNV1a64(); h.update(b'hello '); h.update(b'world')\nh2 = FNV1a64(); h2.update(b'hello world')\nassert h.digest() == h2.digest() == 0x779a65e7023cd2e7",
            "assert FNV1a64().digest() == 0xcbf29ce484222325",
            "h = FNV1a64(); h.update(b''); assert h.digest() == 0xcbf29ce484222325",
            "h1 = FNV1a64(); h1.update(b'abc'); h2 = FNV1a64(); [h2.update(bytes([b])) for b in b'abc']; assert h1.digest() == h2.digest()",
            "assert 0 <= FNV1a64().update_and_digest(b'xyz') < (1 << 64)",
        ],
        (
            "1. Initialize 64-bit state to FNV-1a offset basis `0xCBF29CE484222325`.\n"
            "2. Streaming associativity invariant: processing `state = ((state ^ byte) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF` byte-by-byte guarantees chunk boundaries never alter the digest!\n"
            "3. Verify canonical `b'hello world'` and empty input vectors.\n"
            "4. Complexity: O(|data|) time and O(1) state."
        ),
        (
            "class FNV1a64:\n"
            '    """Streaming 64-bit FNV-1a hash accumulator."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._h = 0xCBF29CE484222325\n\n"
            "    def update(self, chunk: bytes) -> None:\n"
            "        h = self._h\n"
            "        for b in chunk:\n"
            "            h ^= b\n"
            "            h = (h * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF\n"
            "        self._h = h\n\n"
            "    def digest(self) -> int:\n"
            "        return self._h\n\n"
            "    def update_and_digest(self, chunk: bytes) -> int:\n"
            "        self.update(chunk)\n"
            "        return self._h\n"
        ),
    ),
    _mk_c(
        "w3_crypto_keyed_blake2s_mac",
        "security_defensive",
        "medium",
        "Keyed BLAKE2s MAC Signer & Verifier with Personalization Context Tag",
        "Implement `blake2s_sign_tag(key: bytes, msg: bytes, person16: bytes, digest_size: int = 32) -> bytes` and `blake2s_verify_tag(key, msg, person16, tag) -> bool` using `hashlib.blake2s` native keyed + `person` domain separation and `hmac.compare_digest`, enforcing `1 <= len(key) <= 32` and `len(person16) <= 8`.",
        "blake2s_verify_tag",
        "O(|msg|) single-pass keyed BLAKE2s",
        ["crypto", "blake2s", "mac", "domain-separation"],
        [
            "t = blake2s_sign_tag(b'k'*16, b'payload', b'app-v1')\nassert len(t) == 32 and blake2s_verify_tag(b'k'*16, b'payload', b'app-v1', t) is True",
            "t = blake2s_sign_tag(b'k'*16, b'payload', b'app-v1')\nassert blake2s_verify_tag(b'k'*16, b'payload', b'app-v2', t) is False",
            "t = blake2s_sign_tag(b'k'*16, b'a', b'p')\nassert blake2s_verify_tag(b'k'*16, b'b', b'p', t) is False",
            "ok = False\ntry:\n    blake2s_sign_tag(b'', b'msg', b'p')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert blake2s_verify_tag(b'k'*8, b'm', b'p', b'badlen') is False",
        ],
        (
            "1. Enforce non-empty key `1 <= len(key) <= 32` and `len(person) <= 8` (BLAKE2s hardware parameter block limits).\n"
            "2. Native personalization separation invariant: passing `person=` directly into the BLAKE2s IV parameter block binds the MAC tag cryptographically to the application context so identical `(key, payload)` under `'app-v1'` vs `'app-v2'` never collide!\n"
            "3. Verify tag length matches expected digest length before `hmac.compare_digest`.\n"
            "4. Complexity: O(|msg|) time."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def blake2s_sign_tag(\n"
            "    key: bytes, msg: bytes, person: bytes, digest_size: int = 32\n"
            ") -> bytes:\n"
            '    """Compute native keyed+personalized BLAKE2s MAC tag."""\n'
            "    if not (1 <= len(key) <= 32) or len(person) > 8:\n"
            "        raise ValueError('invalid BLAKE2s key or personalization length')\n"
            "    return hashlib.blake2s(msg, key=key, person=person, digest_size=digest_size).digest()\n\n\n"
            "def blake2s_verify_tag(\n"
            "    key: bytes, msg: bytes, person: bytes, tag: bytes, digest_size: int = 32\n"
            ") -> bool:\n"
            '    """Verify keyed+personalized BLAKE2s MAC tag in constant time."""\n'
            "    if len(tag) != digest_size or not (1 <= len(key) <= 32) or len(person) > 8:\n"
            "        return False\n"
            "    expected = blake2s_sign_tag(key, msg, person, digest_size)\n"
            "    return hmac.compare_digest(expected, tag)\n"
        ),
    ),
    _mk_c(
        "w3_crypto_salt_commitment_scheme",
        "security_defensive",
        "easy",
        "Cryptographic Commit-Reveal Fair Coin-Flip Scheme (SHA-256 Binding + Hiding)",
        "Implement `commit_choice(choice: bytes, nonce32: bytes) -> bytes` (`SHA256(b'COMMIT\\x00' || len(choice) || choice || nonce32)`) and `verify_reveal(commitment: bytes, choice: bytes, nonce32: bytes) -> bool` checking exact `32`-byte nonce and constant-time equality.",
        "verify_reveal",
        "O(|choice|) SHA-256 commit/open",
        ["crypto", "commitment-scheme", "commit-reveal", "fairness"],
        [
            "c = commit_choice(b'HEADS', b'r'*32); assert verify_reveal(c, b'HEADS', b'r'*32) is True",
            "c = commit_choice(b'HEADS', b'r'*32); assert verify_reveal(c, b'TAILS', b'r'*32) is False",
            "c = commit_choice(b'HEADS', b'r'*32); assert verify_reveal(c, b'HEADS', b'x'*32) is False",
            "assert verify_reveal(b'\\x00'*32, b'HEADS', b'short') is False",
            "assert commit_choice(b'a', b'1'*32) != commit_choice(b'a', b'2'*32)",
        ],
        (
            "1. Require exact 32-byte (256-bit) high-entropy `nonce32` so low-entropy choices like `'HEADS'`/`'TAILS'` remain computationally hidden until reveal.\n"
            "2. Length-framed binding invariant: hashing domain prefix + 4-byte `len(choice)` + `choice` + `nonce32` eliminates length-extension or boundary-shift equivocation between `(choice, nonce)`!\n"
            "3. Verify commitment via `hmac.compare_digest`.\n"
            "4. Complexity: O(|choice|) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n\n\n"
            "def commit_choice(choice: bytes, nonce32: bytes) -> bytes:\n"
            '    """Create hiding and binding SHA-256 commitment for commit-reveal protocol."""\n'
            "    if len(nonce32) != 32:\n"
            "        raise ValueError('nonce32 must be 32 bytes')\n"
            "    return hashlib.sha256(b'COMMIT\\x00' + struct.pack('>I', len(choice)) + choice + nonce32).digest()\n\n\n"
            "def verify_reveal(commitment: bytes, choice: bytes, nonce32: bytes) -> bool:\n"
            '    """Verify revealed (choice, nonce32) against SHA-256 commitment in constant time."""\n'
            "    if len(commitment) != 32 or len(nonce32) != 32:\n"
            "        return False\n"
            "    return hmac.compare_digest(commit_choice(choice, nonce32), commitment)\n"
        ),
    ),
    _mk_c(
        "w3_crypto_hmac_key_wrap_siv",
        "security_defensive",
        "medium",
        "Nonce-Misuse-Resistant Synthetic-IV (SIV-Style) Deterministic Secret Envelope",
        "Implement deterministic SIV-like AEAD `siv_seal(mac_key: bytes, enc_key: bytes, aad: bytes, plaintext: bytes) -> bytes` deriving `SIV = HMAC-SHA256(mac_key, b'SIV' || len(aad) || aad || len(pt) || pt)` and encrypting `plaintext` via `SHA256-CTR(enc_key, SIV[:16])`, returning `SIV || ciphertext`, plus `siv_open` verifying `SIV` after decryption!",
        "siv_open",
        "O(|plaintext| + |aad|) two-pass SIV",
        ["crypto", "siv", "nonce-misuse-resistant", "aead"],
        [
            "mk, ek = b'M'*32, b'E'*32\nbox = siv_seal(mk, ek, b'ctx', b'key-material')\nassert box == siv_seal(mk, ek, b'ctx', b'key-material') and siv_open(mk, ek, b'ctx', box) == b'key-material'",
            "mk, ek = b'M'*32, b'E'*32\nbox = bytearray(siv_seal(mk, ek, b'ctx', b'abc')); box[-1] ^= 0xFF\nassert siv_open(mk, ek, b'ctx', bytes(box)) is None",
            "mk, ek = b'M'*32, b'E'*32\nbox = siv_seal(mk, ek, b'ctx1', b'abc')\nassert siv_open(mk, ek, b'ctx2', box) is None",
            "assert siv_open(b'M'*32, b'E'*32, b'', b'short') is None",
            "mk, ek = b'M'*32, b'E'*32\nassert siv_open(mk, ek, b'', siv_seal(mk, ek, b'', b'')) == b''",
        ],
        (
            "1. Compute synthetic IV `SIV = HMAC-SHA256(mac_key, framing(aad, plaintext))` over plaintext and AAD FIRST.\n"
            "2. Nonce-misuse resistance invariant: deriving the CTR IV deterministically from the MAC of `(aad, plaintext)` eliminates catastrophic two-time-pad reuse even without an external RNG nonce, leaking ONLY equality of identical `(aad, plaintext)` inputs; on `siv_open`, decrypt `ct` then verify recomputed `SIV'` via `hmac.compare_digest`!\n"
            "3. Guard truncated inputs `< 32` bytes.\n"
            "4. Complexity: O(|plaintext| + |aad|) time."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n"
            "from typing import Optional\n\n\n"
            "def _siv_ctr(enc_key: bytes, iv: bytes, data: bytes) -> bytes:\n"
            "    ks = bytearray()\n"
            "    c = 0\n"
            "    while len(ks) < len(data):\n"
            "        ks.extend(hashlib.sha256(enc_key + iv + struct.pack('>Q', c)).digest())\n"
            "        c += 1\n"
            "    return bytes(a ^ b for a, b in zip(data, ks))\n\n\n"
            "def _siv_mac(mac_key: bytes, aad: bytes, pt: bytes) -> bytes:\n"
            "    msg = b'SIV\\x00' + struct.pack('>QQ', len(aad), len(pt)) + aad + pt\n"
            "    return hmac.new(mac_key, msg, hashlib.sha256).digest()\n\n\n"
            "def siv_seal(mac_key: bytes, enc_key: bytes, aad: bytes, pt: bytes) -> bytes:\n"
            '    """Deterministically seal (aad, plaintext) using SIV-HMAC-SHA256."""\n'
            "    siv = _siv_mac(mac_key, aad, pt)\n"
            "    ct = _siv_ctr(enc_key, siv[:16], pt)\n"
            "    return siv + ct\n\n\n"
            "def siv_open(mac_key: bytes, enc_key: bytes, aad: bytes, box: bytes) -> Optional[bytes]:\n"
            '    """Decrypt and verify SIV tag in constant time returning None on tampering."""\n'
            "    if len(box) < 32:\n"
            "        return None\n"
            "    siv, ct = box[:32], box[32:]\n"
            "    pt = _siv_ctr(enc_key, siv[:16], ct)\n"
            "    expected = _siv_mac(mac_key, aad, pt)\n"
            "    return pt if hmac.compare_digest(expected, siv) else None\n"
        ),
    ),
    _mk_c(
        "w3_crypto_hash_chain_ratchet",
        "security_defensive",
        "medium",
        "Forward-Secure Symmetric Key Ratchet (`K_{t+1} = SHA256('NEXT' || K_t)`)",
        "Implement a symmetric forward-secure ratchet `SymmetricRatchet(root_key: bytes)` where `advance() -> bytes` derives a message key `MK_t = HMAC(chain_key, b'MSG')` and immediately overwrites `chain_key = HMAC(chain_key, b'CHAIN')`, plus `fast_forward(steps)` verifying future state while old keys remain cryptographically unrecoverable from later state.",
        "SymmetricRatchet",
        "O(1) per ratchet step and O(1) state",
        ["crypto", "ratchet", "forward-secrecy", "signal-protocol"],
        [
            "r = SymmetricRatchet(b'init'*8); k0 = r.advance(); k1 = r.advance(); assert len(k0) == 32 and k0 != k1",
            "r1 = SymmetricRatchet(b'seed'*8); r2 = SymmetricRatchet(b'seed'*8); r1.advance(); r1.advance(); k2 = r1.advance()\nr2.fast_forward(2); assert r2.advance() == k2",
            "r = SymmetricRatchet(b'a'*32); assert r.step == 0 and len(r.advance()) == 32 and r.step == 1",
            "r1 = SymmetricRatchet(b'a'*32); r2 = SymmetricRatchet(b'b'*32); assert r1.advance() != r2.advance()",
            "ok = False\ntry:\n    SymmetricRatchet(b'x').fast_forward(-1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Maintain only the current 32-byte `chain_key` and step index.\n"
            "2. One-way forward-secrecy invariant: separate output `msg_key = HMAC(ck, b'\\x01MSG')` from next chain key `ck = HMAC(ck, b'\\x02CHAIN')` before returning `msg_key`, guaranteeing compromise of `chain_key` at step `t` cannot invert HMAC to recover `MK_{0..t-1}`!\n"
            "3. Guard negative `fast_forward` steps with `ValueError`.\n"
            "4. Complexity: O(1) per advance and O(1) state."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "class SymmetricRatchet:\n"
            '    """Forward-secure HMAC-SHA256 symmetric KDF chain ratchet."""\n\n'
            "    def __init__(self, root_key: bytes) -> None:\n"
            "        self._ck = hashlib.sha256(root_key).digest()\n"
            "        self.step = 0\n\n"
            "    def advance(self) -> bytes:\n"
            "        mk = hmac.new(self._ck, b'\\x01MSG', hashlib.sha256).digest()\n"
            "        self._ck = hmac.new(self._ck, b'\\x02CHAIN', hashlib.sha256).digest()\n"
            "        self.step += 1\n"
            "        return mk\n\n"
            "    def fast_forward(self, steps: int) -> None:\n"
            "        if steps < 0:\n"
            "            raise ValueError('steps must be non-negative')\n"
            "        for _ in range(steps):\n"
            "            self.advance()\n"
        ),
    ),
    _mk_c(
        "w3_crypto_pbkdf2_key_stretch_bench",
        "security_defensive",
        "easy",
        "PBKDF2-HMAC-SHA512 Key-Derivation & Multi-Algorithm Digest Router",
        "Implement `derive_master_and_subkeys(password: str, salt: bytes, iters: int) -> dict[str, str]` stretching `password` via `PBKDF2-HMAC-SHA512` (`64` bytes) and splitting into `(enc_key_hex, mac_key_hex)` (`32` bytes each) using explicit UTF-8 encoding and `iters >= 10000` gate.",
        "derive_master_and_subkeys",
        "O(iters) PBKDF2-SHA512 and O(1) space",
        ["crypto", "pbkdf2", "sha512", "key-splitting"],
        [
            "res = derive_master_and_subkeys('hunter2', b'0123456789abcdef', 10000)\nassert len(res['enc_key']) == 64 and len(res['mac_key']) == 64 and res['enc_key'] != res['mac_key']",
            "r1 = derive_master_and_subkeys('pw', b'salt1', 10000); r2 = derive_master_and_subkeys('pw', b'salt2', 10000); assert r1 != r2",
            "assert derive_master_and_subkeys('pw', b'salt', 10000) == derive_master_and_subkeys('pw', b'salt', 10000)",
            "ok = False\ntry:\n    derive_master_and_subkeys('pw', b'salt', 999)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    derive_master_and_subkeys('pw', b'', 10000)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Enforce `iters >= 10000` and non-empty `salt`.\n"
            "2. Key-separation invariant: deriving 64 full bytes from a single `PBKDF2-HMAC-SHA512` pass and partitioning `[0:32]` (`enc_key`) and `[32:64]` (`mac_key`) yields two cryptographically independent 256-bit keys at HALF the CPU cost of running two separate PBKDF2 derivations!\n"
            "3. Return lowercase hex strings cleanly.\n"
            "4. Complexity: O(iters) stretching time."
        ),
        (
            "import hashlib\n"
            "from typing import Dict\n\n\n"
            "def derive_master_and_subkeys(\n"
            "    password: str, salt: bytes, iters: int = 100000\n"
            ") -> Dict[str, str]:\n"
            '    """Stretch password with PBKDF2-HMAC-SHA512 into disjoint enc_key and mac_key."""\n'
            "    if iters < 10000 or not salt:\n"
            "        raise ValueError('weak salt or iteration count')\n"
            "    raw = hashlib.pbkdf2_hmac('sha512', password.encode('utf-8'), salt, iters, dklen=64)\n"
            "    return {'enc_key': raw[:32].hex(), 'mac_key': raw[32:].hex()}\n"
        ),
    ),
    _mk_c(
        "w3_crypto_hmac_challenge_nonce",
        "security_defensive",
        "easy",
        "Stateless Expiring Signed Challenge-Response Token (`HMAC-SHA256`)",
        "Implement `issue_signed_challenge(action: str, expires_at: int, nonce_hex: str, secret: bytes) -> str` and `verify_signed_challenge(token: str, expected_action: str, now_ts: int, secret: bytes) -> bool` using URL-safe base64 payload + hex HMAC signature, failing closed on expiry or action mismatch.",
        "verify_signed_challenge",
        "O(L) HMAC-SHA256 verify and O(L) space",
        ["crypto", "hmac", "challenge-token", "stateless"],
        [
            "tok = issue_signed_challenge('delete_repo', 2000, 'abcd1234', b'sec'); assert verify_signed_challenge(tok, 'delete_repo', 1500, b'sec') is True",
            "tok = issue_signed_challenge('delete_repo', 2000, 'abcd1234', b'sec'); assert verify_signed_challenge(tok, 'create_repo', 1500, b'sec') is False",
            "tok = issue_signed_challenge('delete_repo', 2000, 'abcd1234', b'sec'); assert verify_signed_challenge(tok, 'delete_repo', 2001, b'sec') is False",
            "assert verify_signed_challenge('tampered.00', 'a', 100, b'sec') is False",
            "assert verify_signed_challenge('', 'a', 100, b'sec') is False",
        ],
        (
            "1. Serialize JSON payload `{'act': action, 'exp': expires_at, 'n': nonce_hex}` as unpadded base64url and append `.hmac_hex`.\n"
            "2. Verify-before-trust invariant: always check constant-time `hmac.compare_digest` over the raw encoded payload BEFORE decoding/evaluating expiry or action equality, and reject expired (`now_ts > exp`) or mismatched actions!\n"
            "3. Guard malformed tokens cleanly.\n"
            "4. Complexity: O(|token|) time."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "import json\n\n\n"
            "def issue_signed_challenge(\n"
            "    action: str, expires_at: int, nonce_hex: str, secret: bytes\n"
            ") -> str:\n"
            '    """Issue HMAC-SHA256 signed expiring action challenge token."""\n'
            "    raw = json.dumps({'act': action, 'exp': expires_at, 'n': nonce_hex}, separators=(',', ':'), sort_keys=True).encode('utf-8')\n"
            "    body = base64.urlsafe_b64encode(raw).rstrip(b'=').decode('ascii')\n"
            "    sig = hmac.new(secret, body.encode('ascii'), hashlib.sha256).hexdigest()\n"
            "    return f'{body}.{sig}'\n\n\n"
            "def verify_signed_challenge(\n"
            "    token: str, expected_action: str, now_ts: int, secret: bytes\n"
            ") -> bool:\n"
            '    """Verify stateless signed challenge signature, action binding, and expiration."""\n'
            "    if '.' not in token:\n"
            "        return False\n"
            "    body, sig = token.split('.', 1)\n"
            "    expected_sig = hmac.new(secret, body.encode('ascii'), hashlib.sha256).hexdigest()\n"
            "    if not hmac.compare_digest(expected_sig, sig.lower()):\n"
            "        return False\n"
            "    try:\n"
            "        pad = '=' * ((-len(body)) % 4)\n"
            "        obj = json.loads(base64.urlsafe_b64decode((body + pad).encode('ascii')))\n"
            "    except Exception:\n"
            "        return False\n"
            "    return obj.get('act') == expected_action and now_ts <= int(obj.get('exp', -1))\n"
        ),
    ),
    _mk_c(
        "w3_crypto_pbkdf2_keyed_salt_check",
        "security_defensive",
        "easy",
        "Constant-Time Password Verification Against Multi-Hash Pepper + Salt Store",
        "Implement `verify_peppered_digest(password: str, salt: bytes, pepper: bytes, stored_hex: str) -> bool` computing `HMAC-SHA256(pepper, salt + b'|' + password)` (so DB dump without server `pepper` cannot offline-crack passwords) and verifying via `hmac.compare_digest`.",
        "verify_peppered_digest",
        "O(L) keyed pepper digest",
        ["crypto", "pepper", "hmac", "credential-storage"],
        [
            "import hmac, hashlib\nstored = hmac.new(b'PEP', b'SALT|' + b'pw', hashlib.sha256).hexdigest()\nassert verify_peppered_digest('pw', b'SALT', b'PEP', stored) is True",
            "import hmac, hashlib\nstored = hmac.new(b'PEP', b'SALT|' + b'pw', hashlib.sha256).hexdigest()\nassert verify_peppered_digest('pw', b'SALT', b'WRONG', stored) is False",
            "assert verify_peppered_digest('pw', b's', b'p', 'badhex') is False",
            "import hmac, hashlib\nstored = hmac.new(b'PEP', b'SALT|' + b'pw', hashlib.sha256).hexdigest()\nassert verify_peppered_digest('pw2', b'SALT', b'PEP', stored) is False",
            "assert verify_peppered_digest('', b'', b'p', '0'*64) is False",
        ],
        (
            "1. Pre-check `len(stored_hex) == 64` hex formatting cleanly.\n"
            "2. Server-pepper isolation invariant: applying `HMAC-SHA256(pepper, salt || '|' || password)` binds a server-secret HSM/env pepper into credential hashes so leaked SQL dumps remain useless offline!\n"
            "3. Compare lowercase hex digests using `hmac.compare_digest`.\n"
            "4. Complexity: O(|password|) time."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def verify_peppered_digest(\n"
            "    password: str, salt: bytes, pepper: bytes, stored_hex: str\n"
            ") -> bool:\n"
            '    """Verify salted+peppered credential HMAC-SHA256 in constant time."""\n'
            "    if len(stored_hex) != 64:\n"
            "        return False\n"
            "    calc = hmac.new(pepper, salt + b'|' + password.encode('utf-8'), hashlib.sha256).hexdigest()\n"
            "    return hmac.compare_digest(calc, stored_hex.lower())\n"
        ),
    ),
]
